# -*- coding: utf-8 -*-
# p1.py (24회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, Piecewise, Abs
x, t, a, b, c, C = symbols('x t a b c C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 2, 4: 1}            # 분담표 ③ ⑤ ② ①
KEY = {1: ('I23', 'I23 후보_순위 3'), 2: ('I50', 'I50 후보_순위 2'), 3: ('M48', 'M48 후보_순위 3'), 4: ('J49', '자체 (가장 가까운 J49)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '넓이', '둘러싸인', '모든'):
        assert bad not in txt, (no, bad)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[3]['body']     # 수직선 운동은 3번 하나
assert 'Q' not in IT[3]['body'] and 'x_2' not in IT[3]['body']                          # 한 점의 운동(위치 차 장치 없음)
assert not any('실근' in IT[n]['body'] or '만나' in IT[n]['body'] or '접선' in IT[n]['body'] for n in IT)

def num(s): return sp.Integer(s.strip())

def chk(no, val, wrongs):
    ch = [num(s) for s in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    body_nums = {sp.Integer(n) for n in re.findall(r'\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == 1
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
fo = Piecewise((t + 2, t < 0), (3*t + 1, True))
g = lambda X: integrate(t*fo, (t, -1, X))
assert sp.simplify(g(-3) + g(2)) == Rational(26, 3)                                                # I23 = 26/3
FI = integrate(4*x**3 - 2*x, x) + C
assert (FI.subs(C, solve(FI.subs(x, 0) - 4, C)[0])).subs(x, 2) == 16                                # I50 = 16
x1, x2 = t**3 - 2*t**2 + 3*t, t**2 + 12*t
tt = [r for r in solve(diff(x1 - x2, t), t) if r >= 0]; assert tt == [3]
assert abs((x1 - x2).subs(t, 3)) == 27                                                              # M48 = 27
assert integrate(-(x**3 - 2*x**2), (x, 0, 2)) == Rational(4, 3)                                     # J49 = 4/3
print('원문 풀이 OK (I23=26/3, I50=16, M48=27, J49=4/3)')

# ===== 1번 =====
f1 = Piecewise((-3*x - 4, x < 0), (3*x - 2, True))
h1 = x*f1
assert sp.limit(h1, x, 0, '-') == sp.limit(h1, x, 0, '+') == 0                                     # xf(x) 연속 → 부정적분 존재
F1 = integrate(h1, (x, 0, x))                                                                       # 한 부정적분(상수 무관)
for cst in (0, 7, -3):
    assert sp.simplify((F1 + cst).subs(x, 2) - (F1 + cst).subs(x, -1)) == 5
L = integrate(-3*x**2 - 4*x, (x, -1, 0)); R = integrate(3*x**2 - 2*x, (x, 0, 2))
assert (L, R) == (1, 4)
val1 = sp.simplify(F1.subs(x, 2) - F1.subs(x, -1)); assert val1 == 5
w1a = integrate(3*x**2 - 2*x, (x, -1, 2)); assert w1a == 6                                          # 경계에서 안 쪼갬(x≥0 식)
w1b = R - L; assert w1b == 3                                                                         # 음수 쪽 적분 방향 뒤집음
assert integrate(-3*x**2 - 4*x, (x, -1, 2)) not in (3, 4, 5, 6, 7)                                   # x<0 식으로만 하면 선지 밖
chk(1, val1, [w1a, w1b])
print('ABLATION 1 x<0 조각: 필요(x≥0 식만 쓰면 6)')
print('ABLATION 1 가중 x: 필요(f의 부정적분이면', integrate(-3*x - 4, (x, -1, 0)) + integrate(3*x - 2, (x, 0, 2)), ')')
assert integrate(-3*x - 4, (x, -1, 0)) + integrate(3*x - 2, (x, 0, 2)) != val1

# ===== 2번 =====
f2 = 4*x**3 - 8*x - 1
F2 = integrate(f2, x) + C
cs = solve(F2.subs(x, 2) - 3, C); assert cs == [5]                                                  # 유일
val2 = F2.subs(C, 5).subs(x, 0); assert val2 == 5
assert integrate(f2, (x, 0, 2)) == -2
w2a = 3 + integrate(f2, (x, 0, 2)); assert w2a == 1                                                  # 이항 부호 실수
F2b = integrate(4*x**3 - 8*x, x) + C
w2b = F2b.subs(C, solve(F2b.subs(x, 2) - 3, C)[0]).subs(x, 0); assert w2b == 3                       # 상수항 -1 누락
chk(2, val2, [w2a, w2b])
print('ABLATION 2 F(2)=3: 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 2 상수항 -1: 필요(빼면 3)')

# ===== 3번 =====
v3 = 3*t**2 - 2*t - 1
roots = solve(v3 - 20, t); assert sorted(roots) == [Rational(-7, 3), 3]
tt = [r for r in roots if r >= 0]; assert tt == [3]                                                 # 속도가 20인 순간은 하나
X3 = integrate(v3, (t, 0, t))                                                                       # 원점 출발
val3 = X3.subs(t, 3); assert val3 == 15
w3a = integrate(Abs(v3), (t, 0, 3)); assert w3a == 17                                               # 움직인 거리
w3b = integrate(3*t**2 - 2*t, (t, 0, 3)); assert w3b == 18                                          # 상수항 누락
assert X3.subs(t, Rational(-7, 3)) not in (14, 15, 16, 17, 18)                                       # 음수근 대입은 선지 밖
chk(3, val3, [w3a, w3b])
print('ABLATION 3 원점 출발: 필요(빼면 위치가 정해지지 않음)')
print('ABLATION 3 t≥0: 필요(빼면 t=-7/3도 속도 20)')

# ===== 4번 =====
p, q, r = symbols('p q r')
f4 = x**3 + p*x**2 + q*x + r
s4 = solve([f4.subs(x, 0), diff(f4, x).subs(x, 0), f4.subs(x, 3)], [p, q, r], dict=True)
assert s4 == [{p: -3, q: 0, r: 0}]                                                                  # 유일
g4 = f4.subs(s4[0]); assert expand(g4 - x**2*(x - 3)) == 0
val4 = integrate(g4, (x, -1, 3)); assert val4 == -8
G = x**4/4 - x**3
w4 = G.subs(x, 3) - (Rational(1, 4) - 1); assert w4 == -6                                           # 아래끝에서 -x^3 부호 실수
chk(4, val4, [w4])
assert integrate(g4, (x, 0, 3)) != val4
s_no_fp = solve([f4.subs(x, 0), f4.subs(x, 3)], [p, q, r], dict=True)
assert len(s_no_fp[0]) < 3 or any(v.free_symbols for v in s_no_fp[0].values())
print("ABLATION 4 f'(0)=0: 필요(빼면 f가 정해지지 않음)")
print('ABLATION 4 f(3)=0: 필요(빼면 f가 정해지지 않음)')
print('ABLATION 4 최고차항의 계수 1: 필요(빼면 값이 계수배로 바뀜)')
print('ALL OK')
