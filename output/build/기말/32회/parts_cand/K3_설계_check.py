# -*- coding: utf-8 -*-
# 32회 17번 설계안 K3 (원문 I76) 확인 스크립트: 정답 · 유일성 · 짐작 값
import sympy as sp
x, t, al = sp.symbols('x t alpha', real=True)
R = sp.Rational
M, N, K = 1, 3, 4           # (나)의 두 자리, 묻는 자리 (3판: 0의 한쪽, 원문 2·6·8과 같은 배치)
FA, GB = 1, 1               # 끝 조건 f(1)×g(1)<0
CH = [4, 12, 20, 28, 36]; ANS = 2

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
    print(' ', k_, sp.expand(q), '근', roots_gp(q), 'f(1)', f(q, FA), 'g(1)', g(q, GB), 'f(4)', f(q, K))
assert len(cands) == 4

# 수치 격자 교차 확인(al 0.001~3, 0.001 간격): 4개가 되는 al은 위 특수값뿐
import numpy as np
for s1 in (1, -1):
    for s2 in (1, -1):
        hits = set()
        for a0 in np.arange(0.001, 4.0, 0.001):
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

# ── 2. 끝 조건 f(1)×g(1)<0 → 하나
name = {}
for k_, q in cands.items():
    rs = roots_gp(q)
    if rs == [0, 1, 2, 3] and sp.discriminant(q + 1, x) == 0: name['T'] = q    # 접하는 갈래(q(1)=q(3)=1, 꼭짓점 (2,-1))
    elif rs == [0, 1, 2, 3]: name['124'] = q         # q(0)=1, q(1)=-1, q(3)=1 (원문처럼 번갈아)
    elif rs == [-2, 0, 1, 3]: name['234'] = q        # q(0)=-1, q(1)=-1, q(3)=1 (숨은 근 -2)
    elif rs == [0, 1, 3, 4]: name['123'] = q         # q(0)=1, q(1)=-1, q(3)=-1
assert set(name) == {'T', '124', '234', '123'}
assert {k_[:2] for k_ in cands} == {(1, 1), (-1, 1), (-1, -1)}      # q(1)=1, q(3)=-1 은 근 5개라 탈락, q(1)=-1, q(3)=1 에서 둘
GV = {n: sp.simplify(g(q, GB)) for n, q in name.items()}
for n, q in name.items():
    num = sp.Integral(sp.Abs(t) * (sp.Abs(q.subs(x, t)) - 1), (t, 0, GB)).evalf(12)
    assert abs(num - GV[n]) < 1e-3, (n, num, GV[n])
    # 부호 읽기: 0과 1 사이에 |q|=1의 근이 없어 |q|-1의 부호가 한 가지 → 정적분 계산 없이 g(1)의 부호가 정해짐
    assert not [r for r in roots_gp(q) if 0 < r < GB], n
    sgn = sp.sign(abs(q.subs(x, R(GB, 2))) - 1); assert sgn == sp.sign(GV[n]) != 0
    for p_ in (R(1, 10), R(1, 3), R(2, 3), R(9, 10)): assert sp.sign(abs(q.subs(x, p_)) - 1) == sgn
    print(' ', n, sp.expand(q), ' f(1) =', f(q, FA), ' g(1) =', GV[n], '(구간 (0,1)에서 |q|-1 부호', sgn, ')', ' f(4) =', f(q, K))
FS = {n: sp.sign(f(q, FA)) for n, q in name.items()}; GS = {n: sp.sign(GV[n]) for n in name}
assert FS == {'T': 1, '124': -1, '234': -1, '123': -1} and GS == {'T': 1, '124': -1, '234': 1, '123': -1}
assert all(abs(f(q, FA)) == 1 for q in name.values())         # f(1)=q(1)=±1: 계산 없이 읽힘
good = [n for n in name if FS[n] * GS[n] < 0]
assert good == ['234']
# 곱 조건의 두 인수가 다 일한다: f(1)<0 만으로 셋, g(1)>0 만으로 둘
assert sorted(n for n in name if FS[n] < 0) == ['123', '124', '234'] and sorted(n for n in name if GS[n] > 0) == ['234', 'T']
qA = name['234']; assert sp.expand(qA - (x**2 / 3 - x / 3 - 1)) == 0
ans = f(qA, K); print('정답 f(4) =', ans)
assert ans == 12 == CH[ANS - 1] and ans not in (0, 4, M, N, K)
assert len(set(CH)) == 5 and len({b - a for a, b in zip(CH, CH[1:])}) == 1
assert sorted(f(q, K) for q in name.values()) == CH[:4]       # 후보 넷의 값이 선지 ①–④

# ── 3. 조건 빼 보기
print('ABLATION 17 끝 조건(곱의 부호): 필요(없으면 f(4) 후보', sorted(f(q, K) for q in name.values()), ')')
print('ABLATION 17 끝 조건의 f(1): 필요(g(1)>0 만으로는 28·12 둘) / g(1): 필요(f(1)<0 만으로는 4·12·20 셋)')
print('ABLATION 17 (가): 필요(없으면 al이 자유)')
print('ABLATION 17 (나): 필요(없으면 q가 정해지지 않음)')
qneg = -name['T']
assert len(roots_gp(qneg)) == 4 and crossing(qneg, M) and crossing(qneg, N)
print('ABLATION 17 최고차항의 계수 양수: 필요(-f도 (가)(나) 만족)')

# ── 4. 짐작 → 값 (모두 정답 아님)
u = sp.Symbol('u'); q570 = u**2 / 2 - 4 * u + 7
q570sub = sp.expand(q570.subs(u, 2 * x))                      # N제 570의 q를 u=2x로 옮김
assert sp.expand(q570sub - name['T']) == 0 and sp.expand(q570sub - qA) != 0   # 570과 치환 동치인 것은 접하는 갈래 = 오답
qo = x**2 / 4 - R(3, 2) * x + 1                               # 원문 I76의 q
assert sp.expand(qo.subs(x, 2 * x) - name['124']) == 0        # 원문을 x→2x로 줄인 것 = 번갈아 꼴 = 오답
assert f(qo, 6) * g(qo, 2) < 0 and f(qo, 8) == 40
flip = sorted(f(q, K) for n, q in name.items() if FS[n] * GS[n] > 0)
print('  부등호를 거꾸로(곱>0) 읽으면 통과 후보 f(4):', flip); assert flip == [4, 20, 28]
guess = {
 '접하는 그림 한 줄(y=1과 두 점, y=-1에 접함, 꼭짓점 2)': f(name['T'], K),
 'N제 570을 u=2x로 옮김': f(q570sub, K),
 '원문 꼴(세 점에서 q=1,-1,1 번갈아)': f(name['124'], K),
 '원문 답 40을 절반으로(원문을 x→2x로 줄임)': f(qo, 8) / 2,
 '원문 끝 조건 자리 그대로(f(3)×g(1)<0)로 읽음': [f(q, K) for n, q in name.items() if f(q, 3) * GV[n] < 0][0],
 'q(1)=q(3)=-1 쪽(근 0,1,3,4)': f(name['123'], K),
 '원문 함수 x^3/4-3x^2/2+x 대입': f(qo, K),
 '정수 짐작: q=x(x-1)-1': f(x * (x - 1) - 1, K),
 '정답 쪽에서 f(4)+4': ans + K,
 '큰 쪽 찍기': CH[-1], '작은 쪽 찍기': CH[0], '가운데 선지': CH[2],
 '꼴 맞추기: q(4)=3을 답으로': qA.subs(x, K),
}
for kk, v in guess.items():
    print('  짐작', kk, '→', v, '(선지 %s)' % (CH.index(v) + 1 if v in CH else '밖'))
    assert v != ans, kk
assert guess['접하는 그림 한 줄(y=1과 두 점, y=-1에 접함, 꼭짓점 2)'] == CH[3] == guess['N제 570을 u=2x로 옮김']
assert guess['원문 꼴(세 점에서 q=1,-1,1 번갈아)'] == CH[2] == guess['원문 답 40을 절반으로(원문을 x→2x로 줄임)'] == guess['원문 끝 조건 자리 그대로(f(3)×g(1)<0)로 읽음']
assert len([n for n, q in name.items() if f(q, 3) * GV[n] < 0]) == 1
assert guess['q(1)=q(3)=-1 쪽(근 0,1,3,4)'] == CH[0]
# 정수 이웃: 정답 쪽 숨은 근 -2 대신 -1, -3, -4 를 q=1의 근으로
nb = [f(sp.solve(sp.Eq((al * x * (x - 1) - 1).subs(x, v0), 1), al)[0] * x * (x - 1) - 1, K) for v0 in (-1, -3, -4)]
print('  짐작 정수 이웃(숨은 근 -1,-3,-4):', nb); assert ans not in nb

# 선지 역대입: 값 v → q(4)=v/4. 부호 조합 꼴마다 al을 풀어 (가)(나)까지 따져도 넷이 남고(판단 1),
# 남은 넷은 f(1)과 g(1)의 부호를 함께 봐야 갈린다(판단 2)
surv = {}
for v in CH:
    for s1 in (1, -1):
        for s2 in (1, -1):
            form = al * (x - M) * (x - N) + s1 + R(s2 - s1, N - M) * (x - M)
            for a0 in sp.solve(sp.Eq(form.subs(x, K), R(v, K)), al):
                q0 = form.subs(al, a0)
                if a0 > 0 and len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): surv[v] = q0
print('  역대입으로 (가)(나)까지 맞는 선지:', sorted(surv)); assert set(surv) == {4, 12, 20, 28}
assert [v for v, q0 in surv.items() if f(q0, FA) * g(q0, GB) < 0] == [12]

# ── 5. 가까운 원문 · N제의 핵심 방정식이 정답 갈래에서 나오지 않음
assert sp.discriminant(qA + 1, x) != 0 and sp.discriminant(qA - 1, x) != 0      # 접함(570) 아님
assert (qA.subs(x, 0), qA.subs(x, 1), qA.subs(x, 3)) == (-1, -1, 1)              # 번갈아 꼴(원문 · 567-575) 아님
assert roots_gp(qA)[0] < 0 and all(r >= 0 for nn in ('T', '124', '123') for r in roots_gp(name[nn]))   # 음수 근은 정답 쪽에만
fA = sp.expand(x * qA)
assert sp.factor(fA + x) == x**2 * (x - 1) / 3 and len(sp.roots(sp.Poly(fA - x, x))) == 3   # M55 꼴(f-x가 x^2 인수) 아님
assert sp.diff(fA, x).subs(x, 1) != 0 and sp.diff(fA, x).subs(x, 3) != 0         # D40 꼴(주어진 점이 극점) 아님
assert (M, N) not in [(2, 6), (2, 10)]                                           # 인쇄된 N제 수치와 다름
print('ALL OK')
