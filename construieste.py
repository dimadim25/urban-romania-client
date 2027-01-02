#!/usr/bin/env python3
"""Descarca componentele oficiale, verifica SHA-256 si produce arhivele + manifest.json.
Folosire: construieste.py <eticheta> [prefix_url]"""
import hashlib, json, pathlib, re, shutil, sys, urllib.request, zipfile

R = pathlib.Path(__file__).resolve().parent
D, O = R / "descarcari", R / "iesire"
eticheta = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else f"https://github.com/dimadim25/urban-romania-client/releases/download/{eticheta}/"
sha = lambda b: hashlib.sha256(b).hexdigest()

D.mkdir(exist_ok=True); shutil.rmtree(O, ignore_errors=True); O.mkdir()
arhive = {}
for linie in (R / "componente.txt").read_text().splitlines():
    if not linie or linie.startswith("#"): continue
    suma, nume, url = linie.split()
    f = D / nume
    if not f.exists():
        with urllib.request.urlopen(url, timeout=120) as r, open(f, "wb") as w: shutil.copyfileobj(r, w)
    with open(f, "rb") as h: gasit = hashlib.file_digest(h, "sha256").hexdigest()
    if gasit != suma: sys.exit(f"HASH GRESIT: {nume} {gasit}")
    arhive[nume] = zipfile.ZipFile(f) if nume.endswith(".zip") else f.read_bytes()

def din(zipnume, filtru=lambda n: True, taie=""):
    for i in arhive[zipnume].infolist():
        if not i.is_dir() and filtru(i.filename): yield i.filename[len(taie):], arhive[zipnume].read(i)

S = "SkyGfx_SA_4.2b/"
lic = lambda *n: ((f"UrbanRomania-licente/{x}.txt", (R / "licente" / f"{x}.txt").read_bytes()) for x in n)
pachete = {
    "interfata": [*din("cef.zip", lambda n: not n.endswith(".lib") and not (n == "cef/client.dll" and "client.dll" in arhive)),
                  *([("cef/client.dll", arhive["client.dll"])] if "client.dll" in arhive else []),   # reparat, vezi cef-client.yml
                  *din("ual.zip", lambda n: n == "dinput8.dll"),
                  *lic("omp-cef", "cef", "ultimate-asi-loader")],
    "medium": [*din("sp.zip", lambda n: n.startswith("SilentPatchSA.")), *din("skygfx.zip", lambda n: n == S + "skygfx.asi" or n.startswith(S + "neo/"), S),
               ("skygfx.ini", (R / "pachete/medium/skygfx.ini").read_bytes()),
               *lic("silentpatch", "skygfx", "gpl-3")],
}
def repara(asi):
    """SkyGFX 4.2b, ColourFilter_Mobile: 1/sqrt(r*r+g*g+b*b) da ecran negru cand ciclul zilei are culoarea 0.
    divss xmm4,xmm0 -> xorps xmm4,xmm4; nop. Autorul permite modificarea: github.com/aap/skygfx/issues/44"""
    vechi = bytes.fromhex("f30f5ee0" "f30f1015dc6e0310" "660f6ecb"); nou = bytes.fromhex("0f57e490" "f30f1015dc6e0310" "660f6ecb")
    if asi.count(vechi) != 1: sys.exit("skygfx.asi nu este versiunea cunoscuta")
    return asi.replace(vechi, nou)

# Filtrul Mobile (culorile noastre) este oprit: ecran negru in joc la 0.2.5 si, cu tot cu repara(), la 0.2.7. Cauza nu este gasita.
# Puternic: aceleasi moduri ca la mediu, alte setari si culorile noastre
pachete["puternic"] = [(n, c) for n, c in pachete["medium"] if n != "skygfx.ini"] + [
    ("skygfx.ini", (R / "pachete/puternic/skygfx.ini").read_bytes()), ("data/colorcycle.dat", (R / "pachete/puternic/colorcycle.dat").read_bytes())]
pachete["masini"] = [*((f"masini/{f.name}", f.read_bytes()) for f in sorted((R / "pachete/masini").iterdir())), *lic("masini")]
# Personajele noi stau tot in folderul "masini" al jocului: de acolo launcherul pune orice model in gta3.img, dupa nume
pachete["haine"] = [*((f"masini/{f.name}", f.read_bytes()) for f in sorted((R / "pachete/haine").iterdir())), *lic("haine")]
# Vocea: in toate nivelurile, separat de interfata ca sa nu se descarce din nou cele 180 MB
baza = ["interfata", "masini", "haine"]
if "sampvoice.asi" in arhive:
    X = "build/native/release/bin/x86/"
    pachete["voce"] = [*((n, arhive[n]) for n in ("sampvoice.asi", "bass.dll", "bass_fx.dll")),
                       *din("d3dx.zip", lambda n: n in (X + "D3DX9_43.dll", X + "D3DCompiler_43.dll"), X), *lic("sampvoice", "bass", "microsoft-d3dx")]
    baza.append("voce")
# Ninsoarea noastra (folderul ninsoare), compilata si probata de ninsoare.yml
if "ninsoare.asi" in arhive:
    pachete["vreme"] = [("ninsoare.asi", arhive["ninsoare.asi"])]
    baza.append("vreme")
manifest = {"format": 1, "versiune": eticheta, "pachete": [],
            # "ultra" ramane numai pentru programele pana la 0.1.4: WidescreenFix, SALodLights si LimitAdjuster inchideau sau blocau jocul
            "niveluri": {"low": baza, "medium": [*baza, "medium"], "puternic": [*baza, "puternic"], "ultra": [*baza, "medium"]}}
for id_, fisiere in pachete.items():
    z = O / f"{id_}.zip"
    vazute = {c.lower() for alt, l in pachete.items() if alt != id_ and any({id_, alt} <= set(n) for n in manifest["niveluri"].values()) for c, _ in l}
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as a:
        for cale, continut in sorted(fisiere):
            if cale.lower() in vazute: sys.exit(f"DUBLURA: {cale}")
            vazute.add(cale.lower())
            # data fixa: aceleasi fisiere => aceeasi arhiva => fara descarcari inutile
            i = zipfile.ZipInfo(cale, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED
            a.writestr(i, continut)
    b = z.read_bytes()
    manifest["pachete"].append({"id": id_, "url": prefix + z.name, "sha256": sha(b), "marime": len(b),
                                "fisiere": [{"cale": c, "sha256": sha(d)} for c, d in sorted(fisiere)]})
    print(f"{id_}: {len(fisiere)} fisiere, {len(b) / 1e6:.1f} MB")
# Launcherul din urban-romania-launcher (de la 0.12.0) ia de aici adresa serverului; cel vechi o are inclusa
if (R / "server.txt").exists(): manifest["server"] = (R / "server.txt").read_text().strip()
manifest["noutati"] = json.loads((R / "noutati.json").read_text())
# Launcherul insusi, compilat inainte: astfel se actualizeaza singur
exe = R / "exe/UrbanRomania.exe"
if exe.exists():
    b = exe.read_bytes(); shutil.copy(exe, O)
    versiune = re.search(r"<Version>([\d.]+)</Version>", (R / "src/UrbanRomania.csproj").read_text())[1]
    manifest["program"] = {"versiune": versiune, "url": prefix + exe.name, "sha256": sha(b), "marime": len(b)}
(O / "manifest.json").write_text(json.dumps(manifest, indent=1))
