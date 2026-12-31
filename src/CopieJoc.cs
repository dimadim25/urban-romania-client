#nullable enable
// Copia separata a jocului: gasirea GTA-ului, versiunea lui si copierea fisierelor originale, fara moduri.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading;

namespace UrbanRomania
{
    public enum VersiuneGta { Lipsa, V10, Noua, Necunoscuta }

    public static class CopieJoc
    {
        // Numai ce are jocul original: modurile (.asi, cleo, modloader, d3d9.dll...) nu ajung in copie.
        static readonly string[] Foldere = { "anim", "audio", "data", "models", "movies", "text" };
        static readonly string[] Radacina = { "gta_sa.exe", "eax.dll", "ogg.dll", "vorbis.dll", "vorbisFile.dll", "stream.ini" };
        static readonly string[] Necesare = { "gta_sa.exe", "data/gta.dat", "data/default.dat", "models/gta3.img", "models/gta_int.img", "anim/ped.ifp", "vorbisFile.dll", "text/american.gxt" };
        const string Semn = "UrbanRomania-copie.txt";

        // Unde se afla in fisier o adresa din memoria programului
        public static long? LocInFisier(Stream s, uint adresa)
        {
            var b = new byte[4];
            uint C(long p, int n) { s.Position = p; b[0] = b[1] = b[2] = b[3] = 0; return s.Read(b, 0, n) == n ? BitConverter.ToUInt32(b, 0) : 0; }
            var pe = C(0x3C, 4); if (C(pe, 4) != 0x4550) return null;
            uint sectiuni = C(pe + 6, 2), optional = C(pe + 20, 2), baza = C(pe + 24 + 28, 4);
            for (var i = 0; i < sectiuni; i++)
            {
                var t = pe + 24 + optional + i * 40; uint rva = C(t + 12, 4), marime = C(t + 16, 4), loc = C(t + 20, 4);
                if (adresa >= baza + rva && adresa + 4 <= baza + rva + marime) return loc + (adresa - baza - rva);
            }
            return null;
        }

        // Aceleasi adrese ca in plugin-sdk (shared/GameVersion.cpp)
        public static VersiuneGta Versiune(string exe)
        {
            if (!File.Exists(exe)) return VersiuneGta.Lipsa;
            try
            {
                using (var s = File.OpenRead(exe))
                using (var b = new BinaryReader(s))
                {
                    uint? La(uint adresa)
                    {
                        s.Position = 0x3C; var pe = b.ReadInt32();
                        s.Position = pe; if (b.ReadUInt32() != 0x4550) return null;
                        s.Position = pe + 6; int sectiuni = b.ReadUInt16();
                        s.Position = pe + 20; int optional = b.ReadUInt16();
                        s.Position = pe + 24 + 28; var baza = b.ReadUInt32();
                        for (var i = 0; i < sectiuni; i++)
                        {
                            s.Position = pe + 24 + optional + i * 40 + 12;
                            uint rva = b.ReadUInt32(), marime = b.ReadUInt32(), loc = b.ReadUInt32();
                            if (adresa < baza + rva || adresa + 4 > baza + rva + marime) continue;
                            s.Position = loc + (adresa - baza - rva);
                            return b.ReadUInt32();
                        }
                        return null;
                    }
                    var cod = La(0x401000);
                    if (cod == 0x53EC8B55 || cod == 0x16197BE9 || La(0x82457C) == 0x94BF || La(0x8245BC) == 0x94BF) return VersiuneGta.V10;
                    if (La(0x8252FC) == 0x94BF || La(0x82533C) == 0x94BF || La(0x858D51) == 0x3539F633 || La(0x858C61) == 0x3539F633) return VersiuneGta.Noua;
                }
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException) { }
            return VersiuneGta.Necunoscuta;
        }

        // Folderele Steam din libraryfolders.vdf
        public static List<string> FoldereSteam(string vdf) =>
            Regex.Matches(vdf, "\"path\"\\s+\"([^\"]+)\"").Cast<Match>().Select(m => m.Groups[1].Value.Replace("\\\\", "\\")).ToList();

        static string Cale(string d, string c) => Path.Combine(d, c.Replace('/', Path.DirectorySeparatorChar));

        // Ce trebuie copiat: (de unde, unde), cu cai relative la tinta
        public static List<(string De, string La, long Marime)> Lista(string sursa)
        {
            var l = new List<(string, string, long)>();
            foreach (var d in Foldere.Select(f => Path.Combine(sursa, f)).Where(Directory.Exists))
                foreach (var f in new DirectoryInfo(d).EnumerateFiles("*", SearchOption.AllDirectories))
                {
                    var e = f.Extension.ToLowerInvariant();
                    if (e == ".asi" || e == ".dll" || e == ".exe" || e == ".cs") continue;
                    l.Add((f.FullName, f.FullName.Substring(sursa.TrimEnd('\\', '/').Length + 1), f.Length));
                }
            foreach (var n in Radacina)
            {
                // Un incarcator de moduri ia locul lui vorbisFile.dll si tine originalul in vorbisHooked.dll
                var de = Path.Combine(sursa, n == "vorbisFile.dll" && File.Exists(Path.Combine(sursa, "vorbisHooked.dll")) ? "vorbisHooked.dll" : n);
                if (File.Exists(de)) l.Add((de, n, new FileInfo(de).Length));
            }
            return l;
        }

        public static List<string> Lipsa(string joc) => Necesare.Where(c => !File.Exists(Cale(joc, c))).ToList();

        public static bool EsteCopia(string joc) => File.Exists(Path.Combine(joc, Semn));

        public static bool Gata(string joc) => EsteCopia(joc) && File.ReadAllText(Path.Combine(joc, Semn)).StartsWith("gata") && Lipsa(joc).Count == 0;

        // SA-MP citeste caile in ANSI: numele cu diacritice (C:\Users\Stefan cu virgula) il incurca
        public static bool CaleSimpla(string c) => c.All(x => x < 128);

        // Se poate relua: fisierele deja copiate, cu aceeasi marime si data, sunt sarite.
        public static void Copiaza(string sursa, string joc, Action<string, int> progres, CancellationToken ct)
        {
            sursa = Path.GetFullPath(sursa).TrimEnd('\\', '/'); joc = Path.GetFullPath(joc).TrimEnd('\\', '/');
            if ((joc + Path.DirectorySeparatorChar).StartsWith(sursa + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase)
                || (sursa + Path.DirectorySeparatorChar).StartsWith(joc + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                throw new EroareInstalare("Copia jocului nu poate sta in folderul GTA-ului tau.");
            var lipsa = Lipsa(sursa);
            if (lipsa.Count > 0) throw new EroareInstalare("GTA-ul gasit nu este intreg. Lipseste " + lipsa[0] + ". Reinstaleaza jocul sau alege alt folder.");
            if (Directory.Exists(joc) && !EsteCopia(joc) && Directory.EnumerateFileSystemEntries(joc).Any())
                throw new EroareInstalare("Folderul " + joc + " exista deja si nu este al launcherului.");
            Directory.CreateDirectory(joc);
            File.WriteAllText(Path.Combine(joc, Semn), "in lucru\r\n" + sursa);
            var lista = Lista(sursa);
            long total = Math.Max(1, lista.Sum(f => f.Marime)), facut = 0;
            Masini.Uita(joc);
            var tampon = new byte[1 << 20];
            var ultim = -1;
            foreach (var (de, relativ, marime) in lista)
            {
                ct.ThrowIfCancellationRequested();
                var la = Path.Combine(joc, relativ);
                var data = File.GetLastWriteTimeUtc(de);
                var vechi = new FileInfo(la);
                if (vechi.Exists && vechi.Length == marime && Math.Abs((vechi.LastWriteTimeUtc - data).TotalSeconds) < 3) { facut += marime; continue; }
                Directory.CreateDirectory(Path.GetDirectoryName(la)!);
                using (var din = new FileStream(de, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                using (var spre = File.Create(la))
                {
                    int n;
                    while ((n = din.Read(tampon, 0, tampon.Length)) > 0)
                    {
                        ct.ThrowIfCancellationRequested();
                        spre.Write(tampon, 0, n);
                        facut += n;
                        var p = (int)Math.Min(100, facut * 100 / total);
                        if (p != ultim) progres("Pregatesc jocul pentru server", ultim = p);
                    }
                }
                File.SetAttributes(la, FileAttributes.Normal);
                File.SetLastWriteTimeUtc(la, data);
            }
            File.WriteAllText(Path.Combine(joc, Semn), "gata\r\n" + sursa);
        }

        // Sterge numai un folder facut de noi
        public static void Sterge(string joc)
        {
            if (!EsteCopia(joc)) throw new EroareInstalare("Folderul nu este al launcherului: " + joc);
            foreach (var f in new DirectoryInfo(joc).EnumerateFiles("*", SearchOption.AllDirectories)) if (f.IsReadOnly) f.IsReadOnly = false;
            // Semnul ramane pana la sfarsit: o stergere intrerupta se poate relua
            foreach (var d in Directory.GetDirectories(joc)) Directory.Delete(d, true);
            foreach (var f in Directory.GetFiles(joc).OrderBy(f => Path.GetFileName(f) == Semn)) File.Delete(f);
            Directory.Delete(joc);
        }
    }

    // Launcherul se inlocuieste singur: programul pornit poate fi redenumit, dar nu sters.
    public static class ProgramNou
    {
        public static bool MaiNou(string nou, string acum) => Version.TryParse(nou.TrimStart('v'), out var a) && Version.TryParse(acum, out var b) && Trei(a) > Trei(b);
        static Version Trei(Version v) => new Version(v.Major, v.Minor, Math.Max(0, v.Build));

        public static void Inlocuieste(string exe, string nou)
        {
            var vechi = exe + ".vechi";
            if (File.Exists(vechi)) File.Delete(vechi);
            File.Move(exe, vechi);
            try { File.Move(nou, exe); }
            catch { File.Move(vechi, exe); throw; }
        }
    }
}
