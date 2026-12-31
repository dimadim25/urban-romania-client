// Deseneaza texturile masinii de politie: node texturi.js <chrome> <folder iesire>   (desen propriu)
const { chromium } = require(process.cwd() + '/node_modules/playwright-core'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[2] }), p = await b.newPage(), out = process.argv[3];
  const font = fs.readFileSync(__dirname + '/../../src/pagina/Roboto.ttf').toString('base64');
  const R = await p.evaluate(async font => {
    const f = new FontFace('U', `url(data:font/ttf;base64,${font})`, { weight: '100 900', stretch: '75% 100%' }); await f.load(); document.fonts.add(f);
    const T = {}, ALB = '#e9ecee', ALBASTRU = '#123f9e', GALBEN = '#d3e51a';
    const c = (n, l, h) => { const k = document.createElement('canvas'); k.width = l; k.height = h; T[n] = k; return k.getContext('2d'); };
    const g = c('politie', 2048, 1024); g.fillStyle = ALB; g.fillRect(0, 0, 2048, 1024);
    const PX = 2048 / 6, PZ = 307.2 / 1.03;
    // o latura: s = metri de la mijlocul fetei; dr = latura din dreapta (fata este in dreapta imaginii)
    const latura = dr => {
      const y0 = dr ? 0 : 307.2, X = s => dr ? 2048 - s * PX : s * PX, Y = z => y0 + (1.13 - z) * PZ;
      const poli = (P, cul) => { g.fillStyle = cul; g.beginPath(); P.forEach(([s, z], i) => i ? g.lineTo(X(s), Y(z)) : g.moveTo(X(s), Y(z))); g.closePath(); g.fill(); };
      g.save(); g.beginPath(); g.rect(0, y0, 2048, 307.2); g.clip();
      // dunga galbena de sub geamuri, din aripa pana in spate, mai groasa spre spate
      poli([[1.62, .885], [2.2, .905], [4.2, .935], [5.02, .955], [5.02, 1.0], [4.2, .99], [2.2, .945], [1.62, .905]], GALBEN);
      // panoul albastru de pe usi, cu capat inclinat, si margini in patrate
      const s0 = 2.12, s1 = 4.56, j = .40, t = .80; poli([[s0 + .05, j], [s1 + .12, j], [s1, t], [s0, t]], ALBASTRU);
      for (let i = 0; i < 80; i++) { const s = s0 + .02 + i * .062; if (s + .03 > s1 - .01) break; for (const z of [j + .012, t - .034]) poli([[s, z], [s + .031, z], [s + .031, z + .022], [s, z + .022]], ALB); }
      // spre spate panoul se termina in patrate
      for (let i = 0; i < 4; i++) for (let k = 0; k < 6; k++) if ((i + k) % 2) poli([[s1 - .22 + i * .07, j + .05 + k * .052], [s1 - .15 + i * .07, j + .05 + k * .052], [s1 - .15 + i * .07, j + .102 + k * .052], [s1 - .22 + i * .07, j + .102 + k * .052]], ALB);
      // pragul
      poli([[2.0, .19], [4.0, .19], [3.95, .30], [2.03, .30]], GALBEN);
      // cercuri galbene la roti
      for (const a of [1.515, 4.165]) { g.strokeStyle = GALBEN; g.lineWidth = .07 * PX; g.beginPath(); g.ellipse(X(a), Y(.325), .432 * PX, .432 * PZ, 0, Math.PI * 1.08, Math.PI * 1.92); g.stroke(); }
      // colturile barelor
      poli([[.62, .44], [1.05, .46], [1.05, .60], [.80, .62], [.62, .60]], ALBASTRU); poli([[.60, .60], [1.05, .60], [1.05, .635], [.60, .635]], GALBEN); poli([[0, .555], [.12, .56], [.12, .60], [0, .60]], GALBEN);
      poli([[4.70, .42], [5.35, .42], [5.30, .60], [4.70, .60]], ALBASTRU); poli([[4.70, .60], [5.812, .60], [5.812, .640], [4.70, .640]], GALBEN);
      poli([[5.26, .67], [5.812, .67], [5.812, .74], [5.26, .74]], ALBASTRU);
      // scrisul
      g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${.27 * PZ}px U`; g.letterSpacing = '10px'; g.fillText('POLITIA', X(3.20), Y(.60) + 4); g.letterSpacing = '0px';
      g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.arc(X(2.36), Y(.595), 27, 0, 7); g.stroke(); g.font = '800 26px U'; g.fillText('112', X(2.36), Y(.595) + 2);
      // tricolorul pe aripa
      const x = X(1.99) - 15; ['#002b7f', '#fcd116', '#ce1126'].forEach((k, i) => { g.fillStyle = k; g.fillRect(x + i * 10, Y(.80), 10, 20); });
      g.restore();
    };
    latura(true); latura(false);
    // capota: x in [-.85, .85] m, y de la 2.22 in jos la .80; se citeste din fata
    const cx = x => (.02 + .30 * (x + .85) / 1.7) * 2048, cy = y => (.62 + .36 * (2.22 - y) / 1.42) * 1024, pc = (P, k) => { g.fillStyle = k; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(cx(x), cy(y)) : g.moveTo(cx(x), cy(y))); g.fill(); };
    pc([[-.36, 2.2], [.36, 2.2], [.56, 1.0], [-.56, 1.0]], ALBASTRU);
    for (const s of [1, -1]) pc([[s * .46, 2.15], [s * .53, 2.10], [s * .80, 1.15], [s * .66, 1.12]], GALBEN);
    g.save(); g.translate(cx(0), cy(1.62)); g.rotate(Math.PI); g.scale(-1, -1); g.scale(1, 1); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 82px U'; g.scale(-1, -1); g.fillText('POLITIA', 0, 0); g.restore();
    // portbagaj, citit din spate
    const sx = x => (.36 + .30 * (x + .85) / 1.7) * 2048, sy = y => (.62 + .18 * (y + 2.25) / .8) * 1024;
    g.fillStyle = ALBASTRU; g.fillRect(sx(-.48), sy(-2.10), sx(.48) - sx(-.48), sy(-1.76) - sy(-2.10)); g.save(); g.translate(sx(0), sy(-1.93)); g.scale(1, -1); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 70px U'; g.fillText('POLITIA', 0, 4); g.restore();

    let q = c('far', 256, 128); let gr = q.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, '#6d757d'); gr.addColorStop(.5, '#2a2e33'); gr.addColorStop(1, '#9aa3ab'); q.fillStyle = gr; q.fillRect(0, 0, 256, 128);
    q.fillStyle = '#eef4f8'; q.beginPath(); q.moveTo(24, 26); q.lineTo(96, 58); q.lineTo(236, 34); q.lineTo(236, 48); q.lineTo(96, 74); q.lineTo(24, 104); q.lineTo(24, 90); q.lineTo(78, 66); q.lineTo(24, 40); q.fill();
    for (const [x, y] of [[62, 42], [150, 84]]) { const r = q.createRadialGradient(x, y, 2, x, y, 24); r.addColorStop(0, '#fff'); r.addColorStop(.45, '#c9d4dc'); r.addColorStop(.75, '#59626a'); r.addColorStop(1, '#23272b'); q.fillStyle = r; q.beginPath(); q.arc(x, y, 24, 0, 7); q.fill(); }
    q.fillStyle = '#e07a1c'; q.fillRect(204, 62, 34, 26);
    q = c('stop', 256, 128); q.fillStyle = '#7d0d10'; q.fillRect(0, 0, 256, 128); q.fillStyle = '#d3181c'; q.fillRect(14, 12, 228, 40); q.fillRect(14, 96, 228, 20); q.fillStyle = '#ff5a4e'; q.beginPath(); q.moveTo(20, 20); q.lineTo(110, 60); q.lineTo(236, 60); q.lineTo(236, 74); q.lineTo(110, 74); q.lineTo(20, 112); q.lineTo(20, 98); q.lineTo(84, 67); q.lineTo(20, 34); q.fill(); q.fillStyle = '#e9ecee'; q.fillRect(172, 80, 62, 14); q.fillStyle = '#e07a1c'; q.fillRect(108, 80, 58, 14);
    q = c('janta', 256, 256); q.fillStyle = '#0d0e10'; q.fillRect(0, 0, 256, 256); q.translate(128, 128); q.strokeStyle = '#b9bec4'; q.lineWidth = 13; q.beginPath(); q.arc(0, 0, 119, 0, 7); q.stroke();
    for (let i = 0; i < 5; i++) { q.save(); q.rotate(i * Math.PI * .4); for (const s of [-1, 1]) { q.fillStyle = s > 0 ? '#c9ced4' : '#a9afb6'; q.beginPath(); q.moveTo(0, -18); q.lineTo(s * 14, -30); q.lineTo(s * 30, -114); q.lineTo(s * 13, -117); q.lineTo(0, -44); q.fill(); } q.fillStyle = '#4b5057'; q.beginPath(); q.arc(0, -26, 4, 0, 7); q.fill(); q.restore(); }
    q.fillStyle = '#c3c8ce'; q.beginPath(); q.arc(0, 0, 22, 0, 7); q.fill(); q.fillStyle = '#2b2f34'; q.beginPath(); q.arc(0, 0, 13, 0, 7); q.fill();
    q = c('grila', 64, 64); q.fillStyle = '#0c0d0f'; q.fillRect(0, 0, 64, 64); q.fillStyle = '#33373c'; for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) q.fillRect(x * 16 + 2 + (y % 2) * 8 - (x == 3 && y % 2 ? 8 : 0), y * 16 + 3, 10, 6);
    q = c('placa', 256, 64); q.fillStyle = '#111'; q.fillRect(0, 0, 256, 64); q.fillStyle = '#f3f4f4'; q.fillRect(3, 3, 250, 58); q.fillStyle = '#0a3b9b'; q.fillRect(3, 3, 25, 58); q.fillStyle = '#fff'; q.font = '700 17px U'; q.textAlign = 'center'; q.fillText('RO', 15.5, 54); q.fillStyle = '#ffd617'; for (let i = 0; i < 12; i++) q.fillRect(15 + 8 * Math.sin(i * Math.PI / 6), 19 - 8 * Math.cos(i * Math.PI / 6), 2, 2);
    return Object.entries(T).map(([n, k]) => [n, k.width, k.height, k.toDataURL('image/png'), btoa(Array.from(k.getContext('2d').getImageData(0, 0, k.width, k.height).data, x => String.fromCharCode(x)).join(''))]);
  }, font);
  for (const [n, l, h, png, raw] of R) { fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png.split(',')[1], 'base64')); fs.writeFileSync(`${out}/${n}.rgba`, Buffer.from(raw, 'base64')); console.log(n, l, h); }
  await b.close();
})();
