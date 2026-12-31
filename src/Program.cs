#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;

namespace UrbanRomania
{
    static class Program
    {
        public static readonly string Date = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "UrbanRomania");
        public static readonly string Versiune = Assembly.GetExecutingAssembly().GetName().Version.ToString(3);

        [STAThread]
        static void Main()
        {
            using (var unic = new Mutex(true, "UrbanRomaniaLansator", out var primul))
            {
                // Dupa actualizare, programul vechi mai are nevoie de o clipa ca sa se inchida
                if (!primul) try { if (!unic.WaitOne(4000)) return; } catch (AbandonedMutexException) { }
                ServicePointManager.SecurityProtocol |= SecurityProtocolType.Tls12;
                AppDomain.CurrentDomain.AssemblyResolve += (s, e) =>
                {
                    // Bibliotecile WebView2 sunt in program, ca sa ramana un singur fisier de descarcat
                    var b = Resursa(new AssemblyName(e.Name).Name + ".dll");
                    return b == null ? null : Assembly.Load(b);
                };
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Porneste();
                try { unic.ReleaseMutex(); } catch (ApplicationException) { }
            }
        }

        public static byte[]? Resursa(string nume)
        {
            using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(nume))
            {
                if (s == null) return null;
                using (var m = new MemoryStream()) { s.CopyTo(m); return m.ToArray(); }
            }
        }

        [MethodImpl(MethodImplOptions.NoInlining)]
        static void Porneste()
        {
            try
            {
                Directory.CreateDirectory(Date);
                var vechi = Application.ExecutablePath + ".vechi";
                if (File.Exists(vechi)) File.Delete(vechi);
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { Jurnal.Scrie(e.Message); }
            if (!AreWebView() && !PuneWebView()) return;
            Application.Run(new Fereastra());
        }

        // Cheile din documentatia Microsoft (WebView2, "Detect if a WebView2 Runtime is already installed")
        static bool AreWebView()
        {
            const string id = @"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}";
            foreach (var (k, c) in new[] { (Registry.LocalMachine, @"SOFTWARE\WOW6432Node\" + id), (Registry.LocalMachine, @"SOFTWARE\" + id), (Registry.CurrentUser, @"Software\" + id) })
                using (var r = k.OpenSubKey(c)) if (r?.GetValue("pv") is string v && v != "" && v != "0.0.0.0") return true;
            return false;
        }

        static bool PuneWebView()
        {
            if (MessageBox.Show("Launcherul are nevoie de o componenta gratuita de la Microsoft (WebView2), care lipseste din acest Windows.\n\nO instalez acum?",
                "Urban Romania RP", MessageBoxButtons.YesNo) != DialogResult.Yes) return false;
            var exe = Path.Combine(Date, "MicrosoftEdgeWebview2Setup.exe");
            try
            {
                using (var w = new WebClient()) w.DownloadFile("https://go.microsoft.com/fwlink/p/?LinkId=2124703", exe);
                using (var p = Process.Start(new ProcessStartInfo(exe, "/silent /install") { UseShellExecute = true })) p?.WaitForExit();
                File.Delete(exe);
            }
            catch (Exception e) when (e is WebException || e is IOException || e is System.ComponentModel.Win32Exception || e is UnauthorizedAccessException) { Jurnal.Scrie(e.ToString()); }
            if (AreWebView()) return true;
            MessageBox.Show("Componenta Microsoft nu s-a instalat. Verifica internetul si porneste din nou launcherul.", "Urban Romania RP");
            return false;
        }
    }

    static class Jurnal
    {
        public static readonly string Cale = Path.Combine(Program.Date, "jurnal.txt");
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

    // Unde poate fi GTA San Andreas pe calculator
    static class Cautare
    {
        public static List<string> Locuri(string? ales)
        {
            var l = new List<string?> { ales };
            string? Reg(RegistryKey k, string cale, string nume) { try { using (var r = k.OpenSubKey(cale)) return r?.GetValue(nume) as string; } catch (Exception e) when (e is System.Security.SecurityException || e is IOException || e is UnauthorizedAccessException) { return null; } }
            string? Folder(string? exe) { try { return string.IsNullOrEmpty(exe) ? null : Path.GetDirectoryName(exe!.Trim('"')); } catch (ArgumentException) { return null; } }
            l.Add(Folder(Reg(Registry.CurrentUser, @"Software\SAMP", "gta_sa_exe")));
            foreach (var r in new[] { @"SOFTWARE\WOW6432Node\Rockstar Games\GTA San Andreas\Installation", @"SOFTWARE\Rockstar Games\GTA San Andreas\Installation" })
            { var v = Reg(Registry.LocalMachine, r, "ExePath"); l.Add(v); l.Add(Folder(v)); }
            var steam = Reg(Registry.CurrentUser, @"Software\Valve\Steam", "SteamPath");
            if (steam != null)
            {
                var biblioteci = new List<string> { steam };
                try { biblioteci.AddRange(CopieJoc.FoldereSteam(File.ReadAllText(Path.Combine(steam, "steamapps", "libraryfolders.vdf")))); } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { }
                l.AddRange(biblioteci.Select(b => Path.Combine(b, @"steamapps\common\Grand Theft Auto San Andreas")));
            }
            foreach (var r in new[] { @"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", @"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall" })
                try
                {
                    using (var k = Registry.LocalMachine.OpenSubKey(r))
                        foreach (var n in k?.GetSubKeyNames() ?? new string[0])
                            using (var a = k!.OpenSubKey(n))
                                if ((a?.GetValue("DisplayName") as string ?? "").IndexOf("San Andreas", StringComparison.OrdinalIgnoreCase) >= 0) l.Add(a!.GetValue("InstallLocation") as string);
                }
                catch (Exception e) when (e is System.Security.SecurityException || e is IOException || e is UnauthorizedAccessException) { }
            var nume = new[] { "GTA San Andreas", "Grand Theft Auto San Andreas", "GTA - San Andreas", "GTASA", "GTA SA", "Gta San Andreas SAMP" };
            var unde = new[] { "", "Games", "Jocuri", "Program Files (x86)", "Program Files", @"Program Files (x86)\Rockstar Games", @"Program Files\Rockstar Games", "Rockstar Games" };
            foreach (var d in DriveInfo.GetDrives().Where(d => d.DriveType == DriveType.Fixed && d.IsReady))
                l.AddRange(unde.SelectMany(u => nume.Select(n => Path.Combine(d.RootDirectory.FullName, u, n))));
            foreach (var s in new[] { Environment.SpecialFolder.DesktopDirectory, Environment.SpecialFolder.MyDocuments })
                l.AddRange(nume.Select(n => Path.Combine(Environment.GetFolderPath(s), n)));
            return l.Where(d => !string.IsNullOrWhiteSpace(d) && d!.IndexOfAny(Path.GetInvalidPathChars()) < 0).Select(d => d!.Trim('"').TrimEnd('\\', '/'))
                .Distinct(StringComparer.OrdinalIgnoreCase).Where(d => { try { return File.Exists(Path.Combine(d, "gta_sa.exe")) && !CopieJoc.EsteCopia(d); } catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException) { return false; } }).ToList();
        }

        // Intai o versiune 1.0 intreaga; daca nu este, macar stim ce sa ii spunem jucatorului
        public static string? Cel(string? ales)
        {
            var l = Locuri(ales);
            return l.FirstOrDefault(d => CopieJoc.Versiune(Path.Combine(d, "gta_sa.exe")) == VersiuneGta.V10 && CopieJoc.Lipsa(d).Count == 0) ?? l.FirstOrDefault();
        }
    }
}
