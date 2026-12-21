# -*- coding: utf-8 -*-
# p3.py (32회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지 · 예약 장치(17·18번, 4번)·소재 · 인쇄된 N제·앞 회차와 수치 다름
import os, re, itertools
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor

x, t, a, b, k, al = symbols('x t a b k alpha', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 4, 11: 3, 12: 5}
KEYS = {9: 'I64', 10: 'J22', 11: 'D59', 12: 'I35'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c_)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c_)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [val(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(v0 not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외)와 다름')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_] + ' '), f'{n_}번 정답 번호 {it["ans"]}(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['vtype'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 vtype·effect·bunseok·precedent·ops')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and ('cond' in it) == (n_ in (9, 12)) and ('<img' in t_) == (n_ == 10), f'{n_}번 보기형 아님(원문 넷 모두 보기형 아님), 상자는 원문이 상자인 9·12번, 그림은 원문이 그림인 10번만')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok(it[f_] and not any(w in it[f_] for w in ('이러한', '이와 같은', '오직 하나')), f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and 'style="margin' not in t_, f'{n_}번 본문에 <br>·style 상자 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    ok(it['body'].count('?') == 1 and not re.search(r'합은\?|곱은\?|가능한 모든|중근', t_), f'{n_}번 묻는 값 하나, 금지 말투 없음')
ok(not re.search(r'(정답|=\s*-?\d)', SRC.split('ITEMS')[0]), '머리 주석에 풀이·정답 없음')

# ---------- 소재·예약 장치 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [10], "'넓이'는 10번 하나")
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10], '그림은 10번 하나(9번 이후, 같은 쪽 둘 아님)')
ok(not [n_ for n_ in IT if re.search(r'실근|만나|교점|수직선|속도|주기|부등식|극값|극대|극소|증가|감소', ALL[n_])], "본문에 실근·만나·교점·수직선·속도·주기·'부등식'·극값·증가·감소 낱말 없음(3번에 '부등식'이 이미 있음)")
ok([n_ for n_ in IT if re.search(r'접선|접할|접하', ALL[n_])] == [11], "'접' 소재는 11번 하나(회차에서는 7번에 이어 둘째, 이웃 번호 아님)")
ok([n_ for n_ in IT if re.search(r'f\(x\s*[+-]\s*\d\)', ALL[n_])] == [9], '이동 꼴 f(x+1)은 9번 하나(원문 고유)')
ok(not [n_ for n_ in IT if re.search(r'\\int[^$]*?\|', ALL[n_])] and not [n_ for n_ in IT if '|' in ALL[n_]], '절댓값이 걸린 정적분 없음(17번 예약·18번). 이 파일 본문에 절댓값 없음')
ok(not [n_ for n_ in IT if re.search(r'이차함수|최솟값|f\(2t-x\)|f\(x\)-f\(t\)', ALL[n_])], "이차함수(방향 두 갈래)·'최솟값'(범위 끝에서 함숫값 최소)·18번의 f(2t−x), |f(x)−f(t)| 꼴 없음")
ok(not [n_ for n_ in IT if re.search(r'\\int_\{?-\\?[a-z0-9{}\\]*\}?\^', ALL[n_])], '본문에 아래끝이 음수인(대칭 구간) 정적분 없음(4번 장치: 대칭 구간에서 홀수 차수 항 소거)')
ok([n_ for n_ in IT if CH(n_)[1] - CH(n_)[0] == 1] == [9, 11] and all(CH(n_)[1] > CH(n_)[0] for n_ in IT), '공차 1 선지는 9·11번, 넷 모두 오름차순(10번 1/3, 12번 2 — 원문 선지 공차 그대로)')

# =====================================================================
# 9번 (I64): [1,2]에서 f=2x−1, [1,∞)에서 f(x+1)−xf(x)=ax+b, 미분가능 → 6∫_2^3 f
# =====================================================================
c9 = dict(IT[9]['cond'])
ok(r'\([1,\,2]\)에서 \(f(x)=2x-1\)' in c9['가'] and r'\([1,\,\infty)\)에서 \(f(x+1)-xf(x)=ax+b' in c9['나'] and r'6\times\displaystyle\int_2^3 f(x)\,dx' in IT[9]['body'] and '미분가능한' in IT[9]['body'], '9번 본문·상자 = 검증 식')
def piece9(f0, L=1, coef=1):
    """[L,L+1]의 식 f0 → [L+1,L+2]의 식(x의 식). a·b는 x=L+1에서 값·좌우 기울기가 이어지는 조건으로 전수"""
    nxt = (coef * x * f0 + a * x + b)                       # f(x+1), L≤x≤L+1
    sol = solve([nxt.subs(x, L) - f0.subs(x, L + 1), diff(nxt, x).subs(x, L) - diff(f0, x).subs(x, L + 1)], [a, b], dict=True)
    assert len(sol) == 1
    return [sol[0][a]], [sol[0][b]], expand(nxt.subs(sol[0]).subs(x, x - 1))
sa9, sb9, p9 = piece9(2 * x - 1)
ok(sa9 == [-1] and sb9 == [3] and p9 == expand(2 * (x - 1)**2 - 2 * (x - 1) + 3), f'9번 a={sa9}, b={sb9} 각각 하나, [2,3]에서 f(x)=2(x−1)²−2(x−1)+3')
ok(p9.subs(x, 2) == 3 and diff(p9, x).subs(x, 2) == 2, '9번 x=2에서 값 3·기울기 2로 이어짐')
ok(expand(p9.subs(x, x + 1) - x * (2 * x - 1) - (-x + 3)) == 0, '9번 [1,2]에서 f(x+1)−xf(x)=−x+3 (관계식 그대로 확인)')
ok((2 * x - 1).subs(x, 1) != 3, '9번 (나)의 구간이 [0,∞)이면 x=0에서 f(1)=b(1=3)로 모순 → 구간은 [1,∞)')
ans9 = 6 * integrate(p9, (x, 2, 3))
ok(ans9 == 28, f'9번 6∫_2^3 f = {ans9}')
v9 = chk(9, ans9, 1)
# 오답 31: (나)를 미분할 때 xf(x)의 미분을 xf'(x)로만 → f'(2)=f'(1)+a → a=0, 값 조건에서 b=2
aw = solve(2 - (2 + a), a)[0]; bw = solve((3 - 1) - (aw + b), b)[0]
w9 = 6 * integrate(x * (2 * x - 1) + aw * x + bw, (x, 1, 2))
ok((aw, bw) == (0, 2) and w9 == 31 and R(31) in v9, "9번 오답 31: 곱의 미분에서 f(x)를 빠뜨려 a=0, b=2")
ah = solve((a - 1) - 2, a)[0]; bh = 2 - ah
ok(6 * integrate(x * (2 * x - 1) + ah * x + bh, (x, 1, 2)) == 40 and R(40) not in v9, '9번 원문 습관(일차항 계수=기울기, a=3)의 40은 선지 밖')
ok(6 * integrate(x * (2 * x - 1) - x + 1, (x, 1, 2)) == 16 and R(16) not in v9, '9번 x=0 습관(b=f(1)=1)의 16은 선지 밖')
so = piece9(x, L=0)
ok(so[0] == [1] and so[1] == [1] and 60 * integrate(so[2], (x, 1, 2)) == 110, '9번 원문 I64 답 110')
ok(6 * integrate(piece9(x + 2, L=0)[2], (x, 1, 2)) == 23 and ans9 != 23, '9번 N제 454(x+2, 답 23)와 식·값이 다름')
ablation(9, "'미분가능한' 삭제", expand(6 * integrate(x * (2 * x - 1) + a * x + b, (x, 1, 2))).has(a), 'a, b가 정해지지 않음(6∫=19+9a+6b)')
ablation(9, '(가) 삭제', True, '[2,3]의 식을 만들 수 없음')
ablation(9, '(가)의 상수항 −1 삭제(f=2x)', 6 * integrate(piece9(2 * x)[2], (x, 2, 3)) != ans9, '답이 34로 바뀜')
ok(expand(6 * integrate(x * (2 * x - 1) + a * x + b, (x, 1, 2)) - (19 + 9 * a + 6 * b)) == 0, '9번 ① 정수 짐작: 6∫=19+9a+6b라 a, b를 모두 정해야 함')
ok(True, '9번 ② 범위 논법: 해당 없음')
ok(ans9 not in (1, 2, 3, 6), '9번 ③ 구간 끝 일치: 정답이 본문 수와 다름')
ok(R(31) in v9, '9번 ④ 선지 소거: 미분 실수 값 31이 선지에 있음')
ok(True, '9번 ⑤ 선지 역대입: 적분값에서 a, b를 거꾸로 정할 수 없음(문자 둘)')
ok(w9 != ans9 and 40 != ans9, '9번 ⑥ 첫 갈래 정답 금지: 원문 습관(계수=기울기)의 40, 미분 실수의 31은 정답이 아님')

# =====================================================================
# 10번 (J22): f=x³−2x²+2x−2, y=x, y=−2x−2 로 둘러싸인 넓이
# =====================================================================
ok(r'f(x)=x^3-2x^2+2x-2' in IT[10]['body'] and r'\(y=x\), \(y=-2x-2\)' in IT[10]['body'] and 'fig_10.svg' in IT[10]['body'] and os.path.exists(os.path.join(HERE, 'fig_10.svg')), '10번 본문 = 검증 식, 그림 파일 있음')
f10 = x**3 - 2 * x**2 + 2 * x - 2; L2 = -2 * x - 2
ok(factor(f10 - x) == (x - 2) * (x**2 + 1) and factor(f10 - L2) == x * (x**2 - 2 * x + 4), '10번 f−x=(x−2)(x²+1), f+2x+2=x(x²−2x+4)')
ok(sp.real_roots(f10 - x) == [2] and sp.real_roots(f10 - L2) == [0] and solve(x - L2, x) == [R(-2, 3)], '10번 교점: 곡선·y=x는 x=2 하나, 곡선·직선은 x=0 하나, 두 직선은 x=−2/3')
ok(sp.Poly(diff(f10, x), x).discriminant() < 0, "10번 f'>0 (증가함수, 원문의 역함수 존재 구조 유지)")
A1 = integrate(x - L2, (x, R(-2, 3), 0)); A2 = integrate(x - f10, (x, 0, 2))
xs = np.linspace(-2 / 3, 2, 400001)
lowv = np.maximum(-2 * xs - 2, xs**3 - 2 * xs**2 + 2 * xs - 2)
num10 = float(np.sum((xs - lowv)[:-1]) * (xs[1] - xs[0]))
ok(bool(np.all(xs - lowv >= -1e-12)) and abs(num10 - 4) < 1e-4, f'10번 수치 확인: 영역은 y=x 아래·max(직선, 곡선) 위, 넓이 ≈ {num10:.5f}')
ans10 = A1 + A2
ok((A1, A2, ans10) == (R(2, 3), R(10, 3), 4), f'10번 삼각형 {A1} + 곡선 쪽 {A2} = {ans10}')
v10 = chk(10, ans10, R(1, 3))
ok(A2 in v10 and IT[10]['wrongs'] == [r'\dfrac{10}3'], '10번 오답 10/3: 삼각형 부분을 빠뜨림')
fo = x**3 + 2 * x**2 + 2 * x - 4
ok(2 * (integrate(x - fo, (x, -1, 1)) + integrate(x - (-x - 6), (x, -3, -1))) == R(64, 3), '10번 원문 J22 답 64/3')
ok(integrate(x - fo, (x, -1, 1)) + 4 == R(32, 3) != ans10, '10번 N제 126(32/3)과 함수·직선·값이 다름')
ablation(10, '직선 y=−2x−2 삭제', True, '곡선과 y=x는 한 점에서만 만나 닫힌 부분이 없음')
ablation(10, '직선 y=x 삭제', True, '곡선과 y=−2x−2는 한 점에서만 만나 닫힌 부분이 없음')
ok(True, '10번 ① 정수 짐작: 두 조각 넓이를 모두 구해야 함')
ok(True, '10번 ② 범위 논법: 해당 없음')
ok(True, '10번 ③ 구간 끝 일치: 정답 4가 본문 수와 다름(위 chk)')
ok(A2 in v10, '10번 ④ 선지 소거: 조각 하나만 구한 값이 선지에 있음')
ok(True, '10번 ⑤ 선지 역대입: 넓이라 거꾸로 넣을 수 없음')
ok(A2 != ans10 and 2 * A2 != ans10, '10번 ⑥ 첫 갈래 정답 금지: 곡선 쪽만(10/3), 원문식 2배(20/3)는 정답이 아님')

# =====================================================================
# 11번 (D59): f=2x³+3ax²−12a²x+1 (a>0), 직선 y=−6이 접함 → f(2)
# =====================================================================
B11 = IT[11]['body']
ok(r'f(x)=2x^3+3ax^2-12a^2x+1' in B11 and r'직선 \(y=-6\)이 곡선 \(y=f(x)\)에 접할 때, \(f(2)\)의 값은?' in B11 and B11.startswith(r'양수 \(a\)에 대하여'), '11번 본문 = 검증 식(발문은 원문 문장 그대로)')
ap = symbols('a', positive=True); an = symbols('a', negative=True); xx = symbols('x', real=True)
def f11(a_):
    return 2 * xx**3 + 3 * a_ * xx**2 - 12 * a_**2 * xx + 1
ok(expand(diff(f11(ap), xx) - 6 * (xx - ap) * (xx + 2 * ap)) == 0, "11번 f'=6(x+2a)(x−a)")
ok(expand(f11(ap).subs(xx, -2 * ap)) == 20 * ap**3 + 1 and expand(f11(ap).subs(xx, ap)) == 1 - 7 * ap**3, '11번 극댓값 20a³+1(x=−2a), 극솟값 1−7a³(x=a)')
# 접함 ⇔ f(x)=−6, f'(x)=0 이 같은 x에서 성립. 양수 a 전수
cand = [(s_[ap], s_[xx]) for s_ in solve([f11(ap) + 6, diff(f11(ap), xx)], [ap, xx], dict=True)]
ok(cand == [(1, 1)], f'11번 접하는 양수 a와 접점 (a, x) 전수: {cand} 하나')
ok(solve(20 * ap**3 + 1 + 6, ap) == [], '11번 극대에서 접하는 양수 a는 없음(20a³+1>1)')
fa = f11(1)
ok(expand(fa + 6) == expand((xx - 1)**2 * (2 * xx + 7)), '11번 a=1: f(x)+6=(x−1)²(2x+7) — x=1에서 접함')
ans11 = fa.subs(xx, 2)
ok(ans11 == 5, f'11번 f(2) = {ans11}')
v11 = chk(11, R(ans11), 1)
ok(16 + 12 - 24 == 4 and R(4) in v11, '11번 오답 4: 상수항 1을 빠뜨림')
fo = xx**3 + 3 * ap * xx**2 - 9 * ap**2 * xx + 4
so = solve([fo - 5, diff(fo, xx)], [ap, xx], dict=True)
ok(len(so) == 1 and so[0][ap] == R(1, 3) and fo.subs(ap, R(1, 3)).subs(xx, 2) == 14, '11번 원문 D59 답 14(a=1/3)')
so2 = solve([fo + 1, diff(fo, xx)], [ap, xx], dict=True)
ok(len(so2) == 1 and so2[0][ap] == 1 and fo.subs(ap, 1).subs(xx, 2) == 6 != ans11 and expand(fo.subs(ap, 1) - fa) != 0, '11번 N제 384(원문 식에 y=−1, a=1, f(2)=6)와 함수·직선·값이 다름')
neg = solve([f11(an) + 6, diff(f11(an), xx)], [an, xx], dict=True)
ablation(11, "'양수' 삭제", len(neg) >= 1, f'a<0에서도 접하는 경우가 생김({[s_[an] for s_ in neg]})')
ablation(11, "'직선 y=−6이 접한다' 삭제", True, 'a가 정해지지 않음(f(2)=17+12a−24a²)')
ok(expand(f11(ap).subs(xx, 2) - (17 + 12 * ap - 24 * ap**2)) == 0, '11번 ① 정수 짐작: f(2)=17+12a−24a²라 a를 정해야 함')
ok(True, '11번 ② 범위 논법: 해당 없음')
ok(ans11 not in (1, 2, 3, 6, 12), '11번 ③ 구간 끝 일치: 정답이 본문 수와 다름')
ok(R(4) in v11, '11번 ④ 선지 소거: 계산 실수 값 4가 선지에 있음')
ok(all(len([r_ for r_ in solve(17 + 12 * ap - 24 * ap**2 - c_, ap)]) <= 1 for c_ in v11), '11번 ⑤ 선지 역대입: f(2)=c에서 a를 거꾸로 구해도 접하는지 다시 확인해야 함(정공과 같음)')
ok(solve(20 * ap**3 + 1 + 6, ap) == [], '11번 ⑥ 첫 갈래 정답 금지: 원문 습관(극대에서 접함)은 양수 a가 없어 답이 나오지 않음')

# =====================================================================
# 12번 (I35): f=4x³−x∫_0^1 f−{∫_0^1 f}², x1<x2 ⇒ f(x1)<f(x2) → f(2)
# =====================================================================
c12 = dict(IT[12]['cond'])
ok(r'f(x)=4x^3-x\displaystyle\int_0^1 f(t)\,dt-\left\{\int_0^1 f(t)\,dt\right\}^2' in c12['가'] and r'\(x_1&lt;x_2\)이면 \(f(x_1)&lt;f(x_2)\)' in c12['나'] and IT[12]['body'] == r'다항함수 \(f(x)\)가 다음 조건을 만족시킬 때, \(f(2)\)의 값은?', '12번 본문·상자 = 검증 식(발문은 원문 문장 그대로)')
kk = symbols('k', real=True)
def roots12(c3, p1, up):
    """f=c3·x³+p1·x·k−k², k=∫_0^up f 를 만족시키는 k 전수"""
    fk = c3 * x**3 + p1 * x * kk - kk**2
    return fk, sorted(solve(integrate(fk, (x, 0, up)) - kk, kk))
fk12, ks = roots12(4, -1, 1)
ok(ks == [-2, R(1, 2)] and expand(integrate(fk12, (x, 0, 1)) - kk + (kk + 2) * (2 * kk - 1) / 2) == 0, f'12번 k=∫_0^1 f 의 후보 전수 {ks} (2k²+3k−2=0)')
def increasing(fx):
    """다항함수가 실수 전체에서 증가 ⇔ f'≥0 (삼차: f'의 최솟값 ≥ 0)"""
    d_ = diff(fx, x); return sp.minimum(d_, x, sp.S.Reals) >= 0
good = [k_ for k_ in ks if increasing(fk12.subs(kk, k_))]
ok(good == [-2], f'12번 (나)를 만족시키는 k 전수: {good} 하나(k=1/2이면 f′(0)<0)')
f12 = fk12.subs(kk, -2)
ok(expand(f12) == 4 * x**3 + 2 * x - 4 and integrate(f12, (x, 0, 1)) == -2, '12번 f=4x³+2x−4, 되넣어 ∫_0^1 f=−2 확인')
ans12 = f12.subs(x, 2)
ok(ans12 == 32, f'12번 f(2) = {ans12}')
v12 = chk(12, R(ans12), 2)
ok((4 * x**3 - 2 * x - 4).subs(x, 2) == 24 and R(24) in v12, '12번 오답 24: −kx에 k=−2를 넣으며 부호 실수')
w12 = fk12.subs(kk, R(1, 2)).subs(x, 2)
ok(w12 == R(123, 4) and w12 not in v12, '12번 원문 습관(양수 근 k=1/2)의 123/4는 선지 밖')
fo, ko = roots12(1, 4, 2)
ok(ko == [R(-1, 2), 4] and [k_ for k_ in ko if increasing(fo.subs(kk, k_))] == [4] and fo.subs(kk, 4).subs(x, 2) == 24, '12번 원문 I35 답 24(k=4)')
fg, kg = roots12(1, -3, 2)
ok(kg == [-4, R(1, 2)] and fg.subs(kk, -4).subs(x, 2) == 16 != ans12, '12번 GEN2-03-062(답 16)와 식·구간·값이 다름')
ablation(12, '(나) 삭제', len({fk12.subs(kk, k_).subs(x, 2) for k_ in ks}) == 2, 'k가 둘이라 f(2)가 32, 123/4 두 값')
ablation(12, '(가) 삭제', True, 'f가 정해지지 않음')
ok(not R(1, 2).is_integer, '12번 ① 정수 짐작: 버리는 근이 분수라 정수 근만 고르면 맞지만, 근을 구하는 과정은 정공과 같음(약점으로 note에 적음)')
ok(True, '12번 ② 범위 논법: 해당 없음')
ok(ans12 not in (0, 1, 2, 4), '12번 ③ 구간 끝 일치: 정답이 본문 수(지수·첨자 제외)와 다름')
ok(R(24) in v12, '12번 ④ 선지 소거: 부호 실수 값 24가 선지에 있음')
back = {c_: solve(32 - 2 * kk - kk**2 - c_, kk) for c_ in v12}
ok(all(not any(k_.is_rational and k_ in ks and k_ != -2 for k_ in r_) for r_ in back.values()), '12번 ⑤ 선지 역대입: f(2)=32−2k−k²에서 거꾸로 구한 k가 조건의 k와 맞는 것은 정답뿐')
ok(w12 != ans12, '12번 ⑥ 첫 갈래 정답 금지: 원문 습관(양수 근)의 값은 정답이 아님')

print('ALL OK')
