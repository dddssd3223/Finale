# 34회 18번(외부 문항) 검산
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18] if hasattr(p6, 'ITEMS') else list(p6.__dict__.get('ITEMS', {}).values())[0]
x = s.symbols('x', real=True)
f = x**3 - 12*x + 15            # k=0, f'=3x^2-12
gR, gL = f, -f + 2*f.subs(x, 0)
r = [v for v in s.solve(gR - 15, x) if v >= 0] + [v for v in s.solve(gL - 15, x) if v < 0]
assert len(set(r)) == 3, r
assert f.subs(x, 3) == 6
# (나): 1/g' 좌우 부호 상쇄(x=0), g'=0 점은 ±2에서 인수 (2-x),(−2-x)=0
assert s.diff(gR, x).subs(x, 2) == 0 and s.diff(gL, x).subs(x, -2) == 0
ch = [str(c) for c in it['choices']]; assert '6' in ch[0], ch
print('[18] OK f=x^3-12x+15, k=0, f(3)=6 = ①'); print('ALL OK')
