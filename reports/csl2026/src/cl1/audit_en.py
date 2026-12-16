# Audit of the English sample-edition PDF against the Chinese one.
#
# audit.py checks every number in the Chinese PDF against the raw Impect pulls. The English edition is built from
# the same data, so this script checks it page by page against the audited Chinese PDF:
#   1. same page count;
#   2. the same multiset of numbers on every page (dates and a few listed wording differences are normalised first);
#   3. the same number of mentions of every club on every page (Chinese and English names mapped to Impect squad ids);
#   4. no Chinese characters left in the English PDF.
# Like audit.py it reads only the two PDFs, not the pipeline's files.
#
# Usage:  python3 audit_en.py report_zh.pdf report_en.pdf     (exit code 1 if anything fails)
import re, sys, subprocess, collections

ZHF, ENF = sys.argv[1], sys.argv[2]
ZH = {2117: ["长春亚泰", "长春"], 17819: ["大连鲲城", "大连"], 17834: ["定南赣联", "定南"], 17816: ["佛山南狮", "佛山"], 17836: ["广东广州豹", "广州豹"],
      17821: ["广西恒宸", "广西"], 3515: ["梅州客家", "梅州"], 17832: ["南京城市", "南京"], 5055: ["南通支云", "南通"], 17831: ["陕西联合", "陕西"],
      17818: ["上海嘉定汇龙", "嘉定"], 17814: ["深圳青年人", "深圳"], 17813: ["石家庄功夫", "石家庄"], 17815: ["苏州东吴", "苏州"], 17833: ["无锡吴钩", "无锡"], 17835: ["延边龙鼎", "延边"]}
EN = {2117: ["Changchun Yatai", "Changchun"], 17819: ["Dalian K'un City", "Dalian"], 17834: ["Dingnan United", "Dingnan"], 17816: ["Foshan Nanshi", "Foshan"],
      17836: ["Guangdong GZ-Power", "GZ-Power"], 17821: ["Guangxi Hengchen", "Guangxi"], 3515: ["Meizhou Hakka", "Meizhou"], 17832: ["Nanjing City", "Nanjing"],
      5055: ["Nantong Zhiyun", "Nantong"], 17831: ["Shaanxi Union", "Shaanxi"], 17818: ["Shanghai Jiading Huilong", "Jiading"], 17814: ["Shenzhen Juniors", "Shenzhen"],
      17813: ["Shijiazhuang Gongfu", "Shijiazhuang"], 17815: ["Suzhou Dongwu", "Suzhou"], 17833: ["Wuxi Wugo", "Wuxi"], 17835: ["Yanbian Longding", "Yanbian"]}
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

def txt(pdf, n): return subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-raw', pdf, '-'], capture_output=True, text=True).stdout
def npages(pdf): return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))

FORM = lambda s: re.sub(r'(?<![\d.-])\d(?:-\d)+(?![\d.])', lambda m: 'F' + m.group(0).replace('-', ''), s)   # formations (4-2-3-1) as one token
def norm_zh(s):
    s = FORM(re.sub(r'(\d)-\s*\n\s*(\d)', r'\1-\2', s).replace('−', '-').replace('（', '(').replace('）', ')'))   # formations broken across lines
    s = re.sub(r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日', r' \3 \2 \1 ', s)        # 2026 年 3 月 14 日 -> day month year
    s = re.sub(r'(?<![\d.])(\d{1,2})\s*月\s*(\d{1,2})\s*日', r' \2 \1 ', s)                # 3 月 14 日 -> day month
    return s
def norm_en(s):
    s = re.sub(r'-\s*\n\s*', '-', s)                                         # words hyphenated across a line break
    s = FORM(s.replace('−', '-').replace('CL1', 'CL').replace('per-90', 'per 90').replace('three or more', '3 or more'))
    s = re.sub(r'\b(\d{1,2}) (' + '|'.join(MON) + r')\b', lambda m: f' {m.group(1)} {MON.index(m.group(2)) + 1} ', s)
    s = re.sub(r'\b(\d{1,2}) (' + '|'.join(m[:3] for m in MON) + r')\b', lambda m: f' {m.group(1)} {[x[:3] for x in MON].index(m.group(2)) + 1} ', s)
    return s
NUM = r'[-+]?\d+(?:\.\d+)?%?'
def nums(s): return collections.Counter(re.findall(NUM, s))

def club_counts(s, names, zh):
    s = re.sub(r'\s+', '', s) if zh else re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '-', s))   # Chinese names can break across lines
    c = collections.Counter()
    pats = sorted(((n, i) for i, ns in names.items() for n in ns), key=lambda x: -len(x[0]))   # longest name first
    for n, i in pats:
        k = s.count(n); c[i] += k; s = s.replace(n, ' ')
    return c

# Numbers that differ for wording reasons only (checked by hand against both PDFs): page -> (zh-only, en-only)
ALLOW = {
 1: ({}, {}),                                   # cover: badge reads "CL1" in both (normalised above)
 3: ({'2026': 1}, {}),                          # zh sub-title names "2026 中甲联赛"; the shorter en sub-title does not
 6: ({}, {'2026': 1}),                          # en repeats the year for both ISR dates; zh writes it once
 14: ({}, {'0': 3}),                            # en caption "above 0" (3x); zh says 为正 (positive)
 38: ({}, {'16': 1}),                           # en "that day's 16-club range"; zh 当日各队 ISR 区间
}
fails = []; checks = 0
def ok(cond, what):
    global checks; checks += 1
    if not cond: fails.append(what)

nz, ne = npages(ZHF), npages(ENF)
ok(nz == ne, f'page count zh {nz} en {ne}')
for p in range(1, min(nz, ne) + 1):
    z, e = txt(ZHF, p), txt(ENF, p)
    ok(not re.search(r'[一-鿿]', e), f'p{p}: Chinese characters in the English PDF: {set(re.findall(r"[一-鿿]+", e))}')
    a, b = nums(norm_zh(z)), nums(norm_en(e))
    za, eb = ALLOW.get(p, ({}, {}))
    ok(dict(a - b) == za and dict(b - a) == eb, f'p{p}: numbers differ  zh-only {dict(a - b)}  en-only {dict(b - a)}')
    cz, ce = club_counts(z, ZH, True), club_counts(e, EN, False)
    if cz != ce: ok(False, f'p{p}: club mentions differ  zh {dict(cz - ce)}  en {dict(ce - cz)}')
    else: ok(True, '')
print(f'checks {checks}  failed {len(fails)}')
for x in fails: print('FAIL', x)
sys.exit(1 if fails else 0)
