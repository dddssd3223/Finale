# -*- coding: utf-8 -*-
# p2.py (30회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Poly
x, t, k, d, u = symbols('x t k d u', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 2, 6: 4, 7: 3, 8: 1}            # 분담표 ② ④ ③ ①
KEY = {5: ('I11', 'I11 학교식_예상 1'), 6: ('D19', 'D19 후보_순위 3'), 7: ('J35', 'J35 후보_순위 1'), 8: ('I21', 'I21 조작_보강 1')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', []))
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '속한', '그림', '모든 값', '중근', '부등식',
                '접선', '접하', '수직선', '속도', '주기', '|', '극점', '좌극한', '우극한'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 배치: 위끝 x 정적분은 5번 하나, 넓이는 7번 하나, 상자는 7번 하나, '개수'는 6번 하나
assert [n for n in IT if re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', text(n))] == [5]
assert [n for n in IT if '넓이' in text(n)] == [7]
assert [n for n in IT if IT[n].get('cond')] == [7]
assert [n for n in IT if '개수' in text(n)] == [6]

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    s_ = re.sub(r'\^\{?\d+\}?', '', text(no))
    return {abs(sp.Integer(n)) for n in re.findall(r'\d+', s_)}          # 부호 없이 견줌(-6과 6도 겹침으로 봄)

def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 (식은 원문과 같음) =====
# 미분하면 f'·(2f - 1 - (x^3-2x)) = 0. f'은 0이 아닌 다항식 → 2f - 1 = x^3 - 2x
f5 = (x**3 - 2*x + 1)/2
lhs = integrate(((t**3 - 2*t)*diff(f5, x).subs(x, t)), (t, 1, x))
assert expand(lhs - (f5**2 - f5)) == 0                                                              # 원래 식을 항등적으로 만족(아래끝 확인 포함)
assert f5.subs(x, 1) == 0
assert f5.subs(x, 1) + diff(f5, x).subs(x, 1) == Rational(1, 2)                                     # 원문 I11 = 1/2
# 유일성: 비상수 다항함수 해는 차수별 미정계수로도 이것뿐(1~4차 전수)
for deg in range(1, 5):
    cs = symbols(f'c0:{deg + 1}', real=True)
    fg = sum(cs[i]*x**i for i in range(deg + 1))
    eq = expand(integrate((t**3 - 2*t)*diff(fg, x).subs(x, t), (t, 1, x)) - (fg**2 - fg))
    sols = solve(Poly(eq, x).all_coeffs(), cs, dict=True)
    non = [s for s in sols if expand(diff(fg.subs(s), x)) != 0]
    assert all(expand(fg.subs(s) - f5) == 0 for s in non), (deg, non)
    assert (len(non) == 1) == (deg >= 3), (deg, non)
val5 = f5.subs(x, 3); assert val5 == 11
w5 = ((x**3 - 2*x - 1)/2).subs(x, 3); assert w5 == 10                                               # 1을 옮길 때 부호 실수
chk(5, val5, [w5], 1)
print("ABLATION 5 '상수함수가 아닌': 필요(빼면 f=0, f=1도 해라서 f(3)이 0, 1, 11)")
print('ABLATION 5 정적분 등식: 필요(빼면 f가 정해지지 않음)')

# ===== 6번 =====
f6 = x**3 - 3*x**2 - 9*x + k
assert expand(diff(f6, x) - 3*(x - 3)*(x + 1)) == 0
mx, mn = f6.subs(x, -1), f6.subs(x, 3); assert (mx, mn) == (k + 5, k - 27)
assert solve(mx, k)[0] + solve(mn, k)[0] == 22                                                      # 원문 D19 = 22
assert f6.subs(x, 4) == k - 20
def roots6(kk): return sorted(set(sp.real_roots(f6.subs(k, kk))))
good6 = [kk for kk in range(-40, 61) if len(roots6(kk)) == 3 and all(r < 4 for r in roots6(kk))]   # 정수 k 전수
assert good6 == list(range(21, 27))
val6 = len(good6); assert val6 == 6
three = [kk for kk in range(-40, 61) if len(roots6(kk)) == 3]; assert len(three) == 31 and three == list(range(-4, 27))
assert len(roots6(20)) == 3 and max(roots6(20)) == 4 and len(roots6(27)) == 2                       # 끝 k=20: 근 4, k=27: 접함
w6 = len([kk for kk in range(-40, 61) if len(roots6(kk)) == 3 and all(r <= 4 for r in roots6(kk))]); assert w6 == 7
chk(6, val6, [w6], 1)
print('ABLATION 6 서로 다른 세 점: 필요(빼면 k≥27인 정수도 모두 되어 개수가 정해지지 않음)')
assert all(max(roots6(kk)) < 4 for kk in (27, 28, 50, 60))
print('ABLATION 6 x좌표가 모두 4보다 작다: 필요(빼면 31개)')

# ===== 7번 =====
dp = symbols('dp', positive=True)
def area(c, dd):                                                                                   # 세 근 c-dd, c, c+dd, 최고차항 1
    f = (x - c)*(x - c + dd)*(x - c - dd)
    return integrate(f, (x, c - dd, c)) - integrate(f, (x, c, c + dd)), f
A, fgen = area(1, dp); assert sp.simplify(A - dp**4/2) == 0
assert expand(fgen - ((x - 1)**3 - dp**2*(x - 1))) == 0
assert solve(dp**4/2 - 128, dp) == [4] and fgen.subs({dp: 4, x: 6}) == 45                           # 원문 J35 = 45
s7 = solve(dp**4/2 - 8, dp); assert s7 == [2]                                                       # d>0에서 유일
F7 = fgen.subs(dp, 2); assert expand(F7 - (x - 3)*(x - 1)*(x + 1)) == 0
assert integrate(sp.Abs(F7), (x, -1, 3)) == 8
val7 = F7.subs(x, 4); assert val7 == 15
w7 = ((x - 1)**3 - 2*(x - 1)).subs(x, 4); assert w7 == 21                                           # d^2을 d로
chk(7, val7, [w7], 3)
# 조건 빼 보기: 등차를 빼면(근 a, 1, b 자유) 넓이 8만으로 f(4)가 정해지지 않음
ex = []
for aa in (-1, Rational(-1, 2)):
    bb = symbols('bb', positive=True)
    fz = (x - aa)*(x - 1)*(x - bb)
    Az = integrate(fz, (x, aa, 1)) - integrate(fz, (x, 1, bb))
    rb = [r for r in sp.real_roots(sp.numer(sp.together(Az - 8)), bb) if r > 1]
    ex.append(sp.N(fz.subs({bb: rb[0], x: 4}), 6))
assert abs(ex[0] - 15) < 1e-4 and abs(ex[1] - 15) > 1e-2
print('ABLATION 7 (가) 등차수열: 필요(빼면 a=-1/2일 때 f(4)≈%s 등 값이 달라짐)' % ex[1])
print('ABLATION 7 (나) 넓이 8: 필요(빼면 d가 정해지지 않음)')
print('ABLATION 7 최고차항의 계수 1: 필요(빼면 넓이가 계수·d 두 문자의 식)')

# ===== 8번 =====
# 원문: [(3x-1)f]_1^3 = 8f(3) - 2f(1) = 0 → f(3)/f(1) = 1/4
assert Rational(2, 8) == Rational(1, 4)
Fs = sp.Function('F')
assert sp.simplify(diff((3*x - 1)*Fs(x), x) - (3*Fs(x) + (3*x - 1)*diff(Fs(x), x))) == 0            # 곱의 미분 꼴
F1 = 8; F3 = solve(8*u - 2*F1, u)[0]; assert F3 == 2
val8 = F3 - F1; assert val8 == -6
# 예로 확인: 일차·이차·삼차 F (F(1)=8, 조건식 만족) 모두 같은 값
p0, p1, p2, p3 = symbols('p0 p1 p2 p3', real=True)
for extra in ({p2: 0, p3: 0}, {p2: 1, p3: 0}, {p2: -2, p3: 1}):
    Fg = (p0 + p1*x + p2*x**2 + p3*x**3).subs(extra); fg = diff(Fg, x)
    cond = integrate(3*Fg, (x, 1, 3)) + integrate((3*x - 1)*fg, (x, 1, 3))
    s8 = solve([cond, Fg.subs(x, 1) - 8], [p0, p1], dict=True); assert len(s8) == 1
    assert integrate(fg.subs(s8[0]), (x, 1, 3)) == val8
    Fg2 = Fg.subs(solve([cond], [p0], dict=True)[0])                                              # F(1) 조건을 빼면 p1이 남음
    assert integrate(diff(Fg2, x), (x, 1, 3)).has(p1)
chk(8, val8, [F3], 2)
print('ABLATION 8 F(1)=8: 필요(빼면 값이 -3F(1)/4로 정해지지 않음)')
print('ABLATION 8 정적분 등식: 필요(빼면 F(3)이 정해지지 않음)')
print('ALL OK')
