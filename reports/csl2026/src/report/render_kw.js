// Render one report HTML to PDF, screenshot pages whose text matches a regex, report overflow.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const dir = __dirname, out = process.argv[2], re = new RegExp(process.argv[3]), pre = process.argv[4];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await p.goto('file://' + path.join(dir, process.env.HTML), { waitUntil: 'networkidle', timeout: 60000 }); await p.waitForTimeout(1500);
  for (let k = 0; k < 4; k++) { const bad = await p.evaluate(() => [...document.images].filter(i => !(i.complete && i.naturalWidth > 0)).length); if (!bad) break; await p.reload({ waitUntil: 'networkidle' }); await p.waitForTimeout(1500); }
  const els = await p.$$('.page'); const hits = [];
  for (let i = 0; i < els.length; i++) { const t = await els[i].innerText(); if (re.test(t)) { hits.push(i + 1); await els[i].screenshot({ path: `${pre}${String(i + 1).padStart(2, '0')}.png` }); } }
  const ov = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => { const pb = pg.getBoundingClientRect().bottom; let m = 0; pg.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height > 0 && r.bottom > pb + 1) m = Math.max(m, r.bottom - pb); }); return m > 0 ? [i + 1, Math.round(m)] : null; }).filter(Boolean));
  const clip = await p.evaluate(() => { const o = []; document.querySelectorAll('.page').forEach((pg, i) => pg.querySelectorAll('.card,.ins').forEach(c => { const cr = c.getBoundingClientRect(); let mb = 0, mr = 0; c.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height > 0 && r.width > 0) { mb = Math.max(mb, r.bottom - cr.bottom); mr = Math.max(mr, r.right - cr.right); } }); if (mb > 1 || mr > 1) o.push([i + 1, Math.round(mb), Math.round(mr), (c.innerText || '').slice(0, 30).replace(/\n/g, ' ')]); })); return o; });
  console.log('CLIP', JSON.stringify(clip));
  await p.pdf({ path: out, width: '1920px', height: '1080px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  console.log(process.env.HTML, 'pages', els.length, 'shots', hits.join(','), 'overflow', JSON.stringify(ov)); await b.close();
})();
