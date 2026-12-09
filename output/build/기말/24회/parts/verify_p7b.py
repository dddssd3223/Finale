# -*- coding: utf-8 -*-
# 24회 서답형2 재출제판 (D71 후보_순위 3, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re
x, C = sp.symbols('x C', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + S2.get('after', '') + ''.join(qq for qq, _ in S2['subs'])
assert r"\(f(0)=-2\), \(f'(0)=9\)" in S2['body'] and r"f(x)+k & (|x|&gt;1)" in S2['body'] and r"-f(x) & (|x|\le1)" in S2['body']
assert r"\lim_{x\to a-}\frac{g(x)-g(a)}{x-a}" in S2['body'] and '0\\) 이하이다. 다음 물음에 답하시오.' in S2['body']
assert r"\(f(1)\)의 값" in S2['subs'][0][0] and r"\(g(3)\)의 값" in S2['subs'][1][0]
assert '개수가 \\(2\\)가 되도록 하는 정수 \\(t\\)의 최댓값' in S2['subs'][2][0]
for fld in [S2['sol'], S2['rubric'], [S2['fast'], S2['wrong']]]:
    for w in fld: assert '(가)' not in w and '(나)' not in w, w[:40]


def gval(f, k, a): return -f.subs(x, a) if abs(a) <= 1 else f.subs(x, a) + k


def ok_cond(f, k, lo=-4, hi=4, n=80, side='-'):
    """모든 a에서 한쪽(side) 미분계수 존재·<=0. 다항식 조각이라 그쪽 조각이 a에서 g(a)로 이어지면
    그 조각의 도함수 값, 이어지지 않으면 존재하지 않는다."""
    fp = sp.diff(f, x)
    def piece(a):
        if side == '-': return (-f, -fp) if -1 < a <= 1 else (f + k, fp)
        return (-f, -fp) if -1 <= a < 1 else (f + k, fp)
    pts = sorted(set([R(lo) + (hi - lo) * R(i, n) for i in range(n + 1)] + [R(-1), R(1)]))
    for a in pts:
        e, d = piece(a)
        if sp.simplify(e.subs(x, a) - gval(f, k, a)) != 0: return False
        if d.subs(x, a) > 0: return False
    return sp.Poly(fp, x).LC() < 0                       # 끝없는 바깥 구간에서 f'<=0


# ---- 조건이 f와 k를 하나로 정함: f = p x^3 + q x^2 + 9x - 2 격자 전수, k 격자
fam = []
for pv in [R(i, 2) for i in range(-12, 13) if i != 0]:
    for qv in [R(i, 2) for i in range(-8, 9)]:
        f_ = pv * x**3 + qv * x**2 + 9 * x - 2
        if ok_cond(f_, -2 * f_.subs(x, -1)): fam.append((pv, qv))
assert fam == [(-3, 0)], fam
f0 = -3 * x**3 + 9 * x - 2
assert sp.diff(f0, x).subs(x, 0) == 9 and f0.subs(x, 0) == -2 and sp.expand(sp.diff(f0, x) - 9 * (1 - x**2)) == 0
ks = [kv for kv in range(-40, 41) if ok_cond(f0, kv)]
assert ks == [16], ks
k0 = 16; assert k0 == -2 * f0.subs(x, -1)
assert not ok_cond(f0, -2 * f0.subs(x, 1))                # 원문 습관 k=-2f(1)은 조건 위반
assert ok_cond(f0, -2 * f0.subs(x, 1), side='+') and not ok_cond(f0, k0, side='+')   # 우미분계수였다면 k=-2f(1)

# (1)
A1 = f0.subs(x, 1); assert A1 == 4
# (2)
A2 = gval(f0, k0, 3); assert A2 == -40 and f0.subs(x, 3) == -56
# (3)


def nroots(f, k, tv):
    rs = set()
    for r in sp.real_roots(sp.Poly(sp.expand(f + k - tv), x)):
        if abs(r) > 1: rs.add(r)
    for r in sp.real_roots(sp.Poly(sp.expand(-f - tv), x)):
        if abs(r) <= 1: rs.add(r)
    return len(rs)


T = [R(i, 4) for i in range(-120, 121)]
two = [tv for tv in T if nroots(f0, k0, tv) == 2]
assert two == [tv for tv in T if -4 <= tv < 20], (two[:2], two[-2:])
assert all(nroots(f0, k0, tv) == 1 for tv in T if not (-4 <= tv < 20))
assert nroots(f0, k0, 20) == 1 and nroots(f0, k0, -4) == 2 and nroots(f0, k0, R(1999, 100)) == 2
A3 = max(tv for tv in two if tv == int(tv)); assert A3 == 19
assert -f0.subs(x, 1) == -4 and f0.subs(x, 1) + k0 == 20
print('S2 OK: f=-3x^3+9x-2, k=16 하나 / (1) 4 (2) -40 (3) -4<=t<20 → 19')


def parse(s_): return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))
got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3], got

# ---- 원문 D71 직접 풀이: f'(0)=6, 우미분계수, 최댓값 13 → k+f(1/2) = 15/4 (①)
fo = -2 * x**3 + 6 * x + C; ko = -2 * fo.subs(x, 1)
Co = sp.solve(sp.Eq(-fo.subs(x, -1), 13), C)[0]; assert Co == -9
fo9 = fo.subs(C, Co); ko9 = ko.subs(C, Co); assert ko9 == 10 and ok_cond(fo9, ko9, side='+')
two_o = [tv for tv in [R(i, 2) for i in range(-20, 40)] if nroots(fo9, ko9, tv) == 2]
assert max(two_o) == 13 and min(two_o) == R(-5, 2)
assert ko9 + fo9.subs(x, R(1, 2)) == R(15, 4) and F.I['D71'][2] == '①'
print('D71 원문 OK: 15/4 (①)')

# ---- 답이 서로 다르고 본문 수와 다름
BODY = {abs(sp.Integer(v)) for v in re.findall(r'\d+', txt)}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not ({abs(v) for v in ANS} & BODY), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(mm) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) if re.fullmatch(r'-?\d+', mm)}
    assert not (ANS & S1nums), ANS & S1nums
    b1 = _p7['SITEMS']['S1']['body'] + ''.join(q_[0] for q_ in _p7['SITEMS']['S1']['subs'])
    assert 'lim' not in b1 and '실근' not in b1 and '감소' not in txt       # 두 서답형의 본문 장치·낱말이 겹치지 않음
    print('서답형1과 답·본문 장치가 겹치지 않음', sorted(S1nums))
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq and '개수는' not in qq
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and '\n' not in txt
for w in ('속한다', '생각하자', '마다', '중근', '접선', '넓이', '속도', '위치', r'\int'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'C\s*=|k\s*=|16|19|-40|점프|9-9x|f\(-1\)', l_) for l_ in head), head

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
kw = -2 * f0.subs(x, 1); assert kw == -8
w2 = [gval(f0, kw, 3), -f0.subs(x, 3)]; assert w2 == [-64, 56]
two_w = [tv for tv in range(-40, 40) if nroots(f0, kw, tv) == 2]         # 연결점을 x=1로 잡은(조건 위반) g에서의 범위
assert (min(two_w), max(two_w)) == (-15, 8)
w3 = [20, max(two_w), -4]; assert w3 == [20, 8, -4]
assert A2 not in w2 and A3 not in w3
for wv in (r'\(-64\)', r'\(56\)', r'\(20\)', r'\(8\)', r'\(-4\)'): assert wv in S2['wrong'], wv
print('실수 경로 값이 모두 정답과 다름:', w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 소거·역대입은 해당 없음)
assert A3 != 20                                                           # ① 정수 짐작: 닫힌 끝으로 본 20은 오답
assert A3 not in (f0.subs(x, 1) + k0, -f0.subs(x, 1), -f0.subs(x, -1), f0.subs(x, -1) + k0)   # ③ 경계 값 그 자체가 아님
assert A2 != -f0.subs(x, 3) and A2 != f0.subs(x, 3)                        # (2) 조각을 잘못 고르거나 k를 빼먹으면 오답
assert A1 not in (9, -2, sp.diff(f0, x).subs(x, 1))                        # (1) 본문 수·f'(1)과 다름
# ② 범위 논법: (3)의 범위 길이 24(점프 크기)만으로는 위끝이 정해지지 않음(상수항·k 필요)
assert (f0.subs(x, 1) + k0) - (-f0.subs(x, 1)) == 24 == 2 * sp.integrate(sp.diff(f0, x), (x, -1, 1))
print('우회로: 닫힌 위끝 20, 원문 습관 8, 조각 혼동 56 모두 오답')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
fC = -3 * x**3 + 9 * x + C
assert len({fC.subs(C, cv).subs(x, 1) for cv in (-2, 0, 3)}) == 3 and all(ok_cond(fC.subs(C, cv), -2 * fC.subs(C, cv).subs(x, -1)) for cv in (0, 3))
abl('f(0)=-2', '필요(없으면 상수항마다 조건이 성립해 세 답이 모두 달라짐)')
f_c = lambda c: c * (x - x**3 / 3) - 2
assert all(ok_cond(f_c(c), -2 * f_c(c).subs(x, -1)) for c in (3, 6)) and f_c(3).subs(x, 1) != A1
abl("f'(0)=9", '필요(없으면 f\'=c(1-x^2)의 c가 정해지지 않음)')
f_alt = x**3 + 9 * x - 2                                                   # 존재만(부호 조건 없음): k=-2f(-1)이면 모든 점에서 존재
assert sp.diff(f_alt, x).subs(x, 0) == 9 and f_alt.subs(x, 1) != A1
abl("'0 이하'", '필요(없으면 f=x^3+9x-2 등도 가능, (1) 8)')
# '존재'를 빼면(존재하는 점에서만 0 이하) k가 정해지지 않음
assert gval(f0, 0, 3) != A2
abl("'값이 존재'", '필요(없으면 k가 정해지지 않아 (2)·(3)이 정해지지 않음)')
abl('극한의 방향 a-', '필요(a+이면 k=-8, (2) -64, (3) 8)')

# ---- Opus판·11회 S2와 설정·수치·묻는 값이 다름
op = {}; exec(open(os.path.join(HERE, '..', 'parts_opus', 'p7b.py')).read(), op)
so = op['SITEMS']['S2']; bo = so['body'] + ''.join(q_ for q_, _ in so['subs'])
assert r'x\to a+' in bo and r"f'(0)=3" in bo and r'\int' in bo and '최솟값' in bo
assert r'x\to a+' not in txt and '최솟값' not in txt and r"f'(2)" not in txt
ao = {sp.Integer(re.search(r'\\\((-?\d+)\\\)', a_).group(1)) for a_ in so['ans']}
o11 = {}; exec(open(os.path.join(HERE, '..', '..', '11회', 'parts', 'p7.py')).read(), o11)
s11 = o11['SITEMS']['S2']; b11 = s11['body'] + ''.join(q_ for q_, _ in s11['subs']) + ''.join(v for _, v in s11['cond'])
a11 = {sp.Integer(v) for a_ in s11['ans'] for v in re.findall(r'-?\d+', a_.split(')', 1)[1])}
assert r'x\to a+' in b11 and not (ANS & (ao | a11)), (ao, a11)
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        i_ = t_.find('## D71'); sec = t_[i_:t_.find('\n## D72', i_)] if i_ >= 0 else ''
        assert r'\to a-' not in sec and '정수 \\(t\\)의 최댓값' not in sec, fn
for fn, ns_ in (('p3.py', (11,)), ('p4.py', (16,))):
    pp = os.path.join(HERE, fn)
    if os.path.exists(pp):
        _p = {}; exec(open(pp).read(), _p)
        for n in ns_:
            if n in _p.get('ITEMS', {}): print(f'{n}번 본문(장치 대조):', _p['ITEMS'][n]['body'][:200])
    else: print(f'{fn} 없음: {ns_}번 장치 대조는 나중에')
print('ALL OK')
