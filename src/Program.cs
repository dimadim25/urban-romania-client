#nullable enable
using System;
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

    class Fereastra : Form
    {
        static readonly Color Fundal = Color.FromArgb(14, 19, 28), Panou = Color.FromArgb(30, 38, 52), Text1 = Color.FromArgb(244, 247, 251),
            Text2 = Color.FromArgb(174, 185, 201), Albastru = Color.FromArgb(10, 58, 155), Galben = Color.FromArgb(252, 209, 22);
        readonly TextBox folder = new TextBox();
        readonly RadioButton[] niveluri;
        readonly Label stare = new Label();
        readonly ProgressBar bara = new ProgressBar();
        readonly Button instaleaza, joaca, scoate, cauta;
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
            ClientSize = new Size(560, 440);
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

            stare.SetBounds(26, 288, 508, 42); stare.ForeColor = Text2; Controls.Add(stare);
            bara.SetBounds(28, 334, 504, 12); Controls.Add(bara);

            instaleaza = Buton("Instalează / Actualizează", 28, 366, 220, 44, Albastru); instaleaza.Click += async (s, e) => await Instaleaza();
            joaca = Buton("Joacă", 258, 366, 130, 44, Albastru); joaca.Click += async (s, e) => await Joaca();
            scoate = Buton("Dezinstalează", 398, 366, 134, 44, Panou); scoate.Click += async (s, e) => await Scoate();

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

        void Spune(string t) => stare.Text = t;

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
            if (!File.Exists(Path.Combine(folder.Text, "samp.exe"))) Spune("Aici nu este instalat SA-MP. Instalează întâi SA-MP 0.3.7 R3.");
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
            if (Process.GetProcessesByName("gta_sa").Length > 0) { Spune("Închide jocul, apoi încearcă din nou."); return false; }
            lucreaza = true;
            foreach (var c in new Control[] { instaleaza, joaca, scoate, cauta }.Concat(niveluri)) c.Enabled = false;
            var ok = false;
            try { await actiune(); ok = true; }
            catch (UnauthorizedAccessException) { CereAdministrator(); }
            catch (OperationCanceledException) { Spune(oprire.IsCancellationRequested ? "Oprit." : "Conexiunea a durat prea mult. Încearcă din nou."); }
            catch (HttpRequestException) { Spune("Nu pot descărca. Verifică internetul și încearcă din nou."); }
            catch (Exception e) { Spune("Eroare: " + e.Message); }
            lucreaza = false;
            foreach (var c in new Control[] { instaleaza, joaca, scoate, cauta }.Concat(niveluri)) c.Enabled = true;
            if (oprire.IsCancellationRequested) Close();
            return ok;
        }

        void CereAdministrator()
        {
            Spune("Windows nu permite scrierea în folderul jocului.");
            if (MessageBox.Show(this, "Folderul jocului este protejat. Repornesc programul ca administrator?", Text, MessageBoxButtons.YesNo) != DialogResult.Yes) return;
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

        Task Instaleaza() => Executa(Actualizeaza);

        async Task Joaca()
        {
            if (!await Executa(Actualizeaza) || IsDisposed) return;
            var samp = Path.Combine(folder.Text, "samp.exe");
            if (!File.Exists(samp)) { Spune("Nu găsesc samp.exe. Instalează SA-MP 0.3.7 R3 în folderul jocului."); return; }
            Process.Start(new ProcessStartInfo(samp) { WorkingDirectory = folder.Text, UseShellExecute = true });
            Close();
        }

        async Task Scoate()
        {
            if (MessageBox.Show(this, "Șterg pachetul Urban România și pun la loc fișierele tale?", Text, MessageBoxButtons.YesNo) != DialogResult.Yes) return;
            if (await Executa(() => { var n = Creeaza(); return Task.Run(() => n.Dezinstaleaza()); })) { bara.Value = 0; Spune("Pachetul a fost dezinstalat."); }
        }
    }
}
