#!/usr/bin/env python3
"""Pregateste sursa SampVoice inainte de compilare: o corectie pentru MSVC si meniul in romana.
Folosire: pregateste.py <folderul sursei>"""
import pathlib, re, sys
R = pathlib.Path(sys.argv[1])
def schimba(cale, perechi):
    f = R / cale; t = f.read_bytes().decode()
    for a, b in perechi:
        if t.count(a) != 1: sys.exit(f"{cale}: text gasit de {t.count(a)} ori: {a}")
        t = t.replace(a, b)
    f.write_bytes(t.encode())

# MSVC 14.44 refuza conversia implicita unsigned int -> int intre acolade (C2398)
schimba("client/Network.cpp", [("BitStream bitStream { sizeof(BYTE) + sizeof(ControlPacket) + dataSize };",
                                "BitStream bitStream { static_cast<int>(sizeof(BYTE) + sizeof(ControlPacket) + dataSize) };")])
# Interfata noastra arata deja microfonul; semnul rotund negru al pluginului ar fi in plus
schimba("client/Plugin.cpp", [("    SpeakerList::Show();\n    MicroIcon::Show();", "    SpeakerList::Show();")])
RO = {
    "kTitleText": "Setari voce", "kTab1TitleText": "General", "kTab1Desc1TitleText": "Sunet",
    "kTab1Desc1EnableSoundText": "Aud vocile", "kTab1Desc1VolumeSoundText": "Volum",
    "kTab1Desc2TitleText": "Efecte", "kTab1Desc2BalancerText": "Volum egalizat", "kTab1Desc2FilterText": "Taie sunetele joase",
    "kTab1Desc3TitleText": "Semnul de deasupra jucatorilor", "kTab1Desc3SpeakerIconScaleText": "Marime",
    "kTab1Desc3SpeakerIconOffsetXText": "Stanga / dreapta", "kTab1Desc3SpeakerIconOffsetYText": "Sus / jos",
    "kTab1Desc4TitleText": "Resetare", "kTab1Desc4ConfigResetText": "Pune setarile de la inceput",
    "kTab2TitleText": "Microfon", "kTab2Desc1TitleText": "Aparat", "kTab2Desc1EnableMicroText": "Microfon pornit",
    "kTab2Desc1MicroVolumeText": "Volumul microfonului", "kTab2Desc1DeviceNameText": "Microfonul folosit",
    "kTab2Desc1CheckDeviceText": "Asculta-te", "kTab2Desc2TitleText": "Semnul microfonului",
    "kTab2Desc2MicroIconScaleText": "Marime", "kTab2Desc2MicroIconPositionXText": "Stanga / dreapta",
    "kTab2Desc2MicroIconPositionYText": "Sus / jos", "kTab2Desc2MicroIconMoveText": "Muta",
    "kTab2Desc3MicroNotFoundText": "Nu am gasit niciun microfon", "kTab3TitleText": "Blocati",
    "kTab3Desc1TitleText": "Cauta", "kTab3Desc1InputPlaceholderText": "ID-ul sau numele jucatorului...",
    "kTab3Desc2PlayerListText": "Jucatori online", "kTab3Desc3BlackListText": "Jucatori blocati",
}
f = R / "client/PluginMenu.h"; t = f.read_bytes().decode()
cap, engleza = t.split("#elif defined(SAMP_EN)"); engleza, coada = engleza.split("#endif", 1)
for k, v in RO.items():
    engleza, n = re.subn(rf'(\b{k}\s*= )"[^"]*"', lambda m: f'{m[1]}"{v}"', engleza)
    if n != 1: sys.exit(f"PluginMenu.h: {k} gasit de {n} ori")
if (n := engleza.count("static constexpr")) != len(RO): sys.exit(f"PluginMenu.h are {n} texte, am tradus {len(RO)}")
f.write_bytes((cap + "#elif defined(SAMP_EN)" + engleza + "#endif" + coada).encode())
print("sursa pregatita")
