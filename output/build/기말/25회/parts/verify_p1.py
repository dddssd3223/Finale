# -*- coding: utf-8 -*-
# p1.py (25회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, Function
x, t, a, C = symbols('x t a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 1, 4: 2}            # 분담표 ③ ⑤ ① ②
KEY = {1: ('M52', 'M52 후보_순위 3'), 2: ('M41', 'M41 후보_순위 5'), 3: ('I4', 'I4 학교식_예상 2'), 4: ('I53', '자체 (가장 가까운 I53)')}
STEP = {1: 3, 2: 2, 3: 5, 4: 1}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '넓이', '둘러싸인', '가능한 모든', '중근'):
        assert bad not in txt, (no, bad)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[1]['body']     # 수직선 운동은 1번 하나
assert not any('실근' in IT[n]['body'] or '만나' in IT[n]['body'] or '접선' in IT[n]['body'] for n in IT)
assert '극솟값' in IT[3]['body'] and '극' not in IT[4]['body']                           # 3·4번 묻는 방식이 다름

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
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
xo = t**3 - Rational(3, 2)*t**2 - 6*t
vo = diff(xo, t); ro = [r for r in solve(vo, t) if r > 0]; assert ro == [2]
assert diff(vo, t).subs(t, 2) == 9                                                                  # M52 = 9
fo = x**3 - 3*x**2 + a
cand = [fo.subs(x, p) for p in [1, 4] + [r for r in solve(diff(fo, x), x) if 1 <= r <= 4]]
Mo = max(cand, key=lambda e: e.subs(a, 0)); mo = min(cand, key=lambda e: e.subs(a, 0))
assert solve(Mo + mo - 20, a) == [4]                                                                # M41 = 4
f4o = Function('f')
Cs = symbols('Cs'); fo4 = integrate(12*x**2 - 2, x) + Cs                                              # x f' = 12x^3 - 2x
Fo4 = x*fo4 - 3*x**4 + x**2
assert sp.simplify(diff(Fo4, x) - fo4) == 0
cc = solve(Fo4.subs(x, 1) - 5, Cs); assert cc == [5] and fo4.subs(Cs, 5).subs(x, -1) == 3             # I4 = 3
assert diff(3*x**3 + 2*x, x).subs(x, 1) == 11                                                        # I53 = 11
print('원문 풀이 OK (M52=9, M41=4, I4=3, I53=11)')

# ===== 1번 =====
X1 = t**3 + Rational(3, 2)*t**2 - 36*t
v1 = diff(X1, t); a1 = diff(v1, t)
assert expand(v1 - 3*(t + 4)*(t - 3)) == 0 and a1 == 6*t + 3
rts = solve(v1, t); pos = [r for r in rts if r > 0]; assert sorted(rts) == [-4, 3] and pos == [3]
assert v1.subs(t, 1) < 0 and v1.subs(t, 4) > 0                                                      # t=3에서 부호 바뀜(방향 전환)
val1 = a1.subs(t, 3); assert val1 == 21
w1a = a1.subs(t, 4); assert w1a == 27                                                               # 인수분해 부호 실수(t=4)
w1b = (6*t - 3).subs(t, 3); assert w1b == 15                                                        # 원문 가속도식 부호 그대로
assert a1.subs(t, -4) not in (15, 18, 21, 24, 27)                                                   # 음수근 대입은 선지 밖
chk(1, val1, [w1a, w1b])
print('ABLATION 1 t≥0(출발한 후): 필요(빼면 t=-4도 속도 0, 가속도 -21)')
print("ABLATION 1 '운동 방향이 바뀌는 시각': 필요(t=0 출발 순간이면 가속도", a1.subs(t, 0), ')')

# ===== 2번 =====
f2 = x**3 - 9*x**2 + 24*x + a
crit = solve(diff(f2, x), x); assert sorted(crit) == [2, 4]
pts = [0, 5] + [r for r in crit if 0 <= r <= 5]
vals = {p: expand(f2.subs(x, p) - a) for p in pts}
assert vals == {0: 0, 5: 20, 2: 20, 4: 16}
M2 = a + max(vals.values()); m2 = a + min(vals.values())
sol2 = solve(M2 + m2 - 28, a); assert sol2 == [4]                                                    # 유일
val2 = sol2[0]
w2 = solve((a + 20) + (a + 16) - 28, a)[0]; assert w2 == -4                                          # 극솟값을 최솟값으로
chk(2, val2, [w2])
print('ABLATION 2 닫힌구간 왼끝 0: 필요(왼끝을 1로 바꾸면 f(1)=a+16이라 m=a+16, a=-4)')
assert expand(f2.subs(x, 1) - a) == 16
print('ABLATION 2 M+m=28: 필요(빼면 a가 정해지지 않음)')

# ===== 3번 =====
f3 = 4*x**3 - 12*x**2 + C
F3 = x*f3 - 3*x**4 + 8*x**3
assert sp.simplify(diff(F3, x) - f3) == 0                                                           # F'=f 항등식 확인
# 일반 다항함수 f(차수 5 이하)로 전수: 항등식 F'=f에서 f의 꼴이 위 꼴뿐
cs = symbols('c0:6'); fg = sum(cs[i]*x**i for i in range(6))
Fg = x*fg - 3*x**4 + 8*x**3
eqs = sp.Poly(expand(diff(Fg, x) - fg), x).coeffs()
sg = solve(eqs, cs[1:], dict=True); assert len(sg) == 1
fgen = fg.subs(sg[0]); assert expand(fgen - (4*x**3 - 12*x**2 + cs[0])) == 0
Cv = solve(F3.subs(x, 1) - 4, C); assert Cv == [7]
fx = f3.subs(C, 7)
cr = solve(diff(fx, x), x); assert sorted(cr) == [0, 2]
assert diff(fx, x, 2).subs(x, 2) > 0 and diff(fx, x, 2).subs(x, 0) < 0
val3 = fx.subs(x, 2); assert val3 == -9
w3a = f3.subs(C, solve(f3.subs(x, 1) - 4, C)[0]).subs(x, 2); assert w3a == -4                         # F(1)을 f(1)로
w3b = f3.subs(C, solve(f3.subs(x, 1) - 9, C)[0]).subs(x, 2); assert w3b == 1                          # 이항 부호 실수 f(1)=9
assert fx.subs(x, 0) == 7 and 7 not in [num(c) for c in IT[3]['choices']]                            # 극댓값은 선지 밖
chk(3, val3, [w3a, w3b])
print('ABLATION 3 F(1)=4: 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 3 P의 8x^3: 필요(빼면 f=4x^3+C, 극값 없음)')

# ===== 4번 =====
f4 = diff(x**3 + a*x**2 + 5*x, x)
assert expand(f4 - (3*x**2 + 2*a*x + 5)) == 0
sa = solve(f4.subs(x, 1) - 2, a); assert sa == [-3]                                                  # 유일
val4 = f4.subs(a, -3).subs(x, 3); assert val4 == 14
assert integrate(f4.subs(a, -3), (x, 0, x)) == x**3 - 3*x**2 + 5*x                                   # 항등식 성립(아래끝 0에서 0)
w4 = (x**3 - 3*x**2 + 5*x).subs(x, 3); assert w4 == 15                                               # 적분값을 f(3)으로
w4x = f4.subs(a, solve((x**3 + a*x**2 + 5*x).subs(x, 1) - 2, a)[0]).subs(x, 3)                       # 우변에 f(1)=2를 넣는 착각
print('  참고: 우변에 x=1을 넣어 a를 구하면', w4x, '(선지 밖)')
chk(4, val4, [w4])
print('ABLATION 4 f(1)=2: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 4 아래끝 0: 필요(아래끝이 0이 아니면 x=아래끝에서 우변이 0이어야 해 a가 따로 정해짐)')
print('ALL OK')
