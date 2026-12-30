// Teste pentru Nucleu.cs cu pachetele reale din iesire/, servite local de un server HTTP.
using System.Text.Json;
using UrbanRomania;
const string U = "http://127.0.0.1:8899/";
var http = new HttpClient();
var m = JsonSerializer.Deserialize<Manifest>(await http.GetStringAsync(U + "manifest.json"))!;
Manifest Clona() => JsonSerializer.Deserialize<Manifest>(JsonSerializer.Serialize(m))!;
var joc = Directory.CreateTempSubdirectory("gta").FullName;
string P(string c) => Path.Combine(joc, c);
void Scrie(string c, string t) { Directory.CreateDirectory(Path.GetDirectoryName(P(c))!); File.WriteAllText(P(c), t); }
Scrie("gta_sa.exe", "joc"); Scrie("dinput8.dll", "al jucatorului"); Scrie("scripts/alt.asi", "alt mod");
string Poza() => string.Join("\n", Directory.GetFiles(joc, "*", SearchOption.AllDirectories).OrderBy(x => x, StringComparer.Ordinal).Select(f => f[joc.Length..] + " " + Nucleu.Sha256(f)));
var initial = Poza();
int picate = 0;
Nucleu N() => new(joc, s => JsonSerializer.Deserialize<Stare>(s)!, s => JsonSerializer.Serialize(s), U);
Task Act(Manifest x, string n) { return N().Actualizeaza(x, n, http, (_, _) => { }, default); }
void Ok(string nume, bool b) { Console.WriteLine((b ? "ok    " : "PICAT ") + nume); if (!b) picate++; }
async Task Refuza(string nume, Manifest x, string n = "medium") { var a = Poza(); try { await Act(x, n); Ok(nume, false); } catch (EroareInstalare e) { Ok(nume + " -> " + e.Message, Poza() == a); } }

await Act(m, "low");
Ok("low instalat", File.Exists(P("cef.asi")) && File.Exists(P("cef/libcef.dll")) && !File.Exists(P("skygfx.asi")));
Ok("originalul are copie", File.ReadAllText(P("UrbanRomania/copii/dinput8.dll")) == "al jucatorului");
var t0 = File.GetLastWriteTimeUtc(P("cef/libcef.dll"));
await Act(m, "ultra");
Ok("medium instalat, interfata neatinsa", File.Exists(P("skygfx.asi")) && File.Exists(P("SilentPatchSA.asi")) && !File.Exists(P("SALodLights.asi")) && File.Exists(P("neo/neo.txd")) && File.GetLastWriteTimeUtc(P("cef/libcef.dll")) == t0);
File.WriteAllText(P("cef.asi"), "stricat"); await Act(m, "ultra");
Ok("fisier stricat reparat", new FileInfo(P("cef.asi")).Length > 1000 && File.ReadAllText(P("UrbanRomania/copii/dinput8.dll")) == "al jucatorului");
Scrie("skygfx.ini", "setarea mea"); await Act(m, "ultra");
Ok("ini-ul jucatorului ramane", File.ReadAllText(P("skygfx.ini")) == "setarea mea");
await Act(m, "low");
Ok("inapoi la low", !File.Exists(P("skygfx.asi")) && !Directory.Exists(P("neo")) && File.Exists(P("scripts/alt.asi")));

// Un proces tine deschis un fisier al interfetei, ca in primul raport de pe Windows
var inainte = Poza();
using (File.Open(P("cef/chrome_100_percent.pak"), FileMode.Open, FileAccess.Read, FileShare.Read))
{
    File.WriteAllText(P("cef.asi"), "stricat"); inainte = Poza();
    try { await Act(m, "medium"); Ok("fisier blocat refuzat", false); }
    catch (EroareInstalare e) { Ok("fisier blocat -> " + e.Message, Poza() == inainte); }
}
// Eroare la jumatatea copierii: un folder sta in locul unui fisier
Directory.CreateDirectory(P("skygfx.asi")); 
try { await Act(m, "ultra"); Ok("revenire", false); }
catch (Exception e) { Ok("revenire dupa eroare la jumatate (" + e.GetType().Name + ")", Poza() == inainte); }
Directory.Delete(P("skygfx.asi")); await Act(m, "low");
Ok("dupa revenire instalarea merge", new FileInfo(P("cef.asi")).Length > 1000);

// Cine avea nivelul Ultra din 0.1.4 scapa la actualizare de modurile care blocau jocul
await Act(m, "medium");
var st = JsonSerializer.Deserialize<Stare>(File.ReadAllText(P("UrbanRomania/stare.json")))!;
st.nivel = "ultra"; st.pachete["ultra"] = "vechi"; st.pachete["medium"] = "vechi";
foreach (var (c, p) in new[] { ("SALodLights.asi", "ultra"), ("III.VC.SA.LimitAdjuster.asi", "ultra"), ("scripts/GTASA.WidescreenFix.asi", "medium") })
{ Scrie(c, "mod"); st.fisiere.Add(new FisierInstalat { cale = c, sha256 = Nucleu.Sha256(P(c)), pachet = p }); }
File.Delete(P("SALodLights.asi"));   // mutat de mana de jucator
File.WriteAllText(P("UrbanRomania/stare.json"), JsonSerializer.Serialize(st)); await Act(m, "medium");
Ok("trecere de la ultra 0.1.4", N().AlteModuri().SequenceEqual(new[] { "scripts/alt.asi" }) && File.Exists(P("skygfx.asi")) && N().Stare.pachete.Count == 2);
await Act(m, "low");

var x = Clona(); x.pachete[1].sha256 = new string('0', 64); await Refuza("hash gresit", x);
x = Clona(); x.pachete[1].fisiere[0].cale = "../afara.dll"; await Refuza("cale in afara jocului", x);
x = Clona(); x.pachete[1].fisiere[0].cale = "C:/Windows/a.dll"; await Refuza("cale absoluta", x);
x = Clona(); x.pachete[1].fisiere[0].cale = "GTA_SA.EXE"; await Refuza("gta_sa.exe protejat", x);
x = Clona(); x.pachete[1].url = "http://127.0.0.1:8898/medium.zip"; await Refuza("alta sursa", x);
x = Clona(); x.pachete[1].marime = 1000; await Refuza("prea mare", x);
x = Clona(); x.pachete[1].fisiere[0].sha256 = new string('0', 64); await Refuza("fisier gresit in arhiva", x);
x = Clona(); x.format = 2; await Refuza("format nou", x);

Scrie("alt.asi", "x"); Ok("alte moduri gasite", string.Join(",", N().AlteModuri().Order()) == "alt.asi,scripts/alt.asi"); N().DaDeoparte(new() { "alt.asi", "scripts/alt.asi" });
Ok("moduri date deoparte", N().AlteModuri().Count == 0 && File.Exists(P("UrbanRomania/oprite/scripts/alt.asi"))); File.Delete(P("UrbanRomania/oprite/alt.asi"));
// Instalatorul SA-MP: descarcare reala, cu aceeasi suma ca in Program.cs
var sursa = File.ReadAllText(args[0]);
string Const(string n) => System.Text.RegularExpressions.Regex.Match(sursa, n + " = \"?([^\";]+)").Groups[1].Value;
var samp = Path.GetTempFileName();
await Nucleu.DescarcaVerificat(Const("SampUrl"), Const("SampSha"), long.Parse(Const("SampMarime")), samp, http, _ => { }, default);
Ok("instalatorul SA-MP descarcat si verificat", true); File.Delete(samp);
N().Dezinstaleaza();
Ok("dezinstalare: folderul este exact ca la inceput", Poza() == initial && !Directory.Exists(P("cef")));
Directory.Delete(joc, true);
Console.WriteLine(picate == 0 ? "TOATE TESTELE AU TRECUT" : picate + " picate");
return picate;
