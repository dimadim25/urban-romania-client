#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

namespace UrbanRomania
{
    static class Program
    {
        [STAThread]
        static void Main()
        {
            using (var unic = new Mutex(true, "UrbanRomaniaLansator", out var primul))
            {
                if (!primul) return;
                ServicePointManager.SecurityProtocol |= SecurityProtocolType.Tls12;
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Application.Run(new Fereastra());
            }
        }
    }

    static class Jurnal
    {
        public static readonly string Cale = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "UrbanRomania", "jurnal.txt");
        static string ultim = "";
        public static void Scrie(string t)
        {
            if (t == ultim) return;
            ultim = t;
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(Cale)!);
                if (File.Exists(Cale) && new FileInfo(Cale).Length > 500000) File.Delete(Cale);
                File.AppendAllText(Cale, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss ") + t + "\r\n");
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { }
        }
        public static string Final()
        {
            try { var l = File.ReadAllLines(Cale); return string.Join("\r\n", l.Skip(Math.Max(0, l.Length - 60))); }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { return ""; }
        }
    }

    class Fereastra : Form
    {
        static readonly Color Fundal = Color.FromArgb(14, 19, 28), Panou = Color.FromArgb(30, 38, 52), Text1 = Color.FromArgb(244, 247, 251),
            Text2 = Color.FromArgb(174, 185, 201), Albastru = Color.FromArgb(10, 58, 155), Galben = Color.FromArgb(252, 209, 22);
        readonly TextBox folder = new TextBox();
        readonly RadioButton[] niveluri;
        readonly TextBox stare = new TextBox();
        readonly ProgressBar bara = new ProgressBar();
        readonly Button instaleaza, joaca, scoate, cauta, copiaza;
        readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = 16 << 20 };
        readonly HttpClient http = new HttpClient { Timeout = TimeSpan.FromMinutes(60) };
        readonly CancellationTokenSource oprire = new CancellationTokenSource();
        bool lucreaza;

        public Fereastra()
        {
            Text = "Urban România RP";
            Icon = SystemIcons.Application;
            AutoScaleDimensions = new SizeF(96, 96);
            AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(560, 500);
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Fundal; ForeColor = Text1;
            Font = new Font("Segoe UI", 10);

            foreach (var (x, l, c) in new[] { (0, 187, Color.FromArgb(0, 43, 127)), (187, 186, Galben), (373, 187, Color.FromArgb(206, 17, 38)) })
                Controls.Add(new Panel { Left = x, Top = 0, Width = l, Height = 4, BackColor = c });
            Eticheta("URBAN ROMÂNIA RP", 24, 22, 510, 36, new Font("Segoe UI", 18, FontStyle.Bold), Text1);
            Eticheta("Instalează și actualizează interfața și grafica serverului.", 26, 60, 510, 22, Font, Text2);

            Eticheta("Folderul GTA San Andreas", 26, 100, 400, 22, Font, Text1);
            folder.SetBounds(28, 126, 400, 28); folder.ReadOnly = true; folder.BackColor = Panou; folder.ForeColor = Text1; folder.BorderStyle = BorderStyle.FixedSingle;
            Controls.Add(folder);
            cauta = Buton("Alege…", 438, 123, 94, 32, Panou); cauta.Click += (s, e) => Alege();

            Eticheta("Grafica", 26, 172, 400, 22, Font, Text1);
            niveluri = new[] { ("low", "Low – doar interfața"), ("medium", "Medium – lumini, umbre, reflexii"), ("ultra", "Ultra – experimental, pentru calculatoare puternice") }
                .Select((n, i) => new RadioButton { Tag = n.Item1, Text = n.Item2, Left = 28, Top = 196 + i * 27, Width = 500, Height = 26, Checked = i == 0 }).ToArray();
            Controls.AddRange(niveluri);

            stare.SetBounds(28, 288, 504, 84); stare.Multiline = true; stare.ReadOnly = true; stare.TabStop = false; stare.ScrollBars = ScrollBars.Vertical;
            stare.BorderStyle = BorderStyle.None; stare.BackColor = Fundal; stare.ForeColor = Text2; Controls.Add(stare);
            bara.SetBounds(28, 380, 504, 12); Controls.Add(bara);

            instaleaza = Buton("Instalează / Actualizează", 28, 404, 220, 44, Albastru); instaleaza.Click += async (s, e) => await Instaleaza();
            joaca = Buton("Joacă", 258, 404, 130, 44, Albastru); joaca.Click += async (s, e) => await Joaca();
            scoate = Buton("Dezinstalează", 398, 404, 134, 44, Panou); scoate.Click += async (s, e) => await Scoate();

            copiaza = Buton("Copiază mesajul și jurnalul", 28, 458, 504, 30, Panou); copiaza.Click += (s, e) => Copiaza();

            FormClosing += (s, e) => { if (lucreaza) { oprire.Cancel(); e.Cancel = true; Spune("Opresc în siguranță…"); } };
            var gasit = GasesteJocul();
            if (gasit != null) PuneFolder(gasit); else Spune("Nu am găsit jocul. Apasă „Alege…” și indică folderul cu gta_sa.exe.");
        }

        void Eticheta(string t, int x, int y, int l, int h, Font f, Color c) =>
            Controls.Add(new Label { Text = t, Left = x, Top = y, Width = l, Height = h, Font = f, ForeColor = c });

        Button Buton(string t, int x, int y, int l, int h, Color c)
        {
            var b = new Button { Text = t, Left = x, Top = y, Width = l, Height = h, BackColor = c, ForeColor = Text1, FlatStyle = FlatStyle.Flat };
            b.FlatAppearance.BorderColor = c == Albastru ? Galben : Color.FromArgb(70, 80, 97);
            Controls.Add(b);
            return b;
        }

        void Spune(string t) { stare.Text = t; Jurnal.Scrie(t); }

        void Copiaza()
        {
            try { Clipboard.SetText(stare.Text + "\r\n\r\n" + Jurnal.Final()); Text = "Urban România RP – copiat"; }
            catch (System.Runtime.InteropServices.ExternalException) { Spune("Nu pot copia acum. Jurnalul este în " + Jurnal.Cale); }
        }

        // Procesele pornite din folderul jocului. renderer.exe este al interfetei si poate ramane pornit dupa joc.
        List<Process> Pornite()
        {
            var gasite = new List<Process>();
            foreach (var p in Process.GetProcesses())
            {
                var n = p.ProcessName.ToLowerInvariant();
                if (n != "gta_sa" && n != "samp" && n != "renderer") { p.Dispose(); continue; }
                string? cale = null;
                try { cale = p.MainModule?.FileName; } catch (Exception e) when (e is System.ComponentModel.Win32Exception || e is InvalidOperationException) { }
                // Fara drept de citire: numele renderer.exe este prea comun ca sa il consideram al nostru
                if (cale != null ? cale.StartsWith(folder.Text + "\\", StringComparison.OrdinalIgnoreCase) : n != "renderer") gasite.Add(p);
                else p.Dispose();
            }
            return gasite;
        }

        bool InchideJocul()
        {
            var p = Pornite();
            if (p.Count == 0) return true;
            var nume = string.Join(", ", p.Select(x => x.ProcessName + ".exe").Distinct());
            if (MessageBox.Show(this, "Încă rulează: " + nume + ".\n\nLe închid ca să pot continua?", "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes)
            { Spune("Închide jocul și SA-MP, apoi încearcă din nou. Rulează: " + nume); return false; }
            foreach (var x in p.OrderBy(x => x.ProcessName == "renderer"))
                try { x.Kill(); x.WaitForExit(5000); } catch (Exception e) when (e is System.ComponentModel.Win32Exception || e is InvalidOperationException) { }
            var ramase = Pornite();
            if (ramase.Count == 0) return true;
            Spune("Nu pot închide " + ramase[0].ProcessName + ".exe. Repornește calculatorul și încearcă din nou.");
            return false;
        }

        static bool EsteJocul(string? d) => !string.IsNullOrEmpty(d) && File.Exists(Path.Combine(d!, "gta_sa.exe"));

        static string? GasesteJocul()
        {
            // SA-MP isi noteaza aici jocul folosit
            using (var k = Registry.CurrentUser.OpenSubKey(@"Software\SAMP"))
                if (k?.GetValue("gta_sa_exe") is string exe && File.Exists(exe)) return Path.GetDirectoryName(exe);
            var aici = AppDomain.CurrentDomain.BaseDirectory;
            return EsteJocul(aici) ? aici : null;
        }

        Nucleu Creeaza() => new Nucleu(folder.Text, s => json.Deserialize<Stare>(s), s => json.Serialize(s));

        void PuneFolder(string d)
        {
            folder.Text = Path.GetFullPath(d).TrimEnd('\\');
            try
            {
                var n = Creeaza().Stare.nivel;
                foreach (var r in niveluri) if ((string)r.Tag == n) r.Checked = true;
                Spune(n == "" ? "Gata de instalare." : "Instalat, nivel " + n + ". Apasă „Joacă” pentru verificare și pornire.");
            }
            catch (Exception e) { Spune("Nu pot citi starea instalării: " + e.Message); }
            VerificaSamp();
            if (!File.Exists(Path.Combine(folder.Text, "samp.exe"))) Spune("Aici nu este instalat SA-MP. Apasă „Instalează” și îl pun eu, cu instalatorul original.");
        }

        bool VerificaSamp()
        {
            try
            {
                var dll = Path.Combine(folder.Text, "samp.dll");
                if (!File.Exists(dll)) return true;     // lipsa SA-MP are mesajul ei
                var data = Nucleu.DataPe(dll);
                Jurnal.Scrie("samp.dll 0x" + data.ToString("X8") + (data == Nucleu.SampR3 ? " (0.3.7 R3)" : " (alta versiune)"));
                if (data == Nucleu.SampR3) return true;
                Spune("SA-MP din acest folder nu este 0.3.7 R3. Apasă „Instalează” ca să pun versiunea R3; altfel jocul se poate închide.");
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { Jurnal.Scrie(e.Message); }
            return false;
        }

        void Alege()
        {
            using (var d = new OpenFileDialog { Title = "Alege gta_sa.exe", Filter = "GTA San Andreas|gta_sa.exe" })
                if (d.ShowDialog(this) == DialogResult.OK) PuneFolder(Path.GetDirectoryName(d.FileName)!);
        }

        // Fiecare operatie trece pe aici: verificari, butoane blocate, erori pe intelesul jucatorului.
        async Task<bool> Executa(Func<Task> actiune)
        {
            if (lucreaza) return false;
            if (!EsteJocul(folder.Text)) { Spune("Alege întâi folderul în care se află gta_sa.exe."); return false; }
            if (!InchideJocul()) return false;
            lucreaza = true;
            foreach (var c in new Control[] { instaleaza, joaca, scoate, cauta }.Concat(niveluri)) c.Enabled = false;
            var ok = false;
            try { await actiune(); ok = true; }
            catch (UnauthorizedAccessException) { CereAdministrator(); }
            catch (OperationCanceledException) { Spune(oprire.IsCancellationRequested ? "Oprit." : "Conexiunea a durat prea mult. Încearcă din nou."); }
            catch (HttpRequestException) { Spune("Nu pot descărca. Verifică internetul și încearcă din nou."); }
            catch (EroareInstalare e) { Spune(e.Message); }
            catch (Exception e) { Spune("Eroare: " + e.Message); Jurnal.Scrie(e.ToString()); }
            lucreaza = false;
            foreach (var c in new Control[] { instaleaza, joaca, scoate, cauta }.Concat(niveluri)) c.Enabled = true;
            if (oprire.IsCancellationRequested) Close();
            return ok;
        }

        void CereAdministrator()
        {
            Spune("Windows nu permite scrierea în folderul jocului.");
            if (MessageBox.Show(this, "Folderul jocului este protejat. Repornesc programul ca administrator?", "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            try
            {
                // Pornim o copie care asteapta inchiderea acesteia
                Process.Start(new ProcessStartInfo("cmd.exe", "/c timeout /t 1 /nobreak >nul & start \"\" \"" + Application.ExecutablePath + "\"")
                    { Verb = "runas", UseShellExecute = true, WindowStyle = ProcessWindowStyle.Hidden });
                lucreaza = false;
                Application.Exit();
            }
            catch (System.ComponentModel.Win32Exception) { }
        }

        Task Actualizeaza()
        {
            var nivel = (string)niveluri.First(r => r.Checked).Tag;
            var progres = new Progress<Tuple<string, int>>(p => { Spune(p.Item1); bara.Value = p.Item2; });
            var nucleu = Creeaza();
            Jurnal.Scrie("Nivel " + nivel + " | folder " + folder.Text + " | alte moduri: " + string.Join(", ", nucleu.AlteModuri()));
            return Task.Run(async () =>
            {
                using (var r = await http.GetAsync(Nucleu.Sursa + "latest/download/manifest.json", oprire.Token))
                {
                    r.EnsureSuccessStatusCode();
                    var m = json.Deserialize<Manifest>(await r.Content.ReadAsStringAsync());
                    await nucleu.Actualizeaza(m, nivel, http, (t, n) => ((IProgress<Tuple<string, int>>)progres).Report(Tuple.Create(t, n)), oprire.Token);
                }
            });
        }

        // Licenta SA-MP nu permite redistribuirea, deci nu il punem in pachetele noastre: descarcam instalatorul
        // original dintr-o oglinda publica, il verificam si il pornim. Jucatorul vede si accepta licenta in el.
        const string SampUrl = "https://www.gta-multiplayer.cz/downloads/sa-mp-0.3.7-R3-1-install.exe";
        const string SampSha = "db7d16f07f10ce4fb039cbb72acfcd9cdb94d0ad72f17ac19c3fa8c75929c5b9";
        const long SampMarime = 15534010;

        bool ArePotrivitSamp() => File.Exists(Path.Combine(folder.Text, "samp.exe")) && File.Exists(Path.Combine(folder.Text, "samp.dll")) && VerificaSamp();

        async Task AsiguraSamp()
        {
            if (ArePotrivitSamp()) return;
            var exista = File.Exists(Path.Combine(folder.Text, "samp.dll"));
            var intrebare = (exista ? "SA-MP din acest folder are altă versiune. Serverul cere 0.3.7 R3, care o va înlocui pe cea veche."
                : "SA-MP nu este instalat în acest folder.")
                + "\n\nDescarc instalatorul original SA-MP 0.3.7 R3 (15 MB) și îl pornesc?\nCitește licența din el și lasă folderul deja completat.";
            if (MessageBox.Show(this, intrebare, "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return;

            var temp = Path.Combine(Path.GetTempPath(), "UrbanRomania-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(temp);
            try
            {
                var exe = Path.Combine(temp, "sa-mp-0.3.7-R3-1-install.exe");
                await Task.Run(() => Nucleu.DescarcaVerificat(SampUrl, SampSha, SampMarime, exe, http,
                    n => BeginInvoke((Action)(() => { bara.Value = (int)Math.Min(100, n * 100 / SampMarime); stare.Text = "Descarc SA-MP 0.3.7 R3…"; })), oprire.Token));
                Spune("Urmează pașii din instalatorul SA-MP.");
                try
                {
                    // /D= este optiunea NSIS pentru folder; trebuie sa fie ultima si fara ghilimele
                    using (var p = Process.Start(new ProcessStartInfo(exe, "/D=" + folder.Text) { UseShellExecute = true }))
                        if (p != null) await Task.Run(() => p.WaitForExit());
                }
                catch (System.ComponentModel.Win32Exception) { throw new EroareInstalare("Instalarea SA-MP a fost anulată."); }
            }
            finally
            {
                bara.Value = 0;
                try { Directory.Delete(temp, true); } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { }
            }
            if (!ArePotrivitSamp()) throw new EroareInstalare("SA-MP 0.3.7 R3 nu a ajuns în " + folder.Text + ". Apasă din nou „Instalează” și alege în instalator exact acest folder.");
            if (!InchideJocul()) throw new EroareInstalare("Închide SA-MP, apoi apasă din nou „Instalează”.");
        }

        // Un mod strain (sampvoice.asi, CLEO, alt HUD) este cauza cea mai simpla de exclus cand jocul se inchide.
        void IntreabaAlteModuri()
        {
            var n = Creeaza();
            // La prima instalare fisierele noastre puse de mana nu sunt inca in stare: le recunoastem dupa nume.
            var ale = new[] { "cef.asi", "skygfx.asi", "SilentPatchSA.asi", "SALodLights.asi", "III.VC.SA.LimitAdjuster.asi", "scripts/GTASA.WidescreenFix.asi" };
            var alte = n.AlteModuri().Where(c => !ale.Contains(c, StringComparer.OrdinalIgnoreCase)).ToList();
            if ((string)niveluri.First(x => x.Checked).Tag == "low") alte.AddRange(n.AlteModuri().Where(c => c != "cef.asi" && ale.Contains(c, StringComparer.OrdinalIgnoreCase)));
            if (alte.Count == 0) return;
            if (MessageBox.Show(this, "În folderul jocului sunt și alte moduri:\n\n" + string.Join("\n", alte.Take(12)) + (alte.Count > 12 ? "\n…" : "")
                + "\n\nPot face jocul să se închidă. Le dau deoparte?\nNu le șterg: „Dezinstalează” le pune la loc.", "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            n.DaDeoparte(alte);
            Jurnal.Scrie("Date deoparte: " + string.Join(", ", alte));
        }

        async Task PuneTotCurat() { await AsiguraSamp(); IntreabaAlteModuri(); await Actualizeaza(); }

        async Task PuneTot() { await AsiguraSamp(); await Actualizeaza(); }

        Task Instaleaza() => Executa(PuneTotCurat);

        async Task Joaca()
        {
            if (!await Executa(PuneTot) || IsDisposed) return;
            var samp = Path.Combine(folder.Text, "samp.exe");
            if (!VerificaSamp() && MessageBox.Show(this, "SA-MP nu este 0.3.7 R3, iar jocul se poate închide. Pornesc totuși?", "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            if (!File.Exists(samp)) { Spune("Nu găsesc samp.exe. Instalează SA-MP 0.3.7 R3 în folderul jocului."); return; }
            // samp.exe porneste jocul notat in registru, nu pe cel de langa el: altfel ar porni o copie fara pachetul nostru.
            try
            {
                var exe = Path.Combine(folder.Text, "gta_sa.exe");
                using (var k = Registry.CurrentUser.CreateSubKey(@"Software\SAMP"))
                {
                    var vechi = k.GetValue("gta_sa_exe") as string;
                    if (!exe.Equals(vechi, StringComparison.OrdinalIgnoreCase))
                    {
                        k.SetValue("gta_sa_exe", exe);
                        Jurnal.Scrie("SA-MP folosea alt joc: " + vechi + " -> " + exe);
                    }
                }
            }
            catch (Exception e) when (e is UnauthorizedAccessException || e is System.Security.SecurityException || e is IOException)
            { Spune("Nu pot seta folderul jocului pentru SA-MP: " + e.Message); return; }
            var pornit = DateTime.Now;
            Process.Start(new ProcessStartInfo(samp) { WorkingDirectory = folder.Text, UseShellExecute = true });
            Spune("Joc plăcut! Lasă fereastra deschisă: dacă jocul se închide singur, scriu aici cauza.");
            WindowState = FormWindowState.Minimized;
            joaca.Enabled = false;
            string? cauza = null;
            try { cauza = await Supraveghere.Urmareste(folder.Text, pornit, () => IsDisposed || lucreaza); }
            finally { if (!IsDisposed && !lucreaza) joaca.Enabled = true; }
            if (cauza == null || IsDisposed) return;
            WindowState = FormWindowState.Normal;
            Activate();
            Spune(cauza + "\r\nFă o poză la acest mesaj. Raportul complet este pe Desktop: UrbanRomania-raport.txt");
        }

        async Task Scoate()
        {
            if (MessageBox.Show(this, "Șterg pachetul Urban România și pun la loc fișierele tale?", "Urban România RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            if (await Executa(() => { var n = Creeaza(); return Task.Run(() => n.Dezinstaleaza()); })) { bara.Value = 0; Spune("Pachetul a fost dezinstalat."); }
        }
    }
}
