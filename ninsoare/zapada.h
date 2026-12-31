// Zapada de pe jos: texturile de sol, acoperisuri si frunze pe care jocul le are in memorie primesc zapada, pe masura ce se incarca.
// Nu se schimba niciun fisier. Fiecare textura prelucrata este insemnata (SetPrivateData), deci nu se face de doua ori.
enum Fel { NIMIC, ASFALT, BETON, IARBA, STANCA, ACOPERIS, FRUNZE, DEPARTE };
static bool Are(const char* n, const char* const* c) { for (; *c; c++) if (strstr(n, *c)) return true; return false; }
static void Scoate(char* n, const char* c) { size_t l = strlen(c); for (char* p; (p = strstr(n, c)) != nullptr;) memmove(p, p + l, strlen(p + l) + 1); }
static Fel Alege(const char* nume)
{
    char n[33]; int i = 0; for (; i < 32 && nume[i]; i++) n[i] = (char)(nume[i] >= 'A' && nume[i] <= 'Z' ? nume[i] + 32 : nume[i]); n[i] = 0;
    // "street" nu este copac, iar "vegas" nu este vegetatie
    bool lod = strstr(n, "lod") != nullptr; Scoate(n, "street"); Scoate(n, "vegas"); Scoate(n, "broad"); Scoate(n, "lod");
    static const char* const NU[] = { "sign", "decal", "shad", "window", "wall", "door", "fence", "light", "interior", "neon", "logo", "sandst", "sandking", "sandal", "rocket", "rockstar", "infern", "corona", "particle", "cloud", "water", nullptr };
    static const char* const FR[] = { "tree", "veg", "leaf", "leaves", "pine", "bush", "hedge", "fern", "palm", "branch", "shrub", "cedar", "plant", "txgrass", "ivy", "foliage", "locust", "willow", nullptr };
    static const char* const AC[] = { "roof", nullptr }, * const ST[] = { "rock", "cliff", "stones", nullptr }, * const PA[] = { "grass", "lawn", "dirt", "mud", "forest", "sand", "gravel", "desert", "golf", "field", "ground", nullptr };
    static const char* const BE[] = { "pave", "sidew", "sidelatino", "conc", "slab", "cobble", "kerb", "curb", "plaza", "snped", "walk", "patio", "steps", nullptr }, * const AS[] = { "road", "tar_", "hiway", "highway", "asphalt", "tarmac", "crossing", "freeway", "junction", "carpark", "parking", "tarmacplain", nullptr };
    if (Are(n, NU)) return NIMIC;
    if (Are(n, FR)) return FRUNZE; if (Are(n, AC)) return ACOPERIS; if (Are(n, ST)) return STANCA; if (Are(n, PA)) return IARBA; if (Are(n, BE)) return BETON; if (Are(n, AS)) return ASFALT;
    return lod ? DEPARTE : NIMIC;                                   // orasul din departare: putin albit, ca trecerea sa nu se vada
}

static const GUID SEMN = { 0x75726273, 0x6e6f, 0x7720, { 0x7a, 0x61, 0x70, 0x61, 0x64, 0x61, 0x30, 0x31 } };
static float ZarFix(int x, int y, int s) { unsigned n = (unsigned)(x * 374761393 + y * 668265263 + s * 1274126177); n = (n ^ n >> 13) * 1274126177u; return ((n ^ n >> 16) & 0xFFFF) / 65535.f; }
// zgomot neted care se repeta la marginea texturii
static float Zgomot(float u, float v, int c, int s)
{
    float x = u * c, y = v * c; int i = (int)x, j = (int)y; x -= i; y -= j; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y);
    float a = ZarFix(i % c, j % c, s), b = ZarFix((i + 1) % c, j % c, s), e = ZarFix(i % c, (j + 1) % c, s), f = ZarFix((i + 1) % c, (j + 1) % c, s); a += (b - a) * x; e += (f - e) * x; return a + (e - a) * y;
}
struct Loc { float a, umbra; };                                     // cat acopera si cat de luminoasa este zapada in punctul acesta
static Loc Cat(Fel fel, float u, float v)
{
    float pata = Zgomot(u, v, 5, 21), mic = Zgomot(u, v, 17, 22), a = 0;
    switch (fel)
    {
    case ASFALT: a = .18f + .05f * Neted(.10f, .90f, pata * .35f + mic * .65f); break;        // batatorita, marcajele raman vizibile
    case BETON: a = .58f + .08f * Neted(.10f, .90f, pata * .45f + mic * .55f); break;
    case IARBA: a = .84f + .06f * Neted(.10f, .80f, pata * .5f + mic * .5f); break;
    case ACOPERIS: a = .85f; break;
    case DEPARTE: a = .30f; break;
    default: a = mic; break;                                        // stanca, frunze: dupa lumina
    }
    return { a, 1 + (mic - .5f) * .05f };
}
static void Culoare(Fel fel, Loc l, float* c)
{
    float lum = (c[0] * .3f + c[1] * .59f + c[2] * .11f) / 255, t = l.a;
    if (fel == STANCA) t = .22f + .62f * Neted(.22f, .58f, lum + (l.a - .5f) * .3f);
    else if (fel == FRUNZE) t = (.30f + 1.2f * lum) * (.85f + .3f * l.a);
    if (t > .97f) t = .97f; float u = l.umbra + (lum - .4f) * .12f;
    static const float Z[3] = { 226, 232, 241 }; for (int k = 0; k < 3; k++) { c[k] += (Z[k] * u - c[k]) * t; if (c[k] > 255) c[k] = 255; if (c[k] < 0) c[k] = 0; }
}
static inline void Din565(int v, float* c) { c[0] = (v >> 11 & 31) * 255.f / 31; c[1] = (v >> 5 & 63) * 255.f / 63; c[2] = (v & 31) * 255.f / 31; }
static inline int La565(const float* c) { return (int)(c[0] * 31 / 255 + .5f) << 11 | (int)(c[1] * 63 / 255 + .5f) << 5 | (int)(c[2] * 31 / 255 + .5f); }

static bool Ninge(IDirect3DTexture9* t, Fel fel)
{
    D3DSURFACE_DESC s; if (FAILED(t->GetLevelDesc(0, &s)) || s.Width < 8 || s.Height < 8) return false;
    int pas = s.Format == D3DFMT_DXT1 ? 8 : s.Format == D3DFMT_DXT3 || s.Format == D3DFMT_DXT5 ? 16 : 0; bool b32 = s.Format == D3DFMT_A8R8G8B8 || s.Format == D3DFMT_X8R8G8B8; if (!pas && !b32) return false;
    for (DWORD n = 0; n < t->GetLevelCount(); n++)
    {
        t->GetLevelDesc(n, &s); D3DLOCKED_RECT r; if (FAILED(t->LockRect(n, &r, nullptr, 0))) return n > 0;
        if (b32) for (UINT y = 0; y < s.Height; y++) for (UINT x = 0; x < s.Width; x++)
        {
            DWORD& p = ((DWORD*)((BYTE*)r.pBits + y * r.Pitch))[x]; float c[3] = { (float)(p >> 16 & 255), (float)(p >> 8 & 255), (float)(p & 255) };
            Culoare(fel, Cat(fel, (x + .5f) / s.Width, (y + .5f) / s.Height), c); p = (p & 0xFF000000) | (DWORD)c[0] << 16 | (DWORD)c[1] << 8 | (DWORD)c[2];
        }
        else
        {
            int bl = (s.Width + 3) / 4, bh = (s.Height + 3) / 4;
            for (int y = 0; y < bh; y++) for (int x = 0; x < bl; x++)
            {
                BYTE* o = (BYTE*)r.pBits + y * r.Pitch + x * pas + pas - 8; WORD* q = (WORD*)o; DWORD& biti = *(DWORD*)(o + 4); int a = q[0], z = q[1]; float c0[3], c1[3];
                Loc l = Cat(fel, (x + .5f) / bl, (y + .5f) / bh); Din565(a, c0); Din565(z, c1); Culoare(fel, l, c0); Culoare(fel, l, c1); int A = La565(c0), Z = La565(c1);
                // la DXT1 ordinea culorilor spune daca blocul are transparenta, deci trebuie pastrata
                if (pas == 8 && a > z && A <= Z) { if (A == Z) { if (A < 65535) A++; else Z--; } else { int k = A; A = Z; Z = k; biti ^= 0x55555555; } }
                else if (pas == 8 && a <= z && A > Z) { int k = A; A = Z; Z = k; biti ^= ~(biti >> 1) & 0x55555555; }
                q[0] = (WORD)A; q[1] = (WORD)Z;
            }
        }
        t->UnlockRect(n);
    }
    return true;
}

// Dictionarele de texturi ale jocului (CTxdStore), cate putin la fiecare cadru
static int gAlbite;
static void Zapada(LONGLONG hz)
{
    struct Pool { BYTE* obiecte; signed char* stari; int marime; }; Pool* p = La<Pool*>(0xC8800C); if (!p || !p->obiecte || !p->stari || p->marime <= 0 || p->marime > 65536) return;
    static int loc, gol; LARGE_INTEGER t0, t; QueryPerformanceCounter(&t0); void* vt = *(void**)gTex;
    for (int vazute = 0; vazute < p->marime; vazute++)
    {
        if (++loc >= p->marime) loc = 0;
        if (p->stari[loc] < 0) continue;
        BYTE* d = *(BYTE**)(p->obiecte + loc * 12); if (!d) continue;
        BYTE *cap = d + 8, *n = *(BYTE**)cap;
        for (int k = 0; n && n != cap && k < 512; k++, n = *(BYTE**)n)
        {
            BYTE* x = n - 8, *r = *(BYTE**)x; if (!r) continue; Fel fel = Alege((const char*)(x + 0x10)); if (fel == NIMIC) continue;
            IDirect3DTexture9* tx = *(IDirect3DTexture9**)(r + 0x34); if (!tx || *(void**)tx != vt) continue;       // chiar o textura Direct3D
            DWORD semn = 0, l = sizeof semn; if (SUCCEEDED(tx->GetPrivateData(SEMN, &semn, &l))) continue;
            semn = 1; bool bun = Ninge(tx, fel); tx->SetPrivateData(SEMN, &semn, sizeof semn, 0); if (bun && ++gAlbite == 50) Scrie("zapada pe jos: primele 50 de texturi");
        }
        QueryPerformanceCounter(&t); if ((t.QuadPart - t0.QuadPart) * 1000 > hz * (gol < 200 ? 6 : 2)) break;       // la inceput mai repede, apoi cel mult 2 ms pe cadru
    }
    gol++;
}
