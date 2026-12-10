# -*- coding: utf-8 -*-
# p2.py (26회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly, Function
x, t, k, c, D, C0, a, n = symbols('x t k c D C0 a n', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 3, 6: 1, 7: 4, 8: 2}                                        # 분담표 정답 목표
REF = {5: 'I14 후보_순위 5', 6: 'I17 학교식_예상 1', 7: 'I32 후보_순위 3', 8: 'I35 v3_추가 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['I14', 'I17', 'I32', 'I35']
for n_, it in IT.items():
    assert it['db_ref'] == REF[n_] and it['bunseok'] is False and it['effect'] == '같음'
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n_                                     # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert ('<br' not in full or n_ == 8) and '<div' not in full and '\n' not in full   # 8번(시험지 7번) (가): 긴 식을 둘째 줄로(2026-12-10 겹침 수정)
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '보기', '\\sqrt', '수직선', '속도', '넓이'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
# 머리 주석에 풀이 없음(정답 값이 주석에 나오지 않음)
head = [l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read().splitlines() if l.startswith('#')]
for v_ in ('25', '41/2', '18', '33'):
    assert all(v_ not in re.sub(r'\d+회|\d+–\d+번|[IJ]\d+|\d\.\d', '', l) for l in head), v_
# 장치 나눔(BRIEF): 5번만 xf 꼴, 7번만 두 관계식, 8번만 정적분(감싼 꼴)을 상수로
assert 'xf(x)' in IT[5]['body'] and all('xf(x)' not in (IT[m]['body'] + ''.join(v for _, v in IT[m].get('cond', []))) for m in (6, 7, 8))
assert [m for m in IT if 'cond' in IT[m] and len(IT[m]['cond']) == 2] == [6, 7, 8]
assert 'F(1)-F(0)' in IT[8]['cond'][0][1]
assert 'g(x+4)=g(x)\\)' in IT[6]['cond'][1][1]                         # 17번(J33)과 다른 순수 주기, 주기도 다름(4)
_f6 = IT[6]['body'] + ''.join(v for _, v in IT[6]['cond'])
assert '\\sum' not in _f6 and '\\int_{-6}^{8}' in _f6 and '[0,\\,2]' in _f6          # Σ 없음, 정적분 하나
assert not re.search(r'g\(x\+2\)|\[-1|\(-1|_\{-2\}|\^\{?5\}?', _f6)                      # 17번과 겹치던 주기 2 · 칸 [-1,1] · 끝 -2, 5 없음

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs, desc=False):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv, reverse=desc))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if {abs(v) for v in dd} == {1}: D1.append(no)
    body = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', body)}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
# I14: xf=∫₂ˣf+3x⁴−4x² → f=4x³−8x+C, x=2: 2f(2)=32 → C=0, f(3)=84
fA = 4*x**3 - 8*x + C0
idA = x*fA - integrate(fA.subs(x, t), (t, 2, x)) - 3*x**4 + 4*x**2
CA = solve(idA.subs(x, 2), C0); assert CA == [0] and expand(idA.subs(C0, 0)) == 0 and fA.subs({C0: 0, x: 3}) == 84
# I17: 한 주기 1, ∫₋₃²g = 2 + (1−1/6) = 17/6
assert 2 + (1 - R(1, 6)) == R(17, 6)
# I32: (x−1)g′=3x²+c → c=−3, g′=3x+3, f(1)=6=g(1) → g(2)=27/2
gB = R(3, 2)*x**2 + 3*x + D
DB = solve(gB.subs(x, 1) - 6, D)[0]; assert gB.subs({D: DB, x: 2}) == R(27, 2)
# I35: k=4+8k−2k² → k=4, f(2)=24
kr = solve(4 + 8*k - 2*k**2 - k, k); assert set(kr) == {4, R(-1, 2)}
assert (x**3 + 16*x - 16).subs(x, 2) == 24

# ===== 5번 =====
C5 = symbols('C5')
# 일반 다항식(차수 5까지)으로 전수: 항등식을 만족하는 f를 모두 구함
cs = symbols('a0:6'); fg = sum(cs[i]*x**i for i in range(6))
id5 = expand(x*fg - integrate((fg.subs(x, t) - 3*t**3 + 18*t**2), (t, 1, x)) + 2*x**3)   # xf = ∫₁ˣ{…}dt − 2x³
sol5 = solve(Poly(id5, x).all_coeffs(), cs, dict=True); assert len(sol5) == 1
f5 = expand(fg.subs(sol5[0])); assert f5 == -x**3 + 6*x**2 - 7, f5
crit = solve(diff(f5, x), x); assert sorted(crit) == [0, 4]
mx = [cc for cc in crit if diff(f5, x, 2).subs(x, cc) < 0]; assert mx == [4]
ans5 = f5.subs(x, 4); assert ans5 == 25
w5 = (-x**3 + 6*x**2 + C5).subs(C5, solve((-x**3 + 6*x**2 + C5).subs(x, 1), C5)[0]).subs(x, 4)   # f(1)=0으로 봄
assert w5 == 27
chk(5, ans5, [w5])
print('ABLATION 5 항등식의 아래끝 1(x=1 대입): 필요(f=-x^3+6x^2+C에서 C가 정해지는 유일한 조건)')
print('ABLATION 5 적분 밖 -2x^3: 필요(빼면 f(1)=0, C=-5, 극댓값 27로 바뀜)')

# ===== 6번 =====
# f는 [0,2]에서 연속이고 ∫₀²f=7/4인 임의의 함수: 서로 다른 f 네 개로 같은 값이 나오는지(유일성) 확인
def G6(fexpr, lo, hi):
    """주기 4인 g의 [lo,hi] 적분 (짝수 끝점): [m,m+2]가 [0,2](2f) 또는 [2,4](−2f(x−2)+3)에 대응"""
    assert lo % 2 == 0 and hi % 2 == 0
    tot = 0
    for m in range(lo, hi, 2):
        if m % 4 == 0: tot += integrate(2*fexpr, (x, 0, 2))
        else: tot += integrate(-2*fexpr.subs(x, x - 2) + 3, (x, 2, 4))
    return nsimplify(tot)
fams = [R(7, 8) + 0*x, x - R(1, 8), x**2 - R(11, 24), R(15, 8) - x]
vals = set()
for fe in fams:
    assert integrate(fe, (x, 0, 2)) == R(7, 4)
    assert G6(fe, 0, 4) == 6 and G6(fe, -4, 8) == 18    # 한 주기 적분은 f와 무관하게 6
    assert G6(fe, -6, -4) == R(5, 2)                    # 남는 [−6,−4] ↔ [2,4]
    vals.add(G6(fe, -6, 8))
assert len(vals) == 1
ans6 = vals.pop(); assert ans6 == R(41, 2)
# 수치 대조(주기 연장을 직접 만들어 적분)
import numpy as np
_X = np.linspace(-6, 8, 1400001); _T = np.mod(_X, 4)
for _f in (lambda u: u - 1/8, lambda u: u**2 - 11/24):
    _G = np.where(_T <= 2, 2*_f(_T), -2*_f(_T - 2) + 3)
    _I = np.trapezoid(_G, _X) if hasattr(np, 'trapezoid') else np.trapz(_G, _X)
    assert abs(_I - 20.5) < 1e-4, _I
w6a = R(7, 2)*6                                          # 길이 14 → 7/2 주기
w6b = 18 + 2*R(7, 4)                                     # [−6,−4]를 [0,2] 조각으로
chk(6, ans6, [w6a, w6b])
assert all(tok in IT[6]['sol'] for tok in (r'6-2\times\frac74=\frac52', r'18+\frac52=\frac{41}2', '[2,\\,4]'))
# 빼 보기: ∫f 조건을 빼면 값이 f에 따라 달라짐
kk = symbols('kk'); assert sp.simplify(24 - 2*kk - ans6) != 0
print('ABLATION 6 ∫f=7/4: 필요(빼면 값이 24−2∫f로 정해지지 않음, 예: f=x이면', 24 - 2*2, ')')
print('ABLATION 6 (나) 주기: 필요(빼면 [0,4) 밖에서 g가 정의되지 않음)')
print('ABLATION 6 (가) 조각 -2f(x-2)+3: 필요(상수 3 대신 2이면 한 주기 4, 값', 3*4 + 4 - R(7, 2), ')')
print('ABLATION 6 (가) 계수 2: 필요(두 조각의 계수가 1이면 값', 18 + 6 - R(7, 4), ')')

# ===== 7번 =====
gc = symbols('g0:5'); gg = sum(gc[i]*x**i for i in range(5))
c7 = symbols('c7')
fx = diff(gg, x) + 2*x**2 + c7                             # (가) 미분: f′=g″+4x → f=g′+2x²+c
eqs = Poly(expand(fx - x*diff(gg, x)), x).all_coeffs()      # (나) 미분: f+g=g+xg′ → f=xg′
sol7 = solve(eqs, list(gc[1:]) + [c7], dict=True); assert len(sol7) == 1
s7 = sol7[0]; assert s7[c7] == -2
g7 = expand(gg.subs(s7)); f7 = expand(x*diff(g7, x))
assert expand(g7 - gc[0] - x**2 - 2*x) == 0 and f7 == 2*x**2 + 2*x
D7 = solve(f7.subs(x, 2) - 2*g7.subs(x, 1), gc[0]); assert D7 == [3]
G7 = g7.subs(gc[0], 3)
# 조건 원식 확인: (나) d/dx[xg] = f+g, (가) f′ = g″ + 4x
assert expand(diff(x*G7, x) - (f7 + G7)) == 0 and expand(diff(f7, x) - diff(G7, x, 2) - 4*x) == 0
ans7 = G7.subs(x, 3); assert ans7 == 18
w7a = g7.subs(gc[0], solve(f7.subs(x, 1) - g7.subs(x, 1), gc[0])[0]).subs(x, 3)    # 원문 조건 f(1)=g(1)
w7b = g7.subs(gc[0], solve(f7.subs(x, 2) - g7.subs(x, 2), gc[0])[0]).subs(x, 3)    # f(2)=g(2)로 오독
assert (w7a, w7b) == (16, 19)
chk(7, ans7, [w7a, w7b])
print('ABLATION 7 f(2)=2g(1): 필요(빼면 g(3)=15+D로 정해지지 않음)')
print('ABLATION 7 (가): 필요(빼면 f=xg′만 남아 g가 정해지지 않음)')
print('ABLATION 7 (나): 필요(빼면 f=g′+2x²+c만 남아 g가 정해지지 않음)')

# ===== 8번 =====
f8 = 4*x**3 - 2*k*x - 4*k**2 + 1
kr8 = solve(integrate(f8, (x, 0, 1)) - k, k); assert set(kr8) == {R(1, 2), -1}
inc = []
for kv in kr8:
    fp = diff(f8.subs(k, kv), x)
    assert solve(diff(fp, x), x) == [0]                   # f′=12x²−2k의 최솟값은 x=0에서
    if fp.subs(x, 0) >= 0:
        inc.append(kv)
assert inc == [-1]
F8 = f8.subs(k, -1); assert expand(F8) == 4*x**3 + 2*x - 3
# F(1)−F(0)=∫₀¹f 확인 (부정적분 아무거나)
FF = integrate(F8, x) + 7; assert FF.subs(x, 1) - FF.subs(x, 0) == -1
ans8 = F8.subs(x, 2); assert ans8 == 33
w8 = f8.subs(k, R(1, 2)).subs(x, 2); assert w8 == 30
chk(8, ans8, [w8], desc=True)
print('ABLATION 8 (나) 증가: 필요(빼면 f(2)=33 또는 30)')
print('ABLATION 8 상수항 +1: 필요(빼면 k의 방정식 4k²+2k−1=0의 근이 무리수)')
assert solve(integrate(f8 - 1, (x, 0, 1)) - k, k)[0].is_rational is False

print('공차 1 선지:', D1)
print('ALL OK')
