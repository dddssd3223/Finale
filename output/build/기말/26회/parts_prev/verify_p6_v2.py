# -*- coding: utf-8 -*-
# A18 2판 (26회 18번, 원문 D40, db_ref 'D40 후보_순위 2') 검증
# 원문 풀이 · 후보 전수(정확 계산 + 격자) · 정답 유일 · 선지 등차 · 오답 경로 값
# · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, b, d, p = sp.symbols('x a b d p')
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6_v2.py'), encoding='utf-8').read(), ns)
it = ns['ITEMS'][18]
SRC = open(os.path.join(HERE, 'p6_v2.py'), encoding='utf-8').read()

# ---------- 형식 · 메타 ----------
assert it['cand'] == 'A18' and it['key'] == 'D40' and it['db_ref'] == 'D40 후보_순위 2' and it['level'] == '최상'
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert 'core' not in it
assert [c[0] for c in it['cond']] == ['가', '나', '다'] and len(it['wrongs']) >= 2
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '이와 같은', '중근', r'\sum', '넓이', '최댓값', '최솟값', '증가', '감소', '보기'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('극솟값은?')
assert r'\(x=1\)에서 극소' in it['cond'][0][1] and r'\(f(0)=0\)' in it['cond'][0][1]
assert r'\(f(x)=-35x\)' in it['cond'][1][1] and '서로 다른 실근의 개수는 \\(2\\)' in it['cond'][1][1]
assert '가장 작은 실근은 \\(-12\\)보다 크다' in it['cond'][2][1]
for s_ in ('a', 'b', 'k', 'm', 'p', 'q'):   # 척도 문자 · 미정계수를 본문에 두지 않음
    assert not re.search(r'\\\(\s*' + s_ + r'\s*\\\)', full), s_
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'a\s*=|-10|-16|극대|갈래 \(', head) and '풀이' in head
print('형식 · 메타 OK')

# ---------- 판정 도구 ----------
def extremum_kind(fx, c):
    """다항함수 fx가 x=c에서 'min' / 'max' / 'none'(극값 아님). f'(c)≠0이면 None."""
    fp = sp.diff(fx, x)
    if sp.simplify(fp.subs(x, c)) != 0: return None
    k = 1
    while True:
        dk = sp.diff(fx, x, k + 1).subs(x, c)
        if dk != 0: break
        k += 1
    if k % 2 == 0: return 'none'
    return 'min' if dk > 0 else 'max'

def rroots(e):
    return sorted(set(sp.real_roots(sp.Poly(sp.expand(e), x))), key=float)

def nroots(e): return len(rroots(e))

# ---------- 원문 D40 ----------
fo = x**3 + a*x**2 + b*x
bo = sp.solve(sp.diff(fo, x).subs(x, 3), b)[0]
go = sp.expand(fo.subs(b, bo) - 9*x)
co = sp.Poly(sp.cancel(go / x), x).all_coeffs()
cand_o = set(sp.solve(co[1]**2 - 4*co[0]*co[2], a)) | set(sp.solve(co[2], a))
ok_o = [sp.expand(fo.subs(b, bo).subs(a, av)) for av in cand_o
        if nroots(fo.subs(b, bo).subs(a, av) - 9*x) == 2 and extremum_kind(fo.subs(b, bo).subs(a, av), 3) == 'max']
assert len(ok_o) == 1 and sp.expand(ok_o[0] - (x**3 - 12*x**2 + 45*x)) == 0
assert ok_o[0].subs(x, 5) == 50 and extremum_kind(ok_o[0], 5) == 'min' and str(F.I['D40'][2]) == '50'
print('원문 D40: f=x^3-12x^2+45x, 극솟값 f(5)=50 OK')

# ---------- 변형: 전수 ----------
fg = x**3 + a*x**2 + b*x + d
assert sp.solve(fg.subs(x, 0), d) == [0]
f0 = x**3 + a*x**2 + b*x
assert sp.solve(sp.diff(f0, x).subs(x, 1), b) == [-2*a - 3]
fa = sp.expand(f0.subs(b, -2*a - 3))
assert sp.expand(sp.diff(fa, x) - (x - 1)*(3*x + 2*a + 3)) == 0
M = -35; T = -12

def kind_a(av): return extremum_kind(fa.subs(a, av), 1)
def roots_a(av): return rroots(fa.subs(a, av) - M*x)
def cnt_a(av): return len(roots_a(av))
def small_ok(av): return min(roots_a(av)) > T
def minval(av):
    """f의 극솟값(극소가 하나일 때)"""
    f_ = fa.subs(a, av)
    mins = [r for r in sp.solve(sp.diff(f_, x), x) if r.is_real and extremum_kind(f_, r) == 'min']
    assert len(mins) == 1
    return f_.subs(x, mins[0])
assert sp.expand(fa.subs(x, 1) - (-2 - a)) == 0

# (가) 극소 ⇔ a > -3 : 다른 근 -(2a+3)/3 < 1
assert sp.solve_univariate_inequality(-(2*a + 3)/3 < 1, a, relational=False) == sp.Interval.open(-3, sp.oo)
assert kind_a(-3) == 'none'
for av in [R(-29, 10), 0, 8, 16, 40]: assert kind_a(av) == 'min'
for av in [-16, -8, -4, R(-31, 10)]: assert kind_a(av) == 'max'

# (나) 서로 다른 실근 2 ⇔ 이차식이 0 아닌 중근 또는 근 0
Q = x**2 + a*x + 32 - 2*a
assert sp.expand(fa - M*x - x*Q) == 0
disc = sp.factor(sp.discriminant(Q, x)); assert sp.expand(disc - (a + 16)*(a - 8)) == 0
c_tan = sorted(sp.solve(disc, a)); c_zero = sp.solve(Q.subs(x, 0), a)
assert c_tan == [-16, 8] and c_zero == [16]
CANDS = sorted(set(c_tan) | set(c_zero))
for av in CANDS: assert cnt_a(av) == 2
assert [sp.factor(fa.subs(a, av) - M*x) for av in CANDS] == [x*(x - 8)**2, x*(x + 4)**2, x**2*(x + 16)]
grid = [R(i, 4) for i in range(-120, 121)]
found = sorted({av for av in grid if cnt_a(av) == 2})
assert found == CANDS, found
table = [(av, cnt_a(av), kind_a(av), min(roots_a(av)), fa.subs(a, av).subs(x, 1)) for av in CANDS]
print('후보 (a, 실근 수, x=1 판정, 가장 작은 실근, f(1)):', table)
valid = [t[0] for t in table if t[2] == 'min' and t[3] > T]
assert valid == [8]
fans = sp.expand(fa.subs(a, 8)); assert fans == x**3 + 8*x**2 - 19*x
assert sp.factor(sp.diff(fans, x)) == (x - 1)*(3*x + 19)
ANS = minval(8); assert ANS == -10 and fans.subs(x, 1) == ANS
# 일반 (a, b) 격자 전수: f'(1)=0을 가정하지 않고 세 조건
hits = set()
for av in [R(i, 2) for i in range(-40, 41)]:
    for bv in [R(j, 2) for j in range(-60, 21)]:
        f_ = x**3 + av*x**2 + bv*x
        if extremum_kind(f_, 1) == 'min':
            rr = rroots(f_ - M*x)
            if len(rr) == 2 and min(rr) > T: hits.add((av, bv))
assert hits == {(8, -19)}, hits
print('정답: a=8, b=-19, 극솟값 f(1) (유일, 정확 + (a, b) 격자) OK')

# ---------- 선지 ----------
ch = [sp.Rational(c) for c in it['choices']]
assert len(set(ch)) == 5 and {ch[i + 1] - ch[i] for i in range(4)} == {8}
assert ch[it['ans'] - 1] == ANS and it['ans'] == 2
for w_ in it['wrongs']: assert w_ in it['choices'] and sp.Rational(w_) != ANS
bnums = {int(s) for s in re.findall(r'(?<![\d.])-?\d+', re.sub(r'\^\{?\d+\}?', ' ', full))}
assert ANS not in bnums and ANS != 50
assert not ({int(c) for c in ch} & {-35, -12})
print('선지 -18, -10, -2, 6, 14 (오름차순, 공차 8), 정답 ② (분담표 목표 ①과 다름) OK')

# ---------- 오답 경로 값 ----------
W = {}
W['근0 갈래 a=16 ((다) 미확인)'] = fa.subs(a, 16).subs(x, 1)
W['판별식 갈래 a=-16 (x=1 극대인데 f(1)을 극솟값으로)'] = fa.subs(a, -16).subs(x, 1)
W['(가)만 보고 가장 간단한 a=0 (x^3-3x)'] = minval(0)
W['자리 채움 a=-8'] = fa.subs(a, -8).subs(x, 1)
assert W['근0 갈래 a=16 ((다) 미확인)'] == -18 == minval(16)
assert W['판별식 갈래 a=-16 (x=1 극대인데 f(1)을 극솟값으로)'] == 14 and kind_a(-16) == 'max' and min(roots_a(-16)) > T
assert W['(가)만 보고 가장 간단한 a=0 (x^3-3x)'] == -2 and fa.subs(a, 0) == x**3 - 3*x and cnt_a(0) == 1
assert W['자리 채움 a=-8'] == 6 and cnt_a(-8) == 1 and kind_a(-8) == 'max'
assert [ch.index(v) + 1 for v in W.values()] == [1, 5, 3, 4]
# a=-16의 진짜 극솟값은 x=29/3에서(선지 밖)
assert minval(-16) not in ch
# 원문 관계(접점 = 2×극점 → x(x-2)^2): a=-4, f(1)=2 (선지 밖)
assert sp.solve(sp.expand(fa - M*x - x*(x - 2)**2).coeff(x, 2), a) == [-4] and fa.subs(a, -4).subs(x, 1) == 2 and 2 not in ch
for k_, v_ in W.items(): print('  오답 경로', k_, '→', v_)
print('오답 경로 OK')

# ---------- 세 후보가 한 등차 5항에 드는 수치 탐색(기록) ----------
# 일반 꼴: 극점 c, 직선 y=mx → 판별식 갈래 a^2+8ca+12c^2+4m=0, 근0 갈래 a=-(3c^2+m)/(2c)
c_, m_ = sp.symbols('c m')
fc = x**3 + a*x**2 + (-3*c_**2 - 2*a*c_)*x
Qc = sp.expand(sp.cancel((fc - m_*x)/x))
assert sp.expand(sp.discriminant(Qc, x) - (a**2 + 8*c_*a + 12*c_**2 + 4*m_)) == 0
hit = []
for cv in (1, 2, 3):
    for mv in range(-60, 30):
        t1 = sp.solve(a**2 + 8*cv*a + 12*cv**2 + 4*mv, a); t0 = R(-(3*cv**2 + mv), 2*cv)
        if len(t1) == 2 and all(t.is_rational for t in t1) and t0.is_integer and t0 not in t1:
            s = sorted(t1 + [t0]); g1, g2 = s[1] - s[0], s[2] - s[1]
            if g1 > 0 and g2 > 0 and max(g1, g2) == 3*min(g1, g2): hit.append((cv, mv))
assert (1, -35) in hit
print('  (탐색) 극점 1–3, 기울기 -60–29에서 세 후보 간격이 3:1(등차 5항에 듦)인 (c, m):', hit)

# ---------- 조건마다 따로 적용한 후보표 ----------
only_ga = sp.Interval.open(-3, sp.oo)
assert sp.imageset(sp.Lambda(a, -2 - a), only_ga) == sp.Interval.open(-sp.oo, 1)
ga_na = [t for t in CANDS if kind_a(t) == 'min']; assert ga_na == [8, 16]
na_da = [t for t in CANDS if small_ok(t)]; assert na_da == [-16, 8]
assert [t for t in CANDS if kind_a(t) == 'min' and small_ok(t)] == [8]
print("후보표: f'(1)=0+(나) {-16, 8, 16} · (가)만 a>-3 · (가)+(나) {8, 16} · (나)+(다) {-16, 8} · 셋 {8} OK")
print('  버리는 판단: a=-16 → (가) 극소 판정(극대), a=16 → (다) 실근 위치(-16) — 서로 다른 판단')

# ---------- 우회로 여섯 ----------
assert minval(0) != ANS and minval(0) in ch and (-2 - (-2)) not in ch
print('BYPASS ① 정수 짐작: 가장 간단한 a=0 → -2 오답(③), a>-3 첫 정수 a=-2 → 0 선지 밖 — 막힘')
inrange = [c for c in ch if c < 1]; assert inrange == [-18, -10, -2]
print('BYPASS ② 범위 논법: (가)만으로 극솟값<1에 선지 3개(-18은 근0 갈래) — 막힘; (다)는 a 범위로 바로 안 바뀜')
assert fa.subs(a, -3).subs(x, 1) == 1 and 1 not in ch and T not in [r for t in CANDS for r in roots_a(t)]
print('BYPASS ③ 구간 끝: a=-3(극값 없음) → 1 선지 밖, 경계 -12는 어느 후보의 실근도 아님 — 막힘')
assert all(fa.subs(a, t).subs(x, 1) in ch for t in CANDS)
print('BYPASS ④ 선지 소거: 세 후보 값 14, -10, -18 모두 선지 안 — 막힘')
back = {v: -2 - v for v in ch}; assert back == {-18: 16, -10: 8, -2: 0, 6: -8, 14: -16}
why = {v: ('나' if cnt_a(av) != 2 else '가' if kind_a(av) != 'min' else '다' if not small_ok(av) else 'OK') for v, av in back.items()}
assert why == {-18: '다', -10: 'OK', -2: '나', 6: '나', 14: '가'}
print('BYPASS ⑤ 선지 역대입: a=16,8,0,-8,-16 을 버리는 조건', why, '— 세 판단이 그대로 필요')
assert c_tan[0] == -16 and fa.subs(a, -16).subs(x, 1) != ANS and fa.subs(a, 16).subs(x, 1) != ANS
print('BYPASS ⑥ 첫 갈래: 판별식 갈래 먼저 나오는 a=-16, 근0 갈래 a=16 모두 오답 — 막힘')

# ---------- 조건 빼 보기 ----------
def answers(kinds=('min',), count=2, use_da=True, thr=T, lst=None):
    out = set()
    for av in (lst or ([R(i, 4) for i in range(-120, 121)] + CANDS)):
        f_ = fa.subs(a, av)
        if extremum_kind(f_, 1) not in kinds: continue
        rr = rroots(f_ - M*x)
        if len(rr) != count: continue
        if use_da and not min(rr) > thr: continue
        out.add(f_.subs(x, 1))
    return out
assert answers() == {ANS}
abl = {}
abl['(나) 삭제'] = answers(count=1) | answers(count=2) | answers(count=3)
abl['(다) 삭제'] = answers(use_da=False)
abl["'극소' → f'(1)=0만"] = answers(kinds=('min', 'max', 'none'))
def drop_f0():
    out = set()
    for av in [0, 2, 4, 8, 10, 16]:
        g_ = sp.expand(fa.subs(a, av) - M*x + d)
        for dv in sp.solve(sp.discriminant(g_, x), d):
            if dv.is_real and dv.is_rational:
                h_ = fa.subs(a, av) + dv
                rr = rroots(h_ - M*x)
                if extremum_kind(h_, 1) == 'min' and len(rr) == 2 and min(rr) > T: out.add(h_.subs(x, 1))
    return out
abl['f(0)=0 삭제'] = drop_f0()
abl['개수 2 → 3'] = answers(count=3)
for k_, v_ in abl.items():
    tag = '군더더기(답 그대로)' if v_ == {ANS} else f'필요({"값 " + str(sorted(v_)) if len(v_) <= 4 else str(len(v_)) + "개 값"})'
    print(f'ABLATION 18 {k_}: {tag}')
    assert v_ != {ANS}
assert abl['(다) 삭제'] == {-10, -18} and abl["'극소' → f'(1)=0만"] == {-10, 14}
assert len(abl['(나) 삭제']) > 5 and len(abl['f(0)=0 삭제']) >= 2
# (다) 경계: [-16, -4) 어디서든 같은 답
for thr in (-16, -15, -12, -8, R(-41, 10)): assert answers(thr=thr, lst=CANDS) == {ANS}
assert answers(thr=-4, lst=CANDS) == set() and answers(thr=-17, lst=CANDS) == {-10, -18}
print("(다)의 경계는 [-16, -4) 안에서 답 그대로 OK")
print('조건 빼 보기 OK')

# ---------- sol 대조 ----------
S = it['sol']
for tok in ('b=-2a-3', '(x-1)(3x+2a+3)', 'x^2+ax+32-2a', '(a+16)(a-8)', '(x-1)(3x-29)', 'x(x+4)^2', '32-2a=0', 'x^2(x+16)', '(x-1)(3x+35)', '-19x', '-10'):
    assert tok in S, tok
print('sol 대조 OK')

print('ALL OK')
