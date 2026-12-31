// Dupa "Joaca", urmareste jocul si, daca se inchide repede sau cu eroare, scrie un raport pe Desktop.
// Raportul ramane pe calculator; nu este trimis nicaieri.
#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace UrbanRomania
{
    static class Supraveghere
    {
        public static readonly string Raport = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "UrbanRomania-raport.txt");

        // null = jocul s-a inchis normal; altfel un rezumat scurt, usor de fotografiat
        public static async Task<string?> Urmareste(string joc, DateTime pornit, Func<bool> anulat)
        {
            Process? p = null;
            while (p == null && !anulat())
            {
                if ((DateTime.Now - pornit).TotalSeconds > 90) return "Jocul nu a pornit in 90 de secunde. Incearca din nou.";
                await Task.Delay(500);
                p = Process.GetProcessesByName("gta_sa").FirstOrDefault();
            }
            if (p == null) return null;
            var start = DateTime.Now;
            int? cod = null;
            using (p)
            {
                try { var _ = p.Handle; } catch (Exception e) when (e is System.ComponentModel.Win32Exception || e is InvalidOperationException) { }
                while (!anulat())
                {
                    try { if (p.HasExited) break; } catch (System.ComponentModel.Win32Exception) { if (!Process.GetProcessesByName("gta_sa").Any()) break; }
                    await Task.Delay(1000);
                }
                if (anulat()) return null;
                try { cod = p.ExitCode; } catch (Exception e) when (e is InvalidOperationException || e is System.ComponentModel.Win32Exception) { }
            }
            var durata = (int)(DateTime.Now - start).TotalSeconds;
            var eveniment = await Task.Run(() => EroareWindows(pornit));
            if (eveniment == null && durata > 90 && (cod == null || cod >= 0)) return null;

            var scurt = "Jocul s-a închis după " + durata + " secunde."
                + (cod != null ? " Cod: 0x" + cod.Value.ToString("X8") + "." : "")
                + (eveniment != null ? " Modul: " + eveniment.Value.modul + " +" + eveniment.Value.adresa + "." : "");
            await Task.Run(() => ScrieRaport(joc, scurt, eveniment?.text ?? "", pornit));
            return scurt;
        }

        static (string modul, string adresa, string text)? EroareWindows(DateTime dupa)
        {
            System.Threading.Thread.Sleep(3000);    // Windows scrie evenimentul cu mica intarziere
            try
            {
                using (var j = new EventLog("Application"))
                    for (var i = j.Entries.Count - 1; i >= 0; i--)
                    {
                        var e = j.Entries[i];
                        if (e.TimeGenerated < dupa) break;
                        var r = e.ReplacementStrings;
                        // Application Error: 0 aplicatie, 3 modul, 6 cod exceptie, 7 adresa
                        if (e.Source == "Application Error" && r.Length > 7 && r[0].StartsWith("gta_sa", StringComparison.OrdinalIgnoreCase))
                            return (r[3], "0x" + r[7].TrimStart('0'), e.Message);
                    }
            }
            catch (Exception e) when (e is InvalidOperationException || e is System.Security.SecurityException || e is System.ComponentModel.Win32Exception || e is ArgumentException) { }
            return null;
        }

        static IEnumerable<string> Coada(string f, int n)
        {
            var l = new List<string>();
            try
            {
                using (var s = new StreamReader(new FileStream(f, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)))
                {
                    string? r;
                    while ((r = s.ReadLine()) != null) { l.Add(r); if (l.Count > n) l.RemoveAt(0); }
                }
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { l.Add("(nu se poate citi)"); }
            return l;
        }

        static void ScrieRaport(string joc, string scurt, string windows, DateTime dupa)
        {
            var b = new StringBuilder("URBAN ROMANIA - RAPORT " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + "\r\n" + scurt + "\r\n\r\n== Windows\r\n" + windows + "\r\n");
            b.AppendLine("== Fisiere in folderul jocului");
            foreach (var f in new DirectoryInfo(joc).GetFiles().Where(f => new[] { ".asi", ".dll", ".exe" }.Contains(f.Extension.ToLowerInvariant())))
                b.AppendLine(f.Name + " " + f.Length + " " + f.LastWriteTime.ToString("yyyy-MM-dd"));
            var doc = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "GTA San Andreas User Files");
            foreach (var f in new[] { Path.Combine(doc, "cef", "client.log"), Path.Combine(doc, "cef", "debug.log"), Path.Combine(joc, "svlog.txt"), Path.Combine(joc, "ninsoare.log"), Path.Combine(joc, "modloader", "modloader.log") })
            {
                if (!File.Exists(f)) { b.AppendLine("== " + Path.GetFileName(f) + ": lipseste"); continue; }
                b.AppendLine("== " + Path.GetFileName(f) + (File.GetLastWriteTime(f) < dupa ? " (VECHI, nescris la aceasta pornire)" : ""));
                foreach (var r in Coada(f, 60)) b.AppendLine(r);
            }
            b.AppendLine("== Jurnalul programului").AppendLine(Jurnal.Final());
            var profil = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            var text = profil.Length > 3 ? b.ToString().Replace(profil, "%USERPROFILE%") : b.ToString();
            try { File.WriteAllText(Raport, text, Encoding.UTF8); }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { Jurnal.Scrie("Raport nescris: " + e.Message); }
        }
    }
}
