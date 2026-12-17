# -*- coding: utf-8 -*-
# 33회 18번(외부 문항) 정답 확인: 로더 선지·정답 번호와 sympy 계산이 맞는지 본다.
import os, sympy as sp
ns = {'_P': os.path.join(os.getcwd(), 'parts')}
exec(open('parts/p6.py').read(), ns)
it = ns['ITEMS'][18]
x = sp.symbols('x', real=True)
p = -x**2 + 2*x + 3
# 점별 최소화: f = max(p, 0) — [0,3]에서 p, [3,4]에서 0
assert sp.solve(p, x) == [-1, 3]
F = sp.integrate(p, (x, 0, 3))                       # ∫_0^4 f
assert F == 9
f = lambda u: sp.Piecewise((p.subs(x, u), u <= 3), (0, True))
# 이음매: g(4)=f(0)-3=0=f(4), g(8)=f(0)-6=-3=g 왼쪽 끝 f(4)-3
assert p.subs(x, 0) - 3 == 0 and p.subs(x, 0) - 6 == -3
tot = F + (F - 3*4) + (sp.integrate(p, (x, 0, 3)) - 6*3)   # [0,4] + [4,8] + [8,11]
ch = [sp.sympify(c.replace('\\(', '').replace('\\)', '')) for c in it['choices']]
assert tot == -3 and ch[it['ans'] - 1] == tot, (tot, ch, it['ans'])
print('18번 ∫_0^11 g =', tot, '선지', it['ans'])
print('ALL OK')
