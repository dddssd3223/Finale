# -*- coding: utf-8 -*-
# p1.py (29회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Piecewise
x, t, a, C1, C2 = symbols('x t a C1 C2', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ②
KEY = {1: ('J26', 'J26 학교식_예상 1'), 2: ('I7', 'I7 후보_순위 4'), 3: ('I52', 'I52 후보_순위 4'), 4: ('J3', '자체 (가장 가까운 J3)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '부정적분', '역함수', '부등식', '주기', '|', '절댓값'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음(18번 소재)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 수직선 운동 1번 하나, 접선 2번 하나, 증가(정의 꼴)·개수 4번 하나
assert [n for n in IT if '수직선' in IT[n]['body'] or '속도' in IT[n]['body']] == [1]
assert [n for n in IT if '접선' in IT[n]['body']] == [2]
assert [n for n in IT if '개수' in IT[n]['body']] == [4]

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    b = re.sub(r'\^\{?\d+\}?', '', IT[no]['body'])          # 지수(적분 위끝 포함)는 빼고 본문에 쓰인 수
    b = re.sub(r'x_\d', '', b)
    return {sp.Integer(n) for n in re.findall(r'\d+', b)}

def chk(no, val, wrongs, step):
    ch = [num(c) for c in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
assert solve(integrate(t**4 - 50*t + a, (t, 0, 5)) - 15, a) == [3]                                  # J26 = 3
fl = integrate(3*x**2 - 4, x); c2 = solve((-2*x**2 + 3*x + C2 - fl).subs(x, 1), C2)[0]              # f(0)=0 → 왼쪽 상수 0
fr = -2*x**2 + 3*x + c2
assert fl.subs(x, 1) + fr.subs(x, 2) == -9                                                          # I7 = -9
assert integrate(6*x**2 - 2*x + 1, (x, 0, 2)) == 14                                                 # I52 = 14
assert integrate(1 - x**3, (x, 0, 1)) + integrate(x**3 - 1, (x, 1, 2)) == Rational(7, 2)            # J3 = 7/2
print('원문 풀이 OK (J26=3, I7=-9, I52=14, J3=7/2)')

# ===== 1번 =====
v1 = t**3 - 2*t + a
assert integrate(t**3 - 2*t, (t, 0, 2)) == 0                                                        # 소거 설계 유지
s1 = solve(integrate(v1, (t, 0, 2)) - 6, a); assert s1 == [3]                                       # 유일
w1 = solve(v1.subs(t, 2) - 6, a); assert w1 == [2]                                                  # 위치 조건을 속도 조건으로
chk(1, s1[0], w1, 1)
print('ABLATION 1 원점 출발: 필요(빼면 처음 위치를 몰라 a가 정해지지 않음)')
print('ABLATION 1 t=2에서 위치 6: 필요(빼면 a가 정해지지 않음)')

# ===== 2번 =====
L, R = 3*x**2, 6*x - 3
assert L.subs(x, 1) == R.subs(x, 1) == 3                                                            # 경계에서 두 기울기 일치(원문 설계)
FR = integrate(R, x) + C1; FL = integrate(L, x) + C2
c1 = solve(FR.subs(x, 2) - 12, C1); assert c1 == [6]
c2 = solve((FL - FR.subs(C1, 6)).subs(x, 1), C2); assert c2 == [5]                                  # 연속 → 유일
val2 = FL.subs(C2, 5).subs(x, -1); assert val2 == 4
assert 12 - integrate(R, (x, 1, 2)) - integrate(L, (x, -1, 1)) == 4                                 # 정적분으로 다시 계산
w2a = FL.subs(C2, 6).subs(x, -1); assert w2a == 5                                                   # 연속을 쓰지 않고 같은 상수
w2b = 1 + 5; assert w2b == FR.subs(C1, 6).subs(x, 1) == 6                                           # (-1)^3 부호 실수 = f(1)에서 멈춘 값
chk(2, val2, [w2a, w2b], 1)
assert integrate(L, x).subs(x, 1) != integrate(R, x).subs(x, 1)                                     # 연속 조건이 일함
print('ABLATION 2 연속: 필요(빼면 왼쪽 상수가 정해지지 않음, 같은 상수로 두면 5)')
print('ABLATION 2 f(2)=12: 필요(빼면 값이 정해지지 않음)')

# ===== 3번 =====
val3 = integrate(3*x**2 + 1, (x, 0, 2)) - integrate(2*x - 1, (x, 2, 0)); assert val3 == 12
assert integrate(3*x**2 + 2*x, (x, 0, 2)) == 12
w3a = integrate(3*x**2 + 1, (x, 0, 2)) - integrate(2*x - 1, (x, 0, 2)); assert w3a == 8             # 방향을 뒤집지 않음
w3b = integrate(3*x**2 + 1, (x, 0, 2)); assert w3b == 10                                            # 첫째 적분만
chk(3, val3, [w3a, w3b], 2)
assert num(IT[3]['choices'][4]) == 14                                                               # 원문 답이 선지에
print('ABLATION 3 둘째 적분의 방향: 필요(같은 방향이면 8)')

# ===== 4번 =====
f4 = x**3 + a*x**2 + (a + 6)*x
assert expand(sp.discriminant(diff(f4, x), x) / 4 - (a**2 - 3*(a + 6))) == 0
assert factor(a**2 - 3*(a + 6)) == (a - 6)*(a + 3)
def inc(k):                                             # x1<x2 ⇒ f(x1)<f(x2) ⇔ 모든 x에서 f'≥0(다항함수, f'가 항등적으로 0이 아님)
    fp = diff(f4.subs(a, k), x)
    return sp.discriminant(fp, x) <= 0
good4 = [k for k in range(-40, 41) if inc(k)]
assert good4 == list(range(-3, 7)) and len(good4) == 10
for k in (-3, 6):                                       # 경계: f'가 완전제곱 → 증가
    assert factor(diff(f4.subs(a, k), x)) in (3*(x - 1)**2, 3*(x + 2)**2)
for k in (-4, 7):                                       # 경계 밖: f'<0인 x가 있음
    r = solve(diff(f4.subs(a, k), x), x); assert len(r) == 2
w4 = 6 - (-3); assert w4 == 9                                                                       # 개수를 차로 셈
assert len([k for k in good4 if sp.discriminant(diff(f4.subs(a, k), x), x) < 0]) == 8               # 등호를 뺀 값 8은 선지 밖
chk(4, len(good4), [w4], 1)
print('ABLATION 4 (a+6)x 항: 필요(빼면 a^2≤0, 1개)')
print('ABLATION 4 정수: 필요(실수면 개수가 정해지지 않음)')
print('ALL OK')
