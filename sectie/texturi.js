// node texturi.js <chromium> <folder iesire>   (are nevoie de playwright)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const [, , exe, out] = process.argv, b = await chromium.launch({ executablePath: exe, args: ['--allow-file-access-from-files'] }), p = await b.newPage(); await p.goto('file://' + path.join(__dirname, 'texturi.html')); const r = await p.evaluate(() => fa());
  for (const k in r) fs.writeFileSync(`${out}/${k}.png`, Buffer.from(r[k].split(',')[1], 'base64')); await b.close(); console.log(Object.keys(r).join(' ')); })();
