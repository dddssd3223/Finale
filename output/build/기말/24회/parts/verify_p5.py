# -*- coding: utf-8 -*-
# 17번 후보 A17 3판 (J40-3 킬러 설계A·B) 검증 · author='claude'
import sympy as sp, numpy as np, os, re
t, k, tau = sp.symbols('t k tau', real=True)
R = sp.Rational
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS'][17]
C1, C2 = -4, 0                       # P의 목표 좌표, Q의 목표 좌표(원점)
v1 = 6*t**2 + 26*t - 16 + 2*k
v2 = 6*t - 2
x1 = k + sp.integrate(v1, (t, 0, t))
x2 = k + sp.integrate(v2, (t, 0, t))
assert sp.expand(x1 - (2*t**3 + 13*t**2 - 16*t + k*(2*t + 1))) == 0
assert sp.expand(x2 - (3*t**2 - 2*t + k)) == 0

def first_pass(xexpr, kv, C):
    poly = sp.Poly(sp.expand(xexpr.subs(k, kv) - C), t)
    rts = [r for r in sp.real_roots(poly) if r > 0]
    for r in sorted(set(rts)):
        if rts.count(r) % 2 == 1:
            return r
    return None
def condP(kv, tv): return first_pass(x1, kv, C1) == tv
def condQ(kv, tv): return first_pass(x2, kv, C2) == tv
def val(kv, tv): return sp.nsimplify(v1.subs({k: kv, t: tv}))

# ---------- k 와 무관한 근 점검(1판 결함)
for name, xe, C in (('P', x1, C1), ('Q', x2, C2)):
    bc = sp.Poly(sp.expand(xe), k).coeff_monomial(k)
    assert [z for z in sp.solve(bc, t) if z.is_real and z > 0] == []
    print(f'{name}: k 의 계수 {bc} → t>0 에서 0 아님')
D = sp.expand(x1 - x2)
bD = sp.Poly(D, k).coeff_monomial(k)
assert sp.expand(bD - 2*t) == 0       # x1-x2 = C1-C2 를 보아도 k 없이 정해지는 양의 시각 없음
print('위치의 차', sp.factor(D), ': k 의 계수 2t, x1-x2=-4 에도 k 무관 근 없음')

# ---------- 후보 만들기: k 소거
kQ = sp.solve(sp.Eq(x2.subs(t, tau), C2), k)[0]
assert sp.expand(kQ - (-3*tau**2 + 2*tau)) == 0
cub = sp.expand(x1.subs(t, tau).subs(k, kQ) - C1)
assert sp.expand(cub + 2*(tau - 1)*(2*tau - 1)*(tau - 2)) == 0
sols = sp.solve([x1.subs(t, tau) - C1, x2.subs(t, tau) - C2], [k, tau], dict=True)
sols = {(s[k], s[tau]) for s in sols if s[tau].is_real and s[tau] > 0}
CANDS = {'t12': (R(1, 4), R(1, 2)), 't1': (-1, 1), 't2': (-8, 2)}
assert sols == set(CANDS.values()), sols
print('후보 (k, tau):', sorted(sols, key=lambda p: p[1]))

# ---------- 후보표(조건마다 따로)
print('갈래  k     tau  P처음 Q처음  P속도')
TAB = {}
for n, (kv, tv) in CANDS.items():
    row = (condP(kv, tv), condQ(kv, tv), val(kv, tv)); TAB[n] = row
    print(f'{n:4} {str(kv):5} {str(tv):4} {row[0]!s:5} {row[1]!s:5} {row[2]}')
assert [n for n in TAB if not TAB[n][0]] == ['t1']        # P 처음이 t1 만 버림
assert [n for n in TAB if not TAB[n][1]] == ['t12']       # Q 처음이 t12 만 버림
assert [n for n in TAB if TAB[n][0] and TAB[n][1]] == ['t2']
ANS = TAB['t2'][2]
# 가장 이른 후보 = 정답 금지, 정답 = 가장 늦은 후보
taus = sorted(tv for kv, tv in CANDS.values())
assert CANDS['t2'][1] == taus[-1] and TAB['t12'][2] != ANS
print('가장 이른 후보(1/2)는 오답, 정답은 가장 늦은 후보(2)')
# 탈락 판정 = 극값 높이 비교
q_min = x2.subs(k, R(1, 4)).subs(t, R(1, 3)); assert q_min == R(-1, 12) and q_min < C2
assert first_pass(x2, R(1, 4), C2) == R(1, 6)
vr = [r for r in sp.solve(v1.subs(k, -1), t) if r > 0][0]          # P 극소 시각(k=-1)
assert vr < 1 and x1.subs({k: -1, t: vr}) < C1 and v1.subs({k: -1, t: 0}) < 0 and x1.subs({k: -1, t: 0}) > C1
assert first_pass(x1, -1, C1) < 1                                   # 극소 전에 이미 -4 아래로
print('탈락: Q 최소 위치 -1/12<0 (k=1/4), P 는 -1 에서 왼쪽 출발해 1 전에 -4 통과 (k=-1)')
# 정답 갈래 확인도 P 의 되돌아옴을 읽어야 함
assert sp.expand(v1.subs(k, -8) - 2*(3*t + 16)*(t - 1)) == 0
assert x1.subs({k: -8, t: 1}) == -25 and x1.subs({k: -8, t: 0}) == -8
assert sp.expand(x1.subs(k, -8) - C1 - (t - 2)*(2*t**2 + 17*t + 2)) == 0
assert sp.expand(x2.subs(k, -8) - (t - 2)*(3*t + 4)) == 0
# 단순 교차·출발점이 목표가 아님
for n, (kv, tv) in CANDS.items():
    assert v1.subs({k: kv, t: tv}) != 0 and v2.subs(t, tv) != 0
    assert kv != C1 and kv != C2

# ---------- 격자 점검
def fp_num(c):
    r = sorted(z.real for z in np.roots(c) if abs(z.imag) < 1e-9 and z.real > 1e-12)
    return r[0] if r else None
hits = set()
for kv in np.linspace(-20, 20, 40001):
    a = fp_num([2, 13, -16 + 2*kv, kv - C1]); b = fp_num([3, -2, kv - C2])
    if a is not None and b is not None and abs(a - b) < 2e-3:
        hits.add(round(float(kv), 2))
assert hits and all(abs(h + 8) < 0.2 for h in hits), sorted(hits)[:10]
print('격자: 같은 처음 통과 시각 근처 k 범위', min(hits), max(hits), '(-8 근처뿐)')

# ---------- 선지
ch = IT['choices']; vals = [sp.Integer(int(c)) for c in ch]
diffs = {vals[i + 1] - vals[i] for i in range(4)}
assert len(diffs) == 1 and diffs.pop() > 0, '오름차순 등차'
assert IT['ans'] == 5 and vals[4] == ANS and ANS.is_integer
assert [sp.Integer(int(w)) for w in IT['wrongs']] == [TAB['t1'][2], TAB['t12'][2]]
print('선지', vals, '정답 번호', IT['ans'])

# ---------- 빼 보기
assert {TAB[n][2] for n in TAB if TAB[n][1]} == {14, ANS}      # P 처음 빼면 t1 도
assert {TAB[n][2] for n in TAB if TAB[n][0]} == {-1, ANS}      # Q 처음 빼면 t12 도
print('ABLATION P처음 제거 →', sorted({TAB[n][2] for n in TAB if TAB[n][1]}))
print('ABLATION Q처음 제거 →', sorted({TAB[n][2] for n in TAB if TAB[n][0]}))

# ---------- 우회 점검 6
int_k = [n for n, (kv, tv) in CANDS.items() if sp.sympify(kv).is_integer]
assert set(int_k) == {'t1', 't2'} and not (TAB['t1'][0] and TAB['t1'][1])
print('① 정수 짐작: 정수 k 후보', int_k, '중 하나는 오답')
pos = [v for v in vals if v > 0]; assert len(pos) >= 2 and ANS in pos
print('② 범위 논법: 양수 선지', pos)
assert CANDS['t2'][1] not in (C1, C2)
for keep in (0, 1):
    s = {TAB[n][2] for n in TAB if TAB[n][keep]}
    assert len(s) == 2 and s <= set(vals)
print('④ 선지 소거: 조건 하나만으로는 둘씩 남고 모두 선지')
assert sp.expand(v1.subs(k, kQ).subs(t, tau) - (30*tau - 16)) == 0
rev = []
for vv in vals:
    r = sp.Rational(vv + 16, 30)
    if r > 0 and sp.expand(cub.subs(tau, r)) == 0:
        kv = kQ.subs(tau, r)
        if condP(kv, r) and condQ(kv, r): rev.append(vv)
assert rev == [ANS]
print('⑤ 선지 역대입: v1=30τ-16 로 τ 를 되찾아 다섯 번 대입 + 같은 처음 판정(정공과 비용 비슷, note 에 위험으로 기록)')
assert [r for r in range(-6, 7) if cub.subs(tau, r) == 0] == [1, 2]
assert TAB['t1'][2] != ANS and TAB['t12'][2] != ANS
print('⑥ 대입 첫 근(1)·가장 이른 근(1/2) 모두 오답, k 무관 근 경로 없음')

# ---------- 채움 선지 실수 경로
fill = {-16, 29}; hit = []
for nm, (a, b, c1, c2) in {'P출발점누락': (x1 - k, x2, C1, C2), 'Q출발점누락': (x1, x2 - k, C1, C2),
                            '목표맞바꿈': (x1, x2, C2, C1), 'P의 2kt누락': (x1 - 2*k*t, x2, C1, C2),
                            '목표부호': (x1, x2, 4, C2)}.items():
    kk = sp.solve(sp.Eq(b.subs(t, tau), c2), k)
    if not kk: continue
    eq = sp.numer(sp.together(sp.expand(a.subs(t, tau).subs(k, kk[0]) - c1)))
    for r in sp.Poly(eq, tau).all_roots():
        if r.is_real and r > 0:
            vv = sp.nsimplify(v1.subs({k: kk[0].subs(tau, r), t: r}))
            if vv in fill: hit.append((nm, vv))
print('채움 선지에 닿는 흔한 실수 경로:', hit if hit else '없음(채움으로 표기)')

# ---------- 원문 J40 확인
def meets(kv):
    return sorted(set([1] + [r for r in sp.real_roots(sp.Poly(t**2 - 4*t + kv, t)) if r > 0]))
assert meets(4) == [1, 2] and meets(5) == [1]
assert min(kv for kv in range(1, 20) if meets(kv) == [1]) == 5
print('원문 J40 답 5 확인')
print('ALL OK')
