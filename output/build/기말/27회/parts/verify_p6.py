# -*- coding: utf-8 -*-
# A18 원문 교체 1판 (27회 18번, 원문 D40, db_ref 'D40 결합 2') 검증
# 원문 풀이 · 교점 2개 보조정리 · 정답 유일(네 경우 전수) · 선지 등차 · 오답 경로 · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys, random
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, b, c, a, k = sp.symbols('x b c alpha k', real=True)
SRC = open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read()
ns = {}; exec(SRC, ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert list(ns['ITEMS']) == [18] and it['cand'] == 'A18' and it['key'] == 'D40'
assert it['db_ref'] == 'D40 결합 2' and it['level'] == '최상' and it['bunseok'] is False
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'core' not in it and len(it['wrongs']) >= 2
full = it['body'] + ' '.join(v for _, v in (it.get('cond') or []))
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '중근', r'\sum', '넓이', '최댓값', '최솟값',
           '보기', 'cases', '|', r'\int', '주기', '접', '실근', '교점', '증가', '감소', '부등식', '속도', '(x-', '(x+', '평행'):
    assert w_ not in full, w_
assert len(re.findall('만나', full)) == 1                     # 소재 '교점 개수'는 이 문항 하나(회차 14 · 18)
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('극댓값은?') and not it.get('cond')
assert '원점 \\(\\mathrm{O}\\)를 지나' in full and '서로 다르고' in full and '각각 \\(2\\)' in full and r'x=\alpha' in full
# 직선 식 y=-5x에 문자 없음, α는 극대 위치 하나
assert re.findall(r'y=([^\\]*?)\\\)', full) and all(not (set(re.findall('[a-z]', e)) - {'f', 'x'}) for e in re.findall(r'y=([^\\]*?)\\\)', full))
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'alpha|=-2|x\^3|중근|갈래|접|(?<![\d-])8(?!\d)', head) and '풀이' in head
assert '수정 0/2 (원문 교체 1판)' in it['note']
print('형식 · 메타 OK')

def npts(poly):
    """서로 다른 실근(교점)의 개수"""
    P = sp.Poly(sp.expand(poly), x)
    return len({r for r in P.real_roots()}) if all(q.is_rational for q in P.all_coeffs()) else \
        len({sp.nsimplify(round(complex(r).real, 9)) for r in sp.Poly(P, x).nroots(n=30) if abs(sp.im(r)) < 1e-12})

# ---------- 원문 D40 ----------
p = sp.symbols('p', real=True)
orig = []
for fo in (x*(x - p)**2 + 9*x, x**2*(x - p) + 9*x):
    for pv in sp.solve(sp.diff(fo, x).subs(x, 3), p):
        fo2 = sp.expand(fo.subs(p, pv))
        if pv != 0 and sp.diff(fo2, x, 2).subs(x, 3) < 0 and npts(fo2 - 9*x) == 2:
            orig.append(fo2)
assert orig == [x**3 - 12*x**2 + 45*x] and orig[0].subs(x, 5) == 50 and F.I['D40'][2] == '50'
print('원문 D40: f=x^3-12x^2+45x, 극솟값 50 OK')

# ---------- 보조정리: f=x^3+bx^2+cx, 직선 y=tx와 교점 2개 ⇔ b≠0 이고 (t=c 또는 t=c-b^2/4) ----------
random.seed(7)
for _ in range(400):
    bv, cv = sp.Rational(random.randint(-12, 12), random.choice([1, 2])), sp.Rational(random.randint(-20, 20), random.choice([1, 2, 4]))
    for tv in {cv, cv - bv**2/4, cv + 1, cv - bv**2/4 - 1, cv - bv**2/8}:
        lhs = npts(x**3 + bv*x**2 + cv*x - tv*x) == 2
        rhs = bv != 0 and (tv == cv or tv == cv - bv**2/4)
        assert lhs == rhs, (bv, cv, tv)
print('보조정리(원점을 지나는 직선과 교점 2개 ⇔ 원점에서 접함 또는 0이 아닌 중근) OK')

# ---------- 전수: f'(α)=0 → c=-3α^2-2bα, (가) · (다)의 갈래 2×2 ----------
cc = -3*a**2 - 2*b*a
fx = x**3 + b*x**2 + cc*x
kOA = sp.expand(fx.subs(x, a)/a)                       # 직선 OA의 기울기 (α≠0)
two = {'원점': lambda t: sp.Eq(t, cc), '중근': lambda t: sp.Eq(t, cc - b**2/4)}
rows = []
for g in two:
    for o in two:
        for d in sp.solve([two[g](-5), two[o](kOA)], [b, a], dict=True):
            bv, av = d[b], d[a]
            if not (bv.is_real and av.is_real): continue
            rows.append((g, o, bv, av))
def judge(bv, av):
    if av == 0: return 'A=O'
    if bv == 0: return 'b=0'
    f_ = sp.expand(fx.subs({b: bv, a: av}))
    if not sp.diff(f_, x, 2).subs(x, av) < 0: return '극대 아님'
    if sp.simplify(kOA.subs({b: bv, a: av}) + 5) == 0: return '같은 직선'
    assert npts(f_ + 5*x) == 2 and npts(f_ - kOA.subs({b: bv, a: av})*x) == 2
    return 'OK'
J = [(g, o, bv, av, judge(bv, av)) for g, o, bv, av in rows]
for r_ in J: print('   후보', r_)
assert {(g, o) for g, o, *_ in J} == {('원점', '원점'), ('중근', '원점')}     # OA가 A에서 접하는 두 경우는 해 없음
ok = [(bv, av) for g, o, bv, av, jj in J if jj == 'OK']
assert ok == [(2, -2)], ok
assert {jj for *_, jj in J} == {'OK', '극대 아님', '같은 직선', 'A=O'}
# OA가 A에서 접하면(기울기 0) f=x(x-α)^2 → (가) 불가능
fA = x*(x - a)**2
assert sp.expand(sp.diff(fA, x).subs(x, a)) == 0
assert sp.factor(sp.expand(fA + 5*x)) == sp.factor(x*((x - a)**2 + 5))
print('전수: (가) · (다) 갈래 2×2 → α=-2 하나 OK')

# ---------- 정답 ----------
f0 = sp.expand(fx.subs({b: 2, a: -2}))
assert f0 == x**3 + 2*x**2 - 4*x
assert sp.factor(sp.diff(f0, x)) == (x + 2)*(3*x - 2)
assert sp.factor(f0 + 5*x) == x*(x + 1)**2 and kOA.subs({b: 2, a: -2}) == -4 and sp.factor(f0 + 4*x) == x**2*(x + 2)
ANS = f0.subs(x, -2)
assert ANS == 8
ch = [sp.Integer(int(c_)) for c_ in it['choices']]
assert ch[it['ans'] - 1] == ANS and it['ans'] == 2
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == -8
print('정답 극댓값 f(-2) = 8 (②) 유일 OK')

# ---------- 오답 경로 ----------
W = {}
W['0'] = sp.Integer(0)                                         # OA가 A에서 접함 → 기울기 0 → A가 x축 위 → 극댓값 0
assert fA.subs(x, a) == 0
bz = [d for d in sp.solve([two['중근'](-5), sp.Eq(a, 0)], [b, a], dict=True)]
fz = [sp.expand(fx.subs(d)) for d in bz if sp.diff(fx.subs(d), x, 2).subs(x, 0) < 0]
assert len(fz) == 1 and fz[0].subs(x, 0) == 0                 # α=0(A=O)을 버리지 않아도 0
f2 = sp.expand(fx.subs({b: -2, a: 2}))                         # α=2: 극대 판정 생략
assert f2 == x**3 - 2*x**2 - 4*x and sp.diff(f2, x, 2).subs(x, 2) > 0
W['-8'] = f2.subs(x, 2)
assert W['-8'] == -8
for w_ in it['wrongs']:
    assert w_ in it['choices'] and sp.Integer(int(w_)) == W[w_]
same = [(bv, av) for g, o, bv, av, jj in J if jj == '같은 직선']
assert same == [(sp.sqrt(5), -sp.sqrt(5))] and sp.simplify(fx.subs({b: same[0][0], a: same[0][1]}).subs(x, same[0][1]) - 5*sp.sqrt(5)) == 0
assert not any(sp.simplify(5*sp.sqrt(5) - c_) == 0 for c_ in ch)
print('오답 경로 OK: 0(A에서 접하는 갈래 · α=0) · -8(α=2, 극소) · [기록] 같은 직선 5√5는 선지 밖')

# ---------- 후보표 (조건마다 따로) ----------
# (나)+(다)만: α<0인 두 갈래 함수족
famT = x**3 - a*x**2 - a**2*x
for av in (-1, -3, sp.Rational(-5, 2)):
    for f_ in (famT.subs(a, av), fA.subs(a, av)):
        f_ = sp.expand(f_); kk = f_.subs(x, av)/av
        assert sp.diff(f_, x).subs(x, av) == 0 and sp.diff(f_, x, 2).subs(x, av) < 0 and npts(f_ - kk*x) == 2
print('후보표: (나)+(다)만 → f=x^3-αx^2-α^2x 또는 x(x-α)^2 (α<0) 무수히 많음, 극댓값 -α^3 또는 0')
# (가)+(나)만: 극대점이 있는 함수 무수히 많음
for f_ in (x*(x - 3)**2 - 5*x, x*(x + 4)**2 - 5*x, x**2*(x - 3) - 5*x):
    f_ = sp.expand(f_); cr = sorted(sp.solve(sp.diff(f_, x), x), key=float)
    assert len(cr) == 2 and npts(f_ + 5*x) == 2
print('        (가)+(나)만 → 극대점을 갖는 f 무수히 많음')
print('        (가)+(나)+(다) 교점 2만 → α=-2(8), α=-√5(같은 직선, 5√5) · 모두 → α=-2')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: (나)+(다) 갈래의 α<0 첫 정수 α=-1 → 극댓값 1 (선지 밖)
assert famT.subs(a, -1).subs(x, -1) == 1 and 1 not in ch
# ② 범위 논법: (나)+(다)만으로 극댓값 ≥ 0 → 선지 16, 8, 0 셋이 남음
assert len([c_ for c_ in ch if c_ >= 0]) == 3
# ③ 구간 끝 일치: 답 8 · 극대점 -2는 본문 수에 없음, y=-5x의 접점 -1에서의 값 5도 선지 밖
nums = set(re.findall(r'-?\d+', re.sub(r'<[^>]+>', '', full)))
assert '8' not in nums and '-2' not in nums and f0.subs(x, -1) == 5 and 5 not in ch
# ④ 선지 소거: 탈락 갈래 값 0, -8이 선지에 (같은 직선 5√5는 무리수 [기록])
assert all(sp.Integer(int(w_)) in ch for w_ in ('0', '-8'))
# ⑤ 선지 역대입: 극댓값 V=-α^3은 '원점에서 접함' 갈래 식을 세운 뒤에야 나옴, 선지 16은 α 무리수
assert sp.expand(famT.subs(x, a)) == -a**3 and not sp.Integer(-16).is_zero and sp.root(16, 3).is_rational is False
# ⑥ 첫 갈래: A에서 접함(원문 습관) → 0, 양수 근 α=2 → -8
assert W['0'] != ANS and W['-8'] != ANS
print('우회로 여섯 OK')

# ---------- 조건 빼 보기 ----------
print("ABLATION 18 (가): 필요(α<0마다 해, 예 α=-1 → 1, α=-3 → 27)")
# (나) 극대 → 극소
mins = []
for g in two:
    for o in two:
        for d in sp.solve([two[g](-5), two[o](kOA)], [b, a], dict=True):
            bv, av = d[b], d[a]
            if bv.is_real and av.is_real and av != 0 and bv != 0:
                f_ = sp.expand(fx.subs({b: bv, a: av}))
                if sp.diff(f_, x, 2).subs(x, av) > 0 and sp.simplify(kOA.subs({b: bv, a: av}) + 5) != 0:
                    mins.append(f_)
assert mins == [x**3 - 2*x**2 - 4*x]
print("ABLATION 18 (나) '극대'→'극소': 답 달라짐(f=x^3-2x^2-4x) · '극값'이면 함수 둘")
# (나) f(0)=0 빼기: f+5x=(x-u)^2(x-w), f-kx=(x-v)^2(x-z), f'(α)=0, k=f(α)/α → 한 매개변수 해
u, w, v, z = sp.symbols('u w v z')
bb = -(2*u + w); c2 = u**2 + 2*u*w - 5; d2 = -u**2*w
g_ = x**3 + bb*x**2 + c2*x + d2
EQ = [-(2*v + z) - bb, v**2 + 2*v*z - (c2 - k), -v**2*z - d2, sp.diff(g_, x).subs(x, a), g_.subs(x, a) - k*a]
s = sp.nsolve([e.subs(u, sp.Rational(-13, 10)) for e in EQ], [w, v, z, a, k], (-0.06, -0.2, -2.24, -2.24, -4.14), tol=1e-20, prec=40)
W_, V_, Z_, A_, K_ = [float(q) for q in s]
G = g_.subs({u: sp.Rational(-13, 10), w: s[0]})
assert abs(float(G.subs(x, 0))) > 0.05 and float(sp.diff(G, x, 2).subs(x, s[3])) < 0 and abs(V_ - Z_) > 0.1 and abs(-1.3 - W_) > 0.1
assert abs(K_ + 5) > 0.5 and abs(float(G.subs(x, s[3])) - 8) > 1
print(f"ABLATION 18 (나) 'f(0)=0': 필요(해가 이어진 무리, 예 극댓값 {float(G.subs(x, s[3])):.4f})")
print("ABLATION 18 (다) '직선 y=-5x와 다르고': 필요(α=-√5 추가, 극댓값 5√5)")
print("ABLATION 18 (다) 교점 개수: 필요((가)+(나)만이면 해 무수히 많음)")

# ---------- sol 대조 ----------
for s_ in (r'x(x-\alpha)^2', r'x^2(x-\alpha)', r'k=-\alpha^2', r'(3x+\alpha)(x-\alpha)', r'\alpha^2=4', r'\alpha=-2',
           r'f(x)=x^3+2x^2-4x', r'x(x+1)^2', '=8'):
    assert s_ in it['sol'], s_
assert ANS != 50
print('sol 대조 OK')
print('ALL OK')
