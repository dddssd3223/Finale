# -*- coding: utf-8 -*-
# p2.py (36회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, oo
x, a, b, m, p, q, n = symbols('x a b m p q n', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 3, 7: 2, 8: 4}            # 분담표 ⑤ ③ ② ④
KEY = {5: 'M9', 6: 'D10', 7: 'I45', 8: 'D24'}
assert sorted(IT) == [5, 6, 7, 8]
def text(k): return IT[k]['body'] + ''.join(v for _, v in IT[k].get('cond', [])) + IT[k].get('after', '')
for no, it in IT.items():
    assert it['key'] == KEY[no] and it['db_ref'].startswith(KEY[no]), no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body'] and (('cond' in it) == (no in (6, 7)))   # 상자는 원문이 상자인 6·7번만
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '그림', '모든 값', '값의 합', '극값의 합', '중근', '주기', '접선', '넓이', '실근', '수직선', '만나는', 'f(x+', '거리'):
        assert bad not in txt, (no, bad)
    assert ('부등식' in txt) == (no == 5)
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in mm and '>' not in mm, mm
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

def num(v):
    v = v.strip(); mt = re.fullmatch(r'(-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?', v)
    return Rational(int(mt[2]), int(mt[3])) * (-1 if mt[1] else 1) if mt else sp.Integer(v)
def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and not re.search(r'(?<![\d^_])' + re.escape(IT[no]['choices'][IT[no]['ans'] - 1]) + r'(?!\d)', text(no)))
    print(f'{no}번: 계산값 = 선지 위치 {IT[no]["ans"]}, 공차 {dd}, 오답 근거 {len(ws)}개 {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 (M9) =====
def solve_m9(f, g0):                               # x>=0에서 f >= g0 + a 가 성립하는 a의 최댓값 = x>=0에서 f-g0의 최솟값(끝값·정류점 전수)
    h = expand(f - g0)
    cand = [sp.Integer(0)] + [r for r in sp.real_roots(sp.Poly(diff(h, x), x)) if r > 0]
    assert sp.limit(h, x, oo) == oo
    vals = [(h.subs(x, c), c) for c in cand]
    return min(vals)
assert solve_m9(x**3 - x + 6, x**2) == (5, 1)                                                       # 원문 M9
v5, at5 = solve_m9(x**3 - 8*x + 16, x**2)
assert at5 == 2 and expand(diff(x**3 - x**2 - 8*x + 16, x) - (3*x + 4)*(x - 2)) == 0
assert sp.minimum(x**3 - x**2 - 8*x + 16, x, sp.Interval(0, oo)) == v5
assert (x**3 - x**2 - 8*x + 16).subs(x, 0) > v5                                                     # 끝값은 최솟값이 아님
chk(5, v5, [v5 - 1], 1)
assert sp.limit(x**3 - x**2 - 8*x + 16, x, -oo) == -oo
print('ABLATION 5 x>=0: 필요(빼면 차가 아래로 한없이 작아져 a가 없음)')
assert solve_m9(x**3 - x + 16, x**2)[0] != v5 and solve_m9(x**3 - 8*x + 6, x**2)[0] != v5
print('ABLATION 5 일차항 계수·상수항: 필요(원문 값으로 하나씩 되돌리면 최댓값이 달라짐)')

# ===== 6번 (D10) =====
def cond_d10(g1, L):                               # 닫힌구간의 최소·최대로 (가)(나) 판정(연속이라 열린구간 조건과 같음)
    return bool(sp.minimum(g1, x, sp.Interval(L, 0)) >= 0) and bool(sp.maximum(g1, x, sp.Interval(0, oo)) <= 0)
def solve_d10(L, pt):                              # f=-x^3+ax^2+bx, (L,0)에서 증가, x>0에서 감소 → f(pt)의 최댓값과 그때의 a
    f = -x**3 + a*x**2 + b*x; f1 = diff(f, x)
    bs = solve(f1.subs(x, 0), b); assert bs == [0]                                                   # f'(0)>=0, f'(0)<=0 (연속) → b=0
    f1 = sp.factor(f1.subs(b, 0)); other = solve(f1, x); other = [r for r in other if r != 0][0]     # 다른 근 2a/3
    amax = solve(sp.Eq(other, L), a)[0]                                                              # 2a/3 <= L
    for av in (amax, amax - 1, amax - Rational(7, 3)):                                               # 조건 성립
        g1 = f1.subs(a, av)
        assert cond_d10(g1, L)
    for av in (amax + Rational(1, 10), amax + 1, sp.Integer(0), sp.Integer(1)):                      # 경계를 넘으면 (가) 또는 (나)가 깨짐
        g1 = f1.subs(a, av)
        assert not cond_d10(g1, L)
    val = f.subs({b: 0, x: pt}); assert diff(val, a) > 0                                             # a에 대해 증가 → a 최대에서 최대
    return val.subs(a, amax), amax
assert solve_d10(-3, -2) == (-10, Rational(-9, 2))                                                  # 원문 D10
v6, a6 = solve_d10(-5, -2); assert a6 == Rational(-15, 2)
chk(6, v6, [8 + 4*(-8)], 2)
# b != 0 이면 조건이 깨짐(전수: 격자)
for av in [Rational(k, 2) for k in range(-24, 5)]:
    for bv in [Rational(k, 2) for k in range(-8, 9)]:
        g1 = -3*x**2 + 2*av*x + bv
        ok = cond_d10(g1, -5)
        assert ok == (bv == 0 and av <= a6), (av, bv)
print('ABLATION 6 (가): 필요(빼면 b=0, a<=0이라 최댓값 8)')
assert (-x**3 + a6*x**2 + 5*x).subs(x, -2) != v6
print('ABLATION 6 (나): 필요(빼면 b가 남아 f(-2)=8+4a-2b의 최댓값이 달라짐)')
assert solve_d10(-3, -2)[0] != v6 and solve_d10(-4, -2)[0] != v6
print('ABLATION 6 구간 끝 -5: 필요(-3이면 -10, -4이면 -16)')

# ===== 7번 (I45) =====
def solve_i45(v1, v2):                             # f=mx+n, g=x^2+px+q; (가) f(0)=0, (나) ∫fg=v1, ∫fg'=v2 → f(g'(1)) 전수
    f = m*x + n; g = x**2 + p*x + q
    lim = sp.limit(integrate(f.subs(x, sp.Symbol('t')), (sp.Symbol('t'), 0, x))/x, x, 0)
    eqs = [lim, integrate(f*g, (x, -1, 1)) - v1, integrate(f*diff(g, x), (x, -1, 1)) - v2]
    s = solve(eqs, [n, m, p], dict=True)
    out = {sp.simplify(f.subs(d).subs(x, diff(g, x).subs(d).subs(x, 1))) for d in s if d[m] != 0}
    assert len(out) == 1 and not list(out)[0].free_symbols
    return list(out)[0], s
assert solve_i45(0, 8)[0] == 12                                                                     # 원문 I45
v7, s7 = solve_i45(-4, 8); assert len(s7) == 1 and (s7[0][m], s7[0][p], s7[0][n]) == (6, -1, 0)
chk(7, v7, [solve_i45(0, 8)[0]], 2)
f_, g_ = m*x + n, x**2 + p*x + q
r = solve([integrate(f_*g_, (x, -1, 1)) + 4, integrate(f_*diff(g_, x), (x, -1, 1)) - 8], [m, p], dict=True)
assert any(sp.simplify(f_.subs(d).subs(x, (2 + p).subs(d))).free_symbols for d in r)
print('ABLATION 7 (가): 필요(빼면 f의 상수항과 q가 남아 값이 정해지지 않음)')
print('ABLATION 7 (나) 첫째 식: 필요(빼면 p가 정해지지 않음, 0이면 12)')
print('ABLATION 7 (나) 둘째 식: 필요(빼면 m이 정해지지 않음)')
assert solve_i45(-4, 4)[0] != v7

# ===== 8번 (D24) =====
def solve_d24(c2, prod, c0, sign=1):               # f=x^3+c2 x^2+a|x|+c0, 좌우 미분계수 곱 prod, a의 부호 sign → (a, 극대 목록, 극소 목록)
    L, R = x**3 + c2*x**2 - a*x + c0, x**3 + c2*x**2 + a*x + c0
    dl, dr = diff(L, x).subs(x, 0), diff(R, x).subs(x, 0)
    av = [s for s in solve(dl*dr - prod, a) if s*sign > 0]; assert len(av) == 1; av = av[0]
    L, R = L.subs(a, av), R.subs(a, av); mx, mn = [], []
    for piece, dom in ((L, lambda r: r < 0), (R, lambda r: r > 0)):
        for r in sp.real_roots(sp.Poly(diff(piece, x), x)):
            if dom(r):
                s2 = diff(piece, x, 2).subs(x, r); assert s2 != 0
                (mx if s2 < 0 else mn).append((r, piece.subs(x, r)))
    l0, r0 = dl.subs(a, av), dr.subs(a, av)                                                          # 꺾인 점
    if l0 < 0 < r0: mn.append((sp.Integer(0), c0))
    if l0 > 0 > r0: mx.append((sp.Integer(0), c0))
    return av, mx, mn
a0, mx0, mn0 = solve_d24(Rational(1, 2), -4, 2)
assert a0 == 2 and mx0 == [(-1, Rational(7, 2))] and mn0 == [(0, 2)]                                # 원문 D24 (합 11/2)
a8, mx8, mn8 = solve_d24(-Rational(1, 2), -16, 2)
assert a8 == 4 and mx8 == [(-1, Rational(9, 2))] and mn8 == [(0, 2)]                                # 극대인 점은 하나
assert expand(3*x**2 - x - 4 - (3*x - 4)*(x + 1)) == 0 and sp.discriminant(3*x**2 - x + 4, x) < 0
chk(8, mx8[0][1], [mx0[0][1], -1 + 4 + 2], Rational(1, 2))
assert solve_d24(-Rational(1, 2), -16, 2, sign=-1)[1] == [(0, 2)]
print('ABLATION 8 양수 a: 필요(빼면 a=-4도 되어 극댓값이 2로 달라짐)')
assert solve_d24(-Rational(1, 2), -4, 2)[1] != mx8 and solve_d24(Rational(1, 2), -16, 2)[1] != mx8
print('ABLATION 8 곱의 값·이차항 계수: 필요(원문 값으로 하나씩 되돌리면 극댓값이 달라짐)')
print('ALL OK')
