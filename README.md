# Urban România RP – clientul

Programul instalează și actualizează interfața și grafica pentru serverul Urban România RP.

## Pentru jucători
Ai nevoie de Windows 10 sau 11, GTA San Andreas 1.0 US, cumpărat de tine. Dacă lipsește SA-MP 0.3.7 R3, programul descarcă și pornește instalatorul original.

1. Descarcă [UrbanRomania.exe](https://github.com/dimadim25/urban-romania-client/releases/latest/download/UrbanRomania.exe).
2. Alege nivelul grafic și apasă **Instalează**.
3. Data viitoare apasă **Joacă**: programul descarcă doar ce s-a schimbat, apoi deschide SA-MP.

Fișierele tale sunt copiate înainte să fie înlocuite. **Dezinstalează** le pune la loc.
Programul nu are semnătură digitală, deci Windows poate afișa un avertisment. Sumele SHA-256 sunt lângă fiecare versiune.

## Pentru dezvoltatori
- `componente.txt` – componentele oficiale, cu adresa și SHA-256
- `construieste.py` – produce arhivele și `manifest.json`
- `src/` – programul (C#, .NET Framework 4.8); `teste/` – testele instalării
- O versiune nouă se publică prin eticheta git `vX.Y.Z`

Nu conține fișiere din GTA sau SA-MP. Licența SA-MP nu permite redistribuirea, de aceea instalatorul lui se descarcă de la [gta-multiplayer.cz](https://www.gta-multiplayer.cz) și se verifică prin SHA-256. Licențele componentelor sunt în `licente/`; sursele GPL-3.0 ale modurilor incluse până la v0.1.4:
[WidescreenFixesPack](https://github.com/ThirteenAG/WidescreenFixesPack), [Project2DFX](https://github.com/ThirteenAG/III.VC.SA.IV.Project2DFX).
