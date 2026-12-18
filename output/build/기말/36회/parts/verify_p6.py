# 36회 18번(외부 문항) 검산 — 결과는 OK만 출력
import sys, os, sympy as s
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x = s.symbols('x', real=True)
f = x*(x-3)*(x-5)**2
assert s.expand(f).coeff(x, 4) == 1
fp = s.diff(f, x); crit = sorted(s.solve(fp, x))
vals = [f.subs(x, c) for c in crit]
assert min(vals) == -32 and f.subs(x, 1) == -32 and f.subs(x, 3) == f.subs(x, 5)
assert max(crit) == 5 and 3 < crit[1] < 5
ch = [str(c) for c in it['choices']]
assert ch[it['ans'] - 1].strip() == str(f.subs(x, 6)), ch
print('[18] OK'); print('ALL OK')
