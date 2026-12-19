# -*- coding: utf-8 -*-
# p1.py (24회 재출제판 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 이전 판과 다름
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, Piecewise, Abs, factor
x, t, k, C = symbols('x t k C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    ns = {}
    with open(p, encoding='utf-8') as fh:
        exec(fh.read(), ns)
    return ns['ITEMS']
IT = load(os.path.join(HERE, 'p1.py'))
OLD = load(os.path.join(HERE, '..', 'parts_opus', 'p1.py'))
WANT = {1: 3, 2: 5, 3: 2, 4: 1}            # 분담표 ③ ⑤ ② ①
STEP = {1: 1, 2: 1, 3: 1, 4: 2}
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
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
    # 이전 판과 다름: 본문·정답 값
    assert it['body'] != OLD[no]['body'] and it['choices'][it['ans'] - 1] != OLD[no]['choices'][OLD[no]['ans'] - 1], no
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[3]['body']     # 수직선 운동은 3번 하나
assert 'Q' not in IT[3]['body'] and 'x_2' not in IT[3]['body']                          # 한 점의 운동(위치 차 장치 없음)
assert not any('실근' in IT[n]['body'] or '만나' in IT[n]['body'] or '접' in IT[n]['body'] for n in IT)
assert len({tuple(IT[n]['choices']) for n in IT}) == 4                                  # 선지 묶음이 서로 다름

def num(s): return sp.Integer(s.strip())

def chk(no, val, wrongs):
    ch = [num(s) for s in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    body_nums = {sp.Integer(n) for n in re.findall(r'\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == STEP[no]
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 = 선지 {IT[no]["ans"]}번, 공차 {dd}, 오답 경로 {len(ws)}개 {"OK" if good else "FAIL"}')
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
A1, B1 = 3*x**2 + 1, 6*x - 2
f1 = Piecewise((A1, x < 1), (B1, True))
assert A1.subs(x, 1) == B1.subs(x, 1) == 4                                                          # x=1에서 연속 → 부정적분 존재
F1 = integrate(f1, (x, 0, x))                                                                       # 한 부정적분(상수 무관)
for cst in (0, 7, -3):
    assert sp.simplify((F1 + cst).subs(x, 2) - (F1 + cst).subs(x, 0)) == 9
L = integrate(A1, (x, 0, 1)); R = integrate(B1, (x, 1, 2)); assert (L, R) == (2, 7)
val1 = L + R
w1a = integrate(B1, (x, 0, 2)); assert w1a == 8                                                     # 경계에서 안 쪼갬(x≥1 식)
w1b = integrate(A1, (x, 0, 2)); assert w1b == 10                                                    # 경계에서 안 쪼갬(x<1 식)
chk(1, val1, [w1a, w1b])
print('ABLATION 1 조각 경계: 필요(한 식으로만 적분하면 다른 값)')

# ===== 2번 =====
f2 = 6*x**2 - 2*x - 2
F2 = integrate(f2, x) + C
cs = solve(F2.subs(x, -1) - 1, C); assert cs == [2]                                                 # 유일
val2 = F2.subs(C, cs[0]).subs(x, 2); assert val2 == 1 + integrate(f2, (x, -1, 2))
w2a = F2.subs(C, 1).subs(x, 2); assert w2a == integrate(f2, (x, -1, 2))                             # F(-1)=1을 C로 읽음 = 정적분만
w2b = F2.subs(C, 0).subs(x, 2)                                                                      # 적분상수 0(빠뜨림·이항 실수)
chk(2, val2, [w2a, w2b])
assert val2 != F2.subs(C, cs[0]).subs(x, 0)                                                         # 적분상수 자체가 답이 아님(이전 판과 다름)
print('ABLATION 2 F(-1)=1: 필요(빼면 적분상수가 정해지지 않음)')

# ===== 3번 =====
v3 = 6*t**2 - 2*t - 4
assert expand(v3 - 2*(3*t + 2)*(t - 1)) == 0
roots = solve(v3, t); assert sorted(roots) == [Rational(-2, 3), 1]
tt = [r for r in roots if r >= 0]; assert tt == [1]
assert v3.subs(t, Rational(1, 2)) < 0 and v3.subs(t, 2) > 0                                         # t=1에서 부호가 바뀜(방향 전환), 그 순간은 하나
X3 = integrate(v3, (t, 0, t))                                                                       # 원점 출발
val3 = X3.subs(t, 1)
w3a = (2*t**3 - 2*t**2 - 4*t).subs(t, 1)                                                            # -2t → -2t^2
w3b = (3*t**3 - t**2 - 4*t).subs(t, 1)                                                              # 6t^2 → 3t^3
assert integrate(Abs(v3), (t, 0, 1)) == -val3 and sp.Integer(-val3) not in [num(s) for s in IT[3]['choices']]   # 거리로 답하면 선지 밖
chk(3, val3, [w3a, w3b])
print('ABLATION 3 원점 출발: 필요(빼면 위치가 정해지지 않음)')
print('ABLATION 3 t≥0: 필요(빼면 t=-2/3도 속도 0)')

# ===== 4번 =====
f4 = -x**3 + 3*x**2 + k
cr = solve(diff(f4, x), x); assert sorted(cr) == [0, 2]
assert diff(f4, x, 2).subs(x, 2) < 0 and diff(f4, x, 2).subs(x, 0) > 0                              # x=2 극대, x=0 극소
ks = solve(f4.subs(x, 2), k); assert ks == [-4]                                                     # 유일
g4 = f4.subs(k, ks[0]); assert expand(g4 + (x - 2)**2*(x + 1)) == 0
val4 = integrate(g4, (x, 0, 2))
w4a = integrate(f4.subs(k, solve(f4.subs(x, 0), k)[0]), (x, 0, 2))                                  # 극대·극소 바꿈(k=0)
w4b = integrate(-x**3 + 3*x**2, (x, 0, 2)) + ks[0]                                                  # 상수항 적분에서 구간 길이 누락
assert (w4a, w4b) == (4, 0)
chk(4, val4, [w4b, w4a])
assert integrate(f4, (x, 0, 2)).has(k)
print('ABLATION 4 극댓값 0: 필요(빼면 k가 남음)')
print('ALL OK')
