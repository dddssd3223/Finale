# 28회 18번(외부 문항, 경기고 2025-2 기말 17번) 답 확인 — 원문 그대로라 정답 확인만.
import sympy as sp
x = sp.symbols('x', real=True)
a, b = sp.Rational(-1, 4), sp.Rational(1, 64)
L = a*(x**3 - 12*x); R = (x + a)**3 + b
def nd(t):   # |f-t|가 미분 불가능한 점의 개수
    pts = set()
    if L.subs(x, 0) != R.subs(x, 0) or sp.diff(L, x).subs(x, 0) != sp.diff(R, x).subs(x, 0): pts.add(0)   # 꺾인 점(값이 t가 아니어도 f가 미분 불가)
    for piece, cond in ((L, lambda r: r < 0), (R, lambda r: r > 0)):
        for r in sp.Poly(piece - t, x).real_roots():
            if cond(r):
                m = sp.roots(sp.Poly(piece - t, x)).get(r, 1)
                if m % 2 == 1 and sp.diff(piece, x).subs(x, r) != 0: pts.add(sp.nsimplify(r))
    return len(pts)
good = [t for t in [sp.Rational(k, 256) for k in range(-4200, 400)] if nd(t) == 2]
assert set(good) == {0, b}, good
val = R.subs(x, 2); assert val == sp.Rational(43, 8)
ns = {'_P': 'parts'}; exec(open('parts/p6.py').read(), ns); it = ns['ITEMS'][18]
assert it['choices'][it['ans'] - 1] == r'\dfrac{43}{8}'
print('ALL OK')
