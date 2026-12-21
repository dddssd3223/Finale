# 36회 18번(외부 문항, 한솔고 2022 16) 검산 — 결과는 OK만 출력
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x = s.symbols('x', real=True)
r = s.Rational(7, 2)
g = (x-1)**2*(x-2)*(x-r); f = s.diff(g, x)
assert s.expand(f).coeff(x, 3) == 4 and f.subs(x, 1) == 0 and g.subs(x, 2) == 0
assert f.subs(x, 3) == 0 and g.subs(x, 3) < 0
# (나) x>=1에서 최솟값이 x=3에서 처음 달성
crit = [c for c in s.solve(f, x) if c.is_real and c >= 1]
assert min(g.subs(x, c) for c in crit + [1]) == g.subs(x, 3)
assert all(g.subs(x, c) > g.subs(x, 3) for c in crit if c != 3)
# (다) 꺾이는 점은 t=2 하나(좌미분 0, 우미분 g'(2)≠0), t=3은 g'(3)=0
assert f.subs(x, 2) != 0
val = 2*f.subs(x, 2)
ch = [str(c) for c in it['choices']]
assert ch[it['ans'] - 1].strip() == str(val), ch
print('[18] OK'); print('ALL OK')
