// Stratul 3D de zapada: o plasa construita peste teren, din inaltimea si materialul pe care le da jocul in fiecare punct.
// Doua retele in jurul camerei: una fina (0.5 m, pana la 24 m, cu urme de pasi si roti) si una rara (2 m, pana la 120 m).
// Se deseneaza dupa cladiri si inainte de umbre, fara sa scrie adancimea: umbrele si luminile jocului cad peste zapada.
typedef bool(__cdecl* Linie)(const V3&, float, BYTE*, void*&, bool, bool, bool, bool, bool, bool, void*);

enum Teren : BYTE { FARA, DRUM, TARE, MOALE };
static Teren Material(BYTE s)
{
    if (s >= 1 && s <= 3) return DRUM;                              // asfalt
    if (s == 38 || s == 39 || (s >= 45 && s <= 47) || (s >= 50 && s <= 57) || (s >= 60 && s <= 69) || (s >= 96 && s <= 100) || (s >= 154 && s <= 159) || (s >= 172 && s <= 175) || s >= 179) return FARA;     // apa, geam, garduri, masini
    if (s == 0 || (s >= 4 && s <= 8) || s == 34 || (s >= 42 && s <= 44) || s == 58 || s == 59 || (s >= 70 && s <= 73) || s == 89 || s == 101 || (s >= 134 && s <= 144) || (s >= 161 && s <= 171) || s == 178) return TARE;
    return MOALE;                                                   // iarba, pamant, nisip, stanca
}

struct Nod { int x, y; float z, zf; DWORD cand; BYTE stare, fel, alfa, lum; bool murdar; };   // stare: 0 necunoscut, 1 bun, 2 fara zapada
struct Retea { float pas; int lat; Nod* n; short (*ordine)[2]; };
static Retea gR[2] = { { .5f, 96, nullptr, nullptr }, { 2.f, 128, nullptr, nullptr } };
static inline int Mod(int a, int m) { a %= m; return a < 0 ? a + m : a; }
static inline Nod& NodLa(Retea& r, int x, int y) { return r.n[Mod(y, r.lat) * r.lat + Mod(x, r.lat)]; }
static int __cdecl AproapeS(const void* a, const void* b) { const short *p = (const short*)a, *q = (const short*)b; return (p[0] * p[0] + p[1] * p[1]) - (q[0] * q[0] + q[1] * q[1]); }

// zgomot in coordonatele lumii, 0..1
static float ZL(float x, float y, int s) { float fx = floorf(x), fy = floorf(y); int i = (int)fx, j = (int)fy; x -= fx; y -= fy; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); float a = ZarFix(i, j, s), b = ZarFix(i + 1, j, s), c = ZarFix(i, j + 1, s), d = ZarFix(i + 1, j + 1, s); a += (b - a) * x; c += (d - c) * x; return a + (c - a) * y; }
static float Relief(float x, float y) { return (ZL(x * .55f, y * .55f, 31) - .5f) * .060f + (ZL(x * 1.7f, y * 1.7f, 32) - .5f) * .022f; }

struct VS { float x, y, z; DWORD c; float u, v, s, t; };
static const int MAXQ = 16000;
static VS* gVS; static WORD* gIS;
static IDirect3DTexture9 *gTexZ, *gTexU; static IDirect3DDevice9* gTexSDe;

// ---- urmele: o harta de 64 x 64 m, care se repeta in lume, 12.5 cm pe pixel
static const int UL = 512; static const float UP = .125f;
static DWORD* gU; static bool gURand[UL]; static int gUx, gUy; static bool gUStiu;
static void TrimiteUrme(int x0, int y0, int x1, int y1)            // marginile sunt in harta (0..UL)
{
    if (!gTexU || x1 <= x0 || y1 <= y0) return; RECT r = { x0, y0, x1, y1 }; D3DLOCKED_RECT b; if (FAILED(gTexU->LockRect(0, &b, &r, 0))) return;
    for (int y = y0; y < y1; y++) memcpy((BYTE*)b.pBits + (y - y0) * b.Pitch, gU + y * UL + x0, (x1 - x0) * 4); gTexU->UnlockRect(0);
}
static void Urma(float wx, float wy, float dx, float dy, float lung, float lat, float adanc)     // elipsa orientata dupa (dx, dy)
{
    int cx = (int)floorf(wx / UP), cy = (int)floorf(wy / UP), raza = (int)((lung > lat ? lung : lat) / UP) + 2; int x0 = UL, y0 = UL, x1 = 0, y1 = 0; bool rupt = false;
    for (int j = -raza; j <= raza; j++) for (int i = -raza; i <= raza; i++)
    {
        float px = (cx + i + .5f) * UP - wx, py = (cy + j + .5f) * UP - wy, a = (px * dx + py * dy) / lung, b = (px * -dy + py * dx) / lat, d = a * a + b * b; if (d > 1.7f) continue;
        float k = adanc * (1 - Neted(.55f, 1.6f, d)); if (k <= .02f) continue; int X = Mod(cx + i, UL), Y = Mod(cy + j, UL); DWORD& p = gU[Y * UL + X];
        int R = (int)(255 - 92 * k), G = (int)(255 - 78 * k), B = (int)(255 - 56 * k), A = (int)(255 - 105 * k); if ((int)(p >> 24) <= A) continue;
        p = (DWORD)A << 24 | R << 16 | G << 8 | B; gURand[Y] = true; if (X < x0) x0 = X; if (X >= x1) x1 = X + 1; if (Y < y0) y0 = Y; if (Y >= y1) y1 = Y + 1;
    }
    if (x1 - x0 > raza * 3 || y1 - y0 > raza * 3) rupt = true;       // trece peste marginea hartii
    if (rupt) { if (y1 - y0 > raza * 3) TrimiteUrme(0, 0, UL, UL); else TrimiteUrme(0, y0, UL, y1); } else TrimiteUrme(x0, y0, x1, y1);
}
static void MutaUrme(V3 cam)                                        // ce intra din nou in harta trebuie sa fie zapada curata
{
    int nx = (int)floorf(cam.x / UP), ny = (int)floorf(cam.y / UP); int dx = nx - gUx, dy = ny - gUy;
    if (!gUStiu || abs(dx) >= UL / 2 || abs(dy) >= UL / 2) { for (int i = 0; i < UL * UL; i++) gU[i] = 0xFFFFFFFF; memset(gURand, 0, sizeof gURand); TrimiteUrme(0, 0, UL, UL); gUx = nx; gUy = ny; gUStiu = true; return; }
    if (abs(dx) < 8 && abs(dy) < 8) return;
    for (int i = 0; i < abs(dx); i++) { int X = Mod(dx > 0 ? gUx + UL / 2 + i : gUx - UL / 2 - 1 - i, UL); for (int y = 0; y < UL; y++) gU[y * UL + X] = 0xFFFFFFFF; TrimiteUrme(X, 0, X + 1, UL); }
    for (int i = 0; i < abs(dy); i++) { int Y = Mod(dy > 0 ? gUy + UL / 2 + i : gUy - UL / 2 - 1 - i, UL); for (int x = 0; x < UL; x++) gU[Y * UL + x] = 0xFFFFFFFF; gURand[Y] = false; TrimiteUrme(0, Y, UL, Y + 1); }
    gUx = nx; gUy = ny;
}
static void UmpleUrme(float dt, float ninge)                        // ninge peste urme: se umplu in cateva minute
{
    static int rand_; static float rest; rest += dt * (30 + 90 * ninge); if (rest > 8) rest = 8;
    for (; rest >= 1; rest -= 1)
    {
        rand_ = (rand_ + 1) % UL; if (!gURand[rand_]) continue; bool mai = false; DWORD* p = gU + rand_ * UL;
        for (int x = 0; x < UL; x++) { if (p[x] == 0xFFFFFFFF) continue; DWORD q = 0; for (int s = 0; s < 32; s += 8) { DWORD c = (p[x] >> s & 255) + 2; q |= (c > 255 ? 255 : c) << s; } p[x] = q; mai = true; }
        gURand[rand_] = mai; TrimiteUrme(0, rand_, UL, rand_ + 1);
    }
}

static bool PregatesteSol(IDirect3DDevice9* d)
{
    if (gTexZ && gTexSDe == d) return true;
    if (!gVS)
    {
        gVS = (VS*)malloc(sizeof(VS) * MAXQ * 4); gIS = (WORD*)malloc(sizeof(WORD) * MAXQ * 6); gU = (DWORD*)malloc(UL * UL * 4); if (!gVS || !gIS || !gU) return false;
        for (int i = 0; i < MAXQ; i++) { static const int o[6] = { 0, 1, 2, 2, 1, 3 }; for (int k = 0; k < 6; k++) gIS[i * 6 + k] = (WORD)(i * 4 + o[k]); }
        for (Retea& r : gR) { r.n = (Nod*)calloc(r.lat * r.lat, sizeof(Nod)); r.ordine = (short(*)[2])malloc(r.lat * r.lat * 4); int k = 0; for (int y = -r.lat / 2; y < r.lat / 2; y++) for (int x = -r.lat / 2; x < r.lat / 2; x++) { r.ordine[k][0] = (short)x; r.ordine[k++][1] = (short)y; } qsort(r.ordine, k, 4, AproapeS); }
    }
    gTexZ = gTexU = nullptr; if (FAILED(d->CreateTexture(256, 256, 0, 0, D3DFMT_X8R8G8B8, D3DPOOL_MANAGED, &gTexZ, nullptr)) || FAILED(d->CreateTexture(UL, UL, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &gTexU, nullptr))) { gTexZ = nullptr; return false; }
    // zapada: granulatie si valuri mici, luminate dintr-o parte, cu cateva cristale stralucitoare; se repeta la margini
    static float h[256][256], a[256][256]; auto H = [](int x, int y) { float u = (x & 255) / 256.f, v = (y & 255) / 256.f; return Zgomot(u, v, 7, 41) * 1.f + Zgomot(u, v, 19, 42) * .5f + Zgomot(u, v, 53, 43) * .28f + Zgomot(u, v, 127, 44) * .14f; };
    for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) h[y][x] = H(x, y);
    for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) { float s = (h[y][x] - h[(y + 1) & 255][(x + 1) & 255]) * .55f + (h[y][x] - 1.f) * .05f; a[y][x] = .965f + s * .85f + (ZarFix(x, y, 45) - .5f) * .025f + (ZarFix(x, y, 46) > .9985f ? .10f : 0); }
    for (DWORD n = 0; n < gTexZ->GetLevelCount(); n++)
    {
        int l = 256 >> n, p = 1 << n; D3DLOCKED_RECT b; if (FAILED(gTexZ->LockRect(n, &b, nullptr, 0))) return false;
        for (int y = 0; y < l; y++) for (int x = 0; x < l; x++) { float s = 0; for (int j = 0; j < p; j++) for (int i = 0; i < p; i++) s += a[y * p + j][x * p + i]; s = Lin(s / (p * p)); ((DWORD*)((BYTE*)b.pBits + y * b.Pitch))[x] = 0xFF000000 | (DWORD)(250 * s) << 16 | (DWORD)(252 * s) << 8 | (DWORD)(255 * s); }
        gTexZ->UnlockRect(n);
    }
    gUStiu = false; gTexSDe = d; return true;
}

static void Masoara(V3 cam, DWORD acum, LONGLONG hz)
{
    static int cadre; LARGE_INTEGER t0, t; QueryPerformanceCounter(&t0); const LONGLONG lim = hz * (cadre++ < 90 ? 7 : 2) / 1000; int facute = 0;
    for (Retea& r : gR)
    {
        int cx = (int)floorf(cam.x / r.pas), cy = (int)floorf(cam.y / r.pas);
        for (int i = 0; i < r.lat * r.lat; i++)
        {
            int x = cx + r.ordine[i][0], y = cy + r.ordine[i][1]; Nod& n = NodLa(r, x, y); bool aici = n.stare && n.x == x && n.y == y; if (aici && acum - n.cand < (n.stare == 1 ? 8000u : 1500u)) continue;
            BYTE cp[64] = {}; void* e = nullptr; V3 o = { x * r.pas + .013f, y * r.pas + .017f, cam.z + 45.f }; bool g = reinterpret_cast<Linie>(0x5674E0)(o, -1000.f, cp, e, true, false, false, false, true, false, nullptr);
            float z = *(float*)(cp + 8), nz = *(float*)(cp + 0x18); BYTE fel = g ? Material(cp[0x23]) : FARA, stare = g && fel != FARA && nz > .5f && z > -3.f ? 1 : 2;
            if (!aici || n.stare != stare || n.fel != fel || fabsf(n.z - z) > .01f) { n.x = x; n.y = y; n.z = z; n.fel = fel; n.stare = stare; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { Nod& v = NodLa(r, x + a, y + b); if (v.x == x + a && v.y == y + b) v.murdar = true; } }
            n.cand = acum + (DWORD)(ZarFix(x, y, 9) * 1500);        // nu toate odata
            if ((++facute & 7) == 0) { QueryPerformanceCounter(&t); if (t.QuadPart - t0.QuadPart > lim) return; }
        }
    }
}

static const Nod* Vecin(Retea& r, int x, int y) { Nod& n = NodLa(r, x, y); return n.stare == 1 && n.x == x && n.y == y ? &n : nullptr; }
static void Termina(Retea& r, Nod& n)
{
    n.murdar = false; if (n.stare != 1) { n.alfa = 0; n.zf = n.z; n.lum = 255; return; }
    float z = n.z, zid = 0; int fel = n.fel; static const int D[8][2] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } };
    for (int i = 0; i < 8; i++) if (const Nod* v = Vecin(r, n.x + D[i][0], n.y + D[i][1]))
    {
        float d = v->z - n.z; if ((i < 4 || r.pas > 1) && d > .03f && d < .32f && v->z > z) { z = v->z; if (r.pas < 1 && v->fel > fel) fel = v->fel; }      // namete la bordura
        if (d > .7f) zid = 1;
    }
    float X = n.x * r.pas, Y = n.y * r.pas, k = fel == DRUM ? .22f : fel == TARE ? .75f : 1.25f, gx = (Relief(X + .22f, Y) - Relief(X - .22f, Y)) / .44f * k, gy = (Relief(X, Y + .22f) - Relief(X, Y - .22f)) / .44f * k;
    // panta terenului, fara treptele de la ziduri
    auto P = [&](int ax, int ay) { const Nod *a = Vecin(r, n.x + ax, n.y + ay), *b = Vecin(r, n.x - ax, n.y - ay); float s = a && b ? (a->z - b->z) / (2 * r.pas) : 0; return fabsf(s) < .7f ? s : 0; };
    gx += P(1, 0); gy += P(0, 1); float l = 1 / sqrtf(gx * gx * 3.2f + gy * gy * 3.2f + 1), lum = .80f + .22f * Lin((-gx * 1.8f * .50f - gy * 1.8f * .36f + .79f) * l);
    float gros = fel == DRUM ? .014f : fel == TARE ? .055f : .085f, alfa = .985f;
    if (fel == DRUM) alfa = .46f + .44f * Neted(.36f, .66f, ZL(X * .42f, Y * .42f, 33) * .6f + ZL(X * 1.3f, Y * 1.3f, 34) * .4f);      // batatorita: pe alocuri se vede asfaltul
    else if (fel == TARE) alfa = .90f + .09f * ZL(X * .7f, Y * .7f, 35);
    if (zid > 0) { gros += r.pas < 1 ? .05f : 0; lum *= .90f; if (fel == DRUM) alfa = alfa < .8f ? .8f : alfa; }
    if (r.pas > 1) gros += .05f;                                   // reteaua rara sa nu intre in movile
    n.zf = z + gros + Relief(X, Y) * k; n.alfa = (BYTE)(255 * alfa); n.lum = (BYTE)(255 * Lin(lum));
}

// ---- urmele oamenilor si ale rotilor
struct Pool { BYTE* obiecte; signed char* stari; int marime; };
static bool LocSiDirectie(BYTE* e, V3& p, V3& f, V3& r) { BYTE* m = *(BYTE**)(e + 0x14); if (!m) { p = *(V3*)(e + 4); float h = *(float*)(e + 0x10); f = { -sinf(h), cosf(h), 0 }; r = { cosf(h), sinf(h), 0 }; } else { r = *(V3*)m; f = *(V3*)(m + 0x10); p = *(V3*)(m + 0x30); } float l = sqrtf(f.x * f.x + f.y * f.y); if (!(l > .2f)) return false; f = { f.x / l, f.y / l, 0 }; r = { f.y, -f.x, 0 }; return fabsf(p.x) < 20000 && fabsf(p.y) < 20000; }
static bool PeZapada(float x, float y, float z, float prag) { Retea& r = gR[0]; const Nod* n = Vecin(r, (int)floorf(x / r.pas + .5f), (int)floorf(y / r.pas + .5f)); return n && fabsf(n->z - z) < prag; }
static void Urme(V3 cam)
{
    static struct { float x, y; bool st; } ped[256]; static struct { float x, y; } roata[512][4];
    if (Pool* p = La<Pool*>(0xB74490)) if (p->obiecte && p->stari && p->marime > 0 && p->marime < 1000) for (int i = 0; i < p->marime && i < 256; i++)
    {
        if (p->stari[i] < 0) continue; BYTE* e = p->obiecte + i * 0x7C4; V3 q, f, r; if (!LocSiDirectie(e, q, f, r) || fabsf(q.x - cam.x) > 23 || fabsf(q.y - cam.y) > 23) continue;
        DWORD st = *(DWORD*)(e + 0x46C); if (st & 0x100) continue; float dx = q.x - ped[i].x, dy = q.y - ped[i].y, l = sqrtf(dx * dx + dy * dy); if (l < .42f) continue;
        ped[i].x = q.x; ped[i].y = q.y; ped[i].st = !ped[i].st; if (l > 3 || !PeZapada(q.x, q.y, q.z - 1.f, .45f)) continue;
        float s = ped[i].st ? .11f : -.11f; Urma(q.x + r.x * s, q.y + r.y * s, f.x, f.y, .19f, .095f, .95f);
    }
    if (Pool* p = La<Pool*>(0xB74494)) if (p->obiecte && p->stari && p->marime > 0 && p->marime < 1000) for (int i = 0; i < p->marime && i < 512; i++)
    {
        if (p->stari[i] < 0) continue; BYTE* e = p->obiecte + i * 0xA18; V3 q, f, r; if (!LocSiDirectie(e, q, f, r) || fabsf(q.x - cam.x) > 23 || fabsf(q.y - cam.y) > 23) continue;
        int tip = *(int*)(e + 0x594); int roti = tip == 0 || tip == 1 || tip == 2 ? 4 : tip == 9 || tip == 10 ? 1 : 0;
        for (int k = 0; k < roti; k++)
        {
            V3 w; if (roti == 4) { w = *(V3*)(e + 0x724 + k * 0x2C); if (!(*(float*)(e + 0x7D4 + k * 4) < 1.f) || !(fabsf(w.x - q.x) < 7) || !(fabsf(w.y - q.y) < 7)) continue; } else w = { q.x - f.x * .6f, q.y - f.y * .6f, q.z - .5f };
            auto& u = roata[i][k]; float dx = w.x - u.x, dy = w.y - u.y, l = sqrtf(dx * dx + dy * dy); if (l < .10f) continue; float x0 = u.x, y0 = u.y; u.x = w.x; u.y = w.y; if (l > 5 || !PeZapada(w.x, w.y, w.z, roti == 4 ? .5f : .8f)) continue;
            int n = (int)(l / .16f) + 1; for (int j = 1; j <= n; j++) Urma(x0 + dx * j / n, y0 + dy * j / n, dx / l, dy / l, .16f, roti == 4 ? .115f : .06f, .9f);
        }
    }
}

static int Plasa(Retea& r, int q, V3 cam, V3 dr, V3 sus, V3 fata, const float* vw, float lumina, const float* nuanta, int nq)
{
    int cx = (int)floorf(cam.x / r.pas), cy = (int)floorf(cam.y / r.pas), j2 = r.lat / 2 - 2; const float prag = q ? 1.7f : .52f, lim0 = q ? 96.f : 21.5f, lim1 = q ? 122.f : 23.f, ax = sqrtf(1 + vw[0] * vw[0]), ay = sqrtf(1 + vw[1] * vw[1]);
    for (int by = -j2; by < j2; by += 8) for (int bx = -j2; bx < j2; bx += 8)
    {
        // blocuri de 8 x 8 care nu se vad
        float mx = (cx + bx + 4) * r.pas - cam.x, my = (cy + by + 4) * r.pas - cam.y; const Nod& m = NodLa(r, cx + bx + 4, cy + by + 4); float mz = (m.stare ? m.z : cam.z) - cam.z, raza = r.pas * 6 + (q ? 9.f : 3.f); V3 c = { mx, my, mz }; float ad = Dot(c, fata); if (ad < -raza) continue;
        if (fabsf(Dot(c, dr)) > (ad > 0 ? ad : 0) * vw[0] + raza * ax || (m.stare && fabsf(Dot(c, sus)) > (ad > 0 ? ad : 0) * vw[1] + raza * ay + 6)) continue;
        for (int y = cy + by; y < cy + by + 8 && y < cy + j2; y++) for (int x = cx + bx; x < cx + bx + 8 && x < cx + j2; x++)
        {
            if (q && x > cx - 10 && x < cx + 9 && y > cy - 10 && y < cy + 9) continue;     // acolo este reteaua fina
            Nod* v[4] = { &NodLa(r, x, y), &NodLa(r, x + 1, y), &NodLa(r, x, y + 1), &NodLa(r, x + 1, y + 1) }; int bune = 0, jos = -1;
            for (int k = 0; k < 4; k++) { Nod& n = *v[k]; if (n.x != x + (k & 1) || n.y != y + (k >> 1) || !n.stare) { bune = -9; break; } if (n.murdar) Termina(r, n); if (n.stare == 1) { bune++; if (jos < 0 || n.z < v[jos]->z) jos = k; } }
            if (bune < 2 || nq >= MAXQ) continue;
            VS* o = gVS + nq * 4; int vazute = 0;
            for (int k = 0; k < 4; k++)
            {
                const Nod& n = *v[k]; bool rau = n.stare != 1 || n.z - v[jos]->z > prag; const Nod& s = rau ? *v[jos] : n; float X = n.x * r.pas, Y = n.y * r.pas; V3 p = { X - cam.x, Y - cam.y, s.zf - cam.z };
                float dist = sqrtf(p.x * p.x + p.y * p.y), a = s.alfa * (1 - Neted(lim0, lim1, q ? dist : (fabsf(p.x) > fabsf(p.y) ? fabsf(p.x) : fabsf(p.y)))); if (q) a *= Neted(17.f, 21.f, fabsf(p.x) > fabsf(p.y) ? fabsf(p.x) : fabsf(p.y)); if (n.stare != 1) a *= .25f; if (a > 4) vazute++;
                float L = s.lum * lumina; o[k] = { p.x, p.y, p.z, (DWORD)a << 24 | (DWORD)(L * nuanta[0]) << 16 | (DWORD)(L * nuanta[1]) << 8 | (DWORD)(L * nuanta[2]), X * .31f, Y * .31f, X / (UL * UP), Y / (UL * UP) };
            }
            if (vazute) nq++;
        }
    }
    return nq;
}

static bool Punct(V3& dr, V3& sus, V3& fata, V3& cam, float*& vw, float& np, float& fp)
{
    BYTE* rc = La<BYTE*>(0xC1703C); if (!rc) return false; BYTE* c = *(BYTE**)(rc + 4); if (!c) return false;
    dr = *(V3*)(c + 0x50); sus = *(V3*)(c + 0x60); fata = *(V3*)(c + 0x70); cam = *(V3*)(c + 0x80); vw = (float*)(rc + 0x68); np = *(float*)(rc + 0x80); fp = *(float*)(rc + 0x84);
    return cam.z < 900.f && fabsf(cam.x) < 20000.f && vw[0] > .01f && vw[1] > .01f && np > 0 && fp > np;
}

// Cerul de iarna: vremurile 7, 12 si 15 primesc culorile gri din San Fierro (innorat), fara galben; viscolul are si ceata
static void CerDeIarna()
{
    static bool gata; if (gata) return; gata = true; static const DWORD FARA_CULOARE[] = { 0xB7B6D8, 0xB7B620, 0xB7B568, 0xB7B4B0, 0xB7B3F8, 0xB7B340, 0xB7AFA8, 0xB7A878, 0xB7A598, 0xB7A2B8, 0xB7A200, 0xB7A148, 0xB7A090, 0xB79FD8 };
    static const DWORD RGB_[][3] = { { 0xB7C3C8, 0xB7C310, 0xB7C258 }, { 0xB7C1A0, 0xB7C0E8, 0xB7C030 }, { 0xB7BF78, 0xB7BEC0, 0xB7BE08 }, { 0xB7BD50, 0xB7BC98, 0xB7BBE0 }, { 0xB7BB28, 0xB7BA70, 0xB7B9B8 }, { 0xB7B900, 0xB7B848, 0xB7B790 }, { 0xB7AEF0, 0xB7AE38, 0xB7AD80 }, { 0xB7ACC8, 0xB7AC10, 0xB7AB58 }, { 0xB7AAA0, 0xB7A9E8, 0xB7A930 }, { 0xB7A7C0, 0xB7A708, 0xB7A650 }, { 0xB7A4E0, 0xB7A428, 0xB7A370 } };
    if (!La<BYTE>(0xB7BD50 + 4 * 23 + 7) && !La<BYTE>(0xB7BC98 + 4 * 23 + 7)) { gata = false; return; }      // tabelul inca nu este citit
    for (int h = 0; h < 8; h++) for (int w : { 12, 15, 7 })
    {
        int de = h * 23 + 7, la = h * 23 + w; for (DWORD a : FARA_CULOARE) La<BYTE>(a + la) = La<BYTE>(a + de);
        for (auto& c : RGB_) { float r = La<BYTE>(c[0] + de), g = La<BYTE>(c[1] + de), b = La<BYTE>(c[2] + de), l = r * .3f + g * .59f + b * .11f, v[3] = { l * .965f, l * 1.f, l * 1.06f }, k[3] = { r, g, b }; for (int i = 0; i < 3; i++) { float x = k[i] * .2f + v[i] * .8f; La<BYTE>(c[i] + la) = (BYTE)(x > 255 ? 255 : x); } }
        short dep = La<short>(0xB7B1D0 + de * 2), ceata = La<short>(0xB7B060 + de * 2); La<short>(0xB7B1D0 + la * 2) = w == 15 ? 330 : dep; La<short>(0xB7B060 + la * 2) = w == 15 ? (short)-40 : ceata;
    }
}

extern "C" __declspec(dllexport) float gTimpSol = 0;                // milisecunde de calcul pe cadru, fara desenare
static bool Iarna()
{
    static bool da; if (!da) { SYSTEMTIME st; GetLocalTime(&st); int v = La<short>(0xC8131C); da = st.wMonth == 12 || st.wMonth <= 2 || v == 7 || v == 12 || v == 15; } return da;
}
static void DeseneazaSol()
{
    static LARGE_INTEGER hz, ultim; LARGE_INTEGER t; if (!hz.QuadPart) { QueryPerformanceFrequency(&hz); QueryPerformanceCounter(&ultim); } QueryPerformanceCounter(&t); float dt = (float)((t.QuadPart - ultim.QuadPart) / (double)hz.QuadPart); ultim = t; if (dt > .1f) dt = .1f;
    if (!Iarna()) return; CerDeIarna(); if (La<int>(0xB72914) != 0) return;
    IDirect3DDevice9* d = La<IDirect3DDevice9*>(0xC97C28); V3 dr, sus, fata, cam; float *vw, np, fp; if (!d || !Punct(dr, sus, fata, cam, vw, np, fp) || !Textura(d) || !PregatesteSol(d)) return;
    static bool spus; if (!spus) { spus = true; Scrie("strat 3D de zapada pornit"); }
    DWORD acum = GetTickCount(); Masoara(cam, acum, hz.QuadPart); MutaUrme(cam); Urme(cam); int v = La<short>(0xC8131C); UmpleUrme(dt, v == 7 ? .4f : v == 12 ? 1.f : v == 15 ? 2.f : 0.f);
    float ora = La<BYTE>(0xB70153) + La<BYTE>(0xB70152) / 60.f, zi = Neted(5.5f, 8.f, ora) * (1 - Neted(18.f, 20.5f, ora)), lumina = .47f + .53f * zi, nuanta[3] = { .82f + .17f * zi, .89f + .106f * zi, 1.f };
    LARGE_INTEGER c0, c1; c0 = t;
    int rar = Plasa(gR[1], 1, cam, dr, sus, fata, vw, lumina, nuanta, 0), tot = Plasa(gR[0], 0, cam, dr, sus, fata, vw, lumina, nuanta, rar); if (!tot) return;
    QueryPerformanceCounter(&c1); gTimpSol += ((float)((c1.QuadPart - c0.QuadPart) * 1000.0 / hz.QuadPart) - gTimpSol) * .05f; static int cadre; if (++cadre == 2000) Scrie("calcul zapada, microsecunde pe cadru (hex)", (DWORD)(gTimpSol * 1000));

    D3DMATRIX lume = {}, ved, pro, vl, vv, vp; lume._11 = lume._22 = lume._33 = lume._44 = 1; Matrici(d, dr, sus, fata, vw, np, fp, ved, pro);
    d->GetTransform(D3DTS_WORLD, &vl); d->GetTransform(D3DTS_VIEW, &vv); d->GetTransform(D3DTS_PROJECTION, &vp); IDirect3DStateBlock9* stare = nullptr; if (FAILED(d->CreateStateBlock(D3DSBT_ALL, &stare)) || !stare) return;
    d->SetTransform(D3DTS_WORLD, &lume); d->SetTransform(D3DTS_VIEW, &ved); d->SetTransform(D3DTS_PROJECTION, &pro); Stari(d); d->SetFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_TEX2);
    for (DWORD s = 0; s < 2; s++) { d->SetSamplerState(s, D3DSAMP_ADDRESSU, D3DTADDRESS_WRAP); d->SetSamplerState(s, D3DSAMP_ADDRESSV, D3DTADDRESS_WRAP); d->SetSamplerState(s, D3DSAMP_MINFILTER, D3DTEXF_LINEAR); d->SetSamplerState(s, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR); d->SetSamplerState(s, D3DSAMP_MIPFILTER, s ? D3DTEXF_NONE : D3DTEXF_LINEAR); d->SetSamplerState(s, D3DSAMP_SRGBTEXTURE, 0); d->SetSamplerState(s, D3DSAMP_MIPMAPLODBIAS, 0); d->SetSamplerState(s, D3DSAMP_MAXMIPLEVEL, 0); }
    d->SetTexture(0, gTexZ); d->SetTextureStageState(0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG2);
    if (rar) d->DrawIndexedPrimitiveUP(D3DPT_TRIANGLELIST, 0, rar * 4, rar * 2, gIS, D3DFMT_INDEX16, gVS, sizeof(VS));
    if (tot > rar)
    {
        static const DWORD T[][2] = { { D3DTSS_COLOROP, D3DTOP_MODULATE }, { D3DTSS_COLORARG1, D3DTA_TEXTURE }, { D3DTSS_COLORARG2, D3DTA_CURRENT }, { D3DTSS_ALPHAOP, D3DTOP_MODULATE }, { D3DTSS_ALPHAARG1, D3DTA_TEXTURE }, { D3DTSS_ALPHAARG2, D3DTA_CURRENT }, { D3DTSS_TEXCOORDINDEX, 1 }, { D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE }, { D3DTSS_RESULTARG, D3DTA_CURRENT } };
        for (auto& r : T) d->SetTextureStageState(1, (D3DTEXTURESTAGESTATETYPE)r[0], r[1]); d->SetTextureStageState(2, D3DTSS_COLOROP, D3DTOP_DISABLE); d->SetTextureStageState(2, D3DTSS_ALPHAOP, D3DTOP_DISABLE); d->SetTexture(1, gTexU);
        d->DrawIndexedPrimitiveUP(D3DPT_TRIANGLELIST, 0, (tot - rar) * 4, (tot - rar) * 2, gIS, D3DFMT_INDEX16, gVS + rar * 4, sizeof(VS));
    }
    stare->Apply(); stare->Release(); d->SetTransform(D3DTS_WORLD, &vl); d->SetTransform(D3DTS_VIEW, &vv); d->SetTransform(D3DTS_PROJECTION, &vp);
}
