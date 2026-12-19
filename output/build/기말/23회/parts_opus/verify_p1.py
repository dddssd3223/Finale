# -*- coding: utf-8 -*-
# p1.py (23회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand
x, t, a, b, k = symbols('x t a b k', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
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
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[1]['body']     # 수직선 운동은 1번 하나(3번과 겹치지 않음)
assert not any('넓이' in IT[n]['body'] or '실근' in IT[n]['body'] or '만나' in IT[n]['body'] for n in IT)   # 넓이·교점 개수 조건 없음
assert '극값' in IT[3]['body'] and '극' not in IT[2]['body']                              # 2번 증감, 3번 극값

def num(c): return sp.Integer(c.strip())

def chk(no, val, wrongs):
    ch = [num(c) for c in IT[no]['choices']]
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
print('원문 풀이 OK (J53=6, M43=7, D56=4, I26=11)')

# ===== 1번 =====
v1 = 3*t**2 - 2*t - 3
X = 2 + integrate(v1, (t, 1, t))                                                                    # x(1)=2
assert X.subs(t, 1) == 2 and diff(X, t) == v1
val1 = X.subs(t, 3); assert val1 == 14
w1a = 2 + integrate(v1, (t, 0, 3)); assert w1a == 11                                                # x(1)=2를 x(0)으로 착각
w1b = integrate(v1, (t, 1, 3)); assert w1b == 12                                                    # 변화량만
chk(1, val1, [w1a, w1b])
assert integrate(v1, (t, 1, 3)) != val1
print('ABLATION 1 t=1의 위치 2: 필요(빼면 위치가 정해지지 않음, 변화량 12만 남음)')
assert 2 + integrate(v1, (t, 0, 3)) != val1
print('ABLATION 1 기준 시각 t=1: 필요(t=0의 위치로 읽으면 11)')

# ===== 2번 =====
f2 = 2*x**3 - 12*x**2
fp = sp.factor(diff(f2, x)); assert expand(fp - 6*x*(x - 4)) == 0
# (0,k)에서 감소 ⇔ (0,k)에서 f'<=0 (f'=0은 고립점) — k를 촘촘히 훑어 최댓값 확인
def dec(kk):
    return sp.maximum(diff(f2, x), x, sp.Interval.open(0, kk)) <= 0
assert dec(4) and not dec(Rational(401, 100)) and dec(1)
val2 = sp.Integer(4)
w2 = max(solve(f2, x)); assert w2 == 6                                                              # f<0 구간과 혼동
assert sp.Integer(2) not in [num(c) for c in IT[2]['choices']]                                       # f''=0인 x=2는 선지 밖(정답보다 작음)
chk(2, val2, [w2])
print('ABLATION 2 열린구간 왼쪽 끝 0: 필요(왼쪽 끝을 음수로 두면 증가 구간이 섞여 k가 없음)')
assert not sp.maximum(diff(f2, x), x, sp.Interval.open(-1, 1)) <= 0

# ===== 3번 =====
f3 = 2*x**3 + a*x**2 + b*x + 3
sol3 = solve([diff(f3, x).subs(x, 1), diff(f3, x).subs(x, 2)], [a, b], dict=True); assert sol3 == [{a: -9, b: 12}]
g3 = f3.subs(sol3[0]); assert expand(diff(g3, x) - 6*(x - 1)*(x - 2)) == 0
# 극대 판정: x=1 좌우 부호 + → −
assert diff(g3, x).subs(x, Rational(1, 2)) > 0 and diff(g3, x).subs(x, Rational(3, 2)) < 0 and diff(g3, x).subs(x, 3) > 0
val3 = g3.subs(x, 1); assert val3 == 8
w3 = g3.subs(x, 2); assert w3 == 7                                                                  # 극솟값(자리 혼동)
chk(3, val3, [w3])
assert (2*x**3 + a*x**2 + b*x).subs(sol3[0]).subs(x, 1) != val3
print('ABLATION 3 상수항 3: 필요(빼면 5)')
print('ABLATION 3 x=1, x=2 극값: 필요(하나만 주면 a, b가 정해지지 않음)')
assert len(solve([diff(f3, x).subs(x, 1)], [a, b], dict=True)[0]) == 1

# ===== 4번 =====
f4 = x**2 + a*x + b
eqa = solve(integrate(x*f4, (x, -3, 3)) - 36, a); assert eqa == [2]                               # 18a=36 (b와 무관)
assert integrate(x*f4, (x, -3, 3)) == 18*a
vx = -a/2
eqb = solve((f4.subs(x, vx) + 2).subs(a, 2), b); assert eqb == [-1]
g4 = f4.subs({a: 2, b: -1}); assert sp.minimum(g4, x) == -2
val4 = g4.subs(x, 2); assert val4 == 7
w4 = f4.subs({a: 2, b: -2}).subs(x, 2); assert w4 == 6                                               # 최솟값을 f(0)=b로 봄
aw = solve(integrate(a*x**2, (x, 0, 3)) - 36, a)[0]; assert aw == 4                                  # 2배 누락이면 a=4 → 14(선지 밖)
assert f4.subs({a: 4, b: 2}).subs(x, 2) == 14 and 14 not in [num(c) for c in IT[4]['choices']]
chk(4, val4, [w4])
print('ABLATION 4 정적분 조건: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 4 최솟값 -2: 필요(빼면 b가 정해지지 않음)')
assert integrate(x*f4, (x, -3, 3)).free_symbols == {a}
print('ALL OK')
