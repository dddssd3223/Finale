# -*- coding: utf-8 -*-
"""강한 풀이자 2명(claude_strong_a.md, claude_strong_b.md)을 평균 내 claude_strong.md로 합친다(measure.py 입력).
사용: python3 merge_strong.py <측정 폴더>   — 2026-12-03 새 컨테이너에서 저장소로 옮김(전에는 스크래치패드에만 있었음)"""
import sys, os, re
d = sys.argv[1]
def rows(f):
    out = {}
    for l in open(os.path.join(d, f)):
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) >= 5 and c[0].isdigit():
            num = lambda s: float(re.findall(r'[\d.]+', s)[0]) if re.findall(r'[\d.]+', s) else None
            out[int(c[0])] = (c[1], num(c[2]), num(c[3]), num(c[4]))
    return out
A, B = rows('claude_strong_a.md'), rows('claude_strong_b.md')
L = ['# 강한 풀이자 2명 평균', '', '| 번호 | 답 | 예상 시간(분) | 체감 난도(1–10) | 확신도(%) | 비고 |', '|---|---|---|---|---|---|']
for n in sorted(A):
    a, b = A[n], B.get(n, A[n])
    avg = lambda i: (a[i] + b[i]) / 2 if a[i] is not None and b[i] is not None else (a[i] or b[i])
    note = '평균' if a[0] == b[0] else f'답 다름: b={b[0]}'
    L.append(f'| {n} | {a[0]} | {avg(1):.2f} | {avg(2):.2f} | {avg(3):.0f} | {note} |')
open(os.path.join(d, 'claude_strong.md'), 'w').write('\n'.join(L) + '\n')
print(len(A))
