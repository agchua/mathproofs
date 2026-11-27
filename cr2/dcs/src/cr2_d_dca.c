/* cr2_d_dca.c - covering schemes over Z_q with q+1 rows, clique route (cr2 session, track dcs).
 *
 * A covering scheme (difference covering array) is an N x k array A over Z_q such that for every pair
 * of distinct columns i, j the differences A[r][i] - A[r][j] (r over the rows) cover all of Z_q.
 * For N = q+1 rows, STATUS.md proves: a k-column scheme exists iff the graph Gamma_q has a (k-2)-clique,
 *   vertices K = { c in Z_q^(q+1) : c[0] = 0, c covers Z_q, c - c1 covers Z_q },  c1 = (0,0,1,2,...,q-1),
 *   c ~ c'  iff  c - c' covers Z_q.
 *
 * Modes
 *   qplus1 <q> <outdir> [from=<i>] [to=<i>] [tl=<seconds>] [direct=0|1] [low]
 *       enumerates K, finds for every vertex i its neighbours j > i with an inverted bitset index,
 *       re-tests every such edge directly, builds the graph induced on N+(i) by direct pair tests and
 *       enumerates all cliques there (every clique is counted once, at its smallest vertex).
 *       Prints |K|, the number of cliques of each size (edges, triangles, ...), omega, k_max = omega + 2,
 *       and writes one witness array per k = 3..k_max to <outdir>\cr2_d_q<q>_N<q+1>_k<k>.txt.
 *       from/to restrict the smallest clique vertex to [from, to) (to split a long run into pieces);
 *       tl = wall-clock limit: the run stops cleanly and prints the index to resume from.
 *       direct=1 also counts all edges by testing every pair directly (default: on when |K| <= 20000).
 *   check <file> [<file> ...]
 *       independent definition check of witness files (format: first line "q N k", then N rows of k entries;
 *       '#' starts a comment). Exit code 0 iff every file passes.
 *   count <q> <N> <k>
 *       (tiny cases only) counts all N x k schemes over Z_q with row 0 and column 0 zero, column by column.
 */
#include "cr2.h"

#define MAXQ 15
#define MAXR (MAXQ + 1)
#define MAXS 32

static int q, R;
static u8 c1v[MAXR];
static u8 dtab[MAXQ][MAXQ];  /* dtab[a][b] = (a - b) mod q */

/* ------------------------------------------------------------------ the vertex set K */
static u8 *K = NULL;
static size_t nK = 0, capK = 0;
static u8 cur[MAXR];
static int cntA[MAXQ], cntB[MAXQ];
static u64 dfs_nodes = 0;

static void push_vertex(void) {
    if (nK == capK) {
        capK = capK ? capK * 2 : 4096;
        K = (u8 *)realloc(K, capK * (size_t)R);
        if (!K) { printf("out of memory (K)\n"); exit(2); }
    }
    memcpy(K + nK * (size_t)R, cur, (size_t)R);
    nK++;
}

/* rows 0..r-1 are set; colA / colB = number of repeated values so far in c and in c - c1 */
static void dfs_K(int r, int colA, int colB) {
    dfs_nodes++;
    if (r == R) { push_vertex(); return; }
    for (int v = 0; v < q; v++) {
        int a = v, b = dtab[v][c1v[r]];
        int nA = colA + (cntA[a] > 0), nB = colB + (cntB[b] > 0);
        if (nA > 1 || nB > 1) continue;     /* q+1 entries covering q values allow exactly one repeat */
        cur[r] = (u8)v; cntA[a]++; cntB[b]++;
        dfs_K(r + 1, nA, nB);
        cntA[a]--; cntB[b]--;
    }
}

/* direct test: does a - b cover Z_q?  (q+1 entries, so: at most one repeated difference) */
static inline int adj_test(const u8 *a, const u8 *b) {
    u32 seen = 0; int col = 0;
    for (int r = 0; r < R; r++) {
        u32 bit = 1u << dtab[a[r]][b[r]];
        if (seen & bit) { if (++col > 1) return 0; }
        seen |= bit;
    }
    return 1;
}
/* plain definition (no early exit), used for sanity checks */
static int covers_def(const u8 *a, const u8 *b, int len) {
    u32 seen = 0;
    for (int r = 0; r < len; r++) seen |= 1u << dtab[a[r]][b[r]];
    return seen == (1u << q) - 1;
}

/* ------------------------------------------------------------------ clique enumeration in N+(i) */
static u64 ccount[MAXS];               /* ccount[s] = number of s-cliques of Gamma_q found */
static int best_s = 0;
static u32 best_cl[MAXS][MAXS];        /* best_cl[s] = one s-clique (vertex indices) */
static int have_cl[MAXS];
static u32 stackcl[MAXS];
static u32 *L = NULL; static size_t capL = 0;
static u64 *ladj = NULL; static size_t capladj = 0;
static u64 *cand = NULL; static size_t capcand = 0;
static int MW;

static void record(int s) {
    ccount[s]++;
    if (!have_cl[s]) { have_cl[s] = 1; for (int t = 0; t < s; t++) best_cl[s][t] = stackcl[t]; }
    if (s > best_s) best_s = s;
}

/* stackcl[0..s-1] is a clique; P (MW words, at depth level) = local candidates adjacent to all of it */
static void extend(int s, const u64 *P) {
    record(s);
    if (s + 1 >= MAXS) { printf("clique too large for MAXS\n"); exit(2); }
    u64 *NP = cand + (size_t)s * MW;
    for (int w = 0; w < MW; w++) {
        u64 x = P[w];
        while (x) {
            int a = w * 64 + __builtin_ctzll(x); x &= x - 1;
            const u64 *Na = ladj + (size_t)a * MW;
            int any = 0;
            for (int t = 0; t < MW; t++) { NP[t] = P[t] & Na[t]; any |= (NP[t] != 0); }
            stackcl[s] = L[a];
            if (any) extend(s + 1, NP); else record(s + 1);
        }
    }
}

static void write_witness(const char *outdir, int s) {
    int k = s + 2;
    char path[1024];
    snprintf(path, sizeof path, "%s\\cr2_d_q%d_N%d_k%d.txt", outdir, q, R, k);
    FILE *f = fopen(path, "w");
    if (!f) { printf("cannot write %s\n", path); return; }
    fprintf(f, "# covering scheme over Z_%d, %d rows, %d columns (clique route, cr2_d_dca.c)\n", q, R, k);
    fprintf(f, "# columns: 0 = zero, 1 = c1, 2.. = a %d-clique of Gamma_%d (vertex indices", s, q);
    for (int t = 0; t < s; t++) fprintf(f, " %u", best_cl[s][t]);
    fprintf(f, ")\n%d %d %d\n", q, R, k);
    for (int r = 0; r < R; r++) {
        fprintf(f, "0 %d", c1v[r]);
        for (int t = 0; t < s; t++) fprintf(f, " %d", K[(size_t)best_cl[s][t] * R + r]);
        fprintf(f, "\n");
    }
    fclose(f);
    printf("wrote %s\n", path);
}

static int check_file(const char *path);

static int mode_qplus1(int argc, char **argv) {
    q = atoi(argv[2]); R = q + 1;
    if (q < 2 || q > MAXQ) { printf("q must be in 2..%d\n", MAXQ); return 2; }
    const char *outdir = argv[3];
    long long from = 0, to = -1; double tl = 1e30; int direct = -1;
    for (int a = 4; a < argc; a++) {
        if (!strncmp(argv[a], "from=", 5)) from = atoll(argv[a] + 5);
        else if (!strncmp(argv[a], "to=", 3)) to = atoll(argv[a] + 3);
        else if (!strncmp(argv[a], "tl=", 3)) tl = atof(argv[a] + 3);
        else if (!strncmp(argv[a], "direct=", 7)) direct = atoi(argv[a] + 7);
        else if (!strcmp(argv[a], "low")) cr2_low_priority();
        else { printf("unknown argument %s\n", argv[a]); return 2; }
    }
    double t0 = cr2_now();
    for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) dtab[a][b] = (u8)(((a - b) % q + q) % q);
    c1v[0] = 0; c1v[1] = 0; for (int r = 2; r < R; r++) c1v[r] = (u8)(r - 1);

    /* 1. K */
    memset(cntA, 0, sizeof cntA); memset(cntB, 0, sizeof cntB);
    cur[0] = 0; cntA[0] = 1; cntB[dtab[0][c1v[0]]] = 1;
    dfs_K(1, 0, 0);
    u8 zero[MAXR]; memset(zero, 0, sizeof zero);
    for (size_t i = 0; i < nK; i++) {        /* sanity: every vertex satisfies the definition, strictly increasing */
        const u8 *c = K + i * R;
        if (c[0] != 0 || !covers_def(c, zero, R) || !covers_def(c, c1v, R)) { printf("BUG: bad vertex %zu\n", i); return 3; }
        if (i && memcmp(K + (i - 1) * R, c, (size_t)R) >= 0) { printf("BUG: order %zu\n", i); return 3; }
    }
    printf("q=%d rows=%d |K|=%zu dfs_nodes=%llu time=%.2fs\n", q, R, nK, (unsigned long long)dfs_nodes, cr2_now() - t0);
    fflush(stdout);
    if (to < 0 || to > (long long)nK) to = (long long)nK;
    if (direct < 0) direct = nK <= 20000;

    /* 2. inverted index: idx[(w*R + r)*q + v] bit (j&63) <=> K[j][r] == v, w = j>>6 */
    size_t n = nK, W = (n + 63) / 64, BS = (size_t)R * q;
    u64 *idx = (u64 *)calloc(W * BS, sizeof(u64));
    if (!idx) { printf("out of memory (index, %zu MB)\n", W * BS * 8 >> 20); return 2; }
    for (size_t j = 0; j < n; j++) {
        const u8 *c = K + j * R;
        for (int r = 1; r < R; r++) idx[((j >> 6) * R + r) * q + c[r]] |= 1ULL << (j & 63);
    }
    printf("index: %zu words (%.1f MB)\n", W * BS, W * BS * 8.0 / 1048576.0);

    /* 3. per smallest vertex i: N+(i) by the index, then cliques inside by direct tests */
    /* The index sweep is blocked: BLK consecutive vertices share one pass over the index, so each index block
     * (q(q+1) words) is loaded once per BLK vertices. Neighbour lists of the block go to Lb[b]. */
    enum { BLK = 32 };
    static int offs[BLK][MAXQ * MAXQ];
    static u32 *Lb[BLK]; static size_t capLb[BLK], mb[BLK];
    u64 edges_index = 0, maxdeg_plus = 0;
    double tlast = cr2_now();
    long long i = from, i0;
    int stopped = 0;
    for (i0 = from; i0 < to && !stopped; i0 += BLK) {
        int nb = (int)((to - i0) < BLK ? (to - i0) : BLK);
        for (int b = 0; b < nb; b++) {
            const u8 *c = K + (size_t)(i0 + b) * R;
            int no = 0;
            for (int g = 1; g < q; g++) for (int r = 1; r < R; r++) offs[b][no++] = r * q + dtab[c[r]][g];   /* K'[r] = c[r]-g */
            mb[b] = 0;
        }
        for (size_t w = (size_t)(i0 >> 6); w < W; w++) {
            const u64 *base = idx + w * BS;
            for (int b = 0; b < nb; b++) {
                long long ii = i0 + b;
                if (w < (size_t)(ii >> 6)) continue;
                u64 x = ~0ULL;
                if (w == (size_t)(ii >> 6)) x = ((ii & 63) == 63) ? 0 : (~0ULL << ((ii & 63) + 1));
                /* x &= OR_r idx[r][c[r]-g] for g = 1..q-1 (g = 0 is always covered by row 0) */
                const int *ob = offs[b];
                for (int g = 1; g < q && x; g++) {
                    const int *og = ob + (g - 1) * q;   /* q offsets per g, rows 1..q */
                    u64 t = 0;
                    for (int r = 0; r < q; r++) t |= base[og[r]];
                    x &= t;
                }
                while (x) {
                    u32 j = (u32)(w * 64 + __builtin_ctzll(x)); x &= x - 1;
                    if (mb[b] == capLb[b]) { capLb[b] = capLb[b] ? capLb[b] * 2 : 1024; Lb[b] = (u32 *)realloc(Lb[b], capLb[b] * sizeof(u32)); if (!Lb[b]) { printf("out of memory (Lb)\n"); return 2; } }
                    Lb[b][mb[b]++] = j;
                }
            }
        }
      for (int b = 0; b < nb; b++) {
        i = i0 + b;
        const u8 *c = K + (size_t)i * R;
        size_t m = mb[b];
        if (m > capL) { capL = m; L = (u32 *)realloc(L, capL * sizeof(u32)); if (!L) { printf("out of memory (L)\n"); return 2; } }
        if (m) memcpy(L, Lb[b], m * sizeof(u32));
        /* every index edge must pass the direct test */
        for (size_t a = 0; a < m; a++) if (!adj_test(c, K + (size_t)L[a] * R) || !covers_def(c, K + (size_t)L[a] * R, R)) { printf("BUG: index edge %lld-%u fails\n", i, L[a]); return 3; }
        edges_index += m; if (m > maxdeg_plus) maxdeg_plus = m;
        /* local graph */
        MW = (int)((m + 63) / 64); if (MW == 0) MW = 1;
        size_t need = m * (size_t)MW; if (need == 0) need = 1;
        if (need > capladj) { capladj = need * 2; ladj = (u64 *)realloc(ladj, capladj * sizeof(u64)); if (!ladj) { printf("out of memory (ladj)\n"); return 2; } }
        memset(ladj, 0, need * sizeof(u64));
        for (size_t a = 0; a < m; a++) {
            const u8 *ca = K + (size_t)L[a] * R;
            u64 *Na = ladj + a * MW;
            for (size_t b = a + 1; b < m; b++) if (adj_test(ca, K + (size_t)L[b] * R)) Na[b >> 6] |= 1ULL << (b & 63);
        }
        size_t needc = (size_t)MAXS * MW;
        if (needc > capcand) { capcand = needc; cand = (u64 *)realloc(cand, capcand * sizeof(u64)); }
        /* level 0 of cand = all of N+(i); extend(s, .) reads level s-1 and writes level s, so nothing aliases */
        u64 *P0 = cand;
        memset(P0, 0, MW * sizeof(u64));
        for (size_t a = 0; a < m; a++) P0[a >> 6] |= 1ULL << (a & 63);
        stackcl[0] = (u32)i;
        extend(1, P0);
      }
        i = i0 + nb;                         /* every vertex < i has been processed */
        double now = cr2_now();
        if (now - tlast > 10.0) {
            printf("progress i=%lld/%zu edges=%llu tri=%llu omega_so_far=%d t=%.1fs\n", i, n,
                   (unsigned long long)ccount[2], (unsigned long long)ccount[3], best_s, now - t0);
            fflush(stdout); tlast = now;
        }
        if (now - t0 > tl) stopped = 1;
    }
    if (stopped && i >= to) stopped = 0;
    if (ccount[2] != edges_index) { printf("BUG: edge counts differ %llu %llu\n", (unsigned long long)ccount[2], (unsigned long long)edges_index); return 3; }
    printf("range from=%lld to=%lld%s\n", from, i, stopped ? " (STOPPED by time limit; resume with from=<to>)" : "");
    printf("max |N+(i)| = %llu\n", (unsigned long long)maxdeg_plus);
    for (int s = 1; s <= best_s; s++) printf("cliques of size %d: %llu\n", s, (unsigned long long)ccount[s]);
    printf("RESULT q=%d rows=%d |K|=%zu edges=%llu triangles=%llu omega=%d k_max=%d time=%.2fs%s\n", q, R, nK,
           (unsigned long long)ccount[2], (unsigned long long)ccount[3], best_s, best_s + 2, cr2_now() - t0,
           (from == 0 && i == (long long)nK) ? "" : " (PARTIAL RANGE)");
    fflush(stdout);

    for (int s = 1; s <= best_s; s++) if (have_cl[s]) write_witness(outdir, s);
    /* self-check the written witnesses with the separate reader */
    int bad = 0;
    for (int s = 1; s <= best_s; s++) if (have_cl[s]) {
        char path[1024]; snprintf(path, sizeof path, "%s\\cr2_d_q%d_N%d_k%d.txt", outdir, q, R, s + 2);
        bad |= check_file(path);
    }
    fflush(stdout);
    if (direct && from == 0 && i == (long long)nK) {   /* independent edge count: every pair, no index */
        u64 e = 0;
        for (size_t a = 0; a < n; a++) for (size_t b = a + 1; b < n; b++) e += covers_def(K + a * R, K + b * R, R);
        printf("direct all-pairs edge count = %llu (%s) time=%.2fs\n", (unsigned long long)e,
               e == ccount[2] ? "agrees" : "DISAGREES", cr2_now() - t0);
        if (e != ccount[2]) return 3;
    }
    printf("done time=%.2fs\n", cr2_now() - t0);
    return bad ? 4 : 0;
}

/* ------------------------------------------------------------------ independent witness check */
static int check_file(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { printf("FAIL %s: cannot open\n", path); return 1; }
    static int A[4096][64];
    static int vals[4096 * 64 + 3]; int nv = 0; char line[4096];
    while (fgets(line, sizeof line, f)) {
        char *h = strchr(line, '#'); if (h) *h = 0;
        char *p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
            if (!*p) break;
            char *e; long x = strtol(p, &e, 10);
            if (e == p) { printf("FAIL %s: bad token\n", path); fclose(f); return 1; }
            if (nv >= 4096 * 64 + 3) { printf("FAIL %s: too large\n", path); fclose(f); return 1; }
            vals[nv++] = (int)x; p = e;
        }
    }
    fclose(f);
    if (nv < 3) { printf("FAIL %s: no header\n", path); return 1; }
    int qq = vals[0], N = vals[1], k = vals[2];
    if (qq < 1 || qq > 31 || N < 1 || N > 4096 || k < 1 || k > 64 || nv != 3 + N * k) { printf("FAIL %s: shape (q=%d N=%d k=%d, %d entries)\n", path, qq, N, k, nv - 3); return 1; }
    for (int r = 0; r < N; r++) for (int j = 0; j < k; j++) {
        int x = vals[3 + r * k + j];
        if (x < 0 || x >= qq) { printf("FAIL %s: entry out of range\n", path); return 1; }
        A[r][j] = x;
    }
    for (int i = 0; i < k; i++) for (int j = i + 1; j < k; j++) {
        int hit[32] = {0};
        for (int r = 0; r < N; r++) hit[((A[r][i] - A[r][j]) % qq + qq) % qq] = 1;
        for (int g = 0; g < qq; g++) if (!hit[g]) { printf("FAIL %s: columns %d,%d miss difference %d\n", path, i, j, g); return 1; }
    }
    printf("PASS %s (q=%d N=%d k=%d)\n", path, qq, N, k);
    return 0;
}

/* ------------------------------------------------------------------ tiny exhaustive count (cross-check) */
static int cq, cN, ck;
static int col[64][64];
static u64 ccnt[64];
static int *cvec = NULL; static size_t ncvec = 0;   /* all vectors with v[0] = 0 that cover Z_q (pair with column 0) */
static void count_rec(int j) {
    ccnt[j]++;                     /* columns 0..j-1 placed and pairwise covering */
    if (j == ck) return;
    for (size_t t = 0; t < ncvec; t++) {
        const int *v = cvec + t * cN;
        /* column j = v; test against all previous columns 1..j-1 (column 0 is covered by construction of cvec) */
        int ok = 1;
        for (int i = 1; i < j && ok; i++) {
            u32 seen = 0;
            for (int r = 0; r < cN; r++) seen |= 1u << (((v[r] - col[i][r]) % cq + cq) % cq);
            ok = seen == (1u << cq) - 1;
        }
        if (ok) { for (int r = 0; r < cN; r++) col[j][r] = v[r]; count_rec(j + 1); }
    }
}
static int mode_count(char **argv) {
    cq = atoi(argv[2]); cN = atoi(argv[3]); ck = atoi(argv[4]);
    if (cq < 2 || cq > 31 || cN < 1 || cN > 64 || ck < 1 || ck > 63) { printf("bad arguments\n"); return 2; }
    for (int r = 0; r < cN; r++) col[0][r] = 0;
    int v[64]; for (int r = 0; r < cN; r++) v[r] = 0;
    size_t cap = 0;
    for (;;) {                     /* every vector with v[0] = 0, in odometer order */
        u32 seen = 0;
        for (int r = 0; r < cN; r++) seen |= 1u << v[r];
        if (seen == (1u << cq) - 1) {
            if (ncvec == cap) { cap = cap ? 2 * cap : 1024; cvec = (int *)realloc(cvec, cap * cN * sizeof(int)); }
            memcpy(cvec + ncvec * cN, v, cN * sizeof(int)); ncvec++;
        }
        int r = 1; while (r < cN && ++v[r] == cq) { v[r] = 0; r++; }
        if (r >= cN) break;
    }
    count_rec(1);
    for (int j = 1; j <= ck; j++) printf("arrays with row 0 and column 0 zero, %d columns: %llu\n", j, (unsigned long long)ccnt[j]);
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 4 && !strcmp(argv[1], "qplus1")) return mode_qplus1(argc, argv);
    if (argc >= 3 && !strcmp(argv[1], "check")) { int bad = 0; for (int a = 2; a < argc; a++) bad |= check_file(argv[a]); return bad; }
    if (argc >= 5 && !strcmp(argv[1], "count")) return mode_count(argv);
    printf("usage: cr2_d_dca qplus1 <q> <outdir> [from=] [to=] [tl=] [direct=0|1] [low] | check <files> | count <q> <N> <k>\n");
    return 2;
}
