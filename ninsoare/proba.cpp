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
// ---- terenul: strada, trotuare cu bordura, iarba cu o movila, cladiri, un acoperis pe stalpi
struct Cutie { float x0, y0, x1, y1, z; }; static std::vector<Cutie> gCl;
static float Teren(float x, float y, int& mat) { if (x >= -14 && x <= -6) { mat = 1; return 0; } if (x >= -17 && x <= -3) { mat = 4; return .15f; } mat = 9; float a = x - 4, b = y - 8; return .15f + (x > -3 && x < 12 && y > -12 && y < 14 ? .9f * exp(-(a * a + b * b) / 22) : 0); }
static float Sus(float x, float y, int& mat, float zmax) { float z = Teren(x, y, mat); for (auto& c : gCl) if (x > c.x0 && x < c.x1 && y > c.y0 && y < c.y1 && c.z > z && c.z < zmax) { z = c.z; mat = 0; } return z; }
static float __cdecl Sol(float x, float y, float z, bool* g, void**) { int m; *g = true; return Sus(x, y, m, z); }
static bool __cdecl LinieJos(const float* o, float, BYTE* cp, void**, bool, bool, bool, bool, bool, bool, void*) { int m; float z = Sus(o[0], o[1], m, o[2]); ((float*)cp)[0] = o[0]; ((float*)cp)[1] = o[1]; ((float*)cp)[2] = z; ((float*)cp)[6] = 1; cp[0x23] = (BYTE)m; return true; }
static int gIarba; static void __cdecl IarbaJoc() { gIarba++; }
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
static size_t gFix;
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
static void Efecte() { ((void(__cdecl*)())0x53DF40)(); ((void(__cdecl*)())0x53E170)(); }
static BYTE gPed[0x7C4], gMasina[0xA18]; static signed char gViu = 0; static struct { void* a; void* b; int n; } gPedPool = { gPed, &gViu, 1 }, gMasPool = { gMasina, &gViu, 1 }; static float gMers = -1;
static void Misca()
{
    if (gMers < 0) return; float y = -9 + gMers * 6, yp = -9 + gMers * 1.5f; int m; La<void*>(0xB74490) = &gPedPool; La<void*>(0xB74494) = &gMasPool;
    *(V3*)(gMasina + 4) = { -8.2f, y, .6f }; for (int k = 0; k < 4; k++) { *(V3*)(gMasina + 0x724 + k * 0x2C) = { -8.2f + (k & 1 ? .8f : -.8f), y + (k & 2 ? 1.4f : -1.4f), 0 }; *(float*)(gMasina + 0x7D4 + k * 4) = .5f; }
    *(V3*)(gPed + 4) = { -4.4f, yp, Teren(-4.4f, yp, m) + 1 };
    size_t n = S.size(); S.resize(gFix); Cub({ -9.1f, y - 2.2f, .35f }, { -7.3f, y + 2.2f, 1.0f }, 0xFF8A1A1A, 0xFF7A1616); Cub({ -8.95f, y - 1.3f, 1.0f }, { -7.45f, y + .9f, 1.55f }, 0xFF6A1212, 0xFF20262C); for (int k = 0; k < 4; k++) { float x = -8.2f + (k & 1 ? .8f : -.8f), w = y + (k & 2 ? 1.4f : -1.4f); Cub({ x - .11f, w - .32f, 0 }, { x + .11f, w + .32f, .64f }, 0xFF151515, 0xFF151515); }
    Cub({ -4.6f, yp - .15f, .15f }, { -4.2f, yp + .15f, 1.9f }, 0xFF403020, 0xFF2A3A2A); (void)n;
}
static double Cadru(DWORD cer)
{
    Misca(); d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, cer, 1, 0); d->BeginScene();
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
    La<BYTE>(0x5674E0) = 0xE9; La<DWORD>(0x5674E1) = (DWORD)&LinieJos - 0x5674E5; La<BYTE>(0x553AA0) = 0xC3; La<BYTE>(0x5DBAE0) = 0xE9; La<DWORD>(0x5DBAE1) = (DWORD)&IarbaJoc - 0x5DBAE5; for (DWORD a = 0x53DF40; a < 0x53E170; a++) La<BYTE>(a) = 0x90; Apel(0x53DFA0, 0x553AA0); Apel(0x53E0A0, 0x5DBAE0); La<BYTE>(0x53E150) = 0xC3;
    La<BYTE>(0x5696C0) = 0xE9; La<DWORD>(0x5696C1) = (DWORD)&Sol - 0x5696C5; for (DWORD a = 0x53E170; a < 0x53E1A0; a++) La<BYTE>(a) = 0x90; Apel(0x53E190, 0x742CF0); Apel(0x53E1A0, 0x726AD0); La<BYTE>(0x53E1A5) = 0xC3;
    WNDCLASSA c = {}; c.lpfnWndProc = DefWindowProcA; c.lpszClassName = "p"; RegisterClassA(&c); HWND w = CreateWindowA("p", "p", WS_POPUP, 0, 0, 1280, 720, nullptr, nullptr, nullptr, nullptr);
    IDirect3D9* g = Direct3DCreate9(D3D_SDK_VERSION); if (!g) { Ok("Direct3D 9", false); return 1; }
    pp.Windowed = TRUE; pp.SwapEffect = D3DSWAPEFFECT_DISCARD; pp.BackBufferFormat = D3DFMT_X8R8G8B8; pp.BackBufferWidth = 1280; pp.BackBufferHeight = 720; pp.EnableAutoDepthStencil = TRUE; pp.AutoDepthStencilFormat = D3DFMT_D24S8; pp.hDeviceWindow = w; pp.PresentationInterval = D3DPRESENT_INTERVAL_IMMEDIATE;
    HRESULT r = g->CreateDevice(0, D3DDEVTYPE_HAL, w, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &d); if (FAILED(r)) { Ok("HAL lipseste", true, (double)r); r = g->CreateDevice(0, D3DDEVTYPE_REF, w, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &d); }
    if (FAILED(r)) { Ok("placa video", false, (double)r); return 1; }
    La<IDirect3DDevice9*>(0xC97C28) = d; La<BYTE*>(0xC1703C) = gCam; La<BYTE>(0xB70153) = 13; La<float>(0xC8130C) = 1;
    // culori ca vara: ce este alb in poze vine numai de la zapada
    Cub({ -14, -200, -1 }, { -6, 200, 0 }, 0xFF4A4C4F, 0xFF444444); for (int i = 0; i < 60; i++) Cub({ -10.08f, -200.f + i * 7, 0 }, { -9.92f, -197.f + i * 7, .004f }, 0xFFD8B23A, 0xFFD8B23A);
    Cub({ -17, -200, -1 }, { -14, 200, .15f }, 0xFF8C8A84, 0xFF77756F); Cub({ -6, -200, -1 }, { -3, 200, .15f }, 0xFF8C8A84, 0xFF77756F); Cub({ -200, -200, -1 }, { -17, 200, .15f }, 0xFF4F7A34, 0xFF4F7A34); Cub({ 12, -200, -1 }, { 200, 200, .15f }, 0xFF4F7A34, 0xFF4F7A34); Cub({ -3, 14, -1 }, { 12, 200, .15f }, 0xFF4F7A34, 0xFF4F7A34); Cub({ -3, -200, -1 }, { 12, -12, .15f }, 0xFF4F7A34, 0xFF4F7A34);
    for (int i = 0; i < 30; i++) for (int j = 0; j < 52; j++) { int mm; float x = -3 + i * .5f, y = -12 + j * .5f; V3 q[4]; for (int k = 0; k < 4; k++) { q[k] = { x + (k & 1) * .5f, y + (k >> 1) * .5f, 0 }; q[k].z = Teren(q[k].x + (q[k].x < -2.9f ? .01f : 0), q[k].y, mm); } int o[6] = { 0, 1, 2, 2, 1, 3 }; for (int k : o) S.push_back({ q[k].x, q[k].y, q[k].z, 0xFF4F7A34u + ((i + j) & 1 ? 0x030503u : 0) }); }
    for (int i = 0; i < 9; i++) { float y = i * 26.f; Cutie a = { -40, y - 20, -19, y - 2, 12.f + (i * 7) % 11 }, b = { 14, y + 34, 34, y + 52, 9.f + (i * 5) % 13 }; for (Cutie q : { a, b }) { Cub({ q.x0, q.y0, 0 }, { q.x1, q.y1, q.z }, 0xFF6A6258, q.x0 < 0 ? 0xFF7C6A5E + i * 0x0406 : 0xFF5E6A78 + i * 0x0305); gCl.push_back(q); } }
    Cub({ -2, 20, 6.7f }, { 9, 31, 7 }, 0xFF5A4030, 0xFF6B4A3A); gCl.push_back({ -2, 20, 9, 31, 7 }); float px[] = { -1.8f, 8.5f }, py[] = { 20.2f, 30.5f }; for (float x : px) for (float y : py) Cub({ x, y, 0 }, { x + .3f, y + .3f, 6.7f }, 0xFF444444, 0xFF444444); gFix = S.size();
    for (DWORD a = 0xB79FD8; a < 0xB7C480; a++) La<BYTE>(a) = 90; for (int h = 0; h < 8; h++) { La<BYTE>(0xB7BD50 + h * 23 + 7) = 200; La<BYTE>(0xB7BC98 + h * 23 + 7) = 190; La<BYTE>(0xB7BBE0 + h * 23 + 7) = 150; }
    HMODULE m = LoadLibraryA("ninsoare.asi"); Ok("se incarca", m != nullptr); Ok("se leaga de joc", La<DWORD>(0x53E1A1) != 0x726AD0 - 0x53E1A5);
    V3 p = { -10, -10, 1.8f }, s = { -7, 20, 3 }; DWORD cer = 0xFFA4ADB7; Camera(p, s); La<int>(0xB72914) = 3; Cadru(cer); Salveaza("0-vara.bmp", Ia()); La<int>(0xB72914) = 0; Vremea(7); Ruleaza(5, cer, p, s); Vremea(4); double ms0 = Ruleaza(500, cer, p, s); Poza gol = Ia(); Salveaza("0-strat.bmp", gol); float* cpu = (float*)GetProcAddress(m, "gTimpSol"); Ok("strat 3D, calcul sub 4 ms pe cadru", cpu && *cpu < 4, cpu ? *cpu : -1); Ok("cu desenare pe procesor", true, ms0);
    auto Pix = [&](const Poza& q, int x, int y) { DWORD c = q[y * 1280 + x]; return (int)((c >> 16 & 255) + (c >> 8 & 255) + (c & 255)) / 3; };
    Ok("iarba verde nu mai creste", gIarba <= 1, gIarba); Ok("cer gri", abs(La<BYTE>(0xB7BD50 + 4 * 23 + 12) - La<BYTE>(0xB7BBE0 + 4 * 23 + 12)) < 14 && La<BYTE>(0xB7BD50 + 4 * 23 + 4) == 90, La<BYTE>(0xB7BD50 + 4 * 23 + 12));
    gMers = 0; for (int i = 0; i < 260; i++) { gMers = i * .016f; Camera({ -9.5f, -14, 4.5f }, { -6.5f, 3, 0 }); Cadru(cer); d->Present(nullptr, nullptr, nullptr, nullptr); Sleep(6); } Poza ur = Ia(); Salveaza("9-urme.bmp", ur); Camera({ -4.2f, -8, 2.2f }, { -5.2f, -3, 0 }); Cadru(cer); Salveaza("10-pasi.bmp", Ia()); La<BYTE>(0xB70153) = 23; Camera({ -9.5f, -14, 4.5f }, { -6.5f, 3, 0 }); Cadru(0xFF10151F); Salveaza("11-noapte.bmp", Ia()); La<BYTE>(0xB70153) = 13; Ruleaza(150, cer, { -30, -30, 26 }, { 0, 25, 0 }); Salveaza("12-sus.bmp", Ia());
    gMers = -1; S.resize(gFix); La<void*>(0xB74490) = La<void*>(0xB74494) = nullptr; Ruleaza(20, cer, { -10, 300, 1.8f }, { -10, 330, 2 }); Ruleaza(320, cer, p, s); gol = Ia();
    (void)Pix;
    Vremea(7); Poza us = Fa("1-usoara.bmp", p, s, cer, 350); Vremea(12); Poza mj = Fa("2-ninsoare.bmp", p, s, cer, 350); Vremea(15); Poza vi = Fa("3-viscol.bmp", p, s, cer, 400);
    Ok("usoara mai putina decat ninsoarea", Diferite(gol, us) > 300 && Diferite(gol, mj) > Diferite(gol, us) * 1.4, Diferite(gol, mj)); Ok("viscolul mai mult", Diferite(gol, vi) > Diferite(gol, mj), Diferite(gol, vi));
    Vremea(12); Ruleaza(400, cer, p, s); Fa("4-masina.bmp", { -10, -10, 2.2f }, { -10, 20, 2 }, cer, 90, { 0, 28, 0 }); Fa("5-acoperis.bmp", { 3, 23, 1.9f }, { 3.5f, 45, 3 }, cer, 150);
    La<BYTE>(0xB70153) = 23; Fa("6-noapte.bmp", p, s, 0xFF10151F, 60); La<BYTE>(0xB70153) = 13;
    V3 j0 = { 3.5f, 25, 2 }, j1 = { 3.7f, 25.3f, 0 }; Poza a7 = Fa("7-podea.bmp", j0, j1, cer, 100); Vremea(4); Ruleaza(500, cer, j0, j1); Poza b7 = Ia(); Ok("sub acoperis nu ninge", Diferite(a7, b7) == 0, Diferite(a7, b7));
    Ruleaza(3, cer, p, s); Poza fin = Ia(); Ok("oprita: imaginea este neatinsa", Diferite(gol, fin) == 0, Diferite(gol, fin));
    // zapada de pe jos
    for (int i = 0; i < 2; i++) *(BYTE**)(gDict[i] + 8) = gDict[i] + 8; IDirect3DTexture9 *t[6] = { Tex(0, false), Tex(1, false), Tex(2, false), Tex(0, true), Tex(2, false), Tex(1, false) }, *v0[3] = { Tex(0, false), Tex(1, false), Tex(2, false) };
    const char* nume[6] = { "Grass_128HV", "Tar_1line256HV", "sidewalk4_LAe", "newtreeleaves128", "brickwall02", "infernus92body" }; for (int i = 0; i < 6; i++) Pune(0, i, nume[i], t[i]); float l0[6]; for (int i = 0; i < 6; i++) l0[i] = Lumina(t[i]); DWORD k0 = Contur(t[3]);
    *(void**)(gTxdDef + 12) = gDict[0]; gStari[0] = -128; gStari[2] = gStari[3] = -128; gPool = { gTxdDef, gStari, 4 }; La<void*>(0xC8800C) = &gPool; double mz = Ruleaza(3, cer, p, s);
    Ok("iarba acoperita", Lumina(t[0]) > .75f, Lumina(t[0])); Ok("asfalt mai alb, dar nu de tot", Lumina(t[1]) > l0[1] + .07f && Lumina(t[1]) < .75f, Lumina(t[1])); Ok("trotuar acoperit", Lumina(t[2]) > .68f, Lumina(t[2])); Ok("frunze cu zapada", Lumina(t[3]) > l0[3] + .1f, Lumina(t[3])); Ok("frunze: contur neschimbat", Contur(t[3]) == k0); Ok("zidul si masina neatinse", Lumina(t[4]) == l0[4] && Lumina(t[5]) == l0[5]);
    float l1 = Lumina(t[1]); Ruleaza(5, cer, p, s); Ok("nu se face de doua ori", Lumina(t[1]) == l1, mz); IDirect3DTexture9* tn = Tex(0, false); Pune(1, 0, "desertgravel", tn); *(void**)(gTxdDef + 24) = gDict[1]; gStari[2] = 1; Ruleaza(2, cer, p, s); Ok("zona noua, incarcata mai tarziu", Lumina(tn) > .75f, Lumina(tn));
    d->BeginScene(); Panza(v0, 3, 0, 360); Panza(t, 3, 360, 720); d->EndScene(); Salveaza("8-sol.bmp", Ia());
    // starile placii raman ca inainte, iar fereastra se poate reseta (alt-tab)
    Vremea(12); Ruleaza(200, cer, p, s); d->SetRenderState(D3DRS_SRCBLEND, D3DBLEND_ONE); d->SetRenderState(D3DRS_FOGENABLE, TRUE); d->SetFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE); d->SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_MIRROR); D3DMATRIX q0, q1; d->GetTransform(D3DTS_VIEW, &q0);
    d->BeginScene(); Efecte(); Efecte(); d->EndScene(); DWORD a, b, f, u; d->GetRenderState(D3DRS_SRCBLEND, &a); d->GetRenderState(D3DRS_FOGENABLE, &b); d->GetFVF(&f); d->GetSamplerState(0, D3DSAMP_ADDRESSU, &u); d->GetTransform(D3DTS_VIEW, &q1);
    Ok("starile sunt puse la loc", a == D3DBLEND_ONE && b == TRUE && f == (D3DFVF_XYZ | D3DFVF_DIFFUSE) && u == D3DTADDRESS_MIRROR && !memcmp(&q0, &q1, sizeof q0));
    r = d->Reset(&pp); Ok("alt-tab (Reset)", SUCCEEDED(r), (double)r); double ms = Ruleaza(120, cer, p, s); Ok("ninge si dupa Reset", Diferite(gol, Ia()) > 300, ms);
    La<int>(0xB72914) = 3; Ruleaza(1, cer, p, s); { Poza i1 = Ia(); d->Clear(0, nullptr, D3DCLEAR_TARGET, 0, 1, 0); BYTE* cg = La<BYTE*>(0xC1703C); La<BYTE*>(0xC1703C) = nullptr; Cadru(cer); La<BYTE*>(0xC1703C) = cg; Ok("in interior nu ninge", Diferite(i1, Ia()) == 0, Diferite(i1, Ia())); } La<int>(0xB72914) = 0;
    La<BYTE*>(0xC1703C) = (BYTE*)0x10; Cadru(cer); La<BYTE*>(0xC1703C) = gCam; Ok("adresa gresita: se opreste, nu cade jocul", true);
    fprintf(J, "%s\n", picate ? "PICATE" : "TOATE BUNE"); fclose(J); return picate;
}
