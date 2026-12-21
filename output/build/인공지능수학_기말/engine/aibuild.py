# -*- coding: utf-8 -*-
"""인공지능 수학 기말 시험지 엔진 (양정고 양식).
미적분Ⅰ 기말 엔진(기말/37회 build3.py)을 바탕으로, 2026-12-21 실제 기말 시험지 스캔(같은 학교·같은 학기 양식)에서
머리글·준수사항 상자·꼬리말을 다시 재어 맞추고, 2026-2 중간 인공지능 수학 실제 문항 사진(20장)의 문항 모양
(배점 오른쪽 맞춤, ㄱㄴㄷ 3+2 선지, 긴 선지 한 줄씩, 제시문 상자, 표, <보 기>, 단답형 n.)을 넣었다.
쪽 배치는 문항 높이를 재어 자동으로 정한다(PAGES를 content3.py에 직접 주면 그대로 씀).

사용: python3 ../engine/aibuild.py 출력.pdf   (회차 폴더 안에서)"""
import os, re, json, subprocess, sys, importlib.util
import pymupdf

HERE = os.path.abspath(os.getcwd())                       # 회차 폴더
ENG = os.path.dirname(os.path.abspath(__file__))          # 엔진 폴더
SCR = os.path.join(ENG, '..')
FONTS = os.path.join(SCR, 'fonts')
TPL = os.path.join(SCR, 'src', 'form2.pdf')
GULIM = os.path.join(FONTS, 'gulim.ttf')
KATEX_CSS = os.path.join(SCR, 'node_modules', 'katex', 'dist', 'katex.min.css')

_sp = importlib.util.spec_from_file_location('content3', os.path.join(HERE, 'content3.py'))
C = importlib.util.module_from_spec(_sp); sys.modules['content3'] = C; _sp.loader.exec_module(C)
Q, ANS = C.Q, C.ANS
SA = getattr(C, 'SA', {})                 # 단답형: n -> (발문, [(소문항, '2점'), ...])  소문항이 없으면 []
META = getattr(C, 'META', {})
CHW = getattr(C, 'CHW', {}); CHM = getattr(C, 'CHM', {}); CHL = getattr(C, 'CHL', {})

# ------------------------------------------------------------------ 본문 배치
LX, RX = 44.0, 303.4                     # 블록 왼쪽 x (2026-2 중간 인공지능 수학 스캔: 번호 잉크 44.25 / 303.75)
LW, RW = 249.8, 250.7                    # 블록 너비: 글이 갈 수 있는 오른쪽 끝 293.8 / 554.1
NUMW = (14.75, 20.9)                     # 번호 시작 → 본문 시작(한 자리, 두 자리 번호)
TOP = 150.2                              # 단 첫 문항 위(2026-12-21 기말 스캔: 첫 줄 글자 154.0~162.2)
P1TOP = 416.4                            # 1쪽 왼쪽 단 첫 문항 위(기말 스캔: 1번 첫 줄 420.2)
MID = 446.5                              # 한 단 둘째 문항의 기본 자리(기말 스캔 2쪽: 6번 451.5, 8번 450.2)
BOT = 772.0                              # 문항이 내려올 수 있는 끝(본문 틀 아랫선 782.4, 가운데 세로줄 끝 767.2)
GAP = 26.0                               # 문항 사이 최소 풀이 공간
PAGES = getattr(C, 'PAGES', None)

CIRC = '①②③④⑤'

HB_SX_BOX = 0.955   # 상자(제시문·보기) 안 글 장평(스캔: 글자 간격 8.6pt)
HB_SX = 0.93    # 본문 바탕 글꼴 장평(2026-2 중간 인공지능 수학 스캔: 9pt 글자 높이 그대로, 글자 간격·폭 93.5%)

def font_css():
    f = lambda n: 'file://' + os.path.join(FONTS, n)
    sys.path.insert(0, ENG); from hscale import scaled_font
    hb = os.path.basename(scaled_font(os.path.join(FONTS, 'hbatang_web.ttf'), HB_SX))
    hb2 = os.path.basename(scaled_font(os.path.join(FONTS, 'hbatang_web.ttf'), HB_SX_BOX))
    return f"""
@font-face{{font-family:'MJ';src:url('{f('9Btx3DZF0dXLMZlywRbVRNhxy1Lr.ttf')}')}}
@font-face{{font-family:'MJ';src:url('{f('9Bty3DZF0dXLMZlywRbVRNhxy2pXV1A0.ttf')}');font-weight:700}}
@font-face{{font-family:'GL';src:url('{f('gulim_web.ttf')}')}}
@font-face{{font-family:'HB';src:url('{f(hb)}')}}
@font-face{{font-family:'HBB';src:url('{f(hb2)}')}}
@font-face{{font-family:'HB0';src:url('{f('hbatang_web.ttf')}')}}
@font-face{{font-family:'HCRB';src:url('{f('hcrbatang.ttf')}')}}
@font-face{{font-family:'HCRD';src:url('{f('hcrdotum.woff')}')}}
@font-face{{font-family:'FS';src:url('file:///usr/share/fonts/truetype/freefont/FreeSans.ttf')}}
@font-face{{font-family:'HYEQ';src:url('{f('hyhwpeq_web.ttf')}')}}
@font-face{{font-family:'TN';src:url('{f('buE4poGnedXvwgX8.ttf')}')}}
@font-face{{font-family:'TN';src:url('{f('buE2poGnedXvwjX-fmE.ttf')}');font-style:italic}}
@font-face{{font-family:'TN';src:url('{f('buE1poGnedXvwj1AW0Fp.ttf')}');font-weight:700}}
@font-face{{font-family:'TN';src:url('{f('buEzpoGnedXvwjX-Rt1s0Co.ttf')}');font-weight:700;font-style:italic}}
"""

CSS = r"""
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;background:transparent}
body{font-family:'HB','MJ','GL',serif;font-size:9pt;line-height:1.78;color:#000;word-break:keep-all}
.pg{width:595pt;height:842pt;position:relative;page-break-after:always;overflow:hidden}
.pg:last-child{page-break-after:auto}
.blk{position:absolute;width:var(--w)}
.katex{font-size:1.0em;margin:0 1.6pt;white-space:nowrap}
.katex-display>.katex{margin:0}
.katex .text,.katex .text *{font-family:'HB'!important;font-style:normal}
.katex-display{margin:2pt 0 2.5pt;padding-left:24pt}
.katex-display>.katex{text-align:left}.katex,.katex *{text-align-last:auto}.katex .mfrac>span>span{text-align:center;text-align-last:center}
.dw .katex-display{padding-left:0}
.q{text-align:justify;position:relative;padding-left:0;word-spacing:1.8pt}
.q .katex{word-spacing:0}
.q .katex .mspace{margin-right:0.17em!important}
.jl{display:block;text-align:left;text-align-last:left;white-space:nowrap}
.ptr{text-align:right}
.ul{text-decoration:underline;text-decoration-thickness:.6pt;text-underline-offset:8pt;text-decoration-skip-ink:none}
.qh{}.qh .n,.qt .n{display:inline-block;text-indent:0;vertical-align:baseline;font-family:'HB';font-weight:700;font-style:italic;font-size:10pt;letter-spacing:-.2pt}
.qt{text-align:justify}.qr{text-align:justify}
.pt{white-space:nowrap}
.ch .c{font-family:'GL'}
.ch{display:flex;flex-wrap:wrap;align-items:baseline;margin-top:1pt;margin-left:0;clear:both}
.ch>span{width:50pt;white-space:nowrap}
.ch.g>span{width:77pt}
.cond{border:.6pt solid #000;padding:2pt 6pt 2pt 6pt;margin:4pt 0 4pt 0;clear:both;text-align:left;line-height:1.5}
.nw{white-space:nowrap}
.ci{display:flex;align-items:baseline;margin:0}.ci .ck{flex:none;width:22.4pt}.cit{flex:1;min-width:0;text-align:justify}.cond>div:not(.ci){text-align:justify}
.bit{flex:1;min-width:0;text-align:justify}
.bogi{min-inline-size:0;border:.6pt solid #000;margin:4pt 0 4pt 0;padding:1pt 6pt 4pt;clear:both}
.bogi legend{margin:0 auto;padding:0 3pt;font-family:'HB';font-size:9pt;line-height:1}
.bogi{line-height:1.62;padding-top:3pt!important}.bit.br{white-space:normal!important;overflow:visible!important;text-align:left}
.bi{display:flex;gap:3pt;margin:1pt 0;text-align:left;align-items:baseline}.bi .bk{flex:none}
.fig{text-align:center;margin:4pt 0}
/* 2026-2 중간 8쪽 실측(2026-11-07): 서답형 글줄은 한 줄 35px(13.6pt), 소문항 (1)(2)(3) 사이만 39px — 소문항마다 위로 1.5pt 띄움 */
.sub{margin:1.5pt 0 0;text-align:justify;line-height:13.6pt}
.s1 .q,.s2 .q{line-height:13.6pt}
.sec{padding-top:3.3pt}.sec .h{font-family:'GL';font-size:11.5pt;line-height:13pt;margin-bottom:2.1pt;-webkit-text-stroke:.15pt #000}
.sec .d{font-family:'GL';font-size:9pt;line-height:11.25pt;-webkit-text-stroke:.1pt #000}
.sec hr{border:0;border-top:1.4pt solid #000;margin:7.3pt 0 12.7pt}
.slab{font-family:'HB';font-weight:700;font-style:italic;font-size:11pt}
.end{text-align:center}
.sech{font-family:'HCRB';font-size:13pt;line-height:16pt;-webkit-text-stroke:.2pt #000;padding-top:2pt}
.secr{border:0;border-top:1.4pt solid #000;margin:8pt 0 5.7pt}
.sh{font-family:'HCRB';font-size:13pt;line-height:16pt;-webkit-text-stroke:.35pt #000;margin:0 0 3pt}
.endx{position:absolute;left:-.8pt;width:100%;text-align:center}
.endx .a{font-family:'HB','FS';font-size:23pt;line-height:28pt;letter-spacing:-1.1pt;white-space:nowrap;-webkit-text-stroke:.32pt #000;transform:translateX(-2.85pt)}
/* 끝맺음 이모티콘: 가장 최근 시험(2026-2 중간) 스캔에서 따서 벡터로 그린 것(fonts/end_emo.svg, 저장소 밖). 없으면 글자로 */
.endx .emo{width:70.5pt;height:19.07pt;margin-left:13.4pt;vertical-align:-2.6pt}
.endx .em{font-size:19.8pt;margin-left:10.4pt;letter-spacing:-.6pt}
.endx .b{font-family:'HB';font-size:14pt;line-height:19.4pt;letter-spacing:-.9pt;word-spacing:.9pt;-webkit-text-stroke:.14pt #000}
.end .a{font-size:24pt;letter-spacing:1pt}
.end .b{font-size:14pt;line-height:1.75;margin-top:6pt}
.tot{text-align:right}

/* ---- 인공지능 수학 (2026-2 중간 실제 문항 사진에서 맞춤) ---- */
.ch>span{width:50.4pt}
.ch.g>span{width:84pt}                       /* ㄱㄴㄷ·짧은 낱말: ①②③ / ④⑤ (사진 1·6·16번: 단 너비의 1/3 간격) */
.ch.h>span{width:126pt}                      /* 2+2+1 */
.ch.l{display:block}
.ch.l>span{display:flex;width:100%;white-space:normal;text-align:justify;align-items:baseline}   /* 긴 선지 한 줄에 하나(사진 4·10번) */
.ch.l>span>.c{flex:none;width:13.2pt}.ch.l>span>.ct{flex:1;min-width:0}
.ch .ct{white-space:nowrap}.ch.l .ct{white-space:normal}
.ptr{text-align:right;line-height:inherit}
.bx{border:.6pt solid #000;padding:3pt 7pt 3.5pt;margin:5pt 0 6pt;line-height:1.45;text-align:justify;clear:both}   /* 제시문 상자(사진 1번) */
.gt{border-collapse:collapse;margin:5pt 0 6pt;width:100%;line-height:1.42}
.gt td,.gt th{border:.6pt solid #000;padding:2.5pt 6pt;font-weight:400;text-align:left;vertical-align:middle}
.gt th{text-align:center}                    /* 사진 12·16번: 왼쪽 이름 칸은 가운데, 내용 칸은 왼쪽 맞춤, 바탕색 없음 */
.gt.c td{text-align:center}
.ctr{text-align:center;margin:3pt 0}
.sa .slab{font-family:'HB';font-weight:700;font-style:italic;font-size:10.5pt;letter-spacing:-.2pt}
.sa .sub{line-height:inherit;margin-top:6pt}
.q{word-spacing:1.2pt}   /* 스캔: 낱말 사이가 글꼴 기본 공백보다 1.2pt 넓음 */
/* 2026-2 중간 인공지능 수학 스캔 실측: 본문은 양끝 맞춤 없이 왼쪽 맞춤(줄 끝 들쭉날쭉), 번호 다음 줄부터 5.4pt 들여씀,
   본문 줄 간격 16.3pt, 선지 줄 간격 14.4pt, 상자·선지는 들여쓴 자리(번호 +4.5pt)에서 시작 */
.qt{text-align:left;padding-left:5.4pt;text-indent:-5.4pt;line-height:14.4pt}   /* 줄 간격 160%: 둘째 줄부터 14.4pt, 첫 줄은 큰 번호 글자 때문에 16.5pt */
.qt>*{text-indent:0}
.qt .n{font-size:10.8pt!important;letter-spacing:0!important;line-height:16.6pt;padding-bottom:1.5pt}
.ch{margin-left:4.2pt;margin-top:7.6pt;line-height:14.4pt;font-family:'HB0','MJ','GL',serif}   /* 선지 글은 장평 100%(글자 간격 9pt) */
.bx,.bogi,.gt{font-family:'HBB','MJ','GL',serif}
.q .katex{margin:0 .6pt}
.cs .arraycolsep{width:1.5pt!important}   /* 경우 나누기: 값과 조건 사이 3pt */
.q .katex-display{padding-left:17.5pt;margin:10.5pt 0 10.5pt}
.ch .c{display:inline-block;width:14.25pt}
.ch>span{width:48.8pt}
.ch.g>span{width:83.75pt}.ch.g>span:nth-child(3n+1){width:78.25pt}.ch.g>span:nth-child(3n){width:auto}
.ch.l>span{text-align:left;padding-right:8pt}.ch.l>span>.c{width:13.75pt}
.bx{margin:10.6pt 3.6pt 12.15pt -1.6pt;padding:4.1pt 8pt 3.45pt 5.95pt;line-height:13.6pt;text-align:left;border-width:.5pt}
.ul2{text-decoration:underline;text-decoration-thickness:.5pt;text-underline-offset:2.2pt}
"""

_BLK = re.compile(r'\\\]|</div>|<div[^>]*>|</fieldset>|<fieldset[^>]*>|<legend>.*?</legend>|<br>')

try:   # 줄별 너비(pt): 원본 스캔에서 그 줄의 오른쪽 끝을 재어 만든 값 (measure_jl.py)
    JLW = json.load(open(os.path.join(HERE, 'jlw.json')))
except FileNotFoundError:
    JLW = {}

MEASURE = False   # True: 1차 렌더(어절 폭 측정용)
JUSTIFY = False   # 인공지능 수학 실제 시험지는 양끝 맞춤 없음(줄 끝 들쭉날쭉) → 줄바꿈은 브라우저(한글 프로그램처럼 앞에서부터 채움)
BREAKS = {}       # key -> 줄을 끊을 공백 위치(문자열 오프셋) 목록 (autobreak로 계산)
COLW = 251.5      # 줄 너비(pt) 기본값
WIDTH = {}        # key -> 그 문단의 실제 너비(pt) (측정값)
SHRINK = 0.6      # 줄에 다음 어절을 붙일 때 공백을 최대 이만큼 줄일 수 있음(0.6 = 원래 폭의 40%까지)
_TOK = re.compile(r'\\\([\s\S]+?\\\)|\\\[[\s\S]+?\\\]|<[^>]+>|⏎| ')

def spaces(h):
    """최상위(상자·그림 밖) 본문의 '끊을 수 있는 공백' 위치, 문단(run) 시작·끝 위치"""
    out, run, depth, inl = [], 0, 0, 0
    starts, ends = {0: 0}, {}
    for m in _TOK.finditer(h):
        t = m.group(0)
        if t.startswith('\\['):
            if depth == 0: ends[run] = m.start(); run += 1; starts[run] = m.end()
        elif t.startswith('<'):
            name = re.match(r'</?\s*(\w+)', t)
            name = name.group(1).lower() if name else ''
            if name in ('div', 'fieldset'):
                if t.startswith('</'):
                    depth -= 1
                    if depth == 0: run += 1; starts[run] = m.end()
                else:
                    if depth == 0: ends[run] = m.start()
                    depth += 1
            elif name == 'br':
                if depth == 0: ends[run] = m.start(); run += 1; starts[run] = m.end()
            elif name in ('span', 'u', 'b', 'i', 'sup', 'sub') and not t.endswith('/>'):
                inl += -1 if t.startswith('</') else 1
        elif t == ' ' and depth == 0 and inl == 0:
            out.append((run, m.start()))
    ends.setdefault(run, len(h))
    return out, starts, ends

def mark(h, key):
    sp, starts, ends = spaces(h)
    ins = {}
    for r, st in starts.items():
        ins.setdefault(st, []).append(f'<i class="mk" data-r="{key}#{r}" data-i="-1" data-t="s"></i>')
    for r, en in ends.items():
        ins.setdefault(en, []).insert(0, f'<i class="mk" data-r="{key}#{r}" data-i="-1" data-t="e"></i>')
    for n, (r, off) in enumerate(sp):
        if h[off + 1:].startswith('\\('):          # 수식 바로 앞 공백: 이 자리에서는 줄을 바꾸지 않음(줄이 수식으로 시작하지 않게)
            NOBRK.setdefault(key, set()).add(n)
        ins.setdefault(off, []).append(f'<i class="mk" data-r="{key}#{r}" data-i="{n}" data-t="b"></i>')
        ins.setdefault(off + 1, []).append(f'<i class="mk" data-r="{key}#{r}" data-i="{n}" data-t="a"></i>')
    out, last = [], 0
    for off in sorted(ins):
        out.append(h[last:off]); out.append(''.join(ins[off])); last = off
    out.append(h[last:])
    return ''.join(out)

def jl(h, key=''):
    """'⏎' = 줄바꿈 위치. 그 줄은 단 너비까지 양끝 맞춤(넘치면 낱말 간격을 줄임)."""
    if MEASURE:
        return mark(h, key)
    if key in BREAKS:
        sp, _, ends = spaces(h)
        ed = []
        for g in BREAKS[key]:
            if isinstance(g, tuple): ed.append((ends[g[1]], 'ins', None))
            else: ed.append((sp[g][1], 'rep', g))
        rag = [g in RAGGED.get(key, ()) for _, _, g in sorted(ed)]
        for off, how, _ in sorted(ed, reverse=True):
            h = h[:off] + '⏎' + h[off + (1 if how == 'rep' else 0):]
    else:
        rag = []
    parts = h.split('⏎')
    out = []
    for p in parts[:-1]:
        i = max([m.end() for m in _BLK.finditer(p)] or [0])
        k = f'{key}.{len(out)}'
        w = JLW.get(k) or (WIDTH.get(key, COLW) if key in BREAKS else None)
        if len(out) < len(rag) and rag[len(out)]: w = None
        st = (f'width:{w:.1f}pt;text-align-last:justify;' if w else '') + JLSTYLE.get(k, '')
        st = f' style="{st}"' if st else ''
        out.append(p[:i] + f'<span class="jl" data-id="{k}"{st}>{p[i:].lstrip()}</span>')
    return ''.join(out) + parts[-1]

RAG_PT = 2.5     # 공백 하나당 2.5pt 넘게 벌어질 줄은 양끝 맞춤하지 않고 오른쪽을 비움
RAGGED = {}
MATHPEN = 120.0  # 수식으로 시작하는 줄 벌점(공백당 약 11pt 벌어짐과 같음)
NOBRK = {}       # 키별: 줄을 바꾸면 안 되는 공백 번호(바로 뒤가 수식)

def autobreak(mk):
    """측정한 어절 폭으로 줄 끊을 위치 결정 (문단 전체 최적화).
    1) 줄 수를 가장 적게, 2) 그 안에서 줄마다 벌어지는 간격(공백 하나당 늘어나는 폭)의 제곱합이 최소가 되도록.
    다음 어절은 공백을 원래 폭의 (1-SHRINK)까지 줄여서라도 들어가면 앞줄에 붙일 수 있음."""
    from collections import defaultdict
    R = defaultdict(lambda: {'s': None, 'e': None, 'b': {}, 'a': {}})
    for m in mk:
        d = R[m['r']]
        if m['t'] in 'se':
            d[m['t']] = m['x']
            if m['t'] == 's' and m.get('w'): d['w'] = m['w']
        else: d[m['t']][m['i']] = m['x']
    br = defaultdict(list)
    INF = float('inf')
    for rk, d in R.items():
        key = rk.split('#')[0]
        gaps = sorted(d['b'])
        if not gaps or d['s'] is None or d['e'] is None: continue
        W = d.get('w') or COLW; WIDTH[key] = W
        # 어절 k의 [시작, 끝]: 0번은 run 시작~첫 공백, k번은 공백 k-1 뒤~공백 k 앞(마지막은 run 끝)
        st = [d['s']] + [d['a'][g] for g in gaps]
        en = [d['b'][g] for g in gaps] + [d['e']]
        sp = [d['a'][g] - d['b'][g] for g in gaps]
        n = len(st)
        def cost(i, j, last):     # 어절 i..j 한 줄
            nat = en[j] - st[i]; S = sum(sp[i:j]); k = j - i
            if nat - SHRINK * S > W: return INF
            if last and nat <= W: return 0.0
            adj = W - nat
            if k == 0: return 1e4 if adj > 40 else (adj / 4) ** 2
            per = adj / k
            return (per ** 2) if per >= 0 else (per ** 2) * 0.5
        nob = NOBRK.get(key, set())
        for strict in (True, False):           # 2026-11-28: '수식 앞에서 끊지 않기'를 벌점(MATHPEN)으로 바꿈 — 지키려다 앞줄이 크게 비는 일(13회 9·10번 '두 / 곡선 y=…')을 막음
            best = [(INF, INF, -1)] * (n + 1)   # (줄 수, 비용, 앞 끊는 위치)
            best[0] = (0, 0.0, -1)
            for j in range(1, n + 1):
                for i in range(j - 1, -1, -1):
                    if en[j - 1] - st[i] > W * 2.2: break
                    c = cost(i, j - 1, j == n)
                    if c != INF and i > 0 and gaps[i - 1] in nob: c += MATHPEN
                    if c == INF or best[i][0] == INF: continue
                    cand = (best[i][0] + 1, best[i][1] + c, i)
                    if cand[:2] < best[j][:2]: best[j] = cand
            if best[n][0] != INF: break
        cuts, j = [], n
        while j > 0:
            i = best[j][2]
            if i > 0: cuts.append(gaps[i - 1])   # 어절 i 앞의 공백에서 줄바꿈
            if j < n:                            # 어절 i..j-1 줄(마지막 줄 제외)이 너무 벌어지면 왼쪽 정렬
                k = j - 1 - i; adj = W - (en[j - 1] - st[i])
                if k == 0 or adj / k > RAG_PT: RAGGED.setdefault(key, set()).add(gaps[j - 1])
            j = i
        br[key] += sorted(cuts)
        li = best[n][2]                          # 마지막 줄이 단보다 넓으면(공백을 줄여야 들어가면) 그 줄도 압축 대상으로
        if en[n - 1] - st[li] > W:
            br[key].append(('E', int(rk.split('#')[1])))
    return br

# 디스플레이 수식 왼쪽 여백(pt): 원본 스캔 실측 (measure_dm.py)
DPAD = {}

# 조건 상자 줄 간격 등(원본 실측)
CONDST = {}
# 줄별 추가 스타일(원본 실측: 키 큰 수식 뒤 줄 간격 등)
JLSTYLE = {}

def dpad(body, key):
    cnt = [0]
    def rep(m):
        k = f'{key}.{cnt[0]}'; cnt[0] += 1
        return f'<div class="dw" style="padding-left:{DPAD[k]}pt">{m.group(0)}</div>' if k in DPAD else m.group(0)
    return re.sub(r'\\\[[\s\S]+?\\\]', rep, body)

def _match_close(h, i, tag):
    """h[i:]가 <tag ...>로 시작할 때, 짝이 맞는 </tag>의 시작 위치"""
    d = 0
    for m in re.finditer(rf'<(/?){tag}\b[^>]*>', h[i:]):
        d += -1 if m.group(1) else 1
        if d == 0: return i + m.start()
    return len(h)

def boxes(h, key):
    """조건 상자 (가)(나)…·보기 ㄱㄴㄷ 안의 글도 본문처럼 줄바꿈 계산·양끝 맞춤"""
    out, i, n = [], 0, 0
    pat = re.compile(r'<div class="ci"><span class="ck">[^<]*</span>|<div class="cond">\s*<div>|(?<=</div>)<div>(?=[^<]*?[가-힣])|<div class="bi"><span class="bk">[^<]*</span><span>')
    while True:
        m = pat.search(h, i)
        if not m: out.append(h[i:]); break
        t = m.group(0)
        if t.endswith('<span>'):          # 보기 항목
            a = m.end(); b = _match_close(h, a - 6, 'span')
            # 실제 시험지(2025 2학기 중간 9번·기말 12번): 보기 항목은 양끝 맞춤 없이 왼쪽 정렬, 낱말 간격은 본문 그대로(줄이지 않음)
            out.append(h[i:a - 6] + '<div class="bit br">' + h[a:b] + '</div>'); i = b + 7
        elif t.startswith('<div class="ci">'):
            a = m.end(); b = _match_close(h, m.start(), 'div')
            out.append(h[i:a] + '<div class="cit">' + jl(h[a:b], f'{key}.c{n}') + '</div>')
            i = b
        else:                              # 이름표 없는 상자 줄
            a = m.end(); b = _match_close(h, a - 5, 'div')
            out.append(h[i:a] + jl(h[a:b], f'{key}.c{n}')); i = b
        n += 1
    return ''.join(out)

FIGSCALE = 0.92   # 그림 축척(모든 그림 같은 비율)
PTR = set()       # 배점이 줄 끝에 안 들어가 다음 줄 오른쪽 끝으로 보낸 문항 키 (자동)

def _plain(c):
    t = c[2:] if c.startswith('T:') else c
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\\\(|\\\)|\\[a-zA-Z]+|[{}_^]', '', t)
    return t

def choice_mode(n, ch):
    """선지 배치. 실제 시험지(2026-2 중간 인공지능 수학 사진): 짧은 수는 한 줄 다섯, ㄱㄴㄷ·짧은 낱말은 3+2,
    조금 긴 것은 2+2+1, 문장·부등식처럼 긴 것은 한 줄에 하나(둘째 줄은 ① 뒤 글자에 맞춤)."""
    if n in CHL: return CHL[n]
    L = max(len(_plain(c)) for c in ch)
    if L <= 3: return 'r'
    if L <= 9: return 'g'
    if L <= 17: return 'h'
    return 'l'

CASES_STRETCH = 0.92   # 한글 수식 편집기의 경우 나누기(cases)는 KaTeX보다 줄 간격·칸 간격이 좁음(스캔 5·9번)

def hwp_math(h):
    """경우 나누기(cases)를 한글 수식처럼 촘촘하게: KaTeX cases는 줄 간격 1.2배·칸 사이 1em으로 고정이라
    array로 바꾸고, 감싼 div(.cs)에서 칸 사이를 CSS로 줄임"""
    def arr(m):
        return r'\left\{\def\arraystretch{%g}\begin{array}{ll}' % CASES_STRETCH + m.group(1) + r'\end{array}\right.'
    def disp(m):
        t = m.group(0)
        if r'\begin{cases}' not in t: return t
        return '<div class="cs">' + re.sub(r'\\begin\{cases\}([\s\S]*?)\\end\{cases\}', arr, t) + '</div>'
    return re.sub(r'\\\[[\s\S]+?\\\]', disp, h)

def q_html(n):
    pt, body, ch = Q[n]
    body = hwp_math(body)
    body = dpad(body, f'Q{n}')
    def _fw(m):
        f = os.path.join(HERE, m.group(1))
        try: w = float(re.search(r'width="([\d.]+)pt"', open(f).read(600)).group(1))
        except Exception: return m.group(0)
        return f'<img src="{m.group(1)}" style="width:{min(w * FIGSCALE, 235):.1f}pt">'
    body = re.sub(r'<img src="(fig_[^"]+\.svg)" style="width:[\d.]+pt">', _fw, body)
    if n in CONDST: body = body.replace('<div class="cond">', f'<div class="cond" style="{CONDST[n]}">')
    P = f'[{pt:.1f}점]'
    if f'Q{n}' in PTR and '{PT}' in body:
        body = body.replace('{PT}', f'<div class="ptr">{P}</div>')
    body = body.replace('{PTR}', f'<div class="ptr">{P}</div>')
    body = body.replace('⏎{PT}', f'⏎<span class="pt">{P}</span>')
    body = body.replace('{PT}', f' <span class="pt">{P}</span>')
    mode = choice_mode(n, ch)
    w = CHW.get(n)
    chs = ''.join(f'<span{f" style=width:{w}pt" if w else ""}><span class="c">{CIRC[i]}</span><span class="ct">' + (c[2:] if c.startswith('T:') else f'\\({c}\\)') + '</span></span>' for i, c in enumerate(ch))
    body = body.replace('<legend>&lt;보 기&gt;</legend>', '<legend>&lt;<span style="padding:0 .55em">보<span style="display:inline-block;width:1.8em"></span>기</span>&gt;</legend>')
    body = boxes(body, f'Q{n}')
    F = NUMW[0] if n < 10 else NUMW[1]   # 번호+간격 폭
    return (f'<div class="q"><div class="qt">{jl(f"<span class=n style=width:{F}pt>{n}.</span>" + body, f"Q{n}")}</div>'
            f'<div class="ch {mode}"{f" style=margin-top:{CHM[n]}pt" if n in CHM else ""}>{chs}</div></div>')

def sa_html(n):
    """단답형 n. (실제 사진: '단답형 1.' 굵은 기울임 이름표가 발문 첫 줄 앞에 붙고, 소문항 (1)(2)는 왼쪽 선에서 시작,
    배점은 소문항 끝 [2점]·[각 2점]. 소문항 사이는 답 쓸 자리를 띄움)"""
    item = SA[n]
    body, subs = item[0], item[1]
    gap = item[2] if len(item) > 2 else 30
    lab = f'<span class="slab">단답형 {n}.</span> '
    if not subs:
        body = body.rstrip() + '{PT}'
    P = item[3] if len(item) > 3 else None
    if '{PT}' in body:
        body = body.replace('{PT}', f' <span class="pt">[{P}]</span>' if P else '')
    body = boxes(body, f'S{n}')
    sh = ''.join(f'<div class="sub" style="margin-top:{gap if i else 6}pt">{jl(f"({i+1}) {t} <span class=pt>[{p}]</span>", f"S{n}-{i+1}")}</div>'
                 for i, (t, p) in enumerate(subs))
    return f'<div class="sa"><div class="q"><div class="qt">{jl(lab + body, f"S{n}")}</div></div>{sh}</div>'

def sec_html():
    tot = META.get('short_total', 20)
    return f'<div class="sech">&lt;단답형 문제 – {tot}점&gt;</div><hr class="secr">'

def end_html():
    ns, nt = len(Q), len(SA)
    a, b = META.get('sel_total', 80), META.get('short_total', 20)
    return ('<div class="endx" style="top:0"><div class="a">수고하셨습니다<span class="em">(ᐢ.꒳.ᐢ)ꕤ</span></div>'
            f'<div class="b" style="margin-top:6.4pt"><span style="position:relative;left:-.8pt">선택형 {ns}문제 = {a:g}점</span><br>'
            f'<span style="word-spacing:.3pt">단답형&nbsp;&nbsp;{nt}문제 = {b:g}점</span></div></div>')

END_H = 62.0      # 끝맺음 글의 높이(pt)

def block(key):
    if key.startswith('Q'): return q_html(int(key[1:]))
    if key.startswith('S') and key[1:].isdigit(): return sa_html(int(key[1:]))
    if key == 'SEC': return sec_html()
    if key == 'END': return end_html()

def nobreak(h):
    return re.sub(r'(\\\((?:(?!\\\)).)+?\\\))([^\s<\\(]+)', r'<span class="nw">\1\2</span>', h)

MCSS = ('.qt,.sa .q{white-space:nowrap}.qt .cond,.qt .bogi,.qt .fig,.qt .bx,.qt .gt,.qt .ptr{white-space:normal}'
        '.cit,.cond>div,.bit{white-space:nowrap;overflow:hidden}')

def keys():
    ks = [f'Q{n}' for n in sorted(Q)]
    if SA: ks += ['SEC'] + [f'S{n}' for n in sorted(SA)]
    return ks + ['END']

def pages_html(pages):
    out = []
    for L, R in pages:
        h = '<div class="pg">'
        for x, col in [(LX, L), (RX, R)]:
            for key, y in col:
                h += f'<div class="blk" data-k="{key}" style="left:{x}pt;top:{y}pt;--w:{LW if x == LX else RW}pt">{block(key)}</div>'
        out.append(h + '</div>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file://{KATEX_CSS}">'
            f'<style>{font_css()}{CSS}{MCSS if MEASURE else ""}</style></head><body>{nobreak("".join(out))}</body></html>')

def measure_pages():
    """높이를 재려고 블록마다 한 쪽씩(같은 단 너비) 놓는 배치"""
    return [([(k, TOP)], []) for k in keys()]

def layout(H):
    """블록 높이 H(key->pt)로 쪽 배치. 실제 시험지처럼: 단 맨 위(1쪽 왼쪽은 안내문 아래)에서 시작,
    한 단에 둘이 들어가면 둘째는 MID 또는 앞 문항 끝+GAP 중 아래, 안 들어가면 다음 단.
    단답형 머리(SEC)는 단답형 1과 붙여 둠. 끝맺음(END)은 마지막 단의 아래쪽."""
    cols = []   # [(page, side, [(key, y)])]
    def new_col():
        i = len(cols); pg, side = divmod(i, 2)
        cols.append([((MID_P1TOP if notice_kind() == 'mid' else P1TOP) if i == 0 else TOP), []]); return cols[-1]
    col = new_col()
    ks = keys()
    i = 0
    while i < len(ks):
        k = ks[i]
        if k == 'END':
            y0 = col[1][-1][2] + GAP if col[1] else col[0]
            y = max(y0, BOT - END_H - 70)
            if y + END_H > BOT + 8: col = new_col(); y = max(col[0], 600)
            col[1].append((k, y, y + END_H)); i += 1; continue
        h = H[k]
        unit = [k]
        if k == 'SEC': unit = [k, ks[i + 1]]; h = H[k] + H[ks[i + 1]]
        if not col[1]:
            y = col[0]
        else:
            first_top = col[1][0][1]; prev_bot = col[1][-1][2]
            y = prev_bot + GAP
            if len(col[1]) == 1 and first_top <= TOP + 1 and y < MID: y = MID
            if y + h > BOT:
                y2 = prev_bot + GAP           # MID 대신 바로 아래라도 들어가면 그렇게
                y = y2 if y2 + h <= BOT else None
        if y is None or (col[1] and y + h > BOT):
            col = new_col(); y = col[0]
        for u in unit:
            col[1].append((u, y, y + H[u])); y += H[u]
        i += len(unit)
    if len(cols) % 2: cols.append([TOP, []])
    pages = []
    for j in range(0, len(cols), 2):
        pages.append(([(k, y) for k, y, _ in cols[j][1]], [(k, y) for k, y, _ in cols[j + 1][1]]))
    return pages

# ------------------------------------------------------------------ 바탕(원본 PDF) 가공
def find_chars(page, target, ymax=400):
    """target 문자열이 나타나는 글자들의 (rect, origin, size) 반환"""
    out = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                cs = s['chars']; t = ''.join(c['c'] for c in cs)
                i = t.find(target)
                if i >= 0 and s['bbox'][1] < ymax:
                    sel = cs[i:i + len(target)]
                    r = pymupdf.Rect(sel[0]['bbox']) | pymupdf.Rect(sel[-1]['bbox'])
                    out.append((r, sel[0]['origin'], s['size']))
    return out


# 2026-12-21 기말 실제 시험지 1쪽(스캔을 본문 틀에 맞춰 잰 pt 좌표). 중간고사 양식과 달리 6항목·밑줄 있음.
P1_BOX = (46.0, 162.0, 291.4, 360.0)
P1_TITLE = ('<정기고사 준수사항>', 9.4, 166.6)            # 글자, 크기, 기준선
# (기준선 y, 글머리표 여부, [(글, 밑줄)], 양끝 맞춤 여부)
P1_LINES = [
    (180.3, True,  [('아래의 내용을 반드시 읽고 시험에 임하시기 바랍니다!', 0)], False),
    (192.1, True,  [('시험실(교실), 복도, 화장실 등 ', 0), ('시험장(학교) 내 모든 장소', 1)], True),
    (203.7, False, [('에서 휴대폰, 스마트안경, 초소형 카메라, 이어폰, 스마트워', 1)], True),
    (215.3, False, [('치, 태블릿 등 모든 전자기기 소지 및 활용은 중대한 부정', 1)], True),
    (226.9, False, [('행위에 해당하며, 학교 규정에 따라 처벌 받습니다.', 1)], False),
    (239.3, True,  [('시험실에서 배부받은 필기구는 매시간 사용 후 감독교사', 0)], True),
    (250.9, False, [('에게 반납하여야 하며, ', 0), ('반납하지 않는 경우 부정행위 의도', 1)], True),
    (262.5, False, [('를 지닌 것으로 판단하여 학교규정에 따른 처벌을 받습니', 1)], True),
    (274.1, False, [('다.', 1)], False),
    (286.3, True,  [('선택형 답안지에는 반드시 컴퓨터용 사인펜으로 표기해야', 0)], True),
    (297.9, False, [('합니다. 답안을 수정할 경우 답안지를 교체하거나 수정테이', 0)], True),
    (309.4, False, [('프를 사용하기 바랍니다.', 0)], False),
    (321.4, True,  [('시험지 아래쪽에 적힌 총 쪽수를 참조하여 받은 시험지의', 0)], True),
    (332.9, False, [('매수를 확인하기 바랍니다.', 0)], False),
    (345.1, True,  [('정해진 시험 종료 시각을 확인하여 답안지를 미리 작성하', 0)], True),
    (356.0, False, [('기 바랍니다.', 0)], False),
]
P1_TX, P1_TX2, P1_TR, P1_FS = 66.0, 60.2, 287.4, 8.65   # 글머리 뒤 시작, 이어지는 줄 시작, 오른쪽 끝, 글자 크기
P1_ULD = 1.1                                            # 밑줄: 기준선 아래 거리
P1_BUL = (51.0, 59.0)                                   # 글머리표(■) 좌우
P1_NX, P1_NFS = 46.6, 9.25
P1_RULE = (46.5, 288.8, 395.4, 1.44)

def redraw_p1_head(page, gl):
    put = lambda o, t, sz: page.insert_text(o, t, fontname='GL', fontsize=sz, render_mode=2, border_width=0.02)
    x0, y0, x1, y1 = P1_BOX
    page.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=(0, 0, 0), width=0.36)
    t, sz, by = P1_TITLE
    tw = gl.text_length(t, fontsize=sz); cx = (x0 + x1) / 2
    page.draw_rect(pymupdf.Rect(cx - tw / 2 - 3, y0 - 4, cx + tw / 2 + 3, y0 + 4), color=None, fill=(1, 1, 1), width=0)
    put((cx - tw / 2, by), t, sz)
    for by, bul, segs, just in P1_LINES:
        if bul:
            page.draw_rect(pymupdf.Rect(P1_BUL[0], by - 7.0, P1_BUL[1], by + 0.4), color=None, fill=(.25, .25, .25), width=0)
        x = P1_TX if bul else P1_TX2
        # 어절 단위로 나눠 양끝 맞춤, 밑줄 구간은 어절 위치를 따라 그음
        words = []
        for t, ul in segs:
            for w in t.split(' '):
                if w: words.append((w, ul))
        ws = [gl.text_length(w, fontsize=P1_FS) for w, _ in words]
        sp = gl.text_length(' ', fontsize=P1_FS)
        gap = (P1_TR - x - sum(ws)) / (len(words) - 1) if (just and len(words) > 1) else sp
        pos = []
        for (w, ul), wl in zip(words, ws):
            put((x, by), w, P1_FS); pos.append((x, x + wl, ul)); x += wl + gap
        j = 0
        while j < len(pos):
            if pos[j][2]:
                k = j
                while k + 1 < len(pos) and pos[k + 1][2]: k += 1
                page.draw_line((pos[j][0], by + P1_ULD), (pos[k][1], by + P1_ULD), color=(0, 0, 0), width=0.5)
                j = k + 1
            else: j += 1
    n = len(Q)
    note = [(377.0, f'선택형 문제(1~{n}번)의 정답은 반드시', False), (388.0, 'OMR카드에 컴퓨터용 사인펜으로 명확히 표기하시오.', True)]
    for by, t, ul in note:
        put((P1_NX, by), t, P1_NFS)
        if ul:
            page.draw_line((P1_NX, by + 0.9), (P1_NX + gl.text_length(t, fontsize=P1_NFS), by + 0.9), color=(0, 0, 0), width=0.36)
    rx0, rx1, ry, rw = P1_RULE
    page.draw_line((rx0, ry), (rx1, ry), color=(0, 0, 0), width=rw)

# 2026-2 중간 인공지능 수학 실제 시험지 1쪽(정렬 스캔에서 잰 pt). 5항목, 양끝 맞춤 없이 왼쪽 맞춤, 밑줄 없음.
MID_BOX = (45.75, 162.6, 291.0, 306.4)
MID_TITLE = ('<정기고사 준수사항>', 9.1, 127.0, 166.4, 0.953)       # 글, 크기, x, 기준선
MID_FS, MID_HS = 9.1, 0.945
MID_BX, MID_TX, MID_TX2 = 52.94, 67.04, 64.7                   # '■' 원점, 글머리 뒤 글 시작, 이어지는 줄 시작
MID_LINES = [   # (기준선, 글머리표, 글, 낱말 사이 추가 간격 — 스캔에서 줄마다 다름)
    (188.65, True, '아래의 내용을 반드시 읽고 시험에 임하시기 바랍니다.', 1.25),
    (200.65, True, '휴대폰 등 전자기기는 전원을 꺼 가방 속에 넣어야', 1.32),
    (212.15, False, '합니다.', 0),
    (224.1, True, '선택형 답안지에는 반드시 컴퓨터용 사인펜으로', 0.25),
    (235.9, False, '표기해야 합니다. 답안을 수정할 경우 답안지를', 0.45),
    (247.65, False, '교체하거나 수정테이프를 사용하기 바랍니다.', 0),
    (259.15, True, '시험지 아래쪽에 적힌 총 쪽수를 참조하여 받은', 1.29),
    (270.9, False, '시험지의 매수를 확인하기 바랍니다.', 1.08),
    (282.85, True, '정해진 시험 종료 시각을 확인하여 답안지를 미리', 1.33),
    (294.15, False, '작성하기 바랍니다.', 0.7),
]
MID_SEC = (325.3, 12.0, 0.958)                                 # '<선택형 문제 - N점>': 기준선, 크기, 장평
MID_SEC_W = [(45.9, '<', 0.53), (50.41, '선택형', None), (90.47, '문제', None), (118.0, '-', None), (130.2, '{T}점>', None)]   # 스캔의 '<'는 좁은 글꼴
MID_NOTE_W = ([44.43, 73.01, 139.73, 169.56], [44.68, 92.21, 130.69, 177.82, 208.15])   # 안내 두 줄 어절 시작 x
MID_NOTE_H0 = (0.926, 0.954)                                    # 두 줄 첫 어절 장평(스캔에서 좁음)
MID_NOTE = (46.43, [336.95, 347.9], 8.65, 349.75)             # 안내 두 줄: x, 기준선, 크기, 밑줄 y
MID_RULE = (47.0, 288.8, 356.1, 2.25)
MID_P1TOP = 372.7                                              # 1번 첫 줄 글자 위 376.5

def redraw_p1_mid(page, gl):
    put = lambda o, t, sz, hs=1: page.insert_text(o, t, fontname='GL', fontsize=sz, render_mode=2, border_width=0.02,
                                                  morph=(pymupdf.Point(*o), pymupdf.Matrix(hs, 1)))
    x0, y0, x1, y1 = MID_BOX
    page.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=(0, 0, 0), width=0.5)
    t, sz, tx, by, ths = MID_TITLE
    tw = gl.text_length(t, fontsize=sz) * ths
    page.draw_rect(pymupdf.Rect(tx - 4, y0 - 4, tx + tw + 4, y0 + 4), color=None, fill=(1, 1, 1), width=0)
    put((tx, by), t, sz, ths)
    for by, bul, t, ex in MID_LINES:
        if bul: put((MID_BX, by), '■', 9.4)
        x = MID_TX if bul else MID_TX2
        for w in t.split(' '):
            put((x, by), w, MID_FS, MID_HS); x += gl.text_length(w + ' ', fontsize=MID_FS) * MID_HS + ex
    by, sz, hs = MID_SEC
    for x, w, h in MID_SEC_W:
        put((x, by), w.replace('{T}', f"{META.get('sel_total', 80):g}"), sz, h or hs)
    x, bys, sz, uy = MID_NOTE
    for line, by, xs in zip([f'선택형 문제(1~{len(Q)}번)의 정답은 반드시', 'OMR카드에 컴퓨터용 사인펜으로 명확히 표기하시오.'], bys, MID_NOTE_W):
        for i, (w, xw) in enumerate(zip(line.split(' '), xs)): put((xw, by), w, sz, MID_NOTE_H0[bys.index(by)] if i == 0 else 1)
    page.draw_line((xs[0], uy), (xw + gl.text_length(w, fontsize=sz), uy), color=(0, 0, 0), width=0.5)
    rx0, rx1, ry, rw = MID_RULE
    page.draw_line((rx0, ry), (rx1, ry), color=(0, 0, 0), width=rw)

def notice_kind():
    return META.get('notice', 'mid')

FOOT_LOGO = pymupdf.Rect(244.6, 792, 262.6, 812)          # 원본 양식의 동그라미 '고'
# 2026-2 중간 인공지능 수학 스캔(2·7쪽 평균): 가운데 '양정고등학교 <7 - k>'는 8.7pt로 크고 기준선이 2pt 낮음
FOOT_LOGO_DST = pymupdf.Rect(235.46, 792.2, 254.5, 812.5)  # 동그라미는 가로로 약 6% 넓게
FOOT_L = ([49.1, 60.85, 102.6, 136.85, 194.1], 808.55, 8.04, 0.95)   # 왼쪽 글: 어절 시작 x, 기준선, 크기, 장평
FOOT_M = (810.4, 8.7)                                     # 가운데 글: 기준선, 크기
FOOT_CH = [(259.97, '양'), (270.47, '정'), (281.22, '고'), (291.72, '등'), (302.47, '학'), (312.97, '교')]
FOOT_PG = (323.8, 340.7, 349.95)          # '<n', '-', 'k>' 시작 x
FOOT_R = (382.2, 810.2, '무단 복제 및 전재, 상업적 이용을 금지합니다.')

# ---- 머리: 2026-2 중간 인공지능 수학 실제 시험지 스캔(본문 틀에 맞춰 정렬, 4px/pt)에서 잰 값 ----
# 제목 기준선 123.48(양식과 같음). '2'·'학년'은 양식 값과 일치. 과목은 22.8pt 장평 95%, '과'는 과목에 붙음.
TITLE_Y = 123.48
T_SUBJ = (140.0, 22.8, 0.959)         # 과목 이름: 시작 x, 크기, 장평
T_WSP = 3.75                          # 과목 이름 낱말 사이 추가 간격(스캔: '능'→'수' 14pt)
T_GA = (-0.5, 15.0)                    # 과목 끝 → '과' 간격, 크기
T_EXAM = (6.25, 18.5, 0.973)           # '과' 끝 → 시험 이름 간격, 크기, 장평
T_MUN = (6.75, 15.0)                  # 시험 이름 끝 → '문제'
DATE = (453.2, 127.35, 6.96)          # 시행일 뒤 날짜 글: x, 기준선, 크기('시행일'은 양식 글자 그대로)

def title_items():
    """(x, 글, 크기, 장평) 목록: '2학년 인공지능 수학과 중간고사 문제'"""
    gl = pymupdf.Font(fontfile=GULIM)
    subj = META.get('subject', '인공지능 수학'); exam = META.get('exam', '기말고사')
    x, sz, hs = T_SUBJ
    if 'subject_size' in META: sz = META['subject_size']
    xe = x + gl.text_length(subj, fontsize=sz) * hs + T_WSP * subj.count(' ')
    xa = xe + T_GA[0]
    xb = xa + gl.text_length('과', fontsize=T_GA[1]) + T_EXAM[0]
    xc = xb + gl.text_length(exam, fontsize=T_EXAM[1]) * T_EXAM[2] + T_MUN[0]
    words, xs = subj.split(' '), x
    sub = []
    for wd in words:
        sub.append((xs, wd, sz, hs)); xs += (gl.text_length(wd + ' ', fontsize=sz)) * hs + T_WSP
    return [(93.36, '2', 20.04, 1), (104.76, '학년', 15.0, 1)] + sub + [(xa, '과', T_GA[1], 1),
            (xb, exam, T_EXAM[1], T_EXAM[2]), (xc, '문제', T_MUN[1], 1)]

INFO_Y, INFO_FS, INFO_BW, INFO_SX = 143.05, 8.6, 0.016, 1.0

def info_items():
    """정보 줄: 글자 원점 x (스캔의 잉크 왼쪽 − 글리프 왼쪽 여백)"""
    code, unit = str(META.get('code', '')), str(META.get('unit', ''))
    ns, nt = len(Q), len(SA)
    gl = pymupdf.Font(fontfile=GULIM)
    w = lambda t: gl.text_length(t, fontsize=INFO_FS)
    base = [(76.06, '과'), (89.05, '정'), (101.51, ':'), (108.6, '('), (116.23, '2022'), (140.14, '개정'), (161.48, '교육과정'), (199.9, ')'),
            (224.31, '과목코드'), (262.51, ':'), (269.6, '('), (291.15, ')'), (315.18, '이수단위'), (353.51, ':'), (360.6, '('), (377.15, ')'),
            (401.48, '문항수'), (431.35, '('), (438.68, '선택형:'), (485.59, META.get('short_name', '단답형') + ':'), (527.65, ')')]
    if code: base.append((281.25 - w(code) / 2, code))      # 괄호 사이 가운데(스캔 '10' 278.25–286.5)
    if unit: base.append((370.15 - w(unit) / 2, unit))      # 스캔 '3' 368.5–372.75
    base.append((472.0 - (w(str(ns)) - w('16')) / 2, str(ns)))   # 스캔 '16' 472.5–481.25
    base.append((518.4, str(nt)))                          # 스캔 '4' 518.75
    return base

def make_background(npages):
    src = pymupdf.open(TPL)
    doc = pymupdf.open()
    for i in range(npages):
        doc.insert_pdf(src, from_page=0 if i == 0 else 1, to_page=0 if i == 0 else 1)
    date = META.get('date', '2026년 12월    일(   ) -   교시')
    gl = pymupdf.Font(fontfile=GULIM)
    for pn, page in enumerate(doc):
        spn = 0 if pn == 0 else 1
        top = pymupdf.Rect(0, 28, 595, 92.5)
        page.add_redact_annot(pymupdf.Rect(84, 100, 400, 129), fill=(1, 1, 1))
        dt = None
        for r, o, sz in find_chars(page, '2026년 7월 11일(토) - 1교시'):
            page.add_redact_annot(pymupdf.Rect(r.x0, r.y0, 562, r.y1), fill=(1, 1, 1)); dt = (o, sz)
        page.add_redact_annot(pymupdf.Rect(40, 135.0, 558, 143.3), fill=(1, 1, 1))
        page.add_redact_annot(pymupdf.Rect(40, 794, 560, 812), fill=(1, 1, 1))      # 꼬리말 전체 다시 씀
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                              text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        body = [pymupdf.Rect(36, 146.5, 296, 780.5), pymupdf.Rect(299.5, 146.5, 559, 780.5)]
        for r in body + [top]:
            page.add_redact_annot(r, fill=(1, 1, 1))
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,
                              graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
        page.insert_font(fontname='GL', fontfile=GULIM)
        for x, t, sz, hs in title_items():
            page.insert_text((x, TITLE_Y), t, fontname='GL', fontsize=sz, render_mode=2, border_width=0.02,
                             morph=(pymupdf.Point(x, TITLE_Y), pymupdf.Matrix(hs, 1)))
        for x, t in info_items():
            page.insert_text((x, INFO_Y), t, fontname='GL', fontsize=INFO_FS, render_mode=2, border_width=INFO_BW,
                             morph=(pymupdf.Point(x, INFO_Y), pymupdf.Matrix(INFO_SX, 1)))
        page.insert_text(DATE[:2], date, fontname='GL', fontsize=DATE[2], render_mode=2, border_width=0.02)
        if pn == 0:
            (redraw_p1_mid if notice_kind() == 'mid' else redraw_p1_head)(page, gl)
        # 가운데 세로줄(원본 양식 그대로 남아 있음) · 꼬리말
        put = lambda x, y, t, sz, hs=1: page.insert_text((x, y), t, fontname='GL', fontsize=sz, render_mode=2, border_width=0.02,
                                                         morph=(pymupdf.Point(x, y), pymupdf.Matrix(hs, 1)))
        for x, t in zip(FOOT_L[0], '이 시험문제의 저작권은 양정고등학교에 있습니다.'.split()): put(x, FOOT_L[1], t, FOOT_L[2], FOOT_L[3])
        my, ms = FOOT_M
        for x, t in FOOT_CH: put(x, my, t, ms)
        put(FOOT_PG[0], my, f'<{npages}', ms); put(FOOT_PG[1], my, '-', ms); put(FOOT_PG[2], my, f'{pn + 1}>', ms)
        put(FOOT_R[0], FOOT_R[1], FOOT_R[2], 8.04)
        dst = FOOT_LOGO_DST
        page.show_pdf_page(dst, src, spn, clip=FOOT_LOGO)
    return doc

BOX_LW = 0.36  # 양식 박스 선 두께(pt); Chromium은 1px(0.75pt) 미만 테두리를 1px로 올리므로 PDF에서 직접 조정

def thin_boxes(doc):
    """조건/보기 박스(re S 사각형 테두리)의 선 두께를 BOX_LW로 낮춘다."""
    pat = re.compile(rb'(?<=\n)([-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+) re\nS\n)')
    for page in doc:
        for xref in page.get_contents():
            c = doc.xref_stream(xref)
            def rep(m):
                if float(m.group(2)) < 100: return m.group(0)
                return b'q\n%.4f w\n' % (BOX_LW / 0.75) + m.group(1) + b'Q\n'
            n = pat.sub(rep, c)
            if n != c: doc.update_stream(xref, n)

def render(html, name='overlay'):
    open(os.path.join(HERE, f'{name}_src.html'), 'w').write(html)
    subprocess.run(['node', os.path.join(ENG, 'render3.js'), f'{name}_src.html', f'{name}.pdf'], cwd=HERE, check=True)

def build(out_pdf):
    global MEASURE, BREAKS
    RAGGED.clear(); NOBRK.clear(); PTR.clear()
    # 1) 어절 폭 재기 → 줄바꿈 위치
    MEASURE = True
    render(pages_html(measure_pages()), 'measure')
    MEASURE = False
    BREAKS = autobreak(json.load(open(os.path.join(HERE, 'mk.json')))) if JUSTIFY else {}
    # 2) 블록 높이 재기(배점이 혼자 줄을 차지하면 오른쪽 맞춤으로 바꾸고 다시 잼) → 쪽 배치
    for _ in range(2):
        render(pages_html(measure_pages()), 'measure')
        pts = json.load(open(os.path.join(HERE, 'pt.json')))
        new = {p['k'] for p in pts if p['alone'] and p['k'].startswith('Q')} - PTR
        if not new: break
        PTR.update(new)
    H = {b['k']: b['bottom'] - b['top'] for b in json.load(open(os.path.join(HERE, 'blocks.json')))}
    pages = PAGES or layout(H)
    json.dump(pages, open(os.path.join(HERE, 'layout.json'), 'w'), ensure_ascii=False)
    # 3) 최종
    render(pages_html(pages), 'overlay')
    ov = pymupdf.open(os.path.join(HERE, 'overlay.pdf'))
    thin_boxes(ov)
    bg = make_background(len(pages))
    for i, page in enumerate(bg):
        page.show_pdf_page(page.rect, ov, i, overlay=True)
    bg.set_metadata({'title': f"2학년 {META.get('subject', '인공지능 수학')} {META.get('exam', '기말고사')} 문제", 'author': '양정고등학교'})
    bg.subset_fonts()
    bg.save(out_pdf, garbage=4, deflate=True)
    print('쪽 배치:', [[k for k, _ in L] + ['|'] + [k for k, _ in R] for L, R in pages])

if __name__ == '__main__':
    build(sys.argv[1])
