# -*- coding: utf-8 -*-
# 32회 18번(외부 문항) 정답 확인: 로더 선지·정답 번호와 sympy 계산이 맞는지 본다.
import os, sympy as sp
ns = {'_P': os.path.join(os.getcwd(), 'parts')}
exec(open('parts/p6.py').read(), ns)
it = ns['ITEMS'][18]
x = sp.symbols('x', real=True)
f = (x + 1)**2 * (x - 2) + 2                       # f(0)=0, 최고차항 1
assert f.subs(x, 0) == 0 and sp.expand(f) == x**3 - 3*x
def I(t, n=400):                                    # ∫_{t-3}^{t+3} g
    fl = sp.lambdify(x, f)
    ft = fl(t); h = 6 / n; s = 0
    for k in range(n):
        xx = t - 3 + (k + .5) * h
        s += (fl(2*t - xx) - ft) if xx < t else abs(fl(xx) - ft)
    return s * h
vals = {t / 20: I(t / 20) for t in range(-100, 101)}
assert all(v > -1e-6 for v in vals.values())      # 항상 0 이상
zeros = [t for t, v in vals.items() if v < 1e-5]
assert zeros == [-1.0], zeros
ch = [sp.nsimplify(c) for c in it['choices']]
assert ch[it['ans'] - 1] == f.subs(x, 3) == 18, (ch, it['ans'])
print('18번 적분 0인 t', sorted(set(round(z, 2) for z in zeros)), 'f(3)=18 선지', it['ans'])
print('ALL OK')
