# -*- coding: utf-8 -*-
# p1.py (17회 1–4번) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, factor
x, t, a, k = symbols('x t a k', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 2, 3: 5, 4: 4}            # 분담표 ② ② ⑤ ④ 그대로
KEY = {1: ('M11', 'M11 후보_순위 4'), 2: ('J20', 'J20 후보_순위 4'), 3: ('M52', 'M52 후보_순위 5'), 4: ('J3', '자체 (가장 가까운 J3)')}
STEP = {1: 1, 2: 2, 3: 3, 4: 1}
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
assert any(o in IT[2]['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51'))       # 계수 ●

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

def min_int_a_open(h, lo):
    """x>lo 에서 h(x)+a>0 이 항상 성립하는 정수 a의 최솟값(수치 전수)"""
    xs = [lo + Rational(1, 10**j) for j in range(1, 7)] + [lo + Rational(j, 4) for j in range(1, 80)]
    for av in range(-100, 100):
        if all(h.subs(x, xv) + av > 0 for xv in xs):
            return av

# ===== 원문·뼈대 풀이 =====
h0 = 2*x**3 - 6*x**2 + 14
assert min(h0.subs(x, r) for r in [0, 2]) == 6 and 6 - 1 == 5                                                       # M11 원문: 5
fJ = x**4 - (2 + k)*x**3 + 2*k*x**2
assert [s for s in solve(integrate(fJ, (x, 0, k)), k) if s > 2] == [Rational(10, 3)]                                 # J20 원문: 10/3
xm = t**3 - Rational(3, 2)*t**2 - 6*t; vm = diff(xm, t)
tp = [r for r in solve(vm, t) if r > 0]; assert tp == [2] and diff(vm, t).subs(t, 2) == 9                           # M52 원문: 9
assert integrate(1 - x**3, (x, 0, 1)) + integrate(x**3 - 1, (x, 1, 2)) == Rational(7, 2)                            # J3 원문: 7/2
# v3 뼈대: k_n = 5n/3 (J20), (t-k)^3-12(t-k) 정수 k 개수 4 (M52)
n = symbols('n', positive=True)
assert solve(integrate(x**2*(x - n)*(x - k), (x, 0, k)) / k**4, k) == [5*n/3]
cnt = 0
for kk in range(-10, 11):
    vv = 3*(t - kk)**2 - 12
    pos = [r for r in solve(vv, t) if r > 0]
    cnt += (len(pos) == 1)
assert cnt == 4
print('원문·뼈대 풀이 OK (M11=5, J20=10/3, M52=9, J3=7/2, J20 v3 k_n=5n/3, M52 v3 개수 4)')

# ===== 1번 =====
h1 = x**3 - 3*x**2 - 9*x
assert expand(diff(h1, x) - 3*(x - 3)*(x + 1)) == 0
assert h1.subs(x, 3) == -27
assert all(diff(h1, x).subs(x, 3 + Rational(j, 7)) > 0 for j in range(1, 200))                                      # x>3에서 증가
val1 = min_int_a_open(h1, 3); assert val1 == 27
w1 = val1 + 1; assert w1 == 28                                                                                      # 엄격 부등호 습관 a>27
chk(1, val1, [w1])
# 빼 보기: 끝을 닫으면(x≥3) a=27 불가 → 28
assert h1.subs(x, 3) + 27 == 0 and h1.subs(x, 3) + 28 > 0
print('ABLATION 1 열린 끝(x>3): 필요(x≥3이면 x=3에서 h+27=0이라 답 28)')
assert min_int_a_open(h1, 0) == 28
print('ABLATION 1 끝 위치 3: 필요(x>0이면 x=3이 정의역 안 → 답 28)')

# ===== 2번 =====
f2 = x**4 - (2*a + 4)*x**3 + (a**2 + 4*a)*x**2
assert expand(f2 - x**2*(x - a)*(x - a - 4)) == 0
def areas(av):
    g = f2.subs(a, av)
    rts = sorted(set(sp.real_roots(sp.Poly(g, x))))
    return [abs(integrate(g, (x, rts[i], rts[i + 1]))) for i in range(len(rts) - 1)]
sols = []
I2 = sp.factor(integrate(x**2*(x - a)*(x - a - 4), (x, 0, a + 4))); assert sp.simplify(I2 - (a + 4)**4*(2*a - 12)/60) == 0
for s in solve(I2, a):
    if s > 0: sols.append(s)
assert sols == [6]
A6 = areas(6); assert len(A6) == 2 and A6[0] == A6[1]
# 전수: a>0 에서 두 넓이 차의 부호가 a=6에서만 바뀜(넓이 차 = -∫_0^{a+4} f, 단조 판단 대신 표본 전수)
for j in range(1, 400):
    av = Rational(j, 20)
    A = areas(av); assert len(A) == 2
    assert (A[0] == A[1]) == (av == 6)
val2 = sols[0]
w2a = solve(sp.Eq(a, (a + 4)/2), a)[0]; assert w2a == 4                                                              # 중점 규칙
w2b = val2 + 4; assert w2b == 10                                                                                     # 끝 근 k를 답
chk(2, val2, [w2a, w2b])
# 빼 보기: a>0 없으면 a=-2(두 부분 모두 아래), a<-4 쪽 해도 생김
Am2 = areas(-2); assert len(Am2) == 2 and Am2[0] == Am2[1]
print('ABLATION 2 단서 a>0: 필요(빼면 a=-2에서도 두 넓이가 같아 답이 하나로 안 정해짐)')

# ===== 3번 =====
x3 = (t - 3)**3 - 27*(t - 3)
assert expand(x3) == t**3 - 9*t**2 + 54
v3 = diff(x3, t); assert expand(v3 - 3*t*(t - 6)) == 0
chg = [r for r in solve(v3, t) if r > 0]; assert chg == [6]
assert v3.subs(t, 1) < 0 and v3.subs(t, 7) > 0                                                                       # t=6에서 부호 바뀜
assert v3.subs(t, Rational(1, 100)) < 0                                                                              # t=0은 출발(바뀜 아님)
val3 = diff(v3, t).subs(t, 6); assert val3 == 18
w3 = chg[0]; assert w3 == 6                                                                                         # 시각을 답함
chk(3, val3, [w3])
assert diff(v3, t).subs(t, 0) == -18
def acc_list(sh, c):
    X = (t - sh)**3 - c*(t - sh); V = diff(X, t)
    return [diff(V, t).subs(t, r) for r in solve(V, t) if r > 0]
assert acc_list(2, 12) == [12]
assert acc_list(3, 12) == [-12, 12]
print('ABLATION 3 계수 27: 필요(12로 두면 가속도 12, 이동량 3 그대로면 두 번 바뀜)')
assert acc_list(4, 27) == [-18, 18]            # 이동량 4: 출발 후 방향이 두 번 바뀜
assert acc_list(-4, 27) == []                  # 이동량 -4: 바뀌지 않음
assert all(acc_list(sh, 27) == [18] for sh in (-2, -1, 0, 1, 2, 3))
print('ABLATION 3 이동량 3: 값 자체는 -3<k<=3에서 18로 같음, 이동량은 속도의 근 하나를 출발 시각 t=0에 두어 바뀌는 시각을 하나로 정하는 자리(4면 두 번 바뀌어 답 미정, -4면 바뀌지 않음)')

# ===== 4번 =====
C = symbols('C')
# 양변 미분: f = f + x f' - 6x^2 + 6x  →  f' = 6x - 6
fprime = sp.cancel((6*x**2 - 6*x) / x); assert expand(fprime - (6*x - 6)) == 0
fg = integrate(fprime, x) + C
f1 = solve(sp.Eq(0, fg.subs(x, 1)*1 - 2 + 3), C); assert f1 == [2]
f4 = fg.subs(C, 2)
assert expand(integrate(f4.subs(x, t), (t, 1, x)) - (x*f4 - 2*x**3 + 3*x**2)) == 0                                  # 등식 성립
# 유일성: 일반 이차 이하 다항식 대입 전수(삼차 이상은 최고차 비교로 불가)
p0, p1_, p2, p3 = symbols('p0 p1 p2 p3')
g = p3*x**3 + p2*x**2 + p1_*x + p0
sol4 = solve(sp.Poly(expand(integrate(g.subs(x, t), (t, 1, x)) - (x*g - 2*x**3 + 3*x**2)), x).all_coeffs(), [p0, p1_, p2, p3], dict=True)
assert sol4 == [{p0: 2, p1_: -6, p2: 3, p3: 0}]
val4 = f4.subs(x, 3); assert val4 == 11
w4a = fg.subs(C, 0).subs(x, 3); assert w4a == 9                                                                       # 적분상수 빠뜨림
w4b = fg.subs(C, solve(sp.Eq(fg.subs(x, 1), 0), C)[0]).subs(x, 3); assert w4b == 12                                   # f(1)=0으로 봄
chk(4, val4, [w4a, w4b])
for cc in (-2, 0, 1, 5):                                                                                            # 아래끝 0이면 모든 C가 성립
    gg = 3*x**2 - 6*x + cc
    assert expand(integrate(gg.subs(x, t), (t, 0, x)) - (x*gg - 2*x**3 + 3*x**2)) == 0
print('ABLATION 4 아래끝 1: 필요(아래끝을 0으로 두면 3x^2-6x+C가 모든 C에서 성립해 f(3) 미정)')
assert (-2*x**3 + 3*x**2).subs(x, 1) != 0                                                                          # xf(x) 없으면 x=1 대입에서 0=1
print('ABLATION 4 xf(x) 항: 필요(빼면 x=1 대입에서 0=1이 되어 조건을 만족하는 f가 없음)')
print('ALL OK')
