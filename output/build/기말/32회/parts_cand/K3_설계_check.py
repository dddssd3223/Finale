# -*- coding: utf-8 -*-
# 32회 17번 설계안 K3 (원문 I76) 확인 스크립트: 정답 · 유일성 · 짐작 값
import sympy as sp
x, t, al = sp.symbols('x t alpha', real=True)
R = sp.Rational
M, N, K = -6, 2, 6          # (나)의 두 자리, 묻는 자리
CH = [36, 42, 48, 54, 60]; ANS = 2

def roots_gp(q):
    """g'(x)=|x|(|q(x)|-1)=0 의 서로 다른 실근"""
    s = {sp.Integer(0)}
    for lv in (1, -1):
        for r in sp.roots(sp.Poly(q - lv, x)).keys():
            if r.is_real: s.add(sp.nsimplify(r))
    return sorted(s)
def crossing(q, p):
    e = R(1, 10**6); return (abs(q.subs(x, p - e)) - 1) * (abs(q.subs(x, p + e)) - 1) < 0
def g(q, u):
    """g(u)=∫_0^u (|f|-|t|)dt, f=t q(t); 구간을 근에서 잘라 정확히 적분"""
    u = sp.Integer(u); pts = [r for r in roots_gp(q) if min(0, u) < r < max(0, u)]
    cut = sorted([sp.Integer(0), u] + pts); tot = 0
    for a, b in zip(cut, cut[1:]):
        mid = (a + b) / 2
        ab = sp.sign(mid) * sp.sign(q.subs(x, mid))          # |t q| = ab * t q
        tot += sp.integrate(ab * t * q.subs(x, t) - sp.sign(mid) * t, (t, a, b))
    return tot if u > 0 else -tot
f = lambda q, k: k * q.subs(x, k)

# ── 1. 후보 전수: (나)에서 |q(M)|=|q(N)|=1 → q = al(x-M)(x-N) + (두 점을 잇는 일차식), al>0 한 문자
cands = {}
for s1 in (1, -1):
    for s2 in (1, -1):
        L = s1 + R(s2 - s1, N - M) * (x - M)
        q = sp.expand(al * (x - M) * (x - N) + L)
        # 근의 개수가 바뀔 수 있는 al: q(0)=±1, q=±1 의 판별식 0
        special = set()
        for lv in (1, -1):
            special |= set(sp.solve(q.subs(x, 0) - lv, al))
            special |= set(sp.solve(sp.discriminant(q - lv, x), al))
        special = sorted(a for a in special if a.is_real and a > 0)
        ok = []
        for a0 in special:
            q0 = q.subs(al, a0)
            if len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): ok.append(a0)
        # 특수값 사이 구간에서는 개수가 일정: 구간마다 한 점씩 확인(4가 아님)
        probes = [special[0] / 2] if special else [R(1)]
        probes += [(a + b) / 2 for a, b in zip(special, special[1:])] + [(special[-1] if special else 1) + 1]
        for a0 in probes:
            assert len(roots_gp(q.subs(al, a0))) != 4, (s1, s2, a0)
        for a0 in ok: cands[(s1, s2, a0)] = q.subs(al, a0)
print('후보 수', len(cands))
for k_, q in cands.items():
    print(' ', k_, sp.expand(q), '근', roots_gp(q), 'f(2)', f(q, N), 'g(-1)', g(q, -1), 'f(6)', f(q, K))
assert len(cands) == 4

# 수치 격자 교차 확인(al 0.001~3, 0.001 간격): 4개가 되는 al은 위 특수값뿐
import numpy as np
for s1 in (1, -1):
    for s2 in (1, -1):
        hits = set()
        for a0 in np.arange(0.001, 3.0, 0.001):
            c = [a0, -a0 * (M + N) + (s2 - s1) / (N - M), a0 * M * N + s1 - (s2 - s1) / (N - M) * M]
            rs = {0.0}
            for lv in (1, -1):
                d = c[1] ** 2 - 4 * c[0] * (c[2] - lv)
                if d > 1e-9:
                    rs |= {round((-c[1] - d ** .5) / (2 * c[0]), 6), round((-c[1] + d ** .5) / (2 * c[0]), 6)}
            rs = {r for r in rs}
            if len({round(r, 4) for r in rs}) == 4: hits.add(round(a0, 3))
        exact = {round(float(k_[2]), 3) for k_ in cands if k_[:2] == (s1, s2)}
        assert hits <= exact, (s1, s2, hits, exact)   # 격자에서 4개가 나오는 곳은 특수값(격자에 걸릴 때)뿐

# ── 2. 끝 조건 f(2)×g(-1)>0 → 하나
good = {k_: q for k_, q in cands.items() if f(q, N) * g(q, -1) > 0}
assert len(good) == 1
qT = list(good.values())[0]
assert sp.expand(qT - (x**2 / 8 + x / 2 - R(1, 2))) == 0
ans = f(qT, K); print('정답 f(6) =', ans)
assert ans == 42 == CH[ANS - 1] and ans not in (0, 4, M, N, K, -1)
assert roots_gp(qT) == [-6, -2, 0, 2]                       # -2는 접하는 근
assert sp.discriminant(qT + 1, x) == 0
assert len(set(CH)) == 5 and len({b - a for a, b in zip(CH, CH[1:])}) == 1

# ── 3. 조건 빼 보기
others = [f(q, K) for k_, q in cands.items() if k_ not in good]
print('ABLATION 17 끝 조건(곱의 부호): 필요(없으면 f(6) 후보', sorted(set([ans] + others)), ')')
print('ABLATION 17 (가): 필요(없으면 q(-6)=q(2)=1 쪽만도 al이 자유)')
print('ABLATION 17 (나): 필요(없으면 q가 정해지지 않음)')
qneg = -(x**2) / 8 - x / 2 + R(1, 2)                          # 최고차항 음수이면 -qT 도 (가)(나)를 만족
assert len(roots_gp(qneg)) == 4 and crossing(qneg, M) and crossing(qneg, N)
print('ABLATION 17 최고차항의 계수 양수: 필요(-f도 (가)(나) 만족, f(2)g(-1)=', f(qneg, N) * g(qneg, -1), ')')

# ── 4. 짐작 → 값 (모두 정답 아님)
name = {}
for k_, q in cands.items():
    rs = roots_gp(q)
    if k_ in good: name['T'] = q
    elif rs == [-6, -4, 0, 2]: name['134'] = q       # q(-6)=1, q(0)=-1, q(2)=1 (원문처럼 번갈아)
    elif rs == [-8, -6, 0, 2]: name['234'] = q
    elif rs == [-6, 0, 2, 8]: name['123'] = q
assert set(name) == {'T', '134', '234', '123'}
guess = {
 '원문 함수 x^3/4-3x^2/2+x 대입': f(x**2 / 4 - R(3, 2) * x + 1, K),
 '원문 꼴(세 점에서 q=1,-1,1 번갈아) = 134': f(name['134'], K),
 '첫 갈래: 0도 교차근(네 근 모두 부호가 바뀜)이라 보고 f(2)>0 쪽 234': f(name['234'], K),
 '첫 갈래: 0도 교차근, f(2)<0 쪽 123': f(name['123'], K),
 '적분 방향 안 뒤집음(g(-1)의 부호를 피적분함수 부호로) → 같은 경우의 134': f(name['134'], K),
 '대칭·꼭짓점: 가운데 x=-2에서 q가 x축에 접한다고 봄(al=1/16)': f(R(1, 16) * (x + 6) * (x - 2) + 1, K),
 '정수 짐작: f(x)-x=x(x+6)(x-2)': f((x + 6) * (x - 2) + 1, K),
 '정수 짐작: 계수 1/2': f(R(1, 2) * (x + 6) * (x - 2) + 1, K),
 '둘 다 y=-x 위(q(-6)=q(2)=-1), al=1/8 그대로': f(R(1, 8) * (x + 6) * (x - 2) - 1, K),
 'T에서 f(6)-6을 답으로': f(name['T'], K) - K,
 '134에서 f(6)+6을 답으로': f(name['134'], K) + K,
 '큰 쪽 찍기': CH[-1], '작은 쪽 찍기': CH[0], '가운데 선지': CH[2],
 '꼴 맞추기: q(6)=7을 답으로': name['T'].subs(x, K),
}
for kk, v in guess.items():
    print('  짐작', kk, '→', v, '(선지 %s)' % (CH.index(v) + 1 if v in CH else '밖'))
    assert v != ans, kk
assert guess['원문 꼴(세 점에서 q=1,-1,1 번갈아) = 134'] == CH[3] and f(name['234'], K) == CH[2]
assert f(name['T'], K) - K == CH[0] and f(name['134'], K) + K == CH[4]
# 정수 이웃: 정답 쪽 근 -6,-2,0,2 의 이웃 정수 자리를 접점·교차근으로 잡은 값
nb = [f(sp.solve(sp.Eq((al * (x + 6) * (x - 2) + 1).subs(x, v0), -1), al)[0] * (x + 6) * (x - 2) + 1, K) for v0 in (-3, -1, -4, -5, 1)]
print('  짐작 정수 이웃(q(v)=-1, v=-3,-1,-4,-5,1):', nb); assert ans not in nb

# 선지 역대입: 선지 값 v → q(6)=v/6. 꼴마다 al을 정하고 (가)(나)를 따져도 셋이 남아 끝 조건의 부호 판단이 있어야 갈린다
surv = set()
for v in CH:
    for nm, form in [('둘 다 y=x', al * (x + 6) * (x - 2) + 1), ('234꼴', al * x * (x + 6) - 1), ('123꼴', al * x * (x - 2) - 1),
                     ('둘 다 y=-x', al * (x + 6) * (x - 2) - 1)]:
        for a0 in sp.solve(sp.Eq(form.subs(x, K), R(v, K)), al):
            q0 = form.subs(al, a0)
            if a0 > 0 and len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): surv.add(v)
print('  역대입으로 (가)(나)까지 맞는 선지:', sorted(surv)); assert surv == {42, 48, 54}

# ── 5. 가까운 원문 · N제의 핵심 방정식이 그대로 나오지 않음
assert sp.expand(qT - (x**2 / 2 - 4 * x + 7)) != 0                # N제 570 (x=2,6에서만): q=x^2/2-4x+7
assert sp.expand(qT.subs(x, x + 4) - (x**2 / 2 - 4 * x + 7).subs(x, x + 4)) != 0
assert sp.LC(qT, x) != R(1, 2) and sp.LC(qT, x) != R(1, 4)         # 570 · 원문의 포물선과 폭이 다름(평행이동 아님)
fT = sp.expand(x * qT)
assert sp.expand(fT - x - x**2 * (sp.LC(fT, x) * x + sp.Poly(fT, x).coeff_monomial(x**2))) != 0   # M55 꼴(f-x가 x^2 인수) 아님
assert sp.diff(fT, x).subs(x, 3) != 0                              # D40 꼴(주어진 점이 극점) 아님
print('ALL OK')
