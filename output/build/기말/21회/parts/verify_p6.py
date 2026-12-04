# -*- coding: utf-8 -*-
# A18 1판 (21회 18번 후보, 원문 M31, db_ref 'M31 킬러 설계A') 검증
# 원문 풀이 · k>0 전수 조사(정확 계산) · 정답 유일 · 선지 등차 · 갈래별 값 · 우회로 셋(정수 짐작 · 범위 논법 · 구간 끝) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, K = sp.symbols('x k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M31' and it['ans'] == 2 and it['db_ref'] == 'M31 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', 'g(t)', 'h(t)', r'\sum', 'Σ', '최댓값', '최솟값', '최대', '최소', '직선 \\(y=f('):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?') and r'f(x)=x^3-3kx^2-9k^2x-22' in it['body'] and r'\(f(1)\)' in it['body']
assert r'|f(x)|=|f(-2)|' in it['cond'][0][1] and r'\(3\)이다' in it['cond'][0][1]
assert r'|f(x)|=20' in it['cond'][1][1] and r'\(4\)이다' in it['cond'][1][1]

# ---------- 실근 개수 (정확 계산) ----------
def realcount_exact(poly):
    """유리수 계수 다항식의 서로 다른 실근의 개수 (sympy 정확 계산)"""
    p = sp.Poly(poly, x); return len(set(sp.real_roots(sp.Poly(sp.sqf_part(p.as_expr()), x))))
def abscount_exact(fx, t):
    """방정식 |f(x)|=t (t>=0)의 서로 다른 실근의 개수: f(x)=t, f(x)=-t의 근(t>0이면 서로 겹치지 않음)"""
    if t == 0: return realcount_exact(fx)
    return realcount_exact(fx - t) + realcount_exact(fx + t)
def levels(fx):
    cps = sp.real_roots(sp.Poly(sp.diff(fx, x), x)); vals = [fx.subs(x, c) for c in cps]
    return max(vals), min(vals)
def abscount_lv(t, M, m):
    """극값 M>m인 삼차함수(최고차항 양수)에서 |f(x)|=t의 개수 (수준 비교로)"""
    def N(s): return 2 if s in (M, m) else (3 if m < s < M else 1)
    return N(0) if t == 0 else N(t) + N(-t)

# ---------- 원문 M31 ----------
fo = x**3 - 3*x**2 - 9*x + 10
Mo, mo = levels(fo); assert (Mo, mo) == (15, -17)
g = lambda t: abscount_lv(t, Mo, mo) if t >= 0 else 0
for t in (0, R(1, 2), 15, 16, 17, 18, R(7, 3)):
    assert g(t) == abscount_exact(fo, t), t
h = lambda t: g(t) - g(t - 2)
eps = R(1, 1000)
disc = [a for a in range(-5, 40) if len({h(a - eps), h(a), h(a + eps)}) > 1]
assert disc == [0, 2, 15, 19] and sum(disc) == 36
assert F.I['M31'][2] == '⑤' and F.I['M31'][1][4] == '36' and len({h(17 - eps), h(17), h(17 + eps)}) == 1
print('원문 M31: 극값 15, -17 → h의 불연속점 0, 2, 15, 19 (17은 상쇄), 합 36 (⑤) OK')

# ---------- 변형 ----------
C, A0, S = -22, -2, 20
def fk(k, c=C): return x**3 - 3*k*x**2 - 9*k**2*x + c
fK = fk(K)
M_, m_ = 5*K**3 + C, C - 27*K**3
assert sp.expand(fK.subs(x, -K) - M_) == 0 and sp.expand(fK.subs(x, 3*K) - m_) == 0
assert sp.expand(fK - M_ - (x + K)**2*(x - 5*K)) == 0 and sp.expand(fK - m_ - (x - 3*K)**2*(x + 3*K)) == 0
fa = sp.expand(fK.subs(x, A0)); assert sp.expand(fa - 6*(3*K - 5)*(K + 1)) == 0
assert sp.expand(fa - M_ + (K - 2)**2*(5*K + 2)) == 0 and sp.expand(fa - m_ - (3*K - 2)*(3*K + 2)**2) == 0

def count_k(kv, t_expr, c=C):
    """k>0 (유리수 또는 대수적 수)에서 |f(x)|=t의 개수. 같음은 최소다항식으로, 크기는 50자리로 판정"""
    M = 5*kv**3 + c; m = c - 27*kv**3; t = t_expr
    if all(isinstance(q, sp.Rational) for q in (M, m, t)):
        return abscount_lv(abs(t), M, m)
    mp = sp.minimal_polynomial(kv, K)
    eq = lambda u, v: sp.rem(sp.Poly(sp.expand((u - v).subs(kv, K)), K), sp.Poly(mp, K)).is_zero if sp.simplify(u - v) != 0 else True
    tv = abs(sp.N(t, 50)); sgn = 1 if sp.N(t, 50) > 0 else -1
    tt = t if sgn > 0 else -t
    def N(s, sv):
        if eq(s, M) or eq(s, m): return 2
        return 3 if sp.N(m, 50) < sv < sp.N(M, 50) else 1
    if abs(tv) < 1e-40: return N(0, 0)
    return N(tt, tv) + N(-tt, -tv)

def solve_ga(c=C, a0=A0):
    """(가): |f(x)|=|f(a0)|의 개수가 3인 k>0 전부. 개수가 3이 되는 높이는 0과 극값의 절댓값뿐이므로
       f(a0) ∈ {0, M, -M, m, -m}을 푸는 것으로 전수가 된다(아래에서 격자로도 확인)."""
    fa_ = sp.expand(fk(K, c).subs(x, a0)); Mc, mc = 5*K**3 + c, c - 27*K**3
    roots = set()
    for e in (fa_, fa_ - Mc, fa_ + Mc, fa_ - mc, fa_ + mc):
        for r in sp.Poly(sp.expand(e), K).real_roots():
            if r > 0: roots.add(r)
    out = []
    for r in sorted(roots, key=lambda z: sp.N(z)):
        cnt = count_k(r, sp.expand(fk(K, c).subs(x, a0)).subs(K, r), c)
        out.append((r, cnt))
    return out
GA = solve_ga()
print('(가) 후보와 개수:', [(str(r) if r.is_Rational else round(float(r), 4), n) for r, n in GA])
assert [(r, n) for r, n in GA if r.is_Rational] == [(R(2, 3), 3), (R(5, 3), 3), (R(2), 5)]
irr = [(r, n) for r, n in GA if not r.is_Rational]
assert len(irr) == 1 and irr[0][1] == 5 and abs(float(irr[0][0]) - 1.654) < 1e-3     # f(-2)=-M의 근, M>0이라 개수 5
GAK = [r for r, n in GA if n == 3]; assert GAK == [R(2, 3), R(5, 3)]
for kv in (R(2, 3), R(5, 3), R(2), R(1)):                                     # 개수 판정을 실제 근으로 다시 확인
    fx = fk(kv); assert abscount_exact(fx, abs(fx.subs(x, A0))) == abscount_lv(abs(fx.subs(x, A0)), 5*kv**3 + C, C - 27*kv**3)
    assert abscount_exact(fx, S) == abscount_lv(S, 5*kv**3 + C, C - 27*kv**3)
# 격자 확인: (가)를 만족시키는 k가 위 둘 말고는 없다
grid = [Fr(i, 360) for i in range(1, 360*4)]
def cnt_fr(kv, t, c=C):
    M, m = 5*kv**3 + c, c - 27*kv**3
    def N(s): return 2 if s in (M, m) else (3 if m < s < M else 1)
    return N(0) if t == 0 else N(t) + N(-t)
fF = lambda xv, kv, c=C: xv**3 - 3*kv*xv**2 - 9*kv*kv*xv + c
hit = [kv for kv in grid if cnt_fr(kv, abs(fF(A0, kv))) == 3]
assert hit == [Fr(2, 3), Fr(5, 3)], hit
NA = [kv for kv in GAK if abscount_lv(S, 5*kv**3 + C, C - 27*kv**3) == 4]
assert NA == [R(5, 3)]
kA = NA[0]; fA = fk(kA)
assert sp.expand(fA - (x + 2)*(x**2 - 7*x - 11)) == 0 and realcount_exact(fA) == 3
assert (5*kA**3 + C, C - 27*kA**3) == (R(31, 27), -147)
ansv = fA.subs(x, 1)
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0   # 오름차순 등차
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in (3, 9, -22, 1, -2, 20, 4, 0, 18, -238, -30, -147, R(31, 27), R(-554, 27), -21, 5, -5, 2, R(5, 3))   # 본문 수 · 중간값
ns5 = {}; exec(open(os.path.join(HERE, 'p5.py')).read(), ns5)
assert not set(it['choices']) & set(ns5['ITEMS'][17]['choices'])
print('정답 유일: k =', kA, '→ f(1) =', ansv, '(선지', it['ans'], ')')

# ---------- 갈래별 값 ----------
f1 = lambda kv: fk(kv).subs(x, 1)
assert sp.expand(fK.subs(x, 1) - (-21 - 3*K - 9*K**2)) == 0
br = {R(2): f1(2), R(2, 3): f1(R(2, 3)), R(5, 3): f1(R(5, 3))}
assert CH.index(br[R(2)]) == 0 and CH.index(br[R(2, 3)]) == 3 and CH.index(br[R(5, 3)]) == 1
assert abscount_lv(S, 18, -238) == 4                                          # k=2는 (나)를 통과한다(가가 버림)
assert abscount_lv(S, R(-554, 27), -30) == 2                                  # k=2/3은 (나)가 버림
assert f1(1) == -33 and -33 not in CH                                         # 원문 k=1
print('갈래: k=2(가의 크기 순서가 버림, 나는 통과) → ① / k=2/3(나의 접힘 유무가 버림) → ④ / k=5/3 정답 ② · 원문 k=1 → -33(선지 없음) · ③⑤ 채움')

# ---------- 우회로 점검 ----------
# (나)만의 집합: 2/5 < k^3 < 42/5 (격자로 확인)
lo3, hi3 = Fr(22 - S, 5), Fr(22 + S, 5)
for kv in grid:
    ok = cnt_fr(kv, S) == 4
    assert ok == (lo3 < kv**3 < hi3), kv
ints = [n for n in range(1, 5) if lo3 < n**3 < hi3]; assert ints == [1, 2]
assert f1(1) not in CH and f1(2) == CH[0] and it['ans'] != 1                  # 정수 짐작: 1은 선지에 없고 2는 오답 ①
k1, k2 = sp.root(R(2, 5), 3), sp.root(R(42, 5), 3)
v1, v2 = float(f1(k1)), float(f1(k2))
inrange = [c for c in CH if v2 < c < v1]; assert len(inrange) >= 2, inrange   # 범위 논법: 둘 이상
print('범위 논법: (나)만이면 f(1) ∈ (%.2f, %.2f), 선지 %s가 든다' % (v2, v1, [int(c) for c in inrange]))
assert not sp.nsimplify(f1(k1)).is_Rational and not sp.nsimplify(f1(k2)).is_Rational   # 구간 끝 값은 무리수 → 선지와 맞지 않음
assert sorted(f1(kv) for kv in GAK) == [-51, -27]                             # (가)만이면 둘
back = {c: [r for r in sp.solve(sp.Eq(fK.subs(x, 1), c), K) if r.is_real and r > 0] for c in CH}
assert back[CH[4]] == [] and all(len(v) == 1 for c, v in back.items() if c != CH[4])
assert {v[0] for v in back.values() if v and v[0].is_Rational} == {R(2), R(5, 3), R(2, 3)}   # 선지 역대입 → 세 k (약점으로 적음)
print('우회로: 정수 짐작 막힘(1 → -33 없음, 2 → ①) / 범위 논법 선지 셋 / 구간 끝 무리수 / (가)만이면 둘 / 역대입은 세 k의 판정이 남음')

# ---------- 조건 빼 보기 ----------
print('ABLATION 18 (가): 필요(빼면 0.737<k<2.033의 k마다 값이 다름, 예: k=1 →', f1(1), ', k=3/2 →', f1(R(3, 2)), ')')
print('ABLATION 18 (나): 필요(빼면 값이 둘', sorted(f1(kv) for kv in GAK), ')')
assert [kv for kv in GAK if abscount_lv(21, 5*kv**3 + C, C - 27*kv**3) == 4] == [R(2, 3), R(5, 3)]
print('ABLATION 18 (나)의 20: 필요(21로 바꾸면 k=2/3, 5/3 둘 다 통과)')
g21 = solve_ga(c=-21)
z21 = [r for r, n in g21 if n == 3 and not r.is_Rational]
assert [r for r, n in g21 if r.is_Rational and n == 3] == [R(2, 3)] and len(z21) == 1 and abs(float(z21[0]) - 1.6457) < 1e-3
print('ABLATION 18 상수 -22: 필요(-21로 바꾸면 f(-2)=0 갈래가 무리수 k≈1.6457로 바뀜:', [(round(float(r), 4), n) for r, n in g21], ')')
print('ALL OK')
