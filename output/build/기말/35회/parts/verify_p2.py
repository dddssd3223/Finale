# -*- coding: utf-8 -*-
# p2.py (35회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand
x, a, b, C = symbols('x a b C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 3, 7: 2, 8: 4}            # 분담표 ⑤ ③ ② ④
KEY = {5: ('D21', 'D21 후보_순위 1'), 6: ('I19', 'I19 후보_순위 1'), 7: ('D35', 'D35 후보_순위 1'), 8: ('I6', 'I6 후보_순위 1')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', [])) + IT[n].get('after', '')
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body'] and (('cond' in it) == (no == 7))     # 상자는 원문이 상자인 7번만
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '그림', '모든 값', '값의 합', '중근', '주기', '접선', '넓이', '부등식', '실근', '수직선'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    # 18번 장치(아래끝이 문자인 정적분 함수 ∫_t^x, 모든 t)·17번 장치(8-f(x)로 이은 함수, |g(x)-k|의 미분가능성, 집합 S) 없음
    for bad in ('\\int_t', '\\int_{t', '^x', '모든', '미분가능', '집합 ', '원소', 'g(x)', '\\lim'):
        assert bad not in txt, (no, bad)
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in mm and '>' not in mm, mm
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert [n for n in IT if '\\begin{cases}' in text(n)] == [6]                                         # 조각함수는 원문이 조각인 6번만
assert [n for n in IT if '\\int_' in text(n)] == [6] and [n for n in IT if '\\int\\{' in text(n)] == [8]

def num(v):
    v = v.strip(); m = re.fullmatch(r'(-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?', v)
    return Rational(int(m[2]), int(m[3])) * (-1 if m[1] else 1) if m else sp.Integer(v)
def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and IT[no]['choices'][IT[no]['ans'] - 1] not in text(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 (D21) =====
def solve_d21(c3, c2, p):                          # f = -x^4/4 + c3 x^3 + c2 x^2 + a x, x=p에서 극대 → (a, 극솟값 목록) 전수
    f = -x**4/4 + c3*x**3 + c2*x**2 + a*x
    s = solve(diff(f, x).subs(x, p), a); assert len(s) == 1
    g = f.subs(a, s[0]); g1 = diff(g, x)
    assert diff(g1, x).subs(x, p) < 0                                                                # 실제로 극대
    mins = [g.subs(x, r) for r in sp.real_roots(sp.Poly(g1, x)) if diff(g1, x).subs(x, r) > 0]
    return s[0], mins
assert solve_d21(Rational(1, 3), 2, 2) == (-4, [Rational(-23, 12)])                                 # 원문 D21
a5, m5 = solve_d21(1, Rational(1, 2), 3); assert (a5, m5) == (-3, [Rational(-7, 4)])
f5 = -x**4/4 + x**3 + x**2/2 - 3*x
assert expand(diff(f5, x) + (x + 1)*(x - 1)*(x - 3)) == 0 and f5.subs(x, 1) == Rational(-7, 4)
w5 = -Rational(1, 4) + 1 - 3; assert w5 == Rational(-9, 4)                                           # x^2/2의 값을 빠뜨림
chk(5, m5[0], [w5], Rational(1, 4))
assert sp.simplify((-x**4/4 + x**3 + x**2/2 + a*x).subs(x, 1) - (Rational(5, 4) + a)) == 0
print('ABLATION 5 x=3에서 극대: 필요(빼면 a가 정해지지 않아 극솟값이 정해지지 않음)')
assert solve_d21(Rational(1, 3), Rational(1, 2), 3)[1] != m5 and solve_d21(1, 2, 3)[1] != m5
print('ABLATION 5 삼차항·이차항의 계수: 필요(원문 계수 1/3 또는 2이면 극솟값이 달라짐)')

# ===== 6번 (I19) =====
def solve_i19(p, q, thr, rng=range(-60, 61)):      # x<=1에서 px+q, x>1에서 ax+b 연속, ∫_0^2 f > thr, 정수 a, b 전수 → |ab|의 최솟값과 그때의 (a, b)
    ok = []
    for av in rng:
        for bv in rng:
            if av + bv != p + q: continue                                                            # x=1에서 연속
            tot = integrate(p*x + q, (x, 0, 1)) + integrate(av*x + bv, (x, 1, 2))
            if tot > thr: ok.append((abs(av*bv), av, bv))
    m = min(ok)[0]
    return m, sorted((u, v) for w, u, v in ok if w == m)
assert solve_i19(-1, 1, 5) == (100, [(10, -10)])                                                    # 원문 I19
r6 = solve_i19(-1, 2, 5); assert r6 == (30, [(6, -5)])
assert sp.simplify(integrate(-x + 2, (x, 0, 1)) + integrate(a*x + 1 - a, (x, 1, 2)) - (a/2 + Rational(5, 2))) == 0
assert all(sp.Integer(k)/2 + Rational(5, 2) <= 5 for k in range(-60, 6))                             # a<=5인 정수는 조건 밖
assert all((k + 1)*k > k*(k - 1) for k in range(6, 60))                                              # a(a-1)은 a>=6에서 증가
chk(6, r6[0], [abs(5*(1 - 5))], 5)
free = [abs(u*v) for u in range(-12, 13) for v in range(-12, 13) if integrate(-x + 2, (x, 0, 1)) + integrate(u*x + v, (x, 1, 2)) > 5]
assert min(free) == 0
print('ABLATION 6 연속: 필요(빼면 b=0, a>=3에서 |ab|=0)')
assert min(abs(u*(1 - u)) for u in range(-12, 13)) == 0
print('ABLATION 6 정적분 조건: 필요(빼면 a=0 또는 a=1에서 |ab|=0)')
print('ABLATION 6 정수: 필요(빼면 a>5에서 a(a-1)>20이고 최솟값이 없음)')
assert solve_i19(-1, 1, 5)[0] != 30 and solve_i19(-1, 2, 6)[0] != 30
print('ABLATION 6 x<=1에서의 식 -x+2: 필요(원문 -x+1이면 100)')

# ===== 7번 (D35) =====
def solve_d35(lo, hi, mval):                       # 최고차항 계수 1 삼차, 감소하는 가장 큰 구간 [lo, hi], 극솟값 mval → 극댓값
    f = integrate(expand(3*(x - lo)*(x - hi)), x) + C
    s = solve(f.subs(x, hi) - mval, C); assert len(s) == 1                                           # 극소는 x=hi
    g = f.subs(C, s[0])
    assert sp.solve_univariate_inequality(diff(g, x) <= 0, x, relational=False) == sp.Interval(lo, hi)
    return s[0], g.subs(x, lo)
assert solve_d35(-1, 3, -2) == (25, 30)                                                             # 원문 D35
C7, M7 = solve_d35(1, 5, -4); assert (C7, M7) == (21, 28)
f7 = x**3 - 9*x**2 + 15*x + 21
assert expand(diff(f7, x) - 3*(x - 1)*(x - 5)) == 0 and (f7.subs(x, 5), f7.subs(x, 1)) == (-4, 28)
assert sp.Poly(f7, x).LC() == 1
chk(7, M7, [solve_d35(-1, 3, -2)[1], f7.subs(x, 1) - f7.subs(x, 5)], 2)
print('ABLATION 7 (가) 극솟값 -4: 필요(빼면 C가 정해지지 않음)')
assert solve_d35(1, 3, -4)[1] != 28 and solve_d35(-1, 5, -4)[1] != 28
print('ABLATION 7 (나)와 a의 최솟값 1, b의 최댓값 5: 필요(구간의 끝이 달라지면 극댓값이 달라짐)')
print('ABLATION 7 최고차항의 계수 1: 필요(2이면 극값의 차가 64라 극댓값 60)')
assert (integrate(expand(6*(x - 1)*(x - 5)), (x, 5, 1))) == 64

# ===== 8번 (I6) =====
def solve_i6(k, rhs):                              # ∫{f-k}dx + ∫x f' dx = rhs (다항함수 f, 4차 이하 전수) → f, 극값 목록
    cs = symbols('c0:5'); f = sum(c*x**i for i, c in enumerate(cs))
    eq = sp.Poly(expand(f - k + x*diff(f, x) - diff(rhs, x)), x)
    s = solve(eq.all_coeffs(), cs, dict=True); assert len(s) == 1
    g = f.subs(s[0])
    return g, [(r, g.subs(x, r)) for r in sp.real_roots(sp.Poly(diff(g, x), x))]
assert solve_i6(3, x**3 - 2*x**2) == (x**2 - 2*x + 3, [(1, 2)])                                     # 원문 I6
f8, e8 = solve_i6(6, x**3 + 2*x**2); assert expand(f8 - (x**2 + 2*x + 6)) == 0 and e8 == [(-1, 5)]
assert expand(diff(x*f8, x) - (3*x**2 + 4*x + 6)) == 0
chk(8, e8[0][1], [f8.subs(x, 0)], 1)
assert solve_i6(3, x**3 + 2*x**2)[1] != e8 and solve_i6(6, x**3 - 2*x**2)[1][0][1] == 5 and solve_i6(6, x**3 + 4*x**2)[1] != e8
print('ABLATION 8 피적분함수의 상수 -6: 필요(-3이면 f(a)=2)')
print('ABLATION 8 우변의 이차항 2x^2: 필요(4x^2이면 f(a)=2. 부호만 바꾼 -2x^2이면 a만 1로 바뀌고 f(a)는 5)')
print('ALL OK')
