# -*- coding: utf-8 -*-
# 23회 17번 후보 A17 (D48 재출제) 2판 검증 · author='claude'
# 정답 · 후보 전수(연립 + 손 경우 나눔 + 격자) · 조건별 후보표 · 유일성 · 선지 · 우회로 여섯 · 조건 빼 보기 · 원문 확인
import sympy as sp, os, re, itertools
from fractions import Fraction
x, a, b, k, d = sp.symbols('x a b k d', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
C7, P2, V2, Z0, ASK = 7, 2, 23, 0, 4      # 상수, (나)의 점, f(2)의 값, (가)의 근, 묻는 점

f = k*(x - a)**3*(x - b) + C7
fp = sp.diff(f, x)
assert sp.expand(fp - k*(x - a)**2*(4*x - a - 3*b)) == 0
g1 = sp.diff(fp, x)
assert sp.expand(g1 - 6*k*(x - a)*(2*x - a - b)) == 0
c = (a + b)/2
assert f.subs(x, a) == C7
assert sp.simplify(f.subs(x, c) - (C7 - k*(a - b)**4/16)) == 0
print("f'=k(x-a)^2(4x-a-3b), (f')'=6k(x-a)(2x-a-b), f(a)=7, f((a+b)/2)=7-k(a-b)^4/16")

def F(av, bv, kv): return kv*(x - av)**3*(x - bv) + C7
def FP(av, bv, kv): return sp.diff(F(av, bv, kv), x)
def condA(av, bv, kv): return FP(av, bv, kv).subs(x, Z0) == 0                 # (가)
def kind(av, bv, kv, pt=P2):                                                     # f'의 pt에서: 증감표(부호 변화)로 판정
    G1 = sp.diff(FP(av, bv, kv), x)
    if G1.subs(x, pt) != 0: return None
    h = R(1, 1000)
    l, r = G1.subs(x, pt - h), G1.subs(x, pt + h)
    return 'min' if (l < 0 < r) else ('max' if (l > 0 > r) else 'flat')
def condB(av, bv, kv): return kind(av, bv, kv) == 'min'                         # (나)
def condV(av, bv, kv): return F(av, bv, kv).subs(x, P2) == V2                   # f(2)=23
def Q(av, bv, kv): return F(av, bv, kv).subs(x, ASK)

# ---------- 식만 맞춘 해 전수: f'(0)=0, (f')'(2)=0, f(2)=23
sols = sp.solve([fp.subs(x, Z0), g1.subs(x, P2), f.subs(x, P2) - V2], [a, b, k], dict=True)
sols = [s for s in sols if s[a] != s[b] and s[k] != 0]
S = sorted([(s[a], s[b], s[k]) for s in sols], key=lambda t: t[0])
print('식만 맞춘 해(세 식 모두):', S)
H1, T = (sp.Integer(0), sp.Integer(4), sp.Integer(-1)), (sp.Integer(6), sp.Integer(-2), R(-1, 16))
assert S == [H1, T]
# (가)·(나)를 식으로만 맞춘 (a,b) 쌍(k 무관) — 손 경우 나눔 (a=0 | a+3b=0) × (a=2 | a+b=4)
pairs = []
for e1 in (a - Z0, a + 3*b - 4*Z0):
    for e2 in (a - P2, a + b - 2*P2):
        for s in sp.solve([e1, e2], [a, b], dict=True):
            if s[a] != s[b]: pairs.append((s[a], s[b]))
pairs = sorted(pairs, key=lambda t: t[0])
H2ab = (sp.Integer(2), R(-2, 3))
assert pairs == [(H1[0], H1[1]), H2ab, (T[0], T[1])]
print('(가)·(나) 식만 맞춘 (a,b):', pairs)
# H2: 2=a 이면 f(2)=f(a)=7 → 어떤 k 로도 23 불가
assert sp.solve(sp.Eq(F(*H2ab, k).subs(x, P2), V2), k) == []

# ---------- 후보표(조건마다 따로)
CANDS = {'H1': H1, 'T': T, 'H2(k=1)': (*H2ab, 1), 'H1(k=1)': (H1[0], H1[1], 1), 'T(k=1/16)': (T[0], T[1], R(1, 16))}
print('후보표:  갈래        (a,b,k)              (가)   x=2에서 f\'  f(2)   f(4)')
TAB = {}
for nm, (av, bv, kv) in CANDS.items():
    row = (condA(av, bv, kv), kind(av, bv, kv), F(av, bv, kv).subs(x, P2), Q(av, bv, kv))
    TAB[nm] = row
    print(f'        {nm:10} {(av, bv, kv)!s:22} {row[0]!s:5} {row[1]!s:7} {row[2]!s:6} {row[3]}')
assert all(TAB[n][0] for n in TAB)                                       # 모두 (가) 만족
assert TAB['H1'][1] == 'max' and TAB['T'][1] == 'min'                    # f(2)=23 이 준 k<0 에서 (나)의 '극소'가 H1 을 버림
assert TAB['H1(k=1)'][1] == 'min' and TAB['H2(k=1)'][1] == 'min'          # f(2)=23 을 빼면 H1·H2 가 (가)(나) 만족
assert TAB['H2(k=1)'][2] == C7 and TAB['H1(k=1)'][2] != V2                # 그 둘은 f(2)=23 이 버림
assert [n for n in TAB if TAB[n][0] and TAB[n][1] == 'min' and TAB[n][2] == V2] == ['T']
print('  (나)의 극소: H1 탈락 / f(2)=23(상수 7): H2·k>0 갈래 탈락 → 서로 다른 조건이 버림')

# ---------- 일반 판정(풀이의 논리): k<0 이면 f' 의 작은 쪽 극값점이 극소
for av, bv, kv in [(1, 5, -2), (5, 1, -2), (-3, 2, R(-1, 3)), (4, -6, -1)]:
    lo, hi = min(av, R(av + bv, 2)), max(av, R(av + bv, 2))
    assert kind(av, bv, kv, lo) == 'min' and kind(av, bv, kv, hi) == 'max'
    assert kind(av, bv, -kv, lo) == 'max' and kind(av, bv, -kv, hi) == 'min'

# ---------- 전수(격자): (a,b) 격자, k 는 f(2)=23 에서 정해짐(2=a 이면 불가)
hits = []
grid = [R(j, 6) for j in range(-72, 73)]
for av in grid:
    for bv in grid:
        if av == bv or av == P2: continue
        den = (P2 - av)**3*(P2 - bv)
        if den == 0: continue
        kv = (V2 - C7)/den
        if condA(av, bv, kv) and condB(av, bv, kv): hits.append((av, bv, kv))
assert hits == [T], hits
print('격자 확인: (a,b,k)=(6,-2,-1/16) 하나')

# ---------- 답
ANS = Q(*T); assert ANS == 10
assert sp.expand(FP(*T) + R(1, 4)*x*(x - 6)**2) == 0
assert F(*T).subs(x, P2) == V2 and kind(*T) == 'min' and kind(*T, pt=6) == 'max'

# ---------- 선지
def val(cc):
    cc = re.sub(r'\\displaystyle|\s', '', str(cc))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', cc)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(cc))
ch = [val(cc) for cc in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 5
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert ANS not in (C7, V2, Z0, P2, ASK)
assert TAB['H1'][3] == 7 == ch[3] and TAB['T(k=1/16)'][3] == 4 == ch[2] and ch[1] == 1   # ② 원문 답 1
print('선지', [int(cc) for cc in ch], '정답 ⑤', ANS, '· 공차', ch[1] - ch[0])

# ---------- 우회로 여섯 가지
# ① 정수 짐작: 23-7=16 → k=-1, |a-b|=4 → (가)와 'x=2 에서 f\'의 극값'을 맞추는 쌍은 H1 뿐 → ④(오답). 정답 k 는 정수 아님
guess = []
for av in range(-10, 11):
    for bv in (av - 4, av + 4):
        if condA(av, bv, -1) and kind(av, bv, -1) is not None and condV(av, bv, -1): guess.append((av, bv))
assert guess == [(0, 4)] and Q(0, 4, -1) == 7 and T[2].q != 1
# ② 범위 논법: (가) 없이 (나)+f(2)=23 → a=2+d/2, b=2-d/2, k=-256/d^4 (d>0): f(4) 가 한 구간을 훑음
fam = {}
for dv in [R(j, 8) for j in range(1, 400)]:
    av, bv, kv = 2 + dv/2, 2 - dv/2, -256/dv**4
    assert condB(av, bv, kv) and condV(av, bv, kv)
    fam[dv] = Q(av, bv, kv)
fd = sp.simplify(Q(2 + d/2, 2 - d/2, -256/d**4))
lo, hi = min(fam.values()), max(fam.values())
inside = [cc for cc in ch if lo <= cc <= hi]
print(f'  범위 논법: (가) 없이 f(4) ∈ [{float(lo):.2f}, {float(hi):.2f}] (d 표본) → 선지 {[int(v) for v in inside]}')
assert len(inside) >= 4
# ③ 구간 끝 일치: 묻는 점 4 는 0, 2 와 다르고, f(4) 는 k, a, b 를 모두 씀(덩어리에서 d 에 따라 변함)
assert ASK not in (Z0, P2) and len(set(fam.values())) > 50
# ④ 선지 소거: 탈락 후보·부호 실수 값이 선지
assert all(Fraction(int(TAB[n][3])) in ch for n in ('H1', 'T', 'T(k=1/16)'))
# ⑤ 선지 역대입: 덩어리 f(4)=v 에서 d 를 풀어(사차방정식) (가)를 만족하는 것은 정답 하나
ok = []
for cc in ch:
    for dv in sp.solve(sp.Eq(fd, int(cc)), d):
        if dv.is_real and dv > 0:
            av, bv = 2 + dv/2, 2 - dv/2
            if sp.simplify((Z0 - av)**2*(4*Z0 - av - 3*bv)) == 0: ok.append(int(cc))
assert ok == [10], ok
print('  역대입: 선지마다 d 의 방정식', sp.factor(sp.numer(sp.together(fd - sp.Symbol('v')))), '→ (가) 맞는 것 ⑤ 하나(정공보다 비쌈)')
# ⑥ 첫 갈래 정답 금지: (가)에서 먼저 보이는 a=0(H1) → 오답 ④, (나)에서 먼저 보이는 2=a(H2) → f(2)=7 로 막힘
assert TAB['H1'][3] != ANS and TAB['H2(k=1)'][2] == C7
print('우회로: 정수 짐작 → ④ · 범위에 선지 넷 이상 · 묻는 점 4 는 조건 밖 · 탈락 값 선지 · 역대입 비쌈 · 첫 갈래 a=0 오답, 2=a 막힘')
# [기록] 'f\'의 극소점 = f 의 극소점' 습관: (a+3b)/4=2 와 (가) → (0, 8/3), k=-3 → 선지 밖
hab = sp.solve([a + 3*b - 8, a], [a, b], dict=True)[0]
kh = sp.solve(sp.Eq(F(hab[a], hab[b], k).subs(x, P2), V2), k)[0]
assert kh == -3 and Fraction(int(Q(hab[a], hab[b], kh))) not in ch and not condB(hab[a], hab[b], kh)

# ---------- 원문 D48 확인
best = None
for av in range(-30, 31):
    for bv in range(-30, 31):
        if av == bv or R(av + 3*bv, 4) != 2 or av > 2: continue
        best = av + 2 if best is None else max(best, av + 2)
assert best == 1
print('원문 답 1 확인 (선지 ②)')

# ---------- 조건 빼 보기
assert len(set(fam.values())) > 5 and 10 in fam.values()
print('ABLATION 17 (가): 필요(없으면 d 덩어리, f(4) 여럿)')
fam2 = set()
for bv in [R(j, 2) for j in range(-8, 9) if j != 0]:
    for av in (sp.Integer(0), -3*bv):
        if av == bv or av == P2 or bv == P2: continue
        kv = (V2 - C7)/((P2 - av)**3*(P2 - bv))
        assert condA(av, bv, kv) and condV(av, bv, kv)
        fam2.add(Q(av, bv, kv))
assert len(fam2) > 5
print('ABLATION 17 (나): 필요(없으면 a, b 가 정해지지 않음)')
assert sorted({TAB[n][3] for n in ('H1', 'T')}) == [7, 10]
print("ABLATION 17 (나)의 '극소': 필요('극값'으로 읽으면 H1(7)·T(10) 둘)")
assert condA(*H2ab, 1) and condB(*H2ab, 1) and condA(H1[0], H1[1], 1) and condB(H1[0], H1[1], 1)
assert condA(T[0], T[1], R(-1, 4)) and condB(T[0], T[1], R(-1, 4)) and Q(T[0], T[1], R(-1, 4)) != ANS
print('ABLATION 17 f(2)=23: 필요(없으면 k 의 값·부호가 정해지지 않아 H1·H2(k>0)·T(k 임의)가 가능)')
# 상수 7: f(a)=7 이 2=a 를 버리고 23-7>0 이 k<0 을 줌. 상수가 23 보다 크면 k>0 → T 가 (나)에서 탈락
for c0, expect in ((30, False), (7, True)):
    kv = (V2 - c0)/((P2 - T[0])**3*(P2 - T[1]))
    assert ((kv < 0) and kind(T[0], T[1], kv) == 'min') == expect
c0 = V2; assert all(sp.solve(sp.Eq(k*(P2 - av)**3*(P2 - bv) + c0, V2), k) in ([], [0]) for av, bv in [(T[0], T[1])])
print('ABLATION 17 상수 7: 필요(23 보다 크면 k>0 이 되어 해가 바뀜, 23 이면 k=0)')
assert sp.expand(f.subs(b, a) - (k*(x - a)**4 + C7)) == 0
print('서로 다른 두 실수: a=b 이면 f\'=4k(x-a)^3 이 극값을 갖지 않아 (나)와 어긋남(원문 표현 유지)')

print('ALL OK')
