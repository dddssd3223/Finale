# -*- coding: utf-8 -*-
# 32회 17번 설계안 K3 (원문 I76) 확인 스크립트: 정답 · 유일성 · 짐작 값
import sympy as sp
x, t, al = sp.symbols('x t alpha', real=True)
R = sp.Rational
M, N, K = -6, 2, 6          # (나)의 두 자리, 묻는 자리
CH = [42, 48, 54, 60, 66]; ANS = 2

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
    u = sp.Integer(u); pts = [r for r in set(roots_gp(q)) | {r for r in sp.roots(sp.Poly(q, x)) if r.is_real} if min(0, u) < r < max(0, u)]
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

# ── 2. 끝 조건 f(7)×g(-6)<0 → 하나
name = {}
for k_, q in cands.items():
    rs = roots_gp(q)
    if rs == [-6, -2, 0, 2]: name['T'] = q           # 접하는 갈래(q(-6)=q(2)=1, 꼭짓점 -1)
    elif rs == [-6, -4, 0, 2]: name['134'] = q       # q(-6)=1, q(0)=-1, q(2)=1 (원문처럼 번갈아)
    elif rs == [-8, -6, 0, 2]: name['234'] = q       # q(-6)=-1, q(0)=-1, q(2)=1
    elif rs == [-6, 0, 2, 8]: name['123'] = q
assert set(name) == {'T', '134', '234', '123'}
G6 = {n: sp.simplify(g(q, -6)) for n, q in name.items()}
for n, q in name.items():
    num = sp.Integral(sp.Abs(t) * (sp.Abs(q.subs(x, t)) - 1), (t, 0, -6)).evalf(12)
    assert abs(num - G6[n]) < 1e-3, (n, num, G6[n])        # 수치 적분과 일치
    print(' ', n, 'g(-6) =', G6[n], '≈', sp.N(G6[n], 6), ' f(7) =', f(q, 7), ' f(6) =', f(q, K))
assert G6['234'] == R(-27, 2) and G6['T'] > 0 and G6['134'] > 0 and G6['123'] > 0
assert G6['134'] == R(139, 9) - 40 * sp.sqrt(10) / 9          # 54 쪽은 부호 읽기만으로 안 되고 계산해야 양수(약 1.39)
assert all(f(q, 7) > 0 for q in name.values())                # f(7)은 넷 다 양수 → 곱 조건은 g(-6)<0 쪽만 일함
good = {n: q for n, q in name.items() if f(q, 7) * G6[n] < 0}
assert list(good) == ['234']
qA = good['234']; assert sp.expand(qA - (x**2 / 8 + 3 * x / 4 - 1)) == 0
ans = f(qA, K); print('정답 f(6) =', ans)
assert ans == 48 == CH[ANS - 1] and ans not in (0, 4, M, N, K, 7)
assert len(set(CH)) == 5 and len({b - a for a, b in zip(CH, CH[1:])}) == 1
# 원문 꼴 f(6)×g(2)<0 처럼 g를 0 가까운 음수 자리에서 읽으면(-1..-4) 48·54 쪽 부호가 같아 갈리지 않음
for b in (-1, -2, -3, -4):
    assert sp.sign(g(name['234'], b)) == sp.sign(g(name['134'], b)) == -1

# ── 3. 조건 빼 보기
print('ABLATION 17 끝 조건(곱의 부호): 필요(없으면 f(6) 후보', sorted(f(q, K) for q in name.values()), ')')
print('ABLATION 17 (가): 필요(없으면 q(-6)=-1, q(2)=1 쪽도 al이 자유)')
print('ABLATION 17 (나): 필요(없으면 q가 정해지지 않음)')
qneg = -name['T']
assert len(roots_gp(qneg)) == 4 and crossing(qneg, M) and crossing(qneg, N)
print('ABLATION 17 최고차항의 계수 양수: 필요(-f도 (가)(나) 만족)')

# ── 4. 짐작 → 값 (모두 정답 아님)
u = sp.Symbol('u'); q570 = u**2 / 2 - 4 * u + 7
q570sub = sp.expand(q570.subs(u, (x + 10) / 2))               # N제 570의 q를 일차 치환
assert sp.expand(q570sub - name['T']) == 0 and sp.expand(q570sub - qA) != 0   # 570과 치환 동치인 것은 접하는 갈래 = 오답
# 방향을 안 뒤집고 g(-6)의 부호를 반대로 읽으면 통과하는 후보
noflip = sorted(f(q, K) for n, q in name.items() if f(q, 7) * (-G6[n]) < 0)
print('  방향 안 뒤집음 → 통과 후보 f(6):', noflip); assert ans not in noflip and 42 in noflip
guess = {
 '접하는 그림 한 줄(y=1과 두 점, y=-1에 접함, 꼭짓점 -2)': f(name['T'], K),
 'N제 570을 u=(x+10)/2로 옮김': f(q570sub, K),
 '원문 꼴(세 점에서 q=1,-1,1 번갈아)': f(name['134'], K),
 '54 쪽 g(-6)을 계산하지 않고 (-4,0)의 부호만 읽어 음수로 봄': f(name['134'], K),
 '0도 교차근, f(2)<0 쪽(근 -6,0,2,8)': f(name['123'], K),
 '원문 함수 x^3/4-3x^2/2+x 대입': f(x**2 / 4 - R(3, 2) * x + 1, K),
 '정수 짐작: f(x)+x=x^2(x+6)': f(x * (x + 6) - 1, K),
 '정답 쪽에서 f(6)+6 (f(x)+x=x^2(x+6)/8의 값)': ans + K,
 '54 쪽에서 f(6)+6': f(name['134'], K) + K,
 '54 쪽에서 f(7)을 답으로': f(name['134'], 7),
 '큰 쪽 찍기': CH[-1], '작은 쪽 찍기': CH[0], '가운데 선지': CH[2],
 '꼴 맞추기: q(6)=8을 답으로': qA.subs(x, K),
}
for kk, v in guess.items():
    print('  짐작', kk, '→', v, '(선지 %s)' % (CH.index(v) + 1 if v in CH else '밖'))
    assert v != ans, kk
assert guess['접하는 그림 한 줄(y=1과 두 점, y=-1에 접함, 꼭짓점 -2)'] == CH[0]
assert guess['원문 꼴(세 점에서 q=1,-1,1 번갈아)'] == CH[2] and guess['54 쪽에서 f(6)+6'] == CH[3]
# 정수 이웃: 정답 쪽 숨은 근 -8 대신 -7, -9, -10 을 q=1의 근으로
nb = [f(sp.solve(sp.Eq((al * x * (x + 6) - 1).subs(x, v0), 1), al)[0] * x * (x + 6) - 1, K) for v0 in (-7, -9, -10)]
print('  짐작 정수 이웃(숨은 근 -7,-9,-10):', nb); assert ans not in nb

# 선지 역대입: 값 v → q(6)=v/6. 꼴을 가정해 (가)(나)까지 따져도 셋이 남고(판단 1: 후보 세우기),
# 남은 셋은 g(-6)의 부호(판단 2: 방향 + 54 쪽 계산)를 봐야 갈린다
surv = {}
for v in CH:
    for nm, form in [('둘 다 y=x', al * (x + 6) * (x - 2) + 1), ('234꼴', al * x * (x + 6) - 1), ('123꼴', al * x * (x - 2) - 1),
                     ('둘 다 y=-x', al * (x + 6) * (x - 2) - 1)]:
        for a0 in sp.solve(sp.Eq(form.subs(x, K), R(v, K)), al):
            q0 = form.subs(al, a0)
            if a0 > 0 and len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): surv[v] = q0
print('  역대입으로 (가)(나)까지 맞는 선지:', sorted(surv)); assert set(surv) == {42, 48, 54}
assert [v for v, q0 in surv.items() if f(q0, 7) * g(q0, -6) < 0] == [48]
assert all(f(q0, 7) > 0 for q0 in surv.values())             # f(7)만으로는 하나도 안 갈림

# ── 5. 가까운 원문 · N제의 핵심 방정식이 정답 갈래에서 나오지 않음
assert sp.discriminant(qA + 1, x) != 0 and sp.discriminant(qA - 1, x) != 0      # 접함(570) 아님
assert (qA.subs(x, -6), qA.subs(x, 0), qA.subs(x, 2)) == (-1, -1, 1)             # 번갈아 꼴(원문 · 567-575) 아님
fA = sp.expand(x * qA)
assert sp.expand(fA - x).coeff(x, 1) != 0                                        # M55 꼴(f-x가 x^2 인수) 아님
assert sp.diff(fA, x).subs(x, -6) != 0 and sp.diff(fA, x).subs(x, 2) != 0        # D40 꼴(주어진 점이 극점) 아님
print('ALL OK')
