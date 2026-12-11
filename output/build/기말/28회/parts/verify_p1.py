# -*- coding: utf-8 -*-
# p1.py (28회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Function
x, t, s, a, C = symbols('x t s a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ②
KEY = {1: ('I10', 'I10 후보_순위 3'), 2: ('M41', 'M41 후보_순위 1'), 3: ('M48', 'M48 후보_순위 4'), 4: ('I2', '자체 (가장 가까운 I2)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '개수', '중근',
                '실근', '만나', '교점', '접선', '접하', '넓이', '부정적분', '증가', '감소', '역함수', '부등식', '주기', '|'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert [n for n in IT if '수직선' in IT[n]['body'] or '속도' in IT[n]['body']] == [3]           # 수직선 운동은 3번 하나
assert [n for n in IT if re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', IT[n]['body'])] == [1]  # 적분으로 정의된 함수는 1번 하나

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    b = re.sub(r'\^\{?\d+\}?', '', IT[no]['body'])          # 지수는 빼고 본문에 쓰인 수
    b = re.sub(r'[xv]_\d', '', b)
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
# I10: f(x)-f(2)=(x-3)^3+a → x=2: a=1, f(3)-f(2)=a=1
aa = solve(((x - 3)**3 + a).subs(x, 2), a); assert aa == [1]
assert ((x - 3)**3 + 1).subs(x, 3) == 1                                                             # I10 = 1
f41 = x**3 - 3*x**2 + a
cand = [f41.subs(x, v) for v in [1, 4] + [r for r in solve(diff(f41, x), x) if 1 <= r <= 4]]
# 상수항이 공통이라 a=0에서 비교
c0 = [c.subs(a, 0) for c in cand]; M0, m0 = max(c0), min(c0)
assert solve(2*a + M0 + m0 - 20, a) == [4]                                                          # M41 = 4
X1, X2 = t**3 - 2*t**2 + 3*t, t**2 + 12*t
tt = [r for r in solve(diff(X1 - X2, t), t) if r >= 0]; assert tt == [3]
assert abs((X1 - X2).subs(t, 3)) == 27                                                              # M48 = 27
assert integrate(4*x**3 + 6*x, (x, 0, 1)) == 4                                                      # I2 = 4
print('원문 풀이 OK (I10=1, M41=4, M48=27, I2=4)')

# ===== 1번 =====
# ∫_x^2 f'(t)dt = f(2)-f(x) = (x-3)^3+a  (모든 x) — f를 일반 다항식으로 두지 않고 관계식에서 직접
g = (x - 3)**3 + a                                    # = f(2)-f(x)
a1 = solve(g.subs(x, 2), a); assert a1 == [1]                                                       # x=2 대입, 유일
val1 = -g.subs(a, 1).subs(x, 3); assert val1 == -1                                                  # f(3)-f(2) = -(f(2)-f(3))
# 실제 다항함수로 확인: f(x) = -(x-3)^3 - 1 + K
K = symbols('K'); f1 = -(x - 3)**3 - 1 + K
assert expand(integrate(diff(f1, x).subs(x, t), (t, x, 2)) - g.subs(a, 1)) == 0
assert f1.subs(x, 3) - f1.subs(x, 2) == -1
w1a = (((x - 3)**3) + 1).subs(x, 3); assert w1a == 1                                                # 방향 반전 누락(원문 답)
w1b = ((x - 3)**3).subs(x, 3); assert w1b == 0                                                      # a 누락
chk(1, val1, [w1a, w1b], 1)
print('ABLATION 1 적분 방향(아래끝 x): 필요(원문 방향이면 1)')
print('ABLATION 1 상수 a: 필요(a를 0으로 두면 x=2 대입에서 모순 0=-1 — 등식이 성립하지 않음)')
assert g.subs(a, 0).subs(x, 2) != 0

# ===== 2번 =====
f2 = x**3 - 3*x**2 + a
crit = [r for r in solve(diff(f2, x), x) if 1 <= r <= 4]; assert crit == [2]
vals = {v: f2.subs(x, v) for v in [1, 2, 4]}
M = max(vals.values(), key=lambda e: e.subs(a, 0)); m = min(vals.values(), key=lambda e: e.subs(a, 0))
assert (M, m) == (a + 16, a - 4)
sol2 = solve(M + m - 16, a); assert sol2 == [2]                                                     # 유일
val2 = sol2[0]
w2a = solve(f2.subs(x, 0) + f2.subs(x, 2) - 16, a)[0]; assert w2a == 10                             # 극댓값 f(0)을 최댓값으로
w2b = solve(M + m - 20, a)[0]; assert w2b == 4                                                      # 원문 답
chk(2, val2, [w2a, w2b], 2)
print('ABLATION 2 구간 [1,4]: 필요(실수 전체면 최대·최소 없음)')
print('ABLATION 2 M+m=16: 필요(빼면 a가 정해지지 않음)')

# ===== 3번 =====
x1, x2 = t**3 - t**2 - 7*t, t**2 + 8*t
D = expand(x1 - x2); assert factor(D) == t*(t - 5)*(t + 3)                                        # 결합 1의 인수 구조
dv = factor(diff(D, t)); assert dv == (t - 3)*(3*t + 5)
T = [r for r in solve(diff(D, t), t) if r >= 0]; assert T == [3]                                   # t≥0에서 유일
assert (x1.subs(t, 3), x2.subs(t, 3)) == (-3, 33)
val3 = abs(D.subs(t, 3)); assert val3 == 36
w3 = abs(x2.subs(t, 3)) - abs(x1.subs(t, 3)); assert w3 == 30                                       # 위치 부호 버림
chk(3, val3, [w3], 2)
assert diff(D, t).subs(t, 0) != 0                                                                   # t=0은 속도가 같지 않음
print('ABLATION 3 t≥0: 필요(빼면 t=-5/3도 속도가 같아 값이 둘)')
print('ABLATION 3 위치식: 필요(원문식이면 27)')

# ===== 4번 =====
f4 = integrate(4*x**3 - 4*x, x) + C
cr = solve(diff(f4, x), x); assert sorted(cr) == [-1, 0, 1]
mins = [r for r in cr if diff(f4, x, 2).subs(x, r) > 0]; assert sorted(mins) == [-1, 1]
assert len({f4.subs(x, r) for r in mins}) == 1                                                      # 극솟값 하나
Cs = solve(f4.subs(x, 1), C); assert Cs == [1]                                                      # 유일
val4 = f4.subs(C, 1).subs(x, 2); assert val4 == 9
w4 = f4.subs(C, 0).subs(x, 2); assert w4 == 8                                                       # 극댓값 f(0)=0으로 / C 누락
chk(4, val4, [w4], 1)
print('ABLATION 4 극솟값 0: 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 4 극솟값(극댓값이 아님): 필요(극댓값 0이면 C=0, 8)')
print('ALL OK')
