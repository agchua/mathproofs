/* pk_cyc.c - randomised search for cyclic difference packings (stage 1, extended in stage 3).
 * usage: pk_cyc.exe v k seed seconds [out.jsonl [cpu_seconds [max_witnesses]]]
 *   seconds: wall limit from program start (search gets at least seconds/5 after enumeration);
 *   cpu_seconds: CPU limit for the search phase (0 = none); max_witnesses: stop after this many distinct
 *   witnesses (default 20, 1 = stop at the first witness).
 *   seconds == 0: enumerate base blocks only (used by check_enum.py); with a file argument, also check that every
 *   block of every line of that jsonl with this (v,k) is among the enumerated classes and masks.
 * usage: pk_cyc.exe est v k stride [offset]
 *   estimate enumeration size/time/memory from a systematic sample of the first gap a_1 (every stride-th value).
 * Blocks are k-subsets of Z_v; distance of a,b = min((a-b) mod v, (b-a) mod v).
 * Valid family: every distance used at most once, and v/2 never used (v even).
 * q = (v-1)/2 usable distances (bits 0..q-1 of a 128-bit mask, so v <= 257), p = q / C(k,2) blocks,
 * s = q - p*C(k,2) holes.
 */
#include "pk.h"

#define MAXK 16
#define MAXP 32
#define MAXW 20
#define BUDGET 2000000ULL

typedef struct { u128 m; u8 pts[MAXK]; } blk_t;

/* not in pk.h: ucrt strstr; kernel32 process CPU time and memory counters */
char *strstr(const char *haystack, const char *needle);
int __stdcall GetProcessTimes(void *process, u64 *creation, u64 *exit_t, u64 *kernel, u64 *user);
typedef struct { u32 cb, PageFaultCount; size_t PeakWorkingSetSize, WorkingSetSize, QuotaPeakPagedPoolUsage, QuotaPagedPoolUsage,
                 QuotaPeakNonPagedPoolUsage, QuotaNonPagedPoolUsage, PagefileUsage, PeakPagefileUsage; } pk_pmc;
int __stdcall K32GetProcessMemoryInfo(void *process, pk_pmc *counters, u32 cb);
static double cpu_now(void) { u64 c, e, k, u; if (!GetProcessTimes(GetCurrentProcess(), &c, &e, &k, &u)) return -1; return (double)(k + u) * 1e-7; }
static double peak_mb(void) { pk_pmc m; memset(&m, 0, sizeof m); m.cb = sizeof m; if (!K32GetProcessMemoryInfo(GetCurrentProcess(), &m, sizeof m)) return -1; return (double)m.PeakPagefileUsage / 1048576.0; }

static int V, K, Q, P, S, C2, EVENV;
static blk_t *blks; static size_t nblk; static int store;
static int pts[MAXK];
static int est_stride = 1, est_off = 0; static u64 enodes;

static inline int ctz128(u128 x) { u64 lo = (u64)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(x >> 64)); }
static inline int pop128(u128 x) { return __builtin_popcountll((u64)x) + __builtin_popcountll((u64)(x >> 64)); }

static void addblk(u128 m) {
    if (store) {
        blks[nblk].m = m;
        memset(blks[nblk].pts, 0, sizeof blks[nblk].pts);
        if (pts[K - 1] > 255) { fprintf(stderr, "point > 255\n"); exit(1); } /* cannot happen: wrap gap >= v/k */
        for (int i = 0; i < K; i++) blks[nblk].pts[i] = (u8)pts[i];
    }
    nblk++;
}

/* pts[0..j-1] placed (pts[0] = 0). Canonical representative: the wrap gap v - a_{k-1}
 * is the strictly largest gap, and first gap a_1 < last listed gap a_{k-1} - a_{k-2}. */
static void enum_rec(int j, u128 mask, int maxgap) {
    int last = pts[j - 1];
    for (int a = last + 1; a < V; a++) {
        int g = a - last;
        int mg = g > maxgap ? g : maxgap;
        if (mg >= V - a) break; /* wrap gap would not be the largest */
        if (j == 2 && est_stride > 1 && /* estimate mode: pseudo-random sample of the pairs (a_1, a_2) */
            (int)((((u64)pts[1] * 1000003u + (u64)a) * 0x9E3779B97F4A7C15ULL >> 40) % (u64)est_stride) != est_off) continue;
        u128 nm = mask; int ok = 1;
        for (int i = 0; i < j; i++) {
            int d = a - pts[i]; if (V - d < d) d = V - d;
            if (EVENV && 2 * d == V) { ok = 0; break; }
            u128 bit = (u128)1 << (d - 1);
            if (nm & bit) { ok = 0; break; }
            nm |= bit;
        }
        if (!ok) continue;
        pts[j] = a; enodes++;
        if (j + 1 == K) {
            if (pts[1] - pts[0] < g) addblk(nm);
        } else enum_rec(j + 1, nm, mg);
    }
}
/* two passes: count, then allocate exactly and store (keeps peak memory at the final size) */
static void enumerate(void) {
    pts[0] = 0;
    store = 0; nblk = 0; enum_rec(1, 0, 0);
    size_t n = nblk;
    blks = malloc((n + 1) * sizeof(blk_t));
    if (!blks) { fprintf(stderr, "malloc failed for %llu blocks (%.0f MB)\n", (unsigned long long)n, (n + 1) * sizeof(blk_t) / 1048576.0); exit(1); }
    store = 1; nblk = 0; enum_rec(1, 0, 0);
    if (nblk != n) { fprintf(stderr, "enumeration pass mismatch\n"); exit(1); }
}

static int cmp_blk(const void *x, const void *y) {
    u128 a = ((const blk_t *)x)->m, b = ((const blk_t *)y)->m;
    return a < b ? -1 : a > b;
}

/* ---- search state ---- */
static u128 *um; static u8 *upts; static size_t nu;  /* unique masks sorted by value, + one block each */
static u128 *lvl[MAXP + 2]; static size_t lvcap[MAXP + 2]; static int *gs[MAXP + 2]; /* per-level lists by lowest bit */
static u128 chosen[MAXP]; static int holes[64]; static int nholes;
static u64 nodes, budget_end; static int abort_flag, found_flag, timeup, maxl, maxw = MAXW;
static double tstart, tend, tfirst = -1, cfirst = -1, cpulim, cpuend;
static pk_rng R; static u64 seed;
static const char *outpath;
static u128 wit[MAXW][MAXP]; static int nw;
static int gbest = -1, gbest_nh, gbesth[64]; static u128 gbestU, gbestc[MAXP];

static int cmp_u128(const void *x, const void *y) { u128 a = *(const u128 *)x, b = *(const u128 *)y; return a < b ? -1 : a > b; }

static const u8 *find_pts(u128 m) {
    size_t lo = 0, hi = nu;
    while (lo < hi) { size_t mid = (lo + hi) / 2; if (um[mid] < m) lo = mid + 1; else hi = mid; }
    if (lo < nu && um[lo] == m) return upts + lo * K;
    return 0;
}

static void record(u128 U) {
    u128 s[MAXP];
    for (int i = 0; i < P; i++) s[i] = chosen[i];
    qsort(s, P, sizeof(u128), cmp_u128);
    for (int w = 0; w < nw; w++) if (memcmp(wit[w], s, P * sizeof(u128)) == 0) return;
    memcpy(wit[nw++], s, P * sizeof(u128));
    double t = pk_now() - tstart;
    if (tfirst < 0) { tfirst = t; cfirst = cpu_now(); }
    printf("WITNESS %d at %.2f s (cpu %.2f s), nodes %llu:", nw, t, cpu_now(), (unsigned long long)nodes);
    for (int i = 0; i < P; i++) {
        const u8 *pp = find_pts(s[i]);
        printf(" {");
        for (int j = 0; j < K; j++) printf(j ? ",%d" : "%d", pp[j]);
        printf("}");
    }
    printf(" unused:");
    for (int b = 0; b < Q; b++) if (!((U >> b) & 1)) printf(" %d", b + 1);
    for (int i = 0; i < nholes; i++) printf(" %d", holes[i] + 1);
    printf("\n"); fflush(stdout);
    if (outpath) {
        FILE *f = fopen(outpath, "a");
        if (!f) { fprintf(stderr, "cannot open %s\n", outpath); return; }
        fprintf(f, "{\"v\":%d,\"k\":%d,\"blocks\":[", V, K);
        for (int i = 0; i < P; i++) {
            const u8 *pp = find_pts(s[i]);
            fprintf(f, i ? ",[" : "[");
            for (int j = 0; j < K; j++) fprintf(f, j ? ",%d" : "%d", pp[j]);
            fprintf(f, "]");
        }
        /* unused = declared holes plus any distance still uncovered */
        int un[64], nun = 0;
        for (int i = 0; i < nholes; i++) un[nun++] = holes[i] + 1;
        for (int b = 0; b < Q; b++) if (!((U >> b) & 1)) un[nun++] = b + 1;
        for (int i = 1; i < nun; i++) for (int j = i; j > 0 && un[j - 1] > un[j]; j--) { int t2 = un[j]; un[j] = un[j - 1]; un[j - 1] = t2; }
        fprintf(f, "],\"unused\":[");
        for (int i = 0; i < nun; i++) fprintf(f, i ? ",%d" : "%d", un[i]);
        fprintf(f, "],\"seed\":%llu,\"nodes\":%llu,\"seconds\":%.3f}\n", (unsigned long long)seed, (unsigned long long)nodes, t);
        fclose(f);
    }
}

/* ---- check mode (seconds == 0, file given): every block of every line with this (v,k) in a jsonl file of
 * {"v":..,"k":..,"blocks":[[..],..]} must have its canonical gap form among the enumerated classes and its
 * mask among the distinct masks. ---- */
static int parse_int_after(const char *s, const char *key, int *val) {
    const char *p = s; size_t kl = strlen(key);
    for (; *p; p++) if (strncmp(p, key, kl) == 0) { *val = atoi(p + kl); return 1; }
    return 0;
}
static void check_controls(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { printf("check: cannot open %s\n", path); return; }
    static char line[1 << 16];
    int nlines = 0, nb = 0, nclass_ok = 0, nmask_ok = 0;
    while (fgets(line, sizeof line, f)) {
        int lv, lk;
        if (!parse_int_after(line, "\"v\":", &lv) || !parse_int_after(line, "\"k\":", &lk) || lv != V || lk != K) continue;
        const char *p = strstr(line, "\"blocks\":"); if (!p) continue;
        p = strchr(p, '['); if (!p) continue; p++;
        nlines++;
        for (;;) {
            while (*p && *p != '[' && *p != ']') p++;
            if (*p != '[') break;
            p++;
            int x[MAXK + 2], n = 0;
            while (*p && *p != ']') {
                if (*p >= '0' && *p <= '9') { int val = 0; while (*p >= '0' && *p <= '9') val = val * 10 + (*p++ - '0'); if (n < MAXK + 1) x[n++] = val % V; }
                else p++;
            }
            if (*p == ']') p++;
            nb++;
            if (n != K) { printf("check: block %d has %d points\n", nb, n); continue; }
            for (int i = 1; i < n; i++) for (int j = i; j > 0 && x[j - 1] > x[j]; j--) { int t = x[j]; x[j] = x[j - 1]; x[j - 1] = t; }
            u128 m = 0; int ok = 1;
            for (int i = 0; i < K; i++) for (int j = i + 1; j < K; j++) {
                int d = x[j] - x[i]; if (V - d < d) d = V - d;
                if (d == 0 || (EVENV && 2 * d == V) || ((m >> (d - 1)) & 1)) ok = 0; else m |= (u128)1 << (d - 1);
            }
            if (!ok) { printf("check: block %d invalid\n", nb); continue; }
            int g[MAXK], h[MAXK], jm = 0;
            for (int i = 0; i < K; i++) { g[i] = (i + 1 < K ? x[i + 1] : x[0] + V) - x[i]; if (g[i] > g[jm]) jm = i; }
            for (int i = 0; i < K; i++) h[i] = g[(jm + 1 + i) % K];  /* largest gap last */
            if (h[0] > h[K - 2]) for (int i = 0, j = K - 2; i < j; i++, j--) { int t = h[i]; h[i] = h[j]; h[j] = t; }
            u8 c[MAXK] = {0}; c[0] = 0; for (int i = 1; i < K; i++) c[i] = (u8)(c[i - 1] + h[i - 1]);
            size_t lo = 0, hi = nblk;
            while (lo < hi) { size_t mid = (lo + hi) / 2; if (blks[mid].m < m) lo = mid + 1; else hi = mid; }
            int found_c = 0;
            for (size_t i = lo; i < nblk && blks[i].m == m; i++) if (memcmp(blks[i].pts, c, K * sizeof(u8)) == 0) found_c = 1;
            int found_m = find_pts(m) != 0;
            nclass_ok += found_c; nmask_ok += found_m;
            if (!found_c || !found_m) printf("check: block %d NOT FOUND (class %d mask %d)\n", nb, found_c, found_m);
        }
    }
    fclose(f);
    printf("check %s: lines %d blocks %d class_found %d mask_found %d %s\n", path, nlines, nb, nclass_ok, nmask_ok,
           (nb && nclass_ok == nb && nmask_ok == nb) ? "ALL FOUND" : "PROBLEM");
    fflush(stdout);
}

static void dfs(int l, u128 U, int h) {
    nodes++;
    if (l > maxl) {
        maxl = l;
        if (l > gbest && l < P) { /* diagnostics only: remember the first deepest partial packing */
            gbest = l; gbestU = U; gbest_nh = nholes;
            memcpy(gbestc, chosen, sizeof(u128) * (size_t)l); memcpy(gbesth, holes, sizeof(int) * (size_t)nholes);
        }
    }
    if (l == P) { record(U); found_flag = 1; return; }
    if (nodes >= budget_end) { abort_flag = 1; return; }
    if ((nodes & 0x3FF) == 0 && (pk_now() > tend || (cpulim > 0 && cpu_now() > cpuend))) { abort_flag = 1; timeup = 1; return; }
    int d = ctz128(~U);
    const int *pg = gs[l];
    int a = pg[d], nopt = pg[d + 1] - a;
    int hpos = h > 0 ? (int)pk_below(&R, (u64)nopt + 1) : -1; /* random position of the "d unused" option */
    for (int i = 0; i <= nopt; i++) {
        if (i == hpos) {
            holes[nholes++] = d;
            dfs(l, U | ((u128)1 << d), h - 1);
            nholes--;
            if (abort_flag || found_flag) return;
        }
        if (i == nopt) break;
        u128 m = lvl[l][a + i];
        u128 NU = U | m;
        if (!lvl[l + 1]) { /* child lists start small and grow with what the filter keeps */
            lvcap[l + 1] = 4096 < nu + 1 ? 4096 : nu + 1; lvl[l + 1] = malloc(lvcap[l + 1] * sizeof(u128));
            if (!lvl[l + 1]) { fprintf(stderr, "malloc failed\n"); exit(1); }
        }
        const u128 *src = lvl[l]; u128 *dst = lvl[l + 1]; int *cg = gs[l + 1];
        size_t lim = lvcap[l + 1] - 1;
        int n = 0;
        for (int g = 0; g <= d; g++) cg[g] = 0;
        for (int g = d + 1; g < Q; g++) {
            cg[g] = n;
            int e = pg[g + 1];
            for (int t = pg[g]; t < e; t++) {
                u128 x = src[t]; dst[n] = x; n += ((x & NU) == 0);
                if ((size_t)n >= lim) { /* grow, keeping what is already filtered */
                    size_t nc = lvcap[l + 1] * 2; if (nc > nu + 1) nc = nu + 1;
                    u128 *np = realloc(lvl[l + 1], nc * sizeof(u128));
                    if (!np) { fprintf(stderr, "realloc failed (level %d)\n", l + 1); exit(1); }
                    lvl[l + 1] = dst = np; lvcap[l + 1] = nc; lim = nc - 1;
                }
            }
        }
        cg[Q] = n;
        chosen[l] = m;
        dfs(l + 1, NU, h);
        if (abort_flag || found_flag) return;
    }
}

static int setup_params(void) {
    if (K < 3 || K > MAXK || V < 2 * K) { fprintf(stderr, "bad k/v (need 3 <= k <= %d, v >= 2k)\n", MAXK); return 1; }
    if (V > 257) { fprintf(stderr, "v=%d too large: q=(v-1)/2=%d distances do not fit the 128-bit mask (need v <= 257)\n", V, (V - 1) / 2); return 1; }
    Q = (V - 1) / 2; C2 = K * (K - 1) / 2; P = Q / C2; S = Q - P * C2; EVENV = (V % 2 == 0);
    if (P > MAXP || P < 1) { fprintf(stderr, "p=%d out of range (1..%d)\n", P, MAXP); return 1; }
    return 0;
}

static double lg2(double x) { double r = 0; while (x >= 2) { x /= 2; r += 1; } return r + (x - 1); }

/* estimate mode: systematic sample of the first gap */
static int mode_est(int argc, char **argv) {
    V = atoi(argv[2]); K = atoi(argv[3]); est_stride = atoi(argv[4]); est_off = argc > 5 ? atoi(argv[5]) : 0;
    if (setup_params()) return 1;
    if (est_stride < 1) est_stride = 1;
    est_off %= est_stride;
    double c0 = cpu_now();
    pts[0] = 0; store = 0; nblk = 0; enum_rec(1, 0, 0);
    double c1 = cpu_now();
    size_t n = nblk;
    blks = malloc((n + 1) * sizeof(blk_t));
    if (!blks) { fprintf(stderr, "malloc failed\n"); return 1; }
    store = 1; nblk = 0; enum_rec(1, 0, 0);
    double c2 = cpu_now();
    qsort(blks, nblk, sizeof(blk_t), cmp_blk);
    double c3 = cpu_now();
    double N = (double)n * est_stride;
    double tsort = n > 1 ? (c3 - c2) * (N * lg2(N)) / ((double)n * lg2((double)n)) : 0;
    double tenum = 2 * (c1 - c0) * est_stride + tsort;   /* two passes + sort */
    double per = 32.0 + 2.0 * K;                          /* peak during dedupe: block array + points */
    double search = 16.0 + 2.0 * K + 16.0 * (K == 5 ? 1.8 : K == 6 ? 1.15 : 1.05);  /* masks + points + level lists */
    double bpm = per > search ? per : search;
    printf("EST v=%d k=%d q=%d p=%d s=%d stride=%d offset=%d sample_classes %llu est_classes %.0f sample_cpu %.2f "
           "est_enum_cpu %.1f est_enum_nodes %.3g est_peak_MB %.0f (%.0f bytes/class) sample_peak_MB %.0f\n", V, K, Q, P, S, est_stride, est_off,
           (unsigned long long)n, N, c3 - c0, tenum, (double)enodes / 2 * est_stride, N * bpm / 1048576.0 + 30, bpm, peak_mb());
    fflush(stdout);
    return 0;
}

int main(int argc, char **argv) {
    pk_low_priority();
    if (argc >= 5 && !strcmp(argv[1], "est")) return mode_est(argc, argv);
    if (argc < 5) { fprintf(stderr, "usage: pk_cyc v k seed seconds [out.jsonl [cpu_seconds [max_witnesses]]] | pk_cyc est v k stride [offset]\n"); return 1; }
    V = atoi(argv[1]); K = atoi(argv[2]); seed = strtoull(argv[3], 0, 10); double secs = atof(argv[4]);
    outpath = argc > 5 && argv[5][0] && strcmp(argv[5], "-") ? argv[5] : 0; /* "-" = no output file */
    cpulim = argc > 6 ? atof(argv[6]) : 0;
    if (argc > 7) { maxw = atoi(argv[7]); if (maxw < 1) maxw = 1; if (maxw > MAXW) maxw = MAXW; }
    if (setup_params()) return 1;
    printf("v=%d k=%d q=%d C(k,2)=%d p=%d s=%d seed=%llu seconds=%.0f cpu_limit=%.0f max_witnesses=%d\n", V, K, Q, C2, P, S,
           (unsigned long long)seed, secs, cpulim, maxw);
    double t0 = pk_now();
    tstart = t0;

    /* ---- enumeration ---- */
    enumerate();
    qsort(blks, nblk, sizeof(blk_t), cmp_blk);
    nu = 0;
    if (secs <= 0) { /* check mode keeps the full class list in blks */
        um = malloc((nblk + 1) * sizeof(u128)); upts = malloc((nblk + 1) * K * sizeof(u8));
        if (!um || !upts) { fprintf(stderr, "malloc failed\n"); return 1; }
        for (size_t i = 0; i < nblk; i++) {
            if (nu && um[nu - 1] == blks[i].m) continue;
            um[nu] = blks[i].m; memcpy(upts + nu * K, blks[i].pts, K * sizeof(u8)); nu++;
        }
    } else { /* dedupe in place, then compact the masks inside the block array (peak 32 + 2k bytes per class) */
        for (size_t i = 0; i < nblk; i++) if (!nu || blks[i].m != blks[nu - 1].m) blks[nu++] = blks[i];
        upts = malloc((nu + 1) * K * sizeof(u8));
        if (!upts) { fprintf(stderr, "malloc failed\n"); return 1; }
        for (size_t i = 0; i < nu; i++) memcpy(upts + i * K, blks[i].pts, K * sizeof(u8));
        um = (u128 *)(void *)blks;
        for (size_t i = 0; i < nu; i++) memmove(&um[i], &blks[i].m, sizeof(u128)); /* writes at 16i <= reads at 32i */
        blks = 0;
        u128 *shr = realloc(um, (nu + 1) * sizeof(u128)); if (shr) um = shr;
    }
    double tenum = pk_now() - t0, cenum = cpu_now();
    printf("classes %llu distinct_masks %llu enum_seconds %.3f enum_cpu %.3f peak_MB %.0f\n", (unsigned long long)nblk,
           (unsigned long long)nu, tenum, cenum, peak_mb());
    if (EVENV) {
        u128 odd = 0; /* bit b <-> distance b+1; odd distance <-> b even */
        for (int b = 0; b < Q; b += 2) odd |= (u128)1 << b;
        u64 ph[130] = {0};
        for (size_t i = 0; i < nu; i++) ph[pop128(um[i] & odd)]++;
        printf("parity types (odd distances: masks):");
        for (int c = 0; c <= C2; c++) if (ph[c]) printf(" %d:%llu", c, (unsigned long long)ph[c]);
        printf("\n");
    }
    fflush(stdout);
    if (secs <= 0) { if (outpath) check_controls(outpath); return 0; }

    /* ---- level 0: masks grouped by lowest set bit ---- */
    for (int l = 0; l <= P; l++) {
        gs[l] = malloc((Q + 2) * sizeof(int)); lvl[l] = 0; lvcap[l] = 0;
        if (!gs[l]) { fprintf(stderr, "malloc failed\n"); return 1; }
    }
    lvl[0] = malloc((nu + 1) * sizeof(u128)); lvcap[0] = nu + 1;
    if (!lvl[0]) { fprintf(stderr, "malloc failed\n"); return 1; }
    {
        int cnt[130] = {0};
        for (size_t i = 0; i < nu; i++) cnt[ctz128(um[i])]++;
        int pos = 0;
        for (int b = 0; b <= Q; b++) { gs[0][b] = pos; pos += b < Q ? cnt[b] : 0; }
        int fill[130]; for (int b = 0; b < Q; b++) fill[b] = gs[0][b];
        for (size_t i = 0; i < nu; i++) lvl[0][fill[ctz128(um[i])]++] = um[i];
        printf("group sizes by lowest distance:");
        for (int b = 0; b < Q && b < 12; b++) printf(" %d:%d", b + 1, cnt[b]);
        printf(" ...\n"); fflush(stdout);
    }

    pk_seed(&R, seed);
    /* wall limit: `seconds` counted from program start, but the search always gets at least seconds/5 after the
     * enumeration. CPU limit (6th arg) for the search phase. All reported search times start after the enumeration. */
    tstart = pk_now();
    tend = t0 + secs; if (tend < tstart + 0.2 * secs) tend = tstart + 0.2 * secs;
    cpuend = cenum + cpulim;
    u64 restarts = 0, hist[MAXP + 2] = {0};
    int exhausted = 0;
    double tnext = pk_now() + 30;
    while (!timeup && nw < maxw) {
        for (int b = 0; b < Q; b++) { /* shuffle inside each lowest-bit group */
            int a = gs[0][b], n = gs[0][b + 1] - a;
            for (int i = n - 1; i > 0; i--) { int j = (int)pk_below(&R, (u64)i + 1); u128 t = lvl[0][a + i]; lvl[0][a + i] = lvl[0][a + j]; lvl[0][a + j] = t; }
        }
        maxl = 0; abort_flag = 0; found_flag = 0; nholes = 0;
        budget_end = nodes + BUDGET;
        dfs(0, 0, S);
        restarts++; hist[maxl]++;
        if (!abort_flag && !found_flag) { exhausted = 1; break; }
        double now = pk_now();
        if (now > tend || (cpulim > 0 && cpu_now() > cpuend)) break;
        if (now > tnext) {
            int best = 0; for (int i = 0; i <= P; i++) if (hist[i]) best = i;
            printf("progress search %.0f s (cpu %.2f s): restarts %llu nodes %llu best %d witnesses %d\n", now - tstart, cpu_now() - cenum,
                   (unsigned long long)restarts, (unsigned long long)nodes, best, nw);
            fflush(stdout); tnext = now + 30;
        }
    }
    double el = pk_now() - t0, ss = pk_now() - tstart, cs = cpu_now() - cenum;
    printf("done: restarts %llu nodes %llu seconds %.2f search_seconds %.2f nodes_per_sec %.0f search_cpu %.2f nodes_per_cpu_sec %.0f"
           " witnesses %d first_witness_s %.2f first_witness_cpu %.2f%s\n",
           (unsigned long long)restarts, (unsigned long long)nodes, el, ss, nodes / (ss > 1e-9 ? ss : 1e-9),
           cs, nodes / (cs > 1e-3 ? cs : 1e-3), nw, tfirst, cfirst >= 0 ? cfirst - cenum : -1.0, exhausted ? " SEARCH_TREE_EXHAUSTED" : "");
    printf("max-blocks histogram over restarts:");
    for (int i = 0; i <= P; i++) printf(" %d:%llu", i, (unsigned long long)hist[i]);
    printf("\n");
    if (gbest >= 0 && nw == 0) {
        int nun = 0, nodd = 0;
        printf("deepest partial (first found): %d blocks", gbest);
        for (int i = 0; i < gbest; i++) {
            const u8 *pp = find_pts(gbestc[i]);
            printf(" {"); for (int j = 0; j < K; j++) printf(j ? ",%d" : "%d", pp[j]); printf("}");
        }
        printf(" declared unused:"); for (int i = 0; i < gbest_nh; i++) printf(" %d", gbesth[i] + 1);
        printf(" uncovered:");
        for (int b = 0; b < Q; b++) if (!((gbestU >> b) & 1)) { printf(" %d", b + 1); nun++; nodd += (b % 2 == 0); }
        printf(" (%d uncovered, %d odd)\n", nun, nodd);
    }
    printf("peak_MB %.0f\n", peak_mb());
    fflush(stdout);
    return 0;
}
