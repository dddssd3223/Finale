# -*- coding: utf-8 -*-
# p2.py (24회 5·6·7·8번 재출제판) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성 · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, factor, limit, oo, Interval, S
x, a, b, c, q, k, n, C = symbols('x a b c q k n C', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 3, 7: 1, 8: 2}                                        # 분담표 정답 목표
REF = {5: 'I5 예상밖 1', 6: 'I22 학교식_예상 1', 7: 'J36 후보_순위 4', 8: 'M30 예상밖 1'}   # 8번은 note에 바꾼 이유
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[i]['key'] for i in (5, 6, 7, 8)] == ['I5', 'I22', 'J36', 'M30']
for i, it in IT.items():
    assert it['db_ref'] == REF[i] and it['bunseok'] is False and it['effect'] == '같음'
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it           # 그림·보기형 없음
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (i, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '보기', '\\sqrt', '수직선', '속도'):
        assert bad not in full, (i, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (i, mm)
assert [i for i in IT if 'cond' in IT[i]] == [7]                       # 상자는 원문이 상자인 7번만
assert [i for i in IT if '넓이' in IT[i]['body'] + ''.join(v for _, v in IT[i].get('cond', []))] == [7]   # 5–8번 넓이는 7번 하나
assert 'x^2f(x)' not in IT[5]['body'] and "f'" not in IT[5]['body']      # 5번: 곱의 미분 역방향 꼴 없음
assert 'log' not in IT[8]['body'] and '실근' not in IT[8]['body']        # 8번: 다항식 부등식만

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []; DESC = []
def chk(no, val, wrongs, desc=False):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[j + 1] - chv[j] for j in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv, reverse=desc))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if {abs(v) for v in dd} == {1}: D1.append(no)
    if desc: DESC.append(no)
    body = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', body)}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                 # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
# I5: G=x²f−2x⁶+3x⁵ → x²f′=12x⁵−15x⁴, f=3x⁴−5x³+C, G(1)=C−1=4 → f(2)=13 (②)
fI = 3*x**4 - 5*x**3 + C
GI = x**2*fI - 2*x**6 + 3*x**5
assert expand(diff(GI, x) - 2*x*fI) == 0
C0 = solve(GI.subs(x, 1) - 4, C)[0]; assert fI.subs({C: C0, x: 2}) == 13
# I22: f′=3(x+1)(x−2), ∫₋₂²f=0 → f(4)=18 (④)
fO = integrate(3*(x + 1)*(x - 2), x) + C
C0 = solve(integrate(fO, (x, -2, 2)), C)[0]; assert fO.subs({C: C0, x: 4}) == 18
# J36: f=x²+3x−3, f−f′=(x+3)(x−2) → 125/6 (④)
fJ = x**2 + 3*x - 3
assert limit((fJ - x**2)/x, x, oo) == 3 and integrate(diff(fJ, x) - fJ, (x, -3, 2)) == R(125, 6)
# M30: x²(3−x)<n on (0,3): 최댓값 4 (x=2, 구간 안) → n≥5
hM = x**2*(3 - x); assert solve(diff(hM, x), x) == [0, 2] and hM.subs(x, 2) == 4
print('원문 I5 13 · I22 18 · J36 125/6 · M30 5 OK')

# ===== 5번 =====
G = 5*x**6 - 8*x**5 + a*x**2
a0 = solve(G.subs(x, 1) - 17, a); assert a0 == [20]                        # a 유일
f5, rem = sp.div(diff(G, x), 2*x, x); assert rem == 0                       # f=G′/(2x) 다항식
assert expand(f5 - (15*x**4 - 20*x**3 + a)) == 0
f5 = f5.subs(a, 20); d5 = factor(diff(f5, x)); assert d5 == 60*x**2*(x - 1)
crit = solve(diff(f5, x), x); assert sorted(crit) == [0, 1]
def sign_change(fp, x0, e=R(1, 100)): return sp.sign(fp.subs(x, x0 - e)) != sp.sign(fp.subs(x, x0 + e))
ext = [x0 for x0 in crit if sign_change(diff(f5, x), x0)]; assert ext == [1]   # 극값은 x=1에서만
chk(5, f5.subs(x, 1), [f5.subs(x, 0)])
print('ABLATION 5 G(1)=17:', '필요(a가 정해지지 않아 극값 a−5가 정해지지 않음)')
print('ABLATION 5 정류점 판정(x=0을 버림):', f'필요(x=0도 극값으로 보면 {f5.subs(x, 0)} = 오답 ⑤)')

# ===== 6번 =====
f6 = integrate(3*(x + 3)*(x - 1), x) + C
eq = integrate(f6, (x, -1, 0)) - integrate(f6, (x, 1, 0))
assert expand(eq - integrate(f6, (x, -1, 1))) == 0                           # 등식 ⇔ ∫₋₁¹ f = 0
Cs = solve(eq, C); assert Cs == [-1]
f6 = f6.subs(C, -1); assert expand(f6 - (x**3 + 3*x**2 - 9*x - 1)) == 0
assert sorted(solve(diff(f6, x), x)) == [-3, 1]                             # 두 점 모두 실제 극값(단근)
w6 = (x**3 + 3*x**2 - 9*x + solve(2 + C, C)[0]).subs(x, 3)                   # ∫C dx를 C로
chk(6, f6.subs(x, 3), [w6])
# 위끝·아래끝을 그대로 두고 ∫₋₁⁰=∫₀¹로 읽으면 C가 소거되어 모순 → 다른 답으로 가는 길 없음
fC = x**3 + 3*x**2 - 9*x + C
assert sp.simplify(integrate(fC, (x, -1, 0)) - integrate(fC, (x, 0, 1))) != 0 and C not in sp.simplify(integrate(fC, (x, -1, 0)) - integrate(fC, (x, 0, 1))).free_symbols
print('ABLATION 6 정적분 등식:', '필요(C가 정해지지 않음)')
print('ABLATION 6 극값 위치 x=-3, x=1:', '필요(이차·일차항 계수가 정해지지 않음)')

# ===== 7번 =====
f7 = x**2 + a*x + q
assert limit((f7 - x**2)/x, x, oo) == a
dif = expand(f7 - diff(f7, x))                                              # f−f′ = x²+(a−2)x+q−a
axis = solve(diff(dif, x), x)[0]; assert sp.simplify(axis - (1 - a/2)) == 0
a7 = solve(axis - 4, a); assert a7 == [-6]                                  # (다) → a 유일
q7 = 1                                                                      # (나) 근의 곱 = 상수항
f7 = f7.subs({a: -6, q: q7}); rts = sorted(solve(f7 - diff(f7, x), x)); assert rts == [1, 7]
area = integrate(diff(f7, x) - f7, (x, 1, 7)); half = integrate(diff(f7, x) - f7, (x, 1, 4))
assert half*2 == area and all((diff(f7, x) - f7).subs(x, v) > 0 for v in (2, 4, 6))
# 이등분 직선은 하나뿐: 왼쪽 넓이는 k에 대하여 증가
Lk = integrate(diff(f7, x) - f7, (x, 1, k)); assert [r for r in solve(Lk - area/2, k) if 1 < r < 7] == [4]
chk(7, area, [half], desc=True)
assert sp.Rational(6**3, 12) == half                                        # 1/12 공식 오적용도 18
for qq in (-1, 2):                                                           # (나) 빼 보기
    g = (x**2 - 6*x + qq); rr = solve(g - diff(g, x), x); assert abs(integrate(diff(g, x) - g, (x, min(rr), max(rr)))) != 36
print('ABLATION 7 (가):', '필요(f의 차수·최고차항이 정해지지 않음)')
print('ABLATION 7 (나):', '필요(상수항 q에 따라 넓이가 달라짐)')
print('ABLATION 7 (다):', '필요(a가 정해지지 않음)')

# ===== 8번 =====
g8 = 2*x**3 - 15*x**2 + 36*x
assert expand(diff(g8, x) - 6*(x - 2)*(x - 3)) == 0
assert (g8.subs(x, 2), g8.subs(x, 3), g8.subs(x, 4), g8.subs(x, 0)) == (28, 27, 32, 0)
sup8 = sp.maximum(g8, x, Interval(0, 4)); assert sup8 == 32
assert solve(sp.Eq(g8, 32), x) == [4] or [r for r in sp.real_roots(g8 - 32) if 0 < r < 4] == []   # 32는 구간 안에서 나오지 않음
def ok8(nn):                                                                # (0,4)에서 g<nn 인가
    return sp.solveset(g8 >= nn, x, Interval.open(0, 4)) == S.EmptySet
ans8 = min(nn for nn in range(1, 60) if ok8(nn)); assert ok8(32) and not ok8(31)
chk(8, ans8, [sup8 + 1])
assert g8.subs(x, 2) + 1 == 29 and '29' not in IT[8]['choices']              # 극댓값만 본 값 29는 선지에 없음(기록)
closed = min(nn for nn in range(1, 60) if sp.solveset(g8 >= nn, x, Interval.Lopen(0, 4)) == S.EmptySet); assert closed == 33
print('ABLATION 8 열린 끝(x&lt;4):', f'필요(x≤4이면 {closed} = 오답 ③)')
print('ABLATION 8 구간 끝 4:', f'필요(0<x<3이면 {min(nn for nn in range(1, 60) if sp.solveset(g8 >= nn, x, Interval.open(0, 3)) == S.EmptySet)})')

print('공차 1 선지:', D1, '· 내림차순:', DESC)
print('ALL OK')
