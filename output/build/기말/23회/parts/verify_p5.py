# -*- coding: utf-8 -*-
# 17번 후보 A17 2판 (D48: f=(x-a)^3(x-b)+7, a≠b 실수, f'(x)=0 의 두 근 p<q,
#  f(p)+f(q)=-13, p^2 q=4, (가) f'(0)<0 (나) f(-1)<7, lim_{x→2}(f(x)-f(2))/(x^2-2x)) 검증 · author='claude'
import sympy as sp, numpy as np, os, re
from fractions import Fraction
x, a, b, d, p = sp.symbols('x a b d p', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
C7, SUMV, PQ, X0 = 7, -13, 4, 2

def F(av, bv): return sp.expand((x - av)**3*(x - bv) + C7)
f = (x - a)**3*(x - b) + C7
fp = sp.diff(f, x)
assert sp.expand(fp - (x - a)**2*(4*x - a - 3*b)) == 0
m = (a + 3*b)/4
print("f'=(x-a)^2(4x-a-3b), 근 a, m=(a+3b)/4")

def roots_pq(av, bv):
    av, bv = sp.nsimplify(av), sp.nsimplify(bv)
    mv = (av + 3*bv)/4
    assert sp.expand(sp.diff(F(av, bv), x) - 4*(x - av)**2*(x - mv)) == 0
    return (min(av, mv), max(av, mv))
def Q(av, bv):
    fx = F(av, bv)
    return sp.limit((fx - fx.subs(x, X0))/(x**2 - 2*x), x, X0)
def condS(av, bv): pv, qv = roots_pq(av, bv); fx = F(av, bv); return fx.subs(x, pv) + fx.subs(x, qv) == SUMV
def condP(av, bv): pv, qv = roots_pq(av, bv); return pv**2*qv == PQ
def condA(av, bv): return sp.diff(F(av, bv), x).subs(x, 0) < 0
def condB(av, bv): return F(av, bv).subs(x, -1) < C7

# ---------- 원리: 증감 없이 함숫값만 — f(a)=7, f(m)=7-27(a-b)^4/256
assert f.subs(x, a) == C7
assert sp.simplify(f.subs(x, m) - (C7 - R(27, 256)*(a - b)**4)) == 0
assert sp.solve(sp.Eq(2*C7 - R(27, 256)*d**4, SUMV), d) == [-4, 4]
assert sp.simplify(sp.Abs(a - m).subs(b, a - 4) - 3) == 0 and sp.simplify((m - a).subs(b, a + 4) - 3) == 0
print('f(p)+f(q)=14-27(a-b)^4/256=-13 → |a-b|=4, q-p=3 (방향 무관)')
cub = sp.factor(sp.expand(p**2*(p + 3) - PQ))
assert sp.expand(cub - (p - 1)*(p + 2)**2) == 0
print('p^2(p+3)=4 →', cub)

# ---------- 갈래 후보 넷 (조건마다 따로 적용한 후보표)
CANDS = {'Ls': (1, 5), 'Rs': (4, 0), 'Ld': (-2, 2), 'Rd': (1, -3)}
for k, (av, bv) in CANDS.items():
    assert condS(av, bv) and condP(av, bv)
print('후보표(조건마다 따로):')
print('  갈래  (a,b)     (p,q)     합=-13 p²q=4 (가)  (나)  값')
TAB = {}
for k, (av, bv) in CANDS.items():
    row = (condS(av, bv), condP(av, bv), condA(av, bv), condB(av, bv), Q(av, bv))
    TAB[k] = row
    print(f'  {k}   {(av, bv)!s:9} {roots_pq(av, bv)!s:9} {row[0]!s:6} {row[1]!s:5} {row[2]!s:5} {row[3]!s:5} {row[4]}')
assert [k for k in TAB if not TAB[k][2]] == ['Rd']                 # (가)는 Rd 만 버림
assert [k for k in TAB if not TAB[k][3]] == ['Ls', 'Rs']           # (나)는 Ls·Rs 를 버림
assert [k for k in TAB if TAB[k][2] and TAB[k][3]] == ['Ld']
assert TAB['Rd'][3] and not TAB['Rd'][2]                           # Rd: (가)만
assert TAB['Ls'][2] and not TAB['Ls'][3]                           # Ls: (나)만
assert TAB['Rs'][2] and not TAB['Rs'][3]                           # Rs: (나)만

# 전수(격자): 합·곱 조건을 만족하는 (a,b)는 위 넷뿐
hits = []
for av in [R(j, 4) for j in range(-40, 41)]:
    for bv in (av - 4, av + 4, av - 2, av + 2, av - 6, av + 6):
        fx = F(av, bv); mv = (av + 3*bv)/4
        pv, qv = min(av, mv), max(av, mv)
        if fx.subs(x, pv) + fx.subs(x, qv) == SUMV and pv**2*qv == PQ: hits.append((av, bv))
assert sorted(hits) == sorted(CANDS.values()), hits
print('격자 확인: 후보 넷뿐')

# ---------- 답
ANS = Q(-2, 2); assert ANS == 32
assert sp.factor(sp.diff(F(-2, 2), x)) == sp.factor((x + 2)**2*(4*x - 4))
assert sp.diff(F(-2, 2), x).subs(x, 2)/2 == ANS
qexpr = sp.expand(fp.subs(x, X0)/2)
assert sp.Poly(qexpr, a, b).total_degree() == 3                    # 묻는 값은 a, b 의 삼차식

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 5 and 0 not in ch
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert ANS not in (C7, SUMV, PQ, X0, 0, -1, 3, -20, 64)              # 본문 수·풀이 중간값과 다름
print('선지', [int(c) for c in ch], '정답 ⑤', ANS)

# ---------- 갈래 값
assert TAB['Ls'][4] == -4 == ch[1]                                 # 먼저 보이는 근 p=1, 원문 쪽 → ②
assert TAB['Rs'][4] == TAB['Rd'][4] == 8 == ch[2]                  # 평평한 점 오른쪽 → ③
assert set(TAB[k][4] for k in TAB) <= set(ch)                      # 모든 갈래 값이 선지
# 먼저 보이는 근: p 로 풀면 p=1(대입), a 로 풀면 (a-3)^2 a=4 와 a^2(a+3)=4 모두 a=1 이 먼저 → 모두 오답
assert sp.factor((a - 3)**2*a - 4) == (a - 4)*(a - 1)**2 and sp.factor(a**2*(a + 3) - 4) == (a - 1)*(a + 2)**2
assert all(TAB[k][4] != ANS for k in ('Ls', 'Rs', 'Rd'))
print('갈래 값: Ld 32(⑤) · Ls -4(②) · Rs·Rd 8(③) · 먼저 보이는 p=1·a=1 갈래 모두 오답')

# ---------- (가)+(나)+폭만의 덩어리 (p²q 없이)
famL = [s for s in np.linspace(-6, 6, 2401) if sp.diff(F(R(round(s*200), 200), R(round(s*200), 200) + 4), x).subs(x, 0) < 0
        and F(R(round(s*200), 200), R(round(s*200), 200) + 4).subs(x, -1) < 7]
famR = [s for s in np.linspace(-6, 6, 2401) if sp.diff(F(R(round(s*200), 200), R(round(s*200), 200) - 4), x).subs(x, 0) < 0
        and F(R(round(s*200), 200), R(round(s*200), 200) - 4).subs(x, -1) < 7]
assert famR == [] and -3 < min(famL) and max(famL) < -1
qL = lambda s: float(((2 - s)**2*(8 - s - 3*(s + 4)))/2)
QV = [qL(s) for s in famL]
assert min(QV) < 1 and max(QV) > 90
print('(가)+(나)+폭: a=b-4, -3<a<-1 덩어리, 값 (%.2f, %.2f)' % (min(QV), max(QV)))

# ---------- 우회로 여섯 가지
# ① 정수 짐작: 폭 4 와 (가)(나)를 만족하는 정수 a 는 -2 뿐이지만, 폭을 모르면 정수 (a,b) 가 여럿 → 값 여럿
assert [s for s in range(-6, 7) if -3 < s < -1] == [-2]
ints = set()
for av in range(-6, 7):
    for bv in range(-8, 9):
        if av == bv: continue
        if condA(av, bv) and condB(av, bv) and condP(av, bv): ints.add(Q(av, bv))
ints2 = set()
for av in range(-6, 7):
    for bv in range(-8, 9):
        if av == bv: continue
        if condA(av, bv) and condB(av, bv): ints2.add(Q(av, bv))
assert len(ints2) > 5 and len(set(ch) & set(Fraction(int(v)) for v in ints2 if v.is_integer)) >= 2
# ② 범위 논법: p²q 없이 (가)(나)+폭의 값 범위 (0,100)에 선지 셋(8, 20, 32)
assert len([c for c in ch if min(QV) < c < max(QV)]) == 3
# ③ 구간 끝 일치: 묻는 점 2 는 정답 갈래의 p, q(-2, 1)와 조건의 점 0, -1 과 다르다. b=2 이지만 갈래 결정 전에는 알 수 없음
assert X0 not in roots_pq(-2, 2) and X0 not in (0, -1)
assert [CANDS[k][1] for k in ('Ls', 'Rs', 'Rd')] == [5, 0, -3]
# ④ 선지 소거: 합·곱 조건의 후보 넷의 값이 모두 선지 → 조건 (가)(나)를 건너뛸 수 없음
assert all(Fraction(int(TAB[k][4])) in ch for k in TAB)
# ⑤ 선지 역대입: 폭 4 의 두 방향에서 선지마다 해가 있음 → 역대입해도 p²q·(가)·(나) 판정이 그대로 남음
for c in ch:
    sL = [s for s in sp.Poly(sp.expand((2 - a)**2*(8 - a - 3*(a + 4)) - 2*int(c)), a).real_roots()]
    sR = [s for s in sp.Poly(sp.expand((2 - a)**2*(8 - a - 3*(a - 4)) - 2*int(c)), a).real_roots()]
    assert len(sL) + len(sR) >= 2, c
# ⑥ 첫 갈래 정답 금지: 먼저 보이는 근(p=1, a=1)의 갈래는 모두 오답, 원문 습관(a=p) + p=1 은 ②
assert TAB['Ls'][4] != ANS and TAB['Rd'][4] != ANS and TAB['Rs'][4] != ANS
print('우회로: 정수 짐작 불가(폭 모르면 정수쌍 값 여럿) · 범위에 선지 셋 · 묻는 점 2 ≠ p,q·조건 점 · 선지 소거 불가 · 역대입은 선지마다 해 · 첫 갈래 → ②·③')

# ---------- 원문 D48 확인
best = None
for av in range(-30, 31):
    for bv in range(-30, 31):
        if av == bv or R(av + 3*bv, 4) != 2 or av > 2: continue
        best = av + 2 if best is None else max(best, av + 2)
assert best == 1
print('원문 답 1 확인')

# ---------- 조건 빼 보기
assert sorted({TAB[k][4] for k in TAB if TAB[k][3]}) == [8, 32]
print("ABLATION 17 (가) \"f'(0)<0\": 필요(빼면 Ld, Rd 두 갈래, 값 32·8)")
assert sorted({TAB[k][4] for k in TAB if TAB[k][2]}) == [-4, 8, 32]
print("ABLATION 17 (나) 'f(-1)<7': 필요(빼면 Ld, Ls, Rs 세 갈래, 값 32·-4·8)")
print("ABLATION 17 'p²q=4': 필요(빼면 a=b-4, -3<a<-1 덩어리, 값이 (0,100)에서 여럿)")
ex = []
for dd in (2, 3, 5, 6, 8):
    for sgn in (1, -1):
        w = R(3*dd, 4)
        eq = a**2*(a + w) - PQ if sgn > 0 else (a - w)**2*a - PQ     # sgn>0: a=p(b=a+dd), sgn<0: a=q(b=a-dd)
        for av in sp.Poly(sp.expand(eq), a).real_roots():
            av = sp.nsimplify(av) if av.is_rational else av
            bv = av + sgn*dd
            fx = (x - av)**3*(x - bv) + C7
            if sp.N(sp.diff(fx, x).subs(x, 0)) < 0 and sp.N(fx.subs(x, -1)) < C7:
                ex.append((dd, sp.N(sp.diff(fx, x).subs(x, 2)/2, 6)))
assert len({round(float(e[1]), 4) for e in ex}) >= 2, ex
print("ABLATION 17 'f(p)+f(q)=-13': 필요(빼면 폭이 자유, p²q=4·(가)·(나)를 만족하는 함수가 여럿)")
assert not condB(1, 5) and F(-2, 2).subs(x, -1) - C7 == -3
print("ABLATION 17 상수 '+7': 필요(f(a)=7 이 합 조건의 한 항, (나)의 기준값)")
print('ALL OK')
