# -*- coding: utf-8 -*-
# p2.py (25회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly, factor
x, t, a, b, c, p, q, K = symbols('x t a b c p q K', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 2, 7: 1, 8: 5}                                       # 분담표 정답 목표(7번은 회차 분포 맞추려 ①로, 2026-12-10)
REF = {5: 'M9 결합 1', 6: 'D17 후보_순위 3', 7: 'M12 후보_순위 4', 8: 'J20 학교식_예상 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['M9', 'D17', 'M12', 'J20']
for n_, it in IT.items():
    assert it['db_ref'] == REF[n_] and it['bunseok'] is False and it['effect'] == '같음'
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n_                                     # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert ('class="fig"' not in it['body'] or n_ == 8) and 'bogi' not in it and 'cond' not in it   # 그림·보기형·상자 없음
    full = it['body']
    assert '<br' not in full and ('<div' not in full or n_ == 8)
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '보기', '\\sqrt', '수직선', '속도', '최댓값과 최솟값의 합'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [8]              # 5–8번 넓이는 8번 하나
assert [n_ for n_ in IT if '실근' in IT[n_]['body']] == [7]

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
    body = it['body']
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', body)}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
# M9: h=x³−x²−x+6−a, x≥0 최솟값 h(1)=5−a → 5
hM = x**3 - x**2 - x + 6
assert sorted(solve(diff(hM, x), x)) == [R(-1, 3), 1] and hM.subs(x, 1) == 5 and hM.subs(x, 0) == 6
# D17: 3a+b=0, 2a+b=−2 → 극댓값 6
s0 = solve([3*a + b, 2*a + b + 2], [a, b]); fD = (a*x**3 + b*x + a).subs(s0); assert fD.subs(x, -1) == 6
# M12: h=x³+3x²−9x−14, −19<a<13, a>−14 → −13+12 = −1
hO = x**3 + 3*x**2 - 9*x - 14; assert hO.subs(x, -3) == 13 and hO.subs(x, 1) == -19
okO = [A for A in range(-40, 40) if -19 < A < 13 and 14 + A > 0]; assert max(okO) + min(okO) == -1
# J20: ∫₀ᵏ x²(x−2)(x−k)=0 → k=10/3
kk = symbols('kk', positive=True)
assert [z for z in solve(integrate(x**2*(x - 2)*(x - kk), (x, 0, kk)), kk) if z > 2] == [R(10, 3)]

# ===== 5번 =====
f5, g5 = x**3 - 5*x + 4, x**2 + a
h5 = expand(f5 - g5)                                                    # F'(x)
assert expand(diff(integrate((f5 - g5).subs(x, t), (t, 0, x)), x) - h5) == 0
assert expand(diff(h5, x) - (x + 1)*(3*x - 5)) == 0
def dec5(A):                                                           # x≤0에서 F'≤0 (격자 + 극대점 −1)
    hh = h5.subs(a, A); pts = [R(-i, 20) for i in range(0, 400)] + [R(-1)]
    return all(hh.subs(x, z) <= 0 for z in pts) and sp.limit(hh, x, -sp.oo) == -sp.oo
good5 = [A for A in [R(i, 4) for i in range(-40, 60)] if dec5(A)]
ans5 = min(good5); assert ans5 == 7 and not dec5(R(699, 100))
assert expand(h5.subs(a, 7) - (x + 1)**2*(x - 3)) == 0                  # a=7: x=−1에서만 0 → 감소
w5 = solve(h5.subs(x, 0), a)[0]; assert w5 == 4                         # 끝값 h(0)만 봄
chk(5, ans5, [w5])
print('ABLATION 5 x≤0: 필요(빼면 x→∞에서 F\'→∞라 감소하는 a가 없음)')
print('ABLATION 5 감소: 필요(증가로 두면 x→−∞에서 F\'→−∞라 a가 없음; 원문 방향이면 답이 바뀜)')

# ===== 6번 =====
f6 = a*x**3 + b*x + a
# 유일성: f'=3ax²+b의 두 근 ±s, 극대 α, 극소 β, α−β=4
sols6 = []
for sg in (1, -1):                                                      # a의 부호
    s_ = 2                                                              # |α−β|=2s=4
    alpha, beta = (s_, -s_) if sg < 0 else (-s_, s_)                    # a<0이면 극대가 오른쪽
    if alpha - beta != 4: continue
    for so in solve([diff(f6, x).subs(x, beta), f6.subs(x, beta) + 17], [a, b], dict=True):
        if sp.sign(so[a]) == sg: sols6.append((so, alpha))
assert len(sols6) == 1 and sols6[0][0] == {a: -1, b: 12}
F6 = f6.subs(sols6[0][0]); assert expand(diff(F6, x) + 3*(x + 2)*(x - 2)) == 0
assert diff(F6, x, 2).subs(x, 2) < 0 and diff(F6, x, 2).subs(x, -2) > 0 and F6.subs(x, -2) == -17
ans6 = F6.subs(x, 2); assert ans6 == 15
# 표준 그림(a>0, 극대 왼쪽)으로 α=−2를 잡으면 α−β=−4 모순, β=2로 두면 a=17/15 (선지 밖)
assert solve((f6.subs(b, -12*a)).subs(x, 2) + 17, a) == [R(17, 15)]
w6a = (8*a + 2*b).subs(sols6[0][0]); assert w6a == 16                   # 상수항 누락
w6b = 17                                                                 # −(극솟값)
chk(6, ans6, [w6a, w6b])
print('ABLATION 6 α−β=4: 필요(빼면 극점 위치가 정해지지 않아 a, b 미정)')
print('ABLATION 6 극솟값 −17: 필요(빼면 b=−12a만 남아 극댓값=−15a 미정)')

# ===== 7번 =====
h7 = x**3 + 3*x**2 - 24*x                                               # = −a
assert expand(x**3 + 4*x**2 - 24*x - (x**2 - a) - (h7 + a)) == 0
assert expand(diff(h7, x) - 3*(x + 4)*(x - 2)) == 0 and h7.subs(x, -4) == 80 and h7.subs(x, 2) == -28
def ok7(A):                                                             # 전수: 실근을 직접 구함
    rr = Poly(h7 + A, x).real_roots(); ds = set(rr)
    if len(ds) != 3: return False
    return sp.prod(list(ds)) < 0
good7 = [A for A in range(-100, 100) if len(set(Poly(h7 + A, x).real_roots())) == 3]   # 서로 다른 세 실근인 정수 a (전수)
assert good7 == list(range(-79, 28))
prod7 = {A: sp.prod(Poly(h7 + A, x).real_roots()) for A in good7}      # 실근을 직접 곱함
assert all(sp.simplify(prod7[A] + A) == 0 for A in (-79, -40, 0, 27))  # 곱 = −a
ans7 = max(-A for A in good7)
assert ans7 == 79 and [A for A in good7 if -A == ans7] == [-79]         # 최댓값을 주는 a는 하나
assert len(set(Poly(h7 - 80, x).real_roots())) == 2                     # 경계 a=−80: 서로 다른 실근 둘
w7 = 80                                                                 # 경계 a=−80 포함
assert max(good7) == 27                                                 # 곱=a로 본 습관(선지 밖)
chk(7, ans7, [w7])
assert '개수' not in IT[7]['body'] and '합' not in IT[7]['body']         # 묻는 값 하나(18번과 꼴 다름)
print('ABLATION 7 서로 다른 세 실근: 필요(빼면 a에 제한이 없어 곱 −a의 최댓값이 없음)')
print('ABLATION 7 정수 a: 필요(빼면 −a<80이라 최댓값이 없음)')

# ===== 8번 =====
A8 = symbols('A8', real=True)
y8 = x**4 - A8*x**3 + 15*x**2
assert expand(y8 - x**2*(x**2 - A8*x + 15)) == 0
cand8 = []
for aa in [R(i, 10) for i in range(-150, 151) if i != 0]:
    rr = sorted(set(Poly(y8.subs(A8, aa), x).real_roots()))
    if len(rr) != 3: continue                                           # 0(중근)과 서로 다른 두 실근 → 두 부분
    pts = rr
    areas = [abs(integrate(y8.subs(A8, aa), (x, pts[i], pts[i + 1]))) for i in range(2)]
    if sp.simplify(areas[0] - areas[1]) == 0: cand8.append(aa)
assert cand8 == [-8, 8]                                                 # 단서 a>0이 −8을 버림
ans8 = [z for z in cand8 if z > 0][0]; assert ans8 == 8
rt8 = sorted(Poly(y8.subs(A8, 8), x).real_roots()); assert rt8 == [0, 0, 3, 5]
assert integrate(y8.subs(A8, 8), (x, 0, 3)) == -integrate(y8.subs(A8, 8), (x, 3, 5)) == R(108, 5)
# 연립 경로: 4q²−5aq+100=0, q²−aq+15=0
assert solve([4*q**2 - 5*A8*q + 100, q**2 - A8*q + 15], [q, A8], dict=True) and {(5, 8), (-5, -8)} == {(d[q], d[A8]) for d in solve([4*q**2 - 5*A8*q + 100, q**2 - A8*q + 15], [q, A8], dict=True) if d[q].is_real}
w8 = 5                                                                  # 큰 근 q
chk(8, ans8, [w8])
print('ABLATION 8 (단, a>0): 필요(빼면 a=−8도 답)')
print('ABLATION 8 15x²의 계수: 필요(계수가 다르면 a가 달라짐, 예 x²항 계수 c이면 a=8√(c/15))')
assert sp.simplify(sp.sqrt(R(64, 15)*15) - 8) == 0

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [4, 2, 1, 5]
print('공차 1 문항:', D1)
assert D1 == [5, 6, 7, 8]
print('ALL OK')
