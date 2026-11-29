# -*- coding: utf-8 -*-
# p2.py (15회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, factor
x, t, a, k, u = symbols('x t a k u', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 3, 6: 1, 7: 4, 8: 2}                                      # 분담표 정답 목표 그대로
REF = {5: 'M6 후보_순위 1', 6: 'M12 결합 1', 7: 'J45 후보_순위 2', 8: 'M13 후보_순위 3'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['M6', 'M12', 'J45', 'M13']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    if n in (5, 6, 7): assert COEF & set(it['ops']), n               # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    assert ('cond' in it) == (n == 7)                                   # 상자는 원문대로(J45만)
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n ' not in full   # 들여쓴 줄·강제 줄바꿈 금지
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n, w)
    assert 'log' not in full and '이러한' not in full and '이와 같은' not in full and '역함수' not in full and '합은?' not in full
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n, mm)

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', full)}   # 정답이 본문에 나온 수와 같지 않음
    assert abs(nsimplify(val)) not in nums, (no, val)

def maxval(fx, lo, hi):                                               # 닫힌구간 최댓값(다항식)
    cs = [lo, hi] + [r for r in solve(diff(fx, x), x) if r.is_real and lo <= r <= hi]
    return max(fx.subs(x, c_) for c_ in cs)

def minval(fx, lo, hi):
    cs = [lo, hi] + [r for r in solve(diff(fx, x), x) if r.is_real and lo <= r <= hi]
    return min(fx.subs(x, c_) for c_ in cs)

def nroots_in(poly, lo=None, hi=None):                                # 서로 다른 실근(구간 안)
    rs = sp.real_roots(sp.Poly(poly, x)); rs = set(rs)
    return [r for r in rs if (lo is None or r >= lo) and (hi is None or r <= hi)]

# ===== 원문 풀이 =====
fo = x**3 - 3*x + 1                                                   # M6: 정수 a 합 -1
sa = [a_ for a_ in range(-20, 21) if minval(fo, a_, a_ + 1) == -1]; assert sa == [-2, 0, 1] and sum(sa) == -1
s12 = [a_ for a_ in range(-60, 60) if len(nroots_in(x**3 + 3*x**2 - 9*x - 14 - a_)) == 3
       and sp.prod(nroots_in(x**3 + 3*x**2 - 9*x - 14 - a_)) > 0]       # M12: 최댓값+최솟값 -1
assert max(s12) + min(s12) == -1
xx = sp.symbols('xx')                                                 # J45: 기함수 예로 22
def ab(poly, k_):
    rs = nroots_in(poly - k_); return sum(1 for r in rs if r > 0) * sum(1 for r in rs if r < 0)
assert len([k_ for k_ in range(-60, 60) if ab(2*x**3 + 3*x**2 - 12*x, k_) == 2]) == 25    # M13: 25
# J45 원문: 기함수 예 x(x²-25)(x²-49)(α+βx²)
al, be = symbols('al be')
fj = x*(x**2 - 25)*(x**2 - 49)*(al + be*x**2)
sj = solve([integrate(fj, (x, -5, 7)) - 3, integrate(fj, (x, -7, 0)) - 5], [al, be], dict=True)[0]
fj = fj.subs(sj)
assert integrate(abs(fj), (x, -7, 7)) == 22 or sp.nsimplify(sp.Integral(abs(fj), (x, -7, 7)).evalf(30), rational=False) - 22 < 1e-12

# ===== 5번 =====
f5 = x**3 - 3*x**2 + 1
assert factor(f5 + 3) == (x - 2)**2*(x + 1)
DOM5 = range(-1, 60)                                                  # a>-2 (정수)
ks = [a_ for a_ in DOM5 if minval(f5, a_ - 1, 2*a_ + 1) == -3]
assert ks == [0, 1, 2, 3]
for aa in [R(j, 4) for j in range(-7, 60)]:                           # 실수 a 전수: a=0 또는 1/2≤a≤3
    assert (minval(f5, aa - 1, 2*aa + 1) == -3) == (aa == 0 or R(1, 2) <= aa <= 3), aa
ans5 = len(ks)
w5a = len([a_ for a_ in ks if a_ - 1 <= 2 <= 2*a_ + 1])               # 극소점 2를 포함하는 것만: 3
w5b = len([a_ for a_ in DOM5 if (a_ - 1 <= 2 <= 2*a_ + 1) or (a_ - 1 <= -1 <= 2*a_ + 1)])   # 왼끝 제한 없음: 5
assert (w5a, w5b) == (3, 5)
chk(5, ans5, [w5a, w5b])
nd = len([a_ for a_ in range(-60, 60) if a_ - 1 < 2*a_ + 1 and minval(f5, a_ - 1, 2*a_ + 1) == -3])
assert nd == 4
print('ABLATION 5 (단, a>-2): 구간이 되기 위한 조건(a≤-2이면 a-1≥2a+1이라 구간이 아님) — 답이 정해지는 데 필요한 단서')
na5 = len([a_ for a_ in DOM5 if minval(f5, a_, a_ + 1) == -3])
print(f'ABLATION 5 구간 끝 일차식: 일함(원문 꼴 [a, a+1]이면 {na5}개)'); assert na5 != 4
print('ABLATION 5 최솟값이 -3: 필요(최솟값 조건이 답을 정함)')

# ===== 6번 =====
lhs, rhs = x**3 - 2*x**2 - 9*x - 2, x**2 + 2*a
h6 = x**3 - 3*x**2 - 9*x - 2
assert expand(lhs - rhs - (h6 - 2*a)) == 0
assert [h6.subs(x, v) for v in (-2, -1, 3)] == [-4, 3, -29]
def ok6(a_, lo=-2): return len(nroots_in(h6 - 2*a_)) == 3 and len(nroots_in(h6 - 2*a_, lo)) == 3
ks6 = [a_ for a_ in range(-60, 61) if ok6(a_)]
assert ks6 == [-2, -1, 0, 1]
for aa in [R(j, 4) for j in range(-80, 81)]:                         # 실수 a 전수: -2 ≤ a < 3/2
    assert ok6(aa) == (-2 <= aa < R(3, 2)), aa
ans6 = len(ks6)
w6 = len([a_ for a_ in range(-60, 61) if len(nroots_in(h6 - a_, -2)) == 3])   # 2a를 a로: 7
assert w6 == 7
chk(6, ans6, [w6])
na = len([a_ for a_ in range(-60, 61) if len(nroots_in(h6 - 2*a_)) == 3])
print(f'ABLATION 6 모두 -2 이상: 필요(빼면 -29<2a<3, 정수 {na}개)'); assert na != 4
nr = len([a_ for a_ in range(-60, 61) if len(nroots_in(h6 - 2*a_, -2)) == 3])
print(f'ABLATION 6 서로 다른 세 실근: 필요(빼면 "실근이 모두 -2 이상"만 남아 실근이 하나인 2a>3도 들어와 정해지지 않음)')
assert len(nroots_in(h6 - 2*10)) == 1 and nroots_in(h6 - 20)[0] > -2
no_ = len([a_ for a_ in range(-60, 61) if len([r for r in nroots_in(h6 - 2*a_) if r > -2]) == 3])
print(f'ABLATION 6 이상(등호): 필요(-2보다 크다면 {no_}개)'); assert no_ == 3
print('ABLATION 6 계수 2a: 일함(a이면 7)')
p49 = [a_ for a_ in range(-60, 61) if len(nroots_in(h6 - 2*a_)) == 3 and sp.prod(nroots_in(h6 - 2*a_)) > 0 and ok6(a_)]
print(f'  (참고) 원문 곱 양수 조건을 더 얹어도 {len(p49)}개: {p49}')

# ===== 7번 =====
c1, c2, c3 = symbols('c1 c2 c3')
fb = x*(x**2 - 9)*(x**2 - 36)*(c1 + c2*(36 - x**2)**4)                # 기함수 예 → F 우함수(적분상수 무관)
F7 = integrate(fb, (x, 0, x))
assert expand(F7.subs(x, -x) - F7) == 0
s7 = solve([F7.subs(x, 6) - F7.subs(x, -3) - 2, F7.subs(x, 0) - F7.subs(x, -6) - 9], [c1, c2], dict=True)[0]
f7 = expand(fb.subs(s7)); F7v = F7.subs(s7)
pr = sp.Poly(f7, x)
rr = sorted(set(sp.real_roots(pr)))
assert all(v < 0 for v in s7.values())                               # 둘째 인수 c1+c2(36-x²)⁴ < 0: 다른 근 없음
assert rr == [-6, -3, 0, 3, 6], rr                                    # (다): 양의 근 3, 6뿐 (예시 함수가 조건을 만족)
assert all(f7.subs(x, v) < 0 for v in (R(1, 2), 1, 2, R(5, 2))) and all(f7.subs(x, v) > 0 for v in (R(7, 2), 4, 5, R(11, 2)))
area = sum(abs(integrate(f7, (x, rr[i], rr[i + 1]))) for i in range(4))
ans7 = area; assert ans7 == 26
assert integrate(f7, (x, 3, 6)) == 2 and integrate(f7, (x, 0, 3)) == -11
# 일반성: 우함수 F의 값만으로 넓이가 정해짐 (F(3)-F(0), F(6)-F(3)이 (나)·(가)로 정해짐)
P0, P3, P6 = symbols('P0 P3 P6')
sg = solve([P6 - P3 - 2, P0 - P6 - 9], [P3, P6], dict=True)[0]
assert sp.simplify(sg[P3] - P0) == -11 and sp.simplify(sg[P6] - sg[P3]) == 2
w7 = 2*(9 + 2); assert w7 == 22                                       # ∫0^6=-9를 [0,3]으로
chk(7, ans7, [w7])
# 빼 보기: (가) 없으면 F(-3)≠F(3) 가능 → 다른 예(기함수 아님)로 넓이가 달라짐
print('ABLATION 7 (가) F(-x)=F(x): 필요(없으면 F(-3)·F(-6)을 F(3)·F(6)으로 바꿀 수 없어 (나)로 넓이가 정해지지 않음, 음의 근도 모름)')
print('ABLATION 7 (나) 둘 중 하나: 필요(값 하나로는 ∫0^3, ∫3^6이 정해지지 않음)')
print('ABLATION 7 (다): 필요(근이 더 있으면 구간별 부호가 정해지지 않아 정적분이 넓이가 아님)')

# ===== 8번 =====
h8 = x**3 + 3*x**2 - 9*x
assert [h8.subs(x, v) for v in (-3, 1, 0)] == [27, -5, 0]
k8 = [k_ for k_ in range(-100, 101) if ab(h8, k_) == 2]
assert k8 == list(range(-4, 0)) + list(range(1, 27))
for kk in [R(j, 4) for j in range(-40, 120)]:                        # 실수 전수
    assert (ab(h8, kk) == 2) == ((-5 < kk < 0) or (0 < kk < 27)), kk
ans8 = min(k8)
assert ab(h8, -5) == 1 and ab(h8, 27) == 1 and ab(h8, 0) == 1         # 경계·근 0
w8 = -5
chk(8, ans8, [w8])
print('ABLATION 8 ab=2: 필요(조건이 답을 정함)')
print('ABLATION 8 서로 다른(중근 한 번): 필요(중근을 두 번 세면 -5가 들어와 최솟값 -5)')
assert min(k_ for k_ in range(-100, 101) if ab(h8, k_) == 2 or k_ == -5) == -5

assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [3, 1, 4, 2]
assert len(D1) >= 2, D1                                               # 공차 1 둘 이상
print('공차 1 문항:', D1)
print('ALL OK')
