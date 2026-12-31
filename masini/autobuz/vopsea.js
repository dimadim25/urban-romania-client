// Autobuzul: textura lui Yo.Ri (CC-BY 4.0) facuta alba, fara semnele vechi, cu inscriptia STB. node vopsea.js <chrome> <baseColor.png> <iesire.rgba>
const { chromium } = require(process.cwd() + '/node_modules/playwright-core'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[2] }), p = await b.newPage();
  const raw = await p.evaluate(async ([font, src]) => {
    const f = new FontFace('U', `url(data:font/ttf;base64,${font})`, { weight: '100 900', stretch: '75% 100%' }); await f.load(); document.fonts.add(f);
    const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode();
    const L = 2048, k = L / 1000, c = document.createElement('canvas'); c.width = c.height = L; const g = c.getContext('2d', { willReadFrequently: true });
    // textura sta cu susul in jos: o intorc, lucrez normal, apoi o intorc la loc. Y(y) primeste inaltimea din poza originala
    g.setTransform(1, 0, 0, -1, 0, L); g.drawImage(im, 0, 0, L, L); g.setTransform(1, 0, 0, 1, 0, 0);
    const X = x => x * k, Y = y => (1000 - y) * k, D = g.getImageData(0, 0, L, L), d = D.data, ALBASTRU = [18, 74, 158];
    const laterale = [[0, 1000, 0, 236], [0, 1000, 243, 476]], alb = (i) => { const l = Math.min(1, (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11) / 214); d[i] = 236 * l; d[i + 1] = 239 * l; d[i + 2] = 242 * l; };
    for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) {
      const i = (y * L + x) * 4, r = d[i], gr = d[i + 1], bl = d[i + 2]; if (d[i + 3] < 200) continue;
      const crem = r > 120 && gr > 105 && bl > 85 && r - bl < 75 && r >= bl - 14 && Math.abs(r - gr) < 34; if (!crem) continue;
      const u = x / k, v = 1000 - y / k; alb(i);
      // banda albastra de jos, pe laterale, fata si spate
      const jos = v < 236 ? v < 34 : v > 243 && v < 476 ? v < 276 : u > 362 && v > 487 && v < 815 ? v < 512 : false;
      if (jos) { const l = d[i + 1] / 239; d[i] = ALBASTRU[0] * l; d[i + 1] = ALBASTRU[1] * l; d[i + 2] = ALBASTRU[2] * l; }
    }
    g.putImageData(D, 0, 0);
    const pata = (x0, x1, y0, y1, cul) => { if (!cul) { const p = [[x0 - 4, (y0 + y1) / 2], [x1 + 3, (y0 + y1) / 2], [(x0 + x1) / 2, y1 + 4], [(x0 + x1) / 2, y0 - 4]].map(([a, b]) => g.getImageData(X(a) | 0, Y(b) | 0, 1, 1).data).sort((a, b) => b[1] - a[1])[1]; cul = `rgb(${p[0]},${p[1]},${p[2]})`; } g.fillStyle = cul; g.fillRect(X(x0), Y(y1), X(x1) - X(x0), Y(y0) - Y(y1)); };
    // numarul vechi, abtibildurile si placutele rusesti
    pata(514, 544, 74, 97); pata(486, 516, 315, 337); pata(931, 968, 286, 330); pata(903, 915, 324, 338); pata(870, 920, 87, 97); pata(778, 792, 82, 96); pata(686, 716, 594, 612); pata(956, 988, 594, 614); pata(364, 393, 638, 656); pata(362, 391, 657, 678); pata(368, 392, 686, 705); pata(401, 421, 610, 628); pata(500, 524, 547, 562); pata(580, 630, 641, 652);
    const scris = (t, x, y, m, cul = '#124a9e', gr = 800, al = 'center') => { g.fillStyle = cul; g.textAlign = al; g.textBaseline = 'middle'; g.font = `${gr} ${m * k}px U`; g.fillText(t, X(x), Y(y)); return g.measureText(t).width / k; };
    // dreapta: intre usi; sus, pe banda neagra
    scris('STB', 557, 66, 58); for (const x of [282, 560, 835]) scris('Transport in comun', x, 219, 17, '#ffffff', 600);
    // stanga: loc mare intre roti; banda aceasta este in oglinda, cu fata autobuzului in dreapta imaginii
    const oglinda = (t, x, y, ...r) => { g.save(); g.translate(2 * X(x), 0); g.scale(-1, 1); scris(t, x, y, ...r); g.restore(); };
    oglinda('STB', 700, 308, 60); oglinda('Transport in comun', 484, 304, 34, '#124a9e', 700); for (const x of [260, 560, 780]) oglinda('Transport in comun', x, 460, 17, '#ffffff', 600);
    scris('4123', 905, 45, 15, '#fff', 700); oglinda('4123', 905, 262, 13, '#fff', 700);
    // fata: afisajul cu linia, STB, placuta; spate la fel
    g.fillStyle = '#05070a'; g.fillRect(X(735), Y(799), X(925) - X(735), Y(768) - Y(799)); scris('1  MARKET STATION', 830, 783, 19, '#ffa21f', 700);
    scris('STB', 828, 566, 40); scris('STB', 512, 604, 40); scris('Transport in comun', 512, 568, 19, '#124a9e', 700);
    for (const [x0, x1, y0, y1] of [[476, 548, 509, 527], [797, 871, 494, 511]]) { pata(x0, x1, y0, y1, '#15171a'); pata(x0 + 1, x1 - 1, y0 + 1, y1 - 1, '#f3f5f5'); pata(x0 + 1, x0 + 8, y0 + 1, y1 - 1, '#0a3b9b'); scris('B 431 URB', (x0 + x1) / 2 + 4, (y0 + y1) / 2 - .5, 12.5, '#111', 700); }
    const o = document.createElement('canvas'); o.width = 2048; o.height = 1024; const q = o.getContext('2d'); q.imageSmoothingQuality = 'high'; q.setTransform(1, 0, 0, -1, 0, 1024); q.drawImage(c, 0, 0, 2048, 1024);
    const e = q.getImageData(0, 0, 2048, 1024).data; let s = ''; for (let i = 0; i < e.length; i += 32768) s += String.fromCharCode(...e.subarray(i, i + 32768)); return [btoa(s), c.toDataURL('image/jpeg', .85)];
  }, [fs.readFileSync(__dirname + '/../../src/pagina/Roboto.ttf').toString('base64'), fs.readFileSync(process.argv[3]).toString('base64')]);
  fs.writeFileSync(process.argv[4], Buffer.from(raw[0], 'base64')); fs.writeFileSync(process.argv[4] + '.jpg', Buffer.from(raw[1].split(',')[1], 'base64')); await b.close();
})();
