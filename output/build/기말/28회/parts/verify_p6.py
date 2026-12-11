# 28회 18번(외부 문항) 검증: 정답 유일성 수치 전수
import numpy as np, sympy as sp, json, os
E = json.load(open('/home/user/Finale/output/build/기말/외부문항/ext18.json'))['28']
x = sp.symbols('x')
def nroots(a, b, t):
    r = set()
    for c in (np.roots([1, a, b - t*t, 0]), np.roots([1, a, b, -t])):
        for z in c:
            if abs(z.imag) < 1e-7: r.add(round(z.real, 6))
    return len(r)
def ok(a, b):
    if not (b > 0 and 3/4 + a + b < 0): return False
    ts = np.concatenate([np.linspace(-3, 3, 6001), [0, 1/np.sqrt(2), -1/np.sqrt(2), np.sqrt(b), -np.sqrt(b)]])
    good = {round(t, 5) for t in ts if nroots(a, b, t) == 2}
    return len(good) == 2
a0, b0 = -np.sqrt(2), 0.5
assert ok(a0, b0), '정답 함수가 조건 불만족'
# 격자 전수: 조건을 만족하는 (a,b)
hits = [(a, b) for a in np.linspace(-4, -0.05, 80) for b in np.linspace(0.05, 4, 80) if ok(a, b)]
assert not hits, f'다른 함수도 성립: {hits[:3]}'
f = x**3 + sp.sqrt(-1*-2)*0 + (-sp.sqrt(2))*x**2 + sp.Rational(1, 2)*x
val = sp.nsimplify(f.subs(x, 2*sp.sqrt(2)))
ch = [sp.sympify(c.replace('\\(', '').replace('\\)', '').replace('\\sqrt{2}', '*sqrt(2)')) for c in E['choices']]
assert sp.simplify(ch[E['ans_no'] - 1] - val) == 0 and sum(sp.simplify(c - val) == 0 for c in ch) == 1
print('ALL OK')
