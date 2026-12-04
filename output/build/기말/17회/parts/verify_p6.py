# -*- coding: utf-8 -*-
# A18 3판 (17회 18번 후보, 원문 M63, db_ref 'M63 킬러 설계A') 검증
# 원문 풀이 · g∘g의 치역을 구간 계산으로 전수(a를 촘촘히 훑음) · 풀이의 경우 나누기 재현 · 정답 유일 · 선지 등차
# · 오답 경로 재현 · 조건 빼 보기 · 원문 원리 줄 시험 · 문장 길이 · 원문·N제 골격
import os, re, sys, html
from fractions import Fraction as Fr
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/template/db/parts')
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
sys.path.insert(0, os.path.join(HERE, '..', '..', '지침'))
import items_final as F
x, a, p, t = sp.symbols('x a p t', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M63' and it['ans'] == 5 and it['db_ref'] == 'M63 킬러 설계A'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['effect'] == '어려워짐' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}      # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == [''] and 'bogi' not in it and 'after' not in it
assert it['body'].rstrip().endswith('값은?')                            # 물음 뒤에 상자 하나
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for s_ in (r"상수 \(a\)", r"f(x)=x^3-9x^2+24x-9", r"-2x+9 & (x&lt;a)", r"f(x) & (x\ge a)", r"\(g(a)\)의 값은?",
           r"함수 \((g\circ g)(x)\)가 갖는 모든 값의 집합은 \(\{y\,|\,y&gt;g(a)\}\)이다."):
    assert s_ in full, s_
for w_ in ('오직', '이러한', '이와 같은', '최댓값', '최솟값', '<img', '<br', '<div', '가능한 모든', '값의 합', '의 합은', '개수', '실근', '넓이', '\\int', '치역', '정수', '자연수', '\\sum', '\\dfrac'):
    assert w_ not in full, w_
assert not any(ln.startswith((' ', '\t')) for ln in full.split('\n'))   # 들여쓴 줄 없음
assert full.count('\\[') == 1 and full.count('\\]') == 1                # 가운데 식은 조각함수 하나
for kk in ('sol', 'fast', 'wrong', 'note', 'var', 'body'):
    assert not re.search(r'\\\([^)]*?[<>]', it[kk]), kk
    assert '<' not in re.sub(r'<br>', '', it[kk]), kk                   # 맨 부등호 없음(<br>만 허용, body에는 <br>도 없음)
for kk in ('setting', 'principle', 'new'):
    assert '<' not in it['core'][kk] and '>' not in it['core'][kk], kk
for _, c in it['cond']:
    assert '<' not in c and '>' not in c
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS = {')[0].split('\n', 1)[1]
for bad in ('a=2', '=11', '극대인 점'):                                  # core·머리 주석에 정답·풀이 요지 없음
    assert bad not in it['core']['new'] and bad not in head, bad
CH = [sp.Integer(v) for v in it['choices']]

# ---------- 원문 M63 ----------
# x<1: (ax-9)/(x-1)=a+(a-9)/(x-1). 두 점에서만 만나는 t의 집합 {t=-1 또는 t≥3} → a=3(왼쪽 조각의 값의 범위 y>3), 극댓값 3, 극솟값 -1, f(1)=-1
kk_ = sp.symbols('kk_')
fo = (x - 2)**2*(x - kk_) + 3                                            # f(2)=3이 극댓값
ko = [v for v in sp.solve(sp.Eq(fo.subs(x, sp.Rational(2) + 2*(kk_ - 2)/3), -1), kk_) if v.is_real]
assert ko == [5]
fo = sp.expand(fo.subs(kk_, 5)); assert fo.subs(x, 1) == -1 and fo.subs(x, 4) == -1 and fo.subs(x, 2) == 3
left_o = lambda v: (3*v - 9)/(v - 1)
assert left_o(sp.Integer(-1)) == 6 and fo.subs(x, 6) == 19 and F.I['M63'][2] == '19'
def count_o(tv):                                                          # 원문 g와 y=t의 교점 수
    n = 0
    if tv > 3: n += 1                                                     # 왼쪽 조각: 3+6/(1-x), 값의 범위 y>3, 일대일
    n += len(set(r for r in sp.real_roots(sp.Poly(fo - tv, x)) if r >= 1))
    return n
assert [count_o(sp.Rational(v, 2)) for v in (-4, -2, -1, 0, 5, 6, 7, 10)] == [0, 2, 3, 3, 3, 2, 2, 2]
print('원문 M63: a=3, f(x)=(x-2)^2(x-5)+3, (g∘g)(-1)=g(6)=19 OK')

# ---------- 변형: 구간 계산으로 치역 전수 ----------
INF = float('inf')
CO = [Fr(1), Fr(-9), Fr(24), Fr(-9)]; AL, BE = Fr(2), Fr(4)              # f, 극대인 x, 극소인 x
fx = x**3 - 9*x**2 + 24*x - 9
assert sp.expand(sp.diff(fx, x) - 3*(x - 4)*(x - 2)) == 0
assert [fx.subs(x, v) for v in (1, 2, 3, 4, 5)] == [7, 11, 9, 7, 11]
def merge(iv):
    iv = [i for i in iv if i[0] < i[2] or (i[0] == i[2] and i[1] and i[3])]
    iv.sort(key=lambda i: (i[0], not i[1])); out = []
    for i in iv:
        if out:
            l = out[-1]
            if i[0] < l[2] or (i[0] == l[2] and (i[1] or l[3])):
                if i[2] > l[2] or (i[2] == l[2] and i[3] and not l[3]): out[-1] = (l[0], l[1], i[2], i[3])
                continue
        out.append(i)
    return out
def inter(i, j):
    lo = max(i[0], j[0]); hi = min(i[2], j[2])
    lc = (i[1] if i[0] == lo else True) and (j[1] if j[0] == lo else True)
    hc = (i[3] if i[2] == hi else True) and (j[3] if j[2] == hi else True)
    return (lo, lc, hi, hc) if (lo < hi or (lo == hi and lc and hc)) else None
class G:
    """g(x) = sl*x+k (x<a), f(x) (x≥a). 구간 (lo, lo닫힘, hi, hi닫힘)의 합집합의 상(像)을 정확히 계산한다."""
    def __init__(s, av, sl=Fr(-2), k=Fr(9), co=CO, al=AL, be=BE, closed_right=True):
        s.a, s.sl, s.k, s.co, s.al, s.be, s.cr = av, sl, k, co, al, be, closed_right
    def f(s, v):
        r = Fr(0)
        for c in s.co: r = r*v + c
        return r
    def L(s, v): return s.sl*v + s.k
    def g(s, v): return s.f(v) if (v >= s.a if s.cr else v > s.a) else s.L(v)
    def mono(s, fn, i, inc):
        lo, lc, hi, hc = i
        vlo = fn(lo) if lo != -INF else (-INF if inc else INF)
        vhi = fn(hi) if hi != INF else (INF if inc else -INF)
        return (vlo, lc, vhi, hc) if inc else (vhi, hc, vlo, lc)
    def img(s, ivs):
        out = []
        for i in ivs:
            j = inter(i, (-INF, False, s.a, not s.cr))
            if j: out.append(s.mono(s.L, j, s.sl > 0))
            for lo, hi, inc in ((-INF, s.al, True), (s.al, s.be, False), (s.be, INF, True)):
                j = inter(i, (s.a, s.cr, INF, False))
                if j: j = inter(j, (lo, lo != -INF, hi, hi != INF))
                if j: out.append(s.mono(s.f, j, inc))
        return merge(out)
    def R1(s): return s.img([(-INF, False, INF, False)])
    def R2(s): return s.img(s.R1())
def is_open_ray_at(r, v): return len(r) == 1 and r[0][0] == v and (not r[0][1]) and r[0][2] == INF
def is_closed_ray_at(r, v): return len(r) == 1 and r[0][0] == v and r[0][1] and r[0][2] == INF
# 구간 계산기 자체 점검: 표본점에서 g(g(x))의 값이 계산한 치역 안에 있고, 치역의 아래 끝 가까이 값이 실제로 나옴
import random
random.seed(18)
for av in (Fr(-3), Fr(1), Fr(2), Fr(5, 2), Fr(3), Fr(4), Fr(6)):
    gg = G(av); r2 = gg.R2(); vals = []
    for _ in range(4000):
        xv = Fr(random.randint(-4000, 4000), 250); v = gg.g(gg.g(xv)); vals.append(v)
        assert any((i[0] < v or (i[0] == v and i[1])) and (v < i[2] or (v == i[2] and i[3])) for i in r2), (av, xv, v, r2)
    if av > 0: assert min(vals) - r2[0][0] < 2, (av, min(vals), r2)   # a=-3은 기울기가 커서 포함 관계만 본다
GRID = [Fr(n, 120) for n in range(-10*120, 14*120 + 1)]                  # a = -10, …, 14를 1/120 간격으로
okA = [av for av in GRID if is_open_ray_at(G(av).R2(), G(av).f(av))]
assert okA == [Fr(2)], okA
g0 = G(Fr(2)); assert g0.R1() == [(5, False, INF, False)] and g0.R2() == [(11, False, INF, False)] and g0.f(Fr(2)) == 11
ans = sp.Integer(11)
assert CH[it['ans'] - 1] == ans
print('변형: a를 -10…14에서 1/120 간격으로 훑어 (g∘g)의 치역이 {y|y>g(a)}인 a는 2뿐. g의 치역 y>5, g∘g의 치역 y>11, g(2)=11 OK')

# ---------- 풀이의 경우 나누기 재현 ----------
# 치역의 끝이 열려 있는 a는 (iii)의 꼴(m>p, p≥a, p≥4 또는 p<1)뿐이고 그때 끝은 f(p)
def mmin(av):                                                             # x≥a에서 f의 최솟값
    return G(av).f(av) if (av < 1 or av > 4) else Fr(7)
for av in GRID:
    gg = G(av); pv = 9 - 2*av; m = mmin(av); r1 = gg.R1(); r2 = gg.R2()
    assert m <= gg.f(av)
    if m <= pv:                                                           # (i) g가 최솟값을 가짐 → g∘g도 최솟값을 가짐
        assert r1 == [(m, True, INF, False)] and r2[0][1] is True
    elif pv < av:                                                         # (ii) 왼쪽 조각이 다시 쓰임 → 치역의 아래 끝이 p (g(a)보다 작음)
        assert r1 == [(pv, False, INF, False)] and r2[0][0] == pv and not r2[0][1] and pv < gg.f(av)
    else:                                                                 # (iii) x>p에서 f의 값 전체
        assert r1 == [(pv, False, INF, False)]
        if pv >= 4 or pv < 1: assert r2 == [(gg.f(pv), False, INF, False)]
        else: assert r2 == [(7, True, INF, False)]
# 같은 높이 식
fp_fa = sp.factor(fx.subs(x, p) - fx.subs(x, a))
assert sp.expand(fp_fa - (p - a)*(p**2 + p*a + a**2 - 9*(p + a) + 24)) == 0
quad = sp.expand((p**2 + p*a + a**2 - 9*(p + a) + 24).subs(p, 9 - 2*a)); assert quad == 3*a**2 - 18*a + 24
roots_q = sorted(sp.solve(quad, a)); assert roots_q == [2, 4]
cand_all = sorted(sp.solve(sp.Eq(fx.subs(x, 9 - 2*a), fx.subs(x, a)), a)); assert cand_all == [2, 3, 4]      # f(p)=f(a)의 해: p=a인 3과 2, 4
assert [9 - 2*v for v in cand_all] == [5, 3, 1]
# 세 근의 합(빠른 풀이): f(x)=f(a)의 세 근의 합 9, a+p=9-a → 나머지 근 a → 접함 → a=2, 4
assert sp.Poly(fx - t, x).all_coeffs()[1] == -9
print('경우 (i)(ii)(iii)의 판정이 모든 a에서 구간 계산과 일치 · f(p)=f(a)의 해 a=2, 3, 4 가운데 p≥4이고 p≠a인 것은 a=2뿐 OK')

# ---------- 선지 · 오답 ----------
assert len(set(CH)) == 5 and {CH[i + 1] - CH[i] for i in range(4)} == {2} and it['ans'] == 5        # 오름차순, 공차 2, 정답 ⑤
g3 = G(Fr(3)); assert g3.f(Fr(3)) == 9 and g3.R1() == [(3, False, INF, False)] and g3.R2() == [(7, True, INF, False)]       # ④: p=a
g4 = G(Fr(4)); assert g4.f(Fr(4)) == 7 and g4.R1() == [(1, False, INF, False)] and g4.R2() == [(1, False, INF, False)]      # ③: 다른 해 a=4
cont = sp.solve(sp.Eq(-2*a + 9, fx.subs(x, a)), a); assert cont == [1]                                                     # ③: 두 조각이 이어짐
g1 = G(Fr(1)); assert g1.f(Fr(1)) == 7 and g1.R1() == [(7, True, INF, False)] and g1.R2() == [(61, True, INF, False)]
w_left2 = -2*2 + 9; w_left3 = -2*3 + 9; assert (w_left2, w_left3) == (5, 3)                                                # ②·①: g(a)를 왼쪽 식으로
assert [9, 7, 5, 3] == [int(v) for v in it['wrongs']]
for w in it['wrongs']: assert sp.Integer(w) in CH and sp.Integer(w) != ans
assert set(CH) == {ans, 9, 7, 5, 3}
# 선지 값에서 거꾸로: f(a)=선지 값의 유리수 해
back = {int(c): sorted(r for r in sp.roots(sp.Poly(fx - c, x)) if r.is_rational) for c in CH}
assert back == {3: [], 5: [], 7: [1, 4], 9: [3], 11: [2, 5]}
g5 = G(Fr(5)); assert not is_open_ray_at(g5.R2(), g5.f(Fr(5)))
nums = {int(n) for n in re.findall(r'-?\d+', re.sub(r"\\[a-zA-Z]+|&[a-z]+;|<[^>]+>|\^\d", ' ', full))}
assert nums == {-2, 9, -9, 24}, nums
assert ans not in nums and ans != 19
print('정답이 본문의 수·원문 답과 같지 않음 OK')
print('정답 = ⑤, 선지 등차(공차 2, 오름차순), 오답 9(p=a)·7(다른 해 a=4 / 이어지는 a=1)·5·3(g(a)를 왼쪽 식으로) 선지 안 OK')
print(f'선지 값에서 거꾸로 푼 a(유리수): {back} — 남는 다섯 a를 저마다 치역으로 확인해야 함')

# ---------- 조건 빼 보기 ----------
vals_free = {G(av).f(av) for av in (Fr(0), Fr(2), Fr(3))}; assert len(vals_free) == 3
print('ABLATION 18 상자 조건: 필요(빼면 a가 정해지지 않아 g(a)가 정해지지 않음)')
okC = [av for av in GRID if is_closed_ray_at(G(av).R2(), G(av).f(av))]
assert len(okC) > 100 and len({G(av).f(av) for av in okC}) > 100
print(f'ABLATION 18 치역의 끝이 열림(y>g(a)): 필요(y≥g(a)로 바꾸면 조건을 만족시키는 a가 격자에서만 {len(okC)}개, {float(min(okC)):.2f}≤a≤{float(max(okC)):.2f} — 값이 정해지지 않음)')
okG = [av for av in GRID if is_open_ray_at(G(av).R1(), G(av).f(av))]; assert okG == []
print('ABLATION 18 합성 g∘g: 필요(g의 치역으로 바꾸면 g(a)가 치역의 값이라 만족시키는 a가 없음)')
for nm, kw in (('왼쪽 조각의 상수 9 → 8', dict(k=Fr(8))), ('왼쪽 조각의 상수 9 → 12', dict(k=Fr(12))),
               ('f의 상수항 -9 → -13', dict(co=[Fr(1), Fr(-9), Fr(24), Fr(-13)])), ('왼쪽 조각의 기울기 -2 → -1', dict(sl=Fr(-1)))):
    res = [(av, G(av, **kw).f(av)) for av in GRID if is_open_ray_at(G(av, **kw).R2(), G(av, **kw).f(av))]
    assert [v for _, v in res] != [11], (nm, res)
    print(f'ABLATION 18 {nm}: 필요(바꾸면 격자에서 조건을 만족시키는 a·g(a) = {[(str(u), str(v)) for u, v in res]})')
okS = [(av, G(av, closed_right=False).g(av)) for av in GRID if is_open_ray_at(G(av, closed_right=False).R2(), G(av, closed_right=False).g(av))]
assert [v for _, v in okS] != [11]
print(f'ABLATION 18 x=a가 삼차함수 조각 쪽(x≥a): 필요(x≤a, x>a로 바꾸면 만족시키는 a·g(a) = {[(str(u), str(v)) for u, v in okS]})')

# ---------- 원문 원리 줄 시험(①형: 불통이어야 함) ----------
# 원문 원리(직선 y=t와의 교점의 개수가 바뀌는 높이 읽기)로는 g의 그래프만 읽힌다. g의 치역만 보아서는 a가 정해지지 않음:
same_R1 = [av for av in GRID if G(av).R1() == [(9 - 2*av, False, INF, False)]]
assert len(same_R1) > 100 and Fr(2) in same_R1 and Fr(3) in same_R1 and Fr(4) in same_R1
print(f'원문 원리 줄(높이별 교점 수 읽기): g의 치역이 y>9-2a 꼴인 a가 격자에서 {len(same_R1)}개 — 합성의 치역을 다시 읽지 않으면 a=2, 3, 4를 가르지 못함(불통) OK')

# ---------- 문장 길이 ----------
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
Lo = len(plain(F.I['M63'][0])); Lm = len(plain(full))
print(f'문장 길이: 원문 {Lo}자, 변형 {Lm}자')

# ---------- 원문 · 인쇄 N제 골격 ----------
import dupcheck as DC
sk = lambda s_: set(DC.shingles(DC.skel(DC.norm(s_))))
A_ = sk(full); B2 = sk(F.I['M63'][0])
jd = len(A_ & B2) / len(A_ | B2)
print(f'원문 골격 유사도 {jd:.2f} (관문 0.60 미만)')
assert jd < 0.60
md = open('/home/user/Finale/output/N제/미적분1_기말_N제_05_도함수의활용(2).md').read()
sec = md.split('## M63', 1)[1].split('\n## ', 1)[0]
nje = re.findall(r'\*\*(4\d\d)\.\*\*(.*?)(?=\n\n\*\*4\d\d\.\*\*|\Z)', sec, re.S)
qs = {}
for n, body in nje: qs.setdefault(n, body)                               # 앞쪽이 문항, 뒤쪽이 해설
assert sorted(qs) == [str(v) for v in range(424, 430)], sorted(qs)
for n, body in sorted(qs.items()):
    C_ = sk(body); j2 = len(A_ & C_) / len(A_ | C_)
    print(f'  N제 {n}: 골격 {j2:.2f}')
    assert j2 < 0.60
    assert '치역은' not in body.split('—')[0] and '(x&lt;a)' not in body and '(x<a)' not in body
print('인쇄 N제 M63(424–429): 모두 교점·실근의 개수 꼴, 조각을 나누는 점이 문자이거나 합성함수의 치역을 주는 문항 없음 OK')
print('ALL OK')
