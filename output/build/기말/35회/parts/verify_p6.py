# 35회 18번(외부 문항) 검산
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x, t = s.symbols('x t', real=True)
k = 2
f = (x**2 - k**2)**2 + x**2
assert s.minimum(f, x) == s.Rational(15, 4)
# (가) 왼쪽 극한 존재 ⇔ t^2 f(t) = f(t)^2, 값 일치까지: 해가 ±k뿐
cand = [r for r in s.solve(t**2*f.subs(x, t) - f.subs(x, t)**2, t) if r.is_real]
ok = []
for r in set(cand):
    L = s.limit((x**2*f - f.subs(x, r)**2)/(x - r), x, r)
    R = s.limit((f**2 - f.subs(x, r)**2)/(x - r), x, r)
    if L == R: ok.append(r)
assert sorted(ok) == [-2, 2], ok
ch = [str(c) for c in it['choices']]; assert ch[it['ans'] - 1].strip() == '2', ch
print('[18] OK'); print('ALL OK')
