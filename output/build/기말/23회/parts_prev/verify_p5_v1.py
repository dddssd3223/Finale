# -*- coding: utf-8 -*-
# 23회 17번 후보 A17 (D48 재출제) 검증 · author='claude'
import sympy as sp, os, re, itertools
from fractions import Fraction
x, a, b, k, d = sp.symbols('x a b k d', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5_v1.py')).read(), ns)
IT = ns['ITEMS'][17]
C7, EXT, Z0, E0 = 7, 34, 0, 2        # 상수, 극값, (가)의 근, (나)의 점(=묻는 점)

f = k*(x - a)**3*(x - b) + C7
fp = sp.diff(f, x)
assert sp.expand(fp - k*(x - a)**2*(4*x - a - 3*b)) == 0
m = (a + 3*b)/4
g1 = sp.diff(fp, x)
assert sp.expand(g1 - 6*k*(x - a)*(2*x - a - b)) == 0
c = (a + b)/2
print("f'=k(x-a)^2(4x-a-3b), (f')'=6k(x-a)(2x-a-b): f'의 극값점 a, (a+b)/2")

# ---------- 극값: f(a)=7, f(m)=7-27k(a-b)^4/256
assert f.subs(x, a) == C7
assert sp.simplify(f.subs(x, m) - (C7 - R(27, 256)*k*(a - b)**4)) == 0
assert sp.simplify(fp.subs(x, c) - k*(a - b)**3/4) == 0
print('f(m)=7-27k(a-b)^4/256, f\'((a+b)/2)=k(a-b)^3/4')

def F(av, bv, kv): return kv*(x - av)**3*(x - bv) + C7
def FP(av, bv, kv): return sp.diff(F(av, bv, kv), x)
def extval(av, bv, kv):                      # f의 극값(부호가 바뀌는 점 m에서의 값)
    return F(av, bv, kv).subs(x, (av + 3*bv)/sp.Integer(4))
def condZ(av, bv, kv): return FP(av, bv, kv).subs(x, Z0) == 0
def kind(av, bv, kv, pt=E0):                  # f'의 pt에서의 극값 종류
    G = FP(av, bv, kv); G1 = sp.diff(G, x); G2 = sp.diff(G1, x)
    if G1.subs(x, pt) != 0: return None
    s = G2.subs(x, pt)
    return 'min' if s > 0 else ('max' if s < 0 else 'flat')
def condE(av, bv, kv): return kind(av, bv, kv) == 'min'
def condV(av, bv, kv): return sp.simplify(extval(av, bv, kv) - EXT) == 0
def Q(av, bv, kv): return FP(av, bv, kv).subs(x, E0)

# ---------- 식만 맞춘 해 전수: f'(Z0)=0, (f')'(E0)=0, f(m)=34
sols = sp.solve([fp.subs(x, Z0), g1.subs(x, E0), f.subs(x, m) - EXT], [a, b, k], dict=True)
sols = [s for s in sols if s[a] != s[b] and s[k] != 0]
S = sorted([(s[a], s[b], s[k]) for s in sols], key=lambda t: t[0])
print('식만 맞춘 해:', S)
H1, H2, T = (sp.Integer(0), sp.Integer(4), sp.Integer(-1)), (sp.Integer(2), R(-2, 3), R(-81, 16)), (sp.Integer(6), sp.Integer(-2), R(-1, 16))
assert S == [H1, H2, T]
# 손으로 경우 나눔과 대조: (a=Z0 | a+3b=4Z0) × (a=E0 | a+b=2E0)
hand = []
for e1 in (a - Z0, a + 3*b - 4*Z0):
    for e2 in (a - E0, a + b - 2*E0):
        r = sp.solve([e1, e2], [a, b], dict=True)
        for s in r:
            if s[a] == s[b]: continue
            kv = sp.solve(sp.Eq(C7 - R(27, 256)*k*(s[a] - s[b])**4, EXT), k)
            hand += [(s[a], s[b], kk) for kk in kv]
assert sorted(hand, key=lambda t: t[0]) == S
assert all(t[2] < 0 for t in S)                                   # 극값 34 > 7 → k<0

# ---------- 후보표(조건마다 따로)
CANDS = {'H1': H1, 'H2': H2, 'T': T, 'H1+': (H1[0], H1[1], -H1[2]), 'H2+': (H2[0], H2[1], -H2[2]), 'T+': (T[0], T[1], -T[2])}
print('후보표(조건마다 따로):')
print('  갈래   (a,b,k)              (가)   x=2에서 f\'   극값      f\'(2)')
TAB = {}
for nm, (av, bv, kv) in CANDS.items():
    row = (condZ(av, bv, kv), kind(av, bv, kv), extval(av, bv, kv), Q(av, bv, kv))
    TAB[nm] = row
    print(f'  {nm:4} {(av, bv, kv)!s:22} {row[0]!s:5} {row[1]!s:6} {row[2]!s:8} {row[3]}')
assert all(TAB[n][0] for n in TAB)                                 # 여섯 모두 (가)를 만족
assert [n for n in ('H1', 'H2', 'T') if TAB[n][1] != 'min'] == ['H1', 'H2']     # k<0: (나)의 '극소'가 H1·H2를 버림
assert [n for n in ('H1+', 'H2+', 'T+') if TAB[n][1] == 'min'] == ['H1+', 'H2+']   # k>0: H1·H2가 (가)(나)를 만족
assert all(TAB[n][2] != EXT for n in ('H1+', 'H2+', 'T+'))         # k>0 은 극값 34 가 버림(극값<7)
assert all(TAB[n][2] < C7 for n in ('H1+', 'H2+', 'T+'))
assert [n for n in TAB if TAB[n][0] and TAB[n][1] == 'min' and TAB[n][2] == EXT] == ['T']
print('  (나)의 극소: k<0 에서 H1·H2 탈락 / 극값 34: k>0 인 H1+·H2+·T+ 탈락 → 서로 다른 조건이 버림')

# ---------- 일반 판정(풀이의 논리): k<0 이면 작은 쪽 극값점이 극소
for av, bv, kv in [(1, 5, -2), (5, 1, -2), (-3, 2, R(-1, 3)), (4, -6, -1)]:
    lo, hi = min(av, R(av + bv, 2)), max(av, R(av + bv, 2))
    assert kind(av, bv, kv, lo) == 'min' and kind(av, bv, kv, hi) == 'max'
    assert kind(av, bv, -kv, lo) == 'max' and kind(av, bv, -kv, hi) == 'min'
# (나) & k<0 ⇔ (a=2<b) 또는 (a+b=4, a>2). (가)와 맞추면 T 하나
assert not (H1[0] == E0 or (H1[0] + H1[1] == 2*E0 and H1[0] > E0))
assert H2[0] == E0 and not H2[1] > E0
assert T[0] + T[1] == 2*E0 and T[0] > E0 and T[0] + 3*T[1] == 4*Z0

# ---------- 전수(격자): 세 조건을 모두 만족하는 (a,b,k)는 T뿐 — k는 극값 식에서 정해지므로 (a,b) 격자
hits = []
grid = [R(j, 6) for j in range(-72, 73)]
for av in grid:
    for bv in grid:
        if av == bv: continue
        if (Z0 - av)**2*(4*Z0 - av - 3*bv) != 0: continue          # (가)
        kv = R(-256*(EXT - C7), 27)/(av - bv)**4                   # 극값 34
        if condE(av, bv, kv): hits.append((av, bv, kv))
assert hits == [T], hits
print('격자 확인: (a,b,k)=(6,-2,-1/16) 하나')

# ---------- 답
ANS = Q(*T); assert ANS == -8
assert sp.expand(FP(*T) + R(1, 4)*x*(x - 6)**2) == 0
assert sp.simplify(T[2]*(T[0] - T[1])**3/4 - ANS) == 0
assert extval(*T) == EXT == F(*T).subs(x, 0)
assert kind(*T) == 'min' and kind(*T, pt=6) == 'max'

# ---------- 선지
def val(cc):
    cc = re.sub(r'\\displaystyle|\s', '', str(cc))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', cc)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(cc))
ch = [val(cc) for cc in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 2
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert ANS not in (C7, EXT, Z0, E0)                                 # 본문 수와 다름
print('선지', [int(cc) for cc in ch], '정답 ②', ANS)

# ---------- 갈래 값이 모두 선지
assert TAB['H1'][3] == 16 == ch[4]
assert TAB['H1+'][3] == -16 == ch[0]
assert TAB['H2'][3] == 0 == ch[2] and TAB['H2+'][3] == 0
assert -ANS == ch[3]
assert {Fraction(int(TAB[n][3])) for n in ('H1', 'H2', 'T', 'H1+', 'H2+')} <= set(ch)
print("갈래 값: T -8(②) · H1 16(⑤) · H1(k=1) -16(①) · H2 0(③) · 부호 실수 8(④)")

# ---------- 우회로 여섯 가지
# ① 정수 짐작: k=-1, |a-b|=4 짐작 → (가)와 'x=2에서 f\'의 극값'을 맞추는 정수쌍은 H1뿐 → ⑤(오답). 정답 k는 정수가 아님
guess = []
for av in range(-10, 11):
    for bv in (av - 4, av + 4):
        if condZ(av, bv, -1) and kind(av, bv, -1) is not None: guess.append((av, bv))
assert guess == [(0, 4)] and Q(0, 4, -1) == 16 and T[2].q != 1
# ② 범위 논법: k<0 과 (나)만 → f'(2)≤0 (a=2 이면 0, (a+b)/2=2<a 이면 음수) → 선지 셋
vals = set()
for av, bv, kv in itertools.product([R(j, 2) for j in range(-12, 13)], [R(j, 2) for j in range(-12, 13)], [R(-1, 16), -1, -3]):
    if av != bv and condE(av, bv, kv): vals.add(sp.sign(Q(av, bv, kv)))
assert vals == {0, -1} and len([cc for cc in ch if cc <= 0]) == 3
# ③ 구간 끝 일치: 묻는 점 2 는 (나)의 점이지만 값은 k(a-b)^3/4 로 k, a-b 를 모두 써야 함(㉠만으로는 -64/(a-b))
assert sp.simplify((k*d**3/4).subs(k, -256/d**4) + 64/d) == 0
# ④ 선지 소거: 식만 맞춘 후보·부호를 버린 후보의 값이 모두 선지
assert all(Fraction(int(TAB[n][3])) in ch for n in ('H1', 'H2', 'T', 'H1+'))
# ⑤ 선지 역대입: 2=(a+b)/2 로 두고 선지 v 에서 a-b=-64/v, (가)를 만족하는 것은 ②·⑤ 둘 → 극대·극소 판정이 남음
ok = []
for cc in ch:
    if cc == 0: continue
    dv = R(-64, int(cc)); av, bv = E0 + dv/2, E0 - dv/2
    if (Z0 - av)**2*(4*Z0 - av - 3*bv) == 0: ok.append(int(cc))
assert ok == [-8, 16]
# ⑥ 첫 갈래 정답 금지: (가)에서 먼저 보이는 a=0(H1), (나)에서 먼저 보이는 a=2(H2)는 모두 오답
assert TAB['H1'][3] != ANS and TAB['H2'][3] != ANS
print('우회로: 정수 짐작 → ⑤ · 범위에 선지 셋 · 묻는 점은 k, a-b 모두 필요 · 탈락 값 모두 선지 · 역대입 뒤에도 ②·⑤ · 첫 갈래 a=0, a=2 오답')

# ---------- 원문 D48 확인
best = None
for av in range(-30, 31):
    for bv in range(-30, 31):
        if av == bv or R(av + 3*bv, 4) != 2 or av > 2: continue
        best = av + 2 if best is None else max(best, av + 2)
assert best == 1
print('원문 답 1 확인')

# ---------- 조건 빼 보기
# (가) 없이: (나)+극값 34 → a=2<b 또는 a+b=4, a>2 의 덩어리, f'(2) 여럿
fam = set()
for dv in [R(j, 2) for j in range(1, 20)]:
    av, bv = E0 + dv/2, E0 - dv/2
    kv = R(-256, 1)/dv**4
    assert condE(av, bv, kv) and condV(av, bv, kv)
    fam.add(Q(av, bv, kv))
assert len(fam) > 5 and {-8, -16} <= fam
print('ABLATION 17 (가): 필요(없으면 f\'(2)=-64/(a-b)가 여럿, 선지 ①②도 모두 가능)')
# (나) 없이: (가)+극값 34 → 덩어리
fam2 = set()
for bv in [R(j, 2) for j in range(-8, 9) if j != 0]:
    for av in (sp.Integer(0), -3*bv):
        if av == bv: continue
        kv = R(-256, 1)/(av - bv)**4
        assert condZ(av, bv, kv) and condV(av, bv, kv)
        fam2.add(Q(av, bv, kv))
assert len(fam2) > 5
print('ABLATION 17 (나): 필요(없으면 a, b가 정해지지 않음)')
# (나)의 '극솟값'을 '극값'으로: 식만 맞춘 세 후보가 모두 남음
assert sorted({TAB[n][3] for n in ('H1', 'H2', 'T')}) == [-8, 0, 16]
print('ABLATION 17 (나)의 극소: 필요(극값으로만 읽으면 -8, 0, 16 셋)')
# 극값 34 없이: k 가 정해지지 않음(부호도). k>0 이면 H1·H2 쪽이 살아남
assert Q(T[0], T[1], R(-1, 4)) != ANS and condE(T[0], T[1], R(-1, 4)) and condZ(T[0], T[1], R(-1, 4))
assert condE(0, 4, 1) and condZ(0, 4, 1) and condE(2, R(-2, 3), 1) and condZ(2, R(-2, 3), 1)
print('ABLATION 17 극값 34: 필요(없으면 k의 값·부호가 정해지지 않아 (0,4), (2,-2/3), (6,-2)가 모두 가능)')
# 상수 7: 극값과의 차 27 이 k 를 정함. 상수가 34 이상이면 k 의 부호가 달라짐
kk = sp.solve(sp.Eq(40 - R(27, 256)*k*8**4, EXT), k)[0]
assert kk > 0 and not condE(T[0], T[1], kk)
print('ABLATION 17 상수 7: 필요(상수가 달라지면 k의 값·부호가 바뀜)')
# a≠b: a=b 이면 f=k(x-a)^4+7 로 극값이 7 → 극값 34 불가
assert sp.expand(f.subs(b, a) - (k*(x - a)**4 + C7)) == 0
print('서로 다른 두 실수: a=b 이면 극값이 7 이라 조건과 어긋남(원문 표현 유지)')

print('ALL OK')
