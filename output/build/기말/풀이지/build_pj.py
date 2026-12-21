# -*- coding: utf-8 -*-
"""부교재 원문 풀이 기록지: 시험 범위 263문항, 한 쪽에 한 문항 + 풀이 여백"""
import os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '부교재_기말'))
sys.path.insert(0, os.path.join(HERE, '..', '지침'))
import items_final as W
OUT = set('D33 D34 D37 D39 D41 D49 D50 D51 D52 D57 D58 D60 D63 D65 D67 D68 M65'.split())
CH = {'D': '04 도함수의 활용(1)', 'M': '05 도함수의 활용(2)', 'I': '06 부정적분과 정적분', 'J': '07 정적분의 활용'}
keys = sorted([k for k in W.I if k not in OUT], key=lambda k: ('DMIJ'.index(k[0]), int(k[1:])))
P1="I17 I4 M48 D11 I59 J60 M32 I70 I18 D54 I66 I61".split()
P2="M42 M66 M50 I53 M41 I62 M52 I9 J66 J69 D40 J1 D17".split()
P3="M16 I20 I49 J52 J59 M26 I32 M56 J20 D66 M11 M64 M9".split()
PRI = {**{k:3 for k in P3}, **{k:2 for k in P2}, **{k:1 for k in P1}}
FONTS = os.path.join(HERE, '..', 'fonts')
KCSS = os.path.join(HERE, '..', 'node_modules', 'katex', 'dist', 'katex.min.css')
f = lambda n: 'file://' + os.path.join(FONTS, n)
CSS = f"""
@font-face{{font-family:'HB';src:url('{f('hbatang_web.ttf')}')}}
@font-face{{font-family:'GL';src:url('{f('gulim_web.ttf')}')}}
@font-face{{font-family:'MJ';src:url('{f('9Btx3DZF0dXLMZlywRbVRNhxy1Lr.ttf')}')}}
@font-face{{font-family:'HYEQ';src:url('{f('hyhwpeq_web.ttf')}')}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0}}
body{{font-family:'HB','MJ','GL',serif;font-size:10pt;line-height:1.75;word-break:keep-all;color:#000}}
.pg{{width:595pt;height:842pt;position:relative;page-break-after:always;overflow:hidden}}
.hd{{position:absolute;left:36pt;right:36pt;top:26pt;height:24pt;border-bottom:1.2pt solid #000;font-family:'GL';font-size:9pt;display:flex;align-items:flex-end;padding-bottom:3pt}}
.hd .k{{font-family:'GL';font-size:17pt;font-weight:700;margin-right:10pt;line-height:1}}
.hd .s{{flex:1;color:#333}}.hd .pr{{border:0.8pt solid #000;padding:0 5pt;margin-left:6pt;font-size:8.5pt}}
.hd .no{{color:#555;margin-left:8pt}}
.blk{{position:absolute;left:36pt;top:60pt;width:330pt}}
.q .katex{{font-size:1.02em}}.katex-display{{margin:3pt 0;padding-left:16pt;text-align:left}}.katex-display>.katex{{text-align:left}}
.cond{{border:0.7pt solid #000;padding:3pt 6pt;margin:4pt 0}}.ci{{padding-left:20pt;text-indent:-20pt}}.ck{{display:inline-block;width:20pt;text-indent:0}}
.bogi{{border:0.7pt solid #000;margin:4pt 0;padding:2pt 6pt}}.bogi legend{{font-size:9pt;padding:0 4pt;margin:auto}}.bi{{padding-left:16pt;text-indent:-16pt}}.bk{{display:inline-block;width:16pt;text-indent:0}}
.fig{{text-align:center;margin:4pt 0}}
.ch{{display:flex;flex-wrap:wrap;gap:2pt 14pt;margin-top:5pt}}.ch.g{{display:block}}.ch.g>span{{display:block}}
.sa{{margin-top:5pt;font-family:'GL';font-size:9pt}}
.memo{{position:absolute;left:378pt;top:60pt;width:181pt;border-left:0.5pt dashed #888;padding-left:8pt;font-family:'GL';font-size:7.5pt;color:#666;line-height:1.5}}
.ft{{position:absolute;left:36pt;right:36pt;bottom:20pt;border-top:0.5pt solid #999;font-family:'GL';font-size:7.5pt;color:#666;display:flex;justify-content:space-between;padding-top:2pt}}
"""
CIRC = '①②③④⑤'
def esc_lt(b):  # 본문 텍스트 속 &lt; 유지, 수식 속은 render3가 처리
    return b.replace('src="fig_', 'src="file://' + HERE + '/fig_')
pages = []
for i, k in enumerate(keys, 1):
    body, ch = W.I[k][0], W.I[k][1]
    sec = W.D.get(k, (None, ''))[1]
    if ch:
        g = all(c.startswith('T:') for c in ch)
        chs = ''.join(f'<span>{CIRC[j]} ' + (c[2:] if c.startswith('T:') else f'\\({c}\\)') + '</span>' for j, c in enumerate(ch))
        chs = f'<div class="ch{" g" if g else ""}">{chs}</div>'
    else:
        chs = '<div class="sa">[단답형] 답: ________</div>'
    pr = PRI.get(k, 0)
    prt = f'<span class="pr">우선 {pr}순위</span>' if pr else ''
    pages.append(f'<div class="pg"><div class="hd"><span class="k">{k}</span><span class="s">{CH[k[0]]} · {sec}</span>{prt}<span class="no">{i}/{len(keys)}</span></div>'
                 f'<div class="blk q">{esc_lt(body)}{chs}</div>'
                 f'<div class="memo">메모 (조건 표시·막힌 곳)</div>'
                 f'<div class="ft"><span>부교재 원문 풀이 기록지 · {k}</span><span>풀이 과정·계산을 모두 적을 것 · 스캔 시 머리글({k})이 보이게</span></div></div>')
html = (f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file://{KCSS}"><style>{CSS}</style></head>'
        f'<body>{"".join(pages)}</body></html>')
open(os.path.join(HERE, 'pj_src.html'), 'w').write(html)
out = sys.argv[1]
subprocess.run(['node', os.path.join(HERE, 'render3.js'), 'pj_src.html', out], cwd=HERE, check=True)
print(len(keys), 'pages', sum(1 for k in keys if PRI.get(k)), 'priority')
