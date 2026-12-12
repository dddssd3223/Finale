# -*- coding: utf-8 -*-
# 24회 서답형2 (D71 후보_순위 3, 답만 3단계) 검증 3판 · author='claude'
import sympy as sp, os, sys, re
x, t, p, q, C, K = sp.symbols('x t p q C K', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + S2.get('after', '') + ''.join(qq for qq, _ in S2['subs'])
assert r"f'(0)=3" in S2['body'] and r"f(x)+k & (|x|&gt;1)" in S2['body'] and r"-f(x) & (|x|\le1)" in S2['body']
assert r"\lim_{x\to a+}\frac{g(x)-g(a)}{x-a}" in S2['body'] and '0\\) 이하이다. 다음 물음에 답하시오.' in S2['body']
assert r"\(f'(2)\)의 값" in S2['subs'][0][0]
assert r"\(g(0)=-2\)일 때, \(\displaystyle\int_{-2}^{2}g(x)\,dx\)의 값" in S2['subs'][1][0]
assert r"실수 \(t\)의 최댓값이 \(12\)일 때" in S2['subs'][2][0] and '정수 \\(t\\)의 최솟값' in S2['subs'][2][0]
assert 'x=-1' not in S2['subs'][1][0] and 'to-1' not in ''.join(q for q, _ in S2['subs'])   # 발문이 점프 위치를 가리키지 않음
for fld in [S2['sol'], S2['rubric'], [S2['fast'], S2['wrong']]]:
    for w in fld: assert '(가)' not in w and '(나)' not in w, w[:40]                # 본문에 없는 라벨 금지


def ok_ga(f, k, lo=-6, hi=6, n=240):
    """(가): 모든 a에서 우미분계수 존재·<=0.  다항식 조각이라 각 점의 우미분계수는
    오른쪽 연속이면 오른쪽 조각의 도함수 값, 오른쪽 연속이 아니면 존재하지 않음."""
    fp = sp.diff(f, x)
    def gv(a): return -f.subs(x, a) if abs(a) <= 1 else f.subs(x, a) + k
    def right_piece(a): return (-f, -fp) if -1 <= a < 1 else (f + k, fp)
    pts = sorted(set([R(lo) + (hi - lo) * R(i, n) for i in range(n + 1)] + [R(-1), R(1)]))
    for a in pts:
        expr, d = right_piece(a)
        if sp.simplify(expr.subs(x, a) - gv(a)) != 0: return False          # 오른쪽 연속 아님
        if d.subs(x, a) > 0: return False
    # 바깥쪽 끝없는 구간: 이차 f'의 부호(최고차) 확인
    if sp.Poly(fp, x).LC() > 0: return False
    return True


# ---- (가)가 f'과 k를 정함: f = p x^3 + q x^2 + 3x + C 꼴 전수(격자), k는 오른쪽 연속이 강제
fam = []
for pv in [R(i, 2) for i in range(-6, 7) if i != 0]:
    for qv in [R(i, 2) for i in range(-6, 7)]:
        f_ = pv * x**3 + qv * x**2 + 3 * x + 2
        k_ = -2 * f_.subs(x, 1)
        if ok_ga(f_, k_, -4, 4, 80): fam.append((pv, qv))
assert fam == [(-1, 0)], fam
f0 = -x**3 + 3 * x + 2
assert not ok_ga(f0, -2 * f0.subs(x, 1) + 1, -4, 4, 80)            # k가 다르면 x=1에서 오른쪽 연속이 깨짐
assert not ok_ga(f0, -2 * f0.subs(x, -1), -4, 4, 80)               # 연속 점을 x=-1로 잡은 k는 (가) 위반
for Cv in [R(-5), R(0), R(2), R(7, 2)]:
    fc = -x**3 + 3 * x + Cv
    assert ok_ga(fc, -2 * fc.subs(x, 1))                          # 모든 상수항에서 (가) 성립
fC = -x**3 + 3 * x + C
assert sp.diff(fC, x).subs(x, 0) == 3

# (1)
A1 = sp.diff(fC, x).subs(x, 2); assert A1 == -9
print('S2 (1) OK: f\'=3-3x^2 하나, f\'(2)=-9')

# 오른쪽 연속은 x=1에서만 필요: k=-2f(1). x=-1에서는 위로 점프(크기 8, 상수항과 무관) — (3)의 범위 길이
kC = -2 * fC.subs(x, 1)
jump = sp.simplify(-fC.subs(x, -1) - (fC.subs(x, -1) + kC))
assert jump == 8 and sp.integrate(3 - 3 * x**2, (x, -1, 1)) == 4
assert sp.simplify(-fC.subs(x, 1) - (fC.subs(x, 1) + kC)) == 0

# (2) g(0)=-2 → C=2, k=-8, ∫_{-2}^{2} g
Cs = sp.solve(sp.Eq(-fC.subs(x, 0), -2), C); assert Cs == [2]
f2 = fC.subs(C, 2); k2 = kC.subs(C, 2); assert k2 == -8 and f2.subs(x, 1) == 4 and f2.subs(x, -1) == 0


def Ig(f, k):
    return sp.integrate(f + k, (x, -2, -1)) + sp.integrate(-f, (x, -1, 1)) + sp.integrate(f + k, (x, 1, 2))


A2 = Ig(f2, k2); assert A2 == -16
assert sp.integrate(-f2, (x, -1, 1)) == -4 and sp.integrate(f2 + k2, (x, -2, -1)) + sp.integrate(f2 + k2, (x, 1, 2)) == -12
print('S2 (2) OK: C=2, k=-8, ∫_{-2}^{2} g = -16')


def nroots(f, k, tv):
    rs = set()
    for r in sp.real_roots(sp.Poly(sp.expand(f + k - tv), x)):
        if abs(r) > 1: rs.add(r)
    for r in sp.real_roots(sp.Poly(sp.expand(-f - tv), x)):
        if abs(r) <= 1: rs.add(r)
    return len(rs)


# (3) 실근 2개인 t의 최댓값 12 → C (전수: 상수항 격자마다 실근 2개 범위의 최댓값)
T = [R(i, 4) for i in range(-80, 81)]
def two_set(Cv):
    fc = fC.subs(C, Cv); kc = kC.subs(C, Cv)
    return [tv for tv in T if nroots(fc, kc, tv) == 2]
okC = [Cv for Cv in range(-20, 11) if two_set(Cv) and max(two_set(Cv)) == 12]
assert okC == [-10], okC
assert sp.solve(sp.Eq(-fC.subs(x, -1), 12), C) == [-10]
f3 = fC.subs(C, -10); k3 = kC.subs(C, -10); assert k3 == 16 and f3.subs(x, -1) + k3 == 4
two = two_set(-10)
assert two == [tv for tv in T if 4 < tv <= 12], (two[:3], two[-3:])
assert all(nroots(f3, k3, tv) == 1 for tv in T if not (4 < tv <= 12))
A3 = min(tv for tv in two if tv == int(tv)); assert A3 == 5
assert nroots(f3, k3, 4) == 1 and nroots(f3, k3, 12) == 2
print('S2 (3) OK: C=-10, 실근 2개 ⇔ 4<t<=12, 정수 t의 최솟값 5')


def parse(s_):
    m = re.search(r'\\\((-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?\\\)', s_)
    if m: return R(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [-9, -16, 5], got
print('S2 답 확인(파일의 ans와 계산값 일치)')

# ---- 원문 D71 직접 풀이: f'(0)=6, 최댓값 13 → k+f(1/2) = 15/4 (①)
fo = -2 * x**3 + 6 * x + C; ko = -2 * fo.subs(x, 1)
Co = sp.solve(sp.Eq(-fo.subs(x, -1), 13), C)[0]; assert Co == -9
fo9 = fo.subs(C, Co); ko9 = ko.subs(C, Co); assert ko9 == 10
assert ok_ga(fo9, ko9, -4, 4, 80)
two_o = [tv for tv in [R(i, 2) for i in range(-20, 40)] if nroots(fo9, ko9, tv) == 2]
assert max(two_o) == 13 and min(two_o) == R(-5, 2)
assert ko9 + fo9.subs(x, R(1, 2)) == R(15, 4) and F.I['D71'][2] == '①'
print('D71 원문 OK: 15/4 (①)')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1 답과도 다름
BODY = {sp.Integer(v) for v in re.findall(r'-?\d+', re.sub(r'\\[a-z]+', ' ', txt))} | {sp.Integer(v) for v in re.findall(r'\d+', txt)}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY) and not ({abs(v) for v in ANS} & {abs(v) for v in BODY}), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(mm) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) if re.fullmatch(r'-?\d+', mm)}   # 수 답만(식 답은 제외)
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
for fn, ns_ in (('p3.py', (11,)), ('p4.py', (16,)), ('p5.py', (17,)), ('p6.py', (18,))):
    pp = os.path.join(HERE, fn)
    if os.path.exists(pp):
        _p = {}; exec(open(pp).read(), _p)
        for n in ns_:
            if n in _p.get('ITEMS', {}): print(f'{n}번 본문(장치 대조):', _p['ITEMS'][n]['body'][:200])
    else:
        print(f'{fn} 없음: {ns_}번 장치 대조는 나중에')
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq and '개수는' not in qq
# 본문 점검
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and '\n' not in txt
for w in ('속한다', '생각하자', '마다', '중근', '접선', '넓이', '속도', '위치'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'C\s*=|k\s*=|-16|-9|점프|3-3x|f\(1\)|홀수차', l_) for l_ in head), head

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
w1 = [-A1]                                                                   # -f'와 섞음 → 9
kw = -2 * f2.subs(x, -1); assert kw == 0                                     # 연속 점을 x=-1로
Cw = sp.solve(sp.Eq(fC.subs(x, 0) + kC, -2), C)[0]; assert Cw == -2          # g(0)을 바깥 조각으로
w2 = [Ig(f2, kw), Ig(fC.subs(C, Cw), kC.subs(C, Cw)),
      sp.integrate(f2 + k2, (x, -2, -1)) + sp.integrate(f2, (x, -1, 1)) + sp.integrate(f2 + k2, (x, 1, 2))]   # 안쪽을 f로
assert w2 == [0, 0, -8], w2
w3 = [4]                                                                    # 닫힌 아래끝
Cl = sp.solve(sp.Eq(fC.subs(x, -1) + kC, 12), C)[0]; assert Cl == -18       # 최댓값을 점프 아래쪽 값으로
w3.append(min(tv for tv in range(-5, 40) if nroots(fC.subs(C, Cl), kC.subs(C, Cl), tv) == 2)); assert w3[-1] == 13
# 연속 점을 x=-1로(k=-2f(-1)): 범위 [-2-C, 6-C), 위끝 12 → C=-6 → 최솟값 4
kwC = -2 * fC.subs(x, -1)
Cv5 = sp.solve(sp.Eq(fC.subs(x, 1) + kwC, 12), C)[0]; assert Cv5 == -6
tw = [tv for tv in range(-10, 20) if nroots(fC.subs(C, -6), kwC.subs(C, -6), tv) == 2]
assert min(tw) == 4 and max(tw) == 11
w3.append(min(tw))
assert w3 == [4, 13, 4]
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'\(9\)', r'\(0\)', r'\(-8\)', r'\(4\)', r'\(13\)'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 소거·역대입은 해당 없음)
# ① 정수 짐작: 범위의 첫 정수(닫힌 끝으로 보면 4)가 정답이 아님
assert A3 != 4
# ③ 구간 끝 일치: 묻는 t는 경계 x=±1의 함숫값·조건의 11 그 자체가 아님(아래끝+1)
assert A3 not in (f3.subs(x, 1) + k3, -f3.subs(x, 1), -f3.subs(x, -1), f3.subs(x, -1) + k3, 12)
# ⑥ 첫 갈래: 연속 점을 먼저 보이는 x=-1로 잡으면 (2) 0, (3) 3 — 오답
# (2)·(3)은 서로 다른 상수항 조건(각 소문항 안에서만 성립)
assert f2 != f3
print('우회로: 닫힌 끝 4, 위끝/아래끝 혼동 13, 연속 점 착각 (2) 0·(3) 4 모두 오답')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
# f'(0)=3을 빼면 f'=c(1-x^2)의 c가 정해지지 않음
cc = sp.Symbol('cc', positive=True)
assert sp.diff(cc * (x - x**3 / 3), x).subs(x, 2) == -3 * cc
abl("f'(0)=3", '필요(없으면 (1) -3c로 정해지지 않음)')
# 우미분계수 조건을 빼면 k·f'이 정해지지 않음: 다른 삼차·k에서도 g(0)=-2 가능
f_alt = x**3 + 3 * x + 2
assert -f_alt.subs(x, 0) == -2 and sp.diff(f_alt, x).subs(x, 2) != A1
abl('우미분계수 조건', '필요(없으면 f\'(2)·k가 정해지지 않음)')
# 조건의 '0 이하'를 빼면(존재만) f'의 부호 조건이 없어 f'이 정해지지 않음
f_alt2 = x**3 + 3 * x + 2
assert sp.diff(f_alt2, x).subs(x, 0) == 3 and sp.diff(f_alt2, x).subs(x, 2) == 15
abl("조건의 '0 이하'", '필요(없으면 f\'=3x^2+3 등도 가능, (1) 15)')
# (2)의 g(0)=-2를 빼면 적분값이 상수항에 따라 바뀜
assert len({Ig(fC.subs(C, Cv), kC.subs(C, Cv)) for Cv in [0, 2, 5]}) == 3
abl('(2)의 g(0)=-2', '필요(없으면 상수항마다 적분값이 다름)')
# (3)의 최댓값 12를 빼면 상수항마다 답이 다름
mins = set()
for Cv in [0, 2, 5]:
    fc = fC.subs(C, Cv); kc = kC.subs(C, Cv)
    mins.add(min(tv for tv in range(-20, 12) if nroots(fc, kc, tv) == 2))
assert len(mins) == 3
abl('(3)의 최댓값 12', '필요(없으면 상수항마다 답이 다름)')
# 경계 |x|<=1의 등호: |x|<1로 바꾸면 점프가 x=1로 옮겨 (2)·(3)이 바뀜
kb = -2 * fC.subs(x, -1); assert sp.simplify((fC.subs(x, -1) + kb) - (fC.subs(x, -1) + kb)) == 0 and sp.simplify(-fC.subs(x, -1) - (fC.subs(x, -1) + kb)) == 0
abl('경계 |x|<=1', '필요(원문 예상밖 1: |x|>=1 쪽이면 연속 점이 x=-1로 옮겨 k가 바뀜)')
# 3판: (3)의 최댓값이 11회 S2 (나)와 같은 수가 아님, 정답이 11회 S2 답과 겹치지 않음
o11 = {}; exec(open(os.path.join(HERE, '..', '..', '11회', 'parts', 'p7.py')).read(), o11)
s11 = o11['SITEMS']['S2']
assert '\\(11\\)' in ''.join(v for _, v in s11['cond']) and '\\(11\\)' not in txt
a11 = {sp.Integer(v) for a_ in s11['ans'] for v in re.findall(r'-?\d+', a_.split(')', 1)[1])}
assert not ({A1, A2, A3} & a11), a11
print('ALL OK')
