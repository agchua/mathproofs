/* pk_dts.c - stage-1 local search for (n,k)-difference triangle sets.
 *
 * usage: pk_dts.exe n k M seed seconds [out.jsonl]
 *   seconds = CPU-time limit of this process (the laptop is shared and the search runs at below-normal
 *   priority, so wall time mostly measures other users' load). JSON "seconds" is CPU seconds too;
 *   "wall_seconds" is wall time. PK_WALL (env) is an extra wall-clock cap. Exits at the first solution.
 *
 * State: n rulers, k+1 marks each, mark 0 fixed at 0, all marks in 0..M (unordered internally).
 * cnt[d] = multiplicity of difference d over all rulers; cost = sum_d max(0, cnt[d]-1).
 * Search: min-conflicts tabu search. Each step picks a random conflicting pair (r,i,j) (a difference
 *   with cnt>1), evaluates moving either non-zero endpoint mark to every unoccupied position 1..M
 *   (O(k) delta per position from cnt[]), takes the best non-tabu move (aspiration if it beats the
 *   run's best cost), ties broken uniformly. With probability wp a random-walk move is made instead.
 *   Tabu: after moving ruler r's mark away from x, putting any mark of r on x is tabu for
 *   tenure = T0 + rand(T1) steps. Restart from a fresh random state after `stall` steps without
 *   improving the run's best cost.
 * Exact repair (cost <= rep): for every pair of rulers (a,b) whose removal leaves the other n-2
 *   rulers conflict-free (this includes the two rulers involved in most conflicts), compute the free
 *   difference set, enumerate by DFS all rulers whose differences lie in it (first gap < last gap),
 *   and look for two with disjoint difference masks.
 * Tuning knobs (environment): PK_T0, PK_T1, PK_WP (per mille), PK_STALL, PK_REP, PK_PROG (seconds).
 */
#include "pk.h"

#define MAXN 16
#define MAXK 12
#define MAXM 255
#define MAXSTORE 6000

static int n, k, K1, M;
static int mk[MAXN][MAXK + 1];
static u8 occ[MAXN][MAXM + 2];
static int cnt[2 * MAXM + 4];
static int cost;
static u64 tabu[MAXN][MAXM + 2];
static pk_rng rng;

static u64 n_evals, n_moves, n_restarts, rep_calls, rep_attempts, rep_succ, rep_rulers, rep_overflow;

static inline int iabs(int x) { return x < 0 ? -x : x; }

/* CPU time of this process (user+kernel), seconds. The laptop is shared and this process runs at
 * below-normal priority, so wall time is dominated by other users' load; the time limit and all
 * reported "seconds" are CPU seconds, and wall seconds are reported separately. */
int __stdcall GetProcessTimes(void *proc, u64 *creation, u64 *exitt, u64 *kernel, u64 *user);
static double cpu_now(void) {
    u64 c, e, kt, ut;
    if (!GetProcessTimes(GetCurrentProcess(), &c, &e, &kt, &ut)) return pk_now();
    return (double)(kt + ut) * 1e-7;
}

static void full_recount(void) {
    memset(cnt, 0, sizeof cnt);
    for (int r = 0; r < n; r++)
        for (int i = 0; i < K1; i++)
            for (int j = i + 1; j < K1; j++) cnt[iabs(mk[r][i] - mk[r][j])]++;
    cost = 0;
    for (int d = 0; d <= M; d++)
        if (cnt[d] > 1) cost += cnt[d] - 1;
}

static void rebuild_occ(void) {
    memset(occ, 0, sizeof occ);
    for (int r = 0; r < n; r++)
        for (int i = 0; i < K1; i++) occ[r][mk[r][i]] = 1;
}

static void random_init(void) {
    memset(occ, 0, sizeof occ);
    for (int r = 0; r < n; r++) {
        mk[r][0] = 0;
        occ[r][0] = 1;
        for (int i = 1; i < K1; i++) {
            int p;
            do p = 1 + (int)pk_below(&rng, (u64)M); while (occ[r][p]);
            mk[r][i] = p;
            occ[r][p] = 1;
        }
    }
    full_recount();
}

static void apply_move(int r, int i, int p) {
    int x = mk[r][i];
    for (int j = 0; j < K1; j++) {
        if (j == i) continue;
        int d = iabs(x - mk[r][j]);
        if (cnt[d] >= 2) cost--;
        cnt[d]--;
    }
    occ[r][x] = 0;
    for (int j = 0; j < K1; j++) {
        if (j == i) continue;
        int d = iabs(p - mk[r][j]);
        if (cnt[d] >= 1) cost++;
        cnt[d]++;
    }
    mk[r][i] = p;
    occ[r][p] = 1;
}

/* best-move accumulator */
static int bm_r, bm_i, bm_p, bm_delta, bm_ties;

static void eval_mark(int r, int i, u64 it, int runbest) {
    int x = mk[r][i];
    int ys[MAXK + 1], m = 0;
    for (int j = 0; j < K1; j++)
        if (j != i) ys[m++] = mk[r][j];
    int drem = 0;
    for (int t = 0; t < m; t++) {
        int d = iabs(x - ys[t]);
        cnt[d]--;
        if (cnt[d] >= 1) drem--;
    }
    const u8 *oc = occ[r];
    const u64 *tb = tabu[r];
    for (int p = 1; p <= M; p++) {
        if (oc[p]) continue;
        int add = 0;
        for (int t = 0; t < m; t++) {
            int d = iabs(p - ys[t]);
            add += cnt[d] > 0;
            cnt[d]++;
        }
        for (int t = 0; t < m; t++) cnt[iabs(p - ys[t])]--;
        int delta = drem + add;
        n_evals++;
        if (tb[p] > it && cost + delta >= runbest) continue; /* tabu unless aspiration */
        if (delta < bm_delta) {
            bm_delta = delta; bm_r = r; bm_i = i; bm_p = p; bm_ties = 1;
        } else if (delta == bm_delta) {
            bm_ties++;
            if (pk_below(&rng, (u64)bm_ties) == 0) { bm_r = r; bm_i = i; bm_p = p; }
        }
    }
    for (int t = 0; t < m; t++) cnt[iabs(x - ys[t])]++;
}

/* ---------------- exact repair ---------------- */
typedef struct { u64 w[4]; } mask_t;
static mask_t st_mask[MAXSTORE];
static int st_marks[MAXSTORE][MAXK + 1];
static int n_store;
static u64 freeb[4], useb[4];
static int em[MAXK + 1];

static inline int tst(const u64 *b, int d) { return (int)((b[d >> 6] >> (d & 63)) & 1); }
static inline void setb(u64 *b, int d) { b[d >> 6] |= 1ULL << (d & 63); }
static inline void clrb(u64 *b, int d) { b[d >> 6] &= ~(1ULL << (d & 63)); }

static void dfs(int depth) {
    if (n_store >= MAXSTORE) { rep_overflow++; return; }
    if (depth == K1) {
        if (em[1] < em[k] - em[k - 1]) {
            mask_t mm; memcpy(mm.w, useb, sizeof mm.w);
            st_mask[n_store] = mm;
            memcpy(st_marks[n_store], em, sizeof(int) * K1);
            n_store++;
        }
        return;
    }
    int last = em[depth - 1];
    int maxx = M - (K1 - depth - 1);
    for (int x = last + 1; x <= maxx; x++) {
        int t, ok = 1;
        for (t = depth - 1; t >= 0; t--) {
            int d = x - em[t];
            if (!tst(freeb, d) || tst(useb, d)) { ok = 0; break; }
        }
        if (!ok) continue;
        for (t = 0; t < depth; t++) setb(useb, x - em[t]);
        em[depth] = x;
        dfs(depth + 1);
        for (t = 0; t < depth; t++) clrb(useb, x - em[t]);
        if (n_store >= MAXSTORE) return;
    }
}

static int try_repair(void) {
    rep_calls++;
    int cd[64], nconf = 0;
    for (int d = 1; d <= M && nconf < 64; d++)
        if (cnt[d] > 1) cd[nconf++] = d;
    if (nconf >= 64) return 0;
    static int rc[MAXN][64];
    for (int r = 0; r < n; r++) {
        for (int c = 0; c < nconf; c++) rc[r][c] = 0;
        for (int i = 0; i < K1; i++)
            for (int j = i + 1; j < K1; j++) {
                int d = iabs(mk[r][i] - mk[r][j]);
                for (int c = 0; c < nconf; c++)
                    if (cd[c] == d) rc[r][c]++;
            }
    }
    static int cab[2 * MAXM + 4];
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++) {
            int ok = 1;
            for (int c = 0; c < nconf; c++)
                if (cnt[cd[c]] - rc[a][c] - rc[b][c] > 1) { ok = 0; break; }
            if (!ok) continue;
            rep_attempts++;
            memset(cab, 0, sizeof(int) * (M + 2));
            for (int i = 0; i < K1; i++)
                for (int j = i + 1; j < K1; j++) {
                    cab[iabs(mk[a][i] - mk[a][j])]++;
                    cab[iabs(mk[b][i] - mk[b][j])]++;
                }
            memset(freeb, 0, sizeof freeb);
            memset(useb, 0, sizeof useb);
            for (int d = 1; d <= M; d++)
                if (cnt[d] - cab[d] == 0) setb(freeb, d);
            n_store = 0;
            em[0] = 0;
            dfs(1);
            rep_rulers += (u64)n_store;
            for (int s = 0; s < n_store; s++)
                for (int t = s + 1; t < n_store; t++) {
                    const u64 *p = st_mask[s].w, *q = st_mask[t].w;
                    if (((p[0] & q[0]) | (p[1] & q[1]) | (p[2] & q[2]) | (p[3] & q[3])) == 0) {
                        memcpy(mk[a], st_marks[s], sizeof(int) * K1);
                        memcpy(mk[b], st_marks[t], sizeof(int) * K1);
                        rebuild_occ();
                        full_recount();
                        if (cost == 0) { rep_succ++; return 1; }
                        fprintf(stderr, "repair produced cost %d (bug)\n", cost);
                        return 0;
                    }
                }
        }
    return 0;
}

/* ---------------- output ---------------- */
static int cmp_int(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static int out_r[MAXN][MAXK + 1];
static int cmp_ruler(const void *a, const void *b) {
    const int *x = (const int *)a, *y = (const int *)b;
    if (x[k] != y[k]) return x[k] - y[k];
    for (int i = 0; i < K1; i++)
        if (x[i] != y[i]) return x[i] - y[i];
    return 0;
}

static int verify_and_format(int *scope) {
    for (int r = 0; r < n; r++) {
        int t[MAXK + 1];
        memcpy(t, mk[r], sizeof(int) * K1);
        qsort(t, (size_t)K1, sizeof(int), cmp_int);
        if (t[0] != 0) return 0;
        if (t[1] - t[0] > t[k] - t[k - 1]) {
            int L = t[k], u[MAXK + 1];
            for (int i = 0; i < K1; i++) u[i] = L - t[k - i];
            memcpy(t, u, sizeof u);
        }
        memcpy(out_r[r], t, sizeof(int) * K1);
    }
    qsort(out_r, (size_t)n, sizeof(out_r[0]), cmp_ruler);
    static u8 seen[2 * MAXM + 4];
    memset(seen, 0, sizeof seen);
    int sc = 0;
    for (int r = 0; r < n; r++) {
        for (int i = 0; i < K1; i++) {
            if (i && out_r[r][i] <= out_r[r][i - 1]) return 0;
            for (int j = i + 1; j < K1; j++) {
                int d = out_r[r][j] - out_r[r][i];
                if (d <= 0 || seen[d]) return 0;
                seen[d] = 1;
            }
        }
        if (out_r[r][k] > sc) sc = out_r[r][k];
    }
    if (sc > M) return 0;
    *scope = sc;
    return 1;
}

static int envi(const char *name, int def) {
    char *s = getenv(name);
    return s && *s ? atoi(s) : def;
}

int main(int argc, char **argv) {
    pk_low_priority();
    if (argc < 6) {
        fprintf(stderr, "usage: pk_dts.exe n k M seed seconds [out.jsonl]\n");
        return 2;
    }
    n = atoi(argv[1]); k = atoi(argv[2]); M = atoi(argv[3]);
    u64 seed = strtoull(argv[4], 0, 10);
    double limit = atof(argv[5]);
    const char *outp = argc > 6 ? argv[6] : 0;
    K1 = k + 1;
    if (n < 1 || n > MAXN || k < 1 || k > MAXK || M < k || M > MAXM) { fprintf(stderr, "bad parameters\n"); return 2; }
    int T0 = envi("PK_T0", 10), T1 = envi("PK_T1", 10), WP = envi("PK_WP", 20);
    int STALL = envi("PK_STALL", 200000), REP = envi("PK_REP", 3);
    double PROG = (double)envi("PK_PROG", 30);
    double WALL = (double)envi("PK_WALL", 1000000); /* wall-clock safety cap, seconds */
    pk_seed(&rng, seed * 0x9E3779B97F4A7C15ULL + 12345);
    printf("pk_dts n=%d k=%d M=%d seed=%llu cpu_limit=%.0f wall_cap=%.0f T0=%d T1=%d WP=%d STALL=%d REP=%d\n", n, k, M,
           (unsigned long long)seed, limit, WALL, T0, T1, WP, STALL, REP);
    fflush(stdout);

    double w0 = pk_now(), t0 = cpu_now(), tnext = w0 + PROG;
    int walled = 0;
    random_init();
    memset(tabu, 0, sizeof tabu);
    int runbest = cost, bestever = cost;
    u64 it = 0, lastimp = 0;
    int found = 0;
    static int cr[MAXN * MAXK * MAXK], ci[MAXN * MAXK * MAXK], cj[MAXN * MAXK * MAXK];
    double tnow = t0;
    for (;;) {
        if ((it & 255) == 0) {
            tnow = cpu_now();
            double wnow = pk_now();
            if (tnow - t0 >= limit) break;
            if (wnow - w0 >= WALL) { walled = 1; break; }
            if (wnow >= tnext) {
                printf("progress wall=%.0f cpu=%.1f moves=%llu evals=%llu best=%d cur=%d restarts=%llu rep=%llu/%llu/%llu\n",
                       wnow - w0, tnow - t0, (unsigned long long)n_moves, (unsigned long long)n_evals, bestever, cost,
                       (unsigned long long)n_restarts, (unsigned long long)rep_calls,
                       (unsigned long long)rep_attempts, (unsigned long long)rep_succ);
                fflush(stdout);
                tnext += PROG;
            }
        }
        if (cost == 0) { found = 1; break; }
        if (cost <= REP && try_repair()) { found = 1; break; }
        /* collect conflicting pairs */
        int nc = 0;
        for (int r = 0; r < n; r++)
            for (int i = 0; i < K1; i++)
                for (int j = i + 1; j < K1; j++)
                    if (cnt[iabs(mk[r][i] - mk[r][j])] > 1) { cr[nc] = r; ci[nc] = i; cj[nc] = j; nc++; }
        int c = (int)pk_below(&rng, (u64)nc);
        int r = cr[c], a = ci[c], b = cj[c];
        int mr, mi, mp;
        if ((int)pk_below(&rng, 1000) < WP) {
            mr = r;
            mi = (a == 0) ? b : (pk_below(&rng, 2) ? a : b);
            do mp = 1 + (int)pk_below(&rng, (u64)M); while (occ[r][mp]);
        } else {
            bm_delta = INT_MAX; bm_ties = 0;
            if (a != 0) eval_mark(r, a, it, runbest);
            eval_mark(r, b, it, runbest);
            if (bm_ties == 0) { /* everything tabu: random move */
                mr = r; mi = b;
                do mp = 1 + (int)pk_below(&rng, (u64)M); while (occ[r][mp]);
            } else { mr = bm_r; mi = bm_i; mp = bm_p; }
        }
        int oldx = mk[mr][mi];
        apply_move(mr, mi, mp);
        tabu[mr][oldx] = it + (u64)T0 + (T1 > 0 ? pk_below(&rng, (u64)T1 + 1) : 0);
        n_moves++;
        it++;
        if (cost < runbest) { runbest = cost; lastimp = it; }
        if (cost < bestever) bestever = cost;
        if (it - lastimp > (u64)STALL && cost > 0) {
            random_init();
            memset(tabu, 0, sizeof tabu);
            runbest = cost; lastimp = it;
            n_restarts++;
        }
    }
    double el = cpu_now() - t0, wel = pk_now() - w0;
    if (el <= 0) el = 1e-3;
    int scope = -1;
    if (found) {
        bestever = 0;
        if (!verify_and_format(&scope)) { fprintf(stderr, "internal verification FAILED\n"); found = 0; }
    }
    if (found) {
        static char line[8192];
        int L = 0;
        L += snprintf(line + L, sizeof line - L, "{\"n\":%d,\"k\":%d,\"scope\":%d,\"rulers\":[", n, k, scope);
        for (int r = 0; r < n; r++) {
            L += snprintf(line + L, sizeof line - L, "%s[", r ? "," : "");
            for (int i = 0; i < K1; i++) L += snprintf(line + L, sizeof line - L, "%s%d", i ? "," : "", out_r[r][i]);
            L += snprintf(line + L, sizeof line - L, "]");
        }
        L += snprintf(line + L, sizeof line - L,
                      "],\"seed\":%llu,\"seconds\":%.3f,\"moves\":%llu,\"M\":%d,\"evals\":%llu,\"wall_seconds\":%.1f,\"clock\":\"cpu\"}\n",
                      (unsigned long long)seed, el, (unsigned long long)n_moves, M, (unsigned long long)n_evals, wel);
        printf("SOLUTION %s", line);
        if (outp) {
            FILE *f = fopen(outp, "a");
            if (f) { fputs(line, f); fclose(f); } else fprintf(stderr, "cannot open %s\n", outp);
        }
    }
    printf("summary n=%d k=%d M=%d seed=%llu found=%d walled=%d wall=%.1f scope=%d seconds=%.3f moves=%llu moves_per_s=%.0f evals=%llu "
           "evals_per_s=%.0f best_cost=%d restarts=%llu repair_calls=%llu repair_attempts=%llu repair_successes=%llu "
           "repair_rulers=%llu repair_overflow=%llu\n",
           n, k, M, (unsigned long long)seed, found, walled, wel, scope, el, (unsigned long long)n_moves, (double)n_moves / el,
           (unsigned long long)n_evals, (double)n_evals / el, bestever, (unsigned long long)n_restarts,
           (unsigned long long)rep_calls, (unsigned long long)rep_attempts, (unsigned long long)rep_succ,
           (unsigned long long)rep_rulers, (unsigned long long)rep_overflow);
    fflush(stdout);
    return found ? 0 : 1;
}
