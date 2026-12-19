# -*- coding: utf-8 -*-
# 17번 후보 A17 (I9 재출제 3판: 이차함수 f, g=∫_0^x f, (가) g의 극댓값 = g(6), (나) g(6)=96, f(0)=64, f(3)) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
x, t, a, p, c0, r, s, al, k = sp.symbols('x t a p c0 r s alpha k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5_v3.py')).read(), ns)
IT = ns['ITEMS'][17]
Q, C, V, X0 = 6, 96, 64, 3          # 동점 x=6, g(6)=96, f(0)=64, 묻는 점 3

f = a*x**2 + p*x + c0
g = sp.integrate(f.subs(x, t), (t, 0, x))
assert g.subs(x, 0) == 0 and sp.expand(sp.diff(g, x) - f) == 0

def classify(fx):
    """g=∫_0^x fx 의 극대점 목록과 극댓값"""
    gx = sp.integrate(fx.subs(x, t), (t, 0, x))
    out = []
    for z in sp.solve(sp.diff(gx, x), x):
        if not z.is_real: continue
        d2 = sp.diff(gx, x, 2).subs(x, z)
        if d2 < 0: out.append((z, sp.simplify(gx.subs(x, z))))
    return out

# ---------- 1. 전수(최고차항의 계수 a 의 부호 제한 없음): (나)로 c0, p 를 a 로 쓰고, 극점 r 에서 f(r)=0, g(r)=96
pv = sp.solve(g.subs({x: Q, c0: V}) - C, p)[0]
F1 = f.subs({c0: V, p: pv}); G1 = g.subs({c0: V, p: pv})
assert sp.expand(G1.subs(x, Q)) == C
sols = sp.solve([F1.subs(x, r), G1.subs(x, r) - C], [a, r], dict=True)
sols = sorted([(S[a], S[r]) for S in sols if S[a].is_real and S[r].is_real], key=lambda u: u[1])
assert sols == [(3, 4), (R(8, 3), 6)], sols
cand = {}
for av, rv in sols:
    fx = sp.expand(F1.subs(a, av)); kind = '극대' if sp.diff(fx, x).subs(x, rv) < 0 else '극소'
    cand[(av, rv)] = (fx, kind, fx.subs(x, X0))
    print('후보 a=%s, 극점 %s: f=%s, g는 x=%s에서 %s, f(3)=%s' % (av, rv, sp.factor(fx), rv, kind, fx.subs(x, X0)))
assert cand[(3, 4)][1] == '극대' and cand[(R(8, 3), 6)][1] == '극소'
# a=0(일차함수)은 이차함수가 아니고, 그때 g의 극댓값도 96이 아니다
lin = F1.subs(a, 0); assert classify(lin) and all(v != C for _, v in classify(lin))
ok = [(av, rv) for (av, rv), v in cand.items() if v[1] == '극대']
assert ok == [(3, 4)]
fsol = cand[(3, 4)][0]
assert sp.expand(fsol - (x - 4)*(3*x - 16)) == 0
gsol = sp.integrate(fsol.subs(x, t), (t, 0, x))
assert sp.expand(gsol - C - (x - 4)**2*(x - 6)) == 0
assert classify(fsol) == [(4, C)]                                             # 극댓값은 g(4)=96=g(6) 하나
ANS = fsol.subs(x, X0); assert ANS == 7
# 수치 격자로 한 번 더(독립 확인): a 를 촘촘히 훑어 극댓값이 96인 것
hits = [av for av in [R(j, 48) for j in range(-480, 481) if j != 0] if any(v == C for _, v in classify(sp.expand(F1.subs(a, av))))]
assert hits == [3], hits
print('전수: (나)를 만족하는 f 가운데 g의 극댓값이 g(6)과 같은 것은 a=3, f=(x-4)(3x-16) 하나 · 정답 f(3) =', ANS)

# ---------- 2. 풀이의 두 꼴
gi = C + a/3*(x - Q)**2*(x - s)                                                # (i) x=6 이 중근
ei = [gi.subs(x, 0), sp.diff(gi, x).subs(x, 0) - V]
Si = sp.solve(ei, [a, s], dict=True); assert Si == [{a: R(8, 3), s: 3}], Si
assert sp.expand(sp.diff(gi, x) - a/3*(x - Q)*(3*x - 2*s - 6)) == 0
assert sp.expand(sp.diff(gi, x).subs(x, 0) - (4*a*s + 12*a)) == 0 and sp.expand(gi.subs(x, 0) - (C - 12*a*s)) == 0
fi = sp.expand(sp.diff(gi, x).subs(Si[0])); assert sp.expand(fi - R(8, 3)*(x - 4)*(x - 6)) == 0
assert sp.diff(fi, x).subs(x, Q) > 0                                          # x=6 은 극소 → 탈락
gii = C + a/3*(x - al)**2*(x - Q)                                              # (ii) 다른 점 α 가 중근
assert sp.expand(gii.subs(x, 0) - (C - 2*a*al**2)) == 0
assert sp.expand(sp.diff(gii, x) - a/3*(x - al)*(3*x - al - 12)) == 0
assert sp.expand(sp.diff(gii, x).subs(x, 0) - a/3*al*(al + 12)) == 0
Sii = sp.solve([gii.subs(x, 0), sp.diff(gii, x).subs(x, 0) - V], [a, al], dict=True)
assert Sii == [{a: 3, al: 4}], Sii                                             # 비 (α+12)/α=4 → 일차식 하나
assert sp.expand(sp.diff(gii, x).subs(Sii[0]) - fsol) == 0
print('꼴 (i): a=8/3, s=3, f=8/3(x-4)(x-6) → x=6 극소(탈락) · 꼴 (ii): α=4, a=3 → f=(x-4)(3x-16)')

# ---------- 3. 선지·오답 경로
def val(cc):
    cc = re.sub(r'\\displaystyle|\s', '', str(cc))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', cc)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(cc))
ch = [val(cc) for cc in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch) and ch[1] - ch[0] == 1
assert IT['ans'] == 3 and ch[2] == ANS
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
w_S = fi.subs(x, X0)                                                           # 꼴 (i)에서 판정 생략
w_12 = (3*(x - 4)*(x - R(2*4 + Q, 3))).subs(x, X0)                             # 극소점을 1:2 내분점 14/3로
w_mid = (3*(x - 4)*(x - R(4 + Q, 2))).subs(x, X0)                              # 극소점을 중점 5로
assert (w_12, w_mid, w_S) == (5, 6, 8) and [ch[0], ch[1], ch[3]] == [5, 6, 8]
assert sp.solve(fsol, x) == [4, R(16, 3)] and R(16, 3) == R(4 + 2*Q, 3)       # 올바른 극소점은 2:1 내분점
assert ANS not in (Q, C, V, 0, 48, 192, 4, 3, 8, R(8, 3), R(16, 3))
print('선지', [int(v) for v in ch], '정답 ③ · ① 1:2 내분 5 · ② 중점 6 · ④ x=6 극대로 읽고 판정 생략 8 · ⑤ 공차 값')

# ---------- 4. 빼 보기(조건마다 필요)
# (가)를 빼면: (나)만으로 a 한 매개변수
fam = sp.expand(F1.subs(x, X0)); assert fam.free_symbols == {a}
# g(6)=96을 빼면: (가)+f(0)=64 → (ii) 꼴에서 극댓값 c 가 남음
cc = sp.symbols('cc')
g2 = cc + a/3*(x - al)**2*(x - Q)
fr = sp.solve([g2.subs(x, 0), sp.diff(g2, x).subs(x, 0) - V], [a, cc], dict=True)
assert len(fr) == 1 and fr[0][a].free_symbols == {al}
v2 = sp.simplify(sp.diff(g2, x).subs(fr[0]).subs(x, X0))
assert len({v2.subs(al, z) for z in (1, 2, 3, 4, 5)}) == 5
# f(0)=64를 빼면: aα²=48 인 모든 α(<6) → f(3)=16-144/α² 가 선지 다섯을 모두 지남
v3 = sp.simplify(sp.diff(gii, x).subs(a, 48/al**2).subs(x, X0)); assert sp.simplify(v3 - (16 - 144/al**2)) == 0
for cv in ch: assert any(z.is_real and z < Q and z != 0 for z in sp.solve(v3 - int(cv), al))
# '극댓값'을 '극값'으로 바꾸면 꼴 (i)도 살아남는다(x=6 에서 극솟값 96)
assert {v[2] for v in cand.values()} == {7, 8}
print('빼 보기: (가)·g(6)=96·f(0)=64 모두 필요 · 극댓값→극값이면 값이 7, 8 둘')

# ---------- 5. 우회로 여섯 가지
# ① 정수 짐작: (가)+g(6)=96 으로 aα²=48. 첫 정수 α=1, 2 는 f(0)=64 에 맞지 않고 f(3) 도 정답이 아니다.
#    (가)만으로 정해지는 f(3) 의 범위(아래 ②)의 첫 정수도 정답이 아니다.
for z in (1, 2):
    av = R(48, z*z); assert (av/3*z*(z + 12)) != V and (16 - R(144, z*z)) != ANS
# ② 범위 논법: f(0)=64 없이 f(3)=16-144/α² 는 (-∞, 16) 을 지나 선지 다섯이 모두 들어간다(위 4.)
assert sp.limit(v3, al, sp.oo) == 16 and all(cv < 16 for cv in ch)
# ③ 구간 끝 일치: 묻는 점 3 은 조건의 점(0, 6)·답의 극값점(4, 16/3)·탈락 꼴의 극값점(4, 6)과 다르다
assert X0 not in (0, Q, 4, R(16, 3)) and fsol.subs(x, X0) != 0
# ④ 선지 소거: (가)·(나)를 세우고 판정만 빼면 남는 두 후보의 값 7, 8 이 모두 선지
assert all(Fraction(int(v[2])) in ch for v in cand.values())
# ⑤ 선지 역대입: 선지 값 v 에서 α²=144/(16-v) 로 거꾸로 가려면 이미 (ii) 꼴과 aα²=48 이 있어야 하고,
#    정수 α 가 나오는 선지는 7 하나라 f(0)=64 확인이 정공의 비 계산(한 줄)과 같은 일이다
rev = {int(cv): 144/(16 - cv) for cv in ch}
assert [v for v, z in rev.items() if sp.sqrt(sp.Rational(z.numerator, z.denominator)).is_rational] == [7]
assert sp.Rational(-4)**2 == 16 and (R(48, 16)/3*(-4)*(-4 + 12)) != V      # α=-4 는 f(0)=64 에서 탈락
# ⑥ 첫 갈래 정답 금지: '극댓값은 g(6)' 을 'x=6 에서 극대' 로 먼저 읽는 꼴 (i) 은 ④ 로 간다
assert w_S != ANS and Fraction(int(w_S)) == ch[3]
print('우회로: 첫 정수 α=1,2 → 정답 아님 · f(0) 없이 범위에 선지 다섯 · 묻는 점 3 ≠ 조건·극값점 · 판정 전 두 후보 7, 8 모두 선지 · 역대입은 (ii) 꼴이 먼저 필요 · 첫 갈래 → ④')

# ---------- 6. 원문 I9 확인: f 최고차항 1, x≥1 에서 g(x)≥g(4), |g(x)|≥|g(3)| → f(9)=39
kk = sp.symbols('kk')
fo = (x - 4)*(x - kk); go = sp.integrate(fo.subs(x, t), (t, 0, x))
ks = sp.solve(go.subs(x, 3), kk); assert ks == [R(6, 5)]
fo = fo.subs(kk, ks[0]); go = go.subs(kk, ks[0])
assert fo.subs(x, 9) == 39
import numpy as np
xs = np.linspace(1, 40, 40001); gl = sp.lambdify(x, go)
G = gl(xs); assert (G >= float(go.subs(x, 4)) - 1e-9).all() and (abs(G) >= abs(float(go.subs(x, 3))) - 1e-9).all()
print('원문 I9: f=(x-4)(x-6/5), f(9) =', fo.subs(x, 9))
print('ALL OK')
