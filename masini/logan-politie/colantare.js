// Colantarea politiei, desenata pe proiectii (vedere din dreapta, stanga, de sus, fata, spate). node colantare.js <chrome> <iesire>
const { chromium } = require(process.cwd() + '/node_modules/playwright-core'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[2] }), p = await b.newPage(), out = process.argv[3];
  const font = fs.readFileSync(__dirname + '/../../src/pagina/Roboto.ttf').toString('base64');
  const R = await p.evaluate(async font => {
    const f = new FontFace('U', `url(data:font/ttf;base64,${font})`, { weight: '100 900', stretch: '75% 100%' }); await f.load(); document.fonts.add(f);
    const T = {}, ALB = '#eceff1', ALBASTRU = '#0d3f9f', GALBEN = '#cfe21b', K = 500;
    const c = (n, l, h) => { const k = document.createElement('canvas'); k.width = l * K; k.height = h * K; T[n] = k; const g = k.getContext('2d'); g.fillStyle = ALB; g.fillRect(0, 0, k.width, k.height); return g; };
    const poli = (g, X, Y, P, cul) => { g.fillStyle = cul; g.beginPath(); P.forEach(([a, z], i) => i ? g.lineTo(X(a), Y(z)) : g.moveTo(X(a), Y(z))); g.closePath(); g.fill(); };
    const scris = (g, t, x, y, m, cul = '#fff', sp = 0) => { g.fillStyle = cul; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${m * K}px U`; g.letterSpacing = sp + 'px'; g.fillText(t, x + sp / 2, y); };
    // laterale: y (lung) de la -2.3 la 2.3, z de la 0 la 1.6
    for (const dr of [true, false]) {
      const g = c(dr ? 'dreapta' : 'stanga', 4.6, 1.6), X = y => (dr ? y + 2.3 : 2.3 - y) * K, Y = z => (1.6 - z) * K, P = (...a) => poli(g, X, Y, ...a);
      P([[1.10, .865], [-2.3, .93], [-2.3, 1.0], [-1.1, .975], [.95, .905], [1.55, .85], [1.55, .825]], GALBEN);
      const j = .43, t = .785, a0 = .93, a1 = -1.78;
      P([[a0 - .05, j], [a1 + .05, j], [a1, t], [a0, t]], ALBASTRU);
      for (let y = a0 - .045; y > a1 + .04; y -= .066) for (const z of [j + .014, t - .038]) P([[y, z], [y - .033, z], [y - .033, z + .024], [y, z + .024]], ALB);
      for (let i = 0; i < 5; i++) for (let k = 0; k < 6; k++) if ((i + k) % 2) { const y = -1.40 - i * .066, z = j + .046 + k * .0435; P([[y, z], [y - .066, z], [y - .066, z + .0435], [y, z + .0435]], ALB); }
      P([[1.02, .20], [-.98, .20], [-.98, .315], [1.02, .315]], GALBEN);
      for (const a of [1.396, -1.33]) { g.strokeStyle = GALBEN; g.lineWidth = .065 * K; g.beginPath(); g.arc(X(a), Y(.336), .425 * K, Math.PI * 1.04, Math.PI * 1.96); g.stroke(); }
      P([[1.86, .33], [2.3, .33], [2.3, .52], [1.86, .56]], ALBASTRU); P([[1.84, .56], [2.3, .52], [2.3, .565], [1.84, .605]], GALBEN);
      P([[-1.80, .36], [-2.3, .36], [-2.3, .56], [-1.80, .56]], ALBASTRU); P([[-1.78, .56], [-2.3, .56], [-2.3, .605], [-1.78, .605]], GALBEN);
      scris(g, 'POLITIA', X(-.13), Y(.603), .235, '#fff', 9);
      g.strokeStyle = '#fff'; g.lineWidth = 5; g.beginPath(); g.arc(X(.74), Y(.607), 40, 0, 7); g.stroke(); scris(g, '112', X(.74), Y(.607) + 2, .075);
      ['#002b7f', '#fcd116', '#ce1126'].forEach((k, i) => { g.fillStyle = k; g.fillRect(X(1.17) - 24 + i * 16, Y(.80), 16, 34); });
    }
    // de sus: x de la -1 la 1, y de la 2.3 (sus) la -2.3; capota se citeste din fata, portbagajul din spate
    let g = c('sus', 2, 4.6), X = x => (x + 1) * K, Y = y => (2.3 - y) * K, P = (...a) => poli(g, X, Y, ...a);
    P([[-.40, 2.3], [.40, 2.3], [.56, 1.05], [-.56, 1.05]], ALBASTRU);
    for (const s of [1, -1]) P([[s * .50, 2.12], [s * .585, 2.05], [s * .80, 1.12], [s * .665, 1.10]], GALBEN);
    g.save(); g.translate(X(0), Y(1.56)); g.rotate(Math.PI); scris(g, 'POLITIA', 0, 0, .19, '#fff', 6); g.restore();
    P([[-.52, -1.78], [.52, -1.78], [.52, -2.3], [-.52, -2.3]], ALBASTRU); scris(g, 'POLITIA', X(0), Y(-1.95), .15, '#fff', 5);
    // fata si spate: x de la -1 la 1, z de la 0 la 1.6
    g = c('fata', 2, 1.6); X = x => (1 - x) * K; Y = z => (1.6 - z) * K;
    for (const s of [1, -1]) { P([[s * .60, .33], [s * 1, .33], [s * 1, .52], [s * .60, .52]], ALBASTRU); P([[s * .56, .52], [s * 1, .52], [s * 1, .565], [s * .56, .565]], GALBEN); }
    g = c('spate', 2, 1.6); X = x => (x + 1) * K;
    P([[-1, .36], [-.40, .36], [-.40, .56], [-1, .56]], ALBASTRU); P([[1, .36], [.40, .36], [.40, .56], [1, .56]], ALBASTRU); P([[-1, .60], [1, .60], [1, .655], [-1, .655]], GALBEN); P([[-.52, .93], [.52, .93], [.52, 1.4], [-.52, 1.4]], ALBASTRU);
    g = (() => { const k = document.createElement('canvas'); k.width = 512; k.height = 112; T.placa = k; return k.getContext('2d'); })();
    g.fillStyle = '#15171a'; g.fillRect(0, 0, 512, 112); g.fillStyle = '#f3f5f5'; g.fillRect(5, 5, 502, 102); g.fillStyle = '#0a3b9b'; g.fillRect(5, 5, 46, 102); g.fillStyle = '#fff'; g.font = '700 30px U'; g.textAlign = 'center'; g.fillText('RO', 28, 96); g.fillStyle = '#ffd617'; for (let i = 0; i < 12; i++) g.fillRect(26 + 15 * Math.sin(i * Math.PI / 6), 34 - 15 * Math.cos(i * Math.PI / 6), 4, 4);
    return Object.entries(T).map(([n, k]) => [n, k.width, k.height, btoa(Array.from(k.getContext('2d').getImageData(0, 0, k.width, k.height).data, x => String.fromCharCode(x)).join(''))]);
  }, font);
  const j = {}; for (const [n, l, h, raw] of R) { fs.writeFileSync(`${out}/${n}.rgba`, Buffer.from(raw, 'base64')); j[n] = [l, h]; } fs.writeFileSync(out + '/marimi.json', JSON.stringify(j)); console.log(j); await b.close();
})();
