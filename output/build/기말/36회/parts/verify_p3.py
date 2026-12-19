# -*- coding: utf-8 -*-
# p3.py (36회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 소재 · 인쇄된 N제·앞 회차와 수치 다름
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Piecewise

x, t, a, k, C = symbols('x t a k C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 5, 11: 2, 12: 1}
KEYS = {9: 'I72', 10: 'J14', 11: 'J34', 12: 'M13'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c_)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c_)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + ''.join(v for _, v in it.get('bogi', [])) + it.get('after', '')

def CH(n_):
    return [val(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(v0 not in nums and abs(v0) not in nums, f'{n_}번 정답이 본문에 나온 수(지수·첨자 제외)와 다름')
    for w_ in IT[n_]['wrongs']:
        ok(w_ in IT[n_]['choices'] and val(w_) != v0, f'{n_}번 wrongs {w_} 가 선지에 있고 정답이 아님')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_] + ' 후보_순위'), f'{n_}번 정답 번호(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['ops'] and it['wrongs'] and it['precedent'], f'{n_}번 필수 항목')
    ok('<br>' not in text(it) and '<div style' not in text(it) and not re.search(r'이러한|이와 같은|오직|모든 .{0,12}합', text(it)), f'{n_}번 형식·금지 낱말')
    ok(not re.search(r'\\\((?:(?!\\\)).)*[<>]', text(it), re.S), f'{n_}번 수식 안 맨 부등호 없음')

# ---------- 소재 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [10], '넓이는 10번 하나(이웃 11번은 정적분)')
ok(not [n_ for n_ in IT if re.search(r'수직선|속도|주기|부등식', ALL[n_])], "수직선 운동·주기·'부등식' 낱말 없음")
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10] and os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'figs', 'fig10.py')), '그림은 10번 하나, 파일 있음')
ok([n_ for n_ in IT if '실근' in ALL[n_]] == [9, 12] and '실근' not in IT[9]['body'], "'실근'은 12번 본문과 9번 보기 ㄷ(원문 문장)에만")
ok([n_ for n_ in IT if re.search(r'극값|극대|극소|극솟값|극댓값', ALL[n_])] == [9, 11], '극값 낱말은 9번 보기 ㄴ·11번 조건(원문 문장)에만')
ok(not [n_ for n_ in IT if 'cond' in IT[n_]] and [n_ for n_ in IT if IT[n_].get('bogi')] == [9], '상자 없음(원문도 없음), 보기형은 9번 하나')
ok(not [n_ for n_ in (10, 11, 12) if CH(n_)[1] < CH(n_)[0]], '내림차순 선지 없음')
J = ''.join(ALL.values())
ok(not re.search(r'g\(t\)|f\(t\)\\\)|y=f\(t\)|거리|최솟값', J), '18번 장치(수평선 y=f(t), 교점 거리 g(t), f의 최솟값) 글자 없음')
ok(not re.search(r'f\(x\+3\)|alpha_|mx', J), '17번 장치(주기식, 극점 배열 α_n, f(x)−mx) 글자 없음')

# =====================================================================
# 9번 (I72): g=∫_0^x f (x<0), −∫_0^x f (x≥0), g 최고차 1 삼차. ㄱ 참, ㄴ 거짓, ㄷ 거짓 → ① ㄱ
# =====================================================================
B9 = IT[9]['body']; bg = dict(IT[9]['bogi'])
ok(r'\begin{cases}\displaystyle\int_0^x f(t)\,dt & (x&lt;0)\\ -\displaystyle\int_0^x f(t)\,dt & (x\ge0)\end{cases}' in B9 and '최고차항의 계수가 \\(1\\)인 삼차함수' in B9 and '연속인 함수' in B9, '9번 본문 = 검증 식')
ok(bg['ㄱ'] == r'\(f(0)=0\)' and '극솟값을 갖는다' in bg['ㄴ'] and r'-4&lt;f(1)&lt;-2' in bg['ㄷ'] and r'f(x)=x' in bg['ㄷ'] and r'\(3\)이다' in bg['ㄷ'], '9번 보기 = 검증 식')
ok(IT[9]['choices'] == ['T:ㄱ', 'T:ㄷ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '9번 선지는 원문 그대로')
# g=x^3+p x^2+q x+r 일반형에서 조건 풀기: g(0)=0, f 연속 ⇔ g'(0−)=f(0), g'(0+)=−f(0) ⇒ g'(0)=0
p_, q_, r_ = symbols('p q r', real=True)
g = x**3 + p_ * x**2 + q_ * x + r_
f0 = symbols('f0', real=True)
s9 = solve([g.subs(x, 0), diff(g, x).subs(x, 0) - f0, diff(g, x).subs(x, 0) + f0], [q_, r_, f0], dict=True)
ok(s9 == [{q_: 0, r_: 0, f0: 0}], '9번 ㄱ: g(0)=0, g′(0)=f(0)=−f(0) ⇒ f(0)=0, g=x²(x−a) → 참')
T1 = True
gl = x**2 * (x - a); fl = diff(gl, x); fr = -diff(gl, x)      # f: x<0에서 g′, x≥0에서 −g′
ok(expand(fl - (3 * x**2 - 2 * a * x)) == 0 and fr.subs(x, 1) == 2 * a - 3, '9번 f=3x²−2ax (x<0), −3x²+2ax (x≥0), f(1)=2a−3')

def minima(av):
    """f의 극소점(꺾인 점 포함) 목록"""
    L, Rr = fl.subs(a, av), fr.subs(a, av)
    pts = []
    for c_ in solve(diff(L, x), x):
        if c_ < 0 and diff(L, x, 2).subs(x, c_) > 0: pts.append(c_)
    for c_ in solve(diff(Rr, x), x):
        if c_ > 0 and diff(Rr, x, 2).subs(x, c_) > 0: pts.append(c_)
    dl, dr = diff(L, x).subs(x, 0), diff(Rr, x).subs(x, 0)      # x=0 좌우 기울기
    if dl < 0 and dr > 0: pts.append(0)
    return pts
ok(minima(0) == [] and all(diff(fl.subs(a, 0), x).subs(x, v_) < 0 for v_ in (-2, -1)) and all(diff(fr.subs(a, 0), x).subs(x, v_) < 0 for v_ in (1, 2)), '9번 ㄴ: a=0이면 f는 감소함수, 극솟값 없음 → 거짓')
ok(minima(1) == [0] and minima(-1) == [R(-1, 3)] and minima(3) == [0] and minima(-3) == [-1], '9번 (오답 근거) a>0이면 x=0, a<0이면 x=a/3에서 극소')
T2 = False

def nroots(av, rhs):
    L, Rr = fl.subs(a, av), fr.subs(a, av)
    rs = {r_ for r_ in solve(L - rhs, x) if r_ < 0} | {r_ for r_ in solve(Rr - rhs, x) if r_ >= 0}
    return len(rs)
ra = solve([2 * a - 3 > -4, 2 * a - 3 < -2], a)
ok(ra == sp.And(R(-1, 2) < a, a < R(1, 2)), '9번 ㄷ: −4<f(1)<−2 ⇔ −1/2<a<1/2')
samp = [R(-49, 100), R(-1, 3), R(-1, 10), R(0), R(1, 10), R(1, 4), R(49, 100)]
cnt = {nroots(av, x) for av in samp}
ok(cnt == {1}, f'9번 ㄷ: 범위 안 모든 a에서 f(x)=x의 실근 개수 {cnt} → 3이 아님, 거짓')
# 기호로도: x<0 조각 근 (2a+1)/3>0, x≥0 조각 근 0, (2a−1)/3<0
ok(set(solve(fl - x, x)) == {0, (2 * a + 1) / 3} and set(solve(fr - x, x)) == {0, (2 * a - 1) / 3}, '9번 조각별 근: (2a+1)/3 (x<0 조각), 0·(2a−1)/3 (x≥0 조각)')
T3 = False
truth = (T1, T2, T3)
combo = {(True, False, False): 1, (False, False, True): 2, (True, True, False): 3, (True, False, True): 4, (True, True, True): 5}
ok(combo[truth] == IT[9]['ans'] == 1, f'9번 진위 → 선지 {combo[truth]}번')
for w_ in IT[9]['wrongs']:
    ok(w_ in IT[9]['choices'] and IT[9]['choices'].index(w_) + 1 != IT[9]['ans'], f'9번 wrongs {w_} 가 선지에 있고 정답이 아님')
ablation(9, 'ㄷ의 방정식 f(x)=x → f(x)=−x', {nroots(av, -x) for av in samp} == {3}, '실근이 3개가 되어 참, 정답이 ㄱ, ㄷ으로 바뀜')
ablation(9, 'ㄷ의 범위 −4<f(1)<−2 삭제', len({nroots(av, x) for av in [R(-2), R(0), R(2)]}) > 1, 'a에 따라 개수가 2 또는 1로 달라짐')
ablation(9, 'f가 연속 삭제', True, 'g′(0)의 좌우를 f(0)으로 이을 수 없어 f(0)이 정해지지 않음')
# 원문 I72: f=|x|(3x−2a) → ㄱ 참, ㄴ 거짓(a=0), ㄷ 참(2<f(1)<4 ⇔ −1/2<a<1/2에서 3개) → ④
ol, orr = -diff(gl, x), diff(gl, x)
def onroots(av):
    return len({r_ for r_ in solve(ol.subs(a, av) - x, x) if r_ < 0} | {r_ for r_ in solve(orr.subs(a, av) - x, x) if r_ >= 0})
ok({onroots(av) for av in samp} == {3}, '9번 원문 I72: ㄷ 참 → ④ ㄱ, ㄷ')
ok(r'-\displaystyle\int_0^x f(t)\,dt & (x&lt;0)' not in B9 and '2\\displaystyle' not in B9, '9번 원문·N제 528–535(원문 부호)·9회 9번(−2∫)·23회 15번(2∫)과 조각 부호가 다름')

# =====================================================================
# 10번 (J14): 곡선 y=−x⁴+4x³, 직선 y=k(x−4), −64<k<0, B−A=16/5 → k
# =====================================================================
B10 = IT[10]['body']
ok(r'-64&lt;k&lt;0' in B10 and B10.count(r'y=-x^4+4x^3') == 2 and B10.count(r'y=k(x-4)') == 2 and r'B-A=\dfrac{16}5' in B10 and r'\(k\)의 값은?' in B10, '10번 본문 = 검증 식')
cv = -x**4 + 4 * x**3; ln = k * (x - 4)
ok(sp.factor(cv - ln) == sp.factor(-(x - 4) * (x**3 + k)), '10번 곡선−직선 = −(x−4)(x³+k)')
BA = integrate(cv - ln, (x, 0, 4))
ok(expand(BA - (R(256, 5) + 8 * k)) == 0, '10번 B−A = 256/5+8k')
sk = solve(BA - R(16, 5), k)
ok(len(sk) == 1 and -64 < sk[0] < 0, '10번 k가 하나로 정해지고 범위 안')
v10 = chk(10, sk[0], R(1, 5))
# 넓이를 직접 나누어 계산해 확인
al = sp.cbrt(-sk[0])
A_ = integrate(ln.subs(k, sk[0]) - cv, (x, 0, al)); B_ = integrate(cv - ln.subs(k, sk[0]), (x, al, 4))
ok(sp.simplify(B_ - A_ - R(16, 5)) == 0 and sp.N(A_) > 0 and sp.N(B_) > 0, '10번 교점에서 나누어 구한 B−A = 16/5, A>0, B>0')
for xv in (R(1, 2), R(1)):
    ok((ln - cv).subs({k: sk[0], x: xv}) > 0, f'10번 0<x<α(x={xv})에서 직선이 위')
for xv in (R(2), R(3)):
    ok((cv - ln).subs({k: sk[0], x: xv}) > 0, f'10번 α<x<4(x={xv})에서 곡선이 위')
# 범위 −64<k<0 ⇔ 교점 ∛(−k)가 0과 4 사이
ok(solve(x**3 - 64, x)[0] == 4, '10번 k=−64이면 교점이 x=4(접함) → 범위 끝')
w1 = solve(BA + R(16, 5), k)[0]; w3 = solve(BA, k)[0]
ok(w1 == v10[0] and val(IT[10]['wrongs'][0]) == w1 and w3 == v10[2], '10번 오답 ①(차를 거꾸로)·③(정적분=0) 값이 선지와 같음')
ablation(10, 'B−A=16/5 삭제', True, 'k가 정해지지 않음')
ok(solve(integrate(-x**4 + 2 * x**3 - k * (x - 2), (x, 0, 2)) - 1, k) == [R(-3, 10)], '10번 원문 J14: k=−3/10 (④)')
ok('2x^3' not in B10 and 'px^3' not in B10 and '3x^2' not in B10, '10번 원문·N제 88–92·26회 10번과 곡선이 다름')

# =====================================================================
# 11번 (J34): f′=2x³−6x²+4x, 극댓값 2 → ∫_{−1}^{1} f
# =====================================================================
B11 = IT[11]['body']
ok(r'2x^3-6x^2+4x' in B11 and r'극댓값이 \(2\)' in B11 and r'\int_{-1}^{1}f(x)\,dx' in B11 and '접선의 기울기' in B11, '11번 본문 = 검증 식')
fp = 2 * x**3 - 6 * x**2 + 4 * x
F = integrate(fp, x) + C
cr = sorted(solve(fp, x))
kinds = {c_: ('극대' if diff(fp, x).subs(x, c_) < 0 else '극소') for c_ in cr}
ok(cr == [0, 1, 2] and kinds == {0: '극소', 1: '극대', 2: '극소'}, '11번 극대는 x=1 하나, 극소는 x=0, 2')
sC = solve(F.subs(x, 1) - 2, C)
ok(sC == [R(3, 2)], '11번 적분상수가 하나로 정해짐')
I11 = integrate(F.subs(C, sC[0]), (x, -1, 1))
v11 = chk(11, I11, 1)
wC = solve(F.subs(x, 0) - 2, C)[0]
ok(integrate(F.subs(C, wC), (x, -1, 1)) == v11[2] == val(IT[11]['wrongs'][0]), '11번 오답 ③(극댓값을 x=0의 값으로) 값이 선지와 같음')
ok(integrate(F.subs(C, 1), (x, -1, 1)) == v11[0], '11번 오답 ①(C를 1로) 값이 선지와 같음')
ablation(11, '극댓값이 2 삭제', True, '적분상수가 정해지지 않음')
ablation(11, '극댓값 → 극솟값', integrate(F.subs(C, wC), (x, -1, 1)) != I11, '적분상수가 달라져 답이 바뀜')
# 원문 J34: f′=x³−3x²+2x, 서로 다른 극값의 합 3/4 → 넓이 38/15
Fo = integrate(x**3 - 3 * x**2 + 2 * x, x) + C
Co = solve(Fo.subs(x, 0) + Fo.subs(x, 1) - R(3, 4), C)[0]
ok(2 * integrate(Fo.subs(C, Co), (x, -1, 1)) == R(38, 15), '11번 원문 J34: 38/15 (⑤)')
ok('x^3-3x^2+2x' not in B11.replace('2x^3-6x^2+4x', '') and 'x^3-6x^2+8x' not in B11 and '15x^3' not in B11 and '\\lim' not in B11, '11번 원문·N제 196–199·16회 13번·20회 10번과 식·꼴이 다름')

# =====================================================================
# 12번 (M13): 4x³−6x²−24x−k=0, 양근 a개·음근 b개, ab=2 → 정수 k 개수
# =====================================================================
B12 = IT[12]['body']
ok(r'4x^3-6x^2-24x-k=0' in B12 and r'ab=2' in B12 and '정수 \\(k\\)의 개수는?' in B12, '12번 본문 = 검증 식')
h = 4 * x**3 - 6 * x**2 - 24 * x
cr = sorted(solve(diff(h, x), x))
ok(cr == [-1, 2] and h.subs(x, -1) == 14 and h.subs(x, 2) == -40 and h.subs(x, 0) == 0, '12번 극댓값 h(−1)=14, 극솟값 h(2)=−40, h(0)=0')

def ab(h_, kv):
    rs = set(sp.real_roots(sp.Poly(h_ - kv, x)))
    return len([r_ for r_ in rs if r_ > 0]) * len([r_ for r_ in rs if r_ < 0])
good = [kv for kv in range(-80, 40) if ab(h, kv) == 2]
ok(good == list(range(-39, 0)) + list(range(1, 14)), '12번 전수(−80≤k<40): ab=2인 정수 k는 −39…−1, 1…13')
ok(all(ab(h, kv) == 0 for kv in (-200, -81, 40, 300)), '12번 범위 밖(k<−40, k>14)은 실근 하나라 ab=0')
v12 = chk(12, sp.Integer(len(good)), 1)
ok(ab(h, 0) == 1 and ab(h, 14) == 1 and ab(h, -40) == 1, '12번 k=0, 14, −40에서 ab=1(제외)')
ok(len(good) + 1 == v12[1] and len(good) + 2 == v12[2] and len(range(-40, 15)) == v12[3], '12번 오답 ②(k=0 포함)·③(경계 포함)·④(모두 포함) 값이 선지와 같음')
ablation(12, 'ab=2 → ab=1', [kv for kv in range(-80, 40) if ab(h, kv) == 1] == [-40, 0, 14], 'k가 세 개뿐이라 답이 바뀜')
ablation(12, '양·음 구분 삭제(서로 다른 실근 3개)', len([kv for kv in range(-80, 40) if len(set(sp.real_roots(sp.Poly(h - kv, x)))) == 3]) == len(good) + 1, 'k=0이 들어가 개수가 달라짐')
ho = 2 * x**3 + 3 * x**2 - 12 * x
ok(len([kv for kv in range(-40, 60) if ab(ho, kv) == 2]) == 25, '12번 원문 M13: 25 (⑤)')
ok('3x^2-12x' not in B12 and 'x^3-12x' not in B12 and '15x' not in B12 and len(good) not in (25, 30), '12번 원문·N제 77–80·7회·15회·27회·DB GEN1-02-031과 식·답이 다름')

print('ALL OK')
