# -*- coding: utf-8 -*-
# p1.py (22회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, Abs, Piecewise
x, t, a, k = symbols('x t a k', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 4, 3: 1, 4: 3}            # 분담표 ② ④ ① ③ 그대로
KEY = {1: ('I55', 'I55 후보_순위 2'), 2: ('M41', 'M41 후보_순위 4'), 3: ('J31', 'J31 학교식_예상 2'), 4: ('I27', '자체 (가장 가까운 I27)')}
STEP = {1: 1, 2: 1, 3: 2, 4: 2}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    assert '이러한' not in txt and '이와 같은' not in txt and 'ㄱ' not in txt and '오직 하나' not in txt and '합은' not in txt and '속한' not in txt
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert not any('넓이' in IT[n]['body'] for n in IT)                                                  # 같은 쪽 넓이 없음
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[3]['body']                  # 수직선 운동은 3번 하나
assert not any('|f' in IT[n]['body'] for n in IT)                                                    # |f| 장치 없음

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
assert integrate(x + Abs(x - 3), (x, 1, 4)) == 10                                                   # I55 원문 10
assert integrate(x + Abs(x - 1), (x, 0, 4)) == 13                                                   # 학교식_예상 1: 13
fM = x**3 - 3*x**2 + a
M0, m0 = extrema(fM, 1, 4); assert solve(M0 + m0 - 20, a) == [4]                                     # M41 원문 a=4
for aa, want in ((0, 16), (-12, 16)):                                                                # v3_추가 1: a=0, -12에서 k 최솟값 16
    Mv, mv = extrema(fM.subs(a, aa), 1, 4); assert sp.Max(Mv, -mv) == want
v0 = -3*t**2 + 3*t + 6
assert [r for r in solve(v0, t) if r > 0] == [2] and integrate(v0, (t, 0, 2)) == 10                 # J31 원문 10
D0 = integrate(-3*t**2 + 4*t + 15, (t, 0, t)); assert sp.factor(D0) == sp.factor(-t*(t - 5)*(t + 3)) and D0.subs(t, 3) == 36   # 학교식_예상 2: 36
assert solve(2*(a**3 - 7*a) + 12, a) == [-3, 1, 2]                                                   # I27 원문 근 1, 2, -3 → 합 3
print('원문·뼈대 풀이 OK (I55=10, 학교식1=13, M41 a=4, v3_추가1 k=16, J31=10, 학교식2=36, I27=3)')

# ===== 1번 =====
g1 = x**2 - x + Abs(x - 1)
val1 = integrate(g1, (x, 0, 3)); assert val1 == 7
assert integrate(x**2 - 2*x + 1, (x, 0, 1)) + integrate(x**2 - 1, (x, 1, 3)) == 7                   # 해설 그대로
w1 = integrate(x**2 - 1, (x, 0, 3)); assert w1 == 6                                                  # |x-1|=x-1로 전 구간
chk(1, val1, [w1])
assert integrate(-x + Abs(x - 1), (x, 0, 3)) == -2
print('ABLATION 1 이차항 x^2: 필요(빼면 -2)')
assert integrate(x**2 - x + (x - 1), (x, 0, 3)) != val1
print('ABLATION 1 절댓값: 필요(빼면 6)')
assert integrate(g1, (x, 1, 3)) != val1
print('ABLATION 1 아래끝 0: 필요(꺾이는 점 왼쪽 조각이 사라지면 값 바뀜)')

# ===== 2번 =====
f2 = x**3 - 3*x**2 - 8
assert sorted(solve(diff(f2, x), x)) == [0, 2]                                                       # 0은 구간 밖, 2는 안
assert (f2.subs(x, 1), f2.subs(x, 2), f2.subs(x, 4)) == (-10, -12, 8)
M2, m2 = extrema(f2, 1, 4); assert (M2, m2) == (8, -12)
# k의 최솟값: 모든 x in [1,4]에서 -k<=f<=k  ⇔  k>=max(M, -m). 촘촘한 격자로도 확인
val2 = sp.Max(M2, -m2); assert val2 == 12
grid = [Rational(i, 1000) for i in range(1000, 4001)]
assert max(abs(f2.subs(x, g)) for g in grid[::7] + [Rational(2)]) == 12
w2 = sp.Max(f2.subs(x, 1), f2.subs(x, 4), -f2.subs(x, 1), -f2.subs(x, 4)); assert w2 == 10          # 극점을 빼고 끝값만
assert M2 == 8 and 8 not in [num(c) for c in IT[2]['choices']]                                       # 최댓값만 본 8은 선지 밖(습관 오답)
chk(2, val2, [w2])
Ma, ma = extrema(f2, 0, 4); assert sp.Max(Ma, -ma) == 12
Mb, mb = extrema(f2, 1, 5); assert sp.Max(Mb, -mb) != val2
print('ABLATION 2 구간 끝 4: 필요(5이면 최댓값 42가 이김, 답 바뀜)')
f2b = x**3 - 3*x**2
Mc, mc = extrema(f2b, 1, 4); assert sp.Max(Mc, -mc) != val2
print('ABLATION 2 상수항 -8: 필요(빼면 16)')
print('ABLATION 2 왼쪽 부등식 -k<=f: 필요(빼면 f<=k만 남아 k의 최솟값 8)')
assert M2 != val2

# ===== 3번 =====
v3 = -3*t**2 + 12*t + 15
assert sp.factor(v3) == sp.factor(-3*(t - 5)*(t + 1))
D3 = integrate(v3, (t, 0, t)); assert expand(D3 - (-t**3 + 6*t**2 + 15*t)) == 0
meet = [r for r in solve(D3, t) if r.is_real and r > 0]; assert len(meet) == 1 and sp.simplify(meet[0] - (3 + 2*sp.sqrt(6))) == 0
T = meet[0]
assert all(D3.subs(t, Rational(i, 100)) > 0 for i in range(1, int(T * 100)))                          # 다시 만날 때까지 P가 앞(거리 = 위치 차)
cand = [D3.subs(t, 0), sp.expand(D3.subs(t, T))] + [D3.subs(t, r) for r in solve(v3, t) if 0 < r < T]
val3 = sp.Max(*cand); assert val3 == 100 and D3.subs(t, 5) == 100
w3 = integrate(v3, (t, -1, 5)); assert w3 == 108                                                     # 음수 근 -1부터 적분
assert integrate(v3, (t, 0, 2)) == 46 and sp.Max(*[v3.subs(t, r) for r in (2,)]) == 27              # 속도 차의 꼭짓점 t=2를 쓴 값 46·27은 선지 밖
chk(3, val3, [w3])
assert abs(D3.subs(t, 10)) > val3
print('ABLATION 3 다시 만날 때까지: 필요(빼면 t→∞에서 거리가 한없이 커져 최댓값 없음)')
D3b = integrate(-3*t**2 + 12*t, (t, 0, t)); assert D3b.subs(t, 4) != val3
print('ABLATION 3 상수항 15: 필요(빼면 t=4에서 32)')
print('ABLATION 3 동시에 원점 출발: 필요(출발 위치가 다르면 위치 차에 상수가 더해져 값 바뀜)')

# ===== 4번 =====
c = symbols('c0:6')
odd = c[1]*x + c[3]*x**3 + c[5]*x**5
for oddp in (0, odd, 7*x**3 - x, x**5 + 4*x):
    f4 = Rational(3, 2)*x**2 - 1 + oddp
    assert expand(f4 + f4.subs(x, -x) - (3*x**2 - 2)) == 0
    assert sp.simplify(integrate(f4, (x, -2, 2)) - 4) == 0
# 일반 다항식(5차까지)에서 조건 ⇒ 적분값이 하나로 정해짐
p = sum(symbols(f'p{i}')*x**i for i in range(7))
eqs = sp.Poly(expand(p + p.subs(x, -x) - (3*x**2 - 2)), x).all_coeffs()
sol4 = solve(eqs, [symbols(f'p{i}') for i in range(0, 7, 2)], dict=True); assert len(sol4) == 1
val4 = sp.simplify(integrate(p, (x, -2, 2)).subs(sol4[0])); assert val4 == 4
w4a = 0                                                                                               # 기함수로 착각
w4b = integrate(Rational(3, 2)*x**2 - 1, (x, 0, 2)); assert w4b == 2                                 # 2배 누락
w4c = integrate(3*x**2 - 2, (x, -2, 2)); assert w4c == 8                                             # 2로 나누지 않음
chk(4, val4, [w4a, w4b, w4c])
assert integrate(Rational(3, 2)*x**2 - 1, (x, -1, 1)) != val4
print('ABLATION 4 구간 [-2, 2]: 필요(구간 끝이 바뀌면 값 바뀜; 비대칭 구간이면 홀수차 부분이 남아 정해지지 않음)')
assert sp.simplify(integrate(p, (x, 0, 2)).subs(sol4[0])).free_symbols
print('ABLATION 4 대칭 구간: 필요([0, 2]이면 홀수차 계수가 남아 값이 정해지지 않음)')
print('ABLATION 4 f(x)+f(-x) 조건: 필요(빼면 f가 정해지지 않음)')
print('ALL OK')
