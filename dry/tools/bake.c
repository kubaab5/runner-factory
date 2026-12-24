// Path-traced lightmaps for the box building. gcc -O3 -march=native -ffast-math -fopenmp bake.c -o bake -lm ; ./bake level.txt outdir spp density
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static inline V v(float a, float b, float c) { V r = {a, b, c}; return r; }
static inline V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V mul(V a, float s) { return v(a.x * s, a.y * s, a.z * s); }
static inline V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
typedef struct { float a[3], b[3]; int m, z; V e; float d; } Box;
typedef struct { float lo[3], hi[3]; int l, r, s, n; } Node;
static Box *B, *S; static int N, NS, NL, L[64]; static Node *T; static int NT; static int *I;
static const V ALB[9] = {{.30, .31, .29}, {.24, .27, .26}, {.1, .1, .1}, {.26, .27, .26}, {.30, .17, .10}, {0, 0, 0}, {.8, .8, .8}, {.08, .24, .20}, {.7, .08, .05}};
static int ax; static int cmp(const void *p, const void *q) { const Box *a = &S[*(int *)p], *b = &S[*(int *)q]; float d = a->a[ax] + a->b[ax] - b->a[ax] - b->b[ax]; return d < 0 ? -1 : d > 0; }
static int build(int s, int n) {
  int k = NT++; Node *t = &T[k]; for (int i = 0; i < 3; i++) { t->lo[i] = 1e9; t->hi[i] = -1e9; }
  for (int j = s; j < s + n; j++) for (int i = 0; i < 3; i++) { t->lo[i] = fminf(t->lo[i], S[I[j]].a[i]); t->hi[i] = fmaxf(t->hi[i], S[I[j]].b[i]); }
  t->s = s; t->n = n; t->l = t->r = -1; if (n <= 3) return k;
  ax = 0; float best = 0; for (int i = 0; i < 3; i++) if (t->hi[i] - t->lo[i] > best) { best = t->hi[i] - t->lo[i]; ax = i; }
  qsort(I + s, n, sizeof(int), cmp); int h = n / 2; T[k].n = 0; int l = build(s, h), r = build(s + h, n - h); T[k].l = l; T[k].r = r; return k;
}
static inline int slab(const float *lo, const float *hi, const float *o, const float *id, float tm, float *tn, int *axis) {
  float t0 = 1e-4f, t1 = tm; int a = -1;
  for (int i = 0; i < 3; i++) { float n = (lo[i] - o[i]) * id[i], f = (hi[i] - o[i]) * id[i]; if (n > f) { float q = n; n = f; f = q; } if (n > t0) { t0 = n; a = i; } if (f < t1) t1 = f; if (t0 > t1) return 0; }
  *tn = t0; *axis = a; return 1;
}
// returns hit box index or -1; any=1 stops at the first hit
static int trace(V o, V d, float tm, float *th, int *axis, int any) {
  float O[3] = {o.x, o.y, o.z}, D[3] = {1 / (fabsf(d.x) < 1e-8f ? 1e-8f : d.x), 1 / (fabsf(d.y) < 1e-8f ? 1e-8f : d.y), 1 / (fabsf(d.z) < 1e-8f ? 1e-8f : d.z)};
  int st[64], sp = 0, hit = -1; st[sp++] = 0; float t; int a;
  while (sp) { Node *n = &T[st[--sp]]; if (!slab(n->lo, n->hi, O, D, tm, &t, &a)) continue;
    if (n->l < 0) { for (int j = n->s; j < n->s + n->n; j++) { Box *b = &S[I[j]]; if (slab(b->a, b->b, O, D, tm, &t, &a) && a >= 0) { tm = t; hit = I[j]; *th = t; *axis = a; if (any) return hit; } } }
    else { st[sp++] = n->l; st[sp++] = n->r; } }
  return hit;
}
static int inside(V p) { for (int i = 0; i < NS; i++) if (p.x > S[i].a[0] && p.x < S[i].b[0] && p.y > S[i].a[1] && p.y < S[i].b[1] && p.z > S[i].a[2] && p.z < S[i].b[2]) return 1; return 0; }
typedef unsigned long long u64; static inline float rnd(u64 *s) { *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17; return (float)((*s >> 40) / 16777216.0); }
static V water(V a, V b) { // light lost on the part of the way under water
  float ya = a.y, yb = b.y, l = sqrtf((a.x - b.x) * (a.x - b.x) + (ya - yb) * (ya - yb) + (a.z - b.z) * (a.z - b.z)), f = 0;
  if (ya < 0 && yb < 0) f = 1; else if (ya < 0) f = -ya / (yb - ya); else if (yb < 0) f = -yb / (ya - yb); l *= f; return v(expf(-1.1f * l), expf(-.62f * l), expf(-.55f * l)); }
static V direct(V p, V n, int zone, u64 *s, int deep) {
  V r = {0, 0, 0};
  for (int k = 0; k < NL; k++) { Box *b = &B[L[k]]; if (abs(b->z - zone) > 1) continue;
    float w[3]; for (int i = 0; i < 3; i++) w[i] = b->b[i] - b->a[i]; int t = w[0] < w[1] ? (w[0] < w[2] ? 0 : 2) : (w[1] < w[2] ? 1 : 2);
    float q[3]; for (int i = 0; i < 3; i++) q[i] = i == t ? (b->a[i] + b->b[i]) / 2 : b->a[i] + w[i] * rnd(s);
    float A = 1; for (int i = 0; i < 3; i++) if (i != t) A *= w[i];
    V lp = v(q[0], q[1], q[2]), d = add(lp, mul(p, -1)); float l2 = dot(d, d), l = sqrtf(l2); d = mul(d, 1 / l); float c = dot(d, n); if (c <= 0) continue; float cl = fabsf(t == 0 ? d.x : t == 1 ? d.y : d.z);
    float g = c * cl * A / (l2 + 0.05f); if (g * (b->e.x + b->e.y + b->e.z) < (deep ? 4e-3f : 1.5e-3f)) continue; float th; int a2; if (trace(p, d, l - 0.06f, &th, &a2, 1) >= 0) continue;
    r = add(r, had(mul(b->e, g), water(p, lp))); }
  return r;
}
static V cosdir(V n, u64 *s) { float u = 6.2831853f * rnd(s), z = 1 - 2 * rnd(s), r = sqrtf(fmaxf(0, 1 - z * z)); V d = add(n, v(r * cosf(u), r * sinf(u), z)); float l = sqrtf(dot(d, d)); return l < 1e-4f ? n : mul(d, 1 / l); }
static V irr(V p, V n, int zone, int spp, u64 *s, int sphere) {
  V sum = {0, 0, 0};
  for (int k = 0; k < spp; k++) { V q = p, m = n, th = {1, 1, 1}; if (sphere) { float u = 6.2831853f * rnd(s), z = 1 - 2 * rnd(s), r = sqrtf(1 - z * z); m = v(r * cosf(u), z, r * sinf(u)); }
    for (int b = 0; b < 6; b++) { V dl = direct(q, m, zone, s, b); if (b) { float mx = fmaxf(dl.x, fmaxf(dl.y, dl.z)); if (mx > 1.5f) dl = mul(dl, 1.5f / mx); } sum = add(sum, had(th, dl)); V d = cosdir(m, s); float t; int a; int h = trace(q, d, 1e4, &t, &a, 0); if (h < 0) break;
      V w = add(q, mul(d, t)); th = had(had(th, ALB[S[h].m]), water(q, w)); m = a == 0 ? v(d.x > 0 ? -1 : 1, 0, 0) : a == 1 ? v(0, d.y > 0 ? -1 : 1, 0) : v(0, 0, d.z > 0 ? -1 : 1); q = add(w, mul(m, 1e-3f)); zone = S[h].z; if (b > 2) { float pr = fmaxf(th.x, fmaxf(th.y, th.z)); if (rnd(s) > pr) break; th = mul(th, 1 / pr); } } }
  return mul(sum, 1.0f / spp / 3.14159f); // radiosity / pi: ready to be multiplied by albedo
}
typedef struct { int box, face, w, h, x, y; } F;
static int fc(const void *a, const void *b) { return ((F *)b)->h - ((F *)a)->h; }
int main(int c, char **g) {
  FILE *f = fopen(g[1], "r"); int spp = atoi(g[3]); float den = atof(g[4]); if (fscanf(f, "%d", &N) != 1) return 1; B = calloc(N, sizeof(Box)); S = calloc(N, sizeof(Box)); int *id = malloc(N * 4), zs = 0;
  for (int i = 0; i < N; i++) { Box *b = &B[i]; if (fscanf(f, "%f %f %f %f %f %f %d %d %f %f %f %f", b->a, b->a + 1, b->a + 2, b->b, b->b + 1, b->b + 2, &b->m, &b->z, &b->e.x, &b->e.y, &b->e.z, &b->d) != 12) return 2; if (b->z >= zs) zs = b->z + 1; if (b->m == 5) L[NL++] = i; else { id[NS] = i; S[NS++] = *b; } }
  I = malloc(NS * 4); for (int i = 0; i < NS; i++) I[i] = i; T = calloc(2 * NS, sizeof(Node)); build(0, NS);
  char nm[256]; snprintf(nm, 256, "%s/faces.txt", g[2]); FILE *ff = fopen(nm, "w");
  for (int z = 0; z < zs; z++) {
    F *fs = malloc(NS * 6 * sizeof(F)); int nf = 0; float D = den;
    int W = 2048, H; 
    retry: nf = 0; for (int i = 0; i < NS; i++) if (S[i].z == z && S[i].d > 0) for (int k = 0; k < 6; k++) { int a = k / 2, u = (a + 1) % 3, w = (a + 2) % 3; float su = S[i].b[u] - S[i].a[u], sw = S[i].b[w] - S[i].a[w]; int any = 0;
      for (int y = 0; y < 24 && !any; y++) for (int x = 0; x < 24 && !any; x++) { float p[3]; p[a] = k & 1 ? S[i].b[a] + .004f : S[i].a[a] - .004f; p[u] = S[i].a[u] + su * (x + .5f) / 24; p[w] = S[i].a[w] + sw * (y + .5f) / 24; if (!inside(v(p[0], p[1], p[2]))) any = 1; }
      // the outside of the building is never seen
      if (any) { float p[3]; p[a] = k & 1 ? S[i].b[a] + .02f : S[i].a[a] - .02f; int seen = 0; u64 s = 77 + i * 13 + k; for (int q = 0; q < 90 && !seen; q++) { p[u] = S[i].a[u] + su * rnd(&s); p[w] = S[i].a[w] + sw * rnd(&s); V P = v(p[0], p[1], p[2]); if (inside(P)) continue; V n = {0, 0, 0}; if (a == 0) n.x = k & 1 ? 1 : -1; else if (a == 1) n.y = k & 1 ? 1 : -1; else n.z = k & 1 ? 1 : -1; float t; int ha; if (trace(P, cosdir(n, &s), 1e4, &t, &ha, 1) >= 0) { int hits = 0; for (int e = 0; e < 10; e++) hits += trace(P, cosdir(n, &s), 1e4, &t, &ha, 1) >= 0; if (hits > 4) seen = 1; } } any = seen; }
      if (!any) continue; F q = {i, k, (int)fmaxf(2, ceilf(su * D * S[i].d)) + 2, (int)fmaxf(2, ceilf(sw * D * S[i].d)) + 2, 0, 0}; if (q.w > W) q.w = W; fs[nf++] = q; }
    qsort(fs, nf, sizeof(F), fc); int x = 0, y = 0, sh = 0; for (int i = 0; i < nf; i++) { if (x + fs[i].w > W) { x = 0; y += sh; sh = 0; } fs[i].x = x; fs[i].y = y; x += fs[i].w; if (fs[i].h > sh) sh = fs[i].h; } H = y + sh; if (H > 2048) { D *= .94f; goto retry; }
    float *im = calloc(W * H * 3, 4); unsigned char *ok = calloc(W * H, 1);
#pragma omp parallel for schedule(dynamic, 1)
    for (int i = 0; i < nf; i++) { F *q = &fs[i]; Box *b = &S[q->box]; int k = q->face, a = k / 2, u = (a + 1) % 3, w = (a + 2) % 3; V n = {0, 0, 0}; if (a == 0) n.x = k & 1 ? 1 : -1; else if (a == 1) n.y = k & 1 ? 1 : -1; else n.z = k & 1 ? 1 : -1; int iw = q->w - 2, ih = q->h - 2; u64 s = 88172645463325252ull ^ ((u64)i * 1099511628211ull + z);
      float *tm = calloc(q->w * q->h * 3, 4); unsigned char *o2 = calloc(q->w * q->h, 1);
      for (int yy = 0; yy < ih; yy++) for (int xx = 0; xx < iw; xx++) { V acc = {0, 0, 0}; int cnt = 0, per = spp / 8; for (int j = 0; j < 8; j++) { float p[3]; p[a] = k & 1 ? b->b[a] + 1e-3f : b->a[a] - 1e-3f; p[u] = b->a[u] + (b->b[u] - b->a[u]) * fminf(.999f, fmaxf(.001f, (xx + rnd(&s)) / iw)); p[w] = b->a[w] + (b->b[w] - b->a[w]) * fminf(.999f, fmaxf(.001f, (yy + rnd(&s)) / ih)); V P = v(p[0], p[1], p[2]); if (inside(P)) continue; acc = add(acc, irr(P, n, b->z, per, &s, 0)); cnt++; }
        int t = ((yy + 1) * q->w + xx + 1); if (cnt) { o2[t] = 1; tm[t * 3] = acc.x / cnt; tm[t * 3 + 1] = acc.y / cnt; tm[t * 3 + 2] = acc.z / cnt; } }
      // smooth inside the face, then grow into the empty border
      for (int it = 0; it < 2; it++) { float *t2 = calloc(q->w * q->h * 3, 4); for (int yy = 1; yy <= ih; yy++) for (int xx = 1; xx <= iw; xx++) { int t = yy * q->w + xx; if (!o2[t]) continue; float l0 = tm[t * 3 + 1] + .02f, ws = 0, r[3] = {0, 0, 0}; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int t3 = t + dy * q->w + dx; if (!o2[t3]) continue; float df = fabsf(tm[t3 * 3 + 1] + .02f - l0) / l0, we = (dx ? .6f : 1) * (dy ? .6f : 1) * expf(-df * df * 14); ws += we; for (int e = 0; e < 3; e++) r[e] += we * tm[t3 * 3 + e]; } for (int e = 0; e < 3; e++) t2[t * 3 + e] = r[e] / ws; } free(tm); tm = t2; }
      for (int it = 0; it < 6; it++) { unsigned char *o3 = malloc(q->w * q->h); memcpy(o3, o2, q->w * q->h); for (int yy = 0; yy < q->h; yy++) for (int xx = 0; xx < q->w; xx++) { int t = yy * q->w + xx; if (o2[t]) continue; float r[3] = {0, 0, 0}; int nn = 0; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int a1 = xx + dx, b1 = yy + dy; if (a1 < 0 || b1 < 0 || a1 >= q->w || b1 >= q->h) continue; int t3 = b1 * q->w + a1; if (o2[t3]) { nn++; for (int e = 0; e < 3; e++) r[e] += tm[t3 * 3 + e]; } } if (nn) { o3[t] = 1; for (int e = 0; e < 3; e++) tm[t * 3 + e] = r[e] / nn; } } memcpy(o2, o3, q->w * q->h); free(o3); }
      for (int yy = 0; yy < q->h; yy++) for (int xx = 0; xx < q->w; xx++) { int t = (q->y + yy) * W + q->x + xx; for (int e = 0; e < 3; e++) im[t * 3 + e] = tm[(yy * q->w + xx) * 3 + e]; } free(tm); free(o2); }
    for (int i = 0; i < nf; i++) fprintf(ff, "%d %d %d %.6f %.6f %.6f %.6f\n", z, id[fs[i].box], fs[i].face, (fs[i].x + 1.0) / W, (fs[i].y + 1.0) / H, (fs[i].x + fs[i].w - 1.0) / W, (fs[i].y + fs[i].h - 1.0) / H);
    snprintf(nm, 256, "%s/lm%d.raw", g[2], z); FILE *o = fopen(nm, "wb"); fwrite(im, 4, W * H * 3, o); fclose(o); fprintf(stderr, "zone %d: %d faces, %dx%d, %.1f texels/m\n", z, nf, W, H, D); printf("%d %d %d\n", z, W, H); fflush(stdout); free(im); free(ok); free(fs);
  }
  fclose(ff);
  // light probes for things that move: 1.5 m grid over every zone
  snprintf(nm, 256, "%s/probes.txt", g[2]); ff = fopen(nm, "w");
  for (int z = 0; z < zs; z++) { float lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; for (int i = 0; i < NS; i++) if (S[i].z == z) for (int k = 0; k < 3; k++) { lo[k] = fminf(lo[k], S[i].a[k]); hi[k] = fmaxf(hi[k], S[i].b[k]); } int n[3]; for (int k = 0; k < 3; k++) n[k] = (int)ceilf((k == 1 ? 9.f : hi[k] - lo[k]) / 2.f) + 1; lo[1] = -1;
    int tot = n[0] * n[1] * n[2]; float *pr = calloc(tot * 3, 4);
#pragma omp parallel for schedule(dynamic, 8)
    for (int i = 0; i < tot; i++) { V p = v(lo[0] + (i % n[0]) * 2.f, lo[1] + (i / n[0] % n[1]) * 2.f, lo[2] + (i / n[0] / n[1]) * 2.f); if (inside(p)) { pr[i * 3] = -1; continue; } u64 s = 12345 + i * 7919ull; V e = irr(p, v(0, 1, 0), z, 96, &s, 1); pr[i * 3] = e.x; pr[i * 3 + 1] = e.y; pr[i * 3 + 2] = e.z; }
    fprintf(ff, "%d %f %f %f %d %d %d", z, lo[0], lo[1], lo[2], n[0], n[1], n[2]); for (int i = 0; i < tot * 3; i++) fprintf(ff, " %.4f", pr[i]); fprintf(ff, "\n"); }
  fclose(ff); return 0; }
