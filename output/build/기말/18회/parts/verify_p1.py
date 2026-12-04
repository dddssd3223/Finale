# -*- coding: utf-8 -*-
# p1.py (18회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, Abs, Piecewise
x, t, a = symbols('x t a', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 1, 3: 5, 4: 1}            # 분담표 ② ① ⑤ ① 그대로
KEY = {1: ('I54', 'I54 학교식_예상 2'), 2: ('J29', 'J29 학교식_예상 1'), 3: ('I7', 'I7 학교식_예상 2'), 4: ('M4', '자체 (가장 가까운 M4)')}
STEP = {1: 1, 2: 1, 3: 1, 4: 5}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = it['body'] + ''.join(c for _, c in it.get('cond', []))
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    assert '이러한' not in txt and '이와 같은' not in txt and 'ㄱ' not in txt
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

def num(s):
    if r'\dfrac' not in s: return sp.Integer(s.strip())
    s = s.replace(r'\dfrac', '').replace(' ', '')
    m = re.fullmatch(r'(-?)(?:\{(\d+)\}|(\d))(?:\{(\d+)\}|(\d+))', s)
    return (-1 if m[1] else 1) * Rational(int(m[2] or m[3]), int(m[4] or m[5]))

def chk(no, val, wrongs):
    ch = [num(s) for s in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    txt = IT[no]['body'] + ''.join(c for _, c in IT[no].get('cond', []))
    body_nums = {sp.Integer(n) for n in re.findall(r'\d+', txt)}
    good = (IT[no]['ans'] == WANT[no] and nsimplify(val) == ch[IT[no]['ans'] - 1] and len(set(ch)) == 5 and len(d) == 1
            and dd == STEP[no] and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w in ch and w != nsimplify(val) for w in ws)
            and abs(nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문·뼈대 풀이 =====
assert solve(integrate(4*x**3 + a, (x, 0, 1)) - 8, a) == [7]                                                         # I54 원문: 7
assert solve(integrate(4*x**3 + 3*a*x**2 + a, (x, -1, 1)) - 8, a) == [2]                                            # I54 학교식_예상 2: 2
vJ = Piecewise((t**2 - 1, t <= 1), (2*t - 2, True))
assert integrate(1 - t**2, (t, 0, 1)) + integrate(2*t - 2, (t, 1, 2)) == Rational(5, 3)                    # J29 원문: 5/3
assert integrate(2*t - t**2, (t, 0, 2)) + integrate(2*t - 4, (t, 2, 4)) == Rational(16, 3)                            # J29 학교식_예상 1: 16/3
fl = x**3 - 4*x; fr = -2*x**2 + 3*x + (fl.subs(x, 1) - (-2 + 3))
assert fl.subs(x, 1) + fr.subs(x, 2) == -9                                                                            # I7 원문: -9
gl = integrate(2 - 4*x, x); gr = -2*x + (gl.subs(x, 1) + 2)
assert gl.subs(x, 1) + gr.subs(x, 3) == -4                                                                             # I7 학교식_예상 2: -4
fM = Rational(1, 3)*x**3 + x**2 - 3*x + 1
assert max(fM.subs(x, c) for c in (-2, 1, 2)) - min(fM.subs(x, c) for c in (-2, 1, 2)) == 9                          # M4 원문: 9
print('원문·뼈대 풀이 OK (I54=7, 학교식2=2, J29=5/3, 학교식1=16/3, I7=-9, 학교식2=-4, M4=9)')

# ===== 1번 =====
I1 = integrate(4*x**3 + 3*a*x**2 + 2*a, (x, -1, 1)); assert expand(I1 - 6*a) == 0
s1 = solve(I1 - 60, a); assert s1 == [10]; val1 = s1[0]
w1 = solve(integrate(3*a*x**2, (x, 0, 1)) + integrate(2*a, (x, -1, 1)) - 60, a)[0]; assert w1 == 12               # x^2항을 [0,1]만
chk(1, val1, [w1])
assert solve(integrate(4*x**3 + 3*a*x**2 + 2*a, (x, 0, 1)) - 60, a) != [10]
print('ABLATION 1 아래끝 -1: 필요(0으로 두면 1+3a=60, a=59/3)')
assert solve(integrate(4*x**3 + 3*a*x**2 + 2*a, (x, -1, 1)) - 8, a) != [10]
print('ABLATION 1 값 60: 필요(값이 a를 정함)')

# ===== 2번 =====
v1 = (t - 1)**2 - 1
assert expand(v1 - t*(t - 2)) == 0 and v1.subs(t, 2) == 0 and diff(v1, t).subs(t, 2) == 2                        # 이음점 = 부호 변화점, v'(2)=a=2 정합
assert all(v1.subs(t, Rational(j, 10)) <= 0 for j in range(0, 21))
C = symbols('C'); v2 = 2*t + C
Cs = solve(v2.subs(t, 2) - v1.subs(t, 2), C); assert Cs == [-4]; v2 = v2.subs(C, -4)
assert all(v2.subs(t, Rational(j, 10)) >= 0 for j in range(20, 31))
val2 = integrate(-v1, (t, 0, 2)) + integrate(v2, (t, 2, 3)); assert val2 == Rational(7, 3)
assert sum(abs((v1 if (Rational(j, 1000) + Rational(1, 2000)) <= 2 else v2).subs(t, Rational(j, 1000) + Rational(1, 2000))) for j in range(3000)) / 1000 - val2 < Rational(1, 1000)
w2 = integrate(-v1, (t, 0, 2)) + integrate(2*t + v1.subs(t, 0), (t, 2, 3)); assert w2 == Rational(19, 3)            # v(0)=0으로 적분상수
chk(2, val2, [w2])
assert integrate(-v1, (t, 0, 2)) + integrate(3*(t - 2), (t, 2, 3)) != val2
print('ABLATION 2 (나) a=2: 필요(가속도가 바뀌면 둘째 구간 거리가 바뀜)')
assert integrate(-v1, (t, 0, 2)) + integrate(v2, (t, 2, 4)) != val2
print('ABLATION 2 끝 시각 3: 필요')
assert integrate(Abs(t**2 - 1), (t, 0, 2)) != integrate(-v1, (t, 0, 2))
print('ABLATION 2 (가) 평행이동꼴: 필요(원문 식 t^2-1이면 부호 변화점이 t=1로 바뀌어 이음점과 어긋남)')
assert integrate(v1, (t, 0, 2)) + integrate(v2, (t, 2, 3)) == Rational(-1, 3)                                       # 위치 변화량(선지 밖)

# ===== 3번 =====
fp = 4*Abs(x - 1) - 4*x
assert sp.simplify(fp.subs(x, Rational(1, 2)) - (4 - 8*Rational(1, 2))) == 0 and fp.subs(x, 2) == -4
val3 = 0 + integrate(4 - 8*x, (x, 0, 1)) + integrate(-4, (x, 1, 3)); assert val3 == -8
f3 = Piecewise((integrate(4 - 8*x, (x, 0, x)), x < 1), (integrate(4 - 8*x, (x, 0, 1)) - 4*(x - 1), True))
for xv in [Rational(j, 7) for j in range(-14, 28)]:                                                                  # f'=4|x-1|-4x, f(0)=0, 연속(미분가능) 확인
    h = Rational(1, 10**6)
    assert abs((f3.subs(x, xv + h) - f3.subs(x, xv)) / h - fp.subs(x, xv)) < Rational(1, 1000)
assert f3.subs(x, 0) == 0 and f3.subs(x, 3) == val3
w3 = integrate(4*(x - 1) - 4*x, (x, 0, 3)); assert w3 == -12                                                         # 절댓값을 풀지 않음
assert integrate(-4, (x, 0, 3)) == w3                                                                                # x≥1 식을 전 구간에
chk(3, val3, [w3])
print('ABLATION 3 f(0)=0: 필요(빼면 적분상수가 정해지지 않아 f(3) 미정)')
assert w3 != val3
print('ABLATION 3 절댓값: 필요(빼면 기울기가 -4로 일정해 -12)')

# ===== 4번 =====
f4 = x**3 - 12*x + 6
assert expand(diff(f4, x) - 3*(x + 2)*(x - 2)) == 0
crit = [r for r in solve(diff(f4, x), x) if -1 <= r <= 3]; assert crit == [2]
cands = [f4.subs(x, c) for c in [-1, 3] + crit]
M, m = max(cands), min(cands); assert (M, m) == (17, -10)
assert all(m <= f4.subs(x, -1 + Rational(j, 100)) <= M for j in range(0, 401))                                      # 구간 전수
val4 = M + m; assert val4 == 7
w4a = max(cands + [f4.subs(x, -2)]) + m; assert w4a == 12                                                             # 구간 밖 극대점 포함
w4b = M - m; assert w4b == 27                                                                                       # 원문처럼 M-m
chk(4, val4, [w4a, w4b])
assert set(num(c) for c in IT[4]['choices']) == {val4, w4a, M, f4.subs(x, -2), w4b}
cA = [f4.subs(x, c) for c in (-3, 3, -2, 2)]; assert max(cA) + min(cA) != val4
print('ABLATION 4 왼끝 -1: 필요(구간을 [-3,3]으로 넓히면 최댓값이 f(-2)=22라 12)')
cB = [f4.subs(x, c) for c in (-1, 1)]; assert max(cB) + min(cB) != val4
print('ABLATION 4 오른끝 3: 필요(구간 [-1,1]이면 단조감소라 17+(-5)=12)')
print('ALL OK')
