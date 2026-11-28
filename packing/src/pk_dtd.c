/* pk_dtd.c - stage 2: exact top-down search for (n,k)-difference triangle sets of scope <= M.
 *
 * usage: pk_dtd.exe find  n k M seed cpu_seconds [out.jsonl]   randomised DFS with restarts
 *        pk_dtd.exe count n k M [slice i m]                     complete deterministic search
 *        pk_dtd.exe repair n k M fixed.json r [count|first]     complete search for r rulers added to the fixed
 *            rulers in fixed.json ({"rulers":[[...],...]}); n = fixed + r; holes = M - n*k(k+1)/2. The fixed
 *            rulers' differences are simply pre-settled values; the argument below is unchanged (a value used
 *            by a fixed ruler can never be a difference of a new ruler). env PK_CPU, PK_WALL, PK_OUT, PK_MAXOUT.
 * env:   PK_BUDGET (find: nodes per restart, default 1000000), PK_WALL (wall cap, s), PK_CPU (count: CPU cap, s),
 *        PK_OUT (count: write solutions as jsonl), PK_MAXOUT (count: max solutions written, default 10000),
 *        PK_SLICED (count: slice depth, default 6), PK_HALL (1 = Hall-type prune on (default), 0 = off),
 *        PK_HOLEP (find: -1 uniform option order (default); p = non-hole options shuffled, hole first with prob p/1000)
 * Times are process CPU seconds (kernel32 GetProcessTimes); the machine is shared.
 *
 * ALGORITHM: branch on the largest unsettled value.
 * Every ruler is stored as {0, L, inner marks...}. A value in 1..M is settled once it is a used difference
 * or a declared hole. D = largest unsettled value. Holes in total: M - n*k*(k+1)/2.
 *   (a) D unused in the solution: declare it a hole (while holes_left > 0).
 *   (b) D is the length of a ruler not yet created: create {0, D} (while fewer than n rulers exist).
 *       So rulers are created in decreasing order of length.
 *   (c) D is the distance from a new inner mark m of an existing incomplete ruler i to its FAR endpoint:
 *       m = L_i - D (far endpoint L_i) or m = D (far endpoint 0); requires 2D > L_i. All differences from m to
 *       the marks of ruler i must be unused and pairwise distinct; they are all <= D.
 * COMPLETENESS. Take a solution S consistent with the current state (each created ruler is a subset of the
 * ruler of S with the same length; used = differences of created rulers; holes unused in S). If D is unused
 * in S, (a) applies. Otherwise D = w - u, u < w, in a ruler R of S. If R is not created, its length L_R is a
 * difference of S; if L_R > D it is settled, hence used, hence produced by a created ruler, which by uniqueness
 * of differences would be R itself - impossible; so L_R <= D <= L_R and (b) creates R. If R is created, u and w
 * are not both placed (else D would be used). Say u is unplaced; its distance f to its far endpoint satisfies
 * f >= L_R - u >= w - u = D, and f is a difference of S between u and an endpoint. If f > D it is settled, hence
 * used, hence (uniqueness) produced by the pair (u, endpoint) - impossible since u is unplaced. So f = D and
 * (c) places u. Same for w if u is placed (w = D with far endpoint 0, or w = L_R - D). Both u and w cannot be
 * unplaced: u = D forces w = 2D whose far distance is > D, and u = L_R - D forces w = L_R, an endpoint.
 * The branches settle D differently, so no solution is produced twice. D strictly decreases along a path,
 * and all holes are > D, so "unused" for a new difference <= D only means "not in used".
 * SYMMETRY: the first inner mark of a ruler is only placed at m = L_i - D (m = D is its mirror image), so
 * each ruler is generated in exactly one orientation; each unordered set of rulers (up to reflection) once.
 * EXTRA PRUNE (sound): an incomplete ruler with 2D <= L_i can never receive another mark (every inner mark has
 * far distance > L_i/2 and must equal the current D at the time it is placed), so such a node is dead.
 * HALL PRUNE (sound, PK_HALL): those far distances are distinct currently-unsettled values in (L_i/2, D];
 * for every prefix of the rulers (decreasing L) the marks still needed must not exceed that count.
 */
#include "pk.h"

int __stdcall GetProcessTimes(void *proc, u64 *creation, u64 *exitt, u64 *kernel, u64 *user);
static double cpu_now(void) {
    u64 c, e, kt, ut;
    if (!GetProcessTimes(GetCurrentProcess(), &c, &e, &kt, &ut)) return pk_now();
    return (double)(kt + ut) * 1e-7;
}

#define MAXN 16
#define MAXK 10
static int n, k, K1, M, NDIFF;
static int L[MAXN], nm[MAXN], mk[MAXN][MAXK + 1];
static int nr, ncomplete, holes_left;
static u128 used;
static u64 nodes, sols;
static int find_mode;
static pk_rng rng;
static u64 budget, rnodes;
static int abort_flag; /* 1 budget, 2 cpu/wall, 3 found (find mode) */
static int minD;
static double cpu_limit, t0, w0, wall_cap;
static FILE *outf;
static u64 maxout;
static int slice_depth = -1, slice_i, slice_m;
static u64 slice_ctr;
static u64 seed_g;
static int holep = -1; /* PK_HOLEP: find-mode ordering, -1 = uniform shuffle (default), else per-mille chance to try the hole first */
static int hall = 1; /* PK_HALL=0 disables the Hall-type prune (the stage-2 find runs of 21:47 used the code without it) */

static inline int top_bit(u128 x) {
    u64 hi = (u64)(x >> 64), lo = (u64)x;
    return hi ? 127 - __builtin_clzll(hi) : (lo ? 63 - __builtin_clzll(lo) : -1);
}
static inline int next_D(int D) {
    if (D <= 1) return 0;
    u128 x = ~used & ((((u128)1) << D) - 2);
    int t = top_bit(x);
    return t < 0 ? 0 : t;
}

/* ---- output ---- */
static int out_r[MAXN][MAXK + 1];
static int cmp_int(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static int cmp_ruler(const void *a, const void *b) {
    const int *x = (const int *)a, *y = (const int *)b;
    if (x[k] != y[k]) return x[k] - y[k];
    for (int i = 0; i < K1; i++)
        if (x[i] != y[i]) return x[i] - y[i];
    return 0;
}
static int format_solution(int (*R)[MAXK + 1], int cnt, char *line, size_t cap, int *scope_out) {
    for (int r = 0; r < cnt; r++) {
        int t[MAXK + 1];
        memcpy(t, R[r], sizeof(int) * K1);
        qsort(t, (size_t)K1, sizeof(int), cmp_int);
        if (K1 > 2 && t[1] - t[0] > t[k] - t[k - 1]) {
            int Lr = t[k], u[MAXK + 1];
            for (int i = 0; i < K1; i++) u[i] = Lr - t[k - i];
            memcpy(t, u, sizeof u);
        }
        memcpy(out_r[r], t, sizeof(int) * K1);
    }
    qsort(out_r, (size_t)cnt, sizeof(out_r[0]), cmp_ruler);
    /* internal check */
    static u8 seen[512];
    memset(seen, 0, sizeof seen);
    int sc = 0;
    for (int r = 0; r < cnt; r++) {
        for (int i = 0; i < K1; i++)
            for (int j = i + 1; j < K1; j++) {
                int d = out_r[r][j] - out_r[r][i];
                if (d <= 0 || d > M || seen[d]) return -1;
                seen[d] = 1;
            }
        if (out_r[r][k] > sc) sc = out_r[r][k];
    }
    *scope_out = sc;
    int Lw = snprintf(line, cap, "{\"n\":%d,\"k\":%d,\"scope\":%d,\"rulers\":[", cnt, k, sc);
    for (int r = 0; r < cnt; r++) {
        Lw += snprintf(line + Lw, cap - Lw, "%s[", r ? "," : "");
        for (int i = 0; i < K1; i++) Lw += snprintf(line + Lw, cap - Lw, "%s%d", i ? "," : "", out_r[r][i]);
        Lw += snprintf(line + Lw, cap - Lw, "]");
    }
    return Lw;
}

static char solline[8192];
static int sol_scope;
/* repair mode: nfix fixed rulers (pre-settled differences) + n new rulers searched for */
static int repair_mode, repair_first, nfix, nmf[MAXN];
static int fixr[MAXN][MAXK + 1], allr[MAXN][MAXK + 1];
static void found(void) {
    sols++;
    if (find_mode) {
        int Lw = format_solution(mk, n, solline, sizeof solline, &sol_scope);
        if (Lw < 0) { fprintf(stderr, "internal verification FAILED\n"); sols--; return; }
        abort_flag = 3;
        return;
    }
    if (repair_mode) {
        int c = 0;
        for (int i = 0; i < nfix; i++) memcpy(allr[c++], fixr[i], sizeof(int) * K1);
        for (int i = 0; i < n; i++) memcpy(allr[c++], mk[i], sizeof(int) * K1);
        int Lw = format_solution(allr, c, solline, sizeof solline, &sol_scope);
        if (Lw < 0) { fprintf(stderr, "internal verification FAILED\n"); sols--; return; }
        snprintf(solline + Lw, sizeof solline - Lw, "],\"M\":%d,\"mode\":\"repair\",\"fixed\":%d,\"r\":%d}\n", M, nfix, n);
        if (sols <= 3) printf("SOLUTION %s", solline);
        if (outf && sols <= maxout) fputs(solline, outf);
        if (repair_first) abort_flag = 3;
        return;
    }
    if (outf && sols <= maxout) {
        int Lw = format_solution(mk, n, solline, sizeof solline, &sol_scope);
        if (Lw < 0) { fprintf(stderr, "internal verification FAILED\n"); return; }
        snprintf(solline + Lw, sizeof solline - Lw, "],\"M\":%d,\"mode\":\"count\"}\n", M);
        fputs(solline, outf);
    }
}

/* ---- search ---- */
static int try_mark_mask(int i, int m, u128 *nmask) {
    u128 nmk = 0;
    for (int t = 0; t < nm[i]; t++) {
        int d = m - mk[i][t];
        if (d < 0) d = -d;
        if (d == 0) return 0;
        u128 b = ((u128)1) << d;
        if ((used | nmk) & b) return 0;
        nmk |= b;
    }
    *nmask = nmk;
    return 1;
}

static void dfs(int D, int depth);

/* option codes: -1 hole, -2 create, >=0 : ruler*2 + which (0: m=L-D, 1: m=D) */
static void apply_option(int code, int D, int depth) {
    if (code == -1) {
        holes_left--;
        dfs(next_D(D), depth + 1);
        holes_left++;
    } else if (code == -2) {
        L[nr] = D; mk[nr][0] = 0; mk[nr][1] = D; nm[nr] = 2;
        u128 b = ((u128)1) << D;
        used |= b;
        nr++;
        if (K1 == 2) ncomplete++;
        dfs(next_D(D), depth + 1);
        if (K1 == 2) ncomplete--;
        nr--;
        used &= ~b;
    } else {
        int i = code >> 1, m = (code & 1) ? D : L[i] - D;
        u128 nmk;
        if (!try_mark_mask(i, m, &nmk)) return;
        used |= nmk;
        mk[i][nm[i]++] = m;
        if (nm[i] == K1) ncomplete++;
        dfs(next_D(D), depth + 1);
        if (nm[i] == K1) ncomplete--;
        nm[i]--;
        used &= ~nmk;
    }
}

static void dfs(int D, int depth) {
    nodes++;
    if (find_mode) {
        if (++rnodes > budget) { abort_flag = 1; return; }
        if (D < minD) minD = D;
    }
    if ((nodes & 0xFFFF) == 0) {
        if (cpu_now() - t0 > cpu_limit || pk_now() - w0 > wall_cap) { abort_flag = 2; return; }
    }
    if (ncomplete == n) { found(); return; }
    if (D == 0) return;
    for (int i = 0; i < nr; i++)
        if (nm[i] < K1 && 2 * D <= L[i]) return;
    if (hall) {
        /* Hall-type bound: future marks of ruler i get distinct far distances in (L_i/2, D], all currently
         * unsettled. Rulers are stored in decreasing L, so prefixes give nested intervals. */
        u128 mask = D >= 127 ? ~(u128)0 : ((((u128)1) << (D + 1)) - 1);
        u128 uns = ~used & mask & ~(u128)1;
        int cum = 0;
        for (int i = 0; i < nr; i++) {
            if (nm[i] >= K1) continue;
            cum += K1 - nm[i];
            u128 x = uns >> (L[i] / 2 + 1);
            if (cum > __builtin_popcountll((u64)x) + __builtin_popcountll((u64)(x >> 64))) return;
        }
    }
    if (depth == slice_depth) {
        u64 c = slice_ctr++;
        if ((int)(c % (u64)slice_m) != slice_i) return;
    }
    int opt[2 + 2 * MAXN], no = 0;
    if (holes_left > 0) opt[no++] = -1;
    if (nr < n) opt[no++] = -2;
    for (int i = 0; i < nr; i++) {
        if (nm[i] >= K1) continue;
        opt[no++] = i * 2;
        if (nm[i] > 2) opt[no++] = i * 2 + 1;
    }
    if (find_mode) {
        if (holep < 0) { /* uniform random order of all options */
            for (int a = no - 1; a > 0; a--) {
                int b = (int)pk_below(&rng, (u64)(a + 1));
                int t = opt[a]; opt[a] = opt[b]; opt[b] = t;
            }
        } else { /* random order of the non-hole options; the hole option goes first with prob holep/1000, else last */
            int h = (no > 0 && opt[0] == -1);
            int *o2 = opt + h, n2 = no - h;
            for (int a = n2 - 1; a > 0; a--) {
                int b = (int)pk_below(&rng, (u64)(a + 1));
                int t = o2[a]; o2[a] = o2[b]; o2[b] = t;
            }
            if (h && (int)pk_below(&rng, 1000) >= holep) {
                for (int a = 0; a < no - 1; a++) opt[a] = opt[a + 1];
                opt[no - 1] = -1;
            }
        }
    }
    for (int o = 0; o < no; o++) {
        apply_option(opt[o], D, depth);
        if (abort_flag) return;
    }
}

static double envd(const char *name, double def) {
    char *s = getenv(name);
    return s && *s ? atof(s) : def;
}

/* ---- repair mode: fixed rulers from JSON {"rulers":[[...],...]} + complete search for r new rulers ---- */
char *strstr(const char *h, const char *nd);
static int parse_rulers(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return -1;
    static char buf[1 << 20];
    size_t len = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[len] = 0;
    char *p = strstr(buf, "\"rulers\"");
    if (!p) return -2;
    p = strchr(p, '[');
    if (!p) return -2;
    p++;
    int depth = 1, cur = -1;
    nfix = 0;
    while (*p && depth > 0) {
        if (*p == '[') {
            depth++;
            if (depth == 2) { if (nfix >= MAXN) return -3; cur = nfix++; nmf[cur] = 0; }
            p++;
        } else if (*p == ']') {
            depth--; p++;
        } else if (*p >= '0' && *p <= '9') {
            char *e;
            long long v = strtoll(p, &e, 10);
            if (depth == 2) { if (nmf[cur] > MAXK) return -3; fixr[cur][nmf[cur]++] = (int)v; }
            p = e;
        } else p++;
    }
    return nfix;
}

static int run_repair(int argc, char **argv) {
    /* repair n k M fixed.json r [count|first] */
    if (argc < 7) { fprintf(stderr, "usage: pk_dtd.exe repair n k M fixed.json r [count|first]\n"); return 2; }
    int nall = atoi(argv[2]);
    k = atoi(argv[3]); M = atoi(argv[4]);
    int r = atoi(argv[6]);
    repair_first = argc > 7 && strcmp(argv[7], "first") == 0;
    K1 = k + 1;
    NDIFF = nall * k * (k + 1) / 2;
    if (nall < 1 || nall > MAXN || k < 1 || k > MAXK || M < 1 || M > 127 || r < 0 || r > nall) { fprintf(stderr, "bad parameters\n"); return 2; }
    int pr = parse_rulers(argv[5]);
    if (pr < 0) { fprintf(stderr, "cannot read rulers from %s (%d)\n", argv[5], pr); return 2; }
    if (nfix + r != nall) { fprintf(stderr, "fixed rulers (%d) + r (%d) != n (%d)\n", nfix, r, nall); return 2; }
    repair_mode = 1;
    cpu_limit = envd("PK_CPU", 1e18);
    char *op = getenv("PK_OUT");
    maxout = (u64)envd("PK_MAXOUT", 1000);
    used = 0;
    int infeasible = 0, scope_fixed = 0;
    for (int i = 0; i < nfix; i++) {
        if (nmf[i] != K1) { fprintf(stderr, "fixed ruler %d has %d marks, need %d\n", i, nmf[i], K1); return 2; }
        qsort(fixr[i], (size_t)K1, sizeof(int), cmp_int);
        int mn = fixr[i][0];
        for (int t = 0; t < K1; t++) fixr[i][t] -= mn;
        if (fixr[i][k] > scope_fixed) scope_fixed = fixr[i][k];
        for (int a = 0; a < K1; a++)
            for (int b = a + 1; b < K1; b++) {
                int d = fixr[i][b] - fixr[i][a];
                if (d <= 0 || d > 127) { fprintf(stderr, "bad fixed ruler\n"); return 2; }
                if (d > M) { infeasible = 1; continue; }
                if ((used >> d) & 1) { fprintf(stderr, "fixed rulers share difference %d\n", d); return 2; }
                used |= ((u128)1) << d;
            }
    }
    n = r; /* rulers to create */
    nr = 0; ncomplete = 0; holes_left = M - NDIFF; abort_flag = 0;
    if (outf == 0 && op && *op) outf = fopen(op, "a");
    if (!infeasible && holes_left >= 0) {
        int D0 = 0;
        for (int d = M; d >= 1; d--)
            if (!((used >> d) & 1)) { D0 = d; break; }
        dfs(D0, 0);
    }
    if (outf) fclose(outf);
    double el = cpu_now() - t0;
    if (el <= 0) el = 1e-3;
    printf("summary repair n=%d k=%d M=%d fixed=%d r=%d mode=%s completions=%llu nodes=%llu complete=%d infeasible=%d fixed_scope=%d seconds=%.3f nodes_per_s=%.0f hall=%d\n",
           nall, k, M, nfix, r, repair_first ? "first" : "count", (unsigned long long)sols, (unsigned long long)nodes,
           abort_flag == 0 || abort_flag == 3, infeasible, scope_fixed, el, (double)nodes / el, hall);
    fflush(stdout);
    return 0;
}

int main(int argc, char **argv) {
    pk_low_priority();
    if (argc < 5) {
        fprintf(stderr, "usage: pk_dtd.exe find n k M seed cpu_seconds [out.jsonl]\n       pk_dtd.exe count n k M [slice i m]\n"
                        "       pk_dtd.exe repair n k M fixed.json r [count|first]\n");
        return 2;
    }
    if (strcmp(argv[1], "repair") == 0) {
        wall_cap = envd("PK_WALL", 1e9);
        hall = (int)envd("PK_HALL", 1);
        w0 = pk_now();
        t0 = cpu_now();
        return run_repair(argc, argv);
    }
    find_mode = strcmp(argv[1], "find") == 0;
    if (!find_mode && strcmp(argv[1], "count") != 0) { fprintf(stderr, "mode must be find or count\n"); return 2; }
    n = atoi(argv[2]); k = atoi(argv[3]); M = atoi(argv[4]);
    K1 = k + 1;
    NDIFF = n * k * (k + 1) / 2;
    if (n < 1 || n > MAXN || k < 1 || k > MAXK || M < 1 || M > 127) { fprintf(stderr, "bad parameters (M <= 127)\n"); return 2; }
    wall_cap = envd("PK_WALL", 1e9);
    hall = (int)envd("PK_HALL", 1);
    holep = (int)envd("PK_HOLEP", -1);
    w0 = pk_now();
    t0 = cpu_now();
    if (find_mode) {
        if (argc < 7) { fprintf(stderr, "find needs seed and cpu_seconds\n"); return 2; }
        seed_g = strtoull(argv[5], 0, 10);
        cpu_limit = atof(argv[6]);
        const char *outp = argc > 7 ? argv[7] : 0;
        budget = (u64)envd("PK_BUDGET", 1e6);
        pk_seed(&rng, seed_g * 0x9E3779B97F4A7C15ULL + 777);
        static u64 hist[256];
        u64 restarts = 0;
        int foundf = 0;
        printf("pk_dtd find n=%d k=%d M=%d seed=%llu cpu_limit=%.0f budget=%llu\n", n, k, M, (unsigned long long)seed_g,
               cpu_limit, (unsigned long long)budget);
        fflush(stdout);
        if (M >= NDIFF) {
            for (;;) {
                nr = 0; ncomplete = 0; used = 0; holes_left = M - NDIFF;
                rnodes = 0; minD = M + 1; abort_flag = 0;
                dfs(M, 0);
                restarts++;
                hist[minD < 0 ? 0 : (minD > 255 ? 255 : minD)]++;
                if (abort_flag == 3) { foundf = 1; break; }
                if (abort_flag == 2) break;
                if (abort_flag == 0) { printf("tree exhausted: no solution (complete search)\n"); break; }
                if (cpu_now() - t0 > cpu_limit || pk_now() - w0 > wall_cap) break;
            }
        }
        double el = cpu_now() - t0, wel = pk_now() - w0;
        if (el <= 0) el = 1e-3;
        if (foundf) {
            int Lw = (int)strlen(solline);
            snprintf(solline + Lw, sizeof solline - Lw,
                     "],\"seed\":%llu,\"seconds\":%.3f,\"nodes\":%llu,\"restarts\":%llu,\"M\":%d,\"budget\":%llu,\"wall_seconds\":%.1f,\"clock\":\"cpu\",\"prog\":\"pk_dtd\"}\n",
                     (unsigned long long)seed_g, el, (unsigned long long)nodes, (unsigned long long)restarts, M,
                     (unsigned long long)budget, wel);
            printf("SOLUTION %s", solline);
            if (outp) {
                FILE *f = fopen(outp, "a");
                if (f) { fputs(solline, f); fclose(f); } else fprintf(stderr, "cannot open %s\n", outp);
            }
        }
        printf("minD-per-restart histogram (D:count):");
        for (int d = 0; d < 256; d++)
            if (hist[d]) printf(" %d:%llu", d, (unsigned long long)hist[d]);
        printf("\n");
        printf("summary find n=%d k=%d M=%d seed=%llu found=%d scope=%d seconds=%.3f wall=%.1f nodes=%llu nodes_per_s=%.0f restarts=%llu budget=%llu hall=%d holep=%d\n",
               n, k, M, (unsigned long long)seed_g, foundf, foundf ? sol_scope : -1, el, wel, (unsigned long long)nodes,
               (double)nodes / el, (unsigned long long)restarts, (unsigned long long)budget, hall, holep);
        fflush(stdout);
        return foundf ? 0 : 1;
    }
    /* count */
    cpu_limit = envd("PK_CPU", 1e18);
    if (argc >= 8 && strcmp(argv[5], "slice") == 0) {
        slice_i = atoi(argv[6]); slice_m = atoi(argv[7]);
        slice_depth = (int)envd("PK_SLICED", 6);
        if (slice_m < 1 || slice_i < 0 || slice_i >= slice_m) { fprintf(stderr, "bad slice\n"); return 2; }
    }
    char *op = getenv("PK_OUT");
    maxout = (u64)envd("PK_MAXOUT", 10000);
    if (op && *op) outf = fopen(op, "a");
    if (M >= NDIFF) {
        nr = 0; ncomplete = 0; used = 0; holes_left = M - NDIFF; abort_flag = 0;
        dfs(M, 0);
    }
    if (outf) fclose(outf);
    double el = cpu_now() - t0;
    if (el <= 0) el = 1e-3;
    printf("summary count n=%d k=%d M=%d solutions=%llu nodes=%llu complete=%d seconds=%.3f nodes_per_s=%.0f slice=%d/%d depth=%d hall=%d\n", n, k, M,
           (unsigned long long)sols, (unsigned long long)nodes, abort_flag == 0, el, (double)nodes / el,
           slice_depth >= 0 ? slice_i : 0, slice_depth >= 0 ? slice_m : 1, slice_depth, hall);
    fflush(stdout);
    return 0;
}
