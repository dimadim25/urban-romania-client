// Colantarea dubei Vito (L 5.8, H 2.2, W 2.1), desenata pe proiectii (vedere din dreapta, stanga, de sus, fata, spate). node colantare.js <chrome> <iesire>
const { chromium } = require(process.cwd() + '/node_modules/playwright-core'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[2] }), p = await b.newPage(), out = process.argv[3];
  const font = fs.readFileSync(__dirname + '/../src/pagina/Roboto.ttf').toString('base64');
  const R = await p.evaluate(async font => {
    const f = new FontFace('U', `url(data:font/ttf;base64,${font})`, { weight: '100 900', stretch: '75% 100%' }); await f.load(); document.fonts.add(f);
    const T = {}, ALB = '#eceff1', ALBASTRU = '#0d3f9f', GALBEN = '#cfe21b', K = 300;
    const c = (n, l, h) => { const k = document.createElement('canvas'); k.width = l * K; k.height = h * K; T[n] = k; const g = k.getContext('2d'); g.fillStyle = ALB; g.fillRect(0, 0, k.width, k.height); return g; };
    const poli = (g, X, Y, P, cul) => { g.fillStyle = cul; g.beginPath(); P.forEach(([a, z], i) => i ? g.lineTo(X(a), Y(z)) : g.moveTo(X(a), Y(z))); g.closePath(); g.fill(); };
    const scris = (g, t, x, y, m, cul = '#fff', sp = 0) => { g.fillStyle = cul; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${m * K}px U`; g.letterSpacing = sp + 'px'; g.fillText(t, x + sp / 2, y); };
    const LU = 5.8, H = 2.2, W = 2.1;
    for (const dr of [true, false]) {
      const g = c(dr ? 'dreapta' : 'stanga', LU, H), X = y => (LU / 2 + (dr ? y : -y)) * K, Y = z => (H - z) * K, P = (...a) => poli(g, X, Y, ...a);
      const j = .74, t = 1.16, a0 = 1.52, a1 = -2.62;
      P([[a0 - .10, j], [a1, j], [a1, t], [a0, t]], ALBASTRU);
      for (let y = a0 - .11; y > a1 + .05; y -= .09) for (const z of [j + .018, t - .05]) P([[y, z], [y - .045, z], [y - .045, z + .032], [y, z + .032]], ALB);
      for (let i = 0; i < 6; i++) for (let k = 0; k < 5; k++) if ((i + k) % 2) { const y = a1 + .05 + (6 - i) * .07, z = j + .07 + k * .056; P([[y, z], [y - .07, z], [y - .07, z + .056], [y, z + .056]], ALB); }
      P([[2.05, 1.10], [a0 + .03, t + .03], [a1, t + .03], [a1, t + .10], [a0, t + .10], [2.0, 1.17]], GALBEN);
      P([[1.42, .36], [-1.22, .36], [-1.22, .48], [1.42, .48]], GALBEN); P([[-2.25, .56], [a1, .56], [a1, .66], [-2.25, .66]], GALBEN);
      scris(g, 'POLIȚIA', X(-1.0), Y((j + t) / 2 - .005), .30, '#fff', 8);
      g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.arc(X(.95), Y((j + t) / 2), 37, 0, 7); g.stroke(); scris(g, '112', X(.95), Y((j + t) / 2) + 2, .12);
      ['#002b7f', '#fcd116', '#ce1126'].forEach((k, i) => { g.fillStyle = k; g.fillRect(X(1.68) - 24 + i * 16, Y(.98), 16, 32); });
    }
    let g = c('sus', W, LU), X = x => (x + W / 2) * K, Y = y => (LU / 2 - y) * K, P = (...a) => poli(g, X, Y, ...a);
    P([[-.42, 2.9], [.42, 2.9], [.62, 1.75], [-.62, 1.75]], ALBASTRU); for (const s of [1, -1]) P([[s * .47, 2.9], [s * .56, 2.9], [s * .78, 1.75], [s * .67, 1.75]], GALBEN);
    g.save(); g.translate(X(0), Y(2.36)); g.rotate(Math.PI); scris(g, 'POLIȚIA', 0, 0, .17, '#fff', 4); g.restore();
    scris(g, 'POLIȚIA', X(0), Y(-.95), .36, ALBASTRU, 6); scris(g, '112', X(0), Y(-1.45), .30, ALBASTRU, 4);
    g = c('fata', W, H); X = x => (W / 2 - x) * K; Y = z => (H - z) * K;
    g = c('spate', W, H); X = x => (x + W / 2) * K;
    P([[-1.05, .74], [1.05, .74], [1.05, 1.02], [-1.05, 1.02]], ALBASTRU); P([[-1.05, 1.04], [1.05, 1.04], [1.05, 1.10], [-1.05, 1.10]], GALBEN);
    scris(g, 'POLIȚIA', X(-.505), Y(.90), .105, '#fff', 2); scris(g, '112', X(.56), Y(.89), .17, '#fff', 3);
    for (let i = -6; i < 7; i++) P([[i * .18, .44], [i * .18 + .09, .44], [i * .18 + .18, .62], [i * .18 + .09, .62]], i % 2 ? GALBEN : '#d2202c');
    g = (() => { const k = document.createElement('canvas'); k.width = 512; k.height = 112; T.placa = k; return k.getContext('2d'); })();
    g.fillStyle = '#15171a'; g.fillRect(0, 0, 512, 112); g.fillStyle = '#f3f5f5'; g.fillRect(5, 5, 502, 102); g.fillStyle = '#0a3b9b'; g.fillRect(5, 5, 46, 102); g.fillStyle = '#fff'; g.font = '700 30px U'; g.textAlign = 'center'; g.fillText('RO', 28, 96); g.fillStyle = '#ffd617'; for (let i = 0; i < 12; i++) g.fillRect(26 + 15 * Math.sin(i * Math.PI / 6), 34 - 15 * Math.cos(i * Math.PI / 6), 4, 4);
    return Object.entries(T).map(([n, k]) => [n, k.width, k.height, btoa(Array.from(k.getContext('2d').getImageData(0, 0, k.width, k.height).data, x => String.fromCharCode(x)).join(''))]);
  }, font);
  const j = {}; for (const [n, l, h, raw] of R) { fs.writeFileSync(`${out}/${n}.rgba`, Buffer.from(raw, 'base64')); j[n] = [l, h]; } fs.writeFileSync(out + '/marimi.json', JSON.stringify(j)); console.log(j); await b.close();
})();
