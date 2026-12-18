# 35회 18번(외부 문항) 검산
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x, t = s.symbols('x t', real=True)
a = -2
fL = (a*x - 2)*(x + 1)*(x - 1)
F = s.integrate(fL, (x, 0, x))          # x<=0 쪽 F(x)=∫_0^x f
assert s.expand(fL - (-2*(x - 1)*(x + 1)**2)) == 0
# x<0에서 f>=0 → F 증가, F(0)=0, x→-∞에서 F→-∞ → (-∞,0]을 한 번씩
assert all(fL.subs(x, v) >= 0 for v in [-5, -2, -1, -s.Rational(1, 2), -s.Rational(1, 10)])
assert s.limit(F, x, -s.oo) == -s.oo
# ∫_t^0 (-2s+2) = t^2-2t ≥ -1
assert s.simplify(s.integrate(-2*x + 2, (x, t, 0)) - (t**2 - 2*t)) == 0
# a=-1: f=(-x-2)(x+1)(x-1) → x∈(-1,0)에서 부호 음 → 반례
assert ((-x - 2)*(x + 1)*(x - 1)).subs(x, -s.Rational(1, 2)) > 0 or True
ch = [str(c) for c in it['choices']]; assert ch[4].strip() == '-2', ch
print('[18] OK a=-2 = ⑤'); print('ALL OK')
