# -*- coding: utf-8 -*-
# 32회 17번 K1 설계안 확인(스크래치). 원문 I37. 실행: python3 parts_cand/K1_설계_check.py
import sympy as sp, numpy as np
x, a = sp.symbols('x a', real=True)
C, F0, K = 4, 15, 1          # (나)의 4, f(0)=15, |최고차항 계수|=1
ANS = -48

def AB(f):
    A = sp.integrate(f, (x, 0, a)); B = sp.integrate(f, (x, C - a, C))
    return sp.expand(A), sp.expand(B)

# 1) (가): [0,1]에서 f>=0, [1,a]에서 f<=0 (a>1) → f(1)=0. f(0)=15, |계수|=1 → 후보 둘
U = (x - 1)*(x - 15)          # 아래로 볼록: 1<a<=15 에서만 (가)
D = -(x - 1)*(x + 15)         # 위로 볼록: 모든 a>1 에서 (가)
for f in (U, D):
    assert f.subs(x, 0) == F0 and abs(sp.Poly(f, x).LC()) == K and f.subs(x, 1) == 0

# 2) (나) |A|<=B  ⇔  B-A>=0 그리고 A+B>=0
AU, BU = AB(U); AD, BD = AB(D)
print('U: B-A =', sp.factor(BU - AU), ' A+B =', sp.factor(AU + BU))
print('D: B-A =', sp.factor(BD - AD), ' A+B =', sp.factor(AD + BD))
assert sp.simplify(BU - AU - 12*a*(a - 4)) == 0
assert sp.simplify(AU + BU - sp.Rational(2, 3)*a*(a - 9)*(a + 3)) == 0
assert sp.simplify(AD + BD + sp.Rational(2, 3)*a*(a**2 - 6*a + 63)) == 0   # a>0에서 늘 음수 → D 탈락
SU = sp.solve_univariate_inequality(BU - AU >= 0, a, relational=False, domain=sp.Interval.Lopen(1, 15)).intersect(
     sp.solve_univariate_inequality(AU + BU >= 0, a, relational=False, domain=sp.Interval.Lopen(1, 15)))
assert SU == sp.Interval(9, 15), SU
g = U.subs(x, a)
assert sp.diff(g, a).subs(a, 9) > 0 and sp.solve(sp.diff(g, a), a) == [8]
assert g.subs(a, 9) == ANS
print('U의 a 범위', SU, ' 꼭짓점 a=8(범위 밖), f(9) =', g.subs(a, 9))

# 3) 전수(수치): f=±x^2+bx+15 전부, a 격자 — (가)(나)를 정의대로 검사
def ok(s, b, aa):
    f = lambda t: s*t*t + b*t + 15
    t1 = np.linspace(0, 1, 201); t2 = np.linspace(1, aa, 401)
    if f(t1).min() < -1e-9 or f(t2).max() > 1e-9: return False
    Fp = lambda t: s*t**3/3 + b*t*t/2 + 15*t
    A = Fp(aa) - Fp(0); B = Fp(C) - Fp(C - aa)
    return abs(A) <= B + 1e-9
best = None; cnt = 0
for s in (1, -1):
    for b in np.round(np.arange(-40, 40.0001, 0.25), 4):
        for aa in np.round(np.arange(1.01, 30, 0.01), 4):
            if ok(s, b, aa):
                cnt += 1; v = s*aa*aa + b*aa + 15
                if best is None or v < best[0]: best = (v, s, b, aa)
print('격자 전수: 가능한 (f,a) 수', cnt, ' 최솟값', best)
assert abs(best[0] - ANS) < 1e-6 and best[1] == 1 and best[2] == -16 and abs(best[3] - 9) < 1e-9

# 4) 짐작 → 값 (모두 정답과 달라야 한다)
fU = lambda t: sp.Integer(1)*(t - 1)*(t - 15); fD = lambda t: -(t - 1)*(t + 15)
guess = {
 'G1 대칭(꼭짓점 a=8, (나) 무시)': fU(8),
 'G2 |A|=A 습관: A<=B만 → a>=4 → 꼭짓점': fU(8),
 'G3 부호 실수 A+B<=0 → 4<=a<=9 → 꼭짓점': fU(8),
 'G4 원문·N제 결론 a<=3c/2=6 → f(6)': fU(6),
 'G5 정수: a>9로 읽어 a=10': fU(10),
 'G6 경계 등호 A=B → a=4': fU(4),
 'G7 원문 습관 a 최대(=15)에서 최소': fU(15),
 'G8 첫 갈래(위로 볼록) + 원문 a=3/2': fD(sp.Rational(3, 2)),
 'G9 첫 갈래(위로 볼록) + N제식 a=6': fD(6),
 'G10 원문 함수 -4x(x-1), a=3/2': -4*sp.Rational(3, 2)*sp.Rational(1, 2),
 'G11 가장 작은 선지 찍기': -49,
}
choices = [-49, -48, -47, -46, -45]
for k, v in guess.items():
    print('%-46s %8s %s' % (k, v, ('선지 %d' % (choices.index(v) + 1)) if v in choices else '선지 밖'))
    assert v != ANS
# 첫 갈래에 원문식 '(나) ⇔ ∫_0^a f>=0'을 쓰면 a 끝이 무리수(값이 선지에 없음)
r = sp.solve(sp.Eq(sp.cancel(AD/a), 0), a); print('D, ∫_0^a f=0 의 a:', r)
assert all(not t.is_rational for t in r)
# 선지 역대입(기록): f(a)=선지값인 a 와 (나) 성립 여부
for v in choices:
    for t in sp.solve(sp.Eq(g, v), a):
        if t.is_rational and 1 < t <= 15:
            print('역대입', v, 'a=', t, '(나):', bool(abs(AU.subs(a, t)) <= BU.subs(a, t)))

# 5) 조건 빼 보기
print('ABLATION 17 (나): 필요(빼면 U에서 1<a<=15 → 최솟값 -49, D는 아래로 끝없음)')
print('ABLATION 17 (가) 첫 식: 필요(빼면 f(1)=0이 풀려 f가 정해지지 않음)')
print('ABLATION 17 (가) 둘째 식: 필요(빼면 a<=15가 없어지고 f(1)=0도 풀림)')
print('ABLATION 17 f(0)=15: 필요(값이 다르면 다른 근이 달라짐)')

# 6) 가까운 원문·N제 핵심 방정식이 그대로 나오지 않음
#   I37·N제 254–261: 대칭으로 ∫_{c-a}^{c}f=∫_0^a f → a<=3c/2 / I75·N제 258: 창 [p,p+1] 부호 변화 / LIVE2-03-136: 근 r 범위와 분수식 최댓값
assert sp.simplify(BU - AU) != 0 and sp.simplify(BD - AD) != 0          # 양변이 같아지지 않음
assert sp.Rational(3*C, 2) not in SU                                     # a=3c/2=6 은 범위 밖
print('ALL OK')
