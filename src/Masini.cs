#nullable enable
// Pune modelele din folderul "masini" (pachetul nostru) in gta3.img al COPIEI jocului. Scoate revine exact la ce era.
// Ordinea este mereu: jocul original, texturile de sol, masinile. Cine schimba texturile scoate intai masinile.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace UrbanRomania
{
    public static class Masini
    {
        const int Sector = 2048;
        static string Semn(string joc) => Path.Combine(joc, "UrbanRomania", "masini.txt");
        static string Director(string joc) => Path.Combine(joc, "UrbanRomania", "gta3.dir.masini");
        static string Img(string joc) => Path.Combine(joc, "models", "gta3.img");
        static List<string> Fisiere(string joc)
        {
            var d = Path.Combine(joc, "masini");
            return Directory.Exists(d) ? Directory.GetFiles(d).Where(f => f.EndsWith(".dff", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".txd", StringComparison.OrdinalIgnoreCase))
                .OrderBy(f => f, StringComparer.OrdinalIgnoreCase).ToList() : new List<string>();
        }
        static string Amprenta(IEnumerable<string> f)
        {
            using (var h = SHA256.Create()) return BitConverter.ToString(h.ComputeHash(Encoding.UTF8.GetBytes(string.Join("|", f.Select(x => Path.GetFileName(x).ToLowerInvariant() + Nucleu.Sha256(x)))))).Replace("-", "");
        }

        public static void Scoate(string joc)
        {
            if (File.Exists(Director(joc)))
            {
                var d = File.ReadAllBytes(Director(joc));
                using (var f = File.Open(Img(joc), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                { f.Write(d, 8, d.Length - 8); f.Flush(true); f.SetLength(BitConverter.ToInt64(d, 0)); }
                File.Delete(Director(joc));
            }
            if (File.Exists(Semn(joc))) File.Delete(Semn(joc));
        }

        // Cate fisiere au fost puse; -1 = erau deja
        public static int Aplica(string joc)
        {
            var fis = Fisiere(joc); var semn = "gata " + Amprenta(fis);
            if (File.Exists(Semn(joc)) && File.ReadAllText(Semn(joc)) == semn) return -1;
            Scoate(joc);
            if (fis.Count == 0) return 0;
            var gata = false;
            try
            {
                using (var f = File.Open(Img(joc), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
                {
                    var h = new byte[8]; if (f.Read(h, 0, 8) != 8 || Encoding.ASCII.GetString(h, 0, 4) != "VER2") throw new EroareInstalare("gta3.img nu este cel original. Apasa Sterge in setari, apoi INSTALEAZA.");
                    int n = BitConverter.ToInt32(h, 4); if (n <= 0 || n > 100000) throw new EroareInstalare("gta3.img este stricat. Apasa Sterge in setari, apoi INSTALEAZA.");
                    var cap = new byte[8 + n * 32]; f.Position = 0; for (int c, i = 0; i < cap.Length; i += c) if ((c = f.Read(cap, i, cap.Length - i)) == 0) throw new EroareInstalare("gta3.img este incomplet. Apasa Sterge in setari, apoi INSTALEAZA.");
                    var lungime = f.Length; var original = new byte[8 + cap.Length]; BitConverter.GetBytes(lungime).CopyTo(original, 0); cap.CopyTo(original, 8);
                    Directory.CreateDirectory(Path.GetDirectoryName(Semn(joc))!);
                    File.WriteAllBytes(Director(joc), original);
                    var capat = (lungime + Sector - 1) / Sector * Sector; var puse = 0;
                    foreach (var cale in fis)
                    {
                        var nume = Path.GetFileName(cale); var i = Enumerable.Range(0, n).FirstOrDefault(k => Nume(cap, 8 + k * 32 + 8).Equals(nume, StringComparison.OrdinalIgnoreCase));
                        if (!Nume(cap, 8 + i * 32 + 8).Equals(nume, StringComparison.OrdinalIgnoreCase)) continue;      // jocul nu are acest model
                        var b = File.ReadAllBytes(cale); var s = (b.Length + Sector - 1) / Sector; if (s == 0 || s > ushort.MaxValue) continue;
                        f.Position = capat; f.Write(b, 0, b.Length); f.Write(new byte[s * Sector - b.Length], 0, s * Sector - b.Length);
                        BitConverter.GetBytes((uint)(capat / Sector)).CopyTo(cap, 8 + i * 32); BitConverter.GetBytes((ushort)s).CopyTo(cap, 8 + i * 32 + 4);
                        capat += (long)s * Sector; puse++;
                    }
                    f.Flush(true); f.Position = 0; f.Write(cap, 0, cap.Length); f.Flush(true);
                    File.WriteAllText(Semn(joc), semn); gata = true;
                    return puse;
                }
            }
            finally { if (!gata) Scoate(joc); }
        }

        static string Nume(byte[] b, int p) { var e = p; while (e < p + 24 && b[e] != 0) e++; return Encoding.ASCII.GetString(b, p, e - p); }

        // gta3.img a fost copiat din nou: insemnarile vechi nu mai sunt valabile
        public static void Uita(string joc) { foreach (var n in new[] { "masini.txt", "gta3.dir.masini", "texturi.txt", "gta3.dir.original" }) { var c = Path.Combine(joc, "UrbanRomania", n); if (File.Exists(c)) File.Delete(c); } }
    }
}
