# -*- coding: utf-8 -*-
# p2.py (16회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수·여러 예) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, factor
x, a, C = symbols('x a C', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 2, 7: 1, 8: 3}                                      # 분담표 정답 목표 그대로
REF = {5: 'I17 후보_순위 4', 6: 'I34 v3_추가 2', 7: 'I20 후보_순위 3', 8: 'M3 후보_순위 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['I17', 'I34', 'I20', 'M3']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    if n in (5, 6, 7): assert COEF & set(it['ops']), n               # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    assert ('cond' in it) == (n in (5, 6, 7))                           # 상자는 원문대로(M3만 상자 없음)
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n' not in full   # 들여쓴 줄·강제 줄바꿈 금지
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

def nroots(poly):
    return sorted(set(sp.real_roots(sp.Poly(poly, x))))

def minval(fx, lo, hi):
    cs = [lo, hi] + [r for r in nroots(diff(fx, x)) if lo <= r <= hi]
    return min(fx.subs(x, c_) for c_ in cs)

def maxval(fx, lo, hi):
    cs = [lo, hi] + [r for r in nroots(diff(fx, x)) if lo <= r <= hi]
    return max(fx.subs(x, c_) for c_ in cs)

# ===== 원문 풀이 =====
# I17: ∫_{-3}^{2} g = 17/6 (f 두 예)
def g_int_I17(fx, lo, hi, piece_r=1, shift=0):
    """g: (-1,0) -f(x+1)+1, [0,1] piece_r*f(x), g(x+2)=g(x)+shift. 정수 끝 [lo,hi] 적분"""
    tot = 0
    for j in range(lo, hi):                        # [j, j+1]
        n = (j + 1) // 2                           # j ∈ [2n-1, 2n+1)
        b = j - 2*n                                # -1 또는 0
        base = integrate(-fx.subs(x, x + 1) + 1, (x, -1, 0)) if b == -1 else integrate(piece_r*fx, (x, 0, 1))
        tot += base + n*shift
    return sp.nsimplify(tot)
fo1 = x**5                                         # ∫=1/6, f(0)=0, f(1)=1
c1_, c2_ = symbols('c1_ c2_')
fo2 = c1_*x**2 + c2_*x**3
s_ = solve([fo2.subs(x, 1) - 1, integrate(fo2, (x, 0, 1)) - R(1, 6)], [c1_, c2_], dict=True)[0]; fo2 = fo2.subs(s_)
assert g_int_I17(fo1, -3, 2) == R(17, 6) and g_int_I17(fo2, -3, 2) == R(17, 6)
# I34: f(2) = 7/6
fI = x**2 - x + C; CI = solve(integrate(fI, (x, 0, 1)) - integrate(fI, (x, 0, 2)), C)[0]; assert fI.subs({C: CI, x: 2}) == R(7, 6)
# I20: 45 (우함수 + 주기 2 예)
def per_int(p, lo, hi):                            # p: [-1,1]의 우함수 다항식, 주기 2 연장. 정수 끝 적분
    tot = 0
    for j in range(lo, hi):
        n = (j + 1) // 2; b = j - 2*n
        tot += integrate(p, (x, b, b + 1))
    return tot
pI = 5 - 6*x**2                                    # ∫_{-1}^{1}=10-4=6 → ∫_{-1}^{3}=12
assert per_int(pI, -1, 3) == 12 and per_int(pI, 0, 15) == 45
# M3: 37
fM = 3*x**4 - 4*x**3 - 36*x**2 + a
sols = [a_ for a_ in [R(j, 10) for j in range(1, 41)] if maxval(fM.subs(a, a_), -a_/2, a_/2) == 2]
assert sols == [2] and 2 - minval(fM.subs(a, 2), -1, 1) == 37

# ===== 5번 =====
k5 = R(1, 4)
exs = [x**3, R(1, 2)*x**2 + R(1, 2)*x**4]          # 둘째는 ∫=4/15라 아래 거르기에서 빠짐
p1, p2 = symbols('p1 p2')
fx3 = p1*x + p2*x**2 + (1 - p1 - p2)*x**6
s3 = solve([integrate(fx3, (x, 0, 1)) - k5, p1 - 3], [p1, p2], dict=True)[0]; exs.append(fx3.subs(s3))
exs = [e for e in exs if e.subs(x, 0) == 0 and e.subs(x, 1) == 1 and integrate(e, (x, 0, 1)) == k5]
assert len(exs) >= 2, exs
vals5 = {g_int_I17(e, 0, 5, piece_r=2, shift=1) for e in exs}
assert len(vals5) == 1                             # f 모양과 무관
ans5 = vals5.pop(); assert ans5 == 9
# g의 연속성(x=0, ±1, 그리고 이동한 모든 정수점): 좌우 극한 비교
for e in exs:
    def gval(xx, side):                            # side=-1 왼쪽 극한, +1 오른쪽 극한, 정수점 xx
        t = xx + side*R(1, 10**6)
        n = sp.floor((t + 1)/2); u = t - 2*n       # u ∈ [-1,1)
        v = (-e.subs(x, u + 1) + 1) if u < 0 else 2*e.subs(x, u)
        return v + n
    for xx in range(-3, 6):
        assert abs(gval(xx, -1) - gval(xx, 1)) < R(1, 1000), xx
w5a = sp.nsimplify(2*k5 + (1 + k5 + 1) + (1 + k5 + 2))                 # 블록 증가를 폭 없이 +1: 6
w5b = sp.nsimplify((1 + k5) + (1 + k5 + 2) + (2*k5 + 2))               # 길이 2 구간을 아무 데서나 한 블록으로: 7
assert (w5a, w5b) == (6, 7)
chk(5, ans5, [w5a, w5b])
print('ABLATION 5 (나)의 +1: 일함(+0이면 주기함수라', g_int_I17(exs[0], 0, 5, piece_r=2, shift=0), ')'); assert g_int_I17(exs[0], 0, 5, 2, 0) != 9
print('ABLATION 5 ∫₀¹f=1/4: 필요(k에 따라 8+4k로 바뀜)'); assert sp.simplify(8 + 4*R(1, 3) - 9) != 0
print('ABLATION 5 조각 2f: 일함(원문 조각 f이면', g_int_I17(exs[0], 0, 5, piece_r=1, shift=1), ', 또 x=±1에서 g가 끊김)')
print('ABLATION 5 f(0)=0, f(1)=1: 필요(값은 그대로지만 빼면 g가 x=0, ±1에서 끊어져 정적분 대상이 연속함수가 아님 — 원문과 같은 역할)')

# ===== 6번 =====
# (가) 미분: f'(f'-(2x-2))=0. 다항식이므로 f'≡0 또는 f'≡2x-2
fp = symbols('fp')
assert set(solve(fp**2 - (2*x - 2)*fp, fp)) == {0, 2*x - 2}
f6 = x**2 - 2*x + C
d = sp.discriminant(sp.Poly(expand(f6 - (2*x - 2)), x))
C6 = solve(d, C); assert C6 == [2]
assert factor(f6.subs(C, 2) - (2*x - 2)) == (x - 2)**2
for cst in range(-20, 21):                         # 상수함수는 직선과 한 점에서 가로질러 만남(접하지 않음)
    assert len(nroots(cst - (2*x - 2))) == 1 and diff(sp.Integer(cst), x) != 2
ans6 = f6.subs({C: 2, x: 3}); assert ans6 == 5
Cx = solve(sp.discriminant(sp.Poly(f6, x)), C)[0]; w6 = f6.subs({C: Cx, x: 3}); assert w6 == 4   # x축과 접한다로
chk(6, ans6, [w6])
print('ABLATION 6 (나): 필요(빼면 C가 정해지지 않음)')
print('ABLATION 6 (가): 필요(빼면 f의 꼴이 정해지지 않음)')
print('ABLATION 6 "상수함수가 아닌" 단서: 원문에서 뺌(접한다 조건이 상수함수를 거르므로 군더더기 — 넣어도 답 5)')

# ===== 7번 =====
# 예: [-1,1]에서 우함수 다항식 p, 주기 2로 연장 → (가)(나) 만족. 다른 꼴 두 개로 답이 같은지 확인
q1, q2 = symbols('q1 q2')
ex7 = []
for p in (q1 + q2*x**2, q1 + q2*x**4, q1 + q2*(1 - x**2)**2):
    s7 = solve([per_int(p, 0, 3) - per_int(p, -1, 0) - 4, q2 - 3], [q1, q2], dict=True)[0]; ex7.append(p.subs(s7))
for p in ex7:
    assert expand(p.subs(x, -x) - p) == 0 and p.subs(x, 1) == p.subs(x, -1)       # 연속 연장
    def fv(t):
        n = sp.floor((t + 1)/2); return p.subs(x, t - 2*n)
    for t in [R(j, 7) for j in range(-30, 30)]:                                    # (가)(나) 확인
        assert fv(-t) == fv(t) and fv(2 - t) == fv(t)
vals7 = {per_int(p, -3, 8) for p in ex7}; assert len(vals7) == 1
ans7 = vals7.pop(); assert ans7 == 22
k7 = integrate(ex7[0], (x, 0, 1)); assert k7 == 2
w7 = 5*2*k7 + 2*k7; assert w7 == 24                                              # 남는 [7,8]을 한 주기로
chk(7, ans7, [w7])
# 빼 보기: (나) 없이 우함수만이면 [1,2]·[2,3] 적분이 자유 → 정해지지 않음
ok = []
for h in (x**2, x**4):                                     # 우함수 다항식(주기 없음) 두 예
    s = solve(integrate(C + h, (x, 0, 3)) - integrate(C + h, (x, -1, 0)) - 4, C)[0]
    ok.append(integrate(C + h, (x, -3, 8)).subs(C, s))
print('ABLATION 7 (나): 필요(우함수만이면 예에 따라', ok, ')'); assert ok[0] != ok[1]
pA = (x - 1)**2; pB = (x - 1)**4
oa = []
for h in (pA, pB):
    s = solve(integrate(C + h, (x, 0, 3)) - integrate(C + h, (x, -1, 0)) - 4, C)
    oa.append(integrate(C + h, (x, -3, 8)).subs(C, s[0]) if s else None)
print('ABLATION 7 (가): 필요(x=1 대칭만이면 예에 따라', oa, ')'); assert oa[0] != oa[1]
print('ABLATION 7 적분 상등식: 필요(빼면 k가 정해지지 않음)')

# ===== 8번 =====
f8 = 6*x**4 - 2*x**3 - 15*x**2 + a
assert factor(diff(f8, x)) == 6*x*(x + 1)*(4*x - 5)
assert factor(f8 - a) == x**2*(6*x**2 - 2*x - 15)
sols8 = []
for a_ in [R(j, 20) for j in range(1, 201)]:                    # 양수 a 전수(0.05 간격, 0~10)
    if maxval(f8.subs(a, a_), -a_/2, a_/2) == 2: sols8.append(a_)
assert sols8 == [2], sols8
for a_ in [R(j, 20) for j in range(1, 201)]:                    # 최댓값 ≥ f(0)=a
    assert maxval(f8.subs(a, a_), -a_/2, a_/2) >= a_
m8 = minval(f8.subs(a, 2), -1, 1); assert m8 == -9 and f8.subs({a: 2, x: -1}) == -5
ans8 = 2 - m8; assert ans8 == 11
w8a = 2 - f8.subs({a: 2, x: -1})                                 # 극솟값을 최솟값으로: 7
w8b = 2 - (6 - 2 - 15)                                           # 상수항 a 빠뜨림: 13
chk(8, ans8, [w8a, w8b])
print('ABLATION 8 최댓값 2: 필요(a를 정함)')
print('ABLATION 8 양수 a: 필요(구간이 되기 위한 조건)')
print('ABLATION 8 원문 단서 0<a≤4 꼴: 군더더기라 양수 a로 정리(최댓값 ≥ f(0)=a에서 a≤2가 나옴)')

assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [4, 2, 1, 3]
assert len(D1) >= 2, D1                                          # 공차 1 둘 이상
print('공차 1 문항:', D1)
print('ALL OK')
