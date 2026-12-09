# -*- coding: utf-8 -*-
# 17번 후보 A17 2판 (J40 킬러 설계A·B) 검증 · author='claude'
import sympy as sp, numpy as np, os, re, math
t, k, tau, V = sp.symbols('t k tau V', real=True)
R = sp.Rational
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS'][17]
C1, C2 = 7, 15                      # P의 목표 좌표, Q의 목표 좌표
v1 = 3*t**2 - 12*t + 12 + k
v2 = -4*t + 12
x1 = sp.integrate(v1, (t, 0, t))            # P는 원점에서 출발
x2 = 2*k + sp.integrate(v2, (t, 0, t))      # Q는 좌표 2k에서 출발
assert sp.expand(x1 - (t**3 - 6*t**2 + 12*t + k*t)) == 0
assert sp.expand(x2 - (-2*t**2 + 12*t + 2*k)) == 0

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

# ---------- k 와 무관한 근(1판 결함) 점검: 위치 = A(t) + k*b(t)
for name, xe, C in (('P', x1, C1), ('Q', x2, C2)):
    bcoef = sp.Poly(sp.expand(xe), k).coeff_monomial(k)
    A = sp.expand(xe - k*bcoef)
    zs = [z for z in sp.solve(bcoef, t) if z.is_real and z >= 0]
    kfree = [z for z in zs if z > 0 or A.subs(t, z) == C]
    assert kfree == [], (name, zs)
    print(f'{name}: k 의 계수 {bcoef} → t>0 에서 0 이 아님, k 와 무관한 근 없음')
D = sp.expand(x1 - x2)
bD = sp.Poly(D, k).coeff_monomial(k)
assert sp.expand(bD - (t - 2)) == 0 and (D - k*bD).subs(t, 2) == -8
assert sp.gcd(sp.Poly(sp.expand(D - k*bD), t), sp.Poly(bD, t)).degree() == 0
print('위치의 차', D, ': t=2 에서 -8, k 와 무관하게 만나는 시각 없음(원문 인수 t-1 없음)')

# ---------- 후보 만들기: k 소거
kQ = sp.solve(sp.Eq(x2.subs(t, tau), C2), k)[0]
assert sp.expand(2*kQ - (2*tau**2 - 12*tau + 15)) == 0
cub = sp.expand(2*(x1.subs(t, tau).subs(k, kQ) - C1))
assert sp.expand(cub - (4*tau**3 - 24*tau**2 + 39*tau - 14)) == 0
assert sp.expand(cub - (tau - 2)*(2*tau - 1)*(2*tau - 7)) == 0
taus = sorted(r for r in sp.solve(cub, tau) if r > 0)
assert taus == [R(1, 2), 2, R(7, 2)]
sols = sp.solve([x1.subs(t, tau) - C1, x2.subs(t, tau) - C2], [k, tau], dict=True)
sols = {(s[k], s[tau]) for s in sols if s[tau].is_real and s[tau] > 0}
CANDS = {'t2': (R(-1, 2), 2), 't72': (R(-5, 4), R(7, 2)), 't12': (R(19, 4), R(1, 2))}
assert sols == set(CANDS.values()), sols
print('후보 (k, tau):', sorted(sols, key=lambda p: p[1]))

# ---------- 후보표(조건마다 따로)
print('갈래  k      tau  P처음 Q처음  P속도')
TAB = {}
for n, (kv, tv) in CANDS.items():
    assert x1.subs({k: kv, t: tv}) == C1 and x2.subs({k: kv, t: tv}) == C2
    row = (condP(kv, tv), condQ(kv, tv), val(kv, tv)); TAB[n] = row
    print(f'{n:4} {str(kv):6} {str(tv):4} {row[0]!s:5} {row[1]!s:5} {row[2]}')
assert [n for n in TAB if not TAB[n][0]] == ['t2']      # P 처음이 t2 만 버림
assert [n for n in TAB if not TAB[n][1]] == ['t72']     # Q 처음이 t72 만 버림
assert [n for n in TAB if TAB[n][0] and TAB[n][1]] == ['t12']
ANS = TAB['t12'][2]
# 탈락 판정은 구간 (0, tau) 안의 다른 근
assert sp.expand(2*(x1.subs(k, R(-1, 2)) - C1) - (t - 2)*(2*t**2 - 8*t + 7)) == 0
assert first_pass(x1, R(-1, 2), C1) == 2 - sp.sqrt(2)/2
assert sp.expand(-2*(x2.subs(k, R(-5, 4)) - C2) - (2*t - 5)*(2*t - 7)) == 0
assert first_pass(x2, R(-5, 4), C2) == R(5, 2)
assert sp.expand(4*(x1.subs(k, R(19, 4)) - C1) - (2*t - 1)*(2*t**2 - 11*t + 28)) == 0
assert sp.expand(-2*(x2.subs(k, R(19, 4)) - C2) - (2*t - 1)*(2*t - 11)) == 0
# 단순 교차(접하지 않음)·출발점이 목표 좌표가 아님
for n, (kv, tv) in CANDS.items():
    assert v1.subs({k: kv, t: tv}) != 0 and v2.subs(t, tv) != 0
    assert 2*kv != C2
# P 탈락 판정은 극댓값 높이로도 같다: k=-1/2 에서 v1 의 작은 근에서 x1 > 7
r_small = min(sp.solve(v1.subs(k, R(-1, 2)), t))
assert r_small < 2 and x1.subs(k, R(-1, 2)).subs(t, r_small) > C1

# ---------- 격자 점검: k 를 바꿔도 두 처음 통과 시각이 같아지는 곳은 정답 근처뿐
def fp_num(c):
    r = sorted(z.real for z in np.roots(c) if abs(z.imag) < 1e-9 and z.real > 1e-12)
    return r[0] if r else None
hits = set()
for kv in np.linspace(-20, 20, 40001):
    a = fp_num([1, -6, 12 + kv, -C1]); b = fp_num([-2, 12, 2*kv - C2])
    if a is not None and b is not None and abs(a - b) < 2e-3:
        hits.add(round(float(kv), 2))
assert hits and all(abs(h - 4.75) < 0.05 for h in hits), sorted(hits)[:10]
print('격자: 같은 처음 통과 시각 근처 k =', sorted(hits))

# ---------- 선지
ch = IT['choices']
def cval(c):
    m = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if m: return (-1 if m.group(1) else 1)*R(int(m.group(2)), int(m.group(3)))
    return sp.Rational(c)
vals = [cval(c) for c in ch]
diffs = {vals[i + 1] - vals[i] for i in range(4)}
assert len(diffs) == 1 and diffs.pop() > 0, '오름차순 등차'
assert IT['ans'] == 5 and vals[4] == ANS
for w in IT['wrongs']: assert w in ch
assert cval(IT['wrongs'][0]) == TAB['t2'][2] and cval(IT['wrongs'][1]) == TAB['t72'][2]
print('선지', vals, '정답 번호', IT['ans'])
# 묻는 값은 k 에 일차가 아님(후보 위에서 tau 의 이차식)
assert sp.expand(v1.subs(k, kQ).subs(t, tau) - (4*tau**2 - 18*tau + R(39, 2))) == 0

# ---------- 빼 보기
assert {TAB[n][2] for n in TAB if TAB[n][1]} == {R(-1, 2), ANS}     # P 처음 빼면 t2 도
assert {TAB[n][2] for n in TAB if TAB[n][0]} == {R(11, 2), ANS}     # Q 처음 빼면 t72 도
print('ABLATION P처음 제거 → 값', sorted({TAB[n][2] for n in TAB if TAB[n][1]}))
print('ABLATION Q처음 제거 → 값', sorted({TAB[n][2] for n in TAB if TAB[n][0]}))
noQ = sp.solve(sp.Eq((x2 - 2*k).subs(t, tau), C2), tau)
assert all(not r.is_rational for r in noQ)
print('ABLATION Q 출발점 2k 제거 → tau =', noQ, '(무리수, k 는 P 식에만)')

# ---------- 우회 점검 6
# ① 정수 짐작
assert all(not sp.sympify(kv).is_integer for kv, tv in CANDS.values())
assert [n for n, (kv, tv) in CANDS.items() if sp.sympify(tv).is_integer] == ['t2'] and not TAB['t2'][0]
print('① 정수 짐작: 후보 k 모두 비정수, 정수 시각 후보 2 는 탈락')
# ② 범위 논법: P 는 원점(<7)에서 처음 7 에 닿으므로 v1>0 — 양수 선지가 둘 이상
pos = [v for v in vals if v > 0]
assert len(pos) >= 2 and ANS in pos and R(11, 2) in pos
print('② 범위 논법: 속도 양수 선지', pos)
# ③ 구간 끝 일치
body_nums = {0, 2, 3, 4, 7, 12, 15}
assert CANDS['t12'][1] not in body_nums
# ④ 선지 소거
for keep in (0, 1):
    s = {TAB[n][2] for n in TAB if TAB[n][keep]}
    assert len(s) == 2 and s <= set(vals)
print('④ 선지 소거: 조건 하나만으로는 둘씩 남고 모두 선지')
# ⑤ 선지 역대입: V → 8tau^2-36tau+39=2V → x1(tau)=7 확인 → 처음 판정
rev_subs = 0
for vv in vals:
    rts = [r for r in sp.solve(8*tau**2 - 36*tau + 39 - 2*vv, tau) if r.is_real and r > 0]
    if vv in (R(5, 2), R(17, 2)): assert all(not r.is_rational for r in rts)
    rev_subs += len(rts)
    ok = []
    for r in rts:
        kv = kQ.subs(tau, r)
        if sp.simplify(x1.subs({k: kv, t: r}) - C1) == 0 and condP(kv, r) and condQ(kv, r): ok.append(r)
    assert ok == ([R(1, 2)] if vv == ANS else [])
assert rev_subs >= 6
print('⑤ 선지 역대입: 이차방정식 5개·대입', rev_subs, '번 뒤 같은 판정 — 정공(삼차 하나)보다 싸지 않음')
# ⑥ 첫 갈래 정답 금지 + k 와 무관한 근 경로
assert [r for r in range(-6, 7) if cub.subs(tau, r) == 0] == [2] and TAB['t2'][2] != ANS
for xe, C in ((x1, C1), (x2, C2)):
    # 위치 방정식을 k 에 대해 묶었을 때 k 없이 정해지는 양의 시각이 없음
    bc = sp.Poly(sp.expand(xe - C), k).coeff_monomial(k)
    assert [z for z in sp.solve(bc, t) if z.is_real and z > 0] == []
# 위치의 차의 k 무관 인수(원문 습관)도 없음
assert sp.factor(D).func != sp.Mul or all(sp.Poly(f, t).degree() == 0 or k in f.free_symbols for f in sp.factor(D).args)
print('⑥ 첫 갈래(대입 정수 근 2) 오답, k 와 무관한 근 경로 없음(P·Q·위치의 차)')

# ---------- 흔한 실수 경로(채움 선지 점검)
fill = {R(5, 2), R(17, 2)}
def paths():
    out = []
    variants = {
        'Q출발점누락': (x1, x2 - 2*k, C1, C2), 'Q출발점k': (x1, x2 - k, C1, C2),
        '목표맞바꿈': (x1, x2, C2, C1), 'P적분상수12누락': (x1 - 12*t, x2, C1, C2),
        'P출발점2k': (x1 + 2*k, x2, C1, C2), 'Q속도부호': (x1, 2*k + 2*t**2 + 12*t, C1, C2)}
    for nm, (a, b, c1, c2) in variants.items():
        kk = sp.solve(sp.Eq(b.subs(t, tau), c2), k)
        if not kk: continue
        eq = sp.numer(sp.together(sp.expand(a.subs(t, tau).subs(k, kk[0]) - c1)))
        for r in sp.Poly(eq, tau).all_roots():
            if r.is_real and r > 0:
                kv = kk[0].subs(tau, r)
                for vexpr in (v1, sp.diff(a, t)):
                    out.append((nm, sp.nsimplify(vexpr.subs({k: kv, t: r}))))
    return out
hitfill = [p for p in paths() if p[1] in fill]
print('채움 선지에 닿는 흔한 실수 경로:', hitfill if hitfill else '없음(채움으로 표기)')

# ---------- 원문 J40 확인
def meets(kv):
    return sorted(set([1] + [r for r in sp.real_roots(sp.Poly(t**2 - 4*t + kv, t)) if r > 0]))
assert meets(4) == [1, 2] and meets(5) == [1]
assert min(kv for kv in range(1, 20) if meets(kv) == [1]) == 5
print('원문 J40 답 5 확인')
print('ALL OK')
