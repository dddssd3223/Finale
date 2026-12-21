# -*- coding: utf-8 -*-
# 32회 17번 K1 설계안 확인(스크래치, 5판: 관문 G17_K1 최소 수정안 반영). 원문 I37. 실행: python3 parts_cand/K1_설계_check.py
import sympy as sp, numpy as np
x, a = sp.symbols('x a', real=True)
R = sp.Rational
P, C, F0, K = 3, 8, 33, 1    # (가)의 나눔점 3, (나)의 8, f(0)=33, |최고차항 계수|=1
Q = 11                       # 아래로 볼록 후보의 큰 근
ANS = -12
choices = [-11, -12, -13, -14, -15]      # 내림차순, 공차 1, 정답 ②
assert choices[1] == ANS and not set(map(abs, choices)) & {P, C, F0, K}

def AB(f):
    A = sp.integrate(f, (x, 0, a)); B = sp.integrate(f, (x, C - a, C))
    return sp.expand(A), sp.expand(B)

# 1) (가): [0,3]에서 f>=0, [3,a]에서 f<=0 (a>3) → f(3)=0. f(0)=33, |계수|=1 → 후보 둘
U = (x - P)*(x - Q)           # 아래로 볼록: 3<a<=11 에서만 (가)
D = -(x - P)*(x + Q)          # 위로 볼록: 모든 a>3 에서 (가)
for f in (U, D):
    assert f.subs(x, 0) == F0 and abs(sp.Poly(f, x).LC()) == K and f.subs(x, P) == 0

# 2) (나) |A|<=B  ⇔  B-A>=0 그리고 A+B>=0
AU, BU = AB(U); AD, BD = AB(D)
print('U: B-A =', sp.factor(BU - AU), ' A+B =', sp.factor(AU + BU))
print('D: B-A =', sp.factor(BD - AD), ' A+B =', sp.factor(AD + BD))
assert sp.expand(BU - AU - 6*a*(a - 8)) == 0
assert sp.expand(AU + BU - R(2, 3)*a*(a - 9)*(a - 3)) == 0
qD = sp.cancel((AD + BD)/a)                                   # D: A+B = a·(이차식), 이차식이 늘 음수 → 탈락
assert sp.Poly(qD, a).degree() == 2 and sp.Poly(qD, a).LC() < 0 and sp.discriminant(qD, a) < 0
dom = sp.Interval.Lopen(P, Q)
S1 = sp.solve_univariate_inequality(BU - AU >= 0, a, relational=False, domain=dom)
S2 = sp.solve_univariate_inequality(AU + BU >= 0, a, relational=False, domain=dom)
SU = S1.intersect(S2)
assert S1 == sp.Interval(8, 11) and S2 == sp.Interval(9, 11) and SU == sp.Interval(9, 11), (S1, S2)
g = sp.expand(U.subs(x, a)); VX = sp.solve(sp.diff(g, a), a)[0]
assert VX == 7 and VX not in SU and sp.diff(g, a).subs(a, 9) > 0
assert g.subs(a, 9) == ANS
print('U의 a 범위', SU, ' 꼭짓점 a=7(범위 밖), f(9) =', g.subs(a, 9))
holdsU = lambda t: bool(sp.N(abs(AU.subs(a, t)) - BU.subs(a, t)) <= 0)

# 3) 전수(수치): f=±x^2+bx+33 전부, a 격자 — (가)(나)를 정의대로 검사
def ok(s, b, aa):
    f = lambda t: s*t*t + b*t + F0
    t1 = np.linspace(0, P, 301); t2 = np.linspace(P, aa, 401)
    if f(t1).min() < -1e-9 or f(t2).max() > 1e-9: return False
    Fp = lambda t: s*t**3/3 + b*t*t/2 + F0*t
    A = Fp(aa) - Fp(0); B = Fp(C) - Fp(C - aa)
    return abs(A) <= B + 1e-9
best = None; cnt = 0
for s in (1, -1):
    for b in np.round(np.arange(-40, 40.0001, 0.25), 4):
        for aa in np.round(np.arange(P + 0.01, 30, 0.01), 4):
            if ok(s, b, aa):
                cnt += 1; v = s*aa*aa + b*aa + F0
                if best is None or v < best[0]: best = (v, s, b, aa)
print('격자 전수: 가능한 (f,a) 수', cnt, ' 최솟값', best)
assert abs(best[0] - ANS) < 1e-6 and best[1] == 1 and best[2] == -(P + Q) and abs(best[3] - 9) < 1e-9

# 4) 짐작 → 값 (모두 정답과 달라야 한다)
fU = lambda t: sp.Integer(1)*(t - P)*(t - Q); fD = lambda t: -(t - P)*(t + Q)
guess = {
 'G1 대칭(꼭짓점 a=7, (나) 무시)': fU(7),
 'G2 |A|=A 습관: A<=B만 → a>=8 → f(8)': fU(8),
 'G3 부호 실수 A+B<=0 → 8<=a<=9 → f(8)': fU(8),
 'G4 경계 등호 A=B → a=8': fU(8),
 'G5 정수 이웃: 꼭짓점-1 (a=6)': fU(6),
 'G6 정수 이웃: 꼭짓점+1 (a=8)': fU(8),
 'G7 N제식 a=3c/2 (c=(나)의 8) → a=12': fU(12),
 'G8 N제식 a=3c/2 (c=나눔점 3) → a=9/2': fU(R(9, 2)),
 'G9 정수: a>9로 읽어 a=10': fU(10),
 'G10 원문 습관 a 최대(=11)에서 최소': fU(11),
 'G11 첫 갈래(위로 볼록) + N제식 a=12': fD(12),
 'G12 첫 갈래(위로 볼록) + N제식 a=9/2': fD(R(9, 2)),
 'G13 원문 함수 -4x(x-1), a=3/2': -4*R(3, 2)*R(1, 2),
 'G14 가장 작은 선지 찍기': min(choices),
}
for k, v in guess.items():
    print('%-46s %8s %s' % (k, v, ('선지 %d' % (choices.index(v) + 1)) if v in choices else '선지 밖'))
    assert v != ANS, k
# 꼭짓점·정수 이웃: 값이 정답이 아니고, 그 a 는 (나)에 맞지 않는다
for t in (VX - 1, VX, VX + 1):
    assert fU(t) != ANS and not holdsU(t), t
assert fU(VX) not in choices and fU(VX - 1) == fU(VX + 1) == -15
# 두 부등식이 서로 다른 끝(8, 9)을 낸다 → A<=B만 쓰면 오답 선지 ⑤
assert S1.start == 8 and S2.start == 9 and fU(8) == choices[4]
# N제식 3c/2: 범위 밖이고 값도 정답 아님
for t in (R(3*C, 2), R(3*P, 2)):
    assert t not in SU and fU(t) != ANS and fD(t) != ANS
# 첫 갈래에 원문식 '(나) ⇔ ∫_0^a f>=0'을 쓰면 a 끝이 무리수(값이 선지에 없음)
r = sp.solve(sp.Eq(sp.cancel(AD/a), 0), a); print('D, ∫_0^a f=0 의 a:', r)
assert all(not t.is_rational for t in r)

# 4-1) 선지 역대입
rec = {}
for v in choices:
    rec[v] = [(t, bool(t.is_rational), holdsU(t)) for t in sp.solve(sp.Eq(g, v), a) if P < t <= Q]
    print('역대입', v, [(str(t), '유리' if q else '무리', '(나) 성립' if h else '(나) 불성립') for t, q, h in rec[v]])
# (a) 가장 작은 선지부터 넣으면 −15: a=6, 8 은 (가)는 맞고 (나)는 안 맞는다 → '(가)만 보는 역대입'은 ⑤(오답)
assert [t for t, q, h in rec[-15]] == [6, 8] and not any(h for t, q, h in rec[-15])
# (b) −14, −13 은 a 가 무리수(7±√2, 7±√3)라 수치 정적분으로 지울 수 없다 — 이 둘을 지우려면 a 의 범위(두 부등식)가 필요
for v in (-14, -13):
    assert rec[v] and all((not q) and (not h) for t, q, h in rec[v])
assert any(8 < t < 9 for t, q, h in rec[-13]) and any(8 < t < 9 for t, q, h in rec[-14])   # A<=B 쪽(a>=8)만으로는 못 지움
# (c) 정답 −12: a=9 성립(a=5 불성립), −11 은 무리수이고 성립(정답보다 큼)
assert [(t, h) for t, q, h in rec[-12]] == [(5, False), (9, True)]
assert all(not q for t, q, h in rec[-11]) and any(h for t, q, h in rec[-11])
# (d) 지난 판의 결함(꼭짓점 값 선지가 불성립이고 바로 옆 선지가 성립 → 선지 안에서 확정)이 없다:
#     꼭짓점 값 −16 은 선지에 없고, 정답과 '불성립이 수로 확인되는 선지(−15)' 사이에 무리수 a 선지가 둘 있다
assert fU(VX) not in choices and choices.index(-15) - choices.index(ANS) == 3
print('역대입 기록: "a 가 정수인 선지만 본다"는 찍기는 −12에 닿지만 −13·−14를 지울 근거가 없다(엄밀하지 않음, 남는 위험으로 보고)')

# 5) 조건 빼 보기
print('ABLATION 17 (나): 필요(빼면 U에서 3<a<=11 → 최솟값 -16, D는 아래로 끝없음)')
print('ABLATION 17 (가) 첫 식: 필요(빼면 f(3)=0이 풀려 f가 정해지지 않음)')
print('ABLATION 17 (가) 둘째 식: 필요(빼면 a<=11이 없어지고 f(3)=0도 풀림)')
print('ABLATION 17 f(0)=33: 필요(값이 다르면 다른 근이 달라짐)')

# 6) 가까운 원문·N제 핵심 방정식이 그대로 나오지 않음
#   I37·N제 254–261: 대칭으로 ∫_{c-a}^{c}f=∫_0^a f → a<=3c/2 / I75·N제 258: 창 [p,p+1] 부호 변화 / LIVE2-03-136: 근 r 범위와 분수식 최댓값
assert sp.expand(BU - AU) != 0 and sp.expand(BD - AD) != 0               # 양변이 같아지지 않음
assert SU.start != R(3*C, 2) and SU.start != R(3*P, 2)                   # 범위 끝 ≠ 3c/2
assert P not in (1, 2)                                                   # 나눔점: 원문 1, N제 259의 2 피함
print('ALL OK')
