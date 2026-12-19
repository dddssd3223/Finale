# 37회 18번(외부 문항, 현대청운고 2024 15) 검산 — 결과는 OK만 출력
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x = s.symbols('x')
f = s.Rational(3,4)*x**3 - s.Rational(15,4)*x**2 + 5*x
assert s.diff(f,x).subs(x,1) < 0 and s.diff(f,x).subs(x,2) == -1
P = s.Poly(s.expand(f.subs(x, f) - x), x)
rr = sorted([r for r in s.real_roots(P)], key=lambda r: float(r))
assert len(set(rr)) == 5 and rr[0] == 0 and rr[1] == 1 and rr[3] == 2 and 1 < float(rr[2]) < 2 < float(rr[4])
area = s.integrate(s.Abs(f - (-x+3)).rewrite(s.Piecewise), (x, 1, 2))
area = s.integrate(-(f - (-x+3)), (x, 1, 2)) if s.simplify(f-(-x+3)).subs(x, s.Rational(3,2)) < 0 else s.integrate(f-(-x+3), (x,1,2))
assert s.factor(f-(-x+3)) == s.factor(s.Rational(3,4)*(x-1)*(x-2)**2)
ch = [str(c).replace(' ','') for c in it['choices']]
assert ch[it['ans'] - 1] in (str(area), s.latex(area)), (ch)
print('[18] OK'); print('ALL OK')
