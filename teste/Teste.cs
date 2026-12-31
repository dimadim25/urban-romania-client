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
Scrie("gta_sa.exe", "joc"); Scrie("dinput8.dll", "al jucatorului"); Scrie("scripts/alt.asi", "alt mod"); Scrie("bass.dll", "bass de la SA-MP");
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
Ok("trecere de la ultra 0.1.4", N().AlteModuri().SequenceEqual(new[] { "scripts/alt.asi" }) && File.Exists(P("skygfx.asi")) && N().Stare.pachete.Count == m.niveluri["medium"].Count);
await Act(m, "low");

var x = Clona(); x.pachete.Single(p => p.id == "medium").sha256 = new string('0', 64); await Refuza("hash gresit", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").fisiere[0].cale = "../afara.dll"; await Refuza("cale in afara jocului", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").fisiere[0].cale = "C:/Windows/a.dll"; await Refuza("cale absoluta", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").fisiere[0].cale = "GTA_SA.EXE"; await Refuza("gta_sa.exe protejat", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").url = "http://127.0.0.1:8898/medium.zip"; await Refuza("alta sursa", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").marime = 1000; await Refuza("prea mare", x);
x = Clona(); x.pachete.Single(p => p.id == "medium").fisiere[0].sha256 = new string('0', 64); await Refuza("fisier gresit in arhiva", x);
x = Clona(); x.format = 2; await Refuza("format nou", x);

// Vocea: in ambele niveluri, iar bass.dll al SA-MP se intoarce la dezinstalare (verificat de testul final)
Ok("ninsoarea este si la low", File.Exists(P("ninsoare.asi")));
Ok("vocea este si la low", File.Exists(P("sampvoice.asi")) && File.Exists(P("bass_fx.dll")) && File.Exists(P("d3dx9_43.dll").Replace("d3dx9", "D3DX9")));
await Act(m, "medium"); var iniMediu = File.ReadAllText(P("skygfx.ini")); await Act(m, "puternic");
Ok("mediu -> puternic", File.Exists(P("data/colorcycle.dat")) && File.Exists(P("skygfx.asi")) && File.ReadAllText(P("skygfx.ini")) != iniMediu && File.ReadAllText(P("skygfx.ini")).Contains("envMapSize=1024"));
await Act(m, "medium"); Ok("puternic -> mediu", !File.Exists(P("data/colorcycle.dat")) && File.ReadAllText(P("skygfx.ini")) == iniMediu); await Act(m, "low");
x = Clona(); x.pachete.RemoveAll(p => p.id == "voce"); x.niveluri["low"].Remove("voce"); await Act(x, "low"); Ok("fara voce", !File.Exists(P("sampvoice.asi")) && File.ReadAllText(P("bass.dll")) == "bass de la SA-MP");
var voceZip = await http.GetByteArrayAsync(U + "voce.zip"); x = Clona(); x.pachete.Single(p => p.id == "voce").url = U + "nu-exista.zip";
Nucleu.PachetInclus = id => id == "voce" ? voceZip : null; await Act(x, "low"); Ok("pachet inclus in launcherul de proba", File.Exists(P("sampvoice.asi"))); Nucleu.PachetInclus = _ => null;

Scrie("alt.asi", "x"); Ok("alte moduri gasite", string.Join(",", N().AlteModuri().Order()) == "alt.asi,scripts/alt.asi"); N().DaDeoparte(new() { "alt.asi", "scripts/alt.asi" });
Ok("moduri date deoparte", N().AlteModuri().Count == 0 && File.Exists(P("UrbanRomania/oprite/scripts/alt.asi"))); File.Delete(P("UrbanRomania/oprite/alt.asi"));
// Instalatorul SA-MP: descarcare reala, cu aceeasi suma ca in Fereastra.cs
var sursa = File.ReadAllText(args[0]);
string Const(string n) => System.Text.RegularExpressions.Regex.Match(sursa, n + " = \"?([^\";]+)").Groups[1].Value;
var samp = Path.GetTempFileName();
await Nucleu.DescarcaVerificat(Const("SampUrl"), Const("SampSha"), long.Parse(Const("SampMarime")), samp, http, _ => { }, default);
Ok("instalatorul SA-MP descarcat si verificat", true); File.Delete(samp);
N().Dezinstaleaza();
Ok("dezinstalare: folderul este exact ca la inceput", Poza() == initial && !Directory.Exists(P("cef")));
Directory.Delete(joc, true);

// ---- Copia separata a jocului
var rad = Directory.CreateTempSubdirectory("copie").FullName; var gta = Path.Combine(rad, "gta"); var copie = Path.Combine(rad, "joc");
void G(string c, byte[] b) { var f = Path.Combine(gta, c); Directory.CreateDirectory(Path.GetDirectoryName(f)!); File.WriteAllBytes(f, b); }
byte[] Exe(uint adresa, uint valoare)
{
    var b = new byte[0x400 + 0x460000]; void S32(int p, uint v) => BitConverter.GetBytes(v).CopyTo(b, p);
    S32(0x3C, 0x80); S32(0x80, 0x4550); b[0x86] = 1; b[0x94] = 0xE0; S32(0x80 + 24 + 28, 0x400000);
    var s = 0x80 + 24 + 0xE0; S32(s + 12, 0x1000); S32(s + 16, 0x460000); S32(s + 20, 0x400);
    S32((int)(adresa - 0x401000 + 0x400), valoare); return b;
}
foreach (var c in new[] { "data/gta.dat", "data/default.dat", "models/gta_int.img", "anim/ped.ifp", "text/american.gxt", "audio/SFX/GENRL", "vorbisFile.dll", "eax.dll" }) G(c, new byte[] { 1, 2, 3 });
G("models/gta3.img", new byte[3 << 20]); G("d3d9.dll", new byte[] { 9 }); G("cleo/a.cs", new byte[] { 9 }); G("modloader/x/y.dff", new byte[] { 9 }); G("data/hack.asi", new byte[] { 9 }); G("alt.asi", new byte[] { 9 }); G("samp.dll", new byte[] { 9 });
VersiuneGta V(uint a, uint v) { G("gta_sa.exe", Exe(a, v)); return CopieJoc.Versiune(Path.Combine(gta, "gta_sa.exe")); }
Ok("versiuni: 1.0 compact, hoodlum, EU", V(0x401000, 0x53EC8B55) == VersiuneGta.V10 && V(0x401000, 0x16197BE9) == VersiuneGta.V10 && V(0x8245BC, 0x94BF) == VersiuneGta.V10);
Ok("versiuni noi si necunoscute", V(0x858D51, 0x3539F633) == VersiuneGta.Noua && V(0x8252FC, 0x94BF) == VersiuneGta.Noua && V(0x500000, 1) == VersiuneGta.Necunoscuta && CopieJoc.Versiune(Path.Combine(gta, "data/gta.dat")) == VersiuneGta.Necunoscuta && CopieJoc.Versiune("nu-exista") == VersiuneGta.Lipsa);
V(0x82457C, 0x94BF); File.SetAttributes(Path.Combine(gta, "data/gta.dat"), FileAttributes.ReadOnly);
string Pg() => string.Join("\n", Directory.GetFiles(gta, "*", SearchOption.AllDirectories).Order().Select(f => f + Nucleu.Sha256(f) + File.GetLastWriteTimeUtc(f).Ticks)); var gtaInainte = Pg();
var stop = new CancellationTokenSource(); try { CopieJoc.Copiaza(gta, copie, (_, _) => stop.Cancel(), stop.Token); Ok("oprire", false); } catch (OperationCanceledException) { Ok("copiere oprita: nu trece drept gata", !CopieJoc.Gata(copie) && CopieJoc.EsteCopia(copie)); }
var pasi = new List<int>(); CopieJoc.Copiaza(gta, copie, (_, n) => pasi.Add(n), default);
Ok("reluata si gata", CopieJoc.Gata(copie) && pasi.Last() == 100 && new FileInfo(Path.Combine(copie, "models/gta3.img")).Length == 3 << 20 && File.Exists(Path.Combine(copie, "audio/SFX/GENRL")));
Ok("fara moduri in copie", !new[] { "d3d9.dll", "cleo", "modloader", "data/hack.asi", "alt.asi", "samp.dll" }.Any(c => Path.Exists(Path.Combine(copie, c))));
Ok("GTA-ul jucatorului neatins", Pg() == gtaInainte);
void RefuzaC(string n, Action a) { try { a(); Ok(n, false); } catch (EroareInstalare e) { Ok(n + " -> " + e.Message, true); } }
RefuzaC("copie in GTA", () => CopieJoc.Copiaza(gta, Path.Combine(gta, "joc"), (_, _) => { }, default));
Directory.CreateDirectory(Path.Combine(rad, "strain")); File.WriteAllText(Path.Combine(rad, "strain/x"), "x");
RefuzaC("folder strain", () => CopieJoc.Copiaza(gta, Path.Combine(rad, "strain"), (_, _) => { }, default));
RefuzaC("nu sterge alt folder", () => CopieJoc.Sterge(gta));
G("vorbisHooked.dll", new byte[] { 7 }); Ok("vorbisFile original", CopieJoc.Lista(gta).Single(f => f.La == "vorbisFile.dll").De.EndsWith("vorbisHooked.dll"));
CopieJoc.Sterge(copie); Ok("copia stearsa", !Directory.Exists(copie) && Pg().Length > gtaInainte.Length);
File.Delete(Path.Combine(gta, "models/gta3.img")); RefuzaC("GTA incomplet", () => CopieJoc.Copiaza(gta, copie, (_, _) => { }, default));
Ok("biblioteci Steam", CopieJoc.FoldereSteam("\"0\"\n{\n\t\"path\"\t\t\"D:\\\\SteamLibrary\"\n}").SequenceEqual(new[] { @"D:\SteamLibrary" }));
File.WriteAllText(Path.Combine(rad, "p.exe"), "vechi"); File.WriteAllText(Path.Combine(rad, "p.exe.nou"), "nou"); ProgramNou.Inlocuieste(Path.Combine(rad, "p.exe"), Path.Combine(rad, "p.exe.nou"));
Ok("launcherul se inlocuieste", File.ReadAllText(Path.Combine(rad, "p.exe")) == "nou" && ProgramNou.MaiNou("0.2.1", "0.2.0") && !ProgramNou.MaiNou("0.2.0", "0.2.0") && !ProgramNou.MaiNou("0.1.9", "0.2.0"));
Directory.Delete(rad, true);

// ---- Intrebarea catre server, cu un raspuns fals local
var fals = new System.Net.Sockets.UdpClient(new System.Net.IPEndPoint(System.Net.IPAddress.Loopback, 0)); var portFals = ((System.Net.IPEndPoint)fals.Client.LocalEndPoint!).Port;
_ = Task.Run(async () => { var q = await fals.ReceiveAsync(); var a = q.Buffer.Concat(new byte[] { 0, 7, 0, 50, 0, 0, 0, 0, 0 }).ToArray(); await fals.SendAsync(a, a.Length, q.RemoteEndPoint); });
var sv = await Server.Intreaba("127.0.0.1", portFals); Ok("jucatori online", sv.pornit && sv.online == 7 && sv.maxim == 50);
Ok("server oprit", !(await Server.Intreaba("127.0.0.1", 1)).pornit && !Server.Citeste(new byte[5]).pornit);
if (args.Length > 1) { var a = args[1].Split(':'); var v = await Server.Intreaba(a[0], int.Parse(a[1])); Ok($"serverul real: {v.online} din {v.maxim}", v.pornit); }

// ---- Texturile de sol: un joc fals cu gta3.img, un TXD cu drum, zid si o textura cu transparenta
{
    var jt = Directory.CreateTempSubdirectory("tex").FullName; Directory.CreateDirectory(Path.Combine(jt, "models"));
    var ex = Exe(0x5B8E68, 0x008A5A80); void E32(uint a, uint v) => BitConverter.GetBytes(v).CopyTo(ex, (int)(a - 0x401000 + 0x400));
    ex[0x5B8E64 - 0x401000 + 0x400] = 0xC7; ex[0x5B8E65 - 0x401000 + 0x400] = 0x05; E32(0x5B8E66, 0x008A5A80); E32(0x5B8E6A, 0x3200000);
    File.WriteAllBytes(Path.Combine(jt, "gta_sa.exe"), ex);
    byte[] Bucata(uint id, byte[] d) => BitConverter.GetBytes(id).Concat(BitConverter.GetBytes(d.Length)).Concat(BitConverter.GetBytes(0x1803FFFF)).Concat(d).ToArray();
    byte[] Tex(string nume, int l, int h, int niv, byte steag)
    {
        var a = new byte[88]; BitConverter.GetBytes(9).CopyTo(a, 0); BitConverter.GetBytes(0x1106).CopyTo(a, 4); System.Text.Encoding.ASCII.GetBytes(nume).CopyTo(a, 8);
        BitConverter.GetBytes(0x8200).CopyTo(a, 72); BitConverter.GetBytes(0x31545844).CopyTo(a, 76); BitConverter.GetBytes((ushort)l).CopyTo(a, 80); BitConverter.GetBytes((ushort)h).CopyTo(a, 82);
        a[84] = 16; a[85] = (byte)niv; a[86] = 4; a[87] = steag; IEnumerable<byte> d = a;
        for (var n = 0; n < niv; n++)
        {
            int nl = l >> n, nh = h >> n; var px = new float[nl * nh * 3];
            for (var i = 0; i < px.Length; i++) { int x = i / 3 % nl; px[i] = x > nl / 2 && x < nl / 2 + nl / 16 ? (i % 3 == 2 ? 60 : 190) : 90 + (x * 7 + i / 3 / nl * 13) % 20; }
            var z = Texturi.Codeaza(px, nl, nh); d = d.Concat(BitConverter.GetBytes(z.Length)).Concat(z);
        }
        return Bucata(0x15, Bucata(1, d.ToArray()).Concat(Bucata(3, new byte[0])).ToArray());
    }
    byte[] Dict(params byte[][] t) => Bucata(0x16, Bucata(1, new byte[] { (byte)t.Length, 0, 2, 0 }).Concat(t.SelectMany(x => x)).Concat(Bucata(3, new byte[0])).ToArray());
    var fisiereImg = new (string n, byte[] d)[] { ("drum.txd", Dict(Tex("Tar_1line256HV", 256, 256, 7, 8), Tex("brickwall", 128, 128, 6, 8), Tex("grassfence", 128, 128, 6, 8), Tex("roadalfa", 128, 128, 6, 9))),
        ("casa.dff", new byte[5000]), ("zid.txd", Dict(Tex("brick", 64, 64, 5, 8))), ("iarba.txd", Dict(Tex("Grass_128HV", 128, 64, 1, 8))), ("stricat.txd", BitConverter.GetBytes(0x16).Concat(new byte[] { 255, 255, 255, 127 }).Concat(new byte[100]).ToArray()) };
    var img = new MemoryStream(); img.Write(System.Text.Encoding.ASCII.GetBytes("VER2")); img.Write(BitConverter.GetBytes(fisiereImg.Length)); uint sec = 1;
    foreach (var (n, d) in fisiereImg) { var ss = (ushort)((d.Length + 2047) / 2048); img.Write(BitConverter.GetBytes(sec)); img.Write(BitConverter.GetBytes(ss)); img.Write(new byte[2]); var nm = new byte[24]; System.Text.Encoding.ASCII.GetBytes(n).CopyTo(nm, 0); img.Write(nm); sec += ss; }
    foreach (var (n, d) in fisiereImg) { img.SetLength((img.Length + 2047) / 2048 * 2048); img.Position = img.Length; img.Write(d); } img.SetLength((img.Length + 2047) / 2048 * 2048);
    var ci = Path.Combine(jt, "models/gta3.img"); File.WriteAllBytes(ci, img.ToArray()); string Ps() => Nucleu.Sha256(ci) + Nucleu.Sha256(Path.Combine(jt, "gta_sa.exe")); var ps0 = Ps();
    byte[] Iesire(int i) { var b = File.ReadAllBytes(ci); return b.AsSpan((int)BitConverter.ToUInt32(b, 8 + i * 32) * 2048, BitConverter.ToUInt16(b, 12 + i * 32) * 2048).ToArray(); }
    var cate = Texturi.Pune(jt, (_, _) => { }, default); var t0d = Iesire(0); int pt = 12 + 12 + 4;
    Ok("texturi de sol: " + cate, cate == 2 && Texturi.Puse(jt) && Texturi.Pune(jt, (_, _) => { }, default) == -1);
    Ok("drumul este 512, cu 8 marimi", BitConverter.ToUInt16(t0d, pt + 24 + 80) == 512 && t0d[pt + 24 + 85] == 8 && BitConverter.ToUInt32(t0d, pt + 24 + 88) == 512 * 512 / 2);
    // toate bucatile se citesc cap la cap, iar zidul a ramas identic
    var nr = 0; var zid = false; int q0 = 12, sf = 12 + (int)BitConverter.ToUInt32(t0d, 4);
    while (q0 < sf) { var mm = 12 + (int)BitConverter.ToUInt32(t0d, q0 + 4); if (BitConverter.ToUInt32(t0d, q0) == 0x15) { nr++; var o = q0 + 24 + 88; for (var k = t0d[q0 + 24 + 85]; k > 0; k--) o += 4 + (int)BitConverter.ToUInt32(t0d, o); if (o + 12 != q0 + mm) nr += 100; } if (t0d.AsSpan(q0, mm).SequenceEqual(Tex("brickwall", 128, 128, 6, 8))) zid = true; q0 += mm; }
    Ok("TXD-ul se citeste corect", nr == 4 && q0 == sf && zid);
    Ok("celelalte fisiere neatinse", Iesire(1).Take(5000).All(x => x == 0) && Iesire(2).AsSpan(0, fisiereImg[2].d.Length).SequenceEqual(fisiereImg[2].d));
    Ok("memoria jocului marita", BitConverter.ToUInt32(File.ReadAllBytes(Path.Combine(jt, "gta_sa.exe")), 0x5B8E6A - 0x401000 + 0x400) == 0x10000000);
    // masinile peste texturi: numai fisierul cerut se schimba, iar Scoate revine la starea cu texturi
    var cuTex = Ps(); Directory.CreateDirectory(Path.Combine(jt, "masini")); var dffNou = Enumerable.Range(0, 9000).Select(i => (byte)(i * 7)).ToArray(); File.WriteAllBytes(Path.Combine(jt, "masini/CASA.dff"), dffNou); File.WriteAllBytes(Path.Combine(jt, "masini/necunoscut.txd"), new byte[10]);
    Ok("masina pusa", Masini.Aplica(jt) == 1 && Masini.Aplica(jt) == -1 && Iesire(1).AsSpan(0, 9000).SequenceEqual(dffNou) && Iesire(1).Length == 10240 && Iesire(0).AsSpan().SequenceEqual(t0d) && Iesire(2).AsSpan(0, fisiereImg[2].d.Length).SequenceEqual(fisiereImg[2].d));
    dffNou[5] = 99; File.WriteAllBytes(Path.Combine(jt, "masini/CASA.dff"), dffNou); var lun = new FileInfo(ci).Length; Ok("masina actualizata, fara sa creasca fisierul", Masini.Aplica(jt) == 1 && Iesire(1)[5] == 99 && new FileInfo(ci).Length == lun);
    Masini.Scoate(jt); Ok("masini scoase, texturile raman", Ps() == cuTex); Directory.Delete(Path.Combine(jt, "masini"), true); Ok("fara masini nu schimba nimic", Masini.Aplica(jt) == 0 && Ps() == cuTex);
    // iarna
    Texturi.Scoate(jt); var mem0 = File.ReadAllBytes(Path.Combine(jt, "gta_sa.exe")); var zap = Texturi.Pune(jt, (_, _) => { }, default, false, true); var z0 = Iesire(0);
    Ok("zapada la grafica mica: " + zap, zap == 2 && Texturi.Puse(jt, false, true) && !Texturi.Puse(jt) && z0.Length == fisiereImg[0].d.Length / 2048 * 2048 + 2048 && BitConverter.ToUInt16(z0, pt + 24 + 80) == 256);
    Ok("zapada nu atinge memoria jocului", File.ReadAllBytes(Path.Combine(jt, "gta_sa.exe")).SequenceEqual(mem0));
    float Lum(byte[] b, int l, int h) { var c = Texturi.Decodeaza(b, pt + 24 + 92, l, h); return c.Average(); }
    Ok($"drumul este mai alb: {Lum(fisiereImg[0].d, 256, 256):0} -> {Lum(z0, 256, 256):0}", Lum(z0, 256, 256) > Lum(fisiereImg[0].d, 256, 256) + 15);
    Ok("din iarna in vara", Texturi.Pune(jt, (_, _) => { }, default) == 2 && Iesire(0).AsSpan().SequenceEqual(t0d));
    Ok("iarna la grafica puternica", Texturi.Pune(jt, (_, _) => { }, default, true, true) == 2 && BitConverter.ToUInt16(Iesire(0), pt + 24 + 80) == 512 && !Iesire(0).AsSpan().SequenceEqual(t0d));
    Ok("numele texturilor", Texturi.Alege("vegasroad1_256", true) == Texturi.Fel.Asfalt && Texturi.Alege("streetpave", true) == Texturi.Fel.Beton && Texturi.Alege("newtreeleaves128", true) == Texturi.Fel.Frunze && Texturi.Alege("infernus92", true) == Texturi.Fel.Nimic && Texturi.Alege("Grass_128HV", true) == Texturi.Fel.Iarba && Texturi.Alege("newtreeleaves128") == Texturi.Fel.Nimic && Texturi.Alege("ws_rooftarmac1", true) == Texturi.Fel.Acoperis);
    Ok("anotimpul", Texturi.Iarna(new DateTime(2026, 12, 1)) && Texturi.Iarna(new DateTime(2027, 2, 28)) && !Texturi.Iarna(new DateTime(2027, 3, 1)) && !Texturi.Iarna(new DateTime(2026, 11, 30)));
    foreach (var cod in new[] { 0x31545844, 0x33545844 })
    {
        var fr = Tex("bush_leaves", 64, 64, 3, 9); BitConverter.GetBytes(cod).CopyTo(fr, 24 + 76); int pb = cod == 0x31545844 ? 8 : 16;
        if (pb == 16) { var baza16 = fr.Take(24 + 88).Concat(new[] { 4096, 1024, 256 }.SelectMany(n => BitConverter.GetBytes(n).Concat(Enumerable.Range(0, n).Select(i => (byte)(i * 37))))).ToArray(); fr = Bucata(0x15, Bucata(1, baza16.Skip(24).ToArray()).Concat(Bucata(3, new byte[0])).ToArray()); }
        for (var i = 24 + 92; pb == 8 && i < 24 + 92 + 2048; i += 16) { (fr[i], fr[i + 2]) = (fr[i + 2], fr[i]); (fr[i + 1], fr[i + 3]) = (fr[i + 3], fr[i + 1]); fr[i + 4] = 0x1B; }      // jumatate din blocuri au transparenta
        var (fz, fn) = Texturi.Txd(Dict(fr), new(), false, true); var f0 = Dict(fr); var bun = fz != null && fn == 1 && fz.Length == f0.Length; int o0 = 28 + 24 + 92, blocuri = pb == 8 ? 256 : 256;
        for (var i = 0; bun && i < blocuri; i++)
        {
            int o = o0 + i * pb; bool Trans(byte[] b, int k) { int A = b[o] | b[o + 1] << 8, Z = b[o + 2] | b[o + 3] << 8; return A <= Z && (BitConverter.ToUInt32(b, o + 4) >> 2 * k & 3) == 3; }
            if (pb == 8) for (var k = 0; k < 16; k++) bun &= Trans(f0, k) == Trans(fz!, k); else bun &= f0.AsSpan(o, 8).SequenceEqual(fz.AsSpan(o, 8));
        }
        Ok("frunze cu zapada, contur neschimbat (" + pb + ")", bun && !fz!.SequenceEqual(f0));
    }
    Texturi.Scoate(jt); Ok("revenire exact la original", Ps() == ps0 && !Texturi.DeScos(jt));
    var opr = new CancellationTokenSource(); try { Texturi.Pune(jt, (_, p) => { if (p > 0) opr.Cancel(); else opr.Cancel(); }, opr.Token); Ok("oprire texturi", false); } catch (OperationCanceledException) { Ok("oprit la jumatate: totul ca la inceput", Ps() == ps0 && !Texturi.DeScos(jt)); }
    E32(0x5B8E6A, 0x1234); File.WriteAllBytes(Path.Combine(jt, "gta_sa.exe"), ex); var ps1 = Ps(); Ok("alt gta_sa.exe: nu atinge nimic", Texturi.Pune(jt, (_, _) => { }, default) == 0 && Ps() == ps1);
    Directory.Delete(jt, true);
}
Console.WriteLine(picate == 0 ? "TOATE TESTELE AU TRECUT" : picate + " picate");
return picate;
