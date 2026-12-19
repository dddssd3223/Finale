# -*- coding: utf-8 -*-
# p1.py (23회 1–4번, Fable 재출제) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · Opus판과 다름
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand
x, t, a, b, c, k = symbols('x t a b c k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    ns = {}
    with open(p, encoding='utf-8') as fh: exec(fh.read(), ns)
    return ns['ITEMS']
IT = load(os.path.join(HERE, 'p1.py'))
WANT = {1: 4, 2: 1, 3: 3, 4: 2}            # 분담표 ④ ① ③ ②
KEY = {1: ('J53', 'J53 후보_순위 5'), 2: ('M43', 'M43 후보_순위 4'), 3: ('D56', 'D56 후보_순위 2'), 4: ('I26', '자체 (가장 가까운 I26)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림'):
        assert bad not in txt, (no, bad)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[1]['body']
assert not any('넓이' in IT[n]['body'] or '실근' in IT[n]['body'] or '만나' in IT[n]['body'] for n in IT)   # 넓이·교점 개수 조건 없음
assert '극' in IT[3]['body'] and '극' not in IT[2]['body'] and '극' not in IT[4]['body']               # 극값은 3번만
assert '움직인 거리' not in IT[1]['body'] and '방향' not in IT[1]['body']                             # 6번(J26) 장치와 겹치지 않음

# Opus판과 본문·정답 값이 다름
OP = load(os.path.join(HERE, '..', 'parts_opus', 'p1.py'))
for no in IT:
    assert IT[no]['body'] != OP[no]['body']
    assert IT[no]['choices'][IT[no]['ans'] - 1] != OP[no]['choices'][OP[no]['ans'] - 1], no
print('Opus판과 본문·정답 값 다름 OK')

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
    print(f'{no}번: 계산값 = 선지 {IT[no]["ans"]}번, 공차 {dd}, 오답 {len(ws)}개 {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
xo = integrate(3*t**2 - 4*t + k, (t, 0, t))
k0 = solve(xo.subs(t, 1) + 3, k); assert k0 == [-2]
assert (xo.subs(t, 3) - xo.subs(t, 1)).subs(k, -2) == 6                                            # J53 = 6
h = 2*x**3 - 6*x**2
cnt = 0
for kk in range(-20, 21):
    r = [z for z in sp.Poly(h + kk, x).real_roots() if z > 0]
    if len(set(r)) == 2 and len(r) == 2: cnt += 1
assert cnt == 7                                                                                     # M43 = 7
fD = x**3 + a*x**2 - 9*x + b
a0 = solve(diff(fD, x).subs(x, 1), a)[0]; assert a0 == 3
b0 = solve(fD.subs({a: 3, x: -3}) - 28, b)[0]; assert a0 + b0 == 4                                  # D56 = 4
fI = x**2 + a*x + b
s = solve([integrate(x*fI, (x, -3, 3)) - 36, integrate(fI, (x, -3, 3)) - 36], [a, b])
assert fI.subs(s).subs(x, 2) == 11                                                                  # I26 = 11
print('원문 풀이 OK (J53, M43, D56, I26)')

# ===== 1번 =====
v1, v2 = 3*t**2 - 4*t, 2*t - 4
T1 = 3
for v in (v1, v2):
    assert str(sp.latex(v)).replace(' ', '').replace('^{2}', '^2') in IT[1]['body'].replace(' ', ''), v
xP, xQ = integrate(v1, (t, 0, t)), integrate(v2, (t, 0, t))                                        # 원점 출발
pP, pQ = xP.subs(t, T1), xQ.subs(t, T1)
assert r't=3' in IT[1]['body']
val1 = abs(pP - pQ)
assert val1 == integrate(v1 - v2, (t, 0, T1)) and pQ < 0 < pP
w1a = pP                                                                                            # P의 위치만
w1b = v1.subs(t, T1) - v2.subs(t, T1)                                                                 # 속도의 차
chk(1, val1, [w1a, w1b])
assert abs(pP) - abs(pQ) not in [num(s) for s in IT[1]['choices']]                                  # 절댓값끼리 빼는 값은 선지 밖
assert pP != val1
print('ABLATION 1 점 Q의 속도: 필요(빼면 점 P의 위치만 남아 값이 달라짐)')
u = symbols('u')
assert (pP - (u + pQ)).has(u)
print('ABLATION 1 동시에 원점을 출발: 필요(출발 위치가 다르면 거리가 출발 위치에 따라 달라짐)')
assert abs(xP.subs(t, 2) - xQ.subs(t, 2)) != val1
print('ABLATION 1 시각 t=3: 필요(다른 시각이면 값이 달라짐)')

# ===== 2번 =====
f2 = 2*x**3 - 12*x**2 + k*x
assert '2x^3-12x^2+kx' in IT[2]['body']
fp = diff(f2, x)
kmin = sp.solve_univariate_inequality(sp.discriminant(fp, x) <= 0, k, relational=False).inf        # f'>=0 항상 ⇔ 판별식 <= 0
val2 = kmin
def inc(kk):                                                                                        # 실수 전체에서 증가 ⇔ f'의 최솟값 >= 0 (f'=0은 많아야 한 점)
    return sp.minimum(fp.subs(k, kk), x, sp.S.Reals) >= 0
assert inc(val2) and inc(val2 + 1) and inc(val2 + Rational(1, 100)) and not inc(val2 - Rational(1, 100)) and not inc(0)
g2 = f2.subs(k, val2)                                                                               # 경계값에서 실제로 증가(서로 다른 두 점의 함숫값 비교 전수)
pts = [Rational(i, 4) for i in range(-8, 25)]
assert all(g2.subs(x, pts[i]) < g2.subs(x, pts[i + 1]) for i in range(len(pts) - 1))
chk(2, val2, [val2 + 1])                                                                            # 등호를 빼면 가장 작은 정수
print('ABLATION 2 실수 전체의 집합: 필요(구간을 좁히면 k의 범위가 달라짐)')
assert sp.minimum(fp.subs(k, 0), x, sp.Interval(4, 10)) >= 0                                        # 예: x>=4에서는 k=0도 증가
print('ABLATION 2 최솟값: 필요(증가하는 k는 범위라 값 하나가 아님)')

# ===== 3번 =====
f3 = 2*x**3 + a*x**2 + b*x + c
assert '2x^3+ax^2+bx+c' in IT[3]['body']
ab = solve([diff(f3, x).subs(x, -2), diff(f3, x).subs(x, -1)], [a, b], dict=True); assert len(ab) == 1
g3 = f3.subs(ab[0]); d3 = diff(g3, x)
assert expand(d3 - 6*(x + 2)*(x + 1)) == 0
assert d3.subs(x, -3) > 0 and d3.subs(x, Rational(-3, 2)) < 0 and d3.subs(x, 0) > 0                 # x=-2 극대, x=-1 극소
c0 = solve(g3.subs(x, -2) - 6, c); assert len(c0) == 1
F3 = g3.subs(c, c0[0])
val3 = F3.subs(x, -1)
assert F3.subs(x, -2) == 6 and val3 < 6
cw = solve(g3.subs(x, -1) - 6, c)[0]; w3 = g3.subs(c, cw).subs(x, -2)                               # 극대·극소 자리 바꿈
chk(3, val3, [w3])
assert c0[0] not in (val3,) and ab[0][a] != val3 and ab[0][b] != val3                               # 계수 값이 정답과 겹치지 않음
print('ABLATION 3 극댓값 6: 필요(빼면 c가 정해지지 않음)')
assert g3.subs(x, -1).has(c)
print('ABLATION 3 x=-2, x=-1 극값: 필요(하나만 주면 a, b가 정해지지 않음)')
assert len(solve([diff(f3, x).subs(x, -2)], [a, b], dict=True)[0]) == 1

# ===== 4번 =====
f4 = x**2 + a*x + b
I4 = integrate(f4, (x, -3, 3)); assert I4.free_symbols == {b} and expand(I4 - (18 + 6*b)) == 0      # a와 무관
b4 = solve(I4 - 30, b); assert len(b4) == 1
a4 = solve(diff(f4, x).subs(x, 1) - 5, a); assert len(a4) == 1
g4 = f4.subs({a: a4[0], b: b4[0]})
val4 = g4.subs(x, 1)
w4a = f4.subs({a: 5, b: b4[0]}).subs(x, 1)                                                          # f'(x)=a로 봄
bw = solve(6*b - 30, b)[0]; w4b = f4.subs({a: a4[0], b: bw}).subs(x, 1)                             # x^2의 정적분 18 누락
chk(4, val4, [w4a, w4b])
bw2 = solve(integrate(x**2 + b, (x, 0, 3)) - 30, b)[0]                                               # 2배 누락이면 선지 밖
assert f4.subs({a: a4[0], b: bw2}).subs(x, 1) not in [num(s) for s in IT[4]['choices']]
assert f4.subs(a, a4[0]).subs(x, 1).has(b)
print('ABLATION 4 정적분 조건: 필요(빼면 b가 정해지지 않음)')
assert f4.subs(b, b4[0]).subs(x, 1).has(a)
print("ABLATION 4 f'(1)=5: 필요(빼면 a가 정해지지 않음)")
print('ALL OK')
