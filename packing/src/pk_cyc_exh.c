/* pk_cyc_exh.c - stage 2: complete searches for perfect cyclic difference packings over Z_v.
 * Written independently of verify\pk_z61.c (not read). Distances 1..q are bits 0..q-1 of a 128-bit mask;
 * the base-block enumeration is the one of pk_cyc.c (brute-force validated by src\check_enum.py).
 *
 * usage:
 *   pk_cyc_exh.exe count v k
 *       complete, deterministic count of all families of p pairwise disjoint distinct masks (each unordered set once,
 *       no symmetry reduction; for s = 0 these are the perfect families). Also: multiplier-closure check of the mask
 *       set and an independent recount through the multiplier reduction (sum over canonical masks of orbit size x
 *       completions, per parity type for even v, which must equal the per-type member tallies of the plain count).
 *   pk_cyc_exh.exe v122test nplant nsample seed
 *       (122,6) machinery checks: types, closure of every type under the 30 multipliers, canonical type-5 masks and
 *       orbit sizes, fast completion search vs generic DFS on planted instances and on sampled first blocks (and on a
 *       multiplier image of each sampled block). Prints CPU per first block for both methods.
 *   pk_cyc_exh.exe v122 i m [start [maxcount]]
 *       (122,6) reduced complete search, slice i (0..m-1) of m: canonical type-5 first blocks with index j = i mod m,
 *       j >= start, at most maxcount of them. Log: packing\logs\pk_cycexh_s<i>of<m>.log (append; one "B" line per
 *       first block, so a killed slice restarts with start = last logged j + 1). Families: "FAMILY" log lines and
 *       appended to packing\results\cyc_v122_k6.jsonl.
 */
#include "pk.h"

char *strstr(const char *haystack, const char *needle);                                        /* ucrt */
int __stdcall GetProcessTimes(void *process, u64 *creation, u64 *exit_t, u64 *kernel, u64 *user); /* kernel32 */
static double cpu_now(void) { u64 c, e, k, u; if (!GetProcessTimes(GetCurrentProcess(), &c, &e, &k, &u)) return -1; return (double)(k + u) * 1e-7; }

#define MAXK 16
#define MAXP 16
#ifndef ROOT
#define ROOT "" /* output paths are relative to the current directory: run from the packing folder */
#endif

static int V, K, Q, P, S, C2, EVENV;
static u128 FULLQ, ODDB;

static inline int ctz128(u128 x) { u64 lo = (u64)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(x >> 64)); }
static inline int pop128(u128 x) { return __builtin_popcountll((u64)x) + __builtin_popcountll((u64)(x >> 64)); }
static inline int mtype(u128 m) { return EVENV ? pop128(m & ODDB) : 0; }

/* ---------------- enumeration (canonical gap form, as in pk_cyc.c) ---------------- */
typedef struct { u128 m; u8 pts[MAXK]; } blk_t;
static blk_t *blks; static size_t nblk; static int pts[MAXK], store, want_all = 1;
static int sl_i = 0, sl_m = 1; static void (*stream_cb)(u128 m);   /* stream mode: no storage, callback per class */
static void addblk(u128 m) {   /* pass 1 (store = 0) only counts; pass 2 fills the exactly sized array */
    if (store) {
        blks[nblk].m = m; memset(blks[nblk].pts, 0, MAXK);
        for (int i = 0; i < K; i++) blks[nblk].pts[i] = (u8)pts[i];
    }
    nblk++;
}
static void enum_rec(int j, u128 mask, int maxgap) {
    int last = pts[j - 1];
    for (int a = last + 1; a < V; a++) {
        int g = a - last, mg = g > maxgap ? g : maxgap;
        if (mg >= V - a) break;
        if (j == 2 && sl_m > 1 && /* slice of the stream mode: pseudo-random split of the pairs (a_1, a_2) */
            (int)((((u64)pts[1] * 1000003u + (u64)a) * 0x9E3779B97F4A7C15ULL >> 40) % (u64)sl_m) != sl_i) continue;
        u128 nm = mask; int ok = 1;
        for (int i = 0; i < j; i++) {
            int d = a - pts[i]; if (V - d < d) d = V - d;
            if (EVENV && 2 * d == V) { ok = 0; break; }
            u128 bit = (u128)1 << (d - 1);
            if (nm & bit) { ok = 0; break; }
            nm |= bit;
        }
        if (!ok) continue;
        pts[j] = a;
        if (j + 1 == K) { if (pts[1] - pts[0] < g) { if (stream_cb) stream_cb(nm); else addblk(nm); } }
        else enum_rec(j + 1, nm, mg);
    }
}
static int cmp_blk(const void *x, const void *y) { u128 a = ((const blk_t *)x)->m, b = ((const blk_t *)y)->m; return a < b ? -1 : a > b; }

static u128 *um; static u8 *upts; static size_t nu;      /* distinct masks, ascending, one block each */
static u128 *alll; static int gsall[130];                /* all masks grouped by lowest bit */
static u64 ntypes[130];

static void setup(int v, int k) {
    V = v; K = k;
    if (K < 3 || K > MAXK || V < 2 * K || V > 255) { fprintf(stderr, "bad v/k\n"); exit(1); }
    Q = (V - 1) / 2; C2 = K * (K - 1) / 2; P = Q / C2; S = Q - P * C2; EVENV = (V % 2 == 0);
    if (Q > 127 || P < 1 || P > MAXP) { fprintf(stderr, "out of range\n"); exit(1); }
    FULLQ = ((u128)1 << Q) - 1;
    ODDB = 0; for (int b = 0; b < Q; b += 2) ODDB |= (u128)1 << b;
    double c0 = cpu_now();
    pts[0] = 0; store = 0; nblk = 0; enum_rec(1, 0, 0);
    size_t ncls = nblk;
    blks = malloc((ncls + 1) * sizeof(blk_t));
    if (!blks) { fprintf(stderr, "malloc failed for %llu classes\n", (unsigned long long)ncls); exit(1); }
    store = 1; nblk = 0; enum_rec(1, 0, 0);
    if (nblk != ncls) { fprintf(stderr, "enumeration pass mismatch\n"); exit(1); }
    qsort(blks, nblk, sizeof(blk_t), cmp_blk);
    nu = 0;   /* dedupe in place, then compact masks inside the block array */
    for (size_t i = 0; i < nblk; i++) if (!nu || blks[i].m != blks[nu - 1].m) blks[nu++] = blks[i];
    upts = malloc((nu + 1) * K);
    if (!upts) { fprintf(stderr, "malloc failed\n"); exit(1); }
    for (size_t i = 0; i < nu; i++) memcpy(upts + i * K, blks[i].pts, K);
    um = (u128 *)(void *)blks;
    for (size_t i = 0; i < nu; i++) memmove(&um[i], &blks[i].m, sizeof(u128));
    blks = 0;
    { u128 *shr = realloc(um, (nu + 1) * sizeof(u128)); if (shr) um = shr; }
    if (want_all) {
        alll = malloc((nu + 1) * sizeof(u128));
        if (!alll) { fprintf(stderr, "malloc failed\n"); exit(1); }
        int cnt[130] = {0}, fill[130];
        for (size_t i = 0; i < nu; i++) cnt[ctz128(um[i])]++;
        int pos = 0; for (int b = 0; b <= Q; b++) { gsall[b] = pos; if (b < Q) pos += cnt[b]; }
        for (int b = 0; b < Q; b++) fill[b] = gsall[b];
        for (size_t i = 0; i < nu; i++) alll[fill[ctz128(um[i])]++] = um[i];
    }
    memset(ntypes, 0, sizeof ntypes);
    for (size_t i = 0; i < nu; i++) ntypes[mtype(um[i])]++;
    printf("v=%d k=%d q=%d p=%d s=%d classes %llu masks %llu enum_cpu %.2f\n", V, K, Q, P, S, (unsigned long long)nblk,
           (unsigned long long)nu, cpu_now() - c0);
    if (EVENV) {
        printf("parity types (odd distances: masks):");
        for (int t = 0; t <= C2; t++) if (ntypes[t]) printf(" %d:%llu", t, (unsigned long long)ntypes[t]);
        printf("\n");
    }
    fflush(stdout);
}
static const u8 *find_pts(u128 m) {
    size_t lo = 0, hi = nu;
    while (lo < hi) { size_t mid = (lo + hi) / 2; if (um[mid] < m) lo = mid + 1; else hi = mid; }
    return (lo < nu && um[lo] == m) ? upts + lo * K : 0;
}
static void fprint_block(FILE *f, u128 m, int json) {
    const u8 *pp = find_pts(m);
    fprintf(f, json ? "[" : "{");
    if (pp) for (int j = 0; j < K; j++) fprintf(f, j ? ",%d" : "%d", pp[j]);
    else fprintf(f, "MISSING");
    fprintf(f, json ? "]" : "}");
}

/* ---------------- multipliers: u in Z_v^*, u ~ -u ---------------- */
static int nmaps, units[256];
static u128 (*mtab)[16][256];
static int nbytes;
static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static void build_maps(void) {
    nmaps = 0;
    for (int u = 1; u < V; u++) if (gcd(u, V) == 1 && u <= V - u) units[nmaps++] = u;
    mtab = malloc((size_t)nmaps * sizeof *mtab);
    nbytes = (Q + 7) / 8;
    for (int mi = 0; mi < nmaps; mi++)
        for (int j = 0; j < 16; j++)
            for (int val = 0; val < 256; val++) {
                u128 r = 0;
                for (int bit = 0; bit < 8; bit++) {
                    int b = 8 * j + bit;
                    if (!((val >> bit) & 1) || b >= Q) continue;
                    int x = (int)(((long long)units[mi] * (b + 1)) % V); if (V - x < x) x = V - x;
                    r |= (u128)1 << (x - 1);
                }
                mtab[mi][j][val] = r;
            }
}
static inline u128 mimg(int mi, u128 m) {
    u128 r = 0;
    for (int j = 0; j < nbytes; j++) r |= mtab[mi][j][(int)((m >> (8 * j)) & 255)];
    return r;
}

/* hash set of all masks */
static u128 *hs; static u64 hsmask;
static inline u64 hh(u128 x) { u64 lo = (u64)x, hi = (u64)(x >> 64); u64 h = lo * 0x9E3779B97F4A7C15ULL ^ (hi + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; return h ^ (h >> 31); }
static void build_hash(void) {
    u64 cap = 1; while (cap < 2 * (u64)nu + 2) cap <<= 1;
    hs = calloc(cap, sizeof(u128)); hsmask = cap - 1;
    if (!hs) { fprintf(stderr, "hash alloc failed\n"); exit(1); }
    for (size_t i = 0; i < nu; i++) { u64 p = hh(um[i]) & hsmask; while (hs[p]) p = (p + 1) & hsmask; hs[p] = um[i]; }
}
static inline int hcontains(u128 x) { u64 p = hh(x) & hsmask; while (hs[p]) { if (hs[p] == x) return 1; p = (p + 1) & hsmask; } return 0; }
static u64 closure_check(void) {
    u64 fails = 0;
    for (size_t i = 0; i < nu; i++) {
        u128 m = um[i]; int t = mtype(m);
        for (int mi = 0; mi < nmaps; mi++) { u128 y = mimg(mi, m); if (!hcontains(y) || mtype(y) != t || pop128(y) != C2) fails++; }
    }
    return fails;
}

/* canonical masks of type t (t < 0: all masks): smallest among its nmaps images. Order: plain integer order, or with
 * canon_keyed = 1 (pair mode) first the image whose lowest missing distance is largest, then the smallest integer. */
static int canon_keyed;
static inline int canon_less(u128 y, u128 m) {
    if (canon_keyed) { int cy = ctz128(~y), cm = ctz128(~m); if (cy != cm) return cy > cm; }
    return y < m;
}
static u128 *canon; static int *corb; static size_t ncanon; static u64 ntyp_seen, orbsum;
static int orbhist[257];
static void build_canon(int t) {
    free(canon); free(corb);
    size_t capc = (t >= 0 ? ntypes[t] : nu) + 1;
    canon = malloc(capc * sizeof(u128)); corb = malloc(capc * sizeof(int));
    if (!canon || !corb) { fprintf(stderr, "malloc failed (canon)\n"); exit(1); }
    ncanon = 0; ntyp_seen = 0; orbsum = 0; memset(orbhist, 0, sizeof orbhist);
    for (size_t i = 0; i < nu; i++) {
        u128 m = um[i];
        if (t >= 0 && mtype(m) != t) continue;
        ntyp_seen++;
        int stab = 0, smaller = 0;
        for (int mi = 0; mi < nmaps; mi++) { u128 y = mimg(mi, m); if (canon_less(y, m)) { smaller = 1; break; } if (y == m) stab++; }
        if (smaller) continue;
        if (stab < 1 || nmaps % stab) { printf("ERROR stabilizer %d\n", stab); exit(1); }
        canon[ncanon] = m; corb[ncanon] = nmaps / stab; orbsum += (u64)(nmaps / stab); orbhist[nmaps / stab]++; ncanon++;
    }
}

/* ---------------- generic complete DFS (lowest uncovered distance) ---------------- */
static int gen_hash_ok;   /* count mode only: finish the last block by a hash lookup of the complement */
static u128 *glvl[MAXP + 2]; static int *ggs[MAXP + 2];
static u128 gch[MAXP + 2]; static int gbase, gneed;
static u64 gcount, gnodes;
static void (*gfound)(void);
static void galloc(void) {
    for (int l = 0; l <= P; l++) {
        glvl[l] = malloc((nu + 1) * sizeof(u128)); ggs[l] = malloc((Q + 2) * sizeof(int));
        if (!glvl[l] || !ggs[l]) { fprintf(stderr, "malloc failed\n"); exit(1); }
    }
}
static void dfs_c(int l, u128 U, int h) {
    gnodes++;
    if (l == gneed) { gcount++; if (gfound) gfound(); return; }
    int d = ctz128(~U);
    if (d >= Q) return;
    const int *pg = ggs[l];
    int a = pg[d], e = pg[d + 1];
    if (h > 0) dfs_c(l, U | ((u128)1 << d), h - 1);   /* d unused */
    if (gen_hash_ok && h == 0 && l + 2 == gneed) {     /* count mode: the last block is the complement (hash lookup) */
        for (int i = a; i < e; i++) {
            u128 m = glvl[l][i], c = FULLQ & ~(U | m);
            gnodes++;
            if (hcontains(c)) { gch[gbase + l] = m; gch[gbase + l + 1] = c; gcount++; if (gfound) gfound(); }
        }
        return;
    }
    if (l + 1 == gneed) {                                /* every group-d mask completes the family */
        for (int i = a; i < e; i++) { gch[gbase + l] = glvl[l][i]; gnodes++; gcount++; if (gfound) gfound(); }
        return;
    }
    for (int i = a; i < e; i++) {
        u128 m = glvl[l][i], NU = U | m;
        const u128 *src = glvl[l]; u128 *dst = glvl[l + 1]; int *cg = ggs[l + 1];
        int n = 0;
        for (int g = 0; g <= d; g++) cg[g] = 0;
        for (int g = d + 1; g < Q; g++) {
            cg[g] = n;
            for (int t = pg[g], te = pg[g + 1]; t < te; t++) { u128 x = src[t]; dst[n] = x; n += ((x & NU) == 0); }
        }
        cg[Q] = n;
        gch[gbase + l] = m;
        dfs_c(l + 1, NU, h);
    }
}
/* number of ways to add `need` pairwise disjoint masks to used set U0 so that exactly h distances stay unused */
static u64 gen_count(u128 U0, int need, int h) {
    if (gen_hash_ok && need == 1 && h == 0) { gneed = 1; gcount = hcontains(FULLQ & ~U0); return gcount; }
    int n = 0;
    for (int g = 0; g < Q; g++) {
        ggs[0][g] = n;
        for (int t = gsall[g]; t < gsall[g + 1]; t++) { u128 x = alll[t]; glvl[0][n] = x; n += ((x & U0) == 0); }
    }
    ggs[0][Q] = n;
    gneed = need; gcount = 0;
    if (need == 0) { gcount = (pop128(FULLQ & ~U0) == h); return gcount; }
    dfs_c(0, U0, h);
    return gcount;
}

/* ---------------- count mode ---------------- */
static u64 ttally[130]; static u128 firstf[10][MAXP + 2]; static int nfirst;
static void found_count(void) {
    for (int l = 0; l < gneed; l++) ttally[mtype(gch[l])]++;
    if (nfirst < 10) memcpy(firstf[nfirst++], gch, sizeof(u128) * (size_t)gneed);
}
static int mode_count(int v, int k) {
    setup(v, k);
    galloc(); build_maps(); build_hash(); gen_hash_ok = 1;
    double c0 = cpu_now();
    u64 cf = closure_check();
    printf("multipliers %d, closure failures %llu (cpu %.2f)\n", nmaps, (unsigned long long)cf, cpu_now() - c0);
    c0 = cpu_now(); gnodes = 0; gbase = 0; gfound = found_count;
    u64 F = gen_count(0, P, S);
    double cc = cpu_now() - c0;
    printf("COUNT v=%d k=%d masks %llu families %llu (p=%d blocks, s=%d unused) nodes %llu cpu %.2f\n", V, K,
           (unsigned long long)nu, (unsigned long long)F, P, S, (unsigned long long)gnodes, cc);
    for (int f = 0; f < nfirst; f++) {
        printf("  family %d:", f + 1);
        for (int l = 0; l < P; l++) { printf(" "); fprint_block(stdout, firstf[f][l], 0); }
        printf("\n");
    }
    /* recount through the multiplier reduction */
    gfound = 0; gbase = 1;
    int ok = 1;
    for (int t = EVENV ? 0 : -1; t <= (EVENV ? C2 : -1); t++) {
        if (t >= 0 && !ntypes[t]) continue;
        build_canon(t);
        u64 tot = 0;
        for (size_t c = 0; c < ncanon; c++) { gch[0] = canon[c]; tot += (u64)corb[c] * gen_count(canon[c], P - 1, S); }
        u64 expect = t >= 0 ? ttally[t] : (u64)P * F;
        int good = (tot == expect) && (orbsum == ntyp_seen);
        ok &= good;
        printf("  reduced type %d: masks %llu canonical %llu orbit-sum %llu, sum orbit*completions %llu, plain count gives %llu: %s\n",
               t, (unsigned long long)ntyp_seen, (unsigned long long)ncanon, (unsigned long long)orbsum,
               (unsigned long long)tot, (unsigned long long)expect, good ? "MATCH" : "MISMATCH");
    }
    printf("RESULT v=%d k=%d masks %llu families %llu closure_failures %llu reduction %s\n", V, K, (unsigned long long)nu,
           (unsigned long long)F, (unsigned long long)cf, ok ? "MATCH" : "MISMATCH");
    fflush(stdout);
    return ok && !cf ? 0 : 2;
}

/* ---------------- (122,6) fast completion: one type-9 + two type-8 masks ---------------- */
static u64 *A8, *A9; static size_t nA8, nA9; static int gsA8[66];
static u64 *L8, *L9; static int gsL8[66];
static u64 *H8; static int h8bits;
static u64 last_n9, last_n8;
static void (*fcb)(u64 m9, u64 a, u64 b);
static void fast_setup(void) {
    if (Q > 64) { fprintf(stderr, "fast path needs q <= 64\n"); exit(1); }
    A8 = malloc((ntypes[8] + 1) * 8); A9 = malloc((ntypes[9] + 1) * 8);
    L8 = malloc((ntypes[8] + 1) * 8); L9 = malloc((ntypes[9] + 1) * 8);
    nA8 = nA9 = 0;
    for (int g = 0; g < Q; g++) {   /* alll is grouped by lowest bit, so A8 is too */
        gsA8[g] = (int)nA8;
        for (int t = gsall[g]; t < gsall[g + 1]; t++) { int ty = mtype(alll[t]); if (ty == 8) A8[nA8++] = (u64)alll[t]; else if (ty == 9) A9[nA9++] = (u64)alll[t]; }
    }
    gsA8[Q] = (int)nA8;
    h8bits = 16; H8 = calloc((size_t)1 << h8bits, 8);
}
static inline u64 hh64(u64 x) { return (x * 0x9E3779B97F4A7C15ULL) >> (64 - h8bits); }
static u64 fast_F(u64 U) {
    u64 R = (u64)FULLQ ^ U;
    size_t n9 = 0, n8 = 0;
    for (size_t i = 0; i < nA9; i++) { u64 x = A9[i]; L9[n9] = x; n9 += ((x & U) == 0); }
    for (int g = 0; g < Q; g++) {
        gsL8[g] = (int)n8;
        for (int t = gsA8[g]; t < gsA8[g + 1]; t++) { u64 x = A8[t]; L8[n8] = x; n8 += ((x & U) == 0); }
    }
    gsL8[Q] = (int)n8;
    while (((size_t)1 << h8bits) < 2 * n8 + 2) { h8bits++; free(H8); H8 = calloc((size_t)1 << h8bits, 8); }
    u64 hm = ((u64)1 << h8bits) - 1;
    for (size_t i = 0; i < n8; i++) { u64 p = hh64(L8[i]); while (H8[p]) p = (p + 1) & hm; H8[p] = L8[i]; }
    u64 F = 0;
    for (size_t i = 0; i < n9; i++) {
        u64 m9 = L9[i], T = R ^ m9, nT = ~T;
        int d = __builtin_ctzll(T);
        for (int t = gsL8[d], te = gsL8[d + 1]; t < te; t++) {
            u64 x = L8[t];
            if (x & nT) continue;
            u64 y = T ^ x, p = hh64(y);
            while (H8[p]) { if (H8[p] == y) { F++; if (fcb) fcb(m9, x, y); break; } p = (p + 1) & hm; }
        }
    }
    memset(H8, 0, ((size_t)1 << h8bits) * 8);
    last_n9 = n9; last_n8 = n8;
    return F;
}

static void require122(void) {
    if (V != 122 || K != 6) { fprintf(stderr, "v122 modes need (122,6)\n"); exit(1); }
    if (!(ntypes[5] && ntypes[8] && ntypes[9])) { fprintf(stderr, "types missing\n"); exit(1); }
}

/* ---------------- v122test ---------------- */
static int mode_v122test(int nplant, int nsample, u64 seed) {
    setup(122, 6); require122();
    galloc(); build_maps(); build_hash(); fast_setup();
    printf("N0 %llu N5 %llu N8 %llu N9 %llu (other types: %llu)\n", (unsigned long long)ntypes[0], (unsigned long long)ntypes[5],
           (unsigned long long)ntypes[8], (unsigned long long)ntypes[9],
           (unsigned long long)(nu - ntypes[0] - ntypes[5] - ntypes[8] - ntypes[9]));
    double c0 = cpu_now();
    u64 cf = closure_check();
    printf("multipliers %d, closure failures over all %llu masks x %d maps: %llu (cpu %.2f)\n", nmaps, (unsigned long long)nu, nmaps,
           (unsigned long long)cf, cpu_now() - c0);
    c0 = cpu_now(); build_canon(5);
    printf("canonical type-5 masks %llu, orbit-size sum %llu vs N5 %llu: %s (cpu %.2f); orbit sizes:", (unsigned long long)ncanon,
           (unsigned long long)orbsum, (unsigned long long)ntyp_seen, orbsum == ntyp_seen ? "OK" : "MISMATCH", cpu_now() - c0);
    for (int o = 1; o <= nmaps; o++) if (orbhist[o]) printf(" %d:%d", o, orbhist[o]);
    printf("\n"); fflush(stdout);
    int bad = (cf != 0) || (orbsum != ntyp_seen);
    pk_rng r; pk_seed(&r, seed);
    gfound = 0; gbase = 0;
    /* planted instances: a random disjoint (type-9, type-8, type-8) triple; complete the complement both ways */
    double cf_t = 0, cg_t = 0;
    for (int it = 0; it < nplant; it++) {
        u64 m9, x, y; size_t nc;
        for (;;) {
            m9 = A9[pk_below(&r, nA9)];
            nc = 0; for (size_t i = 0; i < nA8; i++) if (!(A8[i] & m9)) L8[nc++] = A8[i];   /* L8 used as scratch */
            if (!nc) continue;
            x = L8[pk_below(&r, nc)];
            nc = 0; for (size_t i = 0; i < nA8; i++) if (!(A8[i] & (m9 | x))) L8[nc++] = A8[i];
            if (!nc) continue;
            y = L8[pk_below(&r, nc)];
            break;
        }
        u64 U = (u64)FULLQ ^ (m9 | x | y);
        double t0 = cpu_now(); u64 Ff = fast_F(U); double t1 = cpu_now(); u64 Fg = gen_count((u128)U, 3, 0); double t2 = cpu_now();
        cf_t += t1 - t0; cg_t += t2 - t1;
        int good = (Ff == Fg) && Ff >= 1; bad |= !good;
        printf("planted %d: U=%016llx fast %llu generic %llu %s\n", it, (unsigned long long)U, (unsigned long long)Ff,
               (unsigned long long)Fg, good ? "OK" : "MISMATCH");
    }
    /* sampled canonical first blocks, plus one multiplier image of each */
    double sf = 0, sg = 0;
    for (int it = 0; it < nsample; it++) {
        size_t j = (size_t)(((double)it + 0.5) * (double)ncanon / nsample);
        u128 m5 = canon[j];
        int mi = 1 + (int)pk_below(&r, (u64)nmaps - 1);
        u128 im = mimg(mi, m5);
        double t0 = cpu_now(); u64 Ff = fast_F((u64)m5); u64 n9 = last_n9, n8 = last_n8; double t1 = cpu_now();
        u64 Fg = gen_count(m5, 3, 0); double t2 = cpu_now();
        u64 Fi = fast_F((u64)im);
        sf += t1 - t0; sg += t2 - t1;
        int good = (Ff == Fg) && (Ff == Fi) && (last_n9 == n9) && (last_n8 == n8); bad |= !good;
        printf("sample j=%llu mask %016llx orbit %d: n9 %llu n8 %llu fast %llu generic %llu image(u=%d) %llu %s\n",
               (unsigned long long)j, (unsigned long long)(u64)m5, corb[j], (unsigned long long)n9, (unsigned long long)n8,
               (unsigned long long)Ff, (unsigned long long)Fg, units[mi], (unsigned long long)Fi, good ? "OK" : "MISMATCH");
        fflush(stdout);
    }
    printf("cpu per instance: planted fast %.4f generic %.4f; sampled fast %.4f generic %.4f\n", nplant ? cf_t / nplant : 0,
           nplant ? cg_t / nplant : 0, nsample ? sf / nsample : 0, nsample ? sg / nsample : 0);
    printf("V122TEST %s\n", bad ? "FAILED" : "ALL OK");
    fflush(stdout);
    return bad ? 2 : 0;
}

/* ---------------- v122 slice run ---------------- */
static FILE *slog; static size_t cur_j; static u128 cur_m5; static u64 nfam_logged;
static void fam_cb(u64 m9, u64 a, u64 b) {
    u128 bl[4] = {cur_m5, (u128)m9, (u128)a, (u128)b};
    fprintf(slog, "FAMILY j=%llu", (unsigned long long)cur_j);
    printf("FAMILY j=%llu", (unsigned long long)cur_j);
    for (int i = 0; i < 4; i++) { fprintf(slog, " "); fprint_block(slog, bl[i], 0); printf(" "); fprint_block(stdout, bl[i], 0); }
    fprintf(slog, "\n"); printf("\n"); fflush(slog); fflush(stdout);
    FILE *f = fopen(ROOT "results\\cyc_v122_k6.jsonl", "a");
    if (f) {
        fprintf(f, "{\"v\":122,\"k\":6,\"blocks\":[");
        for (int i = 0; i < 4; i++) { if (i) fprintf(f, ","); fprint_block(f, bl[i], 1); }
        fprintf(f, "],\"unused\":[],\"seed\":0,\"nodes\":0,\"seconds\":0}\n");
        fclose(f);
    }
    nfam_logged++;
}
static int mode_v122(int si, int sm, size_t start, size_t maxcount) {
    if (sm < 1 || si < 0 || si >= sm) { fprintf(stderr, "need 0 <= i < m\n"); return 1; }
    setup(122, 6); require122();
    build_maps(); fast_setup();
    double c0 = cpu_now();
    build_canon(5);
    if (orbsum != ntyp_seen) { printf("orbit sum mismatch\n"); return 2; }
    char path[512]; snprintf(path, sizeof path, ROOT "logs\\pk_cycexh_s%dof%d.log", si, sm);
    slog = fopen(path, "a");
    if (!slog) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    size_t j = start; while (j % (size_t)sm != (size_t)si) j++;
    fprintf(slog, "# header v=122 k=6 masks=%llu N0=%llu N5=%llu N8=%llu N9=%llu Nc=%llu orbsum=%llu slice=%d m=%d start=%llu maxcount=%llu setup_cpu=%.2f canon_cpu=%.2f\n",
            (unsigned long long)nu, (unsigned long long)ntypes[0], (unsigned long long)ntypes[5], (unsigned long long)ntypes[8],
            (unsigned long long)ntypes[9], (unsigned long long)ncanon, (unsigned long long)orbsum, si, sm, (unsigned long long)j,
            (unsigned long long)maxcount, c0, cpu_now() - c0);
    fflush(slog);
    printf("canonical type-5 first blocks %llu; slice %d of %d from j=%llu\n", (unsigned long long)ncanon, si, sm, (unsigned long long)j);
    fflush(stdout);
    fcb = fam_cb;
    size_t done = 0; u64 wpairs = 0, wfam = 0, worb = 0; double cs = cpu_now();
    for (; j < ncanon && done < maxcount; j += (size_t)sm, done++) {
        cur_j = j; cur_m5 = canon[j];
        double t0 = cpu_now();
        u64 F = fast_F((u64)canon[j]);
        double t1 = cpu_now();
        fprintf(slog, "B %llu %016llx orbit %d n9 %llu n8 %llu F %llu cpu_ms %.2f\n", (unsigned long long)j,
                (unsigned long long)(u64)canon[j], corb[j], (unsigned long long)last_n9, (unsigned long long)last_n8,
                (unsigned long long)F, (t1 - t0) * 1000);
        fflush(slog);
        worb += (u64)corb[j]; wpairs += (u64)corb[j] * last_n9; wfam += (u64)corb[j] * F;
    }
    fprintf(slog, "# done slice=%d m=%d processed=%llu next_j=%llu search_cpu=%.2f weighted: orbits=%llu pairs59=%llu families=%llu\n",
            si, sm, (unsigned long long)done, (unsigned long long)j, cpu_now() - cs, (unsigned long long)worb,
            (unsigned long long)wpairs, (unsigned long long)wfam);
    fclose(slog);
    printf("slice done: processed %llu first blocks, cpu %.2f, weighted orbits %llu pairs59 %llu families %llu, family lines %llu\n",
           (unsigned long long)done, cpu_now() - cs, (unsigned long long)worb, (unsigned long long)wpairs, (unsigned long long)wfam,
           (unsigned long long)nfam_logged);
    fflush(stdout);
    return 0;
}

/* ---------------- p = 3 perfect families {A, B, B} with a unique-type first block (q <= 64) ----------------
 * Every family has exactly one type-A mask (parity forces the multiset); it is taken canonical under the multipliers
 * (keyed order: largest lowest-missing distance first), then all unordered pairs of type-B masks partitioning the rest:
 * scan the type-B masks whose lowest distance is the lowest remaining one, look the complement up in a hash. */
static int TA, TB;
static u64 *AB; static size_t nAB; static int gsAB[66];
static u64 *HB; static u64 hbmask;
static inline u64 hhb(u64 x) { u64 h = x * 0x9E3779B97F4A7C15ULL; return h ^ (h >> 29); }
static inline int hb_has(u64 y) { u64 p = hhb(y) & hbmask; while (HB[p]) { if (HB[p] == y) return 1; p = (p + 1) & hbmask; } return 0; }
static void pair_setup(int ta, int tb) {
    if (Q > 64 || P != 3 || S != 0 || !EVENV) { fprintf(stderr, "pair mode needs even v, q <= 64, p = 3, s = 0\n"); exit(1); }
    TA = ta; TB = tb;
    if (!ntypes[TA] || !ntypes[TB] || TA == TB) { fprintf(stderr, "need distinct types with masks (%d, %d)\n", TA, TB); exit(1); }
    int cnt[66] = {0}, fill[66];
    for (size_t i = 0; i < nu; i++) if (mtype(um[i]) == TB) cnt[ctz128(um[i])]++;
    int pos = 0; for (int b = 0; b <= Q; b++) { gsAB[b] = pos; if (b < Q) pos += cnt[b]; }
    nAB = (size_t)pos; AB = malloc((nAB + 1) * 8);
    for (int b = 0; b < Q; b++) fill[b] = gsAB[b];
    for (size_t i = 0; i < nu; i++) if (mtype(um[i]) == TB) AB[fill[ctz128(um[i])]++] = (u64)um[i];
    u64 cap = 1; while (cap < 2 * (u64)nAB + 2) cap <<= 1;
    HB = calloc(cap, 8); hbmask = cap - 1;
    if (!AB || !HB) { fprintf(stderr, "malloc failed (pair)\n"); exit(1); }
    for (size_t i = 0; i < nAB; i++) { u64 p = hhb(AB[i]) & hbmask; while (HB[p]) p = (p + 1) & hbmask; HB[p] = AB[i]; }
}
static u64 last_scan;
static void (*pcb)(u64 x, u64 y);
static u64 pair_F(u64 U) {
    u64 R = (u64)FULLQ ^ U; int d = __builtin_ctzll(R);
    u64 F = 0; last_scan = (u64)(gsAB[d + 1] - gsAB[d]);
    for (int t = gsAB[d], te = gsAB[d + 1]; t < te; t++) {
        u64 x = AB[t];
        if (x & U) continue;
        u64 y = R ^ x;
        if (hb_has(y)) { F++; if (pcb) pcb(x, y); }
    }
    return F;
}
/* independent check: all masks of any type inside the complement, all pairs */
static u64 *bl; static size_t blcap;
static u64 brute_pairs(u64 U) {
    u64 R = (u64)FULLQ ^ U; size_t n = 0;
    for (size_t i = 0; i < nu; i++) {
        u64 m = (u64)um[i]; if (m & U) continue;
        if (n == blcap) { blcap = blcap ? 2 * blcap : 4096; bl = realloc(bl, blcap * 8); }
        bl[n++] = m;
    }
    u64 c = 0;
    for (size_t i = 0; i < n; i++) for (size_t j = i + 1; j < n; j++) if (!(bl[i] & bl[j]) && (bl[i] | bl[j]) == R) c++;
    return c;
}
static u64 closure_AB(void) {   /* type-A and type-B masks map to masks of the same type under all multipliers */
    size_t nA = ntypes[TA]; u64 cap = 1; while (cap < 2 * (u64)nA + 2) cap <<= 1;
    u64 *HA = calloc(cap, 8), ham = cap - 1, fails = 0;
    for (size_t i = 0; i < nu; i++) if (mtype(um[i]) == TA) { u64 x = (u64)um[i], p = hhb(x) & ham; while (HA[p]) p = (p + 1) & ham; HA[p] = x; }
    for (size_t i = 0; i < nu; i++) {
        int t = mtype(um[i]); if (t != TA && t != TB) continue;
        for (int mi = 0; mi < nmaps; mi++) {
            u128 y = mimg(mi, um[i]);
            if (mtype(y) != t || pop128(y) != C2) { fails++; continue; }
            if (t == TB) { if (!hb_has((u64)y)) fails++; }
            else { u64 p = hhb((u64)y) & ham; int f = 0; while (HA[p]) { if (HA[p] == (u64)y) { f = 1; break; } p = (p + 1) & ham; } if (!f) fails++; }
        }
    }
    free(HA);
    return fails;
}
static void pair_common(int v, int k, int ta, int tb) {
    want_all = 0; setup(v, k); build_maps(); pair_setup(ta, tb); canon_keyed = 1;
    printf("pair mode (%d,%d): first block type %d (N=%llu), other two blocks type %d (N=%llu), multipliers %d\n", V, K, TA,
           (unsigned long long)ntypes[TA], TB, (unsigned long long)ntypes[TB], nmaps);
    double c0 = cpu_now(); build_canon(TA);
    printf("canonical type-%d first blocks %llu, orbit sum %llu vs N%d %llu: %s (cpu %.2f); orbit sizes:", TA, (unsigned long long)ncanon,
           (unsigned long long)orbsum, TA, (unsigned long long)ntyp_seen, orbsum == ntyp_seen ? "OK" : "MISMATCH", cpu_now() - c0);
    for (int o = 1; o <= nmaps; o++) if (orbhist[o]) printf(" %d:%d", o, orbhist[o]);
    printf("\n"); fflush(stdout);
    if (orbsum != ntyp_seen) exit(2);
}
static int mode_pairtest(int v, int k, int ta, int tb, int nplant, int nsample, u64 seed) {
    pair_common(v, k, ta, tb);
    double c0 = cpu_now(); u64 cf = closure_AB();
    printf("closure of types %d and %d under %d maps: %llu failures (cpu %.2f)\n", TA, TB, nmaps, (unsigned long long)cf, cpu_now() - c0);
    int bad = cf != 0;
    pk_rng r; pk_seed(&r, seed);
    double tf = 0, tb2 = 0;
    for (int it = 0; it < nplant; it++) {
        u64 x, y; size_t nc;
        for (;;) {
            x = AB[pk_below(&r, nAB)]; nc = 0;
            for (size_t i = 0; i < nAB; i++) if (!(AB[i] & x)) { if (nc == blcap) { blcap = blcap ? 2 * blcap : 4096; bl = realloc(bl, blcap * 8); } bl[nc++] = AB[i]; }
            if (nc) { y = bl[pk_below(&r, nc)]; break; }
        }
        u64 U = (u64)FULLQ ^ (x | y);
        double t0 = cpu_now(); u64 Ff = pair_F(U); double t1 = cpu_now(); u64 Fb = brute_pairs(U); double t2 = cpu_now();
        tf += t1 - t0; tb2 += t2 - t1;
        int good = Ff == Fb && Ff >= 1; bad |= !good;
        printf("planted %d: fast %llu brute %llu %s\n", it, (unsigned long long)Ff, (unsigned long long)Fb, good ? "OK" : "MISMATCH");
    }
    double sf = 0, sb = 0;
    for (int it = 0; it < nsample; it++) {
        size_t j = (size_t)(((double)it + 0.5) * (double)ncanon / nsample);
        int mi = 1 + (int)pk_below(&r, (u64)nmaps - 1);
        double t0 = cpu_now(); u64 Ff = pair_F((u64)canon[j]); u64 sc = last_scan; double t1 = cpu_now();
        u64 Fb = brute_pairs((u64)canon[j]); double t2 = cpu_now();
        u64 Fi = pair_F((u64)mimg(mi, canon[j]));
        sf += t1 - t0; sb += t2 - t1;
        int good = Ff == Fb && Ff == Fi; bad |= !good;
        printf("sample j=%llu mask %016llx orbit %d scanned %llu: fast %llu brute %llu image(u=%d) %llu %s\n", (unsigned long long)j,
               (unsigned long long)(u64)canon[j], corb[j], (unsigned long long)sc, (unsigned long long)Ff, (unsigned long long)Fb,
               units[mi], (unsigned long long)Fi, good ? "OK" : "MISMATCH");
    }
    printf("cpu per instance: planted fast %.4f brute %.4f; sampled fast %.5f brute %.4f\n", nplant ? tf / nplant : 0,
           nplant ? tb2 / nplant : 0, nsample ? sf / nsample : 0, nsample ? sb / nsample : 0);
    printf("PAIRTEST %s\n", bad ? "FAILED" : "ALL OK");
    fflush(stdout);
    return bad ? 2 : 0;
}
static FILE *plog; static size_t pcur_j; static u128 pcur_a; static u64 pnfam;
static void pair_fam(u64 x, u64 y) {
    u128 bl3[3] = {pcur_a, (u128)x, (u128)y};
    fprintf(plog, "FAMILY j=%llu", (unsigned long long)pcur_j); printf("FAMILY j=%llu", (unsigned long long)pcur_j);
    for (int i = 0; i < 3; i++) { fprintf(plog, " "); fprint_block(plog, bl3[i], 0); printf(" "); fprint_block(stdout, bl3[i], 0); }
    fprintf(plog, "\n"); printf("\n"); fflush(plog); fflush(stdout);
    char path[512]; snprintf(path, sizeof path, ROOT "results\\cyc_v%d_k%d.jsonl", V, K);
    FILE *f = fopen(path, "a");
    if (f) {
        fprintf(f, "{\"v\":%d,\"k\":%d,\"blocks\":[", V, K);
        for (int i = 0; i < 3; i++) { if (i) fprintf(f, ","); fprint_block(f, bl3[i], 1); }
        fprintf(f, "],\"unused\":[],\"seed\":0,\"nodes\":0,\"seconds\":0}\n");
        fclose(f);
    }
    pnfam++;
}
static int mode_pair(int v, int k, int ta, int tb, int si, int sm, size_t start, size_t maxcount) {
    if (sm < 1 || si < 0 || si >= sm) { fprintf(stderr, "need 0 <= i < m\n"); return 1; }
    double c0 = cpu_now();
    pair_common(v, k, ta, tb);
    char path[512]; snprintf(path, sizeof path, ROOT "logs\\pk_cycexh_v%dk%d_s%dof%d.log", v, k, si, sm);
    plog = fopen(path, "a");
    if (!plog) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    size_t j = start; while (j % (size_t)sm != (size_t)si) j++;
    fprintf(plog, "# header v=%d k=%d masks=%llu NA=%llu NB=%llu TA=%d TB=%d Nc=%llu orbsum=%llu slice=%d m=%d start=%llu setup_cpu=%.2f types=",
            V, K, (unsigned long long)nu, (unsigned long long)ntypes[TA], (unsigned long long)ntypes[TB], TA, TB,
            (unsigned long long)ncanon, (unsigned long long)orbsum, si, sm, (unsigned long long)j, cpu_now() - c0);
    for (int t = 0; t <= C2; t++) if (ntypes[t]) fprintf(plog, "%d:%llu,", t, (unsigned long long)ntypes[t]);
    fprintf(plog, "\n"); fflush(plog);
    pcb = pair_fam;
    size_t done = 0; u64 worb = 0, wfam = 0; double cs = cpu_now();
    for (; j < ncanon && done < maxcount; j += (size_t)sm, done++) {
        pcur_j = j; pcur_a = canon[j];
        double t0 = cpu_now(); u64 F = pair_F((u64)canon[j]); double t1 = cpu_now();
        fprintf(plog, "B %llu %016llx orbit %d scanned %llu x 0 F %llu cpu_ms %.2f\n", (unsigned long long)j, (unsigned long long)(u64)canon[j],
                corb[j], (unsigned long long)last_scan, (unsigned long long)F, (t1 - t0) * 1000);
        fflush(plog);
        worb += (u64)corb[j]; wfam += (u64)corb[j] * F;
    }
    fprintf(plog, "# done slice=%d m=%d processed=%llu next_j=%llu search_cpu=%.2f weighted: orbits=%llu families=%llu\n", si, sm,
            (unsigned long long)done, (unsigned long long)j, cpu_now() - cs, (unsigned long long)worb, (unsigned long long)wfam);
    fclose(plog);
    printf("slice done: processed %llu first blocks, cpu %.2f, weighted orbits %llu families %llu, family lines %llu\n",
           (unsigned long long)done, cpu_now() - cs, (unsigned long long)worb, (unsigned long long)wfam, (unsigned long long)pnfam);
    fflush(stdout);
    return 0;
}

/* ---------------- p = 2 perfect families, streaming (no mask storage) ----------------
 * A perfect family is {m, FULL ^ m}; exactly one of the two masks contains distance 1. Every class whose mask m
 * contains distance 1 (and whose complement has an admissible parity type, for even v) is tested: is the complement
 * realised by some k-set containing 0 (small backtracking restricted to the complement's distances)? Slices split the
 * pairs (a_1, a_2) of the enumeration pseudo-randomly; families are identified by the distance-1 mask. */
static int admissible_type[130];
static u64 st_classes, st_bit1, st_queries, st_fams, st_rnodes, st_typecnt[130];
static int rp[MAXK]; static u128 rc;
static FILE *tlog;
static u128 *fam_m; static size_t nfam_m, capfam;
static int rdfs(int j, u128 used, int maxgap) {   /* canonical gap form only (as enum_rec): 2k-fold less work */
    st_rnodes++;
    if (j == K) return 1;   /* C(k,2) distinct distances, all inside rc: the realised mask is rc */
    for (int a = rp[j - 1] + 1; a < V; a++) {
        int g = a - rp[j - 1], mg = g > maxgap ? g : maxgap;
        if (mg >= V - a) break;                      /* wrap gap must stay the largest */
        if (j + 1 == K && rp[1] >= g) continue;      /* first gap < last listed gap */
        int d0 = a < V - a ? a : V - a;
        u128 b0 = (u128)1 << (d0 - 1);
        if (!(rc & b0) || (used & b0)) continue;
        u128 nu2 = used | b0; int ok = 1;
        for (int i = 1; i < j; i++) {
            int d = a - rp[i]; if (V - d < d) d = V - d;
            u128 b = (u128)1 << (d - 1);
            if (!(rc & b) || (nu2 & b)) { ok = 0; break; }
            nu2 |= b;
        }
        if (!ok) continue;
        rp[j] = a;
        if (rdfs(j + 1, nu2, mg)) return 1;
    }
    return 0;
}
static void two_cb(u128 m) {
    st_classes++; st_typecnt[mtype(m)]++;
    if (!(m & 1)) return;
    st_bit1++;
    u128 c = FULLQ ^ m;
    if (EVENV && !admissible_type[mtype(c)]) return;
    st_queries++;
    rc = c; rp[0] = 0;
    if (!rdfs(1, 0, 0)) return;
    for (size_t i = 0; i < nfam_m; i++) if (fam_m[i] == m) return;   /* same mask from another class */
    if (nfam_m == capfam) { capfam = capfam ? 2 * capfam : 1024; fam_m = realloc(fam_m, capfam * sizeof(u128)); }
    fam_m[nfam_m++] = m; st_fams++;
    FILE *outs[2] = {tlog, stdout};
    for (int o = 0; o < 2; o++) {
        fprintf(outs[o], "FAMILY m=%016llx%016llx {", (unsigned long long)(u64)(m >> 64), (unsigned long long)(u64)m);
        for (int i = 0; i < K; i++) fprintf(outs[o], i ? ",%d" : "%d", pts[i]);
        fprintf(outs[o], "} {");
        for (int i = 0; i < K; i++) fprintf(outs[o], i ? ",%d" : "%d", rp[i]);
        fprintf(outs[o], "}\n"); fflush(outs[o]);
    }
    char path[512]; snprintf(path, sizeof path, ROOT "results\\cyc_v%d_k%d.jsonl", V, K);
    FILE *f = fopen(path, "a");
    if (f) {
        fprintf(f, "{\"v\":%d,\"k\":%d,\"blocks\":[[", V, K);
        for (int i = 0; i < K; i++) fprintf(f, i ? ",%d" : "%d", pts[i]);
        fprintf(f, "],[");
        for (int i = 0; i < K; i++) fprintf(f, i ? ",%d" : "%d", rp[i]);
        fprintf(f, "]],\"unused\":[],\"seed\":0,\"nodes\":0,\"seconds\":0}\n");
        fclose(f);
    }
}
static int mode_two(int v, int k, int si, int smn) {
    V = v; K = k;
    if (K < 3 || K > MAXK || V < 2 * K || V > 255) { fprintf(stderr, "bad v/k\n"); return 1; }
    Q = (V - 1) / 2; C2 = K * (K - 1) / 2; P = Q / C2; S = Q - P * C2; EVENV = (V % 2 == 0);
    if (P != 2 || S != 0 || Q > 127) { fprintf(stderr, "two mode needs p = 2 and s = 0 (got p=%d s=%d)\n", P, S); return 1; }
    if (smn < 1 || si < 0 || si >= smn) { fprintf(stderr, "need 0 <= i < m\n"); return 1; }
    FULLQ = ((u128)1 << Q) - 1;
    ODDB = 0; for (int b = 0; b < Q; b += 2) ODDB |= (u128)1 << b;
    for (int a = 0; a <= K; a++) admissible_type[a * (K - a)] = 1;
    sl_i = si; sl_m = smn; stream_cb = two_cb;
    char path[512]; snprintf(path, sizeof path, ROOT "logs\\pk_cycexh_two_v%dk%d_s%dof%d.log", V, K, si, smn);
    tlog = fopen(path, "a");
    if (!tlog) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    fprintf(tlog, "# start v=%d k=%d q=%d slice=%d m=%d\n", V, K, Q, si, smn); fflush(tlog);
    double c0 = cpu_now();
    pts[0] = 0; nblk = 0; enum_rec(1, 0, 0);
    double cs = cpu_now() - c0;
    FILE *outs[2] = {tlog, stdout};
    for (int o = 0; o < 2; o++) {
        fprintf(outs[o], "# done v=%d k=%d slice=%d m=%d classes=%llu with_d1=%llu queries=%llu realise_nodes=%llu families=%llu cpu=%.2f types=",
                V, K, si, smn, (unsigned long long)st_classes, (unsigned long long)st_bit1, (unsigned long long)st_queries,
                (unsigned long long)st_rnodes, (unsigned long long)st_fams, cs);
        for (int t = 0; t <= C2; t++) if (st_typecnt[t]) fprintf(outs[o], "%d:%llu,", t, (unsigned long long)st_typecnt[t]);
        fprintf(outs[o], "\n"); fflush(outs[o]);
    }
    fclose(tlog);
    return 0;
}

int main(int argc, char **argv) {
    pk_low_priority();
    if (argc >= 6 && !strcmp(argv[1], "two")) return mode_two(atoi(argv[2]), atoi(argv[3]), atoi(argv[4]), atoi(argv[5]));
    if (argc >= 8 && !strcmp(argv[1], "pair"))
        return mode_pair(atoi(argv[2]), atoi(argv[3]), atoi(argv[4]), atoi(argv[5]), atoi(argv[6]), atoi(argv[7]),
                         argc > 8 ? (size_t)strtoull(argv[8], 0, 10) : 0, argc > 9 ? (size_t)strtoull(argv[9], 0, 10) : (size_t)-1);
    if (argc >= 9 && !strcmp(argv[1], "pairtest"))
        return mode_pairtest(atoi(argv[2]), atoi(argv[3]), atoi(argv[4]), atoi(argv[5]), atoi(argv[6]), atoi(argv[7]), strtoull(argv[8], 0, 10));
    if (argc >= 4 && !strcmp(argv[1], "count")) return mode_count(atoi(argv[2]), atoi(argv[3]));
    if (argc >= 5 && !strcmp(argv[1], "v122test")) return mode_v122test(atoi(argv[2]), atoi(argv[3]), strtoull(argv[4], 0, 10));
    if (argc >= 4 && !strcmp(argv[1], "v122"))
        return mode_v122(atoi(argv[2]), atoi(argv[3]), argc > 4 ? (size_t)strtoull(argv[4], 0, 10) : 0,
                         argc > 5 ? (size_t)strtoull(argv[5], 0, 10) : (size_t)-1);
    fprintf(stderr, "usage: pk_cyc_exh count v k | v122test nplant nsample seed | v122 i m [start [maxcount]]\n");
    return 1;
}
