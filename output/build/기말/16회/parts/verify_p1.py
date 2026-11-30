# -*- coding: utf-8 -*-
# p1.py (16회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, factor, cancel
x, t, a, C = symbols('x t a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 1, 2: 3, 3: 5, 4: 2}            # 분담표 ① ③ ⑤ ② 그대로
KEY = {1: ('I18', 'I18 후보_순위 5'), 2: ('I53', 'I53 후보_순위 2'), 3: ('M42', 'M42 후보_순위 2'), 4: ('I49', '자체 (가장 가까운 I49)')}
STEP = {1: 2, 2: 1, 3: 1, 4: 2}            # 공차 1은 둘, 나머지 공차 2
assert sum(1 for v in STEP.values() if v == 1) == 2
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'cond' not in it and 'bogi' not in it and 'class="fig"' not in it['body']
    assert '<br' not in it['body'] and '<div' not in it['body'] and not any(l.startswith((' ', '\t')) for l in it['body'].split('\n'))
    assert '이러한' not in it['body'] and '이와 같은' not in it['body'] and 'ㄱ' not in it['body']
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', it['body'] + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

def chk(no, val, wrongs):
    ch = [nsimplify(s) for s in IT[no]['choices']]
    ws = [nsimplify(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    body_nums = {nsimplify(n) for n in re.findall(r'(?<![\w^])-?\d+', IT[no]['body'])} | {nsimplify(n) for n in re.findall(r'\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and nsimplify(val) == ch[IT[no]['ans'] - 1] and len(set(ch)) == 5 and len(d) == 1
            and dd == STEP[no] and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w in ch and w != nsimplify(val) for w in ws)
            and nsimplify(val) not in body_nums and abs(nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문·뼈대 풀이 =====
assert integrate(x**2 - x, (x, 0, 1)) + integrate(x + 1, (x, 1, 0)) + integrate(x**2 - 2*x - 1, (x, 1, 3)) == -3      # I18 원문: -3
assert integrate(x**3/(x + 2), (x, 1, 2)) - integrate(8/(x + 2), (x, 2, 1)) == Rational(10, 3)                       # LIVE2-03-077: 10/3
fo = diff(3*x**3 + 2*x, x); assert fo.subs(x, 1) == 11                                                              # I53 원문: 11
a184 = solve(2 + a + 1, a)[0]; assert a184 + diff(2*x**3 + a184*x**2 + 1, x).subs(x, 2) == 9                         # LIVE2-03-184: 9
h0 = x**3 - 3*x**2 - 9*x; assert sum(-h0.subs(x, r) for r in solve(diff(h0, x), x)) == 22                           # M42 원문: 22
h148 = x**3 + 3*x**2 - 9*x; assert sum(h148.subs(x, r) / 2 for r in solve(diff(h148, x), x)) == 11                  # LIVE1-02-148: 11
assert (integrate(6*x**2 + 5, x) + 3).subs(x, 1) == 10                                                              # I49 원문: 10
print('원문·뼈대 풀이 OK (I18=-3, LIVE077=10/3, I53=11, LIVE184=9, M42=22, LIVE148=11, I49=10)')

# ===== 1번 =====
E1 = integrate(x**3/(x + 2), (x, 0, 1)) + integrate(-8/(x + 2), (x, 1, 0)) + integrate(x**2 - 2*x + 4, (x, 1, 3))
val1 = sp.simplify(E1); assert val1 == 12                                                                            # 로그 항이 상쇄됨을 직접 확인
assert cancel((x**3 + 8)/(x + 2)) == x**2 - 2*x + 4
assert integrate(x**2 - 2*x + 4, (x, 0, 3)) == 12
w1 = integrate(x**2 + 2*x + 4, (x, 0, 1)) + integrate(x**2 - 2*x + 4, (x, 1, 3)); assert w1 == 14                    # 인수분해 부호 실수
chk(1, val1, [w1])
E1b = integrate(x**3/(x + 2), (x, 0, 1)) + integrate(8/(x + 2), (x, 1, 0)) + integrate(x**2 - 2*x + 4, (x, 1, 3))
assert sp.simplify(E1b).has(sp.log)
print('ABLATION 1 둘째 적분의 부호(-): 필요(빼면 로그가 남아 다항함수로 안 끝남)')
assert integrate(x**3/(x + 2), (x, 0, 1)) + integrate(-8/(x + 2), (x, 1, 0)) != val1
print('ABLATION 1 셋째 적분: 필요(빼면 10/3)')

# ===== 2번 =====
F2 = x**3 + a*x**2 + 3
asol = solve(F2.subs(x, 1), a); assert asol == [-4]                                                                   # 아래끝 대입으로 a 하나
f2 = diff(F2.subs(a, asol[0]), x); assert expand(f2 - (3*x**2 - 8*x)) == 0
assert expand(integrate(f2.subs(x, t), (t, 1, x)) - F2.subs(a, -4)) == 0                                             # 등식 성립 확인
val2 = f2.subs(x, 2); assert val2 == -4
w2 = F2.subs({a: -4, x: 2}); assert w2 == -5                                                                         # ∫_1^2 f를 f(2)로
chk(2, val2, [w2])
print('ABLATION 2 아래끝 1: 필요(아래끝이 정해지지 않으면 a가 안 정해져 f(2)=12+4a 미정)')

# ===== 3번 =====
h = x**3 - 6*x**2 - 15*x
crit = solve(diff(h, x), x); assert sorted(crit) == [-1, 5]
ext = [h.subs(x, r) for r in crit]; assert sorted(ext) == [-100, 8]
avals = [e / 4 for e in ext]                                                                                         # 방정식 h(x)=4a
for av in avals:
    assert len(set(sp.real_roots(sp.Poly(h - 4*av, x)))) == 2
# 전수: 4a가 극값이 아니면 근은 1개 또는 3개
for k in range(-150, 60):
    nr = len(set(sp.real_roots(sp.Poly(h - k, x))))
    assert (nr == 2) == (k in ext), k
val3 = sum(avals); assert val3 == -23
w3 = min(avals); assert w3 == -25                                                                                    # 극솟값 쪽만
chk(3, val3, [w3])
print('ABLATION 3 계수 4: 필요(1이면 합 -92)')

# ===== 4번 =====
f4 = integrate(6*x**2 - 2*x + 1, x) + C
Cs = solve(f4.subs(x, 1) - 4, C); assert Cs == [2]
val4 = f4.subs(C, 2).subs(x, 2); assert val4 == 16
assert 4 + integrate(6*x**2 - 2*x + 1, (x, 1, 2)) == 16
w4a = f4.subs(C, 0).subs(x, 2); assert w4a == 14                                                                     # 적분상수 빠뜨림
w4b = f4.subs(C, 4).subs(x, 2); assert w4b == 18                                                                     # C=f(1)로 둠(원문 습관)
chk(4, val4, [w4a, w4b])
print('ABLATION 4 f(1)=4: 필요(없으면 C 미정)')
print('ALL OK')
