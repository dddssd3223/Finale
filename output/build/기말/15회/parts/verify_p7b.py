# -*- coding: utf-8 -*-
# 15회 서답형2 (I70 후보_순위 2 학교식, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re, itertools
x, t, a = sp.symbols('x t a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def piece(coef, s, n):
    """n-1≤x≤n에서 f = s·|coef(x-n+1)(x-n)| (s=±1). 구간 안에서 (x-n+1)(x-n)<0"""
    return -s * coef * (x - n + 1) * (x - n)


def integ(coef, signs, lo, hi):
    """∫_lo^hi f (0≤lo≤hi≤len(signs)) — 구간별로 직접 적분"""
    tot = sp.Integer(0)
    for n, s in enumerate(signs, 1):
        l, h = max(lo, n - 1), min(hi, n)
        if l < h: tot += sp.integrate(piece(coef, s, n), (x, l, h))
    return sp.nsimplify(tot)


def gval(coef, signs, x0):
    N = len(signs); return integ(coef, signs, 0, x0) - integ(coef, signs, x0, N)


def fval(coef, signs, x0):
    n = int(sp.floor(x0)) + 1; return piece(coef, signs[n - 1], n).subs(x, x0)


def has_ext_at(coef, signs, k, val, kind):
    """열린구간 (0,N)에서 g가 x=k에서 최댓값(kind=1)/최솟값(kind=-1) val을 갖는가.
    g는 정수 사이 구간에서 단조(g'=2f, 부호 일정)이므로 정수점 값과 양 끝 극한값(도달하지 않음)만 비교"""
    N = len(signs)
    if val is not None and gval(coef, signs, k) != val: return False
    gk = gval(coef, signs, k)
    inner = [gval(coef, signs, j) for j in range(1, N)]
    ends = [gval(coef, signs, 0), gval(coef, signs, N)]
    return all(kind * (gk - v) >= 0 for v in inner + ends)


def solve_all(dcond=R(15), k=2, val=20, kind=1, N=4, coef=None, pos=True):
    """조건을 만족시키는 (a, 부호 배열) 전부. dcond: g'(3/2)의 값(None이면 a를 기호로 둠)"""
    out = []
    for signs in itertools.product((1, -1), repeat=N):
        if coef is not None: cands = [coef]
        elif dcond is None: cands = [sp.Integer(6)]          # 척도만 다르므로 대표값으로 배열만 조사
        else:
            cands = [v for v in sp.solve(sp.Eq(2 * fval(a, signs, R(3, 2)), dcond), a) if v > 0]
        for c in cands:
            if dcond is not None and 2 * fval(c, signs, R(3, 2)) != dcond: continue
            if pos is not None and not has_ext_at(c, signs, k, val, kind): continue
            out.append((c, signs))
    return out


def parse(sv):
    m = re.search(r'\\\((.*?)\\\)', sv).group(1)
    m2 = re.fullmatch(r'(-?)\\d?frac\{(\d+)\}\{(\d+)\}', m)
    return (-1 if m2[1] else 1) * R(int(m2[2]), int(m2[3])) if m2 else sp.Integer(m)


# ---- g'(x)=2f(x)를 구간별 식으로 직접 확인 (배열 (+,+,-,-), a=30)
sg = (1, 1, -1, -1)
for n in range(1, 5):
    Gn = integ(30, sg, 0, n - 1) + sp.integrate(piece(30, sg[n - 1], n), (x, n - 1, t)) - (sp.integrate(piece(30, sg[n - 1], n), (x, t, n)) + integ(30, sg, n, 4))
    assert sp.expand(sp.diff(Gn, t) - 2 * piece(30, sg[n - 1], n).subs(x, t)) == 0
# f는 정수점에서 0이라 어떤 부호 배열이든 연속, 구간 안에서는 |f|>0
assert all(piece(a, 1, n).subs(x, n) == 0 and piece(a, 1, n).subs(x, n - 1) == 0 for n in range(1, 5))
assert sp.integrate(piece(a, 1, 1), (x, 0, 1)) == a / 6 and piece(a, 1, 2).subs(x, R(3, 2)) == a / 4

# ---- 변형: 16가지 배열 전수 → 하나
sols = solve_all()
assert sols == [(30, (1, 1, -1, -1))], sols
A1, sg = sols[0]
A2 = integ(A1, sg, 0, 1); A3 = integ(A1, sg, R(3, 2), 4)
got = [parse(s) for s in S2['ans']]
assert got == [A1, A2, A3], (got, A1, A2, A3)
assert (A1, A2, A3) == (30, 5, -R(15, 2))
assert [gval(A1, sg, j) for j in range(5)] == [0, 10, 20, 10, 0]             # x=2에서만 20
assert integ(A1, sg, 0, 4) == 0 and A3 == -integ(A1, sg, 0, R(3, 2))          # fast
print('S2 답', A1, A2, A3, '· 부호 배열', sg)
# 답이 본문·소문항에 나온 수와 다르고 서로 다름
assert len({A1, A2, A3}) == 3 and not ({A1, A2, A3} & {0, 1, 2, 4, 15, 20, R(3, 2)})
# 배점 합 10, 판단 자리 (2)가 가장 큼
pts = [int(re.match(r'(\d+)점', v).group(1)) for _, v in S2['subs']]
assert sum(pts) == 10 and pts[1] == max(pts) and len(pts) == 3
assert all('답만' in v for _, v in S2['subs'])
# 본문 점검: '다음' 겹침 없음, 맨 부등호 없음, 금지어·들여쓴 줄·<br> 없음
txt = S2['body'] + ''.join(v for _, v in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(s for s, _ in S2['subs'])
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt
assert '<br>' not in txt and '<div' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note'): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', S2[fld]), fld
for fld in ('rubric', 'sol'):
    for v in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', v), fld

# ---- wrong에 적은 값 계산
W = S2['wrong']
assert sp.solve(sp.Eq(a / 4, 15), a) == [60]                                   # g'=f
assert (a * x * (x - 1)).subs(x, R(3, 2)) == 3 * a / 4 and sp.solve(sp.Eq(2 * 3 * a / 4, 15), a) == [10]  # n=1인 식에 3/2 대입
alt = (-1, 1, -1, 1)                                                           # 번갈아 바뀌는 배열(원문의 거울)
assert integ(30, alt, 0, 1) == -5 and integ(30, alt, R(3, 2), 4) == R(5, 2) and gval(30, alt, 2) == 0 != 20
assert piece(30, 1, 1).subs(x, R(1, 2)) == R(15, 2)                             # 정적분 대신 꼭짓점 높이
assert integ(30, sg, 1, 4) == -5 and integ(30, sg, 2, 4) == -10                 # 반 구간을 전체로 / 빼먹음
for wv in (r'\(60\)', r'\(10\)', r'\(-5\)', r'\(\dfrac{15}{2}\)', r'\(\dfrac52\)', r'\(-10\)'):
    assert wv in W, wv
assert A1 not in (60, 10) and A2 not in (-5, R(15, 2)) and A3 not in (R(5, 2), -5, -10)

# ---- 원문 I70 직접 풀이: 계수 6, x=2에서 최솟값 0 → 배열 (+,-,+,-), ∫_{1/2}^4 f = -1/2 (정답 ②)
so = solve_all(dcond=None, val=0, kind=-1, coef=6)
assert so == [(6, (1, -1, 1, -1))] and integ(6, so[0][1], R(1, 2), 4) == -R(1, 2)
assert F.I['I70'][2] == '②' and F.I['I70'][1][1] == r'-\dfrac12'
print('원문 I70 답 -1/2 확인')

# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# g'(3/2)=15: 빼면 a=30 말고 a=60(배열 (+,+,-,+), (-,+,-,-))도 가능
s1 = [(c, s) for s in itertools.product((1, -1), repeat=4) for c in (30, 60) if has_ext_at(c, s, 2, 20, 1)]
assert sorted(s1) == sorted([(30, (1, 1, -1, -1)), (60, (1, 1, -1, 1)), (60, (-1, 1, -1, -1))])
for s in itertools.product((1, -1), repeat=4):                                 # 기호 a로 전수: g(2)=a/6·(s1+s2-s3-s4)=20
    cs = [c for c in sp.solve(sp.Eq(gval(a, s, 2), 20), a) if c > 0]
    assert all(c in (30, 60) for c in cs) and all(has_ext_at(c, s, 2, 20, 1) == ((c, s) in s1) for c in cs)
abl("g'(3/2)=15", '필요(빼면 a=60인 함수 둘도 조건에 맞아 세 답 모두 정해지지 않음)')
# 최댓값의 값 20
s2 = solve_all(val=None)
assert len(s2) == 4 and {integ(c, s, 0, 1) for c, s in s2} == {5, -5} and {integ(c, s, R(3, 2), 4) for c, s in s2} == {R(5, 2), -R(15, 2)}
s2b = solve_all(val=0); assert s2b == [(30, (-1, 1, -1, 1))]
abl('최댓값 20의 값', '필요((2)·(3): 빼면 바깥 두 구간의 부호가 자유로워 함수가 4개, (2)는 5 또는 -5, (3)은 5/2 또는 -15/2. 0이면 배열 (-,+,-,+); (1)에는 쓰이지 않음)')
# 최댓값의 위치 x=2: 지우면 x=3에서 최대인 배열도 가능
s3d = [(c, s) for c, s in solve_all(pos=None) if any(has_ext_at(c, s, k, 20, 1) for k in (1, 2, 3))]
assert sorted(s3d) == sorted([(30, (1, 1, -1, -1)), (30, (1, 1, 1, -1))])
assert integ(30, (1, 1, 1, -1), R(3, 2), 4) == R(5, 2) != A3 and solve_all(k=3) == [(30, (1, 1, 1, -1))]
abl('최댓값의 위치 x=2', '필요((3): 지우면 x=3에서 최댓값 20인 배열 (+,+,+,-)도 맞아 (3)이 5/2 또는 -15/2)')
# 최댓값 → 최솟값
s4 = solve_all(kind=-1); assert s4 == []
abl('최댓값(최솟값이 아님)', "필요(최솟값 20이면 조건에 맞는 함수가 없음)")
# f의 연속성: 정적분이 정의되고 g가 미분가능하며 g'(x)=2f(x)라는 근거((1)), 이웃한 두 정수 사이에서 부호가 일정하다는 근거((2))
#   g(2)=20은 네 구간의 정적분이 모두 ±5의 끝값일 때만 가능: p+m-m'-q=20, 각 절댓값 ≤5
assert gval(30, sg, 2) == 4 * sp.integrate(piece(30, 1, 1), (x, 0, 1))
abl('f(x)가 연속', "필요(원문 조건 그대로. 빼면 f의 정적분과 g'(3/2)=2f(3/2)가 보장되지 않아 (1)부터 성립하지 않음. 값 20이 구간 넓이의 4배라 (2)·(3)의 값 자체는 부호 일정 없이도 같음)")
# 계수 자리(a 대신 원문의 6): g'(3/2)=15와 모순
assert 2 * piece(6, 1, 2).subs(x, R(3, 2)) == 3 != 15
abl('계수 a(양수)', "필요(a가 (1)의 답. 원문처럼 6이면 g'(3/2)=3이라 조건과 어긋남)")
# 구간 (0,4): (0,6)이면 g(2)=∫_0^2 f-∫_2^6 f
s6 = solve_all(N=6)
abl('열린구간 (0,4)', f'필요((0,6)이면 조건에 맞는 함수가 {len(s6)}개: ' + ('(3)이 정해지지 않음' if len({integ(c, s, R(3, 2), 4) for c, s in s6}) != 1 else '없거나 답이 달라짐') + ')')
assert len(s6) != 1 or integ(s6[0][0], s6[0][1], R(3, 2), 4) != A3
print('ALL OK')
