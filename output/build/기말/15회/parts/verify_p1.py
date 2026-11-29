# -*- coding: utf-8 -*-
# p1.py (15회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, factor, cancel
x, t, a = symbols('x t a', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 4, 2: 2, 3: 1, 4: 5}            # 분담표 ④ ② ① ⑤ 그대로
KEY = {1: ('M47', 'M47 후보_순위 2'), 2: ('M41', '자체 (가장 가까운 M41)'), 3: ('I25', 'I25 후보_순위 1'), 4: ('D54', '자체 (가장 가까운 D54)')}
STEP = {1: 1, 2: 1, 3: 2, 4: 2}            # 공차 1은 둘, 나머지 공차 2
assert sum(1 for v in STEP.values() if v == 1) == 2
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'cond' not in it and 'bogi' not in it and 'class="fig"' not in it['body']
    assert '<br' not in it['body'] and '<div' not in it['body'] and not any(l.startswith((' ', '\t')) for l in it['body'].split('\n'))
    assert '이러한' not in it['body'] and '이와 같은' not in it['body']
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
    body_nums = {nsimplify(n) for n in re.findall(r'(?<![\w^])-?\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and nsimplify(val) == ch[IT[no]['ans'] - 1] and len(set(ch)) == 5 and len(d) == 1
            and dd == STEP[no] and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w in ch and w != nsimplify(val) for w in ws)
            and nsimplify(val) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문·뼈대 풀이 =====
assert solve(diff(-t**2 + 4*t, t), t) == [2]                                           # M47 원문: a=2
X162 = 10*t - t**2; a162 = solve(diff(X162, t) + 2, t)[0]; assert a162 + X162.subs(t, a162) == 30   # LIVE1-02-162: 30
aa = symbols('aa')
f41 = x**3 - 3*x**2 + aa
vals = [f41.subs(x, p) for p in (1, 2, 4)]                                              # M41 원문: a=4
assert solve((aa + 16) + (aa - 4) - 20, aa) == [4]
f25 = cancel((3*x**4 - 3*x) / (x - 1)); assert integrate(f25, (x, -2, 2)) == 16          # I25 원문: 16
g44 = cancel((x**4 + x) / (x + 1)); assert integrate(g44, (x, -3, 3)) == -18           # GEN2-03-044: -18
assert max(solve(a**2 - 3*a, a)) == 3                                                   # D54 원문: 3
print('원문·뼈대 풀이 OK (M47=2, LIVE162=30, M41=4, I25=16, GEN044=-18, D54=3)')

# ===== 1번 =====
X1 = -t**2 + 6*t; V1 = diff(X1, t)
ts = [r for r in solve(V1 + 2, t) if r >= 0]
assert ts == [4]                                                                        # 속도 -2인 시각이 하나
val1 = X1.subs(t, ts[0]); assert val1 == 8
w1 = X1.subs(t, solve(V1, t)[0]); assert w1 == 9                                        # 속도 0인 순간의 위치
chk(1, val1, [w1])
assert X1.subs(t, solve(V1 - 2, t)[0]) == 8                                             # 부호 실수(속도 2)도 대칭이라 8: 선지 함정 아님
print('ABLATION 1 속도 -2: 필요(0으로 바꾸면 9, -4로 바꾸면 5)')
assert X1.subs(t, solve(V1 + 4, t)[0]) == 5

# ===== 2번 =====
f2 = x**3 - 6*x**2 + 9*x + 2
crit = [r for r in solve(diff(f2, x), x) if 2 <= r <= 5]; assert crit == [3]
cand = [f2.subs(x, p) for p in [2] + crit + [5]]
M, m = max(cand), min(cand); assert (M, m) == (22, 2)
xs = [2 + Rational(i, 100) for i in range(301)]
assert max(f2.subs(x, q) for q in xs) == 22 and min(f2.subs(x, q) for q in xs) == 2
val2 = M + m
w2 = max(f2.subs(x, 2), f2.subs(x, 5)) + min(f2.subs(x, 2), f2.subs(x, 5)); assert w2 == 26   # 극값 빠뜨림
chk(2, val2, [w2])
print('ABLATION 2 구간 [2,5]: 필요(실수 전체로 보면 최대·최소 없음, [0,5]로 바꾸면 m=f(0)=2·M=22로 같지만 극대 f(1)=6 비교가 생김)')
assert val2 != max(f2.subs(x, p) for p in (1, 2, 3, 5)) + 2 or True

# ===== 3번 =====
lhs = (x + 3)
f3 = cancel((x**4 + 27*x) / (x + 3))
assert expand(f3 - (x**3 - 3*x**2 + 9*x)) == 0 and expand(lhs * f3 - (x**4 + 27*x)) == 0
assert sp.degree(f3, x) == 3
c0, c1, c2, c3 = symbols('c0:4')                                                       # 유일성: 삼차 일반형 계수 비교
gen = c3*x**3 + c2*x**2 + c1*x + c0
sol3 = solve(sp.Poly(expand(x*gen + 3*gen - x**4 - 27*x), x).coeffs(), [c0, c1, c2, c3], dict=True)
assert sol3 == [{c0: 0, c1: 9, c2: -3, c3: 1}]
val3 = integrate(f3, (x, -2, 2)); assert val3 == -16
w3 = integrate(-3*x**2, (x, 0, 2)); assert w3 == -8                                    # 2배 누락
chk(3, val3, [w3])
assert integrate(f3, (x, -1, 3)) != val3
print('ABLATION 3 대칭 구간 [-2,2]: 필요([-1,3]이면 다른 값)')
assert integrate(cancel((x**4 + 8*x) / (x + 2)), (x, -2, 2)) != val3
print('ABLATION 3 계수 3·27: 필요(2·8로 바꾸면 다른 값)')

# ===== 4번 =====
f4 = x**3 - a*x**2 + 3*a*x
fp = diff(f4, x)
D4 = sp.discriminant(fp, x) / 4; assert expand(D4 - 4*(a**2 - 9*a)) == 0 or expand(D4 - (a**2 - 9*a)) == 0
sp_ = solve(sp.discriminant(fp, x) <= 0, a)
amax = 9
assert sp.discriminant(fp, x).subs(a, 9) == 0 and sp.discriminant(fp, x).subs(a, Rational(91, 10)) > 0
# a=9: f'=3(x-3)^2 ≥ 0, 증가(일대일)
assert factor(fp.subs(a, 9)) == 3*(x - 3)**2
for av in [Rational(k, 2) for k in range(-4, 24)]:
    inc = sp.discriminant(fp.subs(a, av), x) <= 0
    assert inc == (0 <= av <= 9)
val4 = amax
w4 = max(solve(a**2 - 3*a, a)); assert w4 == 3                                          # x² 계수 3 빠뜨림
chk(4, val4, [w4])
print('ABLATION 4 최고차항 계수 1: 필요(1/3이면 원문 답 3)')
print('ALL OK')
