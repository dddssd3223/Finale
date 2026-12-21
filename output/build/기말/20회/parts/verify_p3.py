# -*- coding: utf-8 -*-
# p3.py (20회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re, sys
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly, sqrt, real_roots, nsimplify

x, u = symbols('x u', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 4, 11: 3, 12: 5}
DBREF = {9: 'D27 학교식_예상 1', 10: 'J34 예상밖 1', 11: 'I64 후보_순위 3', 12: 'I37 예상밖 1'}
KEYS = {9: 'D27', 10: 'J34', 11: 'I64', 12: 'I37'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작 있음')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div style' not in txt and 'fig' not in txt and '<img' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    ok(re.search(r'\?(\s*\(단,[^()]*(\\\([^()]*\\\)[^()]*)*\))?\s*$', it['body']) is not None and not it.get('after'), f'{n_}번 질문이 본문 끝(상자 앞)')
    ok(not re.search(r'최[댓솟]값이\s*\\\(.*?\\\)\s*일 때', txt), f'{n_}번 주어진 최댓값·최솟값에서 매개변수를 거꾸로 구하는 꼴 아님')
    ok('cases' not in txt, f'{n_}번 조각함수 없음(원문도 조각함수 아님)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok(all('cond' not in IT[n_] for n_ in (9, 10)) and [c[0] for c in IT[11]['cond']] == ['가', '나'] and [c[0] for c in IT[12]['cond']] == ['가', '나'], '9·10번 상자 없음, 11·12번 (가)(나)(원문)')
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 3, 4, 5], '9–12번 정답 번호 ①④③⑤ = 분담표')
ok('넓이' in text(IT[10]) and '넓이' not in text(IT[9]) and '개수' in text(IT[9]) and '개수' not in text(IT[10]), '9·10번(같은 쪽) 소재: 9 교점, 10 넓이 — 겹침 없음')
ok(not any(w in text(IT[n_]) for n_ in (11, 12) for w in ('넓이', '개수', '수직선')), '11·12번(같은 쪽)에 넓이·개수·수직선 소재 없음')
ok('2-a' in text(IT[12]) and 'x=-1' in text(IT[10]) and 'x=1' in text(IT[10]), '축 대칭 구간 장치는 12번 하나(10번은 원문 직선 x=±1)')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    body_nums = {Rational(s_) for s_ in re.findall(r'-?\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

def npts(F, k):
    """곡선 y=F(x)와 직선 y=k의 서로 다른 교점의 x좌표(실수) 목록"""
    return sorted(set(real_roots(Poly(expand(F - k), x))), key=lambda r: float(r))

# =====================================================================
# 9번 (D27): f'(x)=−4x³+36x²−80x, 0<a<4, 직선 y=f(a)와 교점 3개 → 교점 x좌표의 합
# =====================================================================
C = symbols('C')
fp9 = -4*x**3 + 36*x**2 - 80*x
ok(factor(fp9) == factor(-4*x*(x - 4)*(x - 5)), '9번 f′=−4x(x−4)(x−5)')
f9 = integrate(fp9, (x, 0, x))          # C=0으로 두어도 교점 x좌표는 C와 무관
ok(f9.subs(x, 4) == -128 and f9.subs(x, 5) == -125 and f9.subs(x, 0) == 0, '9번 f(4)−f(0)=−128 < f(5)−f(0)=−125 < 0')
# 0<a<4에서 f(a)는 (f(4), f(0)) 전체를 지남 → 높이 k별로 교점 개수 전수
for k in [Rational(-1279, 10), Rational(-127), Rational(-126), Rational(-1251, 10), Rational(-125), Rational(-124), Rational(-50), Rational(-1, 10)]:
    n = len(npts(f9, k))
    want = 4 if k < -125 else 3 if k == -125 else 2
    ok(n == want, f'9번 높이 {k}: 교점 {n}개')
sols = [r for r in solve(sp.Eq(f9, -125), x) if r.is_real and 0 < r < 4]
ok(len(sols) == 1 and sp.simplify(sols[0] - (1 + sqrt(6))) == 0, '9번 0<a<4이고 f(a)=f(5)인 a는 1+√6 하나')
P9 = npts(f9, -125)
ok(len(P9) == 3 and sp.simplify(sum(P9) - 7) == 0, f'9번 교점 {P9}, 합 7')
ok(factor(f9 + 125) == factor(-(x - 5)**2*(x**2 - 2*x - 5)), '9번 f(x)−f(5)=−(x−5)²(x²−2x−5)')
chk(9, 7)
P9w = npts(f9, -128)
ok(len(P9w) == 3 and sp.simplify(sum(P9w) - 8) == 0, '9번 오답 8: 극솟값 높이 f(4)에서도 교점 3개, 합 4+4=8')
ok(all(f9.subs(x, aa) > -128 for aa in [Rational(1, 100), 1, 2, 3, Rational(399, 100)]), '9번 0<a<4이면 f(a)>f(4) — 오답 8은 조건 0<a<4를 놓친 값')
print('ABLATION 9 0<a<4: 필요(없으면 a=4, 2±2√3도 되어 합 8도 가능 — 답이 정해지지 않음)')
print("ABLATION 9 교점 개수 3: 필요(없으면 f(a)가 (f(4), f(0)) 아무 값)")
# 원문: f′ 그래프 → p+q=5 (모양만 맞춘 예: f′=−x(x−2)(x−3)도 f(3)<f(0)인 같은 꼴)
fo = integrate(-x*(x - 2)*(x - 3), (x, 0, x))
ok(fo.subs(x, 2) < fo.subs(x, 3) < 0, '9번 원문 꼴 확인: f(b)<f(d)<f(0)')
ao = [r for r in solve(sp.Eq(fo, fo.subs(x, 3)), x) if r.is_real and 0 < r < 2][0]
p_ = len(npts(fo, 0)); q_ = len(npts(fo, (fo.subs(x, ao) + fo.subs(x, 2)) / 2))
ok(p_ + q_ == 5, f'9번 원문 정답 p+q={p_}+{q_}=5 (③)')

# =====================================================================
# 10번 (J34): lim (f(x+h)−f(x−h))/h = 2x³−6x²+4x, 극값을 갖는 모든 α에서 f(α)의 합 3/4 → 넓이
# =====================================================================
h, c3, c2, c1, c0_ = symbols('h c3 c2 c1 c0_')
fg = c3*x**4 + c2*x**3 + c1*x**2 + c0_*x          # 일반 사차 이하(상수항 무관)
lim10 = sp.limit((fg.subs(x, x + h) - fg.subs(x, x - h)) / h, h, 0)
sc = solve(Poly(expand(lim10 - (2*x**3 - 6*x**2 + 4*x)), x).coeffs(), [c3, c2, c1, c0_], dict=True)
ok(sc == [{c3: Rational(1, 4), c2: -1, c1: 1, c0_: 0}], '10번 극한 = 2f′(x) → f′=x³−3x²+2x (f는 상수항 C만 남음)')
ok(sp.limit((fg.subs(x, x + h) - fg.subs(x, x - h)) / h, h, 0).equals(2*diff(fg, x)), '10번 중심차 극한 = 2f′')
f10 = integrate(x**3 - 3*x**2 + 2*x, x) + C
crit = solve(diff(f10, x), x)
ok(sorted(crit) == [0, 1, 2] and all(sp.sign(diff(f10, x).subs(x, c0 - Rational(1, 10))) != sp.sign(diff(f10, x).subs(x, c0 + Rational(1, 10))) for c0 in crit), '10번 극값을 갖는 x는 0, 1, 2 셋(모두 부호 바뀜)')
Cs = solve(sum(f10.subs(x, c0) for c0 in crit) - Rational(3, 4), C)
ok(Cs == [Rational(1, 6)], '10번 3C+1/4=3/4 → C=1/6')
F10 = f10.subs(C, Rational(1, 6))
ok(min(F10.subs(x, c0) for c0 in crit) > 0, '10번 f>0 (최솟값 1/6) → 두 곡선 만나지 않음')
A10 = integrate(F10 - (-F10), (x, -1, 1))
ok(A10 == Rational(11, 5), '10번 넓이 11/5')
chk(10, Rational(11, 5), dset=(Rational(1, 3),))
ok(integrate(2*f10.subs(C, Rational(1, 4)), (x, -1, 1)) == Rational(38, 15), '10번 오답 38/15: 서로 다른 극값 2C+1/4=3/4, C=1/4 (원문 답)')
ok(integrate(2*f10.subs(C, 0), (x, -1, 1)) == Rational(23, 15), '10번 오답 23/15: 적분상수 C=0')
print('ABLATION 10 극한 조건: 필요(없으면 f가 정해지지 않음)')
ok(integrate(2*(x**4/2 - 2*x**3 + 2*x**2 + Rational(1, 12)), (x, -1, 1)) == Rational(17, 5), '10번 참고: 극한의 2배를 놓치면 C=1/12, 넓이 17/5(선지 밖)')
print('ABLATION 10 f(α)의 합 3/4: 필요(없으면 C가 정해지지 않음)')
# 원문: 서로 다른 극값의 합 3/4 → 38/15 (⑤)
ok(integrate(2*f10.subs(C, Rational(1, 4)), (x, -1, 1)) == val(r'\dfrac{38}{15}'), '10번 원문 정답 38/15 (⑤)')

# =====================================================================
# 11번 (I64): [0,1]에서 f=x, 2f(x+1)−xf(x)=ax+b, 미분가능 → 12∫₁²f
# =====================================================================
a, b = symbols('a b')
def I11(av, bv, c=2):
    F12 = ((x - 1)**2 + av*(x - 1) + bv) / c      # [1,2]에서 f(x)  (x−1=s, c f(s+1)=s·s+as+b)
    return F12, 12*integrate(F12, (x, 1, 2))
g = (x**2 + a*x + b) / 2                            # f(x+1), 0≤x≤1
sab = solve([g.subs(x, 0) - 1, diff(g, x).subs(x, 0) - 1], [a, b], dict=True)
ok(sab == [{a: 2, b: 2}], '11번 연속(2f(1)=b, f(1)=1)·미분가능(우미분계수 a/2=1) → a=2, b=2 (하나)')
F12, v11 = I11(2, 2)
ok(expand(F12) == expand((x**2 + 1)/2), '11번 [1,2]에서 f=(x²+1)/2')
ok(diff(F12, x).subs(x, 1) == 1 and F12.subs(x, 1) == 1, '11번 x=1에서 값·기울기 이어짐(미분가능)')
# 관계식이 [0,1]에서 항등식으로 성립하는지
ok(expand(2*F12.subs(x, x + 1) - x*x - (2*x + 2)) == 0, '11번 0≤x≤1에서 2f(x+1)−xf(x)=2x+2 항등')
ok(v11 == 20, '11번 12∫₁²f=20')
chk(11, 20, dset=(3,))
ok(I11(1, 2)[1] == 17, '11번 오답 17: a=1(원문 습관 a=f′(1))')
ok(I11(2, 1)[1] == 14, '11번 오답 14: b=f(1)=1(계수 2 누락)')
print('ABLATION 11 미분가능: 필요(없으면 a가 정해지지 않음 — 연속만으로는 a 자유)')
print('ABLATION 11 (가): 필요(없으면 f(1)·좌미분계수가 없어 a, b가 정해지지 않음)')
# 원문: f(x+1)−xf(x)=ax+b → 60∫₁²f=110
Fo = (x - 1)**2 + 1*(x - 1) + 1
ok(60*integrate(Fo, (x, 1, 2)) == 110, '11번 원문 정답 110')

# =====================================================================
# 12번 (I37): f(0)=0, |최고차항|=6, a>2, (가) 부호, (나) |∫_{2−a}^0 f| ≤ ∫_0^a f → f(a)의 최솟값
# =====================================================================
p, r, A = symbols('p r A', real=True)
# (가) ∫_0^a|f| = ∫_0^2 f − ∫_2^a f 를 직접 대입 — f=p x(x−r), |p|=6, 근 r 전수(1/4 간격), a=5/2·3
def ga_ok(pv, rv, av):
    F = pv*x*(x - rv)
    return sp.simplify(integrate(sp.Abs(F), (x, 0, av)) - integrate(F, (x, 0, 2)) + integrate(F, (x, 2, av))) == 0
cands = [(pv, rv) for pv in (6, -6) for rv in [Rational(i, 4) for i in range(-12, 21)] if ga_ok(pv, rv, Rational(5, 2)) and ga_ok(pv, rv, 3)]
ok(cands == [(-6, 2)], f'12번 (가) → f=−6x(x−2) 하나 (후보 {cands})')
f12 = -6*x*(x - 2)
ok(sp.simplify(f12.subs(x, 2 - x) - f12) == 0, '12번 축 x=1 대칭')
L = integrate(f12, (x, 2 - A, 0)); R = integrate(f12, (x, 0, A))
ok(sp.simplify(L - integrate(f12, (x, 2, A))) == 0, '12번 ∫_{2−a}^0 f = ∫_2^a f')
cond = sp.simplify(R - sp.Abs(L))
for av, want in [(Rational(201, 100), True), (Rational(5, 2), True), (1 + sqrt(3), True), (Rational(274, 100), False), (3, False), (4, False)]:
    ok(bool(sp.N(cond.subs(A, av)) >= -1e-12) == want, f'12번 a={av}: (나) {"성립" if want else "불성립"}')
ok(sp.simplify(R + L + 4*(A - 1)*(A**2 - 2*A - 2)) == 0, '12번 (나): ∫_0^a f − |∫_{2−a}^0 f| = −4(a−1)(a²−2a−2) ≥ 0')
amax = 1 + sqrt(3)
ok(all(diff(f12, x).subs(x, t) < 0 for t in [2, Rational(5, 2), amax]), '12번 x>1에서 f 감소 → a=1+√3에서 최소')
v12 = sp.simplify(f12.subs(x, amax))
ok(v12 == -12, '12번 최솟값 f(1+√3)=−12')
chk(12, -12, dset=(2,))
ok(f12.subs(x, 3) == -18 and sp.simplify(R.subs(A, 3)) == 0, '12번 오답 −18: (나)를 ∫_0^a f≥0으로 보아 a≤3, f(3)')
print('ABLATION 12 (가): 필요(없으면 f=6x(x−2) 등도 가능해 f(a)의 최솟값이 달라짐)')
print('ABLATION 12 (나): 필요(없으면 a→∞에서 f(a)→−∞, 최솟값 없음)')
# 원문: f=−4x(x−1), a≤3/2, f(3/2)=−3
fo12 = -4*x*(x - 1)
ok(sp.simplify(integrate(fo12, (x, 1 - A, 1)) - integrate(fo12, (x, 0, A))) == 0 and solve(integrate(fo12, (x, 0, A)), A) and fo12.subs(x, Rational(3, 2)) == -3, '12번 원문 정답 −3 (②)')

print(f'{len(OK)} checks')
print('ALL OK')
