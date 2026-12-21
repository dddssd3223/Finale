# -*- coding: utf-8 -*-
# p2.py (24회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly, factor
x, t, s, a, b, c, d, p, q, k, n = symbols('x t s a b c d p q k n', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 3, 7: 1, 8: 2}                                       # 분담표 정답 목표
REF = {5: 'I5 예상밖 1', 6: 'I22 학교식_예상 1', 7: 'J36 후보_순위 4', 8: 'M30 학교식_예상 2'}   # 8번은 note에 바꾼 이유
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['I5', 'I22', 'J36', 'M30']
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
    assert '<br' not in full and '<div' not in full and '\n' not in full
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '보기', '\\sqrt', '수직선', '속도'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
assert [n_ for n_ in IT if 'cond' in IT[n_]] == [7]                    # 상자는 원문이 상자인 7번만
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [7]              # 5–8번 넓이는 7번 하나
assert '{x' not in IT[5]['body'] and '\\{' not in IT[5]['body']          # 5번: 곱의 미분 역방향 꼴 없음
assert 'x^2f(x)' not in IT[5]['body'] and "xf'" not in IT[5]['body']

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
# I5: G=x²f−2x⁶+3x⁵ → x²f′=12x⁵−15x⁴, f=3x⁴−5x³+C, G(1)=C−1=4 → f(2)=13
C0 = symbols('C0')
fI = 3*x**4 - 5*x**3 + C0
GI = x**2*fI - 2*x**6 + 3*x**5
assert expand(diff(GI, x) - 2*x*fI) == 0
CI = solve(GI.subs(x, 1) - 4, C0)[0]; assert fI.subs({C0: CI, x: 2}) == 13
# I22: f′=3(x+1)(x−2), ∫₋₂²f=0 → C=2, f(4)=18
fJ = integrate(3*(x + 1)*(x - 2), x) + C0
CJ = solve(integrate(fJ, (x, -2, 2)), C0)[0]; assert CJ == 2 and fJ.subs({C0: CJ, x: 4}) == 18
# J36: f=x²+3x−3, f−f′=(x+3)(x−2) → 125/6
fK = x**2 + 3*x - 3
assert expand(fK - diff(fK, x) - (x - 2)*(x + 3)) == 0 and integrate(diff(fK, x) - fK, (x, -3, 2)) == R(125, 6)
# M30: x²(3−x)<n on (0,3) → 최댓값 4(x=2, 내부 도달) → n≥5
hM = x**2*(3 - x); assert solve(diff(hM, x), x) == [0, 2] and hM.subs(x, 2) == 4
nmin = min(N for N in range(1, 10) if all(hM.subs(x, R(i, 1000)) < N for i in range(1, 3000)) and hM.subs(x, 2) < N); assert nmin == 5

# ===== 5번 =====
G5 = x**6 - 8*x**5 + 24*x**4 - 32*x**3 + a*x**2
f5 = sp.cancel(diff(G5, x)/(2*x))
f5 = expand(f5); assert f5 == 3*x**4 - 20*x**3 + 48*x**2 - 48*x + a
assert expand(diff(G5, x) - 2*x*f5) == 0
fp5 = diff(f5, x); assert expand(fp5 - 12*(x - 1)*(x - 2)**2) == 0
# 극값 판정: 정류점 1, 2 중 부호가 바뀌는 점만
ext = []
for c0 in (1, 2):
    lft, rgt = diff(f5, x).subs(x, c0 - R(1, 10)), diff(f5, x).subs(x, c0 + R(1, 10))
    if lft*rgt < 0: ext.append(c0)
assert ext == [1]
a5 = solve(f5.subs(x, 1) - 5, a); assert a5 == [22]
ans5 = a5[0]
# 극값이 5인 a는 22 하나(극값은 x=1에서만)
w5 = solve(f5.subs(x, 2) - 5, a)[0]; assert w5 == 21                  # x=2도 극값으로 봄
chk(5, ans5, [w5])
print('ABLATION 5 극값이 5: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 5 2xf의 부정적분: 필요(빼면 f와 G의 관계가 없어 극값 조건을 쓸 수 없음)')

# ===== 6번 =====
f6g = x**3 + b*x**2 + c*x + d
I6 = expand(integrate(f6g, (x, -t, t)))
assert I6 == expand(R(2, 3)*b*t**3 + 2*d*t)                            # 홀수차항 소거
sol6 = solve(Poly(I6 - (-4*t**3 + 4*t), t).all_coeffs(), [b, d], dict=True); assert sol6 == [{b: -6, d: 2}]
c6 = solve(diff(f6g, x).subs(x, 1).subs(sol6[0]), c); assert c6 == [9]
F6 = f6g.subs(sol6[0]).subs(c, 9); assert expand(diff(F6, x) - 3*(x - 1)*(x - 3)) == 0   # x=1에서 실제로 극값
assert all(integrate(F6, (x, -tt, tt)) == -4*tt**3 + 4*tt for tt in range(-4, 5))
ans6 = F6.subs(x, 4); assert ans6 == 6
# 오답: ∫d dx = dt로 써서 d=4
w6 = F6.subs(x, 4) - 2 + 4; assert w6 == 8
chk(6, ans6, [w6])
fa6 = x**3 - 6*x**2 + c*x + 2                                           # 극값 조건만 빼면 c 미정
print('ABLATION 6 x=1에서 극값: 필요(빼면 f(4)=', expand(fa6.subs(x, 4)), '로 정해지지 않음)')
print('ABLATION 6 적분 항등식: 필요(빼면 b, d가 정해지지 않음, f(4)=', expand((x**3 + b*x**2 + (-3 - 2*b)*x + d).subs(x, 4)), ')')

# ===== 7번 =====
f7 = x**2 + p*x + q
assert sp.limit((f7 - x**2)/x, x, sp.oo) == p
q7 = 2                                                                  # (나) 근과 계수: 근의 곱 = q
p7 = solve(p - f7.subs({x: 2, q: q7}), p); assert p7 == [-6]
F7 = f7.subs({p: -6, q: 2}); D7 = expand(F7 - diff(F7, x)); assert D7 == x**2 - 8*x + 8
r7 = sorted(solve(D7, x), key=lambda z: float(z)); assert len(r7) == 2 and all(not z.is_rational for z in r7)
assert sp.Poly(F7, x).all_coeffs()[-1] == 2 and len(sp.real_roots(Poly(F7, x))) == 2
tot = integrate(-D7, (x, r7[0], r7[1]))
kk = symbols('kk', real=True)
ks = [z for z in solve(sp.simplify(integrate(-D7, (x, r7[0], kk)) - tot/2), kk) if z.is_real and r7[0] < z < r7[1]]
assert ks == [4]
ans7 = ks[0]
# 오답: f의 축 x=3 / 근의 곱을 −q로 → q=−2
w7a = solve(diff(F7, x), x)[0]; assert w7a == 3
pw = solve(p - f7.subs({x: 2, q: -2}), p)[0]; assert pw == -2
Dw = expand(f7.subs({p: pw, q: -2}) - diff(f7.subs({p: pw, q: -2}), x)); assert expand(Dw - x*(x - 4)) == 0
w7b = R(0 + 4, 2); assert w7b == 2
chk(7, ans7, [w7a, w7b], desc=True)
# 빼 보기: (가)만 / (나)만
print('ABLATION 7 (나): 필요(빼면 p=-4-q, k=1-p/2=3+q/2로 q에 따라 달라짐)'); assert sp.simplify(1 - (-4 - q)/2 - (3 + q/2)) == 0
print('ABLATION 7 (가): 필요(빼면 q=2만 정해지고 p 미정, k=1-p/2)')
print('ABLATION 7 (가)의 자기참조 f(2): 필요(상수 극한값이면 k가 (나)와 무관해 (나)가 군더더기)')

# ===== 8번 =====
f8 = 2*x**3 - 9*x**2 + 12*x - 5
assert expand(f8 - (x - 1)**2*(2*x - 5)) == 0
assert expand(diff(f8, x) - 6*(x - 1)*(x - 2)) == 0 and f8.subs(x, 1) == 0 and f8.subs(x, 2) == -1
def okA(A):                                                            # (0, A)의 모든 x에서 f<0 (격자 + 극댓값 점)
    pts = [A*R(i, 400) for i in range(1, 400)] + ([R(1)] if 0 < 1 < A else [])
    return all(f8.subs(x, z) < 0 for z in pts)
cands = [R(i, 20) for i in range(1, 80)]
good8 = [A for A in cands if okA(A)]
ans8 = max(good8); assert ans8 == 1 and all(A <= 1 for A in good8) and not okA(R(101, 100))
w8 = solve(2*x - 5, x)[0]; assert w8 == R(5, 2)                         # (x−1)² 무시
chk(8, ans8, [w8])
print('ABLATION 8 엄격 부등식 f<0: 필요(f≤0이면 최댓값', R(5, 2), ')')
print('ABLATION 8 왼쪽 끝 0: 필요(정의역이 (1, a)이면 최댓값', R(5, 2), ')')

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [4, 3, 1, 2]
print('공차 1 문항:', D1)
assert D1 == [5, 6, 7]
print('ALL OK')
