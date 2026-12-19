# 37회 18번(외부 문항, 관양고 2023 18) 검산 — 결과는 OK만 출력
import sys, os, sympy as s, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import p6
it = p6.ITEMS[18]
x, t = s.symbols('x t', real=True)
a, b, c = s.symbols('a b c', real=True)
F = x**4 + a*x**3 + b*x**2 + c
# (가)(나) + g·h 미분가능 ⇒ 두 극솟값이 같음(W형 대칭). 임계점 0, p, q (f'=x(4x²+3ax+2b)).
sols = []
for (al, be) in [(0, 'p'), ('p', 0), ('p', 'q')]:
    pass
# 직접 풀이: 두 극솟값 같음 + 임계점 중 곱 -9인 쌍 + 극댓값 0
p, q = s.symbols('p q', real=True)
# 임계점이 0, p, q 이고 4x²+3ax+2b = 4(x-p)(x-q)
A = -s.Rational(4, 3)*(p+q); B = 2*p*q
f = F.subs({a: A, b: B})
cands = []
for eqpair in [p*q + 9, p*0 + 9]:  # 곱이 -9인 쌍: (p,q) 또는 (0,·)은 곱 0이라 불가
    pass
sol = s.solve([p*q + 9], [q], dict=True)
for so in sol:
    qq = so[q]
    # 정렬: p<0<q 가 되도록 (pq=-9 이므로 0이 가운데)
    fp = f.subs(q, qq)
    # 두 극솟값(f(p), f(q)) 같음
    for pv in s.solve(s.simplify(fp.subs(x, p) - fp.subs(x, qq.subs(p, p))), p):
        if pv.is_real and pv < 0:
            fx = s.expand(fp.subs(p, pv))
            # 극댓값 f(0)=c=0
            fx = fx.subs(c, 0)
            cands.append(fx)
cands = list({s.srepr(z): z for z in cands}.values())
assert len(cands) == 1 and s.expand(cands[0] - (x**4 - 18*x**2)) == 0, cands
fx = cands[0]
# 0이 가운데 임계점이 아닌 경우(0이 끝, 세 임계점 0<p<q 또는 p<q<0)는 곱 -9 쌍이 없음 → 위 분기만 남음
# g, h 를 수치로 만들고 미분가능성·최댓값 확인
fn = s.lambdify(x, fx, 'numpy')
xs = np.linspace(-40, 40, 400001)
fv = fn(xs)
def gh(tv):
    L = fv[xs <= tv].min(); R = fv[xs >= tv].min(); return L + R
ts = np.linspace(-5, 5, 2001)
vals = np.array([gh(v) for v in ts])
mx = vals.max()
assert abs(mx - 94) < 1e-6
# g, h 미분가능: 이음점 ±3에서 f'=0
assert s.diff(fx, x).subs(x, 3) == 0 and s.diff(fx, x).subs(x, -3) == 0
# 반례: 극솟값이 다르면 g 또는 h가 꺾임(예: x^4-18x^2+x)
ch = [str(z).replace(' ', '') for z in it['choices']]
assert ch[int(it['ans']) - 1] == str(int(round(mx))), ch
assert sorted(set(ch)) == sorted(ch) and len(ch) == 5
assert '합' not in it['body'].replace('집합', '')
print('[18] OK'); print('ALL OK')
