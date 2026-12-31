# Urban România RP – clientul

Programul instalează și actualizează interfața și grafica pentru serverul Urban România RP.

## Pentru jucători
Ai nevoie de Windows 10 sau 11 și de GTA San Andreas 1.0, cumpărat de tine.

1. Descarcă [UrbanRomania.exe](https://github.com/dimadim25/urban-romania-client/releases/latest/download/UrbanRomania.exe).
2. Apasă **INSTALEAZA**. Programul găsește singur GTA-ul, face o copie separată și pune în ea SA-MP 0.3.7 R3 și pachetul serverului.
3. Scrie numele (Prenume_Nume) și apasă **JOACA**. Intri direct pe server, iar actualizările se fac singure.

GTA-ul tău original rămâne neatins.
La grafica puternică, launcherul detaliază texturile de sol în copie și mărește memoria de texturi din `gta_sa.exe` al copiei de la 50 la 256 MB. Alt nivel grafic le pune la loc.
Programul nu are semnătură digitală, deci Windows poate afișa un avertisment. Sumele SHA-256 sunt lângă fiecare versiune.

## Pentru dezvoltatori
- `componente.txt` – componentele oficiale, cu adresa și SHA-256
- `construieste.py` – produce arhivele și `manifest.json`
- `noutati.json` – știrile din launcher
- `server.txt` – adresa serverului (`gazda:port`), în afara git-ului; la publicare vine din secretul `SERVER`
- `voce/` – sursa vocii se pregateste aici; `voce-client.yml` o compileaza la eticheta `voce-*`
- `src/` – programul (C#, .NET Framework 4.8, fereastra în `src/pagina/`); `teste/` – testele instalării
- O versiune nouă se publică prin eticheta git `vX.Y.Z`

La grafica puternică, `skygfx.asi` are 4 octeți modificați față de original (vezi `repara` din `construieste.py`), cu acordul autorului ([aap/skygfx#44](https://github.com/aap/skygfx/issues/44)).

Nu conține fișiere din GTA sau SA-MP. Licența SA-MP nu permite redistribuirea, de aceea instalatorul lui se descarcă de la [gta-multiplayer.cz](https://www.gta-multiplayer.cz) și se verifică prin SHA-256. Licențele componentelor sunt în `licente/`; sursele GPL-3.0 ale modurilor incluse până la v0.1.4:
[WidescreenFixesPack](https://github.com/ThirteenAG/WidescreenFixesPack), [Project2DFX](https://github.com/ThirteenAG/III.VC.SA.IV.Project2DFX).
