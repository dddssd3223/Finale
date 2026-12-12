# -*- coding: utf-8 -*-
# p1.py (19회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify
x, t, s, a = symbols('x t s a', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ② 그대로
KEY = {1: ('J55', 'J55 후보_순위 2'), 2: ('D55', 'D55 학교식_예상 2'), 3: ('I52', 'I52 후보_순위 3'), 4: ('I21', '자체 (가장 가까운 I21)')}
STEP = {1: 2, 2: 1, 3: 1, 4: 2}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    assert '이러한' not in txt and '이와 같은' not in txt and 'ㄱ' not in txt and '오직 하나' not in txt
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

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

# ===== 원문·뼈대 풀이 =====
kk = [r for r in solve(integrate(s**2 - s, (s, 0, t)) - integrate(s, (s, 0, t)), t) if r > 0]; assert kk == [3]       # J55 원문: 3
assert abs((t**2 - t - t).subs(t, 3)) == 3                                                                            # LIVE146: 만나는 순간 속도 차 3
aD = solve(diff(x**3 + a*x + 9, x).subs(x, -1), a); assert aD == [-3]
assert (x**3 - 3*x + 9).subs(x, 1) == 7                                                                               # D55 원문: 극솟값 7
assert (x**3 - 3*x + 9).subs(x, -1) + 7 == 18                                                                         # 학교식_예상 2: 합 18
assert (x**3 - 12*x + 12).subs(x, 2) == -4                                                                              # GEN1-01-099: -4
assert integrate(6*x**2 - 2*x + 1, (x, 0, 2)) == 14                                                                   # I52 원문: 14
assert integrate(6*x**2 - 2*x + 1, (x, -1, 2)) == 18                                                                  # 학교식_예상 2: 18
fI = symbols('c0:4'); fpoly = sum(fI[i]*x**i for i in range(4))
r21 = integrate(3*fpoly, (x, 1, 3)) + integrate((3*x - 1)*diff(fpoly, x), (x, 1, 3))
assert expand(r21 - (8*fpoly.subs(x, 3) - 2*fpoly.subs(x, 1))) == 0                                                    # I21 원문: 8f(3)-2f(1)=0 → 1/4
print('원문·뼈대 풀이 OK (J55=3, LIVE146=3, D55=7, 학교식2=18, I52=14, 학교식2=18, I21: 8f(3)=2f(1) → 1/4)')

# ===== 1번 =====
v1 = 3*t**2 - 2*t; v2 = 2*t
xP = integrate(v1.subs(t, s), (s, 0, t)); xQ = integrate(v2.subs(t, s), (s, 0, t))
assert expand(xP - xQ - t**2*(t - 2)) == 0
meet = [r for r in solve(xP - xQ, t) if r > 0]; assert meet == [2]                                                      # 출발 후 다시 만나는 시각 유일
val1 = diff(v1, t).subs(t, meet[0]); assert val1 == 10
eqv = [r for r in solve(v1 - v2, t) if r > 0]; assert eqv == [Rational(4, 3)]
w1a = diff(v1, t).subs(t, eqv[0]); assert w1a == 6                                                                     # 속도가 같은 시각
w1b = v1.subs(t, 2); assert w1b == 8                                                                                    # 가속도 대신 속도
chk(1, val1, [w1a, w1b])
assert [r for r in solve(integrate(s**2 - s, (s, 0, t)) - xQ, t) if r > 0] != meet
print('ABLATION 1 v1=3t^2-2t: 필요(원문 t^2-t로 두면 만나는 시각이 바뀜)')
assert [r for r in solve(xP - integrate(4*s, (s, 0, t)), t) if r > 0] != meet
print('ABLATION 1 v2=2t: 필요')
print('ABLATION 1 동시에 원점 출발: 필요(출발점이 다르면 x_P-x_Q에 상수가 붙어 만나는 시각이 바뀜)')

# ===== 2번 =====
f2 = x**3 - 9*x**2 + 24*x - 10
assert expand(diff(f2, x) - 3*(x - 2)*(x - 4)) == 0
cr = sorted(solve(diff(f2, x), x)); assert cr == [2, 4]
minpts = [c_ for c_ in cr if diff(f2, x, 2).subs(x, c_) > 0]; assert minpts == [4]                                    # 극소는 x=4 하나
val2 = f2.subs(x, 4); assert val2 == 6
w2 = f2.subs(x, 2); assert w2 == 10                                                                                     # 극댓값(극소점 혼동)
chk(2, val2, [w2])
assert (x**3 - 9*x**2 + 24*x).subs(x, 4) != val2
print('ABLATION 2 상수항 -10: 필요(극솟값이 상수항만큼 움직임)')

# ===== 3번 =====
g3 = 3*x**2 + 2*x - 2
F3 = integrate(g3, x); assert expand(F3 - (x**3 + x**2 - 2*x)) == 0
val3 = integrate(g3, (x, -1, 2)); assert val3 == 6 and F3.subs(x, 2) == 8 and F3.subs(x, -1) == 2
w3 = integrate(3*x**2 - 2, (x, -1, 2)); assert w3 == 3                                                                  # 홀수차항을 지움
chk(3, val3, [w3])
assert integrate(g3, (x, 0, 2)) != val3
print('ABLATION 3 아래끝 -1: 필요(0이면 8)')
assert integrate(g3, (x, -2, 2)) != val3
print('ABLATION 3 비대칭: 필요(대칭 구간 [-2,2]이면 홀수차항이 사라져 값이 다름)')

# ===== 4번 =====
c = symbols('c0:6'); fp = sum(c[i]*x**i for i in range(6))                                                             # 5차 이하 일반 다항식
lhs = integrate(fp, (x, 0, 2)) + integrate(x*diff(fp, x), (x, 0, 2))
assert expand(lhs - 2*fp.subs(x, 2)) == 0                                                                                # 항등: ∫f+∫xf'=2f(2)
sols = solve([fp.subs(x, 2) - 2, integrate(x*diff(fp, x), (x, 0, 2)) - 3], [c[0], c[1]], dict=True)
assert len(sols) == 1
val4 = sp.simplify(integrate(fp, (x, 0, 2)).subs(sols[0])); assert val4 == 1                                            # 나머지 계수와 무관하게 1
ex = Rational(3, 2)*x - 1
assert ex.subs(x, 2) == 2 and integrate(x*diff(ex, x), (x, 0, 2)) == 3 and integrate(ex, (x, 0, 2)) == 1                  # 예시 함수
ex2 = x**2 + c[1]*x + c[0]
e2 = solve([ex2.subs(x, 2) - 2, integrate(x*diff(ex2, x), (x, 0, 2)) - 3], [c[0], c[1]], dict=True)[0]
assert integrate(ex2.subs(e2), (x, 0, 2)) == 1                                                                           # 이차 예시도 1
w4a = 2 - 3; assert w4a == -1                                                                                            # x=2를 곱하지 않음
w4b = 4 + 3; assert w4b == 7                                                                                             # 합 대신 차
chk(4, val4, [w4a, w4b])
assert sp.simplify(integrate(fp, (x, 0, 2)).subs(solve([fp.subs(x, 2) - 5, integrate(x*diff(fp, x), (x, 0, 2)) - 3], [c[0], c[1]], dict=True)[0])) != val4
print('ABLATION 4 f(2)=2: 필요(빼면 값이 정해지지 않음, f(2)=5면 7)')
assert len(set(sp.simplify(integrate(fp, (x, 0, 2)).subs(solve([fp.subs(x, 2) - 2, c[2] - k], [c[0], c[2]], dict=True)[0])) for k in (0, 1))) == 2
print('ABLATION 4 ∫xf\'=3: 필요(빼면 값이 정해지지 않음)')
print("ABLATION 4 아래끝 0: 필요(0이 아니면 끝값에 f(아래끝)이 남아 값이 정해지지 않음)")
fp1 = fp; l1 = integrate(fp1, (x, 1, 2)) + integrate(x*diff(fp1, x), (x, 1, 2)); assert expand(l1 - (2*fp1.subs(x, 2) - fp1.subs(x, 1))) == 0
print('ALL OK')
