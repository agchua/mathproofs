/* pk_z61.c -- independent complete search for perfect cyclic packings over Z_{2m}, m odd,
 * in the representation Z_{2m} = Z_2 x Z_m (written for the referee, independent of packing/src).
 *
 * A point x <-> (x mod 2, x mod m).  A block <-> (A, C): A = residues mod m of its even points,
 * C = residues of its odd points.  Classes (H = (m-1)/2):
 *   pure  class d in 1..H : differences (0, +-d)  (inside A or inside C)      -> bit d-1
 *   mixed class d in 1..H : differences (1, +-d)  (between A and C)           -> bit H+d-1
 *   (1, 0) is the forbidden distance m = v/2, so A and C must be disjoint as residue sets.
 * Each pure/mixed class is exactly one circular distance of Z_v in 1..m-1, so a block is valid
 * iff its classes are distinct, and a family is a perfect packing iff its masks partition the 2H bits.
 *
 * Usage:
 *   pk_z61 generic V K MAXSOL [blocksfile]   exact cover over all distinct masks (any type);
 *                                            MAXSOL=0 counts all perfect families, MAXSOL=n stops after n.
 *                                            blocksfile: k points of Z_V per block (whitespace separated);
 *                                            each block's mask must be in the enumerated set.
 *   pk_z61 spec SLICE NSLICES               (v,k)=(122,6): the {5,8,8,9} search over canonical first
 *                                            blocks with index = SLICE mod NSLICES.
 * Logs: packing\logs\pk_z61_*.log ; spec solutions: packing\results\z61_v122_k6_s<i>of<n>.jsonl
 */
#include "pk.h"

int __stdcall GetProcessTimes(void *h, u64 *ct, u64 *et, u64 *kt, u64 *ut);
static double cpu_seconds(void) {
    u64 a, b, c, d;
    GetProcessTimes(GetCurrentProcess(), &a, &b, &c, &d);
    return (double)(c + d) / 1e7;
}

static FILE *LOGF;
#define LOG(...) do { if (LOGF) { fprintf(LOGF, __VA_ARGS__); fflush(LOGF); } printf(__VA_ARGS__); fflush(stdout); } while (0)

static int V, M, H, K;
static u64 FULL;

static inline int cls(int x) { x %= M; if (x < 0) x += M; return x <= H ? x : M - x; }
/* table version of cls for -M < x < M (hot loops of the enumeration) */
static int CTAB[256];
static void init_ctab(void) { for (int x = -M + 1; x < M; x++) CTAB[x + 128] = cls(x); }
#define CF(x) CTAB[(x) + 128]

/* mask of block (A,C) given as residue arrays; 0 if invalid */
static u64 mask_of(const int *A, int a, const int *C, int c) {
    u64 mk = 0, b;
    for (int i = 0; i < a; i++)
        for (int j = i + 1; j < a; j++) {
            int d = CF(A[i] - A[j]); if (!d) return 0;   /* residues are in 0..M-1 */
            b = 1ULL << (d - 1); if (mk & b) return 0; mk |= b;
        }
    for (int i = 0; i < c; i++)
        for (int j = i + 1; j < c; j++) {
            int d = CF(C[i] - C[j]); if (!d) return 0;
            b = 1ULL << (d - 1); if (mk & b) return 0; mk |= b;
        }
    for (int i = 0; i < a; i++)
        for (int j = 0; j < c; j++) {
            int d = CF(A[i] - C[j]); if (!d) return 0;
            b = 1ULL << (H + d - 1); if (mk & b) return 0; mk |= b;
        }
    return mk;
}

/* ------------------------------------------------------------ hash set */
typedef struct { u64 key, a, c; } Ent;      /* a, c: residue bitsets of a representative block */
typedef struct { Ent *t; size_t cap, n; } Hash;
static u64 mix(u64 z) { z ^= z >> 33; z *= 0xff51afd7ed558ccdULL; z ^= z >> 33; z *= 0xc4ceb9fe1a85ec53ULL; z ^= z >> 33; return z; }
static void h_init(Hash *h, size_t cap) {
    h->cap = cap; h->n = 0; h->t = calloc(cap, sizeof(Ent));
    if (!h->t) { fprintf(stderr, "out of memory\n"); exit(3); }
}
static Ent *h_find(const Hash *h, u64 k) {
    size_t i = mix(k) & (h->cap - 1);
    while (h->t[i].key) { if (h->t[i].key == k) return &h->t[i]; i = (i + 1) & (h->cap - 1); }
    return 0;
}
static void h_raw(Hash *h, u64 k, u64 a, u64 c) {
    size_t i = mix(k) & (h->cap - 1);
    while (h->t[i].key) { if (h->t[i].key == k) return; i = (i + 1) & (h->cap - 1); }
    h->t[i].key = k; h->t[i].a = a; h->t[i].c = c; h->n++;
}
static void h_insert(Hash *h, u64 k, u64 a, u64 c) {
    if (2 * (h->n + 1) > h->cap) {
        Hash g; h_init(&g, h->cap * 2);
        for (size_t i = 0; i < h->cap; i++) if (h->t[i].key) h_raw(&g, h->t[i].key, h->t[i].a, h->t[i].c);
        free(h->t); *h = g;
    }
    h_raw(h, k, a, c);
}

typedef struct { Hash h; u64 *arr; size_t n; u64 blocks; } TypeSet;

static int cmp_u64(const void *x, const void *y) { u64 a = *(const u64 *)x, b = *(const u64 *)y; return a < b ? -1 : a > b; }

static int comb_next(int *x, int r, int n) {   /* next r-combination of 0..n-1, 0 if none */
    int i = r - 1;
    while (i >= 0 && x[i] == n - r + i) i--;
    if (i < 0) return 0;
    x[i]++;
    for (int j = i + 1; j < r; j++) x[j] = x[j - 1] + 1;
    return 1;
}

/* All valid blocks of type (a,c), a >= 1, translated so that 0 is in A.
 * Points are added one at a time (A increasing from 0, then C increasing), and a branch is cut
 * as soon as a class repeats; every 256th leaf is re-checked with mask_of from scratch. */
static int EA, EC, EAv[16], ECv[16];
static u64 EAbits;
static void rec_C(TypeSet *T, int nc, int start, u64 mk) {
    if (nc == EC) {
        if (!(T->blocks & 255)) {   /* sampled re-check of the incremental mask against mask_of */
            u64 full = mask_of(EAv, EA, ECv, EC);
            if (full != mk) { fprintf(stderr, "internal: incremental mask mismatch\n"); exit(4); }
        }
        u64 cbits = 0;
        for (int i = 0; i < EC; i++) cbits |= 1ULL << ECv[i];
        T->blocks++; h_insert(&T->h, mk, EAbits, cbits);
        return;
    }
    for (int r = start; r < M; r++) {
        u64 m2 = mk, b; int ok = 1;
        for (int i = 0; i < nc && ok; i++) {
            int d = CF(r - ECv[i]);
            b = 1ULL << (d - 1); if (m2 & b) ok = 0; else m2 |= b;
        }
        for (int i = 0; i < EA && ok; i++) {
            int d = CF(EAv[i] - r);
            if (!d) { ok = 0; break; }          /* r in A: forbidden distance m */
            b = 1ULL << (H + d - 1); if (m2 & b) ok = 0; else m2 |= b;
        }
        if (!ok) continue;
        ECv[nc] = r; rec_C(T, nc + 1, r + 1, m2);
    }
}
static void rec_A(TypeSet *T, int na, int start, u64 mk) {
    if (na == EA) {
        EAbits = 0;
        for (int i = 0; i < EA; i++) EAbits |= 1ULL << EAv[i];
        rec_C(T, 0, 0, mk);
        return;
    }
    for (int r = start; r < M; r++) {
        u64 m2 = mk, b; int ok = 1;
        for (int i = 0; i < na && ok; i++) {
            int d = CF(r - EAv[i]);
            b = 1ULL << (d - 1); if (m2 & b) ok = 0; else m2 |= b;
        }
        if (!ok) continue;
        EAv[na] = r; rec_A(T, na + 1, r + 1, m2);
    }
}
static void enum_type(TypeSet *T, int a, int c) {
    EA = a; EC = c; EAv[0] = 0;
    rec_A(T, 1, 1, 0);
}

static void finish_type(TypeSet *T) {
    T->arr = malloc((T->h.n + 1) * sizeof(u64)); T->n = 0;
    for (size_t i = 0; i < T->h.cap; i++) if (T->h.t[i].key) T->arr[T->n++] = T->h.t[i].key;
    qsort(T->arr, T->n, sizeof(u64), cmp_u64);
}

static void type_init(TypeSet *T) { h_init(&T->h, 1 << 16); T->arr = 0; T->n = 0; T->blocks = 0; }

/* point of Z_V with parity e and residue r mod M */
static int to_zv(int e, int r) { return (r % 2 == e) ? r : r + M; }

static int block_points(u64 abits, u64 cbits, int *pts) {
    int n = 0;
    for (int r = 0; r < M; r++) if ((abits >> r) & 1) pts[n++] = to_zv(0, r);
    for (int r = 0; r < M; r++) if ((cbits >> r) & 1) pts[n++] = to_zv(1, r);
    return n;
}

static void fprint_block(FILE *f, u64 abits, u64 cbits) {
    int pts[32]; int n = block_points(abits, cbits, pts);
    fprintf(f, "[");
    for (int i = 0; i < n; i++) fprintf(f, "%s%d", i ? "," : "", pts[i]);
    fprintf(f, "]");
}

/* multiplier u acting on a mask */
static u64 mul_mask(u64 mk, int u) {
    u64 out = 0;
    while (mk) {
        int b = __builtin_ctzll(mk); mk &= mk - 1;
        if (b < H) out |= 1ULL << (cls(u * (b + 1)) - 1);
        else out |= 1ULL << (H + cls(u * (b - H + 1)) - 1);
    }
    return out;
}

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }

/* Closure of a mask set under the multipliers.  If some u has multiplicative order phi(m) = m-1
 * (m prime, u a primitive root), mapping the finite set into itself under u is enough: u is injective,
 * so uS = S, and the powers of u are all multipliers.  Otherwise every unit is checked. */
static long check_closure(TypeSet *T, const char *name) {
    long bad = 0; int g = 0;
    for (int u = 2; u < M && !g; u++) {
        int ord = 1, x = u % M;
        while (x != 1 && ord < M) { x = x * u % M; ord++; }
        if (ord == M - 1) g = u;
    }
    for (int u = 2; u < M; u++) {
        if (gcd(u, M) != 1) continue;
        if (g && u != g) continue;
        for (size_t i = 0; i < T->n; i++) if (!h_find(&T->h, mul_mask(T->arr[i], u))) bad++;
    }
    if (g) LOG("multiplier closure %s: %ld masks mapped outside the set by u=%d (primitive root mod %d)\n", name, bad, g, M);
    else LOG("multiplier closure %s: %ld masks mapped outside the set (all units mod %d)\n", name, bad, M);
    return bad;
}

/* ---------------------------------------------------------- generic mode */
static u64 *LOW[64]; static size_t NLOW[64];
static int P;
static u64 SOL[32]; static u64 NSOL, MAXSOL; static int STOP;
static Hash *GH;

static void print_solution(void) {
    printf("{\"v\":%d,\"k\":%d,\"blocks\":[", V, K);
    for (int i = 0; i < P; i++) {
        Ent *e = h_find(GH, SOL[i]);
        if (i) printf(",");
        fprint_block(stdout, e->a, e->c);
    }
    printf("]}\n"); fflush(stdout);
}

static double TLIMIT, TSTART; static u64 NODES;   /* TLIMIT: wall-clock seconds for the DFS */
static void dfs(u64 cov, int depth) {
    if (TLIMIT > 0 && !(++NODES & 0xFFFF) && pk_now() - TSTART > TLIMIT) { STOP = 2; return; }
    if (cov == FULL) {
        NSOL++;
        if (NSOL <= 3) print_solution();
        if (MAXSOL && NSOL >= MAXSOL) STOP = 1;
        return;
    }
    if (depth == P) return;
    int b = __builtin_ctzll(~cov & FULL);
    const u64 *p = LOW[b], *e = LOW[b] + NLOW[b];
    for (; p < e; p++) if (!(*p & cov)) { SOL[depth] = *p; dfs(cov | *p, depth + 1); if (STOP) return; }
}

static int generic_mode(int argc, char **argv) {
    V = atoi(argv[2]); K = atoi(argv[3]); MAXSOL = strtoull(argv[4], 0, 10);
    M = V / 2; H = (M - 1) / 2;
    if (V % 2 || M % 2 == 0 || 2 * H > 64 || M > 127 || K < 2) { fprintf(stderr, "need V = 2m, m odd, m <= 65\n"); return 2; }
    init_ctab();
    FULL = (2 * H == 64) ? ~0ULL : ((1ULL << (2 * H)) - 1);
    int pairs = K * (K - 1) / 2;
    if ((2 * H) % pairs) { printf("q=%d not divisible by C(k,2)=%d: no perfect family\n", 2 * H, pairs); return 0; }
    P = 2 * H / pairs;
    char path[512];
    snprintf(path, sizeof path, "C:\\Users\\User\\mamser\\packing\\logs\\pk_z61_generic_v%d_k%d.log", V, K);
    LOGF = fopen(path, "w");
    double t0 = cpu_seconds();
    TypeSet T; type_init(&T);
    for (int a = K; 2 * a >= K; a--) {
        u64 before = T.h.n;
        enum_type(&T, a, K - a);
        LOG("type (%d,%d): cumulative distinct masks %llu (+%llu)\n", a, K - a,
            (unsigned long long)T.h.n, (unsigned long long)(T.h.n - before));
    }
    finish_type(&T);
    GH = &T.h;
    LOG("v=%d k=%d m=%d: %llu valid blocks (0 in A), %llu distinct masks, P=%d blocks\n", V, K, M,
        (unsigned long long)T.blocks, (unsigned long long)T.n, P);
    check_closure(&T, "all");
    for (int b = 0; b < 64; b++) NLOW[b] = 0;
    for (size_t i = 0; i < T.n; i++) NLOW[__builtin_ctzll(T.arr[i])]++;
    for (int b = 0; b < 64; b++) { LOW[b] = malloc((NLOW[b] + 1) * sizeof(u64)); NLOW[b] = 0; }
    for (size_t i = 0; i < T.n; i++) { int b = __builtin_ctzll(T.arr[i]); LOW[b][NLOW[b]++] = T.arr[i]; }

    if (argc > 6) TLIMIT = atof(argv[6]);
    if (argc > 5 && strcmp(argv[5], "-")) {   /* check given blocks */
        FILE *f = fopen(argv[5], "r");
        if (!f) { fprintf(stderr, "cannot open %s\n", argv[5]); return 2; }
        int x, nb = 0, bad = 0; u64 cov = 0; int disjoint = 1;
        for (;;) {
            int pts[32], n = 0;
            while (n < K && fscanf(f, "%d", &x) == 1) pts[n++] = x;
            if (n < K) break;
            int A[32], C[32], a = 0, c = 0;
            for (int i = 0; i < K; i++) { if (pts[i] % 2 == 0) A[a++] = pts[i] % M; else C[c++] = pts[i] % M; }
            u64 mk = mask_of(A, a, C, c);
            int in = mk && h_find(&T.h, mk);
            if (!in) bad++;
            if (cov & mk) disjoint = 0;
            cov |= mk; nb++;
            LOG("given block %d type (%d,%d) mask %016llx %s\n", nb, a, c, (unsigned long long)mk, in ? "IN SET" : "NOT IN SET");
        }
        fclose(f);
        LOG("given blocks: %d, not in set %d, pairwise disjoint %d, perfect %d\n", nb, bad, disjoint,
            disjoint && cov == FULL && nb == P);
    }
    TSTART = pk_now();
    dfs(0, 0);
    LOG("RESULT generic v=%d k=%d perfect_families=%llu%s cpu=%.1fs\n", V, K, (unsigned long long)NSOL,
        STOP == 1 ? " (stopped at MAXSOL)" : STOP == 2 ? " (INCOMPLETE: wall-clock limit)" : " (complete)",
        cpu_seconds() - t0);
    return 0;
}

/* ------------------------------------------------------------- spec mode */
typedef struct { int c[5]; int w; } First;
static int ONLY5;

static int spec_mode(int argc, char **argv) {
    int slice = atoi(argv[2]), nslices = atoi(argv[3]);
    long long maxfirst = argc > 4 ? atoll(argv[4]) : -1;   /* testing: stop after this many first blocks */
    if (nslices < 1 || slice < 0 || slice >= nslices) { fprintf(stderr, "bad slice\n"); return 2; }
    V = 122; K = 6; M = 61; H = 30; FULL = (1ULL << 60) - 1;
    init_ctab();
    char path[512];
    snprintf(path, sizeof path, "C:\\Users\\User\\mamser\\packing\\logs\\pk_z61_v122_k6_%s%dof%d.log",
             ONLY5 ? "spec5_s" : (maxfirst >= 0 ? "test_s" : "s"), slice, nslices);
    LOGF = fopen(path, "w");
    FILE *SOLF = 0;
    if (!ONLY5) {
        snprintf(path, sizeof path, "C:\\Users\\User\\mamser\\packing\\results\\z61_v122_k6_%s%dof%d.jsonl",
                 maxfirst >= 0 ? "test_s" : "s", slice, nslices);
        SOLF = fopen(path, "w");
    }
    double t0 = cpu_seconds(), w0 = pk_now();

    /* step 1: masks per type */
    TypeSet T5, T8, T9;
    type_init(&T5); type_init(&T8); type_init(&T9);
    LOG("start spec slice %d/%d\n", slice, nslices);
    enum_type(&T5, 5, 1); finish_type(&T5);
    LOG("type5 enumerated cpu=%.1fs wall=%.0fs\n", cpu_seconds() - t0, pk_now() - w0);
    if (!ONLY5) {
        enum_type(&T8, 4, 2); finish_type(&T8);
        LOG("type8 enumerated cpu=%.1fs wall=%.0fs\n", cpu_seconds() - t0, pk_now() - w0);
        enum_type(&T9, 3, 3); finish_type(&T9);
    }
    LOG("N5=%llu N8=%llu N9=%llu distinct masks (valid blocks with 0 in A: %llu %llu %llu) cpu=%.1fs\n",
        (unsigned long long)T5.n, (unsigned long long)T8.n, (unsigned long long)T9.n,
        (unsigned long long)T5.blocks, (unsigned long long)T8.blocks, (unsigned long long)T9.blocks, cpu_seconds() - t0);
    long badc = check_closure(&T5, "type5");
    if (!ONLY5) badc += check_closure(&T8, "type8") + check_closure(&T9, "type9");

    /* step 2: canonical first blocks A={0}, C a 5-subset of 1..60 */
    int inv[64];
    for (int x = 1; x < M; x++) for (int u = 1; u < M; u++) if (u * x % M == 1) inv[x] = u;
    First *F = malloc(sizeof(First) * 200000); size_t nF = 0;
    u64 *allm = malloc(sizeof(u64) * 5500000); size_t nall = 0;   /* >= C(60,5) */
    u64 nvalidC = 0, sumw = 0, notin5 = 0;
    int ic[5] = {0, 1, 2, 3, 4}, A0[1] = {0};
    do {
        int C[5];
        for (int i = 0; i < 5; i++) C[i] = ic[i] + 1;
        u64 mk = mask_of(A0, 1, C, 5);
        if (!mk) continue;
        nvalidC++;
        if (!h_find(&T5.h, mk)) notin5++;
        allm[nall++] = mk;
        if (C[0] != 1) continue;
        int canon = 1;
        for (int j = 0; j < 5 && canon; j++) {
            int u = inv[C[j]], D[5];
            for (int i = 0; i < 5; i++) D[i] = u * C[i] % M;
            for (int x = 1; x < 5; x++) for (int y = x; y > 0 && D[y - 1] > D[y]; y--) { int t = D[y]; D[y] = D[y - 1]; D[y - 1] = t; }
            for (int i = 0; i < 5; i++) { if (D[i] < C[i]) { canon = 0; break; } if (D[i] > C[i]) break; }
        }
        if (!canon) continue;
        u64 cb = 0; for (int i = 0; i < 5; i++) cb |= 1ULL << C[i];
        int stab = 0;
        for (int u = 1; u < M; u++) {
            u64 db = 0; for (int i = 0; i < 5; i++) db |= 1ULL << (u * C[i] % M);
            if (db == cb) stab++;
        }
        if (nF >= 200000) { fprintf(stderr, "too many canonical first blocks\n"); exit(5); }
        for (int i = 0; i < 5; i++) F[nF].c[i] = C[i];
        F[nF].w = 60 / stab; sumw += F[nF].w; nF++;
    } while (comb_next(ic, 5, 60));
    qsort(allm, nall, sizeof(u64), cmp_u64);
    size_t ndist = 0, badfib = 0;
    for (size_t i = 0; i < nall;) {
        size_t j = i; while (j < nall && allm[j] == allm[i]) j++;
        if (j - i != 2) badfib++;
        ndist++; i = j;
    }
    LOG("valid C (A={0}): %llu; canonical: %zu; sum of orbit sizes %llu (%s); masks not in type5 set: %llu\n",
        (unsigned long long)nvalidC, nF, (unsigned long long)sumw, sumw == nvalidC ? "OK" : "MISMATCH",
        (unsigned long long)notin5);
    LOG("C -> mask: %zu distinct masks (N5=%llu, %s), fibers of size != 2: %zu\n", ndist,
        (unsigned long long)T5.n, ndist == T5.n ? "OK" : "MISMATCH", badfib);
    free(allm);
    if (ONLY5) { LOG("spec5: stopping after step 2, cpu=%.1fs\n", cpu_seconds() - t0); return 0; }
    free(T5.h.t); free(T5.arr);   /* type-5 set only needed for the checks above */

    /* step 3 */
    u64 *L9 = malloc(sizeof(u64) * (T9.n + 1)), *L8 = malloc(sizeof(u64) * (T8.n + 1));
    u64 *HITS = malloc(sizeof(u64) * (T8.n + 1));
    size_t off[65];
    u64 W1 = 0, W2 = 0, W3 = 0, W4 = 0, U1 = 0, U2 = 0, U3 = 0, U4 = 0, tests = 0;
    size_t done = 0, mine = 0;
    for (size_t f = 0; f < nF; f++) if ((int)(f % nslices) == slice) mine++;
    double last = pk_now();
    for (size_t f = 0; f < nF; f++) {
        if ((int)(f % nslices) != slice) continue;
        u64 m5 = mask_of(A0, 1, F[f].c, 5);
        size_t n9 = 0;
        for (size_t i = 0; i < T9.n; i++) if (!(T9.arr[i] & m5)) L9[n9++] = T9.arr[i];
        size_t cnt[64] = {0};
        for (size_t i = 0; i < T8.n; i++) if (!(T8.arr[i] & m5)) cnt[__builtin_ctzll(T8.arr[i])]++;
        off[0] = 0; for (int b = 0; b < 64; b++) off[b + 1] = off[b] + cnt[b];
        size_t pos[64]; for (int b = 0; b < 64; b++) pos[b] = off[b];
        for (size_t i = 0; i < T8.n; i++) if (!(T8.arr[i] & m5)) L8[pos[__builtin_ctzll(T8.arr[i])]++] = T8.arr[i];
        u64 c3 = 0, c4 = 0, tt = 0;
        for (size_t j = 0; j < n9; j++) {
            u64 R = FULL & ~(m5 | L9[j]), nR = ~R;
            int b = __builtin_ctzll(R);
            const u64 *p = L8 + off[b], *e = L8 + off[b + 1];
            tt += (u64)(e - p);
            size_t nh = 0;                         /* branch-free compaction of masks inside R */
            for (; p < e; p++) { HITS[nh] = *p; nh += !(*p & nR); }
            for (size_t h = 0; h < nh; h++) {
                const u64 *q = &HITS[h];
                c3++;
                Ent *g = h_find(&T8.h, R ^ *q);
                if (g) {
                    c4++;
                    Ent *e9 = h_find(&T9.h, L9[j]), *e8 = h_find(&T8.h, *q);
                    u64 cb = 0; for (int i = 0; i < 5; i++) cb |= 1ULL << F[f].c[i];
                    FILE *outs[2] = {SOLF, LOGF};
                    for (int o = 0; o < 2; o++) {
                        if (!outs[o]) continue;
                        fprintf(outs[o], "{\"v\":122,\"k\":6,\"first\":%zu,\"blocks\":[", f);
                        fprint_block(outs[o], 1ULL, cb); fprintf(outs[o], ",");
                        fprint_block(outs[o], e9->a, e9->c); fprintf(outs[o], ",");
                        fprint_block(outs[o], e8->a, e8->c); fprintf(outs[o], ",");
                        fprint_block(outs[o], g->a, g->c); fprintf(outs[o], "]}\n"); fflush(outs[o]);
                    }
                    printf("SOLUTION found (first block %zu)\n", f); fflush(stdout);
                }
            }
        }
        u64 w = (u64)F[f].w;
        W1 += w; W2 += w * n9; W3 += w * c3; W4 += w * c4;
        U1 += 1; U2 += n9; U3 += c3; U4 += c4; tests += tt;
        done++;
        int stop_now = maxfirst >= 0 && (long long)done >= maxfirst;
        if (pk_now() - last > 30 || done == mine || stop_now) {
            last = pk_now();
            LOG("progress %zu/%zu first blocks; weighted W1=%llu W2=%llu W3=%llu W4=%llu; tests=%llu cpu=%.1fs wall=%.0fs\n",
                done, mine, (unsigned long long)W1, (unsigned long long)W2, (unsigned long long)W3, (unsigned long long)W4,
                (unsigned long long)tests, cpu_seconds() - t0, pk_now() - w0);
        }
        if (stop_now) break;
    }
    LOG("%s slice %d/%d first_blocks=%zu/%zu canonical_total=%zu closure_failures=%ld\n",
        done == mine ? "DONE" : "INCOMPLETE", slice, nslices, done, mine, nF, badc);
    LOG("TOTALS_C_WEIGHTED W1=%llu W2=%llu W3=%llu W4=%llu\n", (unsigned long long)W1, (unsigned long long)W2,
        (unsigned long long)W3, (unsigned long long)W4);
    LOG("TOTALS_UNWEIGHTED U1=%llu U2=%llu U3=%llu U4=%llu tests=%llu cpu=%.1fs\n", (unsigned long long)U1,
        (unsigned long long)U2, (unsigned long long)U3, (unsigned long long)U4, (unsigned long long)tests, cpu_seconds() - t0);
    if (SOLF) fclose(SOLF);
    return 0;
}

int main(int argc, char **argv) {
    pk_low_priority();
    if (argc >= 5 && !strcmp(argv[1], "generic")) return generic_mode(argc, argv);
    if (argc >= 4 && !strcmp(argv[1], "spec")) return spec_mode(argc, argv);
    if (argc >= 4 && !strcmp(argv[1], "spec5")) { ONLY5 = 1; return spec_mode(argc, argv); }
    fprintf(stderr, "usage: pk_z61 generic V K MAXSOL [blocksfile] | pk_z61 spec SLICE NSLICES\n");
    return 2;
}
