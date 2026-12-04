# -*- coding: utf-8 -*-
# p2.py (20회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly, Piecewise
x, t, a, k = symbols('x t a k', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 1, 6: 5, 7: 2, 8: 3}                                      # 분담표 정답 목표 그대로
REF = {5: 'J23 학교식_예상 1', 6: 'M5 v3_추가 1 (다시)', 7: 'M49 예상밖 1', 8: 'I8 학교식_예상 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['J23', 'M5', 'M49', 'I8']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n                                    # 계수 ● 자리(5–8 모두)
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it and 'cond' not in it   # 그림·보기형·상자 없음
    full = it['body']
    assert '<br' not in full and '<div' not in full and '\n' not in full   # 들여쓴 줄·강제 줄바꿈 금지
    for w in it['wrongs']:
        ww = w.replace(r'\frac', r'\dfrac')
        assert f'{CIRC[it["choices"].index(w)]} \\({ww}\\)' in it['wrong'], (n, w)
    for bad in ('log', '이러한', '이와 같은', '역함수', '합은?', '중근', '접한다', '마다', '속한', '오직', '판별', '모든 실수 \\(k\\)'):
        assert bad not in full, (n, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n, mm)
# 같은 쪽(5–8) 넓이는 5번 하나, 접선은 6번 하나, 실근 개수는 7번 하나, 수직선 운동 없음
assert [n for n in IT if '넓이' in IT[n]['body']] == [5] and [n for n in IT if '접' in IT[n]['body']] == [6]
assert [n for n in IT if '실근' in IT[n]['body']] == [7]
assert not any('수직선' in IT[n]['body'] or '속도' in IT[n]['body'] for n in IT)
# 계수를 정하는 장치가 번호마다 다름: 5 지나는 점, 6 접선 기울기, 7 극소 위치, 8 정적분(함숫값 차)
assert '지날 때' in IT[5]['body'] and '기울기가 \\(-1\\)' in IT[6]['body'] and '극소일 때' in IT[7]['body'] and 'f(1)-f(-1)' in IT[8]['body']

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', it['body'])}   # 정답이 본문에 나온 수와 같지 않음
    assert abs(nsimplify(val)) not in nums, (no, val)

def nroots(poly):
    return sorted(set(sp.real_roots(Poly(poly, x))))

# ===== 원문 풀이 =====
# J23: f=(2/7)x³+x−16/7, 대칭이동하면 f와 y=x, y=−x(x≥0) 사이 → 1+∫₁²(x−f)=31/14
fJ = R(2, 7)*x**3 + x - R(16, 7)
assert nroots(fJ - x) == [2] and nroots(fJ + x) == [1]
assert integrate(2*x, (x, 0, 1)) + integrate(x - fJ, (x, 1, 2)) == R(31, 14)
# M5: y'=8x³−6x−2, x>0 최소 x=1/2, 접선 y=−4x+35/8 → 43
fM = 2*x**4 - 3*x**2 - 2*x + 4
sl = diff(fM, x); cm = [r_ for r_ in nroots(diff(sl, x)) if r_ > 0]; assert cm == [R(1, 2)]
yi = fM.subs(x, R(1, 2)) - R(1, 2)*sl.subs(x, R(1, 2)); assert yi == R(35, 8) and 35 + 8 == 43
# M49: −a=2x³+6x² on [−2,2]: 0<−a≤8 → 8
def cnt_int(h, lo, hi, kk):
    rr = [r_ for r_ in nroots(expand(h - kk)) if lo <= r_ <= hi]
    return len(rr)
hO = 2*x**3 + 6*x**2
assert [aa for aa in range(-60, 60) if cnt_int(hO, -2, 2, -aa) == 2] == list(range(-8, 0))
# I8: 극솟값 합 2
fI = Piecewise((x**4/4 - 2*x**2 + 3, x < -1), (x**2 + 2*x + R(9, 4), x <= 1), (x**4/4 - 2*x**2 + 7, True))
assert fI.subs(x, -2) + fI.subs(x, 2) == 2 and fI.subs(x, 1) == R(21, 4)

# ===== 5번 =====
f5 = x**3 - 3*x**2 + a*x - 2
av = solve(f5.subs(x, 2) - 2, a); assert av == [4]
F5 = f5.subs(a, 4)
assert sp.factor(F5) == (x - 1)*(x**2 - 2*x + 2) and sp.factor(F5 - x) == (x - 2)*(x**2 - x + 1)
assert nroots(F5) == [1] and nroots(F5 - x) == [2] and sp.discriminant(diff(F5, x), x) < 0   # 증가, 교점 하나씩
# 둘러싸인 부분: 꼭짓점 (0,0),(1,0),(2,2) — 넓이를 격자 적분과 같은 정의(위 경계 − 아래 경계)로 확인
top = x; bot = Piecewise((0, x <= 1), (F5, True))
ans5 = integrate(x, (x, 0, 1)) + integrate(x - F5, (x, 1, 2)); assert ans5 == R(5, 4)
# 다른 닫힌 부분이 없음: x<0에서 F5<x<0, x>2에서 F5>x>0
assert all(F5.subs(x, v) < v < 0 for v in (-3, -1, R(-1, 10))) and all(F5.subs(x, v) > v > 0 for v in (R(21, 10), 3, 5))
# 수치 검산(격자): 0≤x≤2에서 max(0, F5) ≤ y ≤ x 인 넓이
xs = [R(2*i + 1, 4000) for i in range(4000)]
approx = sum(max(0, min(v, v) - max(0, F5.subs(x, v))) for v in xs[:: 50]) * R(2, 4000) * 50
assert abs(float(approx) - 1.25) < 0.01
w5a = integrate(2*x, (x, 0, 1)) + integrate(x - F5, (x, 1, 2)); assert w5a == R(7, 4)       # 원문 폭 2x 습관
w5b = integrate(x - F5, (x, 0, 2)); assert w5b == 2                                          # x축 경계 무시
chk(5, ans5, [w5a, w5b])
for pt in ((2, 3), (2, 1)):
    aa = solve(f5.subs(x, pt[0]) - pt[1], a)[0]
    print(f'ABLATION 5 점 (2,2): 필요(점 {pt}이면 a={aa}, 곡선과 y=x의 교점이 (2,2)가 아니어서 도형이 바뀜)'); assert aa != 4
print('ABLATION 5 x축: 필요(빼면 곡선과 y=x만으로는 한 점에서 만나 둘러싸인 부분이 없음)'); assert len(nroots(F5 - x)) == 1

# ===== 6번 =====
fF = t**3 + a*t**2 + 1
F6 = integrate(fF, (t, 0, x))
av6 = solve(diff(F6, x).subs(x, 1) + 1, a); assert av6 == [-3]
F = F6.subs(a, -3); s6 = diff(F, x)
assert expand(s6 - (x**3 - 3*x**2 + 1)) == 0
crit = nroots(diff(s6, x)); assert crit == [0, 2]
assert diff(s6, x, 2).subs(x, 2) > 0 and diff(s6, x, 2).subs(x, 0) < 0     # t=2 극소, t=0 극대
# x>0에서 기울기의 최솟값: 후보 t=2, 끝 t→0+ 는 1, ∞ 는 +∞
mn = s6.subs(x, 2); assert mn == -3 and sp.limit(s6, x, 0, '+') > mn
assert all(s6.subs(x, R(i, 100)) >= mn for i in range(1, 1000))
yint = lambda c_: F.subs(x, c_) - c_*s6.subs(x, c_)
ans6 = yint(2); assert ans6 == 4 and F.subs(x, 2) == -2
w6a = yint(0); assert w6a == 0                                       # t=0(극대·양수 아님)
w6b = s6.subs(x, 2) - 2*s6.subs(x, 2); assert w6b == 3               # 접점 y좌표를 F'(2)로
chk(6, ans6, [w6a, w6b])
print('ABLATION 6 x좌표가 양수: 필요(빼면 기울기 t³−3t²+1이 −∞로 내려가 최솟값 없음)'); assert sp.limit(s6, x, -sp.oo) == -sp.oo
for sv in (0, -2):
    aa = solve(diff(F6, x).subs(x, 1) - sv, a)[0]; Fa = F6.subs(a, aa); sa = diff(Fa, x)
    cc = [r_ for r_ in sp.solve(diff(sa, x), x) if r_.is_real and r_ > 0]
    val = sp.nsimplify(Fa.subs(x, cc[0]) - cc[0]*sa.subs(x, cc[0])) if cc else None
    print(f'ABLATION 6 기울기 -1: 필요(기울기 {sv}이면 a={aa}, y절편 {val})'); assert val != 4
# 상수항을 문자로 두면 y절편이 소거됨(그래서 t² 계수에 문자) — 확인
b_ = symbols('b'); Fb = integrate(t**3 - 3*t**2 + b_, (t, 0, x)); assert sp.simplify(Fb.subs(x, 2) - 2*diff(Fb, x).subs(x, 2)) == 4

# ===== 7번 =====
f7 = x**3 + a*x**2
av7 = solve(diff(f7, x).subs(x, 4), a); assert av7 == [-6]
H = f7.subs(a, -6); assert diff(H, x, 2).subs(x, 4) > 0
assert [H.subs(x, v) for v in (-2, 0, 4, 5)] == [-32, 0, -32, -25]
def cnt7(kk, lo=-2, hi=5, h=H):
    return len([r_ for r_ in nroots(expand(h - kk)) if lo <= r_ <= hi])
two = [kk for kk in range(-200, 200) if cnt7(kk) == 2]
assert two == [-32] + list(range(-24, 0))
assert cnt7(-25) == 3 and cnt7(0) == 1 and cnt7(-32) == 2 and cnt7(-33) == 0
# 정수 아닌 k도 경계만 확인
for kk in (R(-63, 2), R(-51, 2), R(-49, 2), R(-1, 2)):
    print('  k', kk, '근', cnt7(kk))
ans7 = len(two); assert ans7 == 25
w7a = len(range(-24, 0)); assert w7a == 24
w7b = len(range(-25, 0)) + 1; assert w7b == 26
w7c = len(range(-25, 1)) + 1; assert w7c == 27
chk(7, ans7, [w7a, w7b, w7c])
allR = [kk for kk in range(-200, 200) if len(nroots(expand(H - kk))) == 2]
print('ABLATION 7 구간 -2≤x≤5: 필요(빼면 두 실근인 정수 k는', allR, ')'); assert len(allR) != 25
for hi in (4, 6):
    cc = len([kk for kk in range(-200, 200) if cnt7(kk, -2, hi) == 2])
    print(f'ABLATION 7 오른끝 5: 필요(오른끝 {hi}이면 {cc}개)'); assert cc != 25
for aa in (-5, -7):
    cc = len([kk for kk in range(-400, 400) if cnt7(kk, -2, 5, f7.subs(a, aa)) == 2])
    print(f'ABLATION 7 x=4에서 극소: 필요(a={aa}이면 {cc}개)'); assert cc != 25

# ===== 8번 =====
outer = 4*x**3 - 16*x; mid = x + a
av8 = solve(integrate(mid, (x, -1, 1)) - 2, a); assert av8 == [1]
M8 = mid.subs(a, 1)
# 연속 조건으로 f 구성: f(-2)=-2 기준
C1 = symbols('C1'); fL = integrate(outer, x) + C1
c1 = solve(fL.subs(x, -2) + 2, C1)[0]; fL = fL.subs(C1, c1)
fM = integrate(M8, (x, -1, x)) + fL.subs(x, -1)
fR = integrate(outer, (x, 1, x)) + fM.subs(x, 1)
f8 = Piecewise((fL, x <= -1), (fM, x <= 1), (fR, True))
assert fM.subs(x, 1) - fL.subs(x, -1) == 2                           # 조건 f(1)−f(−1)=2
fp = lambda v: outer.subs(x, v) if abs(v) > 1 else M8.subs(x, v)
# 부호 표: 극대는 x=1 하나, x=−1은 극값 아님
sg = lambda v: sp.sign(fp(v))
assert [sg(v) for v in (-3, R(-3, 2), R(-1, 2), R(1, 2), R(3, 2), 3)] == [-1, 1, 1, 1, -1, 1]
assert sg(R(-101, 100)) == 1 and sg(R(-99, 100)) == 1                 # x=−1 양쪽 양수
assert sg(R(99, 100)) == 1 and sg(R(101, 100)) == -1                  # x=1 양 → 음
ext_max = [1]
ans8 = f8.subs(x, 1); assert ans8 == 9
# 격자로 극대 확인
grid = [R(i, 50) for i in range(-200, 201)]
vals = [f8.subs(x, v) for v in grid]
lmax = [grid[i] for i in range(1, len(grid) - 1) if vals[i] > vals[i - 1] and vals[i] > vals[i + 1]]
assert lmax == [1], lmax
assert f8.subs(x, -2) == -2 and f8.subs(x, 2) == 0
w8 = f8.subs(x, -1); assert w8 == 7                                  # x=−1을 극대로
chk(8, ans8, [w8])
for cond, (A_, B_) in (('f(1)-f(-1)=2', (4, -2)), ('f(-2)=-2', (2, 0))):
    a_ = solve(integrate(mid, (x, -1, 1)) - A_, a)[0]
    v = B_ + integrate(outer, (x, -2, -1)) + A_
    print(f'ABLATION 8 {cond}: 필요(바꾸면 a={a_}, f(1)={v})'); assert v != 9
# a를 다르게 두면 극값 구조가 바뀜(가운데 조각의 근이 (−1,1) 안으로) — a=1/2이면 x=−1/2에서 극소가 생김
assert sp.solve(mid.subs(a, R(1, 2)), x) == [R(-1, 2)]

# ===== 이웃 번호 원문 확인용: 원문 정답 =====
assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [1, 5, 2, 3]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
