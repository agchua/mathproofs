#include "cr2.h"
/* cr2_m_lratchk.c - small independent checker for TEXT LRAT proofs (as written by CaDiCaL with
 * --lrat --no-binary), RUP steps only; any RAT step (negative hint) is rejected.
 *
 * Usage: cr2_m_lratchk.exe formula.cnf proof.lrat
 * Prints "LRAT CHECK OK: empty clause derived ..." and exits 0 iff every addition step up to and
 * including an empty clause is verified by unit propagation over exactly its listed hints, in order:
 *   - the negation of the new clause is assigned;
 *   - each hint clause must have at most one non-falsified literal: none = conflict (the step is
 *     verified); one = that literal is assigned true (a no-op if it is already true, as in the
 *     reference lrat-check); two or more = error. Skipping a redundant hint cannot make an invalid
 *     step pass, because a step passes only when propagation over the hints reaches a conflict;
 *   - hints must refer to live clauses (original clauses are numbered 1..m in file order);
 *   - new ids must increase and exceed m; deletions remove clauses.
 * Exit 1 on any failure (with the line number), 2 on usage / IO errors. */

static int V, M;
static int **cls;      /* cls[id] -> literal array, terminated by 0 */
static long long cap;
static signed char *val; /* val[v] in {-1,0,1} */
static int *trail; static int tn;

static char *buf; static long long blen, bpos; static long long lineno = 1;

static int readfile(const char *p) {
    FILE *f = fopen(p, "rb");
    if (!f) return 0;
    _fseeki64(f, 0, SEEK_END); long long n = _ftelli64(f); _fseeki64(f, 0, SEEK_SET);
    buf = (char *)malloc((size_t)n + 1);
    if (!buf) { fclose(f); return 0; }
    blen = (long long)fread(buf, 1, (size_t)n, f); buf[blen] = 0; bpos = 0; lineno = 1;
    fclose(f);
    return 1;
}
/* next token: returns 1 and sets *x (int) or *isd for 'd'; skips comment lines starting with 'c' */
static int next_tok(long long *x, int *isd) {
    for (;;) {
        while (bpos < blen && (buf[bpos] == ' ' || buf[bpos] == '\t' || buf[bpos] == '\r' || buf[bpos] == '\n')) { if (buf[bpos] == '\n') lineno++; bpos++; }
        if (bpos >= blen) return 0;
        if (buf[bpos] == 'c') { while (bpos < blen && buf[bpos] != '\n') bpos++; continue; }
        break;
    }
    *isd = 0;
    if (buf[bpos] == 'd') { *isd = 1; bpos++; return 1; }
    int neg = 0; if (buf[bpos] == '-') { neg = 1; bpos++; }
    if (buf[bpos] < '0' || buf[bpos] > '9') { printf("parse error at line %lld\n", lineno); exit(1); }
    long long v = 0;
    while (bpos < blen && buf[bpos] >= '0' && buf[bpos] <= '9') { v = v * 10 + (buf[bpos] - '0'); bpos++; }
    *x = neg ? -v : v;
    return 1;
}
static void ensure(long long id) {
    if (id < cap) return;
    long long nc = cap ? cap : 1024;
    while (nc <= id) nc *= 2;
    cls = (int **)realloc(cls, sizeof(int *) * (size_t)nc);
    for (long long k = cap; k < nc; k++) cls[k] = NULL;
    cap = nc;
}
static inline int litval(int l) { int v = val[l > 0 ? l : -l]; return l > 0 ? v : -v; }
static inline void assign(int l) { val[l > 0 ? l : -l] = (signed char)(l > 0 ? 1 : -1); trail[tn++] = l > 0 ? l : -l; }
static void undo(void) { while (tn) val[trail[--tn]] = 0; }

int main(int argc, char **argv) {
    if (argc < 3) { printf("usage: cr2_m_lratchk formula.cnf proof.lrat\n"); exit(2); }
    if (!readfile(argv[1])) { printf("cannot read %s\n", argv[1]); exit(2); }
    /* header */
    while (bpos < blen && buf[bpos] != 'p') { while (bpos < blen && buf[bpos] != '\n') bpos++; bpos++; }
    if (sscanf(buf + bpos, "p cnf %d %d", &V, &M) != 2) { printf("bad header\n"); exit(2); }
    while (bpos < blen && buf[bpos] != '\n') bpos++;
    val = (signed char *)calloc((size_t)V + 1, 1);
    trail = (int *)malloc(sizeof(int) * ((size_t)V + 1));
    ensure(M + 1);
    int *tmp = (int *)malloc(sizeof(int) * ((size_t)V + 2)); int tl = 0;
    long long x; int isd; long long id = 1;
    while (next_tok(&x, &isd)) {
        if (isd) { printf("unexpected d in CNF\n"); exit(1); }
        if (x == 0) {
            if (id > M) { printf("more clauses than header says\n"); exit(1); }
            int *c = (int *)malloc(sizeof(int) * (size_t)(tl + 1));
            memcpy(c, tmp, sizeof(int) * (size_t)tl); c[tl] = 0; cls[id++] = c; tl = 0;
        } else {
            if (x > V || x < -V) { printf("literal out of range in CNF\n"); exit(1); }
            if (tl > V) { printf("clause too long\n"); exit(1); }
            tmp[tl++] = (int)x;
        }
    }
    if (id != M + 1) { printf("CNF has %lld clauses, header %d\n", id - 1, M); exit(1); }
    free(buf);
    if (!readfile(argv[2])) { printf("cannot read %s\n", argv[2]); exit(2); }
    long long last = M, steps = 0, dels = 0;
    int *hints = NULL; long long hcap = 0;
    for (;;) {
        long long sid;
        if (!next_tok(&sid, &isd)) break;
        if (isd || sid <= 0) { printf("line %lld: bad step id\n", lineno); exit(1); }
        long long t; int d2;
        if (!next_tok(&t, &d2)) { printf("line %lld: truncated\n", lineno); exit(1); }
        if (d2) { /* deletion: ids until 0 */
            for (;;) {
                if (!next_tok(&t, &d2) || d2) { printf("line %lld: bad deletion\n", lineno); exit(1); }
                if (t == 0) break;
                if (t < 0 || t >= cap || !cls[t]) { printf("line %lld: deleting unknown clause %lld\n", lineno, t); exit(1); }
                free(cls[t]); cls[t] = NULL; dels++;
            }
            continue;
        }
        /* addition: literals until 0 (first one already read in t), then hints until 0 */
        if (sid <= last) { printf("line %lld: id %lld not increasing\n", lineno, sid); exit(1); }
        tl = 0;
        while (t != 0) {
            if (t > V || t < -V) { printf("line %lld: literal out of range\n", lineno); exit(1); }
            if (tl > V) { printf("line %lld: clause too long\n", lineno); exit(1); }
            tmp[tl++] = (int)t;
            if (!next_tok(&t, &d2) || d2) { printf("line %lld: truncated clause\n", lineno); exit(1); }
        }
        long long hn = 0;
        for (;;) {
            if (!next_tok(&t, &d2) || d2) { printf("line %lld: truncated hints\n", lineno); exit(1); }
            if (t == 0) break;
            if (hn == hcap) { hcap = hcap ? 2 * hcap : 1024; hints = (int *)realloc(hints, sizeof(int) * (size_t)hcap); }
            hints[hn++] = (int)t;
        }
        /* RUP check */
        int taut = 0;
        for (int k = 0; k < tl; k++) {
            int v = litval(tmp[k]);
            if (v > 0) { taut = 1; break; }     /* complementary literals in the clause */
            if (v == 0) assign(-tmp[k]);
        }
        int ok = taut;
        for (long long h = 0; h < hn && !ok; h++) {
            int hid = hints[h];
            if (hid < 0) { printf("line %lld: RAT hint not supported\n", lineno); exit(1); }
            if (hid >= cap || !cls[hid]) { printf("line %lld: hint %d is not a live clause\n", lineno, hid); exit(1); }
            /* as in lrat-check: count the literals that are not falsified (true or open) */
            int *c = cls[hid]; int open = 0, ol = 0;
            for (int k = 0; c[k]; k++) {
                int v = litval(c[k]);
                if (v >= 0) { if (open == 0 || ol != c[k]) { open++; ol = c[k]; } }
            }
            if (open == 0) { ok = 1; break; }
            if (open > 1) { printf("line %lld: hint %d is not unit\n", lineno, hid); exit(1); }
            if (litval(ol) == 0) assign(ol);   /* a hint whose only non-false literal is already true is a no-op */
        }
        undo();
        if (!ok) { printf("line %lld: step %lld not verified (no conflict)\n", lineno, sid); exit(1); }
        ensure(sid);
        int *c = (int *)malloc(sizeof(int) * (size_t)(tl + 1));
        memcpy(c, tmp, sizeof(int) * (size_t)tl); c[tl] = 0; cls[sid] = c;
        last = sid; steps++;
        if (tl == 0) {
            printf("LRAT CHECK OK: empty clause derived at step id %lld (%lld additions, %lld deletions checked; formula %d vars %d clauses)\n",
                   sid, steps, dels, V, M);
            fflush(stdout);
            exit(0);
        }
    }
    printf("LRAT CHECK FAILED: no empty clause in proof (%lld additions)\n", steps);
    fflush(stdout);
    exit(1);
}
