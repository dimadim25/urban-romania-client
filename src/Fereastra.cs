#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Win32;

namespace UrbanRomania
{
    public class Setari { public string nume { get; set; } = ""; public string nivel { get; set; } = "medium"; public string sursa { get; set; } = ""; public string joc { get; set; } = ""; }

    class Fereastra : Form
    {
        const string Titlu = "Urban Romania RP", Pagina = "https://launcher.urban/";
        static readonly Regex NumeBun = new Regex("^([A-Z][a-z]+_[A-Z][a-z]+|[A-Z]{3,20})$");     // sau un nume de admin, verificat de server
        // Ecranul negru de la 0.2.5 venea din filtrul de culori (a aparut si la 0.2.7, fara texturi), deci sunt pornite din nou la 0.2.9
        static readonly bool TexturiSol = true;
        static readonly string[] Niveluri = { "low", "medium", "puternic" };
        readonly WebView2 web = new WebView2 { Dock = DockStyle.Fill };
        readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = 16 << 20 };
        readonly HttpClient http = new HttpClient { Timeout = TimeSpan.FromMinutes(60) };
        readonly System.Windows.Forms.Timer ceas = new System.Windows.Forms.Timer { Interval = 20000 };
        readonly string caleSetari = Path.Combine(Program.Date, "launcher.json");
        readonly string gazda = ""; readonly int port;
        CancellationTokenSource oprire = new CancellationTokenSource();
        Setari setari = new Setari();
        string? sursa;
        VersiuneGta versiune = VersiuneGta.Lipsa;
        bool lucreaza, inJoc, inchide, laZi;
        DateTime verificat = DateTime.MinValue;
        string text = ""; int procent; string fel = "";

        [DllImport("user32.dll")] static extern bool ReleaseCapture();
        [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, IntPtr l);
        [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int a, ref int v, int n);

        public Fereastra()
        {
            Text = Titlu;
            Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            AutoScaleDimensions = new SizeF(96, 96); AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(1080, 640);
            FormBorderStyle = FormBorderStyle.None; StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(5, 10, 36);
            web.DefaultBackgroundColor = BackColor;
            Controls.Add(web);
            var adresa = Program.Resursa("server.txt");
            if (adresa != null)
            {
                var p = System.Text.Encoding.ASCII.GetString(adresa).Trim().Split(':');
                if (p.Length == 2 && int.TryParse(p[1], out port)) gazda = p[0];
            }
            try { if (File.Exists(caleSetari)) setari = json.Deserialize<Setari>(File.ReadAllText(caleSetari)) ?? new Setari(); }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException || e is InvalidOperationException) { Jurnal.Scrie("setari: " + e.Message); }
            if (Array.IndexOf(Niveluri, setari.nivel) < 0) setari.nivel = "medium";
            if (setari.nume == "") using (var k = Registry.CurrentUser.OpenSubKey(@"Software\SAMP")) if (k?.GetValue("PlayerName") is string n && NumeBun.IsMatch(n)) setari.nume = n;
            Load += async (s, e) => await PornesteWeb();
            HandleCreated += (s, e) => { var rotund = 2; try { DwmSetWindowAttribute(Handle, 33, ref rotund, 4); } catch (DllNotFoundException) { } };
            FormClosing += (s, e) => { if (lucreaza) { inchide = true; oprire.Cancel(); e.Cancel = true; Spune("Opresc in siguranta", procent); } };
            ceas.Tick += async (s, e) => { if (WindowState != FormWindowState.Minimized) await TrimiteServer(); };
        }

        protected override CreateParams CreateParams { get { var p = base.CreateParams; p.Style |= 0x20000; p.ClassStyle |= 0x20000; return p; } }     // minimizare din bara, umbra

        async Task PornesteWeb()
        {
            try
            {
                var dll = Path.Combine(Program.Date, "webview"); var pagina = Path.Combine(Program.Date, "pagina");
                Directory.CreateDirectory(dll); Directory.CreateDirectory(pagina);
                var incarcator = Path.Combine(dll, "WebView2Loader.dll"); var b = Program.Resursa("WebView2Loader.dll")!;
                if (!File.Exists(incarcator) || new FileInfo(incarcator).Length != b.Length) File.WriteAllBytes(incarcator, b);
                foreach (var f in new[] { "index.html", "Roboto.ttf" }) File.WriteAllBytes(Path.Combine(pagina, f), Program.Resursa(f)!);
                CoreWebView2Environment.SetLoaderDllFolderPath(dll);
                await web.EnsureCoreWebView2Async(await CoreWebView2Environment.CreateAsync(null, Path.Combine(dll, "date")));
                var c = web.CoreWebView2;
                c.Settings.AreDevToolsEnabled = c.Settings.AreDefaultContextMenusEnabled = c.Settings.IsStatusBarEnabled = c.Settings.IsZoomControlEnabled = c.Settings.AreBrowserAcceleratorKeysEnabled = false;
                c.SetVirtualHostNameToFolderMapping("launcher.urban", pagina, CoreWebView2HostResourceAccessKind.Deny);
                c.NavigationStarting += (s, e) => { if (!e.Uri.StartsWith(Pagina, StringComparison.Ordinal)) e.Cancel = true; };
                c.NewWindowRequested += (s, e) => e.Handled = true;
                c.WebMessageReceived += async (s, e) =>
                {
                    if (!e.Source.StartsWith(Pagina, StringComparison.Ordinal)) return;
                    try { await Mesaj(json.Deserialize<Dictionary<string, string>>(e.WebMessageAsJson)); }
                    catch (Exception x) { Jurnal.Scrie(x.ToString()); Eroare(x.Message); }
                };
                c.Navigate(Pagina + "index.html");
            }
            catch (Exception e)
            {
                Jurnal.Scrie(e.ToString());
                MessageBox.Show(this, "Launcherul nu poate deschide fereastra.\n\n" + e.Message + "\n\nJurnal: " + Jurnal.Cale, Titlu);
                Close();
            }
        }

        async Task Mesaj(Dictionary<string, string> m)
        {
            string V(string k) => m.TryGetValue(k, out var v) ? v ?? "" : "";
            switch (V("ce"))
            {
                case "gata": Trimite(new { fel = "noutati", lista = json.Deserialize<List<Noutate>>(System.Text.Encoding.UTF8.GetString(Program.Resursa("noutati.json")!)) }); Cauta(setari.sursa); TrimiteStare(); ceas.Start(); await TrimiteServer(); await Pregatire(false); break;
                case "muta": ReleaseCapture(); SendMessage(Handle, 0xA1, (IntPtr)2, IntPtr.Zero); break;
                case "mica": WindowState = FormWindowState.Minimized; break;
                case "inchide": Close(); break;
                case "nume": setari.nume = V("nume"); Salveaza(); break;
                case "nivel":
                    if (lucreaza || inJoc) break;
                    if (Array.IndexOf(Niveluri, V("nivel")) < 0) break;
                    setari.nivel = V("nivel"); laZi = false; Salveaza(); TrimiteStare();
                    await Pregatire(false);
                    break;
                case "alege": Alege(); break;
                case "joaca": await Joaca(V("nume")); break;
                case "opreste": if (lucreaza) { oprire.Cancel(); Spune("Opresc in siguranta", procent); } break;
                case "repara": laZi = false; if (CopieJoc.EsteCopia(Joc())) await Executa(PuneTot); else await Pregatire(true); break;
                case "sterge": await StergeCopia(); break;
                case "curata": await CurataVechi(); break;
                case "jurnal": try { Clipboard.SetText(text + "\r\n\r\n" + Jurnal.Final()); Trimite(new { fel = "copiat" }); } catch (ExternalException) { Eroare("Nu pot copia acum. Jurnalul este in " + Jurnal.Cale); } break;
                case "cumpara": Process.Start(new ProcessStartInfo("https://store.rockstargames.com/") { UseShellExecute = true }); break;
            }
        }

        void Trimite(object o) { if (!IsDisposed && web.CoreWebView2 != null) web.CoreWebView2.PostWebMessageAsJson(json.Serialize(o)); }

        static string FaraSemne(string t)
        {
            foreach (var (a, b) in new[] { ('ă', 'a'), ('â', 'a'), ('î', 'i'), ('ș', 's'), ('ț', 't'), ('Ă', 'A'), ('Â', 'A'), ('Î', 'I'), ('Ș', 'S'), ('Ț', 'T'), ('„', '"'), ('”', '"') }) t = t.Replace(a, b);
            return t.TrimEnd('…');
        }

        void Spune(string t, int p, string f = "") { text = FaraSemne(t); procent = p; fel = f; Jurnal.Scrie(text); TrimiteStare(); }
        void Eroare(string t) => Spune(t, 0, "eroare");

        void TrimiteStare()
        {
            var vechi = sursa != null && File.Exists(Path.Combine(sursa, "UrbanRomania", "stare.json"));
            Trimite(new { fel = "stare", mesaj = text, tip = fel, procent, lucreaza, inJoc, sursa = sursa ?? "", versiune = versiune.ToString(), instalat = Instalat(), laZi, joc = Joc(), setari.nume, setari.nivel, program = Program.Versiune, vechi });
        }

        async Task TrimiteServer()
        {
            if (gazda == "") { Trimite(new { fel = "server", pornit = false, online = 0, maxim = 0, ping = 0 }); return; }
            var s = await Server.Intreaba(gazda, port);
            Trimite(new { fel = "server", s.pornit, s.online, s.maxim, s.ping });
        }

        void Salveaza()
        {
            try { File.WriteAllText(caleSetari, json.Serialize(setari)); }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { Jurnal.Scrie("setari: " + e.Message); }
        }

        void Cauta(string? ales)
        {
            sursa = Cautare.Cel(string.IsNullOrEmpty(ales) ? null : ales);
            versiune = sursa == null ? VersiuneGta.Lipsa : CopieJoc.Versiune(Path.Combine(sursa, "gta_sa.exe"));
            Jurnal.Scrie("GTA: " + (sursa ?? "negasit") + " " + versiune + " | copia: " + Joc() + " | launcher " + Program.Versiune);
        }

        void Alege()
        {
            if (lucreaza || inJoc) return;
            using (var d = new OpenFileDialog { Title = "Alege gta_sa.exe", Filter = "GTA San Andreas|gta_sa.exe" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                var f = Path.GetDirectoryName(d.FileName)!;
                if (CopieJoc.EsteCopia(f)) { Eroare("Acesta este jocul pregatit de launcher. Alege GTA-ul tau, cel original."); return; }
                // Ce a ales jucatorul ramane, chiar daca exista alt GTA pe calculator
                sursa = f; versiune = CopieJoc.Versiune(d.FileName); setari.sursa = f; Salveaza();
                Spune("", 0);
            }
        }

        // ---- copia jocului
        string Joc() => setari.joc != "" ? setari.joc : Path.Combine(Program.Date, "joc");
        bool Instalat() { try { return CopieJoc.Gata(Joc()); } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { return false; } }

        void AlegeLoc()
        {
            if (CopieJoc.EsteCopia(Joc())) return;
            var trebuie = CopieJoc.Lista(sursa!).Sum(f => f.Marime) + (1L << 30);
            var locuri = new List<string>();
            var acasa = Path.Combine(Program.Date, "joc");
            if (CopieJoc.CaleSimpla(acasa)) locuri.Add(acasa);
            locuri.Add(Path.Combine(Path.GetPathRoot(Path.GetFullPath(sursa!)), "UrbanRomania"));
            locuri.AddRange(DriveInfo.GetDrives().Where(d => d.DriveType == DriveType.Fixed && d.IsReady).Select(d => Path.Combine(d.RootDirectory.FullName, "UrbanRomania")));
            foreach (var l in locuri)
                try { if (new DriveInfo(Path.GetPathRoot(l)).AvailableFreeSpace > trebuie) { setari.joc = l; Salveaza(); return; } }
                catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException) { }
            throw new EroareInstalare("Nu ai destul loc pe disc. Elibereaza cel putin " + (trebuie / (1L << 30) + 1) + " GB si incearca din nou.");
        }

        static readonly string Vechea = "GTA-ul gasit este o versiune mai noua. SA-MP merge numai cu versiunea 1.0 a jocului clasic. Daca ai si versiunea 1.0, alege folderul ei.";

        // Porneste singur verificarea daca jocul este deja pregatit; prima instalare o cere jucatorul
        async Task Pregatire(bool cerut)
        {
            if (lucreaza || inJoc) return;
            if (cerut || Instalat()) await Executa(PuneTot);
        }

        async Task<bool> Executa(Func<Task> actiune)
        {
            if (lucreaza) return false;
            if (!InchideJocul()) return false;
            lucreaza = true; oprire = new CancellationTokenSource();
            var ok = false;
            try { await actiune(); ok = true; }
            catch (UnauthorizedAccessException e) { Jurnal.Scrie(e.ToString()); Eroare("Windows nu permite scrierea in " + Joc() + ". Verifica antivirusul si incearca din nou."); }
            catch (OperationCanceledException) { if (oprire.IsCancellationRequested) Spune("Oprit. Poti continua oricand de unde ai ramas.", 0); else Eroare("Conexiunea a durat prea mult. Incearca din nou."); }
            catch (HttpRequestException e) { Jurnal.Scrie(e.ToString()); Eroare("Nu pot descarca. Verifica internetul si incearca din nou."); }
            catch (EroareInstalare e) { Eroare(e.Message); }
            catch (Exception e) { Jurnal.Scrie(e.ToString()); Eroare("Eroare: " + e.Message); }
            lucreaza = false;
            if (inchide) { Close(); return false; }
            TrimiteStare();
            return ok;
        }

        Nucleu Creeaza(string folder) => new Nucleu(folder, s => json.Deserialize<Stare>(s), s => json.Serialize(s));

        // Tot ce trebuie, in ordine: copia jocului, SA-MP, pachetul nostru, launcherul
        async Task PuneTot()
        {
            if (!Instalat())
            {
                if (sursa == null) throw new EroareInstalare("Nu am gasit GTA San Andreas. Alege folderul in care este instalat.");
                if (versiune == VersiuneGta.Noua) throw new EroareInstalare(Vechea);
                if (versiune != VersiuneGta.V10) throw new EroareInstalare("Nu recunosc versiunea din " + sursa + ". Este nevoie de GTA San Andreas 1.0.");
                AlegeLoc();
                var de = sursa; var la = Joc(); var raport = Raportor();
                await Task.Run(() => CopieJoc.Copiaza(de, la, raport, oprire.Token));
            }
            await AsiguraSamp();
            var m = await CitesteManifest();
            if (m.noutati.Count > 0) Trimite(new { fel = "noutati", lista = m.noutati });
            if (await ActualizeazaProgramul(m)) return;
            var nucleu = Creeaza(Joc()); var nivel = m.niveluri.ContainsKey(setari.nivel) ? setari.nivel : "medium"; var spune = Raportor();
            await Task.Run(() => nucleu.Actualizeaza(m, nivel, http, spune, oprire.Token));
            var joc = Joc();
            await Task.Run(() =>
            {
                // zapada apare la orice nivel, numai iarna; la grafica puternica solul este si mai detaliat
                bool mare = TexturiSol && nivel == "puternic", iarna = TexturiSol && Texturi.Iarna(DateTime.Now), vreaTexturi = mare || iarna;
                if (vreaTexturi != Texturi.Puse(joc, mare, iarna) || !vreaTexturi && Texturi.DeScos(joc)) Masini.Scoate(joc);
                if (!vreaTexturi) Texturi.Scoate(joc);
                else try { var cate = Texturi.Pune(joc, spune, oprire.Token, mare, iarna); if (cate >= 0) Jurnal.Scrie((iarna ? "zapada: " : "texturi de sol: ") + (cate == 0 ? "jocul nu se potriveste, raman cele originale" : cate.ToString())); }
                catch (IOException e) { Jurnal.Scrie("texturi: " + e); }      // jocul merge si fara ele
                spune("Pun masinile", 100);
                var masini = Masini.Aplica(joc); if (masini >= 0) Jurnal.Scrie("masini puse: " + masini);
            });
            laZi = true; verificat = DateTime.UtcNow;
            Spune("Totul este la zi. Distractie placuta!", 100);
        }

        Action<string, int> Raportor()
        {
            var p = new Progress<Tuple<string, int>>(x => { if (lucreaza) Spune(x.Item1, x.Item2); });
            return (t, n) => ((IProgress<Tuple<string, int>>)p).Report(Tuple.Create(t, n));
        }

        async Task<Manifest> CitesteManifest()
        {
            Spune("Caut actualizari", 0);
            using (var r = await http.GetAsync(Nucleu.Sursa + "latest/download/manifest.json", oprire.Token))
            {
                r.EnsureSuccessStatusCode();
                var m = json.Deserialize<Manifest>(await r.Content.ReadAsStringAsync());
                var proba = Program.Resursa("proba-manifest.json");
                if (proba != null && !(m.program != null && ProgramNou.MaiNou(m.program.versiune, Program.Versiune)))
                {
                    m = json.Deserialize<Manifest>(System.Text.Encoding.UTF8.GetString(proba));
                    Nucleu.PachetInclus = id => Program.Resursa("proba-" + id + ".zip");
                    Jurnal.Scrie("launcher de proba " + m.versiune);
                }
                Nucleu.Valideaza(m);
                return m;
            }
        }

        async Task<bool> ActualizeazaProgramul(Manifest m)
        {
            var p = m.program;
            if (p == null || !ProgramNou.MaiNou(p.versiune, Program.Versiune)) return false;
            if (!p.url.StartsWith(Nucleu.Sursa, StringComparison.Ordinal) || p.url.Contains("..")) throw new EroareInstalare("Adresa nepermisa pentru launcher.");
            var exe = Application.ExecutablePath; var nou = exe + ".nou";
            try
            {
                var spune = Raportor();
                await Task.Run(() => Nucleu.DescarcaVerificat(p.url, p.sha256, p.marime, nou, http, n => spune("Actualizez launcherul", (int)Math.Min(100, n * 100 / Math.Max(1, p.marime))), oprire.Token));
                ProgramNou.Inlocuieste(exe, nou);
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException)
            {
                // Folder protejat: launcherul vechi merge mai departe
                Jurnal.Scrie("Launcherul nu se poate actualiza: " + e.Message);
                return false;
            }
            Process.Start(new ProcessStartInfo(exe) { UseShellExecute = true });
            inchide = true;
            return true;
        }

        // Licenta SA-MP nu permite redistribuirea: instalatorul original se descarca dintr-o oglinda publica si se verifica.
        const string SampUrl = "https://www.gta-multiplayer.cz/downloads/sa-mp-0.3.7-R3-1-install.exe";
        const string SampSha = "db7d16f07f10ce4fb039cbb72acfcd9cdb94d0ad72f17ac19c3fa8c75929c5b9";
        const long SampMarime = 15534010;

        bool AreSamp() => File.Exists(Path.Combine(Joc(), "samp.exe")) && File.Exists(Path.Combine(Joc(), "samp.dll")) && Nucleu.DataPe(Path.Combine(Joc(), "samp.dll")) == Nucleu.SampR3;

        async Task AsiguraSamp()
        {
            if (AreSamp()) return;
            var temp = Path.Combine(Path.GetTempPath(), "UrbanRomania-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(temp);
            try
            {
                var exe = Path.Combine(temp, "sa-mp-0.3.7-R3-1-install.exe"); var spune = Raportor();
                await Task.Run(() => Nucleu.DescarcaVerificat(SampUrl, SampSha, SampMarime, exe, http, n => spune("Descarc SA-MP 0.3.7 R3", (int)Math.Min(100, n * 100 / SampMarime)), oprire.Token));
                // /S = fara ferestre, /D = folderul (ultima optiune, fara ghilimele). Daca nu reuseste, instalatorul se deschide normal.
                foreach (var optiuni in new[] { "/S ", "" })
                {
                    Spune(optiuni != "" ? "Instalez SA-MP. Daca Windows te intreaba, apasa Da." : "Urmeaza pasii din instalatorul SA-MP si lasa folderul completat.", 100);
                    try
                    {
                        using (var p = Process.Start(new ProcessStartInfo(exe, optiuni + "/D=" + Joc()) { UseShellExecute = true }))
                            if (p != null) await Task.Run(() => p.WaitForExit());
                    }
                    catch (System.ComponentModel.Win32Exception) { throw new EroareInstalare("Instalarea SA-MP a fost anulata. Apasa din nou si raspunde Da."); }
                    if (AreSamp()) break;
                }
            }
            finally { try { Directory.Delete(temp, true); } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { } }
            if (!AreSamp()) throw new EroareInstalare("SA-MP nu a ajuns in " + Joc() + ". Incearca din nou.");
            InchideJocul();
        }

        // Procesele pornite din copia noastra. renderer.exe este al interfetei si poate ramane pornit dupa joc.
        List<Process> Pornite()
        {
            var gasite = new List<Process>();
            foreach (var p in Process.GetProcesses())
            {
                var n = p.ProcessName.ToLowerInvariant(); string? cale = null;
                if (n == "gta_sa" || n == "samp" || n == "renderer")
                    try { cale = p.MainModule?.FileName; } catch (Exception e) when (e is System.ComponentModel.Win32Exception || e is InvalidOperationException) { }
                if (cale != null && cale.StartsWith(Joc() + "\\", StringComparison.OrdinalIgnoreCase)) gasite.Add(p); else p.Dispose();
            }
            return gasite;
        }

        bool InchideJocul()
        {
            var p = Pornite();
            if (p.Any(x => x.ProcessName.Equals("gta_sa", StringComparison.OrdinalIgnoreCase))
                && MessageBox.Show(this, "Jocul Urban Romania este inca pornit.\n\nIl inchid ca sa pot continua?", Titlu, MessageBoxButtons.YesNo) != DialogResult.Yes)
            { Eroare("Inchide jocul, apoi incearca din nou."); return false; }
            foreach (var x in p) try { x.Kill(); x.WaitForExit(5000); } catch (Exception e) when (e is System.ComponentModel.Win32Exception || e is InvalidOperationException) { }
            if (Pornite().Count == 0) return true;
            Eroare("Nu pot inchide jocul. Reporneste calculatorul si incearca din nou.");
            return false;
        }

        async Task Joaca(string nume)
        {
            if (lucreaza || inJoc) return;
            var primaData = !Instalat();
            if (!NumeBun.IsMatch(nume)) { Eroare("Numele trebuie sa fie de forma Prenume_Nume, de exemplu Andrei_Popescu."); return; }
            setari.nume = nume; Salveaza();
            // Launcherul poate sta deschis cu orele: inainte de joc cautam din nou actualizari
            if ((DateTime.UtcNow - verificat).TotalSeconds > 30) laZi = false;
            if (!laZi && !await Executa(PuneTot) || IsDisposed || !laZi) return;
            if (primaData) return;          // dupa instalare, jucatorul apasa JOACA atunci cand vrea
            if (gazda == "") { Eroare("Launcherul nu are adresa serverului. Descarca versiunea noua."); return; }
            try
            {
                // samp.exe citeste de aici jocul si numele
                using (var k = Registry.CurrentUser.CreateSubKey(@"Software\SAMP"))
                { k.SetValue("gta_sa_exe", Path.Combine(Joc(), "gta_sa.exe")); k.SetValue("PlayerName", nume); }
            }
            catch (Exception e) when (e is UnauthorizedAccessException || e is System.Security.SecurityException || e is IOException) { Eroare("Nu pot seta SA-MP: " + e.Message); return; }
            var pornit = DateTime.Now;
            try { Process.Start(new ProcessStartInfo(Path.Combine(Joc(), "samp.exe"), gazda + ":" + port) { WorkingDirectory = Joc(), UseShellExecute = true }); }
            catch (System.ComponentModel.Win32Exception e) { Eroare("Jocul nu a pornit: " + e.Message); return; }
            inJoc = true;
            Spune("Jocul porneste. Lasa launcherul deschis.", 100);
            string? cauza = null;
            var minimizat = Task.Delay(6000).ContinueWith(t => { if (inJoc && !IsDisposed) WindowState = FormWindowState.Minimized; }, TaskScheduler.FromCurrentSynchronizationContext());
            try { cauza = await Supraveghere.Urmareste(Joc(), pornit, () => IsDisposed); }
            finally { inJoc = false; }
            if (IsDisposed) return;
            WindowState = FormWindowState.Normal; Activate();
            if (cauza == null) { Spune("Bine ai revenit!", 100); await TrimiteServer(); laZi = false; await Pregatire(false); }
            else Eroare(cauza + (File.Exists(Supraveghere.Raport) && File.GetLastWriteTime(Supraveghere.Raport) > pornit ? " Raportul complet este pe Desktop: UrbanRomania-raport.txt" : ""));
        }

        async Task StergeCopia()
        {
            if (inJoc || !CopieJoc.EsteCopia(Joc())) return;
            if (MessageBox.Show(this, "Sterg jocul pregatit de launcher din\n" + Joc() + "?\n\nGTA-ul tau original nu este atins.", Titlu, MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            if (!await Executa(() => { Spune("Sterg jocul pregatit", 0); return Task.Run(() => CopieJoc.Sterge(Joc())); })) return;
            setari.joc = ""; laZi = false; Salveaza(); Cauta(setari.sursa); Spune("Jocul pregatit a fost sters.", 0);
        }

        // Versiunile pana la 0.1.5 puneau pachetul direct in GTA-ul jucatorului
        async Task CurataVechi()
        {
            var d = sursa;
            if (inJoc || d == null || !File.Exists(Path.Combine(d, "UrbanRomania", "stare.json"))) return;
            if (MessageBox.Show(this, "Launcherul vechi a pus fisiere in GTA-ul tau:\n" + d + "\n\nLe scot si pun la loc fisierele tale?", Titlu, MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            if (await Executa(() => Task.Run(() => Creeaza(d).Dezinstaleaza()))) Spune("GTA-ul tau este din nou cum era.", 0);
        }
    }
}
