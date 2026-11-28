/* pk.h - minimal libc / Win32 declarations.
 *
 * The only C compiler on this machine is the clang bundled with the Lean toolchain.
 * It ships the freestanding headers (stdint.h, stddef.h, stdarg.h, stdbool.h, limits.h)
 * but NO hosted libc headers (no stdio.h, stdlib.h, string.h, time.h).
 * So every search program includes this file instead and links against the bundled UCRT import libs.
 * Add a prototype here if you need another libc function; do not try to #include <stdio.h>.
 */
#ifndef PK_H
#define PK_H
#include <stdint.h>
#include <stddef.h>
#include <stdarg.h>
#include <stdbool.h>
#include <limits.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef uint16_t u16;
typedef uint8_t u8;
typedef int64_t i64;
typedef unsigned __int128 u128;

/* stdio */
typedef struct _iobuf FILE;
FILE *__acrt_iob_func(unsigned idx);
#define stdin (__acrt_iob_func(0))
#define stdout (__acrt_iob_func(1))
#define stderr (__acrt_iob_func(2))
int printf(const char *fmt, ...);
int fprintf(FILE *f, const char *fmt, ...);
int sprintf(char *buf, const char *fmt, ...);
int snprintf(char *buf, size_t n, const char *fmt, ...);
int sscanf(const char *s, const char *fmt, ...);
int fscanf(FILE *f, const char *fmt, ...);
int puts(const char *s);
int fputs(const char *s, FILE *f);
char *fgets(char *buf, int n, FILE *f);
FILE *fopen(const char *path, const char *mode);
int fclose(FILE *f);
int fflush(FILE *f);
size_t fread(void *p, size_t sz, size_t n, FILE *f);
size_t fwrite(const void *p, size_t sz, size_t n, FILE *f);
int _fseeki64(FILE *f, long long off, int whence);
long long _ftelli64(FILE *f);
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#define EOF (-1)

/* stdlib */
void *malloc(size_t n);
void *calloc(size_t n, size_t sz);
void *realloc(void *p, size_t n);
void free(void *p);
void exit(int code) __attribute__((noreturn));
void abort(void) __attribute__((noreturn));
int atoi(const char *s);
long long atoll(const char *s);
unsigned long long strtoull(const char *s, char **end, int base);
long long strtoll(const char *s, char **end, int base);
double atof(const char *s);
void qsort(void *base, size_t n, size_t sz, int (*cmp)(const void *, const void *));
char *getenv(const char *name);

/* string */
void *memcpy(void *d, const void *s, size_t n);
void *memmove(void *d, const void *s, size_t n);
void *memset(void *d, int c, size_t n);
int memcmp(const void *a, const void *b, size_t n);
size_t strlen(const char *s);
int strcmp(const char *a, const char *b);
int strncmp(const char *a, const char *b, size_t n);
char *strcpy(char *d, const char *s);
char *strchr(const char *s, int c);

/* Win32 (kernel32) */
u64 __stdcall GetTickCount64(void);
void *__stdcall GetCurrentProcess(void);
int __stdcall SetPriorityClass(void *process, unsigned long cls);
unsigned long __stdcall GetCurrentProcessId(void);
void __stdcall Sleep(unsigned long ms);
#define PK_BELOW_NORMAL_PRIORITY_CLASS 0x00004000UL
#define PK_IDLE_PRIORITY_CLASS 0x00000040UL

/* Call first thing in main(): machine is shared, long jobs must run below normal priority. */
static inline void pk_low_priority(void) { SetPriorityClass(GetCurrentProcess(), PK_BELOW_NORMAL_PRIORITY_CLASS); }
/* Wall-clock seconds since boot. */
static inline double pk_now(void) { return (double)GetTickCount64() / 1000.0; }

/* xoshiro256** PRNG, seeded with splitmix64. */
typedef struct { u64 s[4]; } pk_rng;
static inline u64 pk_splitmix(u64 *x) { u64 z = (*x += 0x9E3779B97F4A7C15ULL); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return z ^ (z >> 31); }
static inline void pk_seed(pk_rng *r, u64 seed) { for (int i = 0; i < 4; i++) r->s[i] = pk_splitmix(&seed); }
static inline u64 pk_rotl(u64 x, int k) { return (x << k) | (x >> (64 - k)); }
static inline u64 pk_next(pk_rng *r) { u64 *s = r->s; u64 res = pk_rotl(s[1] * 5, 7) * 9, t = s[1] << 17; s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = pk_rotl(s[3], 45); return res; }
/* Uniform integer in [0, n). */
static inline u64 pk_below(pk_rng *r, u64 n) { return (u64)(((u128)pk_next(r) * n) >> 64); }

#endif
