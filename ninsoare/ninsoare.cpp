// Ninsoarea si zapada Urban Romania pentru GTA San Andreas 1.0 US: fulgi 3D adevarati, desenati in scena jocului (cu adancime), dupa vremea serverului.
// Vremea 7 = ninsoare usoara, 12 = ninsoare, 15 = viscol; orice alta vreme = nu ninge. Scris de noi; adresele jocului sunt cele publice
// din proiectul gta-reversed. Daca jocul nu este versiunea cunoscuta, nu atinge nimic.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <initializer_list>

typedef void(__cdecl* Fara)();
typedef float(__cdecl* SolLa)(float, float, float, bool*, void**);
static const DWORD EFECTE = 0x53E170;                              // RenderEffects
static const DWORD TINTE[] = { 0x726AD0, 0x742CF0, 0x7002D0, 0x459F70 };   // apelurile din ea dupa care putem desena
template <class T> static T& La(DWORD a) { return *reinterpret_cast<T*>(a); }

static Fara gOriginal;
static bool gOprit;
static void Scrie(const char* text, DWORD v = 0)
{
    static int linii; if (linii++ > 20) return;
    FILE* f = nullptr; if (fopen_s(&f, "ninsoare.log", linii == 1 ? "w" : "a") || !f) return;
    fprintf(f, "%s %08lX\n", text, v); fclose(f);
}

struct V3 { float x, y, z; };
static V3 operator+(V3 a, V3 b) { return { a.x + b.x, a.y + b.y, a.z + b.z }; }
static V3 operator-(V3 a, V3 b) { return { a.x - b.x, a.y - b.y, a.z - b.z }; }
static V3 operator*(V3 a, float k) { return { a.x * k, a.y * k, a.z * k }; }
static float Dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static float Lin(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static float Neted(float a, float b, float x) { x = Lin((x - a) / (b - a)); return x * x * (3 - 2 * x); }
// Calculele de mai jos se fac de zeci de mii de ori pe cadru: rotunjire si sinus rapide
static inline float Jos(float x) { int i = (int)x; return (float)(i - (x < i)); }
static float gSin[1024];
static inline float Sin(float x) { return gSin[(int)(x * 162.97466f + 1048576.f) & 1023]; }
static float Zar() { return rand() / (float)RAND_MAX; }

struct Fulg { float x, y, z, cade, raza, faza, ritm; BYTE forma; };
struct Strat { int cati; float lat, inalt, r0, r1, alfa; Fulg* f; };
static const int STRATURI = 3;
static Strat gStrat[STRATURI] = {
    { 2000, 14.f, 10.f, .008f, .017f, .95f, nullptr },             // langa camera: fulgi mici, clari
    { 9500, 42.f, 24.f, .017f, .042f, .95f, nullptr },             // in jur
    { 11000, 130.f, 46.f, .060f, .125f, .80f, nullptr },           // departe: da adancime
};
struct Varf { float x, y, z; DWORD c; float u, v; };
static Varf* gV;
static const int MAXF = 22500;
static IDirect3DTexture9* gTex;
static IDirect3DDevice9* gTexDe;

// ---- unde este acoperit: inaltimea celui mai de sus lucru din fiecare patrat de 2 m din jurul camerei
static const int LAT = 24; static const float CEL = 2.f;
struct Celula { int x, y; float z; DWORD cand; bool stiu; };
static Celula gCel[LAT * LAT];
static int gOrdine[LAT * LAT][2];
static int Rest(int a) { a %= LAT; return a < 0 ? a + LAT : a; }
static Celula& CelLa(int x, int y) { return gCel[Rest(y) * LAT + Rest(x)]; }
static void Acoperisuri(V3 cam, DWORD acum)
{
    int cx = (int)floorf(cam.x / CEL), cy = (int)floorf(cam.y / CEL), facute = 0;
    for (int i = 0; i < LAT * LAT && facute < 14; i++)
    {
        int x = cx + gOrdine[i][0], y = cy + gOrdine[i][1]; Celula& c = CelLa(x, y);
        if (c.stiu && c.x == x && c.y == y && acum - c.cand < 3000) continue;
        bool gasit = false; void* e = nullptr;
        float z = reinterpret_cast<SolLa>(0x5696C0)((x + .5f) * CEL, (y + .5f) * CEL, cam.z + 45.f, &gasit, &e);
        c.x = x; c.y = y; c.z = gasit ? z : -1000.f; c.cand = acum; c.stiu = true; facute++;
    }
}
static bool Afara(V3 p)
{
    int x = (int)floorf(p.x / CEL), y = (int)floorf(p.y / CEL); const Celula& c = CelLa(x, y);
    return c.stiu && c.x == x && c.y == y && p.z > c.z;
}

static int __cdecl Aproape(const void* a, const void* b) { const int *p = (const int*)a, *q = (const int*)b; return (p[0] * p[0] + p[1] * p[1]) - (q[0] * q[0] + q[1] * q[1]); }
static void Pregateste()
{
    srand(20261231); for (int i = 0; i < 1024; i++) gSin[i] = sinf(i * 6.2831853f / 1024);
    for (Strat& s : gStrat)
    {
        s.f = (Fulg*)malloc(sizeof(Fulg) * s.cati);
        for (int i = 0; i < s.cati; i++)
        {
            float m = Zar(); m *= m;                                // mai multi mici decat mari
            s.f[i] = { Zar() * s.lat, Zar() * s.lat, Zar() * s.inalt, 1.0f + .8f * Zar() + .7f * m, s.r0 + (s.r1 - s.r0) * m, Zar() * 6.283f, .6f + 1.2f * Zar(), (BYTE)(rand() & 3) };
        }
    }
    gV = (Varf*)malloc(sizeof(Varf) * MAXF * 6);
    int n = 0;                                                      // de la centru spre margini
    for (int y = -LAT / 2; y < LAT / 2; y++) for (int x = -LAT / 2; x < LAT / 2; x++) { gOrdine[n][0] = x; gOrdine[n++][1] = y; }
    qsort(gOrdine, n, sizeof gOrdine[0], Aproape);
}

// Patru forme moi de fulg, 32 x 32 fiecare, in textura administrata de Direct3D (rezista la alt-tab)
static bool Textura(IDirect3DDevice9* d)
{
    if (gTex && gTexDe == d) return true;
    gTex = nullptr;
    if (FAILED(d->CreateTexture(64, 64, 0, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &gTex, nullptr)) || !gTex) { gTex = nullptr; return false; }
    static float a[64][64];
    for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++)
    {
        int k = (y / 32) * 2 + x / 32; float u = ((x % 32) - 15.5f) / 15.5f, v = ((y % 32) - 15.5f) / 15.5f, r = sqrtf(u * u + v * v), t = atan2f(v, u), q;
        if (k == 0) q = 1 - Neted(.15f, .95f, r);
        else if (k == 1) q = 1 - Neted(.10f, .80f + .16f * cosf(6 * t), r);                              // cristal
        else if (k == 2) q = 1 - Neted(.25f, .78f + .10f * sinf(3 * t + 1) + .07f * cosf(5 * t), r);     // ghemotoc
        else q = .8f * (1 - Neted(0.f, 1.f, r)) + .5f * (1 - Neted(0.f, .35f, r));
        a[y][x] = Lin(q);
    }
    for (DWORD n = 0; n < gTex->GetLevelCount(); n++)
    {
        int l = 64 >> n; D3DLOCKED_RECT b; if (FAILED(gTex->LockRect(n, &b, nullptr, 0))) return false;
        for (int y = 0; y < l; y++) for (int x = 0; x < l; x++)
        {
            float s = 0; int p = 1 << n; for (int j = 0; j < p; j++) for (int i = 0; i < p; i++) s += a[y * p + j][x * p + i];
            ((DWORD*)((BYTE*)b.pBits + y * b.Pitch))[x] = ((DWORD)(255 * Lin(s / (p * p))) << 24) | 0xFFFFFF;
        }
        gTex->UnlockRect(n);
    }
    gTexDe = d; return true;
}

static void Matrici(IDirect3DDevice9* d, V3 dr, V3 sus, V3 fata, const float* vw, float np, float fp, D3DMATRIX& ved, D3DMATRIX& pro)
{
    // La fel ca jocul: vedere si proiectie; varfurile sunt fata de camera
    ved = {}; pro = {};
    ved._11 = -dr.x; ved._21 = -dr.y; ved._31 = -dr.z; ved._12 = sus.x; ved._22 = sus.y; ved._32 = sus.z; ved._13 = fata.x; ved._23 = fata.y; ved._33 = fata.z; ved._44 = 1;
    pro._11 = 1 / vw[0]; pro._22 = 1 / vw[1]; pro._33 = fp / (fp - np); pro._34 = 1; pro._43 = -np * pro._33;
    D3DMATRIX jv, jp;                                               // daca jocul are chiar alta proiectie (alte adancimi), o folosim pe a lui
    if (SUCCEEDED(d->GetTransform(D3DTS_PROJECTION, &jp)) && fabsf(jp._34) == 1.f && fabsf(fabsf(jp._11) - pro._11) < .05f * pro._11 && SUCCEEDED(d->GetTransform(D3DTS_VIEW, &jv)) && fabsf(jv._13 * fata.x + jv._23 * fata.y + jv._33 * fata.z - jp._34) < .01f)
    { ved = jv; ved._41 = ved._42 = ved._43 = 0; pro = jp; }
}
static void Stari(IDirect3DDevice9* d)
{
    d->SetVertexShader(nullptr); d->SetPixelShader(nullptr);
    static const DWORD R[][2] = { { D3DRS_LIGHTING, FALSE }, { D3DRS_FOGENABLE, FALSE }, { D3DRS_ZENABLE, TRUE }, { D3DRS_ZWRITEENABLE, FALSE }, { D3DRS_ZFUNC, D3DCMP_LESSEQUAL }, { D3DRS_ALPHABLENDENABLE, TRUE }, { D3DRS_BLENDOP, D3DBLENDOP_ADD }, { D3DRS_SEPARATEALPHABLENDENABLE, FALSE },
        { D3DRS_SRCBLEND, D3DBLEND_SRCALPHA }, { D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA }, { D3DRS_ALPHATESTENABLE, FALSE }, { D3DRS_STENCILENABLE, FALSE }, { D3DRS_CULLMODE, D3DCULL_NONE }, { D3DRS_FILLMODE, D3DFILL_SOLID }, { D3DRS_SHADEMODE, D3DSHADE_GOURAUD }, { D3DRS_SPECULARENABLE, FALSE }, { D3DRS_COLORVERTEX, TRUE },
        { D3DRS_COLORWRITEENABLE, 7 }, { D3DRS_SRGBWRITEENABLE, FALSE }, { D3DRS_CLIPPLANEENABLE, 0 }, { D3DRS_SCISSORTESTENABLE, FALSE }, { D3DRS_VERTEXBLEND, D3DVBF_DISABLE }, { D3DRS_INDEXEDVERTEXBLENDENABLE, FALSE } };
    for (auto& r : R) d->SetRenderState((D3DRENDERSTATETYPE)r[0], r[1]);
    static const DWORD T[][2] = { { D3DTSS_COLOROP, D3DTOP_MODULATE }, { D3DTSS_COLORARG1, D3DTA_TEXTURE }, { D3DTSS_COLORARG2, D3DTA_DIFFUSE }, { D3DTSS_ALPHAOP, D3DTOP_MODULATE }, { D3DTSS_ALPHAARG1, D3DTA_TEXTURE }, { D3DTSS_ALPHAARG2, D3DTA_DIFFUSE }, { D3DTSS_TEXCOORDINDEX, 0 }, { D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE }, { D3DTSS_RESULTARG, D3DTA_CURRENT } };
    for (auto& r : T) d->SetTextureStageState(0, (D3DTEXTURESTAGESTATETYPE)r[0], r[1]);
    d->SetTextureStageState(1, D3DTSS_COLOROP, D3DTOP_DISABLE); d->SetTextureStageState(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
}

#include "zapada.h"
#include "sol3d.h"

static float CatNinge(int v) { return v == 7 ? .42f : v == 12 ? 1.f : v == 15 ? 1.45f : 0.f; }

static void Deseneaza()
{
    static LARGE_INTEGER hz, ultim; static float tarie, viscol, timp, dusX, dusY, cazut; static V3 camVeche; static bool gata;
    LARGE_INTEGER t; if (!hz.QuadPart) { QueryPerformanceFrequency(&hz); QueryPerformanceCounter(&ultim); }
    QueryPerformanceCounter(&t); float dt = (float)((t.QuadPart - ultim.QuadPart) / (double)hz.QuadPart); ultim = t; if (dt > .1f) dt = .1f; if (dt < 0) dt = 0;

    int noua = La<short>(0xC8131C), veche = La<short>(0xC81320); float k = Lin(La<float>(0xC8130C));
    float vrea = CatNinge(veche) * (1 - k) + CatNinge(noua) * k;
    tarie += (vrea - tarie) * Lin(dt * .8f); viscol += ((noua == 15 ? 1.f : 0.f) - viscol) * Lin(dt * .5f);
    // departe si sub copaci, unde nu ajunge stratul 3D, se albesc texturile
    if (Iarna() && La<int>(0xB72914) == 0) if (IDirect3DDevice9* dz = La<IDirect3DDevice9*>(0xC97C28)) if (Textura(dz)) Zapada(hz.QuadPart);
    if (tarie < .01f || La<int>(0xB72914) != 0 || La<float>(0xC8132C) > 0.f) return;       // interior sau sub apa
    IDirect3DDevice9* d = La<IDirect3DDevice9*>(0xC97C28); BYTE* rc = La<BYTE*>(0xC1703C);
    if (!d || !rc) return;
    BYTE* cadru = *(BYTE**)(rc + 4); if (!cadru) return;
    V3 dr = *(V3*)(cadru + 0x50), sus = *(V3*)(cadru + 0x60), fata = *(V3*)(cadru + 0x70), cam = *(V3*)(cadru + 0x80); float* vw = (float*)(rc + 0x68); float np = *(float*)(rc + 0x80), fp = *(float*)(rc + 0x84);
    if (!(cam.z < 900.f) || !(fabsf(cam.x) < 20000.f) || !(vw[0] > .01f) || !(vw[1] > .01f) || !(np > 0) || !(fp > np)) return;
    if (!gata) { Pregateste(); gata = true; camVeche = cam; Scrie("prima ninsoare, vremea", (DWORD)noua); }
    if (!Textura(d)) return;
    DWORD acum = GetTickCount(); Acoperisuri(cam, acum);

    V3 mers = cam - camVeche; camVeche = cam; mers = dt > .0005f ? mers * (1 / dt) : V3{ 0, 0, 0 }; if (Dot(mers, mers) > 90.f * 90.f) mers = { 0, 0, 0 };     // salt de camera
    timp += dt;
    float rafala = .5f + .5f * sinf(timp * .31f) * sinf(timp * .17f + 1.3f), forta = .7f + .9f * rafala + viscol * (6.5f + 4.f * rafala), unghi = .8f + .35f * sinf(timp * .05f);
    V3 vant = { forta * cosf(unghi), forta * sinf(unghi), 0 };
    dusX += vant.x * dt; dusY += vant.y * dt; cazut += dt * (1 + viscol * .5f); if (cazut > 15000.f) cazut = 0; if (dusX > 15000.f) dusX = 0; if (dusY > 15000.f) dusY = 0; if (timp > 5000.f) timp = 0;
    float ora = La<BYTE>(0xB70153) + La<BYTE>(0xB70152) / 60.f, zi = Neted(5.5f, 7.5f, ora) * (1 - Neted(18.5f, 20.5f, ora)), lum = .46f + .54f * zi;
    DWORD cul = ((DWORD)(246 * lum) << 16) | ((DWORD)(249 * lum) << 8) | (DWORD)(255 * (lum + (1 - lum) * .12f));

    int n = 0;
    for (int q = 0; q < STRATURI; q++)
    {
        const Strat& s = gStrat[q]; const bool departe = q == STRATURI - 1; const float il = 1 / s.lat, ii = 1 / s.inalt, wz = -(1 + viscol * .5f); int cati = (int)(s.cati * Lin(tarie / 1.45f)); float jl = s.lat / 2, ji = s.inalt / 2;
        for (int i = 0; i < cati && n < MAXF * 6; i++)
        {
            // fulgii stau in lume si se repeta in cuburi; se ia copia cea mai apropiata de camera
            const Fulg& f = s.f[i]; float a = f.faza + timp * f.ritm, sa = Sin(a), ca = Sin(a * .83f + 1.57f);
            V3 r = { f.x + dusX + .30f * sa - cam.x, f.y + dusY + .30f * ca - cam.y, f.z - f.cade * cazut - cam.z };
            r.x -= s.lat * Jos(r.x * il + .5f); r.y -= s.lat * Jos(r.y * il + .5f); r.z -= s.inalt * Jos(r.z * ii + .5f);
            float ad = Dot(r, fata); if (ad < .35f) continue;
            float lx = Dot(r, dr), ly = Dot(r, sus), mx = ad * vw[0] * 1.04f, my = ad * vw[1] * 1.04f; if (lx > mx || lx < -mx || ly > my || ly < -my) continue;
            V3 v = { vant.x + .3f * f.ritm * ca, vant.y - .3f * f.ritm * sa, f.cade * wz };
            float dist = sqrtf(Dot(r, r)), al = s.alfa * (1 - Neted(.72f, 1.f, sqrtf(r.x * r.x + r.y * r.y) / jl)) * (1 - Neted(.75f, 1.f, fabsf(r.z) / ji));
            al *= departe ? Neted(13.f, 24.f, dist) : q ? Neted(1.2f, 3.5f, dist) : Neted(.4f, 1.2f, dist);
            if (al < .02f || (!departe && !Afara(cam + r))) continue;
            // urma: cat se misca fulgul pe ecran intr-o clipa; la viteza, fulgii vin din centru spre margini
            V3 w = v - mers; float ap = Dot(w, fata) / ad, wx = Dot(w, dr) - lx * ap, wy = Dot(w, sus) - ly * ap, wl = sqrtf(wx * wx + wy * wy), lung = wl * .0085f; if (lung > .30f) lung = .30f;
            float raza = f.raza, minim = dist * vw[1] * .0011f; if (raza < minim) { al *= .35f + .65f * raza / minim; raza = minim; }      // cel putin un pixel
            float ux, uy; if (lung > raza * .5f && wl > .01f) { ux = wx / wl; uy = wy / wl; al *= .45f + .55f * raza / (raza + lung); } else { ux = ca; uy = sa; float l = sqrtf(ca * ca + sa * sa); if (l > .05f) { ux /= l; uy /= l; } else { ux = 1; uy = 0; } lung = 0; }
            V3 A = (dr * ux + sus * uy) * (raza + lung), B = (dr * -uy + sus * ux) * raza, p = r;
            float u0 = (f.forma & 1) * .5f + .01f, v0 = (f.forma >> 1) * .5f + .01f, u1 = u0 + .48f, v1 = v0 + .48f; DWORD c = ((DWORD)(255 * Lin(al)) << 24) | cul;
            V3 e[4] = { p - A - B, p + A - B, p + A + B, p - A + B }; float U[4] = { u0, u1, u1, u0 }, W[4] = { v0, v0, v1, v1 }; static const int ord[6] = { 0, 1, 2, 0, 2, 3 };
            for (int j : ord) gV[n++] = { e[j].x, e[j].y, e[j].z, c, U[j], W[j] };
        }
    }
    if (!n) return;

    D3DMATRIX lume = {}, ved, pro; lume._11 = lume._22 = lume._33 = lume._44 = 1; Matrici(d, dr, sus, fata, vw, np, fp, ved, pro);
    D3DMATRIX vl, vv, vp; d->GetTransform(D3DTS_WORLD, &vl); d->GetTransform(D3DTS_VIEW, &vv); d->GetTransform(D3DTS_PROJECTION, &vp);
    IDirect3DStateBlock9* stare = nullptr; if (FAILED(d->CreateStateBlock(D3DSBT_ALL, &stare)) || !stare) return;
    d->SetTransform(D3DTS_WORLD, &lume); d->SetTransform(D3DTS_VIEW, &ved); d->SetTransform(D3DTS_PROJECTION, &pro);
    Stari(d); d->SetFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_TEX1);
    static const DWORD S[][2] = { { D3DSAMP_MINFILTER, D3DTEXF_LINEAR }, { D3DSAMP_MAGFILTER, D3DTEXF_LINEAR }, { D3DSAMP_MIPFILTER, D3DTEXF_LINEAR }, { D3DSAMP_ADDRESSU, D3DTADDRESS_CLAMP }, { D3DSAMP_ADDRESSV, D3DTADDRESS_CLAMP }, { D3DSAMP_MIPMAPLODBIAS, 0 }, { D3DSAMP_MAXMIPLEVEL, 0 }, { D3DSAMP_SRGBTEXTURE, 0 } };
    for (auto& r : S) d->SetSamplerState(0, (D3DSAMPLERSTATETYPE)r[0], r[1]);
    d->SetTexture(0, gTex);
    for (int i = 0; i < n; i += 30000) d->DrawPrimitiveUP(D3DPT_TRIANGLELIST, (n - i < 30000 ? n - i : 30000) / 3, gV + i, sizeof(Varf));
    stare->Apply(); stare->Release();
    d->SetTransform(D3DTS_WORLD, &vl); d->SetTransform(D3DTS_VIEW, &vv); d->SetTransform(D3DTS_PROJECTION, &vp);
}

static void __cdecl DupaEfecte()
{
    gOriginal();
    if (gOprit) return;
    __try { Deseneaza(); }
    __except (EXCEPTION_EXECUTE_HANDLER) { gOprit = true; Scrie("eroare, ninsoarea s-a oprit", GetExceptionCode()); }
}

// Dupa cladiri, inainte de umbre: stratul de zapada
static Fara gCladiri, gIarbaJoc; static bool gFaraSol, gSolBun;
static void __cdecl DupaCladiri()
{
    gCladiri();
    if (gFaraSol) return;
    __try { DeseneazaSol(); gSolBun = true; }
    __except (EXCEPTION_EXECUTE_HANDLER) { gFaraSol = true; Scrie("eroare, stratul de zapada s-a oprit", GetExceptionCode()); }
}
// Firele de iarba verde ale jocului nu cresc prin zapada
static void __cdecl Iarba() { if (!gSolBun || gFaraSol || !Iarna()) gIarbaJoc(); }

static bool Schimba(DWORD de, DWORD lung, DWORD tinta, Fara noua, Fara& veche)
{
    MEMORY_BASIC_INFORMATION m; if (!VirtualQuery((void*)de, &m, sizeof m) || m.State != MEM_COMMIT || (m.Protect & (PAGE_NOACCESS | PAGE_GUARD)) || (BYTE*)m.BaseAddress + m.RegionSize < (BYTE*)de + lung + 8) return false;
    for (DWORD a = de; a < de + lung; a++)
    {
        if (La<BYTE>(a) != 0xE8 || a + 5 + La<DWORD>(a + 1) != tinta) continue;
        DWORD v; if (!VirtualProtect((void*)a, 5, PAGE_EXECUTE_READWRITE, &v)) return false;
        veche = (Fara)tinta; La<DWORD>(a + 1) = (DWORD)noua - (a + 5); VirtualProtect((void*)a, 5, v, &v); FlushInstructionCache(GetCurrentProcess(), (void*)a, 5); return true;
    }
    return false;
}
static bool Leaga()
{
    for (DWORD t : TINTE) if (Schimba(EFECTE, 0xC0, t, DupaEfecte, gOriginal))
    {
        Scrie("legata dupa", t);
        if (!Schimba(0x53DF40, 0x230, 0x553AA0, DupaCladiri, gCladiri)) Scrie("stratul de zapada nu s-a putut lega"); else Schimba(0x53DF40, 0x230, 0x5DBAE0, Iarba, gIarbaJoc);
        return true;
    }
    return false;
}
// Unele copii ale jocului se despacheteaza dupa pornire: se mai incearca o vreme
static DWORD WINAPI Asteapta(LPVOID) { for (int i = 0; i < 300; i++) { Sleep(50); if (Leaga()) return 0; } Scrie("jocul nu este versiunea cunoscuta"); return 0; }

BOOL WINAPI DllMain(HINSTANCE h, DWORD motiv, LPVOID)
{
    if (motiv != DLL_PROCESS_ATTACH) return TRUE;
    DisableThreadLibraryCalls(h);
    if (!Leaga()) if (HANDLE f = CreateThread(nullptr, 0, Asteapta, nullptr, 0, nullptr)) CloseHandle(f);
    return TRUE;
}
