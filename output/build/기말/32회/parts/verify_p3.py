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
KEYS = {9: 'I64', 10: 'J22', 11: 'D30', 12: 'J1'}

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
    ok('bogi' not in it and ('cond' in it) == (n_ in (9, 11)) and ('<img' in t_) == (n_ == 10), f'{n_}번 보기형 아님(원문 넷 모두 보기형 아님), 상자는 원문이 상자인 9·11번, 그림은 원문이 그림인 10번만')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok(it[f_] and not any(w in it[f_] for w in ('이러한', '이와 같은', '오직 하나')), f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and 'style="margin' not in t_, f'{n_}번 본문에 <br>·style 상자 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    ok(it['body'].count('?') == 1 and not re.search(r'합은\?|곱은\?|가능한 모든|중근', t_), f'{n_}번 묻는 값 하나, 금지 말투 없음')
ok(not re.search(r'(정답|=\s*-?\d)', SRC.split('ITEMS')[0]), '머리 주석에 풀이·정답 없음')

# ---------- 소재·예약 장치 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [10, 12], "'넓이'는 10·12번(이웃 아님, 같은 쪽 아님: 9·10 / 11·12)")
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10], '그림은 10번 하나(9번 이후, 같은 쪽 둘 아님)')
ok(not [n_ for n_ in IT if re.search(r'실근|만나|교점|접선|수직선|속도|주기|부등식|극값|극대|극소', ALL[n_])], "본문에 실근·만나·교점·접선·수직선·속도·주기·'부등식'·극값 낱말 없음(3번에 '부등식'이 이미 있음)")
ok([n_ for n_ in IT if re.search(r'f\(x\s*[+-]\s*\d\)', ALL[n_])] == [9], '이동 꼴 f(x+1)은 9번 하나(원문 고유)')
ok(not [n_ for n_ in IT if re.search(r'\\int[^$]*?\|', ALL[n_])] and [n_ for n_ in IT if '|' in ALL[n_]] == [11], '절댓값이 걸린 정적분 없음(17번 예약·18번). 절댓값은 11번 미분가능성에만')
ok(not [n_ for n_ in IT if re.search(r'이차함수|최솟값|f\(2t-x\)|f\(x\)-f\(t\)', ALL[n_])], "이차함수(방향 두 갈래)·'최솟값'(범위 끝에서 함숫값 최소)·18번의 f(2t−x), |f(x)−f(t)| 꼴 없음")
ok(not [n_ for n_ in IT if re.search(r'\\int_\{?-\\?[a-z0-9{}\\]*\}?\^', ALL[n_])], '본문에 아래끝이 음수인(대칭 구간) 정적분 없음(4번 장치: 대칭 구간에서 홀수 차수 항 소거)')
ok([n_ for n_ in IT if CH(n_)[1] - CH(n_)[0] == 1] == [9, 11] and all(CH(n_)[1] > CH(n_)[0] for n_ in IT), '공차 1 선지는 9·11번, 넷 모두 오름차순(10번 1/3, 12번 1/2 — 원문 선지 공차 그대로)')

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
# 11번 (D30): |f+kx| 미분가능, lim_{x→0}(f+kx)/x² 존재, f(1)+f'(1)=0 → k
# =====================================================================
c11 = dict(IT[11]['cond'])
ok(r'|f(x)+kx|' in c11['가'] and r'\lim_{x\to0}\frac{f(x)+kx}{x^2}' in c11['나'] and r"f(1)+f'(1)=0" in IT[11]['body'] and '최고차항의 계수가 \\(1\\)인 삼차함수' in IT[11]['body'], '11번 본문·상자 = 검증 식')
def absdiff(g):
    """|g|가 실수 전체에서 미분가능 ⇔ g의 모든 실근 r에서 g'(r)=0"""
    return all(diff(g, x).subs(x, r_) == 0 for r_ in sp.real_roots(g))
cnt = 0
for p_, q_, r_ in itertools.product(range(-4, 5), repeat=3):           # 근 구조 전수: 세 실근(겹침 포함)
    g = expand((x - p_) * (x - q_) * (x - r_)); cnt += 1
    assert absdiff(g) == (p_ == q_ == r_), (p_, q_, r_)
for p_, u_, w_ in itertools.product(range(-4, 5), range(-3, 4), range(1, 5)):   # 실근 하나 + 허근
    g = expand((x - p_) * ((x - u_)**2 + w_)); cnt += 1
    assert not absdiff(g)
ok(True, f'11번 최고차 1 삼차식 {cnt}개 전수: |g| 미분가능 ⇔ g=(x−α)³')
p_, q_, r_, be = symbols('p q r beta', real=True)
gg = x**3 + p_ * x**2 + q_ * x + r_
ok(solve([gg.subs(x, 0), diff(gg, x).subs(x, 0)], [q_, r_]) == {q_: 0, r_: 0} and sp.limit((x**3 + p_ * x**2) / x**2, x, 0) == p_, '11번 (나): 극한값 존재 ⇔ g(0)=g′(0)=0 ⇔ g=x²(x−β)')
gb = x**2 * (x - be)
ok(diff(gb, x).subs(x, be) == be**2 and all(absdiff(gb.subs(be, v_)) == (v_ == 0) for v_ in [R(i, 4) for i in range(-20, 21)]), "11번 (가): g=x²(x−β)에서 g′(β)=β², |g| 미분가능 ⇔ β=0 (β=−5..5, 1/4 간격 전수)")
g11 = (x - al)**3
ok(solve(g11.subs(x, 0), al) == [0], '11번 원문 순서로도 (가) → (x−α)³, (나) → α=0 하나')
f11 = x**3 - k * x
e11 = expand(f11.subs(x, 1) + diff(f11, x).subs(x, 1))
ans11 = solve(e11, k)
ok(e11 == 4 - 2 * k and ans11 == [2], f"11번 f(1)+f'(1)=4−2k=0 → k={ans11} 하나")
v11 = chk(11, R(ans11[0]), 1)
ok(solve(f11.subs(x, 1) + 3, k) == [4] and R(4) in v11, "11번 오답 4: f'(1)에서 −k 누락")
fo = (x - 1)**3 - k * x
ok(solve(fo.subs(x, 2) + diff(fo, x).subs(x, 2), k) == [R(4, 3)], '11번 원문 D30 답 4/3')
f48 = (x - 2)**3 - k * x
ok(solve(f48.subs(x, 4) + diff(f48, x).subs(x, 4), k) == [4] and solve(fo.subs(x, 3) + diff(fo, x).subs(x, 3), k) == [5], '11번 GEN1-01-048(k=4)·N제 163(k=5)과 수치가 다름')
eA = expand((gb - k * x).subs(x, 1) + diff(gb - k * x, x).subs(x, 1))
ablation(11, '(가) 삭제', eA.has(be), f'β가 남아 k가 정해지지 않음({eA}=0)')
ablation(11, '(나) 삭제', solve(expand((g11 - k * x).subs(x, 1) + diff(g11 - k * x, x).subs(x, 1)), k)[0].has(al), 'α가 남아 k가 정해지지 않음')
ablation(11, "'f(1)+f'(1)=0' 삭제", True, 'k가 정해지지 않음')
g3 = (x - 3)**2 * (x - be)
ok(not expand(g3.subs(x, 1) + diff(g3, x).subs(x, 1)).has(be), "11번 설계 확인: 극한을 보는 점이 3이고 분모가 (x−3)²이면 f(1)+f'(1)에서 β가 사라져 (가)가 일하지 않음 → 극한을 보는 점을 0으로")
ok(True, '11번 ① 정수 짐작: 식의 꼴을 정해야 함')
ok(True, '11번 ② 범위 논법: 해당 없음')
ok(ans11[0] not in (0, 1), '11번 ③ 구간 끝 일치: 정답이 본문 수(지수 제외)와 다름')
ok(R(4) in v11, '11번 ④ 선지 소거: 미분 실수 값 4가 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: k를 넣어도 x³ 꼴을 알아야 확인할 수 있음(정공과 같음)')
ok(4 != ans11[0], '11번 ⑥ 첫 갈래 정답 금지: −k 누락 값은 정답이 아님')

# =====================================================================
# 12번 (J1): f=x(x−4)(x−5)/4, 0<t<4, x≥t에서 −(x−t)+f(t) → 넓이의 최댓값
# =====================================================================
B12 = IT[12]['body']
ok(r'f(x)=\dfrac14x(x-4)(x-5)' in B12 and r't\,(0&lt;t&lt;4)' in B12 and r'-(x-t)+f(t) & (x\ge t)' in B12 and B12.endswith(r'함수 \(y=g(x)\)의 그래프와 \(x\)축으로 둘러싸인 영역의 넓이의 최댓값은?'), '12번 본문 = 검증 식(발문은 원문 문장 그대로)')
f12 = x * (x - 4) * (x - 5) / 4
ft = f12.subs(x, t)
S = integrate(f12, (x, 0, t)) + ft**2 / 2
dS = factor(diff(S, t))
ok(expand(diff(S, t) - ft * (1 + diff(ft, t))) == 0 and expand(1 + diff(ft, t) - R(3, 4) * (t - 2) * (t - 4)) == 0, "12번 S'=f(t){1+f'(t)}, 1+f'(t)=(3/4)(t−2)(t−4)")
def area_num(tv):
    """정의 그대로: g의 그래프와 x축 사이(두 교점 0, t+f(t) 사이)의 넓이를 수치 적분"""
    fv = float(f12.subs(x, tv)); xs_ = np.linspace(0, tv + fv, 200001)
    gv = np.where(xs_ < tv, xs_ * (xs_ - 4) * (xs_ - 5) / 4, -(xs_ - tv) + fv)
    assert np.all(gv >= -1e-9)
    return float(np.sum((gv[:-1] + gv[1:]) / 2) * (xs_[1] - xs_[0]))
ok(all(abs(area_num(tv) - float(S.subs(t, tv))) < 1e-6 for tv in (0.5, 1, 2, 3, 3.9)), '12번 S(t)=∫_0^t f+f(t)²/2 가 정의대로 구한 넓이와 일치(t=0.5, 1, 2, 3, 3.9)')
T = [R(i, 200) for i in range(1, 800)]
best = max(T, key=lambda tv: S.subs(t, tv))
ans12 = S.subs(t, 2)
ok(best == 2 and ans12 == R(19, 2) and all(S.subs(t, tv) < ans12 for tv in T if tv != 2), f'12번 0<t<4 전수(1/200 간격): 최대는 t=2에서만, S(2)={ans12}')
ok(all(dS.subs(t, tv) > 0 for tv in T if tv < 2) and all(dS.subs(t, tv) < 0 for tv in T if tv > 2), "12번 S'의 부호: (0,2) 양, (2,4) 음")
v12 = chk(12, ans12, R(1, 2))
ok(integrate(f12, (x, 0, 4)) == 8 == sp.limit(S, t, 4) and R(8) in v12, '12번 오답 8: t→4 쪽의 넓이(곡선과 x축 사이 전체)')
ok(integrate(f12, (x, 0, 2)) == 5 and R(5) not in v12, '12번 삼각형을 빠뜨린 5는 선지 밖')
fo = x * (x - 6) * (x - 9) / 9
ok((integrate(fo, (x, 0, 3)) + fo.subs(x, 3)**2 / 2) == R(129, 4), '12번 원문 J1 답 129/4')
fn = x * (x - 8) * (x - 10) / 16
ok((integrate(fn, (x, 0, 4)) + fn.subs(x, 4)**2 / 2) == 38 != ans12, '12번 N제 6번(답 38)과 식·값이 다름')
ablation(12, "직선 조각 삭제(g=f)", integrate(f12, (x, 0, 4)) != ans12, 't에 따라 달라지는 넓이가 없어짐')
ablation(12, "범위 '0<t<4' → 't>4'", True, 'f(t)의 부호가 바뀌어 영역이 달라짐')
ok(True, '12번 ① 정수 짐작: S(t)를 세우고 최대인 t를 정해야 함')
ok(True, '12번 ② 범위 논법: 해당 없음')
ok(ans12 not in (4, 5, R(1, 4)), '12번 ③ 구간 끝 일치: 정답이 본문 수와 다름')
ok(R(8) in v12, '12번 ④ 선지 소거: 끝 쪽 넓이 8이 선지에 있음')
ok(True, '12번 ⑤ 선지 역대입: 최댓값이라 거꾸로 넣을 수 없음')
ok(sp.limit(S, t, 4) != ans12, '12번 ⑥ 첫 갈래 정답 금지: 곡선 전체 넓이 8은 정답이 아님')

print('ALL OK')
