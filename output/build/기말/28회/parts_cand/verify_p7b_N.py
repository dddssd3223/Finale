# -*- coding: utf-8 -*-
# 28회 서답형2 새 원문 후보 AS2N 검증 · author='claude'
# 세 답 · 유일성(기호 증명 + 격자 전수) · 원문 M59 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식
# 실행: 28회 폴더에서 python3 parts_cand/verify_p7b_N.py
import sympy as sp, numpy as np, os, sys, re
from fractions import Fraction as Fr
x, a, b, c, p, k = sp.symbols('x a b c p k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ns = {}; exec(open(os.path.join(HERE, 'p7b_N.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + ''.join(subs)
assert r"최고차항의 계수가 \(1\)인 삼차함수 \(f(x)\)" in bd and r"\(0\)이 아닌 모든 실수 \(x\)" in bd
assert r"9x^2-12\le\dfrac{f(4x)-f(x)}{3x}\le3x^4+9x^2" in bd
assert r"\(f'(3)\)" in subs[0] and '극댓값과 극솟값의 차' in subs[1] and r"pf'(x)" in subs[2] and '정수 \\(p\\)의 개수' in subs[2]

L = lambda: 9 * x**2 - 12
R = lambda: 3 * x**4 + 9 * x**2
f = x**3 + a * x**2 + b * x + c
M = sp.expand(sp.cancel((f.subs(x, 4 * x) - f) / (3 * x)))
assert M == 21 * x**2 + 5 * a * x + b

# ---- 정확한 판정기: 다항식 P(x)>=0 이 모든 실수 x에서(=0이 아닌 모든 x에서, 연속) 성립하는가
def nonneg(P):
    P = sp.Poly(sp.expand(P), x)
    if P.degree() <= 0: return P.LC() >= 0 if P.degree() == 0 else True
    if P.LC() < 0 or P.degree() % 2: return False
    crit = [r_ for r_ in sp.Poly(P.diff(x), x).real_roots()]
    return all(sp.N(P.as_expr().subs(x, r_), 50) >= -sp.Rational(1, 10**40) for r_ in crit)

def feasible(av, bv, Lx=None, Rx=None, Mx=None):
    Mv = (Mx if Mx is not None else M).subs({a: av, b: bv})
    ok = True
    if Lx is not None: ok &= nonneg(Mv - Lx)
    if Rx is not None: ok &= nonneg(Rx - Mv)
    return bool(ok)

# ---- (1) 기호 증명: 왼쪽 ⇔ 25a^2<=48(b+12), 오른쪽 ⇒ b<=-12-5√2|a| (x=±√2)
left = sp.expand(M - L()); assert left == 12 * x**2 + 5 * a * x + b + 12
assert sp.expand(sp.discriminant(left, x) - (25 * a**2 - 48 * (b + 12))) == 0
right = sp.expand(R() - M); assert right == 3 * x**4 - 12 * x**2 - 5 * a * x - b
s2 = sp.sqrt(2)
assert sp.simplify(right.subs(x, s2) - (-12 - 5 * s2 * a - b)) == 0 and sp.simplify(right.subs(x, -s2) - (-12 + 5 * s2 * a - b)) == 0
# 맞물림: b+12 <= -5√2|a| 와 25a^2 <= 48(b+12) => 25a^2 + 240√2|a| <= 0 => a=0
u = sp.Symbol('u', nonnegative=True)
assert sp.solve(sp.Eq(25 * u**2 + 240 * s2 * u, 0), u) == [0]
assert feasible(0, -12, L(), R())
assert sp.factor(right.subs({a: 0, b: -12})) == 3 * (x**2 - 2)**2 and left.subs({a: 0, b: -12}) == 12 * x**2
fv = f.subs({a: 0, b: -12}); fp = sp.diff(fv, x)
A1 = fp.subs(x, 3); assert A1 == 15
# 격자 전수(정확 판정): a∈[-3,3] 1/4 간격, b∈[-20,0] 1/4 간격 → (0,-12) 하나
grid = [(Fr(i, 4), Fr(j, 4)) for i in range(-12, 13) for j in range(-80, 1)]
Q = lambda v: sp.Rational(v.numerator, v.denominator)
feas = [(ai, bj) for ai, bj in grid if feasible(Q(ai), Q(bj), L(), R())]
assert feas == [(Fr(0), Fr(-12))], feas
# 수치 촘촘 격자(numpy): a, b 0.05 간격, x 0.001 간격
xs = np.linspace(-4, 4, 8001); xs = xs[np.abs(xs) > 1e-9]
cnt = 0
for av in np.arange(-1, 1.0001, 0.05):
    for bv in np.arange(-14, -10, 0.05):
        Mv = 21 * xs**2 + 5 * av * xs + bv
        if (Mv - (9 * xs**2 - 12)).min() >= -1e-9 and (3 * xs**4 + 9 * xs**2 - Mv).min() >= -1e-9:
            cnt += 1; assert abs(av) < 1e-9 and abs(bv + 12) < 1e-9, (av, bv)
assert cnt == 1
print("S2 (1) OK: a=0, b=-12 유일(기호 증명·격자 전수), f'(3)=15")

# ---- (2)
crit = sorted(sp.solve(fp, x)); assert crit == [-2, 2]
assert sp.diff(fp, x).subs(x, -2) < 0 and sp.diff(fp, x).subs(x, 2) > 0
A2 = sp.simplify(fv.subs(x, -2) - fv.subs(x, 2)); assert A2 == 32 and not A2.has(c)
print('S2 (2) OK: 극댓값-극솟값 = 32 (c와 무관)')

# ---- (3)
G = sp.expand(M.subs({a: 0, b: -12}) - p * fp); assert G == sp.expand((21 - 3 * p) * x**2 + 12 * (p - 1))
okp = lambda pv: bool(nonneg(G.subs(p, pv)))
P_ok = [pv for pv in range(-50, 51) if okp(pv)]
assert P_ok == list(range(1, 8)), P_ok
A3 = len(P_ok); assert A3 == 7
assert not okp(0) and not okp(8) and okp(1) and okp(7)
# 실수 p 범위 [1, 7] 확인(1/12 간격)
PR = [sp.Rational(i, 12) for i in range(-120, 121) if okp(sp.Rational(i, 12))]
assert min(PR) == 1 and max(PR) == 7
# (1)의 수치와 무관: a=0, b<0이면 정수 p는 1..7
for bv in (-3, -5, -12, -20):
    Gb = sp.expand(21 * x**2 + bv - p * (3 * x**2 + bv))
    assert [pv for pv in range(-50, 51) if nonneg(Gb.subs(p, pv))] == list(range(1, 8))
print('S2 (3) OK: 1 <= p <= 7, 정수 7개 (b<0이면 b와 무관)')

got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [15, 32, 7], got

# ---- 원문 M59 직접 풀이: 296
bo = F.I['M59'][0]; assert F.I['M59'][2] == '296' and 'f(2x)-f(0)' in bo
Mo = sp.expand(sp.cancel((f.subs(x, 2 * x) - f.subs(x, 0)) / (2 * x)))
Lo = sp.diff(f, x) / 2 + x**2 - 2
assert sp.expand(sp.discriminant(sp.expand(Mo - Lo), x) - (a**2 - 3 * b - 12)) == 0
fo = [(ai, bj) for ai in range(-4, 5) for bj in range(-12, 1) if nonneg(sp.expand(Mo - Lo).subs({a: ai, b: bj})) and nonneg(sp.expand(x**4 - Mo).subs({a: ai, b: bj}))]
assert fo == [(0, -4)] and sp.diff(f, x).subs({a: 0, b: -4, x: 10}) == 296
print("M59 원문 OK: f'(10)=296")

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
print('본문 수:', sorted(BODY))
assert BODY == {0, 1, 2, 3, 4, 9, 12}, BODY
assert len(set(got)) == 3 and not ({abs(v) for v in got} & BODY)
p7 = os.path.join(ROOT, 'parts', 'p7.py')
_p = {}; exec(open(p7).read(), _p)
s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
assert not (s1 & set(got)), s1
print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
noL = [(ai, bj) for ai, bj in grid if feasible(Q(ai), Q(bj), None, R())]
vals = {27 + 6 * ai + bj for ai, bj in noL}       # f'(3)=27+6a+b
assert len(noL) > 1 and len(vals) > 1 and (Fr(0), Fr(-13)) in noL
abl('왼쪽 부등식 9x^2-12 <=', f"필요(빼면 (a,b) {len(noL)}쌍(격자), f'(3) 값 {len(vals)}가지 — 예 a=0, b=-13)")
noR = [(ai, bj) for ai, bj in grid if feasible(Q(ai), Q(bj), L(), None)]
assert len(noR) > 1 and (Fr(0), Fr(0)) in noR
abl('오른쪽 부등식 <= 3x^4+9x^2', f'필요(빼면 (a,b) {len(noR)}쌍(격자), 예 a=0, b=0)')
# 최고차항 계수 1 빼기: f=m x^3+..., 가운데 21m x^2+5a x+b
others = []
for mv in (sp.Rational(1, 2), sp.Rational(2, 3), sp.Rational(3, 4)):
    Mm = 21 * mv * x**2 + 5 * a * x + b
    for bv in (-12, -11, -10):
        if feasible(0, bv, L(), R(), Mm): others.append((mv, bv))
assert others
mv0, bv0 = others[0]
abl("'최고차항의 계수가 1'", f"필요(빼면 예 최고차항 {mv0}, f'(x)={3*mv0}x^2{bv0:+d}도 만족 — (1)·(2) 값이 달라짐)")
# '0이 아닌 모든 실수' → '모든 양수 x'로 약하게 하면 유일성 깨짐
pos_ok = []
xs2 = np.linspace(1e-6, 5, 50001)
for ai, bj in [(Fr(-1, 4), Fr(-11)), (Fr(-1, 2), Fr(-11)), (Fr(-1, 4), Fr(-12))]:
    Mn = 21 * xs2**2 + 5 * float(ai) * xs2 + float(bj)
    if (Mn - (9 * xs2**2 - 12)).min() >= -1e-12 and (3 * xs2**4 + 9 * xs2**2 - Mn).min() >= -1e-12: pos_ok.append((ai, bj))
assert pos_ok
abl("'0이 아닌 모든 실수 x' (양수만으로 줄이면)", f'필요(양수 x만이면 예 a={pos_ok[0][0]}, b={pos_ok[0][1]}도 만족)')

# ---- 오답 경로 값
W = S2['wrong']
# x=±1 대입 실수 → b<=-9-5|a|, b=-9 → f'(3)=18
assert sp.expand(right.subs(x, 1)) == -9 - 5 * a - b and 27 + (-9) == 18
# 원문 습관(가운데를 0에서 시작하는 평균변화율 (f(4x)-f(0))/(4x)=16x^2+4ax+b로) → f 미정
Mh = sp.expand(sp.cancel((f.subs(x, 4 * x) - f.subs(x, 0)) / (4 * x))); assert Mh == 16 * x**2 + 4 * a * x + b
hab = [bv for bv in range(-12, 1) if feasible(0, bv, L(), R(), Mh)]
assert hab == [-12, -11, -10, -9, -8, -7, -6, -5], hab
assert sp.simplify((3 * x**4 - 7 * x**2).subs(x, sp.sqrt(sp.Rational(7, 6)))) == sp.Rational(-49, 12)
# (2) 16, -32 / (3) 8(p>=0), 5(등호 뺌)
assert fv.subs({x: -2, c: 0}) == 16 and -A2 == -32
assert len([pv for pv in range(0, 51) if (21 - 3 * pv) >= 0]) == 8 and len(range(2, 7)) == 5
for wv in (r"\(f'(3)=18\)", r'\(16\)', r'\(-32\)', r'\(8\)개', r'\(5\)개', r"\(f'(3)=27\)", r'\dfrac{49}{12}'): assert wv in W, wv
assert 18 != A1 and 27 != A1 and 16 != A2 and A3 not in (5, 8)
print('실수 경로 값: (1) 18·27·f 미정, (2) 16·-32, (3) 8·5 — 정답과 다름')

# ---- 우회로 (답만 3단계)
# ① 원문 답 296·원문 b=-4 습관: f'(3)=27-4=23 != 15
assert 27 - 4 != A1
# ② 짐작 풀이 [약점 기록]: a=0을 짐작하고 오른쪽 등호만 맞추면 b=-12 (왼쪽 없이) — 원문과 같은 지름길
assert feasible(0, -12, None, R()) and not feasible(0, sp.Rational(-119, 10), None, R())
# ③ (3) 첫 갈래(최고차항 비교만 p<=7) → 개수 정해지지 않음, p>=0 습관 → 8 ≠ 7
# ④ (3) 정수 짐작: 본문 수에 7 없음, 1..7은 두 끝을 모두 판단해야 나옴
print('우회로 확인(짐작 지름길 ②는 note 약점에 기록)')

# ---- 형식
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert pts == [4, 3, 3] and all('답만' in w for _, w in S2['subs'])
for qq in subs: assert '합' not in qq and '모든 \\(p' not in qq
for bad_w in ('이러한', '이와 같은', '오직', '넓이', '절댓값', '접선', '접하', '주기', '속한다', '생각하자', '마다', '중근', '역함수', '실근', '만나', '교점'):
    assert bad_w not in txt, bad_w
assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt)
assert '<br' not in txt and '<div' not in txt and 'fig' not in txt
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w) and '<br' not in w, fld
for qq in subs: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', qq)
head = [l_ for l_ in open(os.path.join(HERE, 'p7b_N.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'판별|최소점|맞물|√|sqrt|=\s*-?\d', l_) for l_ in head), head
for k_ in ('vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops', 'key', 'src', 'level', 'var', 'note', 'sol', 'rubric', 'fast', 'wrong', 'cand', 'author'):
    assert k_ in S2, k_
assert S2['db_ref'] == 'M59 학교식_예상 3' and S2['bunseok'] is False and S2['cand'] == 'AS2N' and S2['key'] == 'M59' and S2['author'] == 'claude'
# 인쇄 N제·이전 회차와 같은 설정 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert 'f(4x)-f(x)' not in t_ and '3x^4+9x^2' not in t_, fn
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '28회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert not ('f(4x)-f(x)' in t_ and '3x^4' in t_), (r_, fn)
# 같은 회차: 원문 키 M59가 다른 번호에 없음, 실근·교점 낱말 문항은 13·18 그대로(S2는 0)
keys, cnt = [], []
for fn in sorted(os.listdir(os.path.join(ROOT, 'parts'))):
    if re.fullmatch(r'p\d+\.py', fn):
        o = {}; exec(open(os.path.join(ROOT, 'parts', fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            keys.append(it.get('key'))
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            if re.search('실근|만나|교점', b_): cnt.append(str(k_))
assert 'M59' not in keys, keys
print('28회 다른 번호 키:', [k_ for k_ in keys if k_])
print('실근·교점 낱말 문항(S2 제외):', cnt)
print('ALL OK')
