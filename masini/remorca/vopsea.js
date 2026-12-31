// Remorca lui cmitche1 (CC-BY 4.0): laterale curatate, cu inscriptii. node vopsea.js <chrome> <lambert1_baseColor.png> <iesire.rgba> <text> <text mic> <culoare>
const { chromium } = require(process.cwd() + '/node_modules/playwright-core'), fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[2] }), p = await b.newPage();
  const s = await p.evaluate(async ([font, src, mare, mic, cul]) => {
    const f = new FontFace('U', `url(data:font/ttf;base64,${font})`, { weight: '100 900', stretch: '75% 100%' }); await f.load(); document.fonts.add(f);
    const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode(); const L = 1024, k = L / 700, c = document.createElement('canvas'); c.width = c.height = L; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, L, L);
    // cele doua laterale: lungimea pe verticala imaginii, partea de jos a remorcii spre dreapta
    const lat = (x0, x1, og) => {
      const l = (x1 - x0) * k, h = 338 * k; g.save(); g.beginPath(); g.rect(x0 * k, 5 * k, l, h); g.clip(); g.globalAlpha = .72; g.fillStyle = '#eef0f1'; g.fillRect(x0 * k, 5 * k, l, h); g.globalAlpha = 1;
      g.translate((x0 + x1) / 2 * k, 174 * k); g.rotate(-Math.PI / 2); if (og) g.scale(-1, 1);
      g.fillStyle = cul; g.beginPath(); g.moveTo(-h / 2, l * .30); g.lineTo(h / 2, l * .10); g.lineTo(h / 2, l * .20); g.lineTo(-h / 2, l * .42); g.fill();
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${l * .36}px U`; const m = Math.min(1, h * .86 / g.measureText(mare).width); g.save(); g.scale(m, 1); g.fillText(mare, 0, -l * .17); g.restore();
      g.font = `600 ${l * .10}px U`; g.fillStyle = '#30353b'; g.fillText(mic, h * .18, l * .335); g.restore();
    };
    lat(471, 561, true); lat(573, 663, true);
    const e = g.getImageData(0, 0, L, L).data; let r = ''; for (let i = 0; i < e.length; i += 32768) r += String.fromCharCode(...e.subarray(i, i + 32768)); return btoa(r);
  }, [fs.readFileSync(__dirname + '/../../src/pagina/Roboto.ttf').toString('base64'), fs.readFileSync(process.argv[3]).toString('base64'), ...process.argv.slice(5, 8)]);
  fs.writeFileSync(process.argv[4], Buffer.from(s, 'base64')); await b.close();
})();
