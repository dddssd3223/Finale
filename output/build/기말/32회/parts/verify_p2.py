# -*- coding: utf-8 -*-
# p2.py (32회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor
x, t, a, b, p, q, C = symbols('x t a b p q C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 3, 7: 5, 8: 2}            # 분담표 ④ ③ ⑤ ②
KEY = {5: ('J7', 'J7 후보_순위 4'), 6: ('I30', 'I30 후보_순위 4'), 7: ('M29', 'M29 후보_순위 3'), 8: ('J30', 'J30 후보_순위 4')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', [])) + IT[n].get('after', '')
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '속한', '그림', '모든 값', '값의 합', '중근', '부등식', '실근', '주기', '|', '거리'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 배치: 넓이 5번 하나, 접선·개수 7번 하나, 수직선 운동 8번 하나, 상자는 5·6번(원문 그대로)
assert [n for n in IT if '넓이' in text(n)] == [5] and [n for n in IT if '접선' in text(n)] == [7]
assert [n for n in IT if '수직선' in text(n)] == [8] and [n for n in IT if IT[n].get('cond')] == [5, 6]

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

# ===== 5번 (J7) =====
def solve_j7(c2, c1, f0, L):                       # f' = c2 x^2 + c1 x + a, lim (f(x)-f0)/x = L
    f = integrate(c2*x**2 + c1*x + a, x) + C
    s = solve([f.subs(x, 0) - f0, diff(f, x).subs(x, 0) - L], [a, C], dict=True); assert len(s) == 1
    f = f.subs(s[0]); rs = sorted(set(solve(f, x)))
    S = sum(abs(integrate(f, (x, rs[i], rs[i + 1]))) for i in range(len(rs) - 1))
    return s[0][a], sp.factor(f), rs, S
ao, fo, ro, So = solve_j7(3, -2, 1, -1); assert (ao, ro, 30*So) == (-1, [-1, 1], 40)             # 원문 J7
a5, f5, r5, S5 = solve_j7(6, -4, 2, -2)
assert a5 == -2 and expand(f5 - 2*(x - 1)**2*(x + 1)) == 0 and r5 == [-1, 1] and S5 == Rational(8, 3)
assert all(f5.subs(x, v) > 0 for v in (Rational(-1, 2), 0, Rational(1, 2)))
assert sp.limit((f5 - 2)/x, x, 0) == -2
assert S5 == 2*integrate(2 - 2*x**2, (x, 0, 1))
w5a = 3*integrate(2 - 2*x**2, (x, 0, 1)); w5b = 3*2*(2 - Rational(1, 3)); assert (w5a, w5b) == (4, 10)
chk(5, 3*S5, [w5a, w5b], 2)
fg = 2*x**3 - 2*x**2 + a*x + C
assert sp.limit((fg.subs(C, 2) - 2)/x, x, 0) == a                                                  # 극한값이 a를 정함
def nreal(e): return len(set(sp.real_roots(sp.Poly(e, x))))
assert nreal(fg.subs({a: -2, C: 2})) == 2 and nreal(fg.subs({a: -2, C: 1})) == 3 and nreal(fg.subs({a: -1, C: 2})) == 1   # f(0)·극한값이 다르면 x축에 접하지 않음
print('ABLATION 5 (나) f(0)=2: 필요(f(0)이 다르면 x축에 접하지 않아 넓이가 달라짐)')
print('ABLATION 5 (나) 극한값 -2: 필요(a가 정해지지 않음. 극한값이 -1이면 넓이가 달라짐)')
assert nreal(3*x**3/3 - 2*x**2 - 2*x + 2) != 2 or integrate(x**3 - 2*x**2 - 2*x + 2, (x, -1, 1)) != S5
print('ABLATION 5 (가) 계수: 필요(f의 삼차·이차항을 정함)')

# ===== 6번 (I30) =====
def solve_i30(k, R, lead=1):                       # ∫_{-1}^{1} (x+k)^2 f = R, f = lead x^3 + c2 x^2 + p x + c0
    c2, c0 = symbols('c2 c0', real=True)
    fgen = lead*x**3 + c2*x**2 + p*x + c0
    odd = sp.Poly(expand(fgen.subs(x, -x) + fgen), x).all_coeffs()          # f(-x) = -f(x)
    so = solve(odd, [c2, c0], dict=True); assert so == [{c2: 0, c0: 0}]
    f = fgen.subs(so[0])
    sp_ = solve(integrate((x + k)**2*f, (x, -1, 1)) - R, p); assert len(sp_) == 1
    f = f.subs(p, sp_[0])
    return sp_[0], integrate(sp.cancel(f/x), (x, 1, 2))
assert solve_i30(5, 64) == (9, Rational(34, 3))                                                    # 원문 I30
p6, val6 = solve_i30(-5, 36); assert (p6, val6) == (-6, Rational(-11, 3))
assert expand(integrate((x - 5)**2*(x**3 + p*x), (x, -1, 1)) - (-4 - Rational(20, 3)*p)) == 0
w6 = Rational(8, 3) - 6; assert w6 == Rational(-10, 3)
chk(6, val6, [w6], Rational(1, 3))
c2s = symbols('c2s')
assert integrate((x - 5)**2*(x**3 + c2s*x**2 + p*x), (x, -1, 1)).has(c2s)
print('ABLATION 6 (가): 필요(빼면 이차항·상수항이 남아 p가 정해지지 않음)')
print('ABLATION 6 (나): 필요(빼면 p가 남음: 값은 7/3+p)')
assert solve_i30(-5, 36, lead=2)[1] != val6
print('ABLATION 6 최고차항의 계수 1: 필요(계수가 2이면 값이 달라짐)')

# ===== 7번 (M29) =====
def disc(curve, px):                               # 점 (px, a)에서 그은 접선의 개수가 바뀌는 a
    g = expand(curve.subs(x, t) + diff(curve, x).subs(x, t)*(px - t))
    cr = solve(diff(g, t), t); assert len(cr) == 2 and all(c.is_real for c in cr)
    vals = sorted(g.subs(t, c) for c in cr)
    def cnt(av): return len(set(sp.real_roots(sp.Poly(g - av, t))))
    lo, hi = vals
    assert cnt(lo - 1) == 1 and cnt(lo) == 2 and cnt((lo + hi)/2) == 3 and cnt(hi) == 2 and cnt(hi + 1) == 1
    return g, vals
go, vo = disc(x**3 - x, 1); assert vo == [-1, 0] and sum(vo) == -1                                 # 원문 M29
g7, v7 = disc(x**3 - 4*x, 1)
assert expand(g7 - (-2*t**3 + 3*t**2 - 4)) == 0 and v7 == [-4, -3]
assert factor(diff(g7, t)) == -6*t*(t - 1)
# 삼차곡선은 서로 다른 두 점에서 같은 접선을 갖지 않음(접점이 다르면 접선이 다름)
s1, s2 = symbols('s1 s2', real=True); c7 = x**3 - 4*x
same = solve([diff(c7, x).subs(x, s1) - diff(c7, x).subs(x, s2),
              (c7.subs(x, s1) - s1*diff(c7, x).subs(x, s1)) - (c7.subs(x, s2) - s2*diff(c7, x).subs(x, s2))], [s1, s2], dict=True)
assert all(sp.simplify(d.get(s1, s1) - d.get(s2, s2)) == 0 for d in same)
chk(7, max(v7), [min(v7)], 1)
assert disc(x**3 - x, 1)[1][1] != max(v7) and disc(x**3 - 4*x, -1)[1][1] != max(v7) and disc(x**3 - 4*x, 2)[1] == [-8, 0]
print('ABLATION 7 곡선 y=x^3-4x: 필요(y=x^3-x이면 최댓값 0)')
print('ABLATION 7 점의 x좌표 1: 필요(-1이면 4, 2이면 0)')
print('ABLATION 7 최댓값: 필요(불연속인 값이 -4, -3 둘이라 어느 쪽인지 정해야 함)')

# ===== 8번 (J30) =====
def solve_j30(v, T):
    cr = [c for c in solve(diff(v, t), t) if c != 0]; assert len(cr) == 1          # t>0 쪽 극소점
    vmin = factor(v.subs(t, cr[0]))
    rng = sp.solve_univariate_inequality(vmin >= 0, a, relational=False).intersect(sp.Interval.open(0, sp.oo))
    pos = expand(integrate(v, (t, 0, T)))
    return cr[0], vmin, rng, pos, sp.maximum(pos, a, rng)
co, mo, ro_, po, Mo = solve_j30(t**3/3 - a*t**2 + 3*a, 2)
assert co == 2*a and ro_ == sp.Interval.Lopen(0, Rational(3, 2)) and Mo == Rational(19, 3)        # 원문 J30
v8 = 4*t**3 - 6*a*t**2 + 8*a
c8, m8, r8, p8, M8 = solve_j30(v8, 1)
assert c8 == a and expand(m8 - (-2*a*(a**2 - 4))) == 0 and r8 == sp.Interval.Lopen(0, 2) and expand(p8 - (6*a + 1)) == 0 and M8 == 13
assert v8.subs(t, 0) == 8*a
assert factor(v8.subs(a, 2)) == 4*(t - 2)**2*(t + 1)                                               # a=2: t=2에서 멈추지만 방향은 그대로
for av in (Rational(1, 2), 1, 2):                                                                   # 범위 안: t>=0에서 v>=0
    assert sp.minimum(v8.subs(a, av), t, sp.Interval(0, sp.oo)) >= 0
assert sp.minimum(v8.subs(a, Rational(21, 10)), t, sp.Interval(0, sp.oo)) < 0                      # 범위 밖: 방향을 바꿈
w8a = (1 - 3*a + 8*a).subs(a, 2); w8b = (1 + 8*a).subs(a, 2); assert (w8a, w8b) == (11, 17)
chk(8, M8, [w8a, w8b], 2)
assert expand(integrate(v8, (t, 0, 2))) == 16                                                       # t=2에서의 위치는 a와 무관
print('ABLATION 8 방향을 바꾸지 않음: 필요(빼면 a에 제한이 없어 6a+1의 최댓값이 없음)')
assert solve_j30(4*t**3 - 6*a*t**2 + 2*a, 1)[4] != M8
print('ABLATION 8 상수항 8a: 필요(2a이면 범위·위치식이 달라짐)')
print('ABLATION 8 시각 t=1: 필요(t=2이면 a와 관계없이 16)')
print('ALL OK')
