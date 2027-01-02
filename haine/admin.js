// node admin.js <chromium> <m|f|trening|hanorac|bluza|fhanorac|fsala> <corp.png 1024> <iesire.png>   (are nevoie de playwright)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const [, , exe, cine, src, out] = process.argv, b = await chromium.launch({ executablePath: exe, args: ['--allow-file-access-from-files'] }), p = await b.newPage(); await p.goto('file://' + path.join(__dirname, 'admin.html'));
  const u = await p.evaluate(([c, s]) => c.startsWith('pol:') ? politie(c.slice(4), s) : (c.length > 1 ? sport : fa)(c, s), [cine, 'data:image/png;base64,' + fs.readFileSync(src).toString('base64')]); fs.writeFileSync(out, Buffer.from(u.split(',')[1], 'base64')); await b.close(); })();
