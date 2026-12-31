// Simulator: aceleasi adrese ca in joc, o scena simpla in Direct3D 9, poze si verificari. Nu contine nimic din joc.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <vector>
#pragma comment(lib, "d3d9.lib")
#pragma comment(lib, "user32.lib")
char gJoc[0xB00000];                                               // programul are baza 0x400000, deci acopera adresele jocului
template <class T> T& La(DWORD a) { return *(T*)a; }
struct V3 { float x, y, z; };
static int picate; FILE* J;
static void Ok(const char* n, bool b, double v = 0) { fprintf(J, "%s %s (%.3f)\n", b ? "ok" : "PICAT", n, v); fflush(J); if (!b) picate++; }
static float __cdecl Sol(float x, float y, float, bool* g, void**) { *g = true; return x > -4 && x < 8 && y > 14 && y < 26 ? 7.f : 0.f; }      // o cladire cu acoperis
static void Apel(DWORD a, DWORD t) { La<BYTE>(a) = 0xE8; La<DWORD>(a + 1) = t - (a + 5); }
struct Vf { float x, y, z; DWORD c; };
static std::vector<Vf> S;
static void Cub(V3 a, V3 b, DWORD sus, DWORD lat)
{
    V3 p[8]; for (int i = 0; i < 8; i++) p[i] = { i & 1 ? b.x : a.x, i & 2 ? b.y : a.y, i & 4 ? b.z : a.z };
    int f[6][4] = { { 4, 5, 7, 6 }, { 0, 1, 5, 4 }, { 1, 3, 7, 5 }, { 3, 2, 6, 7 }, { 2, 0, 4, 6 }, { 0, 2, 3, 1 } };
    int o[6] = { 0, 1, 2, 0, 2, 3 };
    for (int k = 0; k < 6; k++) { DWORD c = k == 0 ? sus : k & 1 ? lat : lat - 0x101010; for (int j : o) S.push_back({ p[f[k][j]].x, p[f[k][j]].y, p[f[k][j]].z, c }); }
}
static BYTE gCam[0x200], gCadru[0x100];
static IDirect3DDevice9* d; static D3DPRESENT_PARAMETERS pp;
static void Camera(V3 p, V3 spre)
{
    V3 f = { spre.x - p.x, spre.y - p.y, spre.z - p.z }; float l = sqrtf(f.x * f.x + f.y * f.y + f.z * f.z); f = { f.x / l, f.y / l, f.z / l };
    V3 r = { f.y, -f.x, 0 }; l = sqrtf(r.x * r.x + r.y * r.y); r = { r.x / l, r.y / l, 0 }; V3 u = { r.y * f.z - r.z * f.y, r.z * f.x - r.x * f.z, r.x * f.y - r.y * f.x };
    V3 dr = { -r.x, -r.y, -r.z };                                  // in RenderWare "right" arata spre stanga ecranului
    *(V3*)(gCadru + 0x50) = dr; *(V3*)(gCadru + 0x60) = u; *(V3*)(gCadru + 0x70) = f; *(V3*)(gCadru + 0x80) = p; *(void**)(gCam + 4) = gCadru;
    float w = tanf(.625f), h = w * 720 / 1280, n = .3f, z = 800; ((float*)(gCam + 0x68))[0] = w; ((float*)(gCam + 0x68))[1] = h; *(float*)(gCam + 0x80) = n; *(float*)(gCam + 0x84) = z;
    D3DMATRIX v = {}, q = {}; v._11 = r.x; v._21 = r.y; v._31 = r.z; v._12 = u.x; v._22 = u.y; v._32 = u.z; v._13 = f.x; v._23 = f.y; v._33 = f.z; v._44 = 1;
    v._41 = -(r.x * p.x + r.y * p.y + r.z * p.z); v._42 = -(u.x * p.x + u.y * p.y + u.z * p.z); v._43 = -(f.x * p.x + f.y * p.y + f.z * p.z);
    q._11 = 1 / w; q._22 = 1 / h; q._33 = z / (z - n); q._34 = 1; q._43 = -n * q._33; d->SetTransform(D3DTS_VIEW, &v); d->SetTransform(D3DTS_PROJECTION, &q);
}
static void Efecte() { ((void(__cdecl*)())0x53E170)(); }
static double Cadru(DWORD cer)
{
    d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, cer, 1, 0); d->BeginScene();
    D3DMATRIX w = {}; w._11 = w._22 = w._33 = w._44 = 1; d->SetTransform(D3DTS_WORLD, &w); d->SetTexture(0, nullptr); d->SetFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE);
    d->SetRenderState(D3DRS_LIGHTING, FALSE); d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE); d->SetRenderState(D3DRS_ZENABLE, TRUE); d->SetRenderState(D3DRS_FOGENABLE, FALSE);
    d->DrawPrimitiveUP(D3DPT_TRIANGLELIST, (UINT)S.size() / 3, S.data(), sizeof(Vf));
    LARGE_INTEGER a, b, h; QueryPerformanceFrequency(&h); QueryPerformanceCounter(&a); Efecte(); QueryPerformanceCounter(&b);
    d->EndScene(); return (b.QuadPart - a.QuadPart) * 1000.0 / h.QuadPart;
}
typedef std::vector<DWORD> Poza;
static Poza Ia()
{
    IDirect3DSurface9 *t = nullptr, *m = nullptr; Poza r(1280 * 720); d->GetRenderTarget(0, &t); d->CreateOffscreenPlainSurface(1280, 720, D3DFMT_X8R8G8B8, D3DPOOL_SYSTEMMEM, &m, nullptr); d->GetRenderTargetData(t, m);
    D3DLOCKED_RECT l; m->LockRect(&l, nullptr, D3DLOCK_READONLY); for (int y = 0; y < 720; y++) memcpy(&r[y * 1280], (BYTE*)l.pBits + y * l.Pitch, 5120); m->UnlockRect(); m->Release(); t->Release(); return r;
}
static void Salveaza(const char* n, const Poza& p)
{
    BITMAPFILEHEADER f = {}; BITMAPINFOHEADER i = {}; f.bfType = 0x4D42; f.bfOffBits = sizeof f + sizeof i; f.bfSize = f.bfOffBits + 1280 * 720 * 4; i.biSize = sizeof i; i.biWidth = 1280; i.biHeight = -720; i.biPlanes = 1; i.biBitCount = 32;
    FILE* o; fopen_s(&o, n, "wb"); fwrite(&f, sizeof f, 1, o); fwrite(&i, sizeof i, 1, o); fwrite(p.data(), 4, p.size(), o); fclose(o);
}
static int Diferite(const Poza& a, const Poza& b) { int n = 0; for (size_t i = 0; i < a.size(); i++) n += ((a[i] ^ b[i]) & 0xFFFFFF) ? 1 : 0; return n; }
static double Ruleaza(int cadre, DWORD cer, V3 p, V3 s, V3 m = { 0, 0, 0 })
{
    double t0 = 0; for (int i = 0; i <= cadre; i++) { float t = i * .016f; Camera({ p.x + m.x * t, p.y + m.y * t, p.z }, { s.x + m.x * t, s.y + m.y * t, s.z }); t0 += Cadru(cer); if (i < cadre) { d->Present(nullptr, nullptr, nullptr, nullptr); Sleep(12); } } return t0 / (cadre + 1);
}
static Poza Fa(const char* n, V3 a, V3 b, DWORD cer, int cadre, V3 m = { 0, 0, 0 }) { double ms = Ruleaza(cadre, cer, a, b, m); Poza q = Ia(); Salveaza(n, q); Ok(n, true, ms); return q; }
// ---- texturi de proba, in aceleasi structuri ca in joc
static BYTE gDict[2][0x40], gTx[2][8][0x60], gRa[2][8][0x40], gTxdDef[4 * 12]; static signed char gStari[4]; static struct { void* a; void* b; int n; } gPool;
static IDirect3DTexture9* Tex(int fel, bool transparent)
{
    IDirect3DTexture9* t = nullptr; d->CreateTexture(128, 128, 6, 0, D3DFMT_DXT1, D3DPOOL_MANAGED, &t, nullptr);
    for (int n = 0; n < 6; n++) { int l = 128 >> n; D3DLOCKED_RECT r; t->LockRect(n, &r, nullptr, 0); for (int y = 0; y < l / 4; y++) for (int x = 0; x < l / 4; x++) {
        int g = (x * 7 + y * 13 + x * y) % 5, a, b; if (fel == 0) { a = (6 + g) << 11 | (26 + g * 2) << 5 | (4 + g); b = 4 << 11 | 18 << 5 | 3; } else if (fel == 1) { a = (10 + g / 2) << 11 | (21 + g) << 5 | (10 + g / 2); b = 8 << 11 | 17 << 5 | 8; if (x * 4 * (1 << n) / 8 == 8 && y * (1 << n) % 16 < 10) { a = 27 << 11 | 50 << 5 | 10; b = 25 << 11 | 46 << 5 | 9; } } else { a = (18 + g / 2) << 11 | (37 + g) << 5 | (18 + g / 2); b = 16 << 11 | 33 << 5 | 16; if (x % 8 == 0 || y % 8 == 0) { a = 13 << 11 | 26 << 5 | 13; b = 12 << 11 | 24 << 5 | 12; } }
        if (transparent && (x ^ y) & 1) { int k = a; a = b; b = k; } WORD* q = (WORD*)((BYTE*)r.pBits + y * r.Pitch + x * 8); q[0] = (WORD)a; q[1] = (WORD)b; *(DWORD*)(q + 2) = 0x1B4E72D8u ^ (x * 0x01010101u); } t->UnlockRect(n); }
    return t;
}
static void Pune(int di, int i, const char* nume, IDirect3DTexture9* t) { BYTE* x = gTx[di][i]; *(void**)x = gRa[di][i]; strcpy_s((char*)x + 0x10, 32, nume); *(void**)(gRa[di][i] + 0x34) = t; BYTE* cap = gDict[di] + 8; *(BYTE**)(x + 8) = *(BYTE**)cap; *(BYTE**)cap = x + 8; }
static float Lumina(IDirect3DTexture9* t) { D3DLOCKED_RECT r; t->LockRect(0, &r, nullptr, D3DLOCK_READONLY); double s = 0; for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) { WORD* q = (WORD*)((BYTE*)r.pBits + y * r.Pitch + x * 8); for (int k = 0; k < 2; k++) s += (q[k] >> 5 & 63) / 63.0; } t->UnlockRect(0); return (float)(s / 2048); }
static DWORD Contur(IDirect3DTexture9* t) { D3DLOCKED_RECT r; t->LockRect(0, &r, nullptr, D3DLOCK_READONLY); DWORD h = 0; for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) { WORD* q = (WORD*)((BYTE*)r.pBits + y * r.Pitch + x * 8); DWORD b = *(DWORD*)(q + 2); for (int k = 0; k < 16; k++) h = h * 31 + (q[0] <= q[1] && (b >> 2 * k & 3) == 3); } t->UnlockRect(0); return h; }
static void Panza(IDirect3DTexture9** t, int n, float y0, float y1)
{
    struct P { float x, y, z, w, u, v; }; d->SetFVF(D3DFVF_XYZRHW | D3DFVF_TEX1); d->SetRenderState(D3DRS_ZENABLE, FALSE); d->SetTextureStageState(0, D3DTSS_COLOROP, D3DTOP_SELECTARG1); d->SetTextureStageState(0, D3DTSS_COLORARG1, D3DTA_TEXTURE); d->SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_WRAP); d->SetSamplerState(0, D3DSAMP_ADDRESSV, D3DTADDRESS_WRAP); d->SetSamplerState(0, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR); d->SetSamplerState(0, D3DSAMP_MINFILTER, D3DTEXF_LINEAR);
    for (int i = 0; i < n; i++) { float a = i * 1280.f / n, b = (i + 1) * 1280.f / n, k = (b - a) / 150; P p[4] = { { a, y0, 0, 1, 0, 0 }, { b, y0, 0, 1, k, 0 }, { a, y1, 0, 1, 0, (y1 - y0) / 150 }, { b, y1, 0, 1, k, (y1 - y0) / 150 } }; d->SetTexture(0, t[i]); d->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, p, sizeof(P)); }
    d->SetTexture(0, nullptr); d->SetTextureStageState(0, D3DTSS_COLOROP, D3DTOP_MODULATE); d->SetRenderState(D3DRS_ZENABLE, TRUE);
}
static void Vremea(short v) { La<short>(0xC8131C) = La<short>(0xC81320) = v; }
int main()
{
    fopen_s(&J, "raport.txt", "w"); Ok("memoria acopera adresele", (DWORD)gJoc < 0x459000 && (DWORD)gJoc + sizeof gJoc > 0xC98000, (double)(DWORD)gJoc); if (picate) return 1;
    DWORD v, tinte[] = { 0x726AD0, 0x742CF0, 0x7002D0, 0x459F70 }; VirtualProtect(gJoc, sizeof gJoc, PAGE_EXECUTE_READWRITE, &v); for (DWORD t : tinte) La<BYTE>(t) = 0xC3;
    La<BYTE>(0x5696C0) = 0xE9; La<DWORD>(0x5696C1) = (DWORD)&Sol - 0x5696C5; for (DWORD a = 0x53E170; a < 0x53E1A0; a++) La<BYTE>(a) = 0x90; Apel(0x53E190, 0x742CF0); Apel(0x53E1A0, 0x726AD0); La<BYTE>(0x53E1A5) = 0xC3;
    WNDCLASSA c = {}; c.lpfnWndProc = DefWindowProcA; c.lpszClassName = "p"; RegisterClassA(&c); HWND w = CreateWindowA("p", "p", WS_POPUP, 0, 0, 1280, 720, nullptr, nullptr, nullptr, nullptr);
    IDirect3D9* g = Direct3DCreate9(D3D_SDK_VERSION); if (!g) { Ok("Direct3D 9", false); return 1; }
    pp.Windowed = TRUE; pp.SwapEffect = D3DSWAPEFFECT_DISCARD; pp.BackBufferFormat = D3DFMT_X8R8G8B8; pp.BackBufferWidth = 1280; pp.BackBufferHeight = 720; pp.EnableAutoDepthStencil = TRUE; pp.AutoDepthStencilFormat = D3DFMT_D24S8; pp.hDeviceWindow = w; pp.PresentationInterval = D3DPRESENT_INTERVAL_IMMEDIATE;
    HRESULT r = g->CreateDevice(0, D3DDEVTYPE_HAL, w, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &d); if (FAILED(r)) { Ok("HAL lipseste", true, (double)r); r = g->CreateDevice(0, D3DDEVTYPE_REF, w, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &d); }
    if (FAILED(r)) { Ok("placa video", false, (double)r); return 1; }
    La<IDirect3DDevice9*>(0xC97C28) = d; La<BYTE*>(0xC1703C) = gCam; La<BYTE>(0xB70153) = 13; La<float>(0xC8130C) = 1;
    // strada, blocuri, o cladire cu acoperis pe stalpi
    Cub({ -300, -300, -1 }, { 300, 300, 0 }, 0xFFD3DAE2, 0xFFB0B8C0); Cub({ -14, -300, 0 }, { -6, 300, .02f }, 0xFF858B92, 0xFF777777);
    for (int i = 0; i < 9; i++) { float y = i * 26.f; Cub({ -40, y - 20, 0 }, { -19, y - 2, 12.f + (i * 7) % 11 }, 0xFFE8EDF2, 0xFF7C6A5E + i * 0x0406); Cub({ 12, y + 34, 0 }, { 32, y + 52, 9.f + (i * 5) % 13 }, 0xFFE8EDF2, 0xFF5E6A78 + i * 0x0305); }
    Cub({ -4, 14, 6.7f }, { 8, 26, 7 }, 0xFFE8EDF2, 0xFF6B4A3A); float px[] = { -3.8f, 7.5f }, py[] = { 14.2f, 25.5f }; for (float x : px) for (float y : py) Cub({ x, y, 0 }, { x + .3f, y + .3f, 6.7f }, 0xFF444444, 0xFF444444);
    HMODULE m = LoadLibraryA("ninsoare.asi"); Ok("se incarca", m != nullptr); Ok("se leaga de joc", La<DWORD>(0x53E1A1) != 0x726AD0 - 0x53E1A5);
    V3 p = { -10, -10, 1.8f }, s = { -7, 20, 3 }; DWORD cer = 0xFFA4ADB7; Vremea(4); Ruleaza(20, cer, p, s); Poza gol = Ia(); Salveaza("0-fara.bmp", gol);
    Vremea(7); Poza us = Fa("1-usoara.bmp", p, s, cer, 350); Vremea(12); Poza mj = Fa("2-ninsoare.bmp", p, s, cer, 350); Vremea(15); Poza vi = Fa("3-viscol.bmp", p, s, cer, 400);
    Ok("usoara mai putina decat ninsoarea", Diferite(gol, us) > 300 && Diferite(gol, mj) > Diferite(gol, us) * 1.4, Diferite(gol, mj)); Ok("viscolul mai mult", Diferite(gol, vi) > Diferite(gol, mj), Diferite(gol, vi));
    Vremea(12); Ruleaza(400, cer, p, s); Fa("4-masina.bmp", { -10, -10, 2.2f }, { -10, 20, 2 }, cer, 90, { 0, 28, 0 }); Fa("5-acoperis.bmp", { 2, 16, 1.8f }, { 2.5f, 40, 3 }, cer, 150);
    La<BYTE>(0xB70153) = 23; Fa("6-noapte.bmp", p, s, 0xFF10151F, 60); La<BYTE>(0xB70153) = 13;
    V3 j0 = { 2, 20, 2 }, j1 = { 2.4f, 20.6f, 0 }; Poza a7 = Fa("7-podea.bmp", j0, j1, cer, 100); Vremea(4); Ruleaza(500, cer, j0, j1); Poza b7 = Ia(); Ok("sub acoperis nu ninge", Diferite(a7, b7) == 0, Diferite(a7, b7));
    Ruleaza(3, cer, p, s); Poza fin = Ia(); Ok("oprita: imaginea este neatinsa", Diferite(gol, fin) == 0, Diferite(gol, fin));
    // zapada de pe jos
    for (int i = 0; i < 2; i++) *(BYTE**)(gDict[i] + 8) = gDict[i] + 8; IDirect3DTexture9 *t[6] = { Tex(0, false), Tex(1, false), Tex(2, false), Tex(0, true), Tex(2, false), Tex(1, false) }, *v0[3] = { Tex(0, false), Tex(1, false), Tex(2, false) };
    const char* nume[6] = { "Grass_128HV", "Tar_1line256HV", "sidewalk4_LAe", "newtreeleaves128", "brickwall02", "infernus92body" }; for (int i = 0; i < 6; i++) Pune(0, i, nume[i], t[i]); float l0[6]; for (int i = 0; i < 6; i++) l0[i] = Lumina(t[i]); DWORD k0 = Contur(t[3]);
    *(void**)(gTxdDef + 12) = gDict[0]; gStari[0] = -128; gStari[2] = gStari[3] = -128; gPool = { gTxdDef, gStari, 4 }; La<void*>(0xC8800C) = &gPool; double mz = Ruleaza(3, cer, p, s);
    Ok("iarba acoperita", Lumina(t[0]) > .82f, Lumina(t[0])); Ok("asfalt mai alb, dar nu de tot", Lumina(t[1]) > l0[1] + .15f && Lumina(t[1]) < .75f, Lumina(t[1])); Ok("trotuar acoperit", Lumina(t[2]) > .75f, Lumina(t[2])); Ok("frunze cu zapada", Lumina(t[3]) > l0[3] + .1f, Lumina(t[3])); Ok("frunze: contur neschimbat", Contur(t[3]) == k0); Ok("zidul si masina neatinse", Lumina(t[4]) == l0[4] && Lumina(t[5]) == l0[5]);
    float l1 = Lumina(t[1]); Ruleaza(5, cer, p, s); Ok("nu se face de doua ori", Lumina(t[1]) == l1, mz); IDirect3DTexture9* tn = Tex(0, false); Pune(1, 0, "desertgravel", tn); *(void**)(gTxdDef + 24) = gDict[1]; gStari[2] = 1; Ruleaza(2, cer, p, s); Ok("zona noua, incarcata mai tarziu", Lumina(tn) > .8f, Lumina(tn));
    d->BeginScene(); Panza(v0, 3, 0, 360); Panza(t, 3, 360, 720); d->EndScene(); Salveaza("8-sol.bmp", Ia());
    // starile placii raman ca inainte, iar fereastra se poate reseta (alt-tab)
    Vremea(12); Ruleaza(200, cer, p, s); d->SetRenderState(D3DRS_SRCBLEND, D3DBLEND_ONE); d->SetRenderState(D3DRS_FOGENABLE, TRUE); d->SetFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE); d->SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_MIRROR); D3DMATRIX q0, q1; d->GetTransform(D3DTS_VIEW, &q0);
    d->BeginScene(); Efecte(); d->EndScene(); DWORD a, b, f, u; d->GetRenderState(D3DRS_SRCBLEND, &a); d->GetRenderState(D3DRS_FOGENABLE, &b); d->GetFVF(&f); d->GetSamplerState(0, D3DSAMP_ADDRESSU, &u); d->GetTransform(D3DTS_VIEW, &q1);
    Ok("starile sunt puse la loc", a == D3DBLEND_ONE && b == TRUE && f == (D3DFVF_XYZ | D3DFVF_DIFFUSE) && u == D3DTADDRESS_MIRROR && !memcmp(&q0, &q1, sizeof q0));
    r = d->Reset(&pp); Ok("alt-tab (Reset)", SUCCEEDED(r), (double)r); double ms = Ruleaza(120, cer, p, s); Ok("ninge si dupa Reset", Diferite(gol, Ia()) > 300, ms);
    La<int>(0xB72914) = 3; Ruleaza(1, cer, p, s); Ok("in interior nu ninge", Diferite(gol, Ia()) == 0); La<int>(0xB72914) = 0;
    La<BYTE*>(0xC1703C) = (BYTE*)0x10; Cadru(cer); La<BYTE*>(0xC1703C) = gCam; Ok("adresa gresita: se opreste, nu cade jocul", true);
    fprintf(J, "%s\n", picate ? "PICATE" : "TOATE BUNE"); fclose(J); return picate;
}
