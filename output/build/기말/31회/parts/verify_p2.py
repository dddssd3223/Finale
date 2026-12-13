# -*- coding: utf-8 -*-
# p2.py (31회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
from fractions import Fraction
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor
x, t, a, b, p, q = symbols('x t a b p q', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 2, 7: 1, 8: 4}            # 분담표 ⑤ ② ① ④
KEY = {5: ('D56', 'D56 결합 2'), 6: ('J11', 'J11 학교식_예상 1'), 7: ('I31', 'I31 후보_순위 3'), 8: ('I42', 'I42 v3_추가 1')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', []))
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '속한', '그림', '모든 값', '중근', '부등식', '실근', '개수',
                '수직선', '속도', '주기', '|', '좌극한', '우극한', '\\lim'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 배치: 넓이·접선은 6번 하나, 상자는 7번 하나, 위끝 x 정적분(정적분으로 정의된 함수)은 8번 하나
assert [n for n in IT if '넓이' in text(n)] == [6] and [n for n in IT if '접선' in text(n)] == [6]
assert [n for n in IT if IT[n].get('cond')] == [7]
assert [n for n in IT if re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x', text(n))] == [8]

def num(v):
    v = v.strip(); m = re.fullmatch(r'(-?)\\dfrac\{(\d+)\}\{(\d+)\}', v)
    return (-1 if m[1] else 1)*Rational(int(m[2]), int(m[3])) if m else sp.Integer(v)

def body_nums(no):
    s_ = re.sub(r'\^\{?\d+\}?', '', text(no))
    return {abs(sp.Integer(n)) for n in re.findall(r'\d+', s_)}          # 부호 없이 견줌

def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 =====
def solve56(pos, M):
    f = x**3 + a*x**2 - 9*x + b
    sa = solve(diff(f, x).subs(x, pos), a); assert len(sa) == 1
    f1 = f.subs(a, sa[0]); cr = solve(diff(f1, x), x)
    other = [r for r in cr if r != pos]; assert len(other) == 1
    assert diff(f1, x, 2).subs(x, pos) > 0 and diff(f1, x, 2).subs(x, other[0]) < 0             # pos 극소, 다른 점 극대
    sb = solve(f1.subs(x, other[0]) - M, b); assert len(sb) == 1
    return sa[0], sb[0], other[0]
assert solve56(1, 28) == (3, 1, -3)                                                                # 원문 D56: a+b=4
a5, b5, xm = solve56(3, 13); assert (a5, b5, xm) == (-3, 8, -1)
val5 = (x**3 + a5*x**2 - 9*x + b5).subs(x, 3); assert val5 == -19                              # 극솟값 f(3)
f5 = x**3 - 3*x**2 - 9*x + b
assert expand(diff(f5, x) - 3*(x + 1)*(x - 3)) == 0 and f5.subs(x, -1) == 5 + b
w5 = f5.subs({x: 3, b: solve(1 - 3 + 9 + b - 13, b)[0]}); assert w5 == -21                                           # (-1)^3을 1로
chk(5, val5, [w5], 1)
fa = x**3 + a*x**2 - 9*x + b
assert solve([diff(fa, x).subs(x, -1), fa.subs(x, -1) - 13], [a, b], dict=True) == [{a: -3, b: 8}]  # 극대점 쪽에서 풀어도 같은 답(유일)
print('ABLATION 5 x=3에서 극소: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 5 극댓값 13: 필요(빼면 b가 정해지지 않아 극솟값 -27+b)')

# ===== 6번 =====
def tangent_area(c, px):
    m = diff(c, x).subs(x, px); line = m*(x - px) + c.subs(x, px)
    d = factor(line - c); rs = sorted(set(solve(line - c, x)))
    assert len(rs) == 2
    return line, d, rs, abs(integrate(line - c, (x, rs[0], rs[1])))      # 접점이 중근이라 사이에서 부호가 바뀌지 않음
c6 = -x**3 + 2*x**2 + 3*x
lo, do, ro, Ao = tangent_area(c6, 1); assert expand(lo - 4*x) == 0 and Ao == Rational(1, 12) and c6.subs(x, 1) == 4   # 원문 J11
assert c6.subs(x, 2) == 6                                                                           # 점 (2, 6)이 곡선 위
l6, d6, r6, A6 = tangent_area(c6, 2)
assert expand(l6 - (-x + 8)) == 0 and expand(d6 - (x - 2)**2*(x + 2)) == 0 and r6 == [-2, 2]
assert all((l6 - c6).subs(x, v) > 0 for v in (-1, 0, 1))
assert A6 == Rational(64, 3) == 2*integrate(8 - 2*x**2, (x, 0, 2))
w6 = 2*(16 - Rational(8, 3)); assert w6 == Rational(80, 3)                                          # 2x^2 적분에서 계수 2 빠뜨림
G6 = x**4/4 - 2*x**3/3 - 2*x**2 + 8*x; assert expand(diff(G6, x) - (l6 - c6)) == 0
w6b = G6.subs(x, 2) - (G6.subs(x, -2) - 8); assert w6b == Rational(88, 3)                           # x=-2에서 x^4/4을 -4로
chk(6, A6, [w6, w6b], Rational(8, 3))
assert tangent_area(c6, 0)[3] == Rational(4, 3)                                                     # 접점이 다르면 넓이가 다름(N제 74와도 다름)
print('ABLATION 6 접점 (2, 6): 필요(빼면 직선이 정해지지 않음. 접점 x=0이면 4/3, x=1이면 1/12)')

# ===== 7번 =====
c3, c1 = symbols('c3 c1', real=True)
fg = x**4 + c3*x**3 + p*x**2 + c1*x + q
al = symbols('alpha', real=True)
cond_a = expand(integrate(diff(fg, x), (x, -al, al)))                                               # = 2 c3 α^3 + 2 c1 α
assert sp.Poly(cond_a, al).all_coeffs() == [2*c3, 0, 2*c1, 0]
fe = fg.subs({c3: 0, c1: 0})
def solve31(ev):
    s = solve([diff(fe, x).subs(x, 1), fe.subs(x, 1) - ev], [p, q], dict=True); assert len(s) == 1
    return fe.subs(s[0])
assert 30*integrate(solve31(0), (x, -1, 1)) == 32                                                   # 원문 I31
f7 = solve31(-1); assert expand(f7 - (x**4 - 2*x**2)) == 0
assert diff(f7, x, 2).subs(x, 1) != 0                                                               # x=1에서 실제로 극값
val7 = 30*integrate(f7, (x, -1, 1)); assert val7 == -28
w7a = 30*integrate(f7, (x, 0, 1)); w7b = 60*(Rational(2, 3) - Rational(1, 5)); assert (w7a, w7b) == (-14, 28)
chk(7, val7, [w7a, w7b], 14)
# 조건 빼 보기
fo = fg.subs({c3: 1, c1: symbols('k1')})                                                            # (가)를 빼면: 홀수 차 항이 남아도 (나)를 만족시키는 f가 많음
so = solve([diff(fo, x).subs(x, 1), fo.subs(x, 1) + 1], [p, q], dict=True)[0]
assert (30*integrate(fo.subs(so), (x, -1, 1))).has(symbols('k1'))
print('ABLATION 7 (가): 필요(빼면 홀수 차 항의 계수에 따라 값이 달라짐)')
assert (30*integrate(fe.subs(solve([fe.subs(x, 1) + 1], [q], dict=True)[0]), (x, -1, 1))).has(p)
print('ABLATION 7 (나) x=1에서 극값: 필요(빼면 p가 남음)')
assert (30*integrate(fe.subs(p, -2), (x, -1, 1))).has(q)
print('ABLATION 7 (나) 극값 -1: 필요(빼면 q가 남음)')
print('ABLATION 7 최고차항의 계수 1: 필요(빼면 계수가 남음)')

# ===== 8번 =====
def gmin(A, B, C, lo):                                                                              # f = A x^2 + B (x<=1), C x (x>1), g = ∫_lo^x t f(t) dt
    assert A > 0 and B > 0 and C > 0                                                                # f>0 → g'=xf의 부호는 x의 부호
    return integrate(t*(A*t**2 + B), (t, lo, 0))
assert gmin(1, 1, 2, -1) == Rational(-3, 4)                                                         # 원문 I42의 최솟값 g(0)
val8 = gmin(4, 4, 8, -1); assert val8 == -3
# 전 구간에서 g의 식을 세워 최솟값이 g(0)임을 직접 확인
gL = integrate(t*(4*t**2 + 4), (t, -1, x)); assert expand(gL - (x**4 + 2*x**2 - 3)) == 0            # x<=1
gR = gL.subs(x, 1) + integrate(8*t**2, (t, 1, x))                                                   # x>1
assert gL.subs(x, 1) == 0 and sp.simplify(diff(gR, x) - 8*x**2) == 0
assert solve(diff(gL, x), x) == [0] and sp.minimum(gL, x, sp.Interval(-sp.oo, 1)) == -3 and gR.subs(x, 1) >= -3
w8 = (t**4 + 4*t**2).subs(t, 0) - (t**4 + 4*t**2).subs(t, -1); assert w8 == -5                      # 4t → 4t^2
chk(8, val8, [w8], 1)
gRn = gL.subs(x, 1) + integrate(-8*t**2, (t, 1, x)); assert sp.limit(gRn, x, sp.oo) == -sp.oo
print('ABLATION 8 x>1 조각 8x: 필요(이 조각이 음수이면 g가 끝없이 작아져 최솟값이 없음)')
print('ABLATION 8 x<=1 조각 4x^2+4: 필요(g(0)의 값을 정함)')
print('ABLATION 8 아래끝 -1: 필요(아래끝이 -2이면 최솟값 -24)')
assert integrate(t*(4*t**2 + 4), (t, -2, 0)) == -24
print('ALL OK')
