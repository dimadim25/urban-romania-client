#nullable enable
// Sol mai detaliat (drumuri, trotuare, iarba, pamant) in COPIA jocului: textura jucatorului este marita de doua ori
// si primeste granulatie calculata aici. Iarna (decembrie - februarie) primeste si zapada, la orice nivel de grafica.
// Nu contine si nu distribuie nimic din joc. "Scoate" revine exact la original.
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace UrbanRomania
{
    public static class Texturi
    {
        const string Versiune = "2";
        const int Sector = 2048, MaxCrestere = 2 << 20;
        // CStreaming::ms_memoryAvailable = 50 MB, pus in cod la 0x5B8E64 (GTA 1.0 US): mov [0x8A5A80], 0x3200000
        const uint LocMemorie = 0x5B8E64; const uint MemorieVeche = 0x3200000, MemorieNoua = 0x10000000;
        static readonly byte[] CodMemorie = { 0xC7, 0x05, 0x80, 0x5A, 0x8A, 0x00 };

        public enum Fel { Nimic, Asfalt, Beton, Iarba, Pamant, Stanca, Acoperis, Frunze }

        public static bool Iarna(DateTime d) => d.Month == 12 || d.Month <= 2;

        public static Fel Alege(string nume, bool iarna = false)
        {
            var n = nume.ToLowerInvariant();
            bool Are(params string[] c) => c.Any(x => n.Contains(x));
            if (iarna)
            {
                // "street" nu este copac, iar "vegas" nu este vegetatie
                n = n.Replace("street", "").Replace("vegas", "").Replace("lod", "");
                if (Are("sign", "decal", "shad", "window", "wall", "door", "fence", "light", "interior", "neon", "logo", "sandst", "sandking", "sandal", "rocket", "rockstar", "infern")) return Fel.Nimic;
                if (Are("tree", "veg", "leaf", "leaves", "pine", "bush", "hedge", "fern", "palm", "branch", "shrub", "cedar", "plant", "txgrass", "ivy")) return Fel.Frunze;
                if (Are("roof")) return Fel.Acoperis;
                if (Are("rock", "cliff", "stones")) return Fel.Stanca;
                if (Are("sand", "gravel", "desert")) return Fel.Pamant;
                if (Are("carpark", "parking")) return Fel.Asfalt;
            }
            if (Are("lod", "sign", "railroad", "roadside", "decal", "shad", "window", "wall", "door", "fence", "light")) return Fel.Nimic;
            if (Are("grass", "lawn")) return Fel.Iarba;
            if (Are("dirt", "mud", "forestfloor")) return Fel.Pamant;
            if (Are("pave", "sidewalk", "sidelatino", "conc")) return Fel.Beton;
            if (Are("road", "tar_", "hiway", "asphalt", "tarmac", "crossing", "freeway", "junction")) return Fel.Asfalt;
            return Fel.Nimic;
        }

        static string Folder(string joc) => Path.Combine(joc, "UrbanRomania");
        static string Semn(string joc) => Path.Combine(Folder(joc), "texturi.txt");
        static string Director(string joc) => Path.Combine(Folder(joc), "gta3.dir.original");
        static string Img(string joc) => Path.Combine(joc, "models", "gta3.img");

        static string Gata(bool mare, bool iarna) => "gata " + Versiune + (mare ? " mare" : "") + (iarna ? " iarna" : "");
        public static bool Puse(string joc, bool mare = true, bool iarna = false) => File.Exists(Semn(joc)) && File.ReadAllText(Semn(joc)) == Gata(mare, iarna);
        public static bool DeScos(string joc) => File.Exists(Semn(joc));

        public static void Scoate(string joc)
        {
            if (!DeScos(joc)) return;
            if (File.Exists(Director(joc)))
            {
                var d = File.ReadAllBytes(Director(joc));
                using (var f = File.Open(Img(joc), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                {
                    f.Write(d, 8, d.Length - 8);
                    f.Flush(true);
                    f.SetLength(BitConverter.ToInt64(d, 0));
                }
                Memorie(joc, MemorieNoua, MemorieVeche);
                File.Delete(Director(joc));
            }
            File.Delete(Semn(joc));
        }

        static bool Memorie(string joc, uint de, uint la)
        {
            using (var f = File.Open(Path.Combine(joc, "gta_sa.exe"), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
            {
                var loc = CopieJoc.LocInFisier(f, LocMemorie);
                if (loc == null) return false;
                var b = new byte[10]; f.Position = loc.Value;
                if (f.Read(b, 0, 10) != 10 || !b.Take(6).SequenceEqual(CodMemorie)) return false;
                var acum = BitConverter.ToUInt32(b, 6);
                if (acum == la) return true;
                if (acum != de) return false;
                f.Position = loc.Value + 6; f.Write(BitConverter.GetBytes(la), 0, 4);
                return true;
            }
        }

        // Intoarce cate texturi au fost imbunatatite; 0 = jocul nu se potriveste si ramane neatins
        // mare: texturile de sol se maresc (grafica puternica); iarna: primesc zapada
        public static int Pune(string joc, Action<string, int> progres, CancellationToken ct, bool mare = true, bool iarna = false)
        {
            if (Puse(joc, mare, iarna)) return -1;
            Scoate(joc);
            var text = iarna ? "Pun zapada in oras (numai prima data)" : "Fac drumurile mai detaliate (numai prima data)";
            progres(text, 0);
            Directory.CreateDirectory(Folder(joc));
            byte[] cap; int numar; long lungime;
            using (var f = File.OpenRead(Img(joc)))
            {
                var h = new byte[8];
                if (f.Read(h, 0, 8) != 8 || Encoding.ASCII.GetString(h, 0, 4) != "VER2") return 0;
                numar = BitConverter.ToInt32(h, 4); lungime = f.Length;
                if (numar <= 0 || numar > 100000 || lungime % Sector != 0) return 0;
                cap = new byte[8 + numar * 32]; f.Position = 0; Citeste(f, cap);
            }
            var disc = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(joc))!);
            if (disc.AvailableFreeSpace < 1L << 30) return 0;
            if (mare && !Memorie(joc, MemorieVeche, MemorieVeche)) return 0;     // numai verificare: versiunea de joc este cea cunoscuta

            var original = new byte[8 + cap.Length]; BitConverter.GetBytes(lungime).CopyTo(original, 0); cap.CopyTo(original, 8);
            File.WriteAllBytes(Director(joc), original);
            File.WriteAllText(Semn(joc), "in lucru");
            var gata = false;
            try
            {
                var intrari = Enumerable.Range(0, numar).Where(i => Nume(cap, 8 + i * 32 + 8, 24).EndsWith(".txd", StringComparison.OrdinalIgnoreCase)).ToList();
                var facute = new ConcurrentDictionary<string, byte[]>(); int texturi = 0, pas = 0;
                using (var f = File.Open(Img(joc), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                {
                    long capat = lungime;
                    for (var k = 0; k < intrari.Count; k += 32)
                    {
                        ct.ThrowIfCancellationRequested();
                        var lot = intrari.Skip(k).Take(32).Select(i =>
                        {
                            var b = new byte[BitConverter.ToUInt16(cap, 8 + i * 32 + 4) * Sector];
                            f.Position = BitConverter.ToUInt32(cap, 8 + i * 32) * (long)Sector; Citeste(f, b);
                            return (i, b);
                        }).ToList();
                        var noi = new (byte[]? txd, int cate)[lot.Count];
                        Parallel.For(0, lot.Count, new ParallelOptions { MaxDegreeOfParallelism = Math.Max(1, Environment.ProcessorCount - 1) },
                            j => { try { noi[j] = Txd(lot[j].b, facute, mare, iarna); } catch (Exception e) when (e is IndexOutOfRangeException || e is ArgumentException || e is OverflowException) { noi[j] = (null, 0); } });
                        for (var j = 0; j < lot.Count; j++)
                        {
                            var t = noi[j].txd; if (t == null) continue;
                            var sectoare = (t.Length + Sector - 1) / Sector;
                            if (sectoare > ushort.MaxValue) continue;
                            f.Position = capat; f.Write(t, 0, t.Length);
                            var rest = sectoare * Sector - t.Length; if (rest > 0) f.Write(new byte[rest], 0, rest);
                            BitConverter.GetBytes((uint)(capat / Sector)).CopyTo(cap, 8 + lot[j].i * 32);
                            BitConverter.GetBytes((ushort)sectoare).CopyTo(cap, 8 + lot[j].i * 32 + 4);
                            capat += sectoare * (long)Sector; texturi += noi[j].cate;
                        }
                        var p = (int)((k + 32L) * 100 / Math.Max(1, intrari.Count));
                        if (p != pas) progres(text, Math.Min(99, pas = p));
                    }
                    f.Flush(true);
                    if (texturi == 0) return 0;
                    f.Position = 0; f.Write(cap, 0, cap.Length); f.Flush(true);
                }
                if (mare && !Memorie(joc, MemorieVeche, MemorieNoua)) return 0;
                File.WriteAllText(Semn(joc), Gata(mare, iarna));
                gata = true;
                return texturi;
            }
            finally { if (!gata) Scoate(joc); }
        }

        static void Citeste(Stream f, byte[] b) { for (int n, i = 0; i < b.Length; i += n) if ((n = f.Read(b, i, b.Length - i)) == 0) throw new EroareInstalare("gta3.img este incomplet. Apasa Sterge in setari, apoi INSTALEAZA."); }
        static string Nume(byte[] b, int p, int n) { var e = p; while (e < p + n && b[e] != 0) e++; return Encoding.ASCII.GetString(b, p, e - p); }
        static uint U(byte[] b, int p) => BitConverter.ToUInt32(b, p);

        // ---- TXD (RenderWare): 0x16 dictionar, 0x15 textura, 0x01 date
        public static (byte[]?, int) Txd(byte[] b, ConcurrentDictionary<string, byte[]> facute, bool mare = true, bool iarna = false)
        {
            if (b.Length < 40 || U(b, 0) != 0x16) return (null, 0);
            int sfarsit = 12 + (int)U(b, 4), p = 12, cate = 0, crestere = 0;
            if (sfarsit > b.Length) return (null, 0);
            var m = new MemoryStream();
            m.Write(b, 0, 12);
            while (p + 12 <= sfarsit)
            {
                var marime = 12 + (int)U(b, p + 4);
                if (marime < 12 || p + marime > sfarsit) return (null, 0);
                var nou = U(b, p) == 0x15 ? Textura(b, p, marime, facute, mare, iarna) : null;
                if (nou != null && crestere + nou.Length - marime <= MaxCrestere) { m.Write(nou, 0, nou.Length); crestere += nou.Length - marime; cate++; }
                else m.Write(b, p, marime);
                p += marime;
            }
            if (cate == 0 || p != sfarsit) return (null, 0);
            var r = m.ToArray(); BitConverter.GetBytes((uint)(r.Length - 12)).CopyTo(r, 4);
            return (r, cate);
        }

        const uint Dxt1 = 0x31545844, Dxt3 = 0x33545844, Dxt5 = 0x35545844;

        static byte[]? Textura(byte[] b, int p, int marime, ConcurrentDictionary<string, byte[]> facute, bool mare, bool iarna)
        {
            int s = p + 24;                                  // dupa antetul texturii si al datelor
            if (U(b, p + 12) != 1 || U(b, s) != 9) return null;
            var fel = Alege(Nume(b, s + 8, 32), iarna);
            if (fel == Fel.Frunze) return Frunze(b, p, marime);
            if (U(b, s + 76) != Dxt1) return null;
            int l = BitConverter.ToUInt16(b, s + 80), h = BitConverter.ToUInt16(b, s + 82), niveluri = b[s + 85];
            var format = U(b, s + 72);
            // Numai DXT1 fara transparenta, patrate de lucru obisnuite
            if (fel == Fel.Nimic || Nume(b, s + 40, 32) != "" || (b[s + 87] & 1) != 0 || (b[s + 87] & 8) == 0 || (format & 0xF00) != 0x200) return null;
            if (!Putere(l) || !Putere(h) || l < 16 || h < 16 || l > 1024 || h > 1024 || U(b, s + 88) != (uint)(l * h / 2)) return null;
            var marit = mare && l >= 64 && h >= 64 && l <= 256 && h <= 256 && fel <= Fel.Pamant;
            if (!marit)
            {
                if (!iarna || niveluri < 1) return null;
                // aceeasi marime si aceleasi niveluri: se schimba numai culorile, pe loc
                string cheia; using (var sha = SHA256.Create()) cheia = "z" + fel + ":" + niveluri + ":" + l + "x" + h + ":" + Convert.ToBase64String(sha.ComputeHash(b, s + 92, l * h / 2));
                var zapada = facute.GetOrAdd(cheia, _ => Imbunatateste(b, s + 92, l, h, fel, niveluri, false, true));
                if (88 + zapada.Length != (int)U(b, p + 16)) return null;
                var z = new byte[marime]; Buffer.BlockCopy(b, p, z, 0, marime); Buffer.BlockCopy(zapada, 0, z, 24 + 88, zapada.Length);
                return z;
            }

            // Tot atatea marimi mici ca in original, plus cea noua
            var cu = niveluri > 1 ? Math.Min(niveluri + 1, Niveluri(l * 2, h * 2, 1)) : Niveluri(l * 2, h * 2, 4);

            string cheie; using (var sha = SHA256.Create()) cheie = fel + ":" + cu + ":" + l + "x" + h + ":" + Convert.ToBase64String(sha.ComputeHash(b, s + 92, l * h / 2));
            var date = facute.GetOrAdd(cheie, _ => Imbunatateste(b, s + 92, l, h, fel, cu, true, iarna));

            int dateVechi = 12 + (int)U(b, p + 16), extensie = marime - 12 - dateVechi;
            if (extensie < 0) return null;
            var r = new byte[24 + 88 + date.Length + extensie];
            Buffer.BlockCopy(b, p, r, 0, 24 + 88);
            BitConverter.GetBytes((uint)(r.Length - 12)).CopyTo(r, 4); BitConverter.GetBytes((uint)(88 + date.Length)).CopyTo(r, 16);
            r[24 + 4] = 6;                                   // filtrare triliniara
            BitConverter.GetBytes((format & ~0x1000u) | 0x8000u).CopyTo(r, 24 + 72);   // are toate marimile mici, nu se genereaza automat
            BitConverter.GetBytes((ushort)(l * 2)).CopyTo(r, 24 + 80); BitConverter.GetBytes((ushort)(h * 2)).CopyTo(r, 24 + 82);
            r[24 + 85] = (byte)cu; r[24 + 87] = (byte)(r[24 + 87] & ~4);
            Buffer.BlockCopy(date, 0, r, 24 + 88, date.Length);
            Buffer.BlockCopy(b, p + 12 + dateVechi, r, 24 + 88 + date.Length, extensie);
            return r;
        }

        static bool Putere(int x) => x > 0 && (x & (x - 1)) == 0;
        static int Niveluri(int l, int h, int pana) { var n = 1; while (Math.Min(l, h) > pana) { l /= 2; h /= 2; n++; } return n; }

        // Intoarce toate nivelurile, fiecare cu marimea in fata, ca in TXD
        public static byte[] Imbunatateste(byte[] b, int p, int l, int h, Fel fel, int niveluri, bool marit = true, bool iarna = false)
        {
            var c = Decodeaza(b, p, l, h);
            if (marit) { c = Detaliu(Mareste(c, l, h), l * 2, h * 2, fel); l *= 2; h *= 2; }
            if (iarna) Ninge(c, l, h, fel);
            var m = new MemoryStream();
            for (var n = niveluri; n > 0; n--)
            {
                var d = Codeaza(c, l, h);
                m.Write(BitConverter.GetBytes(d.Length), 0, 4); m.Write(d, 0, d.Length);
                if (n > 1) { c = Injumatateste(c, l, h); l = Math.Max(1, l / 2); h = Math.Max(1, h / 2); }
            }
            return m.ToArray();
        }

        static void Culoare(int v, float[] c, int k) { c[k] = (v >> 11 & 31) * 255f / 31; c[k + 1] = (v >> 5 & 63) * 255f / 63; c[k + 2] = (v & 31) * 255f / 31; }

        public static float[] Decodeaza(byte[] b, int p, int l, int h)
        {
            var c = new float[l * h * 3]; var q = new float[12];
            for (var by = 0; by < h; by += 4) for (var bx = 0; bx < l; bx += 4, p += 8)
            {
                int a = b[p] | b[p + 1] << 8, z = b[p + 2] | b[p + 3] << 8; var biti = U(b, p + 4);
                Culoare(a, q, 0); Culoare(z, q, 3);
                for (var i = 0; i < 3; i++)
                {
                    q[6 + i] = a > z ? (2 * q[i] + q[3 + i]) / 3 : (q[i] + q[3 + i]) / 2;
                    q[9 + i] = a > z ? (q[i] + 2 * q[3 + i]) / 3 : 0;
                }
                for (var i = 0; i < 16; i++)
                {
                    int o = ((by + i / 4) * l + bx + i % 4) * 3, k = (int)(biti >> i * 2 & 3) * 3;
                    c[o] = q[k]; c[o + 1] = q[k + 1]; c[o + 2] = q[k + 2];
                }
            }
            return c;
        }

        // Catmull-Rom pe doua directii; marginile se leaga, fiindca texturile de sol se repeta
        static float[] Mareste(float[] c, int l, int h)
        {
            float[] Rand(float[] s, int sl, int sh, bool orizontal)
            {
                int dl = orizontal ? sl * 2 : sl, dh = orizontal ? sh : sh * 2; var d = new float[dl * dh * 3];
                for (var y = 0; y < dh; y++) for (var x = 0; x < dl; x++)
                {
                    int v = orizontal ? x : y, lat = orizontal ? sl : sh; float f = (v + .5f) / 2 - .5f; int i = (int)Math.Floor(f); f -= i;
                    float f2 = f * f, f3 = f2 * f;
                    float w0 = (-f3 + 2 * f2 - f) / 2, w1 = (3 * f3 - 5 * f2 + 2) / 2, w2 = (-3 * f3 + 4 * f2 + f) / 2, w3 = (f3 - f2) / 2;
                    int A(int j) { j = (j + lat) & (lat - 1); return (orizontal ? y * sl + j : j * sl + x) * 3; }
                    int a = A(i - 1), b0 = A(i), c0 = A(i + 1), e = A(i + 2), o = (y * dl + x) * 3;
                    for (var k = 0; k < 3; k++) d[o + k] = w0 * s[a + k] + w1 * s[b0 + k] + w2 * s[c0 + k] + w3 * s[e + k];
                }
                return d;
            }
            return Rand(Rand(c, l, h, true), l * 2, h, false);
        }

        static float[] Injumatateste(float[] c, int l, int h)
        {
            int L = Math.Max(1, l / 2), H = Math.Max(1, h / 2), dx = l > 1 ? 3 : 0, dy = h > 1 ? l * 3 : 0; var d = new float[L * H * 3];
            for (var y = 0; y < H; y++) for (var x = 0; x < L; x++) for (var k = 0; k < 3; k++)
            { int o = (y * (h > 1 ? 2 : 1) * l + x * (l > 1 ? 2 : 1)) * 3 + k; d[(y * L + x) * 3 + k] = (c[o] + c[o + dx] + c[o + dy] + c[o + dx + dy]) / 4; }
            return d;
        }

        // Zapada: groasa pe iarba si pamant, cu urme pe trotuar, subtire si batatorita pe asfalt (marcajele raman vizibile)
        static void Ninge(float[] c, int l, int h, Fel fel)
        {
            for (var y = 0; y < h; y++) for (var x = 0; x < l; x++)
            {
                float u = (float)x / l, v = (float)y / h, pata = Zgomot(u, v, 5, 5, 21), mic = Zgomot(u, v, 17, 17, 22), a; var o = (y * l + x) * 3;
                var lum = (c[o] * .3f + c[o + 1] * .59f + c[o + 2] * .11f) / 255;
                switch (fel)
                {
                    case Fel.Asfalt: a = .22f + .16f * Prag(pata * .35f + mic * .65f, .15f, .85f); break;
                    case Fel.Beton: a = .66f + .24f * Prag(pata * .45f + mic * .55f, .2f, .75f); break;
                    case Fel.Stanca: a = .22f + .60f * Prag(lum + (mic - .5f) * .3f, .25f, .60f); break;      // sta pe partile deschise
                    case Fel.Acoperis: a = .84f; break;
                    default: a = .86f + .12f * Prag(pata * .5f + mic * .5f, .25f, .5f); break;
                }
                var umbra = 1 + (Zar(x, y, 23) - .5f) * .05f + (Zgomot(u, v, Math.Max(4, l / 6), Math.Max(4, h / 6), 24) - .5f) * .09f + (lum - .4f) * .10f;
                c[o] = Math.Max(0, Math.Min(255, c[o] + (226 * umbra - c[o]) * a)); c[o + 1] = Math.Max(0, Math.Min(255, c[o + 1] + (232 * umbra - c[o + 1]) * a)); c[o + 2] = Math.Max(0, Math.Min(255, c[o + 2] + (241 * umbra - c[o + 2]) * a));
            }
        }
        static float Prag(float x, float a, float b) { x = Math.Max(0, Math.Min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }

        // Frunzele au transparenta: se schimba numai cele doua culori ale fiecarui bloc, deci conturul ramane exact
        static byte[]? Frunze(byte[] b, int p, int marime)
        {
            int s = p + 24, l = BitConverter.ToUInt16(b, s + 80), h = BitConverter.ToUInt16(b, s + 82), niveluri = b[s + 85]; var f = U(b, s + 76);
            if (f != Dxt1 && f != Dxt3 && f != Dxt5 || (b[s + 87] & 8) == 0 || niveluri < 1) return null;
            int pas = f == Dxt1 ? 8 : 16, q = s + 88, capat = p + marime, bloc = 0; var r = new byte[marime]; Buffer.BlockCopy(b, p, r, 0, marime); var c = new float[6];
            for (var n = 0; n < niveluri; n++)
            {
                if (q + 4 > capat) return null;
                var cat = (int)U(b, q); q += 4; if (cat < 0 || cat % pas != 0 || q + cat > capat) return null;
                for (var e = q + cat; q < e; q += pas, bloc++)
                {
                    var o = q + pas - 8; int a = b[o] | b[o + 1] << 8, z = b[o + 2] | b[o + 3] << 8; Culoare(a, c, 0); Culoare(z, c, 3);
                    for (var k = 0; k < 6; k += 3)
                    {
                        var lum = (c[k] * .3f + c[k + 1] * .59f + c[k + 2] * .11f) / 255; var t = Math.Min(.86f, (.26f + 1.15f * lum) * (.85f + .3f * Zar(bloc, n, 25)));
                        c[k] += (228 - c[k]) * t; c[k + 1] += (235 - c[k + 1]) * t; c[k + 2] += (244 - c[k + 2]) * t;
                    }
                    int S(int k) => (int)(c[k] * 31 / 255 + .5f) << 11 | (int)(c[k + 1] * 63 / 255 + .5f) << 5 | (int)(c[k + 2] * 31 / 255 + .5f);
                    int A = S(0), Z = S(3); var biti = U(b, o + 4);
                    // la DXT1 ordinea culorilor spune daca blocul are transparenta, deci trebuie pastrata
                    if (f == Dxt1 && a > z && A <= Z) { if (A == Z) { if (A < 65535) A++; else Z--; } else { var x = A; A = Z; Z = x; biti ^= 0x55555555; } }
                    else if (f == Dxt1 && a <= z && A > Z) { var x = A; A = Z; Z = x; biti ^= ~(biti >> 1) & 0x55555555; }     // 0 cu 1; 2 si 3 raman
                    var d = o - p; r[d] = (byte)A; r[d + 1] = (byte)(A >> 8); r[d + 2] = (byte)Z; r[d + 3] = (byte)(Z >> 8); BitConverter.GetBytes(biti).CopyTo(r, d + 4);
                }
            }
            return r;
        }

        static float Zar(int x, int y, int s) { unchecked { var n = (uint)(x * 374761393 + y * 668265263 + s * 1274126177); n = (n ^ n >> 13) * 1274126177; return ((n ^ n >> 16) & 0xFFFF) / 65535f; } }

        // Zgomot neted care se repeta la marginea texturii; celule = cate pete pe latura
        static float Zgomot(float u, float v, int cx, int cy, int s)
        {
            float x = u * cx, y = v * cy; int i = (int)x, j = (int)y; x -= i; y -= j; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y);
            float Z(int a, int b) => Zar(a % cx, b % cy, s);
            float sus = Z(i, j) + (Z(i + 1, j) - Z(i, j)) * x, jos = Z(i, j + 1) + (Z(i + 1, j + 1) - Z(i, j + 1)) * x;
            return sus + (jos - sus) * y;
        }

        static float[] Detaliu(float[] c, int l, int h, Fel fel)
        {
            for (var y = 0; y < h; y++) for (var x = 0; x < l; x++)
            {
                float u = (float)x / l, v = (float)y / h, d;
                float fin = Zar(x, y, 1) - .5f, bob = Zgomot(u, v, l / 3, h / 3, 2) - .5f, pata = Zgomot(u, v, 12, 12, 3) - .5f;
                switch (fel)
                {
                    case Fel.Asfalt:
                        d = fin * .24f + bob * .34f + pata * .10f;
                        if (Zar(x / 2, y / 2, 5) > .985f) d += .24f;                    // pietricele deschise
                        // fisuri subtiri, numai in unele locuri
                        var linie = Math.Abs(Zgomot(u, v, 7, 7, 6) + (Zgomot(u, v, 40, 40, 7) - .5f) * .12f - .5f);
                        if (Zgomot(u, v, 4, 4, 8) > .55f) d -= .42f * Math.Max(0, 1 - linie / .022f);
                        break;
                    case Fel.Beton: d = fin * .09f + bob * .11f + pata * .05f; if (Zar(x / 2, y / 2, 5) > .997f) d -= .10f; break;
                    case Fel.Iarba: d = (Zgomot(u, v, l / 2, h / 9, 4) - .5f) * .42f + (Zgomot(u, v, l / 3, h / 5, 9) - .5f) * .24f + fin * .08f; break;
                    default: d = fin * .12f + bob * .26f + pata * .06f; break;
                }
                var o = (y * l + x) * 3;
                for (var k = 0; k < 3; k++) c[o + k] = Math.Max(0, Math.Min(255, c[o + k] * (1 + d) + d * 6));
            }
            return c;
        }

        public static byte[] Codeaza(float[] c, int l, int h)
        {
            var r = new byte[Math.Max(1, l / 4) * Math.Max(1, h / 4) * 8]; var o = 0; var t = new float[48]; var q = new float[12];
            for (var by = 0; by < h; by += 4) for (var bx = 0; bx < l; bx += 4, o += 8)
            {
                float m0 = 0, m1 = 0, m2 = 0;
                for (var i = 0; i < 16; i++)
                {
                    var s = (Math.Min(h - 1, by + i / 4) * l + Math.Min(l - 1, bx + i % 4)) * 3;
                    m0 += t[i * 3] = c[s]; m1 += t[i * 3 + 1] = c[s + 1]; m2 += t[i * 3 + 2] = c[s + 2];
                }
                m0 /= 16; m1 /= 16; m2 /= 16;
                // axa principala a culorilor din bloc
                float xx = 0, xy = 0, xz = 0, yy = 0, yz = 0, zz = 0;
                for (var i = 0; i < 48; i += 3) { float a = t[i] - m0, b = t[i + 1] - m1, d = t[i + 2] - m2; xx += a * a; xy += a * b; xz += a * d; yy += b * b; yz += b * d; zz += d * d; }
                float ax = 1, ay = 1, az = 1;
                for (var i = 0; i < 4; i++)
                {
                    float a = xx * ax + xy * ay + xz * az, b = xy * ax + yy * ay + yz * az, d = xz * ax + yz * ay + zz * az, n = Math.Max(Math.Abs(a), Math.Max(Math.Abs(b), Math.Abs(d)));
                    if (n < 1e-6f) break; ax = a / n; ay = b / n; az = d / n;
                }
                var lung = ax * ax + ay * ay + az * az; float min = 0, max = 0;
                for (var i = 0; i < 48; i += 3) { var d = ((t[i] - m0) * ax + (t[i + 1] - m1) * ay + (t[i + 2] - m2) * az) / lung; min = Math.Min(min, d); max = Math.Max(max, d); }
                var strans = (max - min) / 32; min += strans; max -= strans;
                int S(float d)
                {
                    int V(float x, int n) => (int)Math.Max(0, Math.Min(n, x * n / 255 + .5f));
                    return V(m0 + d * ax, 31) << 11 | V(m1 + d * ay, 63) << 5 | V(m2 + d * az, 31);
                }
                int c0 = S(max), c1 = S(min); if (c0 < c1) { var x = c0; c0 = c1; c1 = x; }
                uint biti = 0;
                if (c0 != c1)
                {
                    Culoare(c0, q, 0); Culoare(c1, q, 3);
                    for (var i = 0; i < 3; i++) { q[6 + i] = (2 * q[i] + q[3 + i]) / 3; q[9 + i] = (q[i] + 2 * q[3 + i]) / 3; }
                    for (var i = 0; i < 16; i++)
                    {
                        var bun = 0; var e = float.MaxValue;
                        for (var k = 0; k < 4; k++) { float a = t[i * 3] - q[k * 3], b = t[i * 3 + 1] - q[k * 3 + 1], d = t[i * 3 + 2] - q[k * 3 + 2], s = a * a + b * b + d * d; if (s < e) { e = s; bun = k; } }
                        biti |= (uint)bun << i * 2;
                    }
                }
                r[o] = (byte)c0; r[o + 1] = (byte)(c0 >> 8); r[o + 2] = (byte)c1; r[o + 3] = (byte)(c1 >> 8); BitConverter.GetBytes(biti).CopyTo(r, o + 4);
            }
            return r;
        }
    }
}
