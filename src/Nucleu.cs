#nullable enable
// Logica de instalare, fara interfata grafica, ca sa poata fi testata separat.
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net.Http;
using System.Security.Cryptography;
using System.Threading;
using System.Threading.Tasks;

namespace UrbanRomania
{
    public class Fisier { public string cale { get; set; } = ""; public string sha256 { get; set; } = ""; }

    public class Pachet
    {
        public string id { get; set; } = "";
        public string url { get; set; } = "";
        public string sha256 { get; set; } = "";
        public long marime { get; set; }
        public List<Fisier> fisiere { get; set; } = new List<Fisier>();
    }

    public class ProgramPublicat { public string versiune { get; set; } = ""; public string url { get; set; } = ""; public string sha256 { get; set; } = ""; public long marime { get; set; } }
    public class Noutate { public string data { get; set; } = ""; public string titlu { get; set; } = ""; public string text { get; set; } = ""; }

    public class Manifest
    {
        public ProgramPublicat? program { get; set; }       // launcherul insusi; lipseste in versiunile pana la 0.1.5
        public List<Noutate> noutati { get; set; } = new List<Noutate>();
        public int format { get; set; }
        public string versiune { get; set; } = "";
        public Dictionary<string, List<string>> niveluri { get; set; } = new Dictionary<string, List<string>>();
        public List<Pachet> pachete { get; set; } = new List<Pachet>();
    }

    public class FisierInstalat
    {
        public string cale { get; set; } = "";
        public string sha256 { get; set; } = "";
        public string pachet { get; set; } = "";
        public bool copie { get; set; }     // exista originalul jucatorului in UrbanRomania\copii
    }

    public class Stare
    {
        public string nivel { get; set; } = "";
        public Dictionary<string, string> pachete { get; set; } = new Dictionary<string, string>();
        public List<FisierInstalat> fisiere { get; set; } = new List<FisierInstalat>();
        public List<string> oprite { get; set; } = new List<string>();     // moduri straine mutate in UrbanRomania\oprite
    }

    public class EroareInstalare : Exception { public EroareInstalare(string m) : base(m) { } }

    public class Nucleu
    {
        // Numai de aici se descarca, indiferent ce scrie in manifest.
        public const string Sursa = "https://github.com/dimadim25/urban-romania-client/releases/";

        // Launcherul de proba are in el pachetele inca nepublicate; suma SHA-256 se verifica la fel.
        public static Func<string, byte[]?> PachetInclus = id => null;

        readonly string joc, date, copii, caleStare;
        readonly Func<Stare, string> scrieJson;
        readonly Func<string, Stare> citesteJson;
        readonly string prefixUrl;
        public Stare Stare { get; private set; }

        public Nucleu(string folderJoc, Func<string, Stare> citeste, Func<Stare, string> scrie, string prefix = Sursa)
        {
            joc = Path.GetFullPath(folderJoc);
            date = Path.Combine(joc, "UrbanRomania");
            copii = Path.Combine(date, "copii");
            caleStare = Path.Combine(date, "stare.json");
            scrieJson = scrie;
            citesteJson = citeste;
            prefixUrl = prefix;
            Stare = File.Exists(caleStare) ? citeste(File.ReadAllText(caleStare)) : new Stare();
        }

        // Accepta numai cai relative, in interiorul folderului jocului.
        public static string CaleSigura(string radacina, string cale)
        {
            if (string.IsNullOrWhiteSpace(cale) || cale.IndexOfAny(new[] { ':', '\\', '\0' }) >= 0 || cale.StartsWith("/")
                || cale.Split('/').Any(p => p.Length == 0 || p == "." || p == ".." || p.EndsWith(".") || p.EndsWith(" ")))
                throw new EroareInstalare("Cale nepermisă în pachet: " + cale);
            return Path.Combine(radacina, cale.Replace('/', Path.DirectorySeparatorChar));
        }

        public static string Sha256(string fisier)
        {
            using (var s = File.OpenRead(fisier))
            using (var h = SHA256.Create())
                return BitConverter.ToString(h.ComputeHash(s)).Replace("-", "").ToLowerInvariant();
        }

        // Alte moduri .asi, care nu vin de la noi: utile in jurnal cand jocul se inchide.
        public List<string> AlteModuri() => new[] { joc, Path.Combine(joc, "scripts") }.Where(Directory.Exists)
            .SelectMany(d => Directory.GetFiles(d, "*.asi")).Select(f => f.Substring(joc.Length + 1).Replace('\\', '/'))
            .Where(c => Stare.fisiere.All(f => !f.cale.Equals(c, StringComparison.OrdinalIgnoreCase))).ToList();

        // Muta modurile straine deoparte; Dezinstaleaza le pune la loc.
        public void DaDeoparte(List<string> cai)
        {
            VerificaBlocate(cai);
            foreach (var cale in cai)
            {
                var de = CaleSigura(joc, cale); var la = CaleSigura(Path.Combine(date, "oprite"), cale);
                Directory.CreateDirectory(Path.GetDirectoryName(la)!);
                if (File.Exists(la)) la += "." + DateTime.Now.Ticks;
                else { Stare.oprite.Add(cale); Salveaza(); }
                Incearca(cale, () => File.Move(de, la));
            }
        }

        // Data din antetul PE; pentru SA-MP 0.3.7 R3-1 este 0x5C0B4243 (aceeasi verificare ca in omp-cef).
        public const uint SampR3 = 0x5C0B4243;
        public static uint DataPe(string fisier)
        {
            using (var b = new BinaryReader(File.OpenRead(fisier)))
            {
                b.BaseStream.Position = 0x3C;
                var pe = b.ReadInt32();
                b.BaseStream.Position = pe + 8;
                return b.ReadUInt32();
            }
        }

        void Salveaza()
        {
            Directory.CreateDirectory(date);
            var nou = caleStare + ".nou";
            File.WriteAllText(nou, scrieJson(Stare));
            if (File.Exists(caleStare)) File.Delete(caleStare);
            File.Move(nou, caleStare);
        }

        public static void Valideaza(Manifest m)
        {
            if (m.format != 1) throw new EroareInstalare("Programul este prea vechi. Descarcă versiunea nouă.");
            foreach (var p in m.pachete)
                foreach (var f in p.fisiere)
                {
                    CaleSigura("x", f.cale);
                    if (f.cale.StartsWith("UrbanRomania/", StringComparison.OrdinalIgnoreCase)
                        || f.cale.Equals("gta_sa.exe", StringComparison.OrdinalIgnoreCase)
                        || f.cale.Equals("samp.dll", StringComparison.OrdinalIgnoreCase)
                        || f.cale.Equals("samp.exe", StringComparison.OrdinalIgnoreCase))
                        throw new EroareInstalare("Pachetul nu are voie să schimbe " + f.cale);
                }
        }

        public List<Pachet> PacheteNivel(Manifest m, string nivel)
        {
            if (!m.niveluri.TryGetValue(nivel, out var ids)) throw new EroareInstalare("Nivel necunoscut: " + nivel);
            return ids.Select(id => m.pachete.FirstOrDefault(p => p.id == id)
                ?? throw new EroareInstalare("Lipsește pachetul " + id)).ToList();
        }

        bool Intreg(Pachet p) => Stare.pachete.TryGetValue(p.id, out var sha) && sha == p.sha256
            && Stare.fisiere.Where(f => f.pachet == p.id).All(f =>
            {
                var c = CaleSigura(joc, f.cale);
                // fisierele .ini pot fi modificate de jucator sau de mod
                return File.Exists(c) && (f.cale.EndsWith(".ini", StringComparison.OrdinalIgnoreCase) || Sha256(c) == f.sha256);
            });

        public async Task Actualizeaza(Manifest m, string nivel, HttpClient http, Action<string, int> progres, CancellationToken ct)
        {
            Valideaza(m);
            var dorite = PacheteNivel(m, nivel);
            progres("Verific fișierele…", 0);
            var lipsa = dorite.Where(p => !Intreg(p)).ToList();

            var temp = Path.Combine(date, "temp");
            if (Directory.Exists(temp)) Directory.Delete(temp, true);
            try
            {
                Directory.CreateDirectory(temp);
                // Intai descarcam si verificam tot, abia apoi atingem jocul.
                long total = lipsa.Sum(p => p.marime), facut = 0;
                foreach (var p in lipsa)
                {
                    await Descarca(p, Path.Combine(temp, p.id + ".zip"), http,
                        n => { facut += n; progres("Descarc " + p.id + "…", total > 0 ? (int)Math.Min(90, facut * 90 / total) : 0); }, ct);
                }
                foreach (var p in lipsa) Extrage(p, Path.Combine(temp, p.id + ".zip"), Path.Combine(temp, p.id));

                ct.ThrowIfCancellationRequested();
                progres("Instalez…", 92);
                var deScos = Stare.fisiere.Select(f => f.pachet).Distinct().Where(id => dorite.All(p => p.id != id)).ToList();
                var atinse = Stare.fisiere.Where(f => deScos.Contains(f.pachet) || lipsa.Any(p => p.id == f.pachet)).Select(f => f.cale)
                    .Concat(lipsa.SelectMany(p => p.fisiere).Select(f => f.cale)).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
                CuRevenire(atinse, Path.Combine(temp, "inapoi"), () =>
                {
                    foreach (var id in deScos) Scoate(id, null);
                    foreach (var p in lipsa)
                    {
                        Scoate(p.id, new HashSet<string>(p.fisiere.Select(f => f.cale), StringComparer.OrdinalIgnoreCase));
                        Pune(p, Path.Combine(temp, p.id));
                    }
                    Stare.nivel = nivel;
                    Salveaza();
                });
                progres("Totul este la zi.", 100);
            }
            finally { try { if (Directory.Exists(temp)) Directory.Delete(temp, true); } catch (IOException) { } }
        }

        // Un fisier poate fi tinut cateva momente de antivirus; reincercam inainte sa renuntam.
        static void Incearca(string cale, Action a)
        {
            for (var i = 0; ; i++)
                try { a(); return; }
                catch (IOException e) when (!(e is FileNotFoundException) && !(e is DirectoryNotFoundException))
                {
                    if (i == 5) throw new EroareInstalare("Fișierul " + cale + " nu poate fi schimbat. Închide jocul și SA-MP, apoi încearcă din nou. (" + e.Message + ")");
                    Thread.Sleep(400);
                }
        }

        void VerificaBlocate(IEnumerable<string> cai)
        {
            foreach (var cale in cai)
            {
                var c = CaleSigura(joc, cale);
                if (File.Exists(c)) Incearca(cale, () => { using (File.Open(c, FileMode.Open, FileAccess.ReadWrite, FileShare.None)) { } });
            }
        }

        // Ori se fac toate schimbarile, ori jocul ramane exact cum era.
        void CuRevenire(List<string> atinse, string inapoi, Action schimbari)
        {
            VerificaBlocate(atinse);
            var stareVeche = scrieJson(Stare);
            var zone = new[] { (joc, Path.Combine(inapoi, "joc")), (copii, Path.Combine(inapoi, "copii")) };
            foreach (var (de, la) in zone)
                foreach (var cale in atinse)
                {
                    var c = CaleSigura(de, cale);
                    if (!File.Exists(c)) continue;
                    var k = CaleSigura(la, cale);
                    Directory.CreateDirectory(Path.GetDirectoryName(k)!);
                    File.Copy(c, k);
                }
            try { schimbari(); }
            catch
            {
                foreach (var (de, la) in zone)
                    foreach (var cale in atinse)
                    {
                        var c = CaleSigura(de, cale); var k = CaleSigura(la, cale);
                        if (File.Exists(k)) { Directory.CreateDirectory(Path.GetDirectoryName(c)!); Incearca(cale, () => File.Copy(k, c, true)); }
                        else if (File.Exists(c)) { Incearca(cale, () => File.Delete(c)); StergeGoale(Path.GetDirectoryName(c)!); }
                    }
                Stare = citesteJson(stareVeche);
                Salveaza();
                throw;
            }
        }

        async Task Descarca(Pachet p, string tinta, HttpClient http, Action<long> citit, CancellationToken ct)
        {
            if (!p.url.StartsWith(prefixUrl, StringComparison.Ordinal) || p.url.Contains("..")) throw new EroareInstalare("Adresă nepermisă pentru " + p.id);
            var inclus = PachetInclus(p.id);
            if (inclus != null)
            {
                File.WriteAllBytes(tinta, inclus); citit(inclus.Length);
                if (Sha256(tinta) == p.sha256) return;
                citit(-inclus.Length);
            }
            await DescarcaVerificat(p.url, p.sha256, p.marime, tinta, http, citit, ct, diferente: true);
        }

        // "citit" primeste totalul de pana acum sau, cu diferente = true, numai octetii noi.
        public static async Task DescarcaVerificat(string url, string sha256, long marime, string tinta, HttpClient http, Action<long> citit, CancellationToken ct, bool diferente = false)
        {
            var nume = Path.GetFileNameWithoutExtension(tinta);
            using (var r = await http.GetAsync(url, HttpCompletionOption.ResponseHeadersRead, ct))
            {
                r.EnsureSuccessStatusCode();
                using (var din = await r.Content.ReadAsStreamAsync())
                using (var spre = File.Create(tinta))
                {
                    var tampon = new byte[1 << 17]; int n; long scris = 0;
                    while ((n = await din.ReadAsync(tampon, 0, tampon.Length, ct)) > 0)
                    {
                        if ((scris += n) > marime) throw new EroareInstalare("Descărcarea " + nume + " este mai mare decât trebuie.");
                        await spre.WriteAsync(tampon, 0, n, ct);
                        citit(diferente ? n : scris);
                    }
                }
            }
            if (Sha256(tinta) != sha256) throw new EroareInstalare("Descărcarea " + nume + " este coruptă. Încearcă din nou.");
        }

        static void Extrage(Pachet p, string zip, string tinta)
        {
            using (var fs = File.OpenRead(zip))
            using (var a = new ZipArchive(fs, ZipArchiveMode.Read))
                foreach (var f in p.fisiere)
                {
                    var e = a.GetEntry(f.cale) ?? throw new EroareInstalare("Lipsește din arhivă: " + f.cale);
                    var c = CaleSigura(tinta, f.cale);
                    Directory.CreateDirectory(Path.GetDirectoryName(c)!);
                    using (var din = e.Open()) using (var spre = File.Create(c)) din.CopyTo(spre);
                    if (Sha256(c) != f.sha256) throw new EroareInstalare("Fișier greșit în arhivă: " + f.cale);
                }
        }

        void Pune(Pachet p, string sursa)
        {
            foreach (var f in p.fisiere)
            {
                var c = CaleSigura(joc, f.cale);
                var vechi = Stare.fisiere.FirstOrDefault(x => x.cale.Equals(f.cale, StringComparison.OrdinalIgnoreCase));
                bool copie = vechi != null && vechi.copie;
                if (vechi == null && File.Exists(c) && Sha256(c) != f.sha256)
                {
                    var k = CaleSigura(copii, f.cale);
                    Directory.CreateDirectory(Path.GetDirectoryName(k)!);
                    if (!File.Exists(k)) File.Copy(c, k);
                    copie = true;
                }
                if (vechi != null) Stare.fisiere.Remove(vechi);
                // Starea se scrie inaintea fisierului: dupa o intrerupere stim ce este al nostru.
                Stare.fisiere.Add(new FisierInstalat { cale = f.cale, sha256 = f.sha256, pachet = p.id, copie = copie });
                Salveaza();
                Directory.CreateDirectory(Path.GetDirectoryName(c)!);
                Incearca(f.cale, () => File.Copy(Path.Combine(sursa, f.cale.Replace('/', Path.DirectorySeparatorChar)), c, true));
            }
            Stare.pachete[p.id] = p.sha256;
            Salveaza();
        }

        // Sterge fisierele unui pachet si pune la loc originalele. "pastreaza" = cai care vor fi rescrise imediat.
        void Scoate(string id, HashSet<string>? pastreaza)
        {
            Stare.pachete.Remove(id);
            Salveaza();
            foreach (var f in Stare.fisiere.Where(f => f.pachet == id).ToList())
            {
                if (pastreaza != null && pastreaza.Contains(f.cale)) continue;
                var c = CaleSigura(joc, f.cale);
                if (File.Exists(c)) Incearca(f.cale, () => File.Delete(c));
                var k = CaleSigura(copii, f.cale);
                if (f.copie && File.Exists(k)) { Directory.CreateDirectory(Path.GetDirectoryName(c)!); File.Move(k, c); }
                Stare.fisiere.Remove(f);
                Salveaza();
                StergeGoale(Path.GetDirectoryName(c)!);
            }
        }

        void StergeGoale(string d)
        {
            while (d.Length > joc.Length && Directory.Exists(d) && !Directory.EnumerateFileSystemEntries(d).Any())
            {
                Directory.Delete(d);
                d = Path.GetDirectoryName(d)!;
            }
        }

        public void Dezinstaleaza()
        {
            VerificaBlocate(Stare.fisiere.Select(f => f.cale));
            foreach (var id in Stare.fisiere.Select(f => f.pachet).Distinct().ToList()) Scoate(id, null);
            foreach (var cale in Stare.oprite)
            {
                var de = CaleSigura(Path.Combine(date, "oprite"), cale); var la = CaleSigura(joc, cale);
                if (!File.Exists(de) || File.Exists(la)) continue;
                Directory.CreateDirectory(Path.GetDirectoryName(la)!);
                File.Move(de, la);
            }
            Stare = new Stare();
            if (Directory.Exists(date)) Directory.Delete(date, true);
        }
    }
}
