# -*- coding: utf-8 -*-
# p1.py (26회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor
x, t, k, C = symbols('x t k C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 4, 3: 5, 4: 1}            # 분담표 ② ④ ⑤ ①
KEY = {1: ('M23', 'M23 학교식_예상 2'), 2: ('I49', 'I49 학교식_예상 1'), 3: ('M42', 'M42 후보_순위 4'), 4: ('J52', '자체 (가장 가까운 J52)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든', '개수', '중근'):
        assert bad not in txt, (no, bad)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[1]['body']      # 수직선 운동은 1번 하나
assert sum('넓이' in IT[n]['body'] for n in IT) == 1 and '넓이' in IT[4]['body']          # 넓이는 4번 하나
assert '실근' not in IT[3]['body'] and '개수' not in IT[3]['body']                        # 3번 개수 문장 금지

def num(s): return sp.Integer(s.strip())

def body_nums(no):
    s = re.sub(r'\^\d+', '', IT[no]['body'])          # 지수는 빼고 본문에 쓰인 수
    s = re.sub(r'x_\d', '', s)
    return {sp.Integer(n) for n in re.findall(r'\d+', s)}

def chk(no, val, wrongs):
    ch = [num(s) for s in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == 1
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
X1, X2 = t**3 - 5*t**2, -2*t**2 + 10*t
tt = [r for r in solve(X1 - X2, t) if r > 0]; assert tt == [5]
assert (diff(X1, t) - diff(X2, t)).subs(t, 5) == 35                                                # M23 = 35
F49 = integrate(6*x**2 + 5, x) + C
assert F49.subs(C, solve(F49.subs(x, 0) - 3, C)[0]).subs(x, 1) == 10                               # I49 = 10
h42 = x**3 - 3*x**2 - 9*x
ks = sorted(-h42.subs(x, r) for r in solve(diff(h42, x), x))
assert ks == [-5, 27] and sum(ks) == 22                                                             # M42 = 22
d52 = x - (x**2 - 5*x); S = integrate(d52, (x, 0, 6))
kk = [r for r in solve(integrate(d52, (x, 0, k)) - S/2, k) if r.is_real and 0 < r < 6]; assert kk == [3]   # J52 = 3
print('원문 풀이 OK (M23=35, I49=10, M42=22, J52=3)')

# ===== 1번 =====
x1, x2 = t**3 - 6*t**2 + t, t**2 - 9*t
D = expand(x1 - x2); assert factor(D) == t*(t - 2)*(t - 5)
meet = sorted(r for r in solve(D, t) if r > 0); assert meet == [2, 5]                               # t>0에서 만나는 시각 둘
T = meet[1]
p, q = diff(x1, t).subs(t, T), diff(x2, t).subs(t, T); assert (p, q) == (16, 1)
val1 = p - q; assert val1 == 15 == diff(D, t).subs(t, T)
first = (diff(x1, t) - diff(x2, t)).subs(t, meet[0]); assert first == -6                            # 첫 만남(선지 밖, 음수)
w1a = p; w1b = p + q
assert (w1a, w1b) == (16, 17)
chk(1, val1, [w1a, w1b])
assert first not in [num(c) for c in IT[1]['choices']]
print('ABLATION 1 두 번째로: 필요(첫 만남이면 -6, 순서를 정하지 않으면 값이 둘)')
assert solve(D, t).count(0) == 1
print('ABLATION 1 t>0: 필요(빼면 t=0도 만나는 순간이 되어 두 번째 만남이 t=2, 값 -6)')
assert (diff(D, t)).subs(t, sorted(solve(D, t))[1]) == -6

# ===== 2번 =====
f2p = 3*x**2 - 4*x + 1
F2 = integrate(f2p, x) + C
cs = solve(F2.subs(x, 0) - 3, C); assert cs == [3]                                                  # 유일
val2 = F2.subs(C, 3).subs(x, 2); assert val2 == 5
assert integrate(f2p, (x, 0, 2)) == 2
w2a = integrate(f2p, (x, 0, 2)); assert w2a == 2                                                    # 초기값 누락
F2b = integrate(3*x**2 - 4*x, x) + 3; w2b = F2b.subs(x, 2); assert w2b == 3                         # 상수항 1 누락
chk(2, val2, [w2a, w2b])
print('ABLATION 2 f(0)=3: 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 2 상수항 1: 필요(빼면 3)')

# ===== 3번 =====
f3 = x**3 - 12*x + 1
crit = solve(diff(f3, x), x); assert sorted(crit) == [-2, 2]
cand = sorted(f3.subs(x, r) for r in crit); assert cand == [-15, 17]                                # 직선 y=k가 접하는 k 후보
# y=k가 접함 ⇔ f(x)-k가 (x-a)^2 인수를 가짐 ⇔ 판별식 0 — 전수 확인
disc = sp.discriminant(f3 - k, x); kall = sorted(solve(disc, k)); assert kall == [-15, 17]
pos = [c for c in kall if c > 0]; assert pos == [17]                                                # 양수는 하나
val3 = pos[0]
w3a = abs(cand[0]); assert w3a == 15                                                                # 부호 버림
w3b = (x**3 - 12*x).subs(x, -2); assert w3b == 16                                                   # 상수항 누락
chk(3, val3, [w3a, w3b])
print('ABLATION 3 양수: 필요(빼면 k=-15도 접함)')
print('ABLATION 3 상수항 1: 필요(빼면 16)')

# ===== 4번 =====
f4 = x**2 - 8*x + 5
A, B = (-1, 14), (7, -2)
assert f4.subs(x, A[0]) == A[1] and f4.subs(x, B[0]) == B[1]                                        # 두 점이 곡선 위
m = Rational(B[1] - A[1], B[0] - A[0]); line = expand(m*(x - A[0]) + A[1]); assert line == -2*x + 12
d4 = expand(line - f4); assert expand(d4 + (x + 1)*(x - 7)) == 0
assert all(d4.subs(x, s) >= 0 for s in [Rational(i, 4) for i in range(-4, 29)])                    # -1≤x≤7에서 직선이 위
S4 = integrate(d4, (x, -1, 7))
sol4 = [r for r in solve(integrate(d4, (x, -1, k)) - S4/2, k) if r.is_real and -1 < r < 7]
assert sol4 == [3]                                                                                  # 구간 안에서 유일
val4 = sol4[0]
w4 = -Rational(-8, 2); assert w4 == 4                                                               # 곡선의 축
assert integrate(d4, (x, -1, 4)) != S4/2
chk(4, val4, [w4])
print('ABLATION 4 점 A: 필요(다른 할선이면 이등분선이 바뀜, 예: A 대신 (1,-2)이면 k=4)')
assert sp.Rational(1 + 7, 2) == 4
print('ABLATION 4 점 B: 필요(예: B 대신 (5,-10)이면 k=2)')
assert sp.Rational(-1 + 5, 2) == 2 and f4.subs(x, 5) == -10 and f4.subs(x, 1) == -2
print('ALL OK')
