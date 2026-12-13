// Builds an editable 16:9 PowerPoint from report HTML.
// Text blocks (titles, subtitles, card headings, insight cards, bullets, notes, pattern boxes, cover text)
// become native text boxes placed where they render; everything else (charts, pitches, tables) is a
// background image of the page with those text blocks hidden.
// usage: node make_pptx_edit.js <html> <out.pptx> <title> <fontFace>
const { chromium } = require('playwright');
const pptxgen = require('pptxgenjs');
const path = require('path');

const SEL = '.ptitle,.psub,.card h3,.ins .t,.ins p,.pattern .k,.pattern p,.bul li,.note,.divtitle,.divsec,.divlist span,.hdr .crumb,.dcrumb,.ftr span,.dpage,.apx-n,.apx-d';

(async () => {
  const [html, out, title, font] = process.argv.slice(2);
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.join(dir, html), { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(1500);
  for (let k = 0; k < 4; k++) { const bad = await page.evaluate(() => [...document.images].filter(i => !(i.complete && i.naturalWidth > 0)).length); if (!bad) break; await page.reload({ waitUntil: 'networkidle' }); await page.waitForTimeout(1500); }
  await page.addStyleTag({ content: '.ed-hide{color:transparent !important}' });
  const n = await page.$$eval('.page', p => p.length);
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE';
  pres.title = title; pres.author = 'Impect data';
  pres.theme = { headFontFace: font, bodyFontFace: font };
  const PX = 13.333 / 1920; // inches per px

  for (let i = 0; i < n; i++) {
    const boxes = await page.evaluate(([idx, SEL]) => {
      const pg = document.querySelectorAll('.page')[idx];
      const pr = pg.getBoundingClientRect();
      let els = [...pg.querySelectorAll(SEL)];
      if (idx === 0) { // cover: every leaf text block
        els = [...pg.querySelectorAll('div,span')].filter(e => !e.closest('svg') && !e.querySelector('*:not(br):not(b)') && e.innerText.trim());
      }
      els = els.filter(e => !els.some(o => o !== e && o.contains(e)));
      const out = [];
      for (const e of els) {
        if (e.querySelector('div') && !e.matches('.note')) continue;
        // text nodes, excluding pills (.tag)
        const walker = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
        const rects = []; let txt = '';
        let nd;
        while ((nd = walker.nextNode())) {
          if (nd.parentElement.closest('.tag')) continue;
          if (!nd.textContent.trim()) continue;
          const r = document.createRange(); r.selectNodeContents(nd);
          for (const rr of r.getClientRects()) if (rr.width > 0) rects.push(rr);
        }
        if (!rects.length) continue;
        const clone = e.cloneNode(true); clone.querySelectorAll('.tag').forEach(t => t.remove());
        clone.querySelectorAll('br').forEach(b => b.replaceWith('\n'));
        txt = clone.textContent.replace(/[ \t]+/g, ' ').replace(/ *\n */g, '\n').trim();
        const x0 = Math.min(...rects.map(r => r.left)), y0 = Math.min(...rects.map(r => r.top));
        const x1 = Math.max(...rects.map(r => r.right)), y1 = Math.max(...rects.map(r => r.bottom));
        const cs = getComputedStyle(e);
        // colour of the first visible text run
        const firstEl = (() => { const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) { if (t.textContent.trim() && !t.parentElement.closest('.tag')) return t.parentElement; } return e; })();
        const fcs = getComputedStyle(firstEl);
        const lines = Math.max(1, Math.round((y1 - y0) / parseFloat(cs.lineHeight || cs.fontSize)));
        out.push({ x: x0 - pr.left, y: y0 - pr.top, w: x1 - x0, h: y1 - y0, txt,
          size: parseFloat(fcs.fontSize), weight: parseInt(fcs.fontWeight), color: fcs.color,
          lh: cs.lineHeight === 'normal' ? null : parseFloat(cs.lineHeight), align: cs.textAlign, lines,
          parentW: e.getBoundingClientRect().width });
        e.classList.add('ed-hide');
        e.querySelectorAll('*').forEach(c => { if (!c.closest('.tag') && !c.matches('.tag')) c.classList.add('ed-hide'); });
      }
      return out;
    }, [i, SEL]);
    const el = (await page.$$('.page'))[i];
    const buf = await el.screenshot({ type: 'jpeg', quality: 90 });
    const notes = (await el.innerText()).replace(/\n{2,}/g, '\n').trim();

    const slide = pres.addSlide();
    slide.background = { color: 'FAFAFA' };
    slide.addImage({ data: 'image/jpeg;base64,' + buf.toString('base64'), x: 0, y: 0, w: 13.333, h: 7.5, altText: title });
    for (const b of boxes) {
      const m = b.color.match(/\d+/g) || [0, 0, 0];
      const hex = m.slice(0, 3).map(v => (+v).toString(16).padStart(2, '0')).join('').toUpperCase();
      const multi = b.lines > 1;
      // multi-line blocks keep the block width; single lines get slack for font-width differences
      const w = multi ? Math.max(b.w, b.parentW * 0.98) : b.w * 1.3 + 24;
      let x = b.x;
      if (!multi && b.align === 'center') x = b.x - (w - b.w) / 2;
      if (!multi && (b.align === 'right' || b.align === 'end')) x = b.x - (w - b.w);
      slide.addText(b.txt, {
        x: x * PX, y: b.y * PX - 0.01, w: w * PX, h: b.h * PX + 0.04,
        fontFace: font, fontSize: Math.round(b.size * (multi ? 0.48 : 0.5) * 10) / 10, bold: b.weight >= 600, color: hex,
        align: b.align === 'center' ? 'center' : (b.align === 'right' || b.align === 'end') ? 'right' : 'left',
        valign: 'top', margin: 0, isTextBox: true, wrap: true,
        lineSpacing: b.lh && multi ? b.lh * 0.5 : undefined,
      });
    }
    slide.addNotes(notes);
  }
  await pres.writeFile({ fileName: path.join(dir, out) });
  await browser.close();
  console.log('written', out, n, 'slides');
})();
