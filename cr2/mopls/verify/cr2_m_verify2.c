#include "cr2.h"
/* cr2_m_verify2.c - verifier 2 (C), written independently of verifier 1.
 *
 * Usage: cr2_m_verify2.exe witness1.txt [witness2.txt ...]
 * Witness file: first integer n, then 4 integers per tuple (row col sym1 sym2, 0-based).
 *
 * Packing: compares every pair of tuples and counts equal coordinates (must be <= 1).
 * Maximality: builds the 4-partite graph G whose parts are the 4 coordinates (n vertices each);
 * vertex (i,a) and vertex (j,b), i<j, are joined iff NO tuple of C has t_i=a and t_j=b
 * ("unused pair"). A tuple t of [n]^4 is not covered iff {(0,t0),(1,t1),(2,t2),(3,t3)} is a
 * 4-clique of G. C is maximal iff G has no 4-clique with one vertex in each part; searched
 * by depth-first extension with adjacency bitmasks.
 * Exit code 0 iff every file passes. */

#define MAXN 64
static u64 adj[4][MAXN][4]; /* adj[i][a][j]: bitmask of b such that (i,a)-(j,b) is an edge of G */

static int check(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { printf("%s: cannot open\n", path); return 0; }
    int n = 0;
    if (fscanf(f, "%d", &n) != 1 || n < 1 || n > MAXN) { printf("%s: bad n\n", path); fclose(f); return 0; }
    int cap = 1024, m = 0;
    int *T = (int *)malloc(sizeof(int) * 4 * cap);
    int v[4];
    for (;;) {
        int got = 0;
        for (int k = 0; k < 4; k++) { if (fscanf(f, "%d", &v[k]) == 1) got++; else break; }
        if (got == 0) break;
        if (got != 4) { printf("%s: truncated tuple\n", path); fclose(f); free(T); return 0; }
        if (m == cap) { cap *= 2; T = (int *)realloc(T, sizeof(int) * 4 * cap); }
        for (int k = 0; k < 4; k++) T[4 * m + k] = v[k];
        m++;
    }
    fclose(f);
    int ok = 1;
    for (int p = 0; p < m && ok; p++)
        for (int k = 0; k < 4; k++)
            if (T[4 * p + k] < 0 || T[4 * p + k] >= n) { printf("%s: value out of range in tuple %d\n", path, p); ok = 0; break; }
    /* packing by pairwise comparison */
    for (int p = 0; p < m && ok; p++)
        for (int q = p + 1; q < m; q++) {
            int eq = 0;
            for (int k = 0; k < 4; k++) eq += (T[4 * p + k] == T[4 * q + k]);
            if (eq >= 2) { printf("%s: tuples %d and %d agree in %d coordinates\n", path, p, q, eq); ok = 0; break; }
        }
    long long uncovered = 0;
    int ex[4] = {0, 0, 0, 0};
    if (ok) {
        u64 full = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
        for (int i = 0; i < 4; i++) for (int a = 0; a < n; a++) for (int j = 0; j < 4; j++) adj[i][a][j] = (i == j) ? 0 : full;
        for (int p = 0; p < m; p++)
            for (int i = 0; i < 4; i++)
                for (int j = 0; j < 4; j++)
                    if (i != j) adj[i][T[4 * p + i]][j] &= ~(1ULL << T[4 * p + j]);
        /* 4-cliques: a in part 0, b in N(a) in part 1, c in N(a)&N(b) in part 2, d in N(a)&N(b)&N(c) in part 3 */
        for (int a = 0; a < n; a++) {
            u64 B = adj[0][a][1];
            while (B) {
                int b = __builtin_ctzll(B); B &= B - 1;
                u64 Cm = adj[0][a][2] & adj[1][b][2];
                while (Cm) {
                    int c = __builtin_ctzll(Cm); Cm &= Cm - 1;
                    u64 D = adj[0][a][3] & adj[1][b][3] & adj[2][c][3];
                    if (D && uncovered == 0) { ex[0] = a; ex[1] = b; ex[2] = c; ex[3] = __builtin_ctzll(D); }
                    uncovered += __builtin_popcountll(D);
                }
            }
        }
        if (uncovered) { printf("%s: %lld uncovered tuples, e.g. (%d,%d,%d,%d)\n", path, uncovered, ex[0], ex[1], ex[2], ex[3]); ok = 0; }
    }
    printf("%s n=%d |C|=%d %s\n", path, n, m, ok ? "PASS" : "FAIL");
    free(T);
    return ok;
}

int main(int argc, char **argv) {
    int all = 1;
    for (int k = 1; k < argc; k++) all &= check(argv[k]);
    fflush(stdout);
    exit(all ? 0 : 1);
}
