# -*- coding: utf-8 -*-
# 25회 서답형2 (I70 학교식_예상 1, 답만 3단계) 검증 2판 · author='claude'
import sympy as sp, os, sys, re, itertools
x, t = sp.symbols('x t', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

txt = S2['body'] + S2.get('after', '') + ''.join(qq for qq, _ in S2['subs'])
assert r"|f(x)|=|6(x-n+1)(x-n)|" in S2['body'] and r"n-1\le x&lt;n" in S2['body']
assert r"\(0&lt;x&lt;5\)에서 정의된 함수 \[g(x)=" in S2['body'] and r"\int_0^x f(t)\,dt-\int_x^5 f(t)\,dt" in S2['body']
assert r"\] 는 \(x=2\)에서 최솟값 \(-3\)을 갖고, \(x=4\)에서 최댓값을 갖는다. 다음 물음에 답하시오." in S2['body']
assert r"\int_2^{\frac92}f(x)" in S2['subs'][0][0] and r"\int_0^{\frac72}f(x)" in S2['subs'][1][0]
assert S2['subs'][2][0] == r"\(g\!\left(\dfrac13\right)\)의 값을 구하시오."

N = 5
cell = [6 * (x - n + 1) * (n - x) for n in range(1, N + 1)]          # |f| on (n-1, n), >0 inside
for n in range(1, N + 1):
    assert sp.expand(sp.Abs(6 * (x - n + 1) * (x - n)).subs(x, n - R(1, 2)) - cell[n - 1].subs(x, n - R(1, 2))) == 0
    assert sp.integrate(cell[n - 1], (x, n - 1, n)) == 1 and sp.integrate(cell[n - 1], (x, n - 1, n - R(1, 2))) == R(1, 2)


def fpiece(eps, n):   # f on [n-1, n]
    return eps[n - 1] * cell[n - 1]


def Iab(eps, a, b):   # ∫_a^b f, 0<=a<=b<=5
    s = 0
    for n in range(1, N + 1):
        lo, hi = max(a, n - 1), min(b, n)
        if lo < hi: s += sp.integrate(fpiece(eps, n), (x, lo, hi))
    return sp.nsimplify(s)


def gval(eps, X):
    return Iab(eps, 0, X) - Iab(eps, X, 5)


def gints(eps):
    return [gval(eps, k) for k in range(N + 1)]


# f 연속 + |f| 주어짐 → 칸마다 부호 일정(칸 안에서 |f|>0), 정수점에서 f=0이라 모든 부호 배열이 연속.  전수 32가지
def min_max(eps):
    """열린구간 (0,5)에서 g의 최솟값·최댓값(있으면)과 그 위치. g는 칸마다 단조라 정수점(끝은 극한)만 보면 됨."""
    gv = gints(eps)
    inner = gv[1:N]
    m, M = min(gv), max(gv)
    mins = [k for k in range(1, N) if gv[k] == m]
    maxs = [k for k in range(1, N) if gv[k] == M]
    return (m if mins else None, mins, M if maxs else None, maxs)


# 조밀한 격자로 단조성·최소 최대 판정 교차 확인(한 배열)
def grid_check(eps):
    pts = [R(i, 40) for i in range(1, 200)]
    vals = [gval(eps, p) for p in pts]
    return min(vals), pts[vals.index(min(vals))], max(vals), pts[vals.index(max(vals))]


ALL = list(itertools.product((1, -1), repeat=N))
def cond(eps, p=2, m=-3, q=4, use_p=True, use_m=True, use_q=True):
    mm, mins, MM, maxs = min_max(eps)
    if mm is None: return False if (use_p or use_m) else (not use_q or (MM is not None and q in maxs))
    ok = True
    if use_p: ok &= p in mins
    if use_m: ok &= mm == m
    if use_q: ok &= MM is not None and q in maxs
    return ok


sel = [e for e in ALL if cond(e)]
assert sel == [(-1, -1, 1, 1, -1)], sel
E = sel[0]
assert gints(E) == [1, -1, -3, -1, 1, -1]
gm = grid_check(E); assert gm[0] == -3 and gm[1] == 2 and gm[2] == 1 and gm[3] == 4, gm
print('S2 배열 유일: (-,-,+,+,-), 정수점 값 1,-1,-3,-1,1,-1')

# (1): 값 조건 없이 최소·최대 위치만으로 정해지는 네 칸
loc = [e for e in ALL if cond(e, use_m=False)]
assert sorted(loc) == sorted([(-1, -1, 1, 1, -1), (1, -1, 1, 1, -1)]), loc
assert all(e[1:] == (-1, 1, 1, -1) for e in loc)
A1 = Iab(E, 2, R(9, 2)); assert A1 == R(3, 2)
assert {Iab(e, 2, R(9, 2)) for e in loc} == {A1}
print('S2 (1) OK: 3/2 (위치 조건만으로 정해짐)')

# (2): 첫 칸 부호(최솟값 -3)가 있어야 정해짐
Eplus = (1, -1, 1, 1, -1)                     # 첫 칸을 +로(최솟값 -3 안 씀)
assert gval(Eplus, 2) == -1 and gval(E, 2) == -3
A2 = Iab(E, 0, R(7, 2)); assert A2 == -R(1, 2)
assert len({Iab(e, 0, R(7, 2)) for e in loc}) == 2          # 위치 조건만으로는 안 정해짐
print('S2 (2) OK: g(2)=ε-2=-3 → ε=-1, ∫_0^{7/2} f = -1/2')

# (3): g(1/3) — 첫 칸 안의 값. 정의대로, 그리고 2∫_0^x f - ∫_0^5 f 로 두 번 계산
P3 = R(1, 3)
assert sp.integrate(6 * x**2 - 6 * x, (x, 0, P3)) == -R(7, 27) and Iab(E, 0, P3) == -R(7, 27) and Iab(E, 0, 5) == -1
A3 = gval(E, P3); assert A3 == R(13, 27) == 2 * Iab(E, 0, P3) - Iab(E, 0, 5)
assert len({gval(e, P3) for e in loc}) == 2                 # 위치 조건만으로는 안 정해짐 → (2)의 부호 결정이 실제로 쓰임
# g(2)=-3과 뒤 네 칸만으로(첫 칸 부호 없이) 거슬러 올라가면 첫 칸 부호에 따라 값이 갈림
def g_anch(e1, X):  # 0<X<=1, g(1)=g(2)+2=-1 에서 거슬러 감
    return -1 - 2 * e1 * sp.integrate(cell[0], (x, X, 1))
assert g_anch(-1, P3) == A3 and g_anch(1, P3) == -R(67, 27)
# 1판 (3)처럼 반 칸 대칭으로 읽히는 점이 아님: 첫 칸 가운데 값은 첫 칸 부호와 무관(=뒤 네 칸 합의 반대)이라 쓰지 않음
assert gval(E, R(1, 2)) == gval(Eplus, R(1, 2)) == 0
print('S2 (3) OK: g(1/3) = 2·(-7/27) + 1 = 13/27 (첫 칸 부호에 따라 ±13/27)')


def parse(s_):
    m = re.search(r'\\\((-?)\\dfrac\{(\d+)\}\{(\d+)\}\\\)', s_) or re.search(r'\\\((-?)\\dfrac(\d)(\d)\\\)', s_)
    if m: return R(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [R(3, 2), -R(1, 2), R(13, 27)], got
print('S2 답 확인(파일의 ans와 계산값 일치)')

# ---- 원문 I70 직접 풀이: (0,4), x=2 최솟값 0 → (+,-,+,-), ∫_{1/2}^4 f = -1/2 (②)
cellO = cell[:4]
def IabO(eps, a, b):
    s = 0
    for n in range(1, 5):
        lo, hi = max(a, n - 1), min(b, n)
        if lo < hi: s += sp.integrate(eps[n - 1] * cellO[n - 1], (x, lo, hi))
    return s
selO = []
for e in itertools.product((1, -1), repeat=4):
    gv = [IabO(e, 0, k) - IabO(e, k, 4) for k in range(5)]
    if gv[2] == 0 and min(gv) == 0: selO.append(e)
assert selO == [(1, -1, 1, -1)]
assert IabO(selO[0], R(1, 2), 4) == -R(1, 2) and F.I['I70'][2] == '②'
print('I70 원문 OK: -1/2 (②)')

# ---- 답이 서로 다르고 본문·소문항에 인쇄된 수와 다름(절댓값 포함, 분수 포함), 서답형1 답과 다름
def printed_numbers(s_):
    # 문장에 인쇄된 수: 분수와 정수. 절댓값으로 모음.
    out = set()
    for a_, b_ in re.findall(r'\\d?frac\{(\d+)\}\{(\d+)\}', s_): out.add(R(int(a_), int(b_)))
    for a_, b_ in re.findall(r'\\d?frac(\d)(\d)', s_): out.add(R(int(a_), int(b_)))
    rest = re.sub(r'\\d?frac(\{\d+\}\{\d+\}|\d\d)', ' ', s_)
    rest = re.sub(r'&[a-z]+;', ' ', rest)
    out |= {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'\\[a-zA-Z]+', ' ', rest))}
    return out
BODY = printed_numbers(S2['body'])
SUBS = set().union(*[printed_numbers(qq) for qq, _ in S2['subs']])
assert {0, 1, 2, 3, 4, 5, 6} <= BODY and SUBS == {0, 2, R(9, 2), R(7, 2), R(1, 3)}, (BODY, SUBS)
ANS = {A1, A2, A3}
assert len(ANS) == 3 and len({abs(v) for v in ANS}) == 3      # 서로 다르고 부호만 다른 쌍도 없음
assert not ({abs(v) for v in ANS} & (BODY | SUBS)), (ANS, BODY, SUBS)
assert A1 != -A2 and A1 != -A3 and A2 != -A3
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1v = set()
    for a_ in _p7['SITEMS']['S1']['ans']:
        for mm in re.findall(r'\\\((.*?)\\\)', a_):
            try: S1v.add(parse(r'\(' + mm + r'\)'))
            except Exception: pass
    assert not (ANS & S1v), ('서답형1 답과 겹침', ANS & S1v)
    print('서답형1 답과 겹치지 않음', sorted(S1v))
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq and '개수' not in qq
assert '이러한' not in txt and '오직' not in txt and '<br>' not in txt and '<div' not in txt and '\n' not in txt
for w in ('속한다', '생각하자', '마다', '중근', '접선', '넓이', '속도', '위치', '둘러싸인', '라 하자'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w and '(가)' not in w and '(나)' not in w
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'[+-]\s*,|3/2|1/2|13/27|ε|부호|배열|g\(2\)', l_) for l_ in head), head

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
rev = (1, 1, -1, -1, 1)                       # 최소·최대 앞뒤 부호를 거꾸로(첫 칸은 원문처럼 +)
alt = (1, -1, 1, -1, 1)                       # 원문처럼 번갈아
w1 = [Iab(rev, 2, R(9, 2)), Iab(alt, 2, R(9, 2)), 1 + 1 - 1]
assert w1 == [-R(3, 2), R(1, 2), 1], w1
w2 = [Iab(Eplus, 0, R(7, 2)), Iab(alt, 0, R(7, 2)), Iab(rev, 0, R(7, 2)), -1 - 1 + 1 + 1]
assert w2 == [R(3, 2), R(1, 2), R(1, 2), 0], w2
w3 = [gval(Eplus, P3), gval(alt, P3), gval(rev, P3), g_anch(1, P3), 2 * Iab(E, 0, P3), Iab(E, 0, P3)]
assert w3 == [-R(13, 27), -R(13, 27), -R(13, 27), -R(67, 27), -R(14, 27), -R(7, 27)], w3
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'-\dfrac32', r'\dfrac12', r'\(1\)', r'\dfrac32', r'\(0\)', r'-\dfrac{13}{27}', r'-\dfrac{67}{27}', r'-\dfrac{14}{27}', r'-\dfrac{7}{27}'): assert wv in Wt, wv
# 이름 붙인 틀린 배열(첫 칸 +, 번갈아, 거꾸로)은 세 소문항 가운데 (2)·(3)에서 모두 정답과 다른 값. (1)은 첫 칸과 무관하므로 Eplus만 같음.
for nm, e_ in (('번갈아', alt), ('거꾸로', rev)):
    assert Iab(e_, 2, R(9, 2)) != A1 and Iab(e_, 0, R(7, 2)) != A2 and gval(e_, P3) != A3, nm
assert Iab(Eplus, 2, R(9, 2)) == A1 and Iab(Eplus, 0, R(7, 2)) != A2 and gval(Eplus, P3) != A3
# 전수(32가지): 소문항마다 정답과 같은 값이 나오는 틀린 배열
co1 = sorted(e for e in ALL if e != E and Iab(e, 2, R(9, 2)) == A1)
co2 = sorted(e for e in ALL if e != E and Iab(e, 0, R(7, 2)) == A2)
co3 = sorted(e for e in ALL if e != E and gval(e, P3) == A3)
assert co1 == sorted(e for e in ALL if e != E and e[2:] == E[2:]), co1     # (1): 3–5번째 칸이 정답과 같은 배열뿐(1·2번째 칸은 (1)의 구간 밖)
assert all(e[0] == -1 and sum(e[1:]) == 0 for e in co3) and len(co3) == 5, co3
# 기록: (3)이 같은 틀린 배열은 첫 칸 -·뒤 네 칸 합 0인 다섯 가지뿐이고, 모두 (1)에서 이미 다른 값
assert all(Iab(e, 2, R(9, 2)) != A1 for e in co3)
# 세 소문항을 모두 맞히는 틀린 배열은 없음
assert not [e for e in ALL if e != E and (Iab(e, 2, R(9, 2)), Iab(e, 0, R(7, 2)), gval(e, P3)) == (A1, A2, A3)]
# (1) 끝값 전수: 반정수 끝값 가운데 2–5번째 칸 배열 16가지에서 값이 겹치는 배열 수가 가장 적은 쪽
def n_same(a_, b_): return sum(1 for e in itertools.product((1, -1), repeat=4) if Iab((1,) + e, a_, b_) == Iab(E, a_, b_))
Hs = [R(k, 2) for k in range(2, 11)]
cands = [(a_, b_) for a_ in Hs for b_ in Hs if a_ < 3 < b_ and Iab(E, a_, b_).q != 1]
assert n_same(2, R(9, 2)) == min(n_same(a_, b_) for a_, b_ in cands) == 2
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)
print('기록: (3)이 정답과 같은 틀린 배열', co3, '— 모두 (1)에서 다른 값 / (2)가 같은 틀린 배열', co2)

# ---- 우회로 점검(답만 3단계라 선지 소거·역대입 해당 없음)
assert all(v != int(v) for v in ANS)                       # ① 정수 짐작 불가
assert A3 not in (R(1, 3), R(2, 3), 2 * P3 - 1, 1 - 2 * P3)   # ③ 비례(칸의 1/3)로 어림한 값은 오답
assert Iab(Eplus, 0, R(7, 2)) != A2 and gval(Eplus, P3) != A3   # ⑥ 첫 갈래(첫 칸 +, 원문 습관)는 오답
assert g_anch(1, P3) != A3                                  # ⑥' (2) 없이 g(2)=-3에서 거슬러 가도 첫 칸 부호가 필요
print('우회로: 정수 짐작·비례 어림·첫 갈래(첫 칸 +) 모두 오답, (3)은 첫 칸 부호 없이는 안 정해짐')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
def triples(es): return {(Iab(e, 2, R(9, 2)), Iab(e, 0, R(7, 2)), gval(e, P3)) for e in es}
s_noq = [e for e in ALL if cond(e, use_q=False)]
assert len(s_noq) == 3 and len(triples(s_noq)) == 3, s_noq
abl('x=4에서 최댓값', f'필요(없으면 배열 {len(s_noq)}개, 답 {len(triples(s_noq))}가지)')
s_nom = [e for e in ALL if cond(e, use_m=False)]
assert len(s_nom) == 2 and len(triples(s_nom)) == 2
assert triples([Eplus]) == {(R(3, 2), R(3, 2), -R(13, 27))}
abl('최솟값 -3', '필요(없으면 (+,-,+,+,-)도 됨, (2) 3/2·(3) -13/27)')
s_nop = [e for e in ALL if cond(e, use_p=False)]
assert len(triples(s_nop)) > 1, s_nop
abl('최솟값 위치 x=2', f'필요(없으면 배열 {len(s_nop)}개, 답 {len(triples(s_nop))}가지)')
# 계수 6: 계수 c면 칸 적분 c/6 → 최솟값 -3과 맞는 배열·답이 달라짐
c = sp.Symbol('c', positive=True)
assert sp.integrate(c * x * (1 - x), (x, 0, 1)) == c / 6
for cv in (3, 12):
    sc = R(cv, 6)
    ok = [e for e in ALL if (lambda gv: min(gv) * sc == -3 and gv[2] == min(gv) and gv[4] == max(gv))(gints(e))]
    assert ok == [] or Iab(ok[0], 0, R(7, 2)) * sc != A2
abl('계수 6', '필요(계수 3이면 해 없음, 12면 다른 배열)')
# 위끝 5(=구간 끝): 위끝을 4로 두면 g(2)=ε-1-(1+1)... 배열이 달라짐
def g4(eps, X): return Iab(eps, 0, X) - Iab(eps, X, 4)
s4 = [e for e in ALL if (lambda gv: gv[2] == -3 and min(gv) == -3 and gv[4] == max(gv))([g4(e, k) for k in range(6)])]
assert all(e != E for e in s4)
abl('위끝 5', '필요(위끝을 4로 두면 정답 배열이 조건을 만족하지 않음)')
print('ALL OK')
