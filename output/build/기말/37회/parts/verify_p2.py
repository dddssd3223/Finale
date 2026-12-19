# -*- coding: utf-8 -*-
# p2.py (37회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, oo
x, t, a, b, m, n = symbols('x t a b m n', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 1, 6: 3, 7: 2, 8: 4}            # 분담표 ① ③ ② ④
KEY = {5: 'D17', 6: 'D15', 7: 'I48', 8: 'M16'}
assert sorted(IT) == [5, 6, 7, 8]
def text(k): return IT[k]['body'] + ''.join(v for _, v in IT[k].get('cond', [])) + IT[k].get('after', '')
for no, it in IT.items():
    assert it['key'] == KEY[no] and it['db_ref'].startswith(KEY[no]), no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body'] and (('cond' in it) == (no == 7))   # 상자는 원문이 상자인 7번만
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '그림', '모든 값', '의 합', '중근', '주기', '접선', '넓이', '실근', '수직선', '만나는', 'f(x+', '거리', '개수', 'f(f('):
        assert bad not in txt, (no, bad)
    assert ('부등식' in txt) == (no == 8)
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in mm and '>' not in mm, mm
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

def chk(no, val, wrongs, step):
    ch = [sp.Integer(cc) for cc in IT[no]['choices']]
    ws = [sp.Integer(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and not re.search(r'(?<![\d^_])' + re.escape(IT[no]['choices'][IT[no]['ans'] - 1]) + r'(?!\d)', text(no)))
    print(f'{no}번: 계산값 = 선지 위치 {IT[no]["ans"]}, 공차 {dd}, 오답 근거 {len(ws)}개 {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 (D17) =====
def solve_d17(p, mn):                              # f=ax^3+bx+a가 x=p에서 극소, 극솟값 mn → (a, b, 극댓값) 전수
    f = a*x**3 + b*x + a; out = []
    for s in solve([diff(f, x).subs(x, p), f.subs(x, p) - mn], [a, b], dict=True):
        g = f.subs(s); g1 = diff(g, x)
        if s[a] == 0 or diff(g1, x).subs(x, p) <= 0: continue                                       # x=p에서 실제로 극소인 것만
        mx = [(r, g.subs(x, r)) for r in sp.real_roots(sp.Poly(g1, x)) if diff(g1, x).subs(x, r) < 0]
        assert len(mx) == 1
        out.append((s[a], s[b], mx[0][0], mx[0][1]))
    assert len(out) == 1
    return out[0]
assert solve_d17(1, -2) == (2, -6, -1, 6)                                                           # 원문 D17
a5, b5, at5, v5 = solve_d17(-1, -9); assert (a5, b5, at5) == (-3, 9, 1)
chk(5, v5, [a5 + b5], 1)
assert len(solve([diff(a*x**3 + b*x + a, x).subs(x, -1)], [a, b], dict=True)[0]) == 1               # 식 하나로는 a, b가 정해지지 않음
print('ABLATION 5 x=-1에서 극소: 필요(빼면 a, b가 정해지지 않음)')
assert solve_d17(-1, -6)[3] != v5 and solve_d17(1, -9)[3] != v5
print('ABLATION 5 극솟값 -9·극소인 점: 필요(하나씩 바꾸면 극댓값이 달라짐)')
assert expand((a*x**3 + b*x + a).subs({a: -3, b: 9}) + (2*x**3 - 6*x + 2)) != 0                     # 원문 함수의 거울상이 아님

# ===== 6번 (D15) =====
def solve_d15(c2, c):                              # f=x^3+c2 x^2+c|x-a|+2 가 증가하는 a의 범위 (-oo, amax] → amax
    R1 = 3*x**2 + 2*c2*x + c; L1 = 3*x**2 + 2*c2*x - c
    assert sp.discriminant(R1, x) < 0                                                               # x>a 쪽은 항상 양
    r = sorted(sp.real_roots(sp.Poly(L1, x))); assert len(r) == 2
    amax = r[0]                                                                                     # x<a에서 L1>=0 ⇔ a<=작은 근
    def inc(av):                                                                                    # 증가 판정: 왼쪽 조각의 도함수가 (-oo, av)에서 0 이상
        return bool(sp.minimum(L1, x, sp.Interval(-oo, av)) >= 0) if av > r[0] else True
    for av in (amax, amax - 1, amax - Rational(5, 2)): assert inc(av)
    for av in (amax + Rational(1, 10), amax + 1, r[1], r[1] + 3): assert not inc(av)
    return amax, r
assert solve_d15(1, 1)[0] == -1                                                                     # 원문 D15
v6, r6 = solve_d15(1, 8); assert r6 == [-2, Rational(4, 3)] and expand(3*x**2 + 2*x - 8 - (3*x - 4)*(x + 2)) == 0
chk(6, v6, [solve_d15(1, 1)[0]], 1)
# 정의대로 수치 확인: a=-2이면 일대일(증가), a=-1.9이면 증가가 아님
def fnum(av): return sp.lambdify(x, x**3 + x**2 + 8*sp.Abs(x - av) + 2)
def mono(av):
    g = fnum(av); xs = [-6 + k/400 for k in range(4801)]; ys = [g(u) for u in xs]
    return all(ys[i + 1] > ys[i] for i in range(len(ys) - 1))
assert mono(-2) and mono(-3) and not mono(-1.9) and not mono(-1) and not mono(1)
print('ABLATION 6 절댓값 항의 계수 8: 필요(원문 값 1이면 -1)')
assert solve_d15(3, 9)[0] == -3 and solve_d15(3, 24)[0] != v6
print('ABLATION 6 역함수 존재: 필요(조건이 없으면 a가 묶이지 않음)')

# ===== 7번 (I48) =====
def linear_only(w):                                # 차수 2..5의 일반 다항식: f(t+w)-f(t)의 t 최고차 계수가 0이 아님 → 갇힐 수 없음
    for d in range(2, 6):
        cs = symbols(f'c0:{d + 1}'); f = sum(cs[i]*x**i for i in range(d + 1))
        df = sp.Poly(expand(f.subs(x, t + w) - f.subs(x, t)), t)
        assert df.degree() == d - 1 and sp.simplify(df.LC() - w*d*cs[d]) == 0
    return True
def solve_i48(lo, hi, w, p, q, which):             # (가) lo<=f(t+w)-f(t)<=hi, (나) ∫_0^x f 가 x=p에서 최소 → f(q)의 최댓값/최솟값
    assert linear_only(w)
    f = m*x + n
    assert sp.simplify(integrate(diff(f, x), (x, t, t + w)) - w*m) == 0
    mlo, mhi = Rational(lo, w), Rational(hi, w); assert mlo > 0
    ns_ = solve(f.subs(x, p), n); assert len(ns_) == 1
    f = f.subs(n, ns_[0]); G = integrate(f, (x, 0, x))
    for mv in (mlo, mhi, (mlo + mhi)/2):
        assert sp.minimum(G.subs(m, mv), x, sp.S.Reals) == G.subs({m: mv, x: p})                    # 실제로 x=p에서 최소
    val = f.subs(x, q); assert diff(val, m) > 0
    return val.subs(m, mhi if which == 'max' else mlo)
assert solve_i48(4, 10, 2, 3, 6, 'max') + solve_i48(4, 10, 2, 3, 6, 'min') == 21                    # 원문 I48
v7 = solve_i48(1, 3, 1, 2, 5, 'max'); lo7 = solve_i48(1, 3, 1, 2, 5, 'min'); assert lo7 == 3
chk(7, v7, [v7 + lo7], 3)
print('ABLATION 7 (가): 필요(빼면 f의 차수·기울기가 정해지지 않아 최댓값이 없음)')
assert sp.limit((3*x + n).subs(x, 5), n, oo) == oo
print('ABLATION 7 (나): 필요(빼면 상수항이 남아 f(5)의 최댓값이 없음)')
assert solve_i48(1, 2, 1, 2, 5, 'max') != v7 and solve_i48(1, 3, 1, 3, 5, 'max') != v7 and solve_i48(1, 3, 1, 2, 6, 'max') != v7 and solve_i48(1, 3, 2, 2, 5, 'max') != v7
print('ABLATION 7 위쪽 끝값 3·폭 1·최소인 점 2·구하는 자리 5: 필요(하나씩 바꾸면 최댓값이 달라짐)')

# ===== 8번 (M16) =====
def solve_m16(f):                                  # g=-f+k, f>=g ⇔ k<=2*min f → (k의 최댓값, 극소인 점과 값)
    g = -f + symbols('k'); assert expand(f - g - (2*f - symbols('k'))) == 0
    f1 = diff(f, x); mins = [(r, f.subs(x, r)) for r in sp.real_roots(sp.Poly(f1, x)) if diff(f1, x).subs(x, r) > 0]
    mn = min(v for _, v in mins); assert sp.minimum(f, x, sp.S.Reals) == mn
    return 2*mn, mins
assert solve_m16(x**4 - 3*x**3 + x**2) == (-8, [(0, 0), (2, -4)])                                    # 원문 M16
f8 = x**4 - 4*x**3 + 24
v8, mins8 = solve_m16(f8); assert mins8 == [(3, -3)] and expand(diff(f8, x) - 4*x**2*(x - 3)) == 0
chk(8, v8, [v8/2], 3)
assert sp.minimum(f8 - f8, x, sp.S.Reals) == 0
print('ABLATION 8 x축 대칭이동: 필요(빼면 g=f+k라 k<=0)')
assert solve_m16(f8 + 2)[0] != v8 and solve_m16(x**4 - 3*x**3 + 24)[0] != v8
print('ABLATION 8 상수항·삼차항 계수: 필요(바꾸면 최댓값이 달라짐)')
print('ALL OK')
