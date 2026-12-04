# -*- coding: utf-8 -*-
# p1.py (20회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify
x, t, s, a, k = symbols('x t s a k', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 4, 3: 1, 4: 3}            # 분담표 ② ④ ① ③ 그대로
KEY = {1: ('M21', 'M21 학교식_예상 1'), 2: ('D12', 'D12 후보_순위 2'), 3: ('M44', 'M44 후보_순위 2'), 4: ('I56', '자체 (가장 가까운 I56)')}
STEP = {1: 1, 2: 1, 3: 1, 4: 1}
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
D0 = (t**3 - 4*t**2 + 5*t) - (2*t**2 - 7*t)
assert expand(D0 - ((t - 2)**3 + 8)) == 0
tt = [r for r in solve(D0 - 8, t) + solve(D0 + 8, t) if r.is_real and r >= 0]; assert tt == [2]
assert diff(t**3 - 4*t**2 + 5*t, t).subs(t, 2) == 1                                                   # M21 원문: 1
assert diff(D0, t).subs(t, 2) == 0                                                                    # 학교식_예상 1: 속도의 차 0
fD = -2*x**3 + 9*x**2 + 24*x - 3
r = sorted(solve(diff(fD, x), x)); assert r == [-1, 4] and r[1] - r[0] == 5                         # D12 원문: 5
gM = x**3 - 3*x**2
assert sorted({gM.subs(x, c) for c in solve(diff(gM, x), x)}) == [-4, 0]
assert [kk for kk in solve((-(k + 1)) * (-(k + 1) + 4), k) if kk > 0] == [3]                          # M44 원문: 3
hG = x**3 - 3*x**2 - 9*x
assert sum(-hG.subs(x, c) / 2 for c in solve(diff(hG, x), x)) == 11                                   # GEN1-02-090: 11
aa = [r_ for r_ in solve(integrate(3*x**2 + 2*x, (x, -a, a)) - Rational(1, 4), a) if r_.is_real]; assert aa == [Rational(1, 2)]
print('원문·뼈대 풀이 OK (M21=1, 학교식1=0, D12=5, M44=3, GEN090=11, I56 a=1/2 → 25)')

# ===== 1번 =====
x1 = t**3 - t**2 + 3*t; x2 = t**2 + t
D = expand(x1 - x2); assert D == t**3 - 2*t**2 + 2*t
for tv in [Rational(i, 20) for i in range(0, 200)]:
    assert D.subs(t, tv) >= 0                                                                         # t≥0에서 P가 항상 앞(−8 경우 없음)
times = sorted({r_ for r_ in solve(D - 4, t) + solve(D + 4, t) if r_.is_real and r_ >= 0}); assert times == [2]
assert expand(D - 4 - (t - 2)*(t**2 + 2)) == 0
v1 = diff(x1, t); v2 = diff(x2, t)
assert v1.subs(t, 2) == 11 and v2.subs(t, 2) == 5 and v1.subs(t, 2) > 0 and v2.subs(t, 2) > 0          # 둘 다 양수: '차'가 모호하지 않음
val1 = v1.subs(t, 2) - v2.subs(t, 2); assert val1 == 6
w1a = v2.subs(t, 2); assert w1a == 5                                                                  # Q의 속도만
w1b = diff(D, t, 2).subs(t, 2); assert w1b == 8                                                       # 가속도의 차
chk(1, val1, [w1a, w1b])
assert sorted({r_ for r_ in solve(D - 3, t) if r_.is_real and r_ >= 0}) != times
print('ABLATION 1 거리 4: 필요(바꾸면 시각이 바뀜)')
assert diff((t**3 - 4*t**2 + 5*t) - x2, t).subs(t, 2) != val1
print('ABLATION 1 x1 식: 필요')
print('ABLATION 1 t≥0: 필요(빼면 D=−4의 음의 실근 t를 따져야 함)')
neg = [r_ for r_ in solve(D + 4, t) if r_.is_real]; assert neg and all(r_ < 0 for r_ in neg)

# ===== 2번 =====
f2 = 2*x**3 - 3*x**2 - 36*x + 7
assert expand(diff(f2, x) - 6*(x + 2)*(x - 3)) == 0
cr = sorted(solve(diff(f2, x), x)); assert cr == [-2, 3]
assert diff(f2, x).subs(x, 0) < 0 and diff(f2, x).subs(x, 4) > 0 and diff(f2, x).subs(x, -3) > 0     # 감소 구간은 [−2, 3] 하나
val2 = cr[1] - cr[0]; assert val2 == 5
w2a = cr[1]; assert w2a == 3                                                                          # 오른쪽 극점
w2b = len(range(cr[0], cr[1] + 1)); assert w2b == 6                                                   # 정수 개수
chk(2, val2, [w2a, w2b])
print('ABLATION 2 감소 조건(x1<x2이면 f(x1)>f(x2)): 필요(증가로 읽으면 (−∞,−2)·(3,∞)라 최댓값 없음)')
print('ABLATION 2 a<b: 필요(구간이 정해지는 단서, 원문 그대로)')

# ===== 3번 =====
C1 = x**3 - x**2 + k; C2 = 2*x**2 - k - 2
dif = expand(C1 - C2); assert dif == x**3 - 3*x**2 + 2*k + 2
cnt = lambda kv: len({r_ for r_ in sp.Poly(dif.subs(k, kv), x).real_roots()})
ks = sorted({kk for kk in solve((-2*k - 2) * (-2*k - 2 + 4), k)}); assert ks == [-1, 1]
assert all(cnt(kv) == 2 for kv in ks)
for kv in [Rational(i, 8) for i in range(-40, 41)]:
    if kv not in ks: assert cnt(kv) != 2                                                              # 교점 2개는 k=±1뿐
val3 = [kv for kv in ks if kv > 0]; assert val3 == [1]; val3 = val3[0]
w3a = [kk for kk in solve((-k - 2 + 4), k)][0]; assert w3a == 2                                        # 계수 2 누락
w3b = [kk for kk in solve((-2*k + 2 + 4), k)][0]; assert w3b == 3                                      # 상수 부호 실수
chk(3, val3, [w3a, w3b])
print('ABLATION 3 양수: 필요(빼면 k=−1, 1 두 값)')
assert cnt(1) == 2 and cnt(0) == 3
print('ABLATION 3 교점 2: 필요(3이면 −1<k<1 범위)')

# ===== 4번 =====
g4 = expand((2*x + 1)*(x**2 + x - 1)); assert g4 == 2*x**3 + 3*x**2 - x - 1
I4 = expand(integrate(g4, (x, -a, a))); assert I4 == 2*a**3 - 2*a
sols4 = [r_ for r_ in solve(I4 - 120, a) if r_.is_real]; assert sols4 == [4]                         # 실근 하나
assert expand(I4 - 120 - 2*(a - 4)*(a**2 + 4*a + 15)) == 0
val4 = sols4[0]
werr = expand(2*integrate(g4, (x, 0, a))); assert werr == a**4 + 2*a**3 - a**2 - 2*a
w4 = [r_ for r_ in solve(werr - 120, a) if r_.is_real and r_ > 0]; assert w4 == [3]                  # 홀수차항까지 2배
chk(4, val4, [w4[0]])
assert [r_ for r_ in solve(integrate(2*x**3 + 3*x**2 - x, (x, -a, a)) - 120, a) if r_.is_real] != [4]
print('ABLATION 4 상수항 −1(곱의 −1): 필요(빼면 2a³=120, 정수 아님)')
assert [r_ for r_ in solve(I4 - 60, a) if r_.is_real] != [4]
print('ABLATION 4 우변 120: 필요')
print('ALL OK')
