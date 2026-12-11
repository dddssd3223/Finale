# -*- coding: utf-8 -*-
"""원문 모음 해설지(사용자 2026-12-11: '22회 원문 모음 해설지 부록 디자인으로'):
회차에 쓰인 부교재 원본 문항을 시험지 번호 순서로, 해설지 부록의 원본 박스(.ab) + 해설(정답및해설과 같은 꼴)로 싣는다.
사용: python3 srcbook.py <회차 폴더> <출력 PDF>
해설 원고: <회차>/srcbook/items_*.json (srcbook/TASK.md 형식)."""
import os, re, sys, json, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import haeseol2 as H
F = H.F
PARTS = '/home/user/Finale/output/build/부교재_기말/parts'

def src_box(lab, k):
    body, ch = F.I[k][0], F.I[k][1]
    body = re.sub(r'src="(fig_[^"]+)"', lambda m: f'src="file://{PARTS}/{m.group(1)}"', body)
    chs = ('<div class="chs">' + ''.join(f'<span>{H.CIRC[i]} {(x[2:] if str(x).startswith("T:") else chr(92) + "(" + str(x) + chr(92) + ")")}</span>' for i, x in enumerate(ch[:5])) + '</div>') if ch else ''
    src = f'부교재 {k}&nbsp;&nbsp;{F.D[k][1]}'.replace(' · ', ' ')
    return f'<div class="ab"><div class="abh"><span class="chip"><span class="a">원본</span><span class="b">{lab}</span></span><span class="src">{src}</span></div>{body}{chs}</div>'

def answer(k):
    ch, a = F.I[k][1], F.I[k][2]
    if ch:
        for i, x in enumerate(ch[:5]):
            if str(x).replace(' ', '') == str(a).replace(' ', ''): return H.CIRC[i]
    s = str(a)
    return s if '\\(' in s or not re.search(r'[\\^_{}]', s) else f'\\({s}\\)'

def item(lab, k, d):
    h = [f'<div class="it sb">{src_box(lab, k)}<div class="sbh"><span class="a">해설</span><span class="b">{lab}</span></div>']
    h.append(f'<div class="mt"><span class="a">{d.get("method") or "교과서적"}</span><span class="b">해법</span></div>')
    for cb in d.get('concepts') or []:
        h.append(f'<div class="cb"><div class="h"><span>✎ {cb.get("title", "")}</span><span class="k">• {cb.get("kind", "실전 개념")}</span></div><div class="bd">{cb.get("body", "")}</div></div>')
    if d.get('think'): h.append(H.tag('생각의', '시작', 'th') + f'<p>{d["think"]}</p>')
    if d.get('flow'):
        st = ''.join(f'<div class="st"><div class="sh"><span class="s">STEP<b>{i + 1:02d}</b></span><span class="tt">{s.get("title", "")}</span></div><ul>' + ''.join(f'<li>{p}</li>' for p in s.get('points') or []) + '</ul></div>' for i, s in enumerate(d['flow']))
        h.append(f'<div class="flow"><div class="fh"><span class="a">흐름</span><span class="b">정리</span></div>{st}</div>')
    h.append(re.sub(r'<sup>[^<]*</sup>', '', H.cref(d.get('body') or '')))
    if d.get('justify'): h.append('<div class="jt">' + H.tag('논리적', '정당화') + H.cref(d['justify']) + '</div>')
    h.append(f'<div class="an"><span>정답</span>{answer(k)}</div></div>')
    return ''.join(h)

CSS2 = """
.it.sb .ab{margin:0 0 6pt;break-inside:avoid;break-after:avoid;background:#fafbfc}
.it.sb .sbh,.it.sb .mt{break-after:avoid}
.sbh{display:inline-flex;font-family:'NSq';font-size:8pt;font-weight:800;margin:2pt 0 4pt}
.sbh span{padding:0 7pt;line-height:1.7}.sbh .a{background:var(--b);color:#fff}.sbh .b{background:var(--bp);color:var(--bd)}
"""

def build(rdir, out):
    rdir = os.path.abspath(rdir); name = os.path.basename(rdir); c = H.load(rdir)
    D = {}
    for f in sorted(glob.glob(os.path.join(rdir, 'srcbook', 'items_*.json'))):
        for d in json.load(open(f)): D[str(d['n'])] = H.tidy(d)
    rows = [(str(n), f'{n:02d}', c.ITEMS[n]['key']) for n in range(1, 19)] + [('S1', '서답 1', c.SITEMS['S1']['key']), ('S2', '서답 2', c.SITEMS['S2']['key'])]
    miss = [n for n, _, k in rows if k in F.I and n not in D]
    if miss: sys.exit(f'해설 원고 없음: {miss}')
    css = H.CSS.replace('@N@', H.NAN).replace('@F@', H.FONTS) + CSS2
    B = [f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file://{H.KATEX_CSS}"><style>{css}</style></head><body>']
    B.append(f'<div class="apxh"><span class="a">부록</span><span class="b">기말 {name} 원본 문항과 해설</span></div>')
    qa = ''.join(f'<span class="qa"><b>{lab}</b>{answer(k)}</span>' for _, lab, k in rows if k in F.I)
    B.append(f'<div class="apqa" style="break-before:auto;margin-bottom:10pt"><div class="qas">{qa}</div></div>')
    B.append('<div class="cols">' + ''.join(item(lab, k, D[n]) for n, lab, k in rows if k in F.I) + '</div></body></html>')
    sd = os.path.join(rdir, 'srcbook'); src = os.path.join(sd, 'book_src.html')
    open(src, 'w').write(H.fx(H.nodot(''.join(B))))
    body_pdf = os.path.join(sd, 'book_body.pdf'); cover_pdf = os.path.join(sd, 'cover.pdf')
    subprocess.run(['node', os.path.join(HERE, 'haeseol2.js'), src, body_pdf, f'기말 {name} 원문 모음 해설'], check=True)
    cv = H.cover(name, css).replace('정 답 및 해 설', '원 문 모 음 해 설').replace('해설  변형 포인트  출제자의 총평', '에 쓰인 부교재 원본 문항과 해설').replace(f'기말 {name}&nbsp;&nbsp;&nbsp;에 쓰인', f'기말 {name}에 쓰인')
    csrc = os.path.join(sd, 'cover_src.html'); open(csrc, 'w').write(cv)
    subprocess.run(['node', os.path.join(HERE, 'haeseol2.js'), csrc, cover_pdf, '-', 'plain'], check=True)
    import pymupdf
    doc = pymupdf.open(cover_pdf); doc.insert_pdf(pymupdf.open(body_pdf)); doc.save(out, garbage=4, deflate=True)
    os.remove(body_pdf); os.remove(cover_pdf)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
