# -*- coding: utf-8 -*-
# 17번 후보 A17 (J40 킬러 설계A·B) 검증 · author='claude'
import sympy as sp, os
t, k, tau, V = sp.symbols('t k tau V', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
C = -9
v1 = 3*t**2 - 10*t - k
v2 = -8*t - 2*k
x1 = 2*k + sp.integrate(v1, (t, 0, t))
x2 = 3*k + sp.integrate(v2, (t, 0, t))
D = sp.expand(x1 - x2)
assert sp.expand(D - (t - 1)*(t**2 + k)) == 0
print('x1-x2 =', sp.factor(D))

def first_pass(xexpr, kv):
    """출발 후 위치가 C를 처음으로 '지나는'(부호가 바뀌는) 시각"""
    poly = sp.Poly(sp.expand(xexpr.subs(k, kv) - C), t)
    rts = sorted(r for r in sp.real_roots(poly) if r > 0)
    for r in rts:
        mult = sum(1 for s in sp.real_roots(poly) if s == r)
        if mult % 2 == 1:
            return r
    return None

def cond_meet(kv, tv): return x1.subs({k: kv, t: tv}) == C and x2.subs({k: kv, t: tv}) == C
def cond_P(kv, tv): return first_pass(x1, kv) == tv
def cond_Q(kv, tv): return first_pass(x2, kv) == tv
def val(kv, tv): return v1.subs({k: kv, t: tv})

# ---------- 후보 만들기: 그 시각 tau 에 두 점이 C 에서 만남
# 갈래 A: tau=1
kA = sp.solve(sp.Eq(x2.subs(t, 1), C), k)
assert kA == [-5]
# 갈래 B: k=-tau^2
cub = sp.expand(x2.subs(k, -tau**2).subs(t, tau) - C)
assert sp.expand(cub - (2*tau**3 - 7*tau**2 + 9)) == 0
assert sp.expand(sp.factor(cub) - (tau + 1)*(2*tau - 3)*(tau - 3)) == 0
tB = [r for r in sp.solve(cub, tau) if r > 0]
assert sorted(tB) == [R(3, 2), 3]
CANDS = {'t1': (-5, 1), 't3': (-9, 3), 't32': (R(-9, 4), R(3, 2))}
# 완전성: 만남 연립의 해 (k, tau>0) 는 위 셋뿐
sols = sp.solve([D.subs(t, tau), x2.subs(t, tau) - C], [k, tau], dict=True)
sols = {(s[k], s[tau]) for s in sols if s[tau].is_real and s[tau] > 0}
assert sols == set(CANDS.values()), sols
print('후보(k, tau):', sorted(sols, key=lambda p: p[1]))

# ---------- 후보표(조건마다 따로)
print('갈래   k      tau   만남  P처음 Q처음  P속도')
TAB = {}
for n, (kv, tv) in CANDS.items():
    row = (cond_meet(kv, tv), cond_P(kv, tv), cond_Q(kv, tv), val(kv, tv))
    TAB[n] = row
    print(f'{n:5} {str(kv):6} {str(tv):5} {row[0]!s:5} {row[1]!s:5} {row[2]!s:5} {row[3]}')
assert all(r[0] for r in TAB.values())
assert [n for n in TAB if not TAB[n][1]] == ['t1']          # P 처음이 t1 만 버림
assert [n for n in TAB if not TAB[n][2]] == ['t3']          # Q 처음이 t3 만 버림
alive = [n for n in TAB if TAB[n][1] and TAB[n][2]]
assert alive == ['t32']
ANS = TAB['t32'][3]
# 탈락 판정은 구간 안의 다른 근(대입 한 줄 아님)
assert first_pass(x1, -5) == 2 - sp.sqrt(3) and 0 < 2 - sp.sqrt(3) < 1
assert first_pass(x2, -9) == R(3, 2)
assert sp.expand(x1.subs(k, -9) - C - (t - 3)*(t**2 - 2*t + 3)) == 0
assert sp.expand(4*(x1.subs(k, R(-9, 4)) - C) - (2*t - 3)*(2*t**2 - 7*t - 6)) == 0
assert sp.expand(-4*(x2.subs(k, R(-9, 4)) - C) - (2*t - 3)*(8*t + 3)) == 0
# 모두 단순 교차(접하지 않음): 그 시각 속도 ≠ 0
for n, (kv, tv) in CANDS.items():
    assert v1.subs({k: kv, t: tv}) != 0 and v2.subs({k: kv, t: tv}) != 0
# 출발점이 C 가 아님
for n, (kv, tv) in CANDS.items():
    assert 2*kv != C and 3*kv != C

# ---------- 격자 점검: k 를 촘촘히 바꿔도 두 처음 통과 시각이 같아지는 곳은 후보 근처뿐
import numpy as np
def fp_num(coeffs):
    r = np.roots(coeffs); r = sorted(z.real for z in r if abs(z.imag) < 1e-9 and z.real > 1e-12)
    return r[0] if r else None
hits = []
for kv in np.linspace(-20, 20, 40001):
    a = fp_num([1, -5, -kv, 2*kv - C]); b = fp_num([-4, -2*kv, 3*kv - C])
    if a is not None and b is not None and abs(a - b) < 2e-3:
        hits.append(round(kv, 2))
assert hits and all(abs(h - (-2.25)) < 0.05 for h in hits), hits[:10]
print('격자: 같은 처음 통과 시각 근처 k =', sorted(set(hits)))

# ---------- 선지
ch = IT['choices']
vals = [sp.Rational(c) for c in ch]
diffs = {vals[i] - vals[i + 1] for i in range(4)}
assert len(diffs) == 1 and diffs.pop() > 0, '내림차순 등차'
assert vals[IT['ans'] - 1] == ANS and IT['ans'] == 5
for w in IT['wrongs']: assert w in ch
assert sp.Rational(IT['wrongs'][0]) == TAB['t3'][3] and sp.Rational(IT['wrongs'][1]) == TAB['t1'][3]
assert len({ANS, TAB['t1'][3], TAB['t3'][3]}) == 3
print('선지', ch, '정답 번호', IT['ans'])
# 묻는 값이 k 에 일차가 아님: 갈래 B 에서 v1(tau)=4tau^2-10tau, k=-tau^2
assert sp.expand(v1.subs(k, -tau**2).subs(t, tau) - (4*tau**2 - 10*tau)) == 0

# ---------- 빼 보기
assert {TAB[n][3] for n in TAB if TAB[n][1]} == {6, ANS}          # Q 처음 빼면 τ=3 도
assert {TAB[n][3] for n in TAB if TAB[n][2]} == {-2, ANS}         # P 처음 빼면 τ=1 도
D_noK = sp.expand((t**3 - 5*t**2 - k*t) - (-4*t**2 - 2*k*t))
assert sp.rem(sp.Poly(D_noK, t), sp.Poly(t - 1, t)).as_expr() != 0
print('ABLATION P처음 제거 → 값', sorted({TAB[n][3] for n in TAB if TAB[n][2]}))
print('ABLATION Q처음 제거 → 값', sorted({TAB[n][3] for n in TAB if TAB[n][1]}))
print('ABLATION 출발점 k 제거 → 인수 t-1 소멸')

# ---------- 우회 점검 6
# ① 정수 짐작: 정수 k 후보는 모두 오답, 정답 k 는 정수 아님
int_c = [n for n, (kv, tv) in CANDS.items() if sp.sympify(kv).is_integer]
assert set(int_c) == {'t1', 't3'} and not sp.sympify(CANDS['t32'][0]).is_integer
print('① 정수 짐작: 정수 k 후보', int_c, '모두 탈락')
# ② 범위 논법: 만남만 쓰면 셋, 속도 부호(P가 왼쪽으로 지남 v1<0)로도 둘 이상
meet_only = {TAB[n][3] for n in TAB}
assert len(meet_only) == 3 and meet_only <= set(vals)
neg = {vv for vv in meet_only if vv < 0}
assert len(neg) >= 2
print('② 범위 논법: 만남만', sorted(meet_only), '부호 v1<0 만', sorted(neg))
# ③ 구간 끝 일치: 정답 시각은 1 도, 본문 수도 아님
assert CANDS['t32'][1] not in (0, 1, 2, 3, 9, 10, 8)
# ④ 선지 소거: 조건 하나만 쓰면 남는 값이 둘이고 모두 선지
for keep in (1, 2):
    s = {TAB[n][3] for n in TAB if TAB[n][keep]}
    assert len(s) == 2 and s <= set(vals)
print('④ 선지 소거: 조건 하나만으로는 둘씩 남음')
# ⑤ 선지 역대입: V 에서 tau 를 구해도 같은 연립·판정이 필요, V=10,2 는 무리수 tau
for vv in vals:
    rB = [r for r in sp.solve(4*tau**2 - 10*tau - vv, tau) if r.is_real and r > 0]
    ok = [r for r in rB if cond_meet(-r**2, r) and cond_P(-r**2, r) and cond_Q(-r**2, r)]
    if vv in (10, 2): assert all(not r.is_rational for r in rB)
    if vv == ANS: assert ok == [R(3, 2)]
    else: assert ok == []
print('⑤ 선지 역대입: 같은 판정 필요, 정답 외 통과 없음')
# ⑥ 첫 갈래 정답 아님: t=1 갈래와 대입 정수근 3 모두 오답
assert TAB['t1'][3] != ANS and TAB['t3'][3] != ANS
assert [r for r in range(-5, 6) if cub.subs(tau, r) == 0] == [-1, 3]
print('⑥ 첫 갈래(t=1)·대입 정수근(3) 모두 오답, 정답 근은 인수분해로만')

# ---------- 원문 J40 확인: (t-1)(t^2-4t+k), 한 번만 만남 → 자연수 k 최솟값 5
def meets(kv):
    return sorted(set([1] + [r for r in sp.real_roots(sp.Poly(t**2 - 4*t + kv, t)) if r > 0]))
assert meets(4) == [1, 2] and meets(3) == [1, 3] and meets(5) == [1]
assert min(kv for kv in range(1, 20) if meets(kv) == [1]) == 5
print('원문 J40 답 5 확인')
print('ALL OK')
