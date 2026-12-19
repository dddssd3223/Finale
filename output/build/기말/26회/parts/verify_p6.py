# -*- coding: utf-8 -*-
# A18 1판 (시험지 17번 자리, parts 키 18, 원문 D23, db_ref 'D23 학교식_예상 2') 검증
# 원문 풀이 · 정답 유일(갈래 전수 + h의 극값 판정기) · 선지 등차 · 오답 경로 값
# · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys, random
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, b, c, m, q, al = sp.symbols('x a b c m q alpha', real=True)
R = sp.Rational
SRC = open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read()
ns = {}; exec(SRC, ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert list(ns['ITEMS']) == [18] and it['cand'] == 'A18' and it['key'] == 'D23'
assert it['db_ref'] == 'D23 학교식_예상 2' and it['level'] == '상' and it['bunseok'] is False
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표 계수 ●
assert 'core' not in it and not it.get('cond') and len(it['wrongs']) >= 2
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '중근', r'\sum', '넓이', '최댓값', '최솟값',
           '개수', '보기', '다음 조건', 'cases', '|', r'\int', 'f(0)=0', '주기', '만나는'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert full.rstrip().endswith(r"\(f'(2)\)의 값은?")
assert r'\(x=1\)에서 극대이고 \(x=3\)에서 극소이다' in full and r'\(f(x)\)의 극솟값이 \(-11\)' in full
assert r'\(g(x)=2x-1\)' in full and r'\(f(x)\ge g(x)\)이면 \(h(x)=f(x)\), \(f(x)&lt;g(x)\)이면 \(h(x)=g(x)\)라 하자' in full
for s_ in ('a', 'b', 'k', 'm', 'p', 'q', 't'):   # 척도 문자 · 미정계수를 본문에 두지 않음
    assert not re.search(r'\\\(\s*' + s_ + r'\s*\\\)', full), s_
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'm\s*=|-9|=5|꺾인|교점|갈래 \(|극소점|f\(3\)', head) and '풀이' in head and '17번' in head
assert '시험지 17번' in it['note']
print('형식 · 메타 OK')

# ---------- h = max(f, g)의 극값 판정기 (정확한 판정: 좌우 조각과 고계 미분계수 부호) ----------
def rr(P):
    P = sp.Poly(sp.expand(P), x)
    return [] if P.degree() <= 0 else sorted(set(sp.real_roots(P)), key=lambda r: float(r))
def sgn(e):
    v = sp.N(e, 60)
    return 0 if abs(v) < sp.Float('1e-40') else (1 if v > 0 else -1)
def side_sign(P, x0, side):
    """x0의 side(+1 오른쪽, -1 왼쪽) 가까이에서 P(x)-P(x0)의 부호"""
    for k in range(1, 6):
        d = sgn(sp.diff(P, x, k).subs(x, x0))
        if d: return d * (side ** k)
    return 0
def piece(fx, gx, x0, side):
    D = sp.expand(fx - gx)
    v = sgn(D.subs(x, x0))
    if v == 0:
        v = side_sign(D, x0, side)
    return fx if v > 0 else gx
def h_extrema(fx, gx):
    cand = set(rr(sp.diff(fx, x))) | set(rr(fx - gx))
    mx, mn = [], []
    for x0 in sorted(cand, key=lambda r: float(r)):
        L, Rr = piece(fx, gx, x0, -1), piece(fx, gx, x0, 1)
        sl, sr = side_sign(L, x0, -1), side_sign(Rr, x0, 1)
        if sl < 0 and sr < 0: mx.append(x0)
        if sl > 0 and sr > 0: mn.append(x0)
    return mx, mn
def f_min_values(fx):
    out = []
    fp = sp.diff(fx, x)
    for r in rr(fp):
        if side_sign(fx, r, -1) > 0 and side_sign(fx, r, 1) > 0: out.append(sp.nsimplify(sp.N(fx.subs(x, r), 50), rational=False))
    return out
def same(u, v): return sgn(sp.sympify(u) - v) == 0
def ok(fx, gx, X1=1, X3=3, LV=-11, need_max=True, need_min=True, need_fmin=True):
    mx, mn = h_extrema(fx, gx)
    c1 = (not need_max) or any(same(r, X1) for r in mx)
    c2 = (not need_min) or any(same(r, X3) for r in mn)
    fm = f_min_values(fx)
    c3 = (not need_fmin) or (len(fm) == 1 and same(fm[0], LV))
    return c1 and c2 and c3

# ---------- 원문 D23 ----------
gO = 2*x + 3
fo = 2*x**3 + a*x**2 + b*x + 18
sols_o = []
for eqs in ([sp.diff(fo, x).subs(x, 1), sp.diff(fo, x).subs(x, 3)], [sp.diff(fo, x).subs(x, 1), (fo - gO).subs(x, 3)]):
    for s in sp.solve(eqs, [a, b], dict=True):
        fv = fo.subs(s)
        if ok(fv, gO, need_fmin=False) and len(set(rr(fv - gO))) == 3 and all(sgn(sp.diff(fv - gO, x).subs(x, r)) for r in rr(fv - gO)):
            sols_o.append(fv)
assert len(sols_o) == 1
fO = sols_o[0]
fmx = [fO.subs(x, r) for r in rr(sp.diff(fO, x))]
assert sum(fmx) == 31 and F.I['D23'][2] == '①' and F.I['D23'][1][0] == '31'
# 원문 수치 그대로 (가)를 빼면 두 갈래가 모두 남는다(상수항 고정이면 둘 다 맞거나 둘 다 틀림)
both = []
for eqs in ([sp.diff(fo, x).subs(x, 1), sp.diff(fo, x).subs(x, 3)], [sp.diff(fo, x).subs(x, 1), (fo - gO).subs(x, 3)]):
    for s in sp.solve(eqs, [a, b], dict=True):
        if ok(fo.subs(s), gO, need_fmin=False): both.append(s)
assert len(both) == 2
print('원문 D23: 극값의 합 31 OK · (가)를 빼면 원문 수치에서 두 갈래 모두 남음 OK')

# ---------- 이 문항: 정답 ----------
g = 2*x - 1
fS = x**3 - 9*x**2 + 15*x + 14
assert sp.expand(fS + 11 - (x - 5)**2*(x + 1)) == 0
assert sp.expand(sp.diff(fS, x) - 3*(x - 1)*(x - 5)) == 0
mx, mn = h_extrema(fS, g)
assert len(mx) == 1 and same(mx[0], 1) and len(mn) == 1 and same(mn[0], 3)   # '그 점에서만'으로 읽어도 같음
assert f_min_values(fS) == [-11]
assert sp.expand((fS - g) - (x - 3)*(x**2 - 6*x - 5)) == 0
assert fS.subs(x, 1) == 21 and g.subs(x, 1) == 1 and fS.subs(x, 3) == g.subs(x, 3) == 5
ANS = sp.diff(fS, x).subs(x, 2)
assert ANS == -9
ch = [sp.Integer(int(s)) for s in it['choices']]
assert ch[it['ans'] - 1] == ANS and it['ans'] == 1
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 3
print('정답 f\'(2) = -9 (①), h의 극값은 x=1 극대 · x=3 극소뿐 OK')

# ---------- 정답 유일: 갈래 전수 ----------
# f = x^3 + a x^2 + b x + c
fg = x**3 + a*x**2 + b*x + c
# (1) x=1: f(1)<g(1)이면 h=g(증가) 근처라 극값 아님. f(1)=g(1)이고 x=1이 극대이려면 오른쪽 조각이 감소해야 하는데
#     g는 증가 → 오른쪽 조각은 f, f'(1)<=0 → (f-g)'(1)=f'(1)-2<0 → 오른쪽에서 f<g → 모순. 따라서 f'(1)=0, f(1)>g(1).
assert sp.diff(g, x) == 2   # 위 논법에 쓰는 g'=2>0
# 위 논법을 수치로도 확인: f(1)=g(1)인 f를 무작위로 많이 잡아 x=1이 h의 극대가 되는 경우가 없음
random.seed(1)
for _ in range(400):
    av, bv = R(random.randint(-60, 60), 4), R(random.randint(-60, 60), 4)
    cv = sp.solve((fg - g).subs({a: av, b: bv}).subs(x, 1), c)[0]
    fv = fg.subs({a: av, b: bv, c: cv})
    assert not any(same(r, 1) for r in h_extrema(fv, g)[0])
b1 = sp.solve(sp.diff(fg, x).subs(x, 1), b)[0]          # f'(1)=0
f1 = fg.subs(b, b1)
mcrit = sp.solve(sp.diff(f1, x).subs(x, x) / (x - 1), x)  # 다른 임계점
mexpr = sp.solve(sp.cancel(sp.diff(f1, x) / (x - 1)), x)[0]
assert sp.simplify(mexpr + (3 + 2*a)/3) == 0
cands = []
# (2-i) 매끈한 갈래: f(3)>g(3), f'(3)=0 → f의 극솟값 f(3)=-11
sA = sp.solve([sp.diff(f1, x).subs(x, 3), f1.subs(x, 3) + 11], [a, c], dict=True)
assert len(sA) == 1
fA = sp.expand(f1.subs(sA[0]))
assert fA == x**3 - 6*x**2 + 9*x - 11
assert fA.subs(x, 3) < g.subs(x, 3) and fA.subs(x, 1) < g.subs(x, 1)   # h=f가 아님 → 모순
assert not ok(fA, g)
# (2-ii) 꺾인 갈래: f(3)=g(3)=5. f의 극솟값 -11은 임계점 1, m 중 큰 쪽에서(최고차항 양수)
c3 = sp.solve(f1.subs(x, 3) - 5, c)[0]
f3 = sp.expand(f1.subs(c, c3))
branch = {}
# m>1: f(m)=-11 / m<1: f(1)=-11 / m=1: 극값 없음
eqm = sp.factor(sp.expand(f3.subs(x, mexpr) + 11))
roots_a = sp.solve(eqm, a)
assert set(roots_a) == {-9, 0}
assert sp.expand(eqm - sp.Rational(4, 27)*a**2*(a + 9)) == 0
for av in roots_a:
    mv = mexpr.subs(a, av)
    if mv > 1: branch[av] = sp.expand(f3.subs(a, av))
for av in sp.solve(f3.subs(x, 1) + 11, a):
    if mexpr.subs(a, av) < 1: branch[('m<1', av)] = sp.expand(f3.subs(a, av))
# m=1 (a=-3) 이면 f'=3(x-1)^2 라 극솟값이 없음 → 제외
assert mexpr.subs(a, -3) == 1 and f_min_values(sp.expand(f3.subs(a, -3))) == []
# a=0 이면 m=-1 < 1 이라 위 m>1 갈래에서 빠지고, m<1 갈래의 해와 같은지 확인
assert mexpr.subs(a, 0) == -1
for k_, fv in list(branch.items()):
    cands.append((k_, fv, ok(fv, g)))
good = [fv for _, fv, o in cands if o]
assert len(good) == 1 and sp.expand(good[0] - fS) == 0
# m=-1(a=0)의 해: f=x^3-3x-13 → x=1에서 f가 극소 → h의 극대 아님
fE = sp.expand(f3.subs(a, 0))
assert fE == x**3 - 3*x - 13 and not ok(fE, g)
assert sp.diff(fE, x).subs(x, 2) == 9 and sp.Integer(9) not in ch
print('정답 유일 OK: 매끈한 갈래 탈락(h 검사), 꺾인 갈래 근 a=-9(정답) · a=0(m=-1, x=1 극소로 탈락) · 후보', len(cands))

# ---------- 후보표 (조건마다 따로) ----------
# 극대 1 + 극소 3만: 두 갈래 모두 한 문자 남음 → 여러 해
fam_smooth = [sp.expand(x**3 - 6*x**2 + 9*x + cv) for cv in (6, 10, 20)]
assert all(ok(fv, g, need_fmin=False) for fv in fam_smooth)
fam_corner = []
for mv in (4, 6, 7):
    fv = sp.integrate(3*(x - 1)*(x - mv), x); fv = sp.expand(fv + 5 - fv.subs(x, 3))
    fam_corner.append(fv); assert ok(fv, g, need_fmin=False)
assert len({sp.diff(fv, x).subs(x, 2) for fv in fam_smooth + fam_corner}) >= 3
print('후보표: (극대 1 · 극소 3)만 → 매끈한 갈래 c마다, 꺾인 갈래 m>3마다 해 OK')
print('        + f의 극솟값 -11 → 매끈한 갈래 1개(h 검사 탈락, f\'(2)=-3) · 꺾인 갈래 2개(m=5 정답 -9 · m=-1 탈락 9)')

# ---------- 오답 경로 ----------
W = {}
W['-3'] = sp.diff(fA, x).subs(x, 2)                                 # 매끈한 갈래 (검사 안 함)
f4 = fam_corner[0]                                                  # m=4 (꺾인 점 → m>3, 첫 정수)
W['-6'] = sp.diff(f4, x).subs(x, 2)
assert W['-3'] == -3 and W['-6'] == -6
assert f_min_values(f4) == [R(3, 2)]          # m=4의 극솟값 3/2 (조건 -11과 다름)
for w_ in it['wrongs']:
    assert w_ in it['choices'] and sp.Integer(int(w_)) == W[w_]
assert '극솟값은 \\(\\dfrac32\\)' in it['wrong'] or '극솟값은 \\(\\dfrac{3}{2}\\)' in it['wrong']
# ④ 0, ⑤ 3 : m=2, m=1 (m<=3이면 f'(3)>=0이라 x=3이 꺾인 극소가 못 됨)
for v, mv in ((0, 2), (3, 1)):
    assert 3*(2 - mv) == v and 3*(3 - 1)*(3 - mv) >= 0
print('오답 경로 OK: -3(매끈한 갈래) · -6(m=4 짐작)')

# ---------- 우회로 여섯 ----------
fam = lambda mv: 3*(2 - mv)                                          # 꺾인 갈래 f'(2) (m에 대한 식)
# ① 정수 짐작: m>3의 첫 정수 4 → -6 ≠ 정답
assert fam(4) != ANS and fam(4) in ch
# ② 범위 논법: m>3 → f'(2)<-3 인 선지가 둘 이상
assert len([v for v in ch if v < -3]) >= 2
# ③ 구간 끝 일치: 묻는 점 2는 조건의 점 1, 3과 다르고 f'(2)는 m에 따라 변함
assert 2 not in (1, 3) and fam(4) != fam(5)
# ④ 선지 소거: 극솟값 조건 이전 두 갈래의 대표값(매끈한 갈래는 f'(2)=-3 하나, 꺾인 갈래 정답) 모두 선지에
assert W['-3'] in ch and ANS in ch
# ⑤ 선지 역대입: 선지 v → m=2-v/3; 각 m은 f(3)-f(m)=16 을 세운 뒤에야 판정됨(정답 m=5만 통과)
phi = lambda mv: (mv - 3)**2*(mv + 3)/2
passed = [v for v in ch if (2 - sp.Rational(v, 3)) > 3 and phi(2 - sp.Rational(v, 3)) == 16]
assert passed == [ANS]
# ⑥ 첫 갈래: 매끈한 갈래는 오답, 삼차방정식에서 먼저 보이는 근 m=-1(a=0)은 탈락
assert W['-3'] != ANS and not ok(fE, g)
print('우회로 여섯 OK')

# ---------- 조건 빼 보기 ----------
# (a) f의 극솟값 빼기: 꺾인 갈래 m>3마다 해 → f'(2) 여러 값
vals = {sp.diff(fv, x).subs(x, 2) for fv in fam_corner}
assert len(vals) == 3
print('ABLATION 18 f의 극솟값 -11: 필요(f\'(2) =', sorted(vals), '…)')
# (b) x=3 극소 빼기: f'(1)=0, f(1)>g(1), f의 극솟값 -11 → 한 문자 남음
sols_b = []
for mv in (2, 3, 4, 6):
    fv = sp.integrate(3*(x - 1)*(x - mv), x); fv = sp.expand(fv - 11 - fv.subs(x, mv))
    if ok(fv, g, need_min=False): sols_b.append(sp.diff(fv, x).subs(x, 2))
assert len(set(sols_b)) >= 2
print('ABLATION 18 x=3에서 극소: 필요(f\'(2) =', sorted(set(sols_b)), '…)')
# (c) x=1 극대 빼기: f(3)=g(3) · f의 극솟값 -11 · x=3 극소 → 두 문자 남음
fz = []
for mv in (4, 5, 6):   # 극대 위치 p1 = (m + 6 - 32/(m-3)^2)/3 (f(3)-f(m)=16), 꺾인 점 x=3이 극소이려면 p1<3<m
    p1 = (mv + 6 - sp.Rational(32, (mv - 3)**2))/3
    assert p1 < 3
    fv = sp.integrate(3*(x - p1)*(x - mv), x); fv = sp.expand(fv + 5 - fv.subs(x, 3))
    assert ok(fv, g, need_max=False)
    fz.append(sp.diff(fv, x).subs(x, 2))
assert len(set(fz)) >= 2
print('ABLATION 18 x=1에서 극대: 필요(극대 위치에 따라 f\'(2) 여러 값)')
# (d) 최고차항의 계수 1 빼기: alpha (m-3)^2 (m+3) = 32
fz2 = []
for mv in (4, 5, 7):   # alpha = 32/((m-3)^2 (m+3))
    alv = sp.Rational(32, (mv - 3)**2*(mv + 3))
    fv = sp.integrate(3*alv*(x - 1)*(x - mv), x); fv = sp.expand(fv + 5 - fv.subs(x, 3))
    assert ok(fv, g)
    fz2.append(sp.diff(fv, x).subs(x, 2))
assert len(set(fz2)) == 3
print('ABLATION 18 최고차항의 계수 1: 필요(계수에 따라 f\'(2) 여러 값)')
# (e) g의 기울기 2(양수)가 하는 일: 기울기가 음수이면 꺾인 점 x=3-sqrt14 쪽도 극소가 되어 '그 점에서만'으로 읽을 때 갈림
gneg = -2*x + 11
fneg = sp.integrate(3*(x - 1)*(x - 5), x); fneg = sp.expand(fneg + 5 - fneg.subs(x, 3))
assert len(h_extrema(fneg, gneg)[1]) >= 2
print('기록: g의 기울기가 양수라 h의 극값은 x=1 · x=3 둘뿐(조건 문장이 한 가지로 읽힘)')

# ---------- sol 대조 ----------
for s_ in ('(m+1)^2(m-5)=0', 'x^3-9x^2+15x+14', r"f'(2)=3\times1\times(-3)=-9", 'f(3)=-11', 'g(3)=5'):
    assert s_ in it['sol'], s_
# 정답이 본문 수와 다름
nums = {sp.Integer(int(v)) for v in re.findall(r'-?\d+', re.sub(r'<[^>]+>', '', full))}
assert ANS not in nums and ANS != 31
print('sol 대조 · 본문 수 대조 OK')
print('ALL OK')
