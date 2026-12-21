# -*- coding: utf-8 -*-
# 31회 18번(외부 문항) 정답 확인: 로더가 읽은 선지·정답 번호와 sympy 계산이 맞는지 본다.
import os, sys, sympy as sp
ns = {'_P': os.path.join(os.getcwd(), 'parts')}
exec(open('parts/p6.py').read(), ns)
it = ns['ITEMS'][18]
x, C = sp.symbols('x C', real=True)
fp = 4 * x * (x - 1) * (x - 5)                       # (다)의 연쇄 1→0→5 에서 얻는 f'
f0 = sp.integrate(fp, x)
assert sp.limit(2 * x * fp / (f0 + C), x, sp.oo) == 8   # (가)
assert fp.subs(x, 1) == 0 and sp.diff(fp, x).subs(x, 1) != 0   # (나) x=1 극값
# (다): f'(-a)=0 인 a(= 0, -1, -5)에서 분자 f'(5a+5) 확인 — a=-5에서만 분자 ≠ 0
bad = [a for a in (0, -1, -5) if fp.subs(x, 5 * a + 5) != 0]
assert bad == [-5], bad
def nroots(c):
    return len(set(sp.nroots(sp.Poly(f0 + c, x), n=30, maxsteps=200)) & set()) if False else len({sp.N(r, 12) for r in sp.real_roots(sp.Poly(sp.nsimplify(f0 + c), x))})
good = [c for c in range(-200, 201) if nroots(c) % 2 == 1]
assert sorted(good) == [-3, 0, 125], good
ans = sum(good)
ch = [sp.nsimplify(c) for c in it['choices']]
assert ch[it['ans'] - 1] == ans == 122, (ch, it['ans'], ans)
print('18번 f(0) 후보', good, '합', ans, '선지 위치', it['ans'])
print('ALL OK')
