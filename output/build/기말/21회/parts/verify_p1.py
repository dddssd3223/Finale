# -*- coding: utf-8 -*-
# p1.py (21회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, factor
x, a, C = symbols('x a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 5, 4: 2}            # 분담표 ③ ① ⑤ ② 그대로
KEY = {1: ('M2', 'M2 학교식_예상 2'), 2: ('J3', 'J3 후보_순위 3'), 3: ('I30', 'I30 학교식_예상 2'), 4: ('I58', '자체 (가장 가까운 I58)')}
STEP = {1: 1, 2: 2, 3: 2, 4: 1}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    assert '이러한' not in txt and '이와 같은' not in txt and 'ㄱ' not in txt and '오직 하나' not in txt and '합은' not in txt
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('넓이' in IT[n]['body'] for n in IT) == 1 and '넓이' in IT[2]['body']                  # 같은 쪽 넓이는 2번 하나

def num(c): return sp.Integer(c.strip())

def chk(no, val, wrongs):
    ch = [num(c) for c in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    body_nums = {sp.Integer(n) for n in re.findall(r'\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and nsimplify(val) == ch[IT[no]['ans'] - 1] and len(set(ch)) == 5 and len(d) == 1
            and dd == STEP[no] and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w in ch and w != nsimplify(val) for w in ws)
            and abs(nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

def extrema(f, lo, hi):
    pts = [lo, hi] + [r for r in solve(diff(f, x), x) if r.is_real and lo < r < hi]
    v = [f.subs(x, p) for p in pts]
    return sp.Max(*v), sp.Min(*v)

# ===== 원문·뼈대 풀이 =====
fM = -x**3 + 3*x**2 + a
M0, m0 = extrema(fM, 1, 4)
a0 = solve(M0 - 8, a); assert a0 == [4] and m0.subs(a, 4) == -12                                    # M2 원문: -12
assert solve(M0 + m0 + 4, a) == [4]                                                                   # 학교식_예상 2: a=4
assert integrate(1 - x**3, (x, 0, 1)) + integrate(x**3 - 1, (x, 1, 2)) == Rational(7, 2)              # J3 원문: 7/2
fL = x*(x - 2)*(x - 3); assert all(fL.subs(x, Rational(i, 10)) >= 0 for i in range(0, 21))           # LIVE2-04-010: [0,2]에서 부호 일정
p = symbols('p')
pp = solve(integrate((x + 5)**2*(x**3 + p*x), (x, -1, 1)) - 64, p); assert pp == [9]
assert integrate(x**2 + 9, (x, 1, 2)) == Rational(34, 3)                                              # I30 원문: 34/3
pp2 = solve(integrate(x**2 + p, (x, 1, 2)) - Rational(34, 3), p); assert pp2 == [9]
assert integrate((x + 5)**2*(x**3 + 9*x), (x, -1, 1)) == 64                                          # 학교식_예상 2: 64
H0 = integrate(sp.Integer(1), x) + C; c0 = solve(H0.subs(x, 3), C)[0]; assert H0.subs({x: 5, C: c0}) == 2   # I58 원문: 2
print('원문·뼈대 풀이 OK (M2=-12, 학교식2 a=4, J3=7/2, I30=34/3, 학교식2=64, I58=2)')

# ===== 1번 =====
f1 = -x**3 + 3*x**2 + a
assert sorted(solve(diff(f1, x), x)) == [0, 2]                                                        # 0은 구간 밖, 2는 안
vals = {t: f1.subs(x, t) for t in (1, 2, 3)}
assert vals == {1: a + 2, 2: a + 4, 3: a}
M1, m1 = extrema(f1, 1, 3); assert sp.simplify(M1 - (a + 4)) == 0 and sp.simplify(m1 - a) == 0       # a에 무관하게 최대 f(2), 최소 f(3)
a1 = solve(M1 + m1 - 16, a); assert a1 == [6]
val1 = m1.subs(a, 6); assert val1 == 6
w1a = (a + 2).subs(a, solve((a + 4) + (a + 2) - 16, a)[0]); assert w1a == 7                           # f(1)을 최솟값으로
w1b = solve((a + 2) + a - 16, a)[0]; assert w1b == 7                                                  # 극점 빼고 두 끝값만
chk(1, val1, [w1a])
assert m1.subs(a, solve(M1 - 16, a)[0]) != val1
print('ABLATION 1 합(최솟값 더함): 필요(최댓값만 16이면 최솟값 12)')
M4, m4 = extrema(f1, 1, 4); assert m4.subs(a, solve(M4 + m4 - 16, a)[0]) != val1
print('ABLATION 1 구간 끝 3: 필요(원문 끝 4이면 최솟값 f(4)=a-16, 답 바뀜)')

# ===== 2번 =====
f2 = -x**3 + 2*x + 4
assert expand(f2 + (x - 2)*(x**2 + 2*x + 2)) == 0
assert [r for r in solve(f2, x) if r.is_real] == [2]                                                  # 실근은 2 하나
assert all(f2.subs(x, Rational(i, 100)) > 0 for i in range(0, 200))                                  # [0,2)에서 양수
assert f2.subs(x, 0) == 4                                                                             # y축과 (0,4)에서 만남
val2 = integrate(f2, (x, 0, 2)); assert val2 == 8
w2 = integrate(x**3 + 2*x + 4, (x, 0, 2)); assert w2 == 16                                            # -x^3 부호 놓침
chk(2, val2, [w2])
print('ABLATION 2 y축: 필요(빼면 곡선과 x축만으로는 닫힌 영역이 없음 — 실근 하나)')
print('ABLATION 2 x축: 필요(빼면 곡선과 y축만으로는 닫힌 영역이 없음)')

# ===== 3번 =====
f3 = x**3 - 3*x
assert expand(f3.subs(x, -x) + f3) == 0                                                               # 기함수
val3 = integrate((x - 5)**2*f3, (x, -1, 1)); assert val3 == 16
assert val3 == integrate(-10*x*f3, (x, -1, 1))                                                        # 남는 항은 -10x f
w3 = integrate(-10*x*f3, (x, 0, 1)); assert w3 == 8                                                   # 2배 누락
assert integrate((x + 5)**2*f3, (x, -1, 1)) == -16                                                    # (x-5)^2의 부호를 놓친 값 -16은 선지 밖
chk(3, val3, [w3])
assert integrate((x - 5)**2*(x**3), (x, -1, 1)) != val3
print('ABLATION 3 f의 일차항 -3x: 필요(빼면 -4)')
assert integrate((x - 5)**2*f3, (x, 0, 1)) != val3
print('ABLATION 3 구간 [-1, 1]: 필요(대칭이 아니면 홀짝 소거 안 됨, 값 바뀜)')

# ===== 4번 =====
fsym = sp.Function('f')
Fx = sp.Function('F')(x)
Hp = (3*fsym(x) + 6*x - 2) - 3*fsym(x); assert sp.simplify(Hp - (6*x - 2)) == 0                     # f 소거
H = integrate(6*x - 2, x) + C; assert expand(H - (3*x**2 - 2*x + C)) == 0
c4 = solve(H.subs(x, 1), C); assert c4 == [-1]
val4 = H.subs({x: 2, C: -1}); assert val4 == 7
# 구체적 f로 확인: f를 여러 개 바꾸어도 같은 값
for ff in (x, x**2 - 5, 3*x**3 + 2*x - 7, sp.Integer(4)):
    FF = integrate(ff, x) + Rational(3, 7)
    GG = integrate(3*ff + 6*x - 2, x); k = solve(GG.subs(x, 1) + C - 3*FF.subs(x, 1), C)[0]; GG = GG + k
    assert sp.simplify(GG.subs(x, 2) - 3*FF.subs(x, 2)) == 7
w4a = H.subs({x: 2, C: 0}); assert w4a == 8                                                           # 적분상수 무시
w4b = H.subs({x: 2, C: 1}); assert w4b == 9                                                           # C 부호 실수
chk(4, val4, [w4a, w4b])
print('ABLATION 4 G(1)=3F(1): 필요(빼면 적분상수가 정해지지 않음)')
H2 = integrate(sp.Integer(-2), x) + C; assert H2.subs({x: 2, C: solve(H2.subs(x, 1), C)[0]}) != val4
print('ABLATION 4 잔여항 6x: 필요(빼면 -2)')
print('ALL OK')
