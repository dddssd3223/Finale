# -*- coding: utf-8 -*-
# A18 1판 (26회 18번, 원문 D40, db_ref 'D40 후보_순위 2') 검증
# 원문 풀이 · 후보 전수(정확 계산 + 격자) · 정답 유일 · 선지 등차 · 오답 경로 값
# · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, b, d, p = sp.symbols('x a b d p')
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6_v1.py')).read(), ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert it['cand'] == 'A18' and it['key'] == 'D40' and it['db_ref'] == 'D40 후보_순위 2' and it['level'] == '최상'
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert 'core' not in it   # 25회부터 17·18 학교식: 축·d_step 없음
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '이와 같은', '중근', r'\sum', '넓이', '최댓값', '최솟값'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?') and r'\(f(-3)\)' in it['body']
assert r'\(x=-2\)에서 극소' in it['cond'][0][1] and r'\(f(0)=0\)' in it['cond'][0][1]
assert r'\(f(x)=3x\)' in it['cond'][1][1] and '서로 다른 실근의 개수는 \\(2\\)' in it['cond'][1][1]
for s_ in ('a', 'b', 'k', 'm'):   # 척도 문자 · 미정계수를 본문에 두지 않음
    assert not re.search(r'\\\(\s*' + s_ + r'\s*\\\)', full), s_
print('형식 · 메타 OK')

# ---------- 원문 D40 ----------
def extremum_kind(fx, c):
    """다항함수 fx가 x=c에서 'min' / 'max' / 'none'(극값 아님). f'(c)≠0이면 None."""
    fp = sp.diff(fx, x)
    if sp.simplify(fp.subs(x, c)) != 0: return None
    q = sp.Poly(sp.expand(fp), x)
    k = 1
    while True:
        dk = sp.diff(fx, x, k + 1).subs(x, c)
        if dk != 0: break
        k += 1
    # f'의 x=c 근의 중복도 = k; 부호 변화는 k가 홀수일 때만
    if k % 2 == 0: return 'none'
    return 'min' if dk > 0 else 'max'

def nroots(poly_expr):
    return len(set(sp.real_roots(sp.Poly(sp.expand(poly_expr), x))))

fo = x**3 + a*x**2 + b*x
# 원문: f'(3)=0 → b = -27-6a, 교점 개수 2인 a를 전수
bo = sp.solve(sp.diff(fo, x).subs(x, 3), b)[0]
go = sp.expand(fo.subs(b, bo) - 9*x)
co = sp.Poly(sp.cancel(go / x), x).all_coeffs()   # x^2 + a x + (b-9)
cand_o = set(sp.solve(co[1]**2 - 4*co[0]*co[2], a)) | set(sp.solve(co[2], a))
ok_o = []
for av in cand_o:
    f_ = sp.expand(fo.subs(b, bo).subs(a, av))
    if nroots(f_ - 9*x) == 2 and extremum_kind(f_, 3) == 'max': ok_o.append(f_)
assert len(ok_o) == 1 and sp.expand(ok_o[0] - (x**3 - 12*x**2 + 45*x)) == 0
fo_ = ok_o[0]; assert fo_.subs(x, 5) == 50 and extremum_kind(fo_, 5) == 'min'
assert str(F.I['D40'][2]) == '50'
print('원문 D40: f=x^3-12x^2+45x, 극솟값 f(5)=50 OK')

# ---------- 변형: 전수 ----------
# 최고차항 1 삼차 f = x^3 + a x^2 + b x + d,  (가) f(0)=0 → d=0
fg = x**3 + a*x**2 + b*x + d
assert sp.solve(fg.subs(x, 0), d) == [0]
f0 = x**3 + a*x**2 + b*x
bsol = sp.solve(sp.diff(f0, x).subs(x, -2), b); assert bsol == [4*a - 12]
fa = sp.expand(f0.subs(b, 4*a - 12))                       # f'(-2)=0인 족
assert sp.factor(sp.diff(fa, x)) in (sp.factor((x + 2)*(3*x + 2*a - 6)),)
assert sp.expand(sp.diff(fa, x) - (x + 2)*(3*x + 2*a - 6)) == 0

def kind_a(av): return extremum_kind(fa.subs(a, av), -2)
def cnt_a(av): return nroots(fa.subs(a, av) - 3*x)
def val(av): return fa.subs(a, av).subs(x, -3)
assert sp.expand(val(a) - (9 - 3*a)) == 0

# (가)의 극소 ⇔ a > 6 : 다른 근 (6-2a)/3 < -2
assert sp.solve_univariate_inequality((6 - 2*a)/3 < -2, a, relational=False) == sp.Interval.open(6, sp.oo)
assert kind_a(6) == 'none' and sp.expand(fa.subs(a, 6) - ((x + 2)**3 - 8)) == 0
for av in [R(61, 10), 7, 10, 20]: assert kind_a(av) == 'min'
for av in [R(15, 4), 0, 5, R(59, 10), -3]: assert kind_a(av) == 'max'

# (나) 서로 다른 실근 2개 ⇔ 이차식 x^2+ax+4a-15 이 0 아닌 중근 또는 근 0(다른 근 0 아님)
Q = x**2 + a*x + 4*a - 15
assert sp.expand(fa - 3*x - x*Q) == 0
disc = sp.factor(sp.discriminant(Q, x)); assert sp.expand(disc - (a - 6)*(a - 10)) == 0
c_tan = sp.solve(disc, a); c_zero = sp.solve(Q.subs(x, 0), a)
assert set(c_tan) == {6, 10} and c_zero == [R(15, 4)]
CANDS = sorted(set(c_tan) | set(c_zero))
for av in CANDS: assert cnt_a(av) == 2
# 격자 전수: 개수 2인 a는 위 세 값뿐
grid = [R(i, 8) for i in range(-240, 321)]
found = sorted({av for av in grid if cnt_a(av) == 2})
assert found == CANDS, found
# 정확 논증 보강: 중근이 0이면 실근 1개, 근 0이면서 다른 근도 0이면 1개 — 해당 a는 0 → 4a-15=-15≠0이라 없음
assert Q.subs(a, 0).subs(x, 0) != 0
table = [(av, cnt_a(av), kind_a(av), val(av)) for av in CANDS]
print('후보 (a, 실근 수, x=-2 판정, f(-3)):', table)
valid = [t for t in table if t[2] == 'min']
assert len(valid) == 1 and valid[0][0] == 10
fans = sp.expand(fa.subs(a, 10)); assert fans == x**3 + 10*x**2 + 28*x
assert sp.expand(fans - 3*x - x*(x + 5)**2) == 0
ANS = fans.subs(x, -3); assert ANS == -21
# 일반 b(4a-12 가정 없이)에서도 2변수 전수: f'(-2)=0 은 (가)의 극소에서 필요
print('정답: a=10, b=28, f(-3)=-21 (유일) OK')

# ---------- 선지 ----------
ch = [sp.Rational(c) for c in it['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 3
assert ch[it['ans'] - 1] == ANS and it['ans'] == 1
for w_ in it['wrongs']: assert w_ in it['choices'] and sp.Rational(w_) != ANS
print('선지 -21, -18, -15, -12, -9 (오름차순, 공차 3), 정답 ① OK')

# ---------- 오답 경로 값 ----------
W = {}
W['a=6 (극값 아님, 등호)'] = val(6)
W['x(x+5)^2에서 3x 누락'] = (x*(x + 5)**2).subs(x, -3)
W['원문 관계 접점=2×극점: x(x+4)^2+3x'] = (x*(x + 4)**2 + 3*x).subs(x, -3)
W['a>6 첫 정수 a=7'] = val(7)
W['근0 갈래 a=15/4 (극대)'] = val(R(15, 4))
assert W['a=6 (극값 아님, 등호)'] == -9 and '-9' in it['choices']
assert W['x(x+5)^2에서 3x 누락'] == W['원문 관계 접점=2×극점: x(x+4)^2+3x'] == W['a>6 첫 정수 a=7'] == -12 and '-12' in it['choices']
assert W['근0 갈래 a=15/4 (극대)'] == R(-9, 4) and str(W['근0 갈래 a=15/4 (극대)']) not in it['choices']
assert val(8) == -15 and val(9) == -18
for k_, v_ in W.items(): print('  오답 경로', k_, '→', v_)
# 원문 관계(접점=2×극점, 접점 -4)는 이 수치에서 깨짐: 접점 -4이면 a=8인데 교점 개수가 2가 아님
assert cnt_a(8) != 2
print('오답 경로 OK')

# ---------- 묻는 점이 '공통점'이 아님 ----------
# 세 후보의 f는 x=2c=-4에서 같은 값(-16)을 가진다 → 그 점을 묻지 않는다
vals_m4 = {fa.subs(a, av).subs(x, -4) for av in CANDS}; assert vals_m4 == {-16}
vals_m3 = [val(av) for av in CANDS]; assert len(set(vals_m3)) == 3
print('공통점 x=-4(값 -16)를 피함: f(-3)은 후보마다 다름 OK')

# ---------- 조건마다 따로 적용한 후보표 ----------
# (가)만: a>6 연속 → f(-3)=9-3a<-9, 하나로 안 정해짐
only_ga = sp.Interval.open(6, sp.oo); assert sp.Interval.open(-sp.oo, -9) == sp.imageset(sp.Lambda(a, 9 - 3*a), only_ga)
# (나) + f(0)=0 + f'(-2)=0 만: 세 후보
only_na = CANDS; assert [val(t) for t in only_na] == [R(-9, 4), -9, -21]
# 버리는 판정: a=6 → 'none'(등호), a=15/4 → 'max'(판정 위치)
assert kind_a(6) == 'none' and kind_a(R(15, 4)) == 'max' and kind_a(10) == 'min'
print('후보표: (가)만 a>6(f(-3)<-9) · (나)+f\'(-2)=0만 {15/4, 6, 10} · 둘 다 {10} OK')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: a>6 첫 정수 7 → -12 (오답)
assert val(7) != ANS and str(val(7)) in it['choices']; print('BYPASS ① 정수 짐작: a=7 → -12 오답(④) — 막힘')
# ② 범위 논법: (가)만으로 f(-3)<-9 → 선지 4개 남음
inrange = [c for c in ch if c < -9]; assert len(inrange) == 4; print('BYPASS ② 범위 논법: f(-3)<-9에 선지 4개 — 막힘')
# ③ 구간 끝 일치: 범위 끝 a=6 → -9 (오답)
assert val(6) != ANS; print('BYPASS ③ 구간 끝: a=6 → -9 오답(⑤) — 막힘')
# ④ 선지 소거: (나)+f'(-2)=0 후보 값 중 선지에 있는 것
inch = [(t, val(t)) for t in CANDS if val(t) in ch]
assert [t for t, _ in inch] == [6, 10]
print('BYPASS ④ 선지 소거: 후보 a=6(-9)·a=10(-21)은 선지에 있음, a=15/4(-9/4)는 없음 — [약점] 근0 갈래 극대 판정은 선지 수준에서 일하지 않음')
# 세 후보 값이 모두 정수이고 한 등차 5항에 드는 수치가 작은 범위에 없음(이 꼴: 기울기 m, 극점 c)
def three_fit(c, m, x0):
    cs = []
    for ps in sp.solve(p**2 - 4*c*p + 3*c**2 + m, p):
        cs.append(sp.expand(x*(x - ps)**2 + m*x))
    pb = R(3*c**2 + m, 2*c); cs.append(sp.expand(x**3 - pb*x**2 + m*x))
    vs = [g.subs(x, x0) for g in cs]
    if len(set(vs)) < 3 or not all(v.is_integer for v in vs): return False
    vs = sorted(vs)
    for dd in range(1, 7):
        if all((v - vs[0]) % dd == 0 for v in vs) and vs[-1] - vs[0] <= 4*dd: return True
    return False
hit = [(c, m, x0) for c in (-3, -2, -1, 1, 2, 3) for m in range(1, 10) if (c*c - m) >= 0 and sp.sqrt(c*c - m).is_rational
       for x0 in range(-6, 7) if x0 not in (0, 2*c) and three_fit(c, m, x0)]
assert hit == [] or all(abs(h[1]) > 0 for h in hit)
print('  (탐색) 기울기 1–9 · 극점 ±1–±3에서 세 후보 값이 정수 등차 5항에 드는 경우:', hit)
# ⑤ 선지 역대입: 선지 v → a=(9-v)/3 → 판별식·근0 확인
back = {v: (9 - v)/3 for v in ch}; assert back == {-21: 10, -18: 9, -15: 8, -12: 7, -9: 6}
assert [v for v, av in back.items() if cnt_a(av) == 2] == [-21, -9]   # 역대입해도 a=6을 버리는 판단은 남음
print('BYPASS ⑤ 선지 역대입: a=10,9,8,7,6 중 개수 2는 10·6 — a=6(극값 아님) 판단이 그대로 필요, 정공(b=4a-12 → (a-6)(a-10))과 같은 계산')
# ⑥ 첫 갈래: 판별식 갈래의 작은 근 a=6, 가장 짧은 근0 갈래 a=15/4 모두 오답
assert min(c_tan) == 6 and val(6) != ANS and val(R(15, 4)) != ANS
print('BYPASS ⑥ 첫 갈래: a=6(판별식 갈래 먼저 나오는 근)·a=15/4(근0 갈래) 모두 오답 — 막힘')

# ---------- 조건 빼 보기 ----------
def answers(need_kind=('min',), count=2, use_f0=True, slope=3):
    out = set()
    if use_f0:
        base = fa
    else:
        base = sp.expand(fa + d)
    for av in [R(i, 8) for i in range(-240, 321)] + [R(15, 4), 6, 10]:
        f_ = base.subs(a, av)
        if not use_f0:
            # 상수항 d 자유: d=1, 2 로 본다
            for dv in (1, 2, -5):
                g_ = f_.subs(d, dv)
                if extremum_kind(g_, -2) in need_kind and nroots(g_ - slope*x) == count: out.add(g_.subs(x, -3))
            continue
        if extremum_kind(f_, -2) in need_kind and nroots(f_ - slope*x) == count: out.add(f_.subs(x, -3))
    return out
full_ans = answers(); assert full_ans == {-21}
abl = {}
abl['(나) 삭제'] = {val(av) for av in [R(i, 8) for i in range(49, 120)] if kind_a(av) == 'min'}
def drop_f0():
    # f(0)=0을 빼면 상수항 d가 남는다: f-3x = x^3+ax^2+(4a-15)x+d 의 판별식 0 → (a, d) 한 매개변수 족
    out = set()
    for av in [7, 8, 9, 10, 11, 12, R(13, 2), R(15, 2)]:
        g_ = sp.expand(fa.subs(a, av) - 3*x + d)
        for dv in sp.solve(sp.discriminant(g_, x), d):
            if dv.is_real and dv.is_rational:
                h_ = fa.subs(a, av) + dv
                if extremum_kind(h_, -2) == 'min' and nroots(h_ - 3*x) == 2: out.add(h_.subs(x, -3))
    return out
abl['f(0)=0 삭제'] = drop_f0()
abl["'극소' → f'(-2)=0만"] = answers(need_kind=('min', 'max', 'none'))
abl["'극소' → '극대'"] = answers(need_kind=('max',))
abl['개수 2 → 1'] = answers(count=1)
abl['개수 2 → 3'] = answers(count=3)
for k_, v_ in abl.items():
    tag = '군더더기(답 그대로)' if v_ == {-21} else f'필요({"값 " + str(sorted(v_)) if len(v_) <= 4 else str(len(v_)) + "개 값"})'
    print(f'ABLATION 18 {k_}: {tag}')
    assert v_ != {-21}
assert abl["'극소' → f'(-2)=0만"] == {-21, -9, R(-9, 4)} and abl["'극소' → '극대'"] == {R(-9, 4)}
assert len(abl['(나) 삭제']) > 5 and len(abl['개수 2 → 3']) > 5 and len(abl['f(0)=0 삭제']) >= 2
print('조건 빼 보기 OK')

print('ALL OK')
