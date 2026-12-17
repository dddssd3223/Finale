# -*- coding: utf-8 -*-
# p4.py (34회 13·14·15·16번: D36·M25·J58·I61) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
from fractions import Fraction as Fr
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Poly, factor

x, t, a, b, c, k, al, be, p, q = symbols('x t a b c k alpha beta p q', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 4, 15: 3, 16: 2}
KEYS = {13: 'D36', 14: 'M25', 15: 'J58', 16: 'I61'}   # 14번은 원문 교체(D30 → M25, 진행자 결정)

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + ''.join(v for _, v in it.get('bogi', [])) + it.get('after', '')

def CH(n_):
    return [R(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<[^>]+>', ' ', text(IT[n_])).replace('&lt;', ' ').replace('&gt;', ' ')
    plain = re.sub(r'\\d?frac\s*\{?\d+\}?\s*\{?\d+\}?', ' ', plain)
    plain = re.sub(r'\\[a-zA-Z]+', ' ', plain)
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·적분 끝·분수 제외) {sorted(nums)}와 다름')

def wrong_in(n_, val, label):
    ok(str(val) in IT[n_]['choices'] and IT[n_]['choices'].index(str(val)) != IT[n_]['ans'] - 1, f'{n_}번 오답 경로 [{label}] 값 {val}이 선지에 있음')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호 {it["ans"]}·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '부등식' not in t_ and '값의 합' not in t_, f'{n_}번 본문에 오직 하나·부등식·값의 합 글자 없음')
    ok(('넓이' in t_) == (n_ == 15) and not re.search(r'수직선|속도|실근', t_), f'{n_}번 소재 글자(넓이는 15번만, 수직선·실근 없음)')
    ok(('fig_' in t_) == (n_ == 15), f'{n_}번 그림 여부(15번만)')
    t2 = re.sub(r'<div class="fig">.*?</div>', '', t_)
    ok('<div' not in t2 and '<br' not in t2 and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t2), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(os.path.exists(os.path.join(HERE, 'fig_15.svg')), '15번 그림 파일 parts/fig_15.svg 있음')

# =====================================================================
# 13번 (D36): f=x⁴/2−8x³/3+ax²+bx, (가) x=0 극값, (나) (0,∞) 증가 → f′(3)의 최솟값
# =====================================================================
ok(r"\dfrac12x^4-\dfrac83x^3+ax^2+bx" in IT[13]['body'] and r"f'(3)\)의 최솟값" in IT[13]['body'] and r"x=0" in IT[13]['cond'][0][1] and r"(0,\,\infty)" in IT[13]['cond'][1][1], '13번 본문 식')
f13 = x**4 / 2 - R(8, 3) * x**3 + a * x**2 + b * x
d13 = diff(f13, x)
ok(expand(d13 - (2 * x**3 - 8 * x**2 + 2 * a * x + b)) == 0 and solve(d13.subs(x, 0), b) == [0], "13번 f′=2x³−8x²+2ax+b, (가) → b=0")
ok(expand(d13.subs(b, 0) - 2 * x * (x**2 - 4 * x + a)) == 0, "13번 b=0이면 f′=2x(x²−4x+a)")
def qinf(A2, B2, C2, lo):
    """이차식(A2>0)의 구간 (lo,∞) 위 하한"""
    v = -Fr(B2) / (2 * Fr(A2)); ev = lambda u: Fr(A2) * u * u + Fr(B2) * u + Fr(C2)
    return ev(v) if v > lo else ev(Fr(lo))
def feas13(av):          # b=0, x>0에서 x²−4x+a≥0 그리고 x=0에서 f′의 부호가 바뀜(a>0이면 x=0 근처에서 x²−4x+a>0)
    return qinf(1, -4, av, 0) >= 0 and av > 0
GA = [Fr(i, 8) for i in range(-80, 161)]
ok({av for av in GA if feas13(av)} == {av for av in GA if av >= 4}, '13번 전수(a 격자 1/8): 조건을 만족시키는 a는 a≥4 전부')
ok(expand(d13.subs({b: 0, a: 4}) - 2 * x * (x - 2)**2) == 0, '13번 a=4이면 f′=2x(x−2)² (x=0에서 부호가 바뀌고 x>0에서 음이 아님)')
v13 = d13.subs({b: 0, x: 3}); ok(expand(v13 - (6 * a - 18)) == 0, "13번 f′(3)=6a−18")
ans13 = v13.subs(a, 4); ok(ans13 == 6, '13번 최솟값 6')
chk(13, R(6), 2)
ok(v13.subs(a, 5) == 12, '13번 오답 경로 값 4(a의 최솟값), 12(a=5)'); wrong_in(13, 4, 'a의 최솟값'); wrong_in(13, 12, '등호를 빼고 a=5')
ok(v13.subs(a, 0) != ans13, '13번 우회로: 끝값 판정 a≥0으로 얻는 −18은 정답이 아님')
ok(R(9, 2) not in (R(4), ans13), '13번 범위 끝 4·답 6은 서답형2의 9/2와 다름(진행자 알림)')
# 조건 빼 보기
alt = expand(2 * (x - 3)**2 * (x + 2))
sa = solve(Poly(alt - d13, x).all_coeffs(), [a, b])
ablation(13, '(가)', sa == {a: -3, b: 36} and alt.subs(x, 3) == 0, "f′=2(x−3)²(x+2)(a=−3, b=36)는 (나)를 만족시키고 f′(3)=0<6")
ablation(13, '(나)', v13.subs(a, 1) < ans13, 'a에 제한이 없어(예: a=1이면 x=0에서 극값, f′(3)=−12) 최솟값이 없음')
# 원문: x⁴/4−2x³+ax²+bx, f′(1)의 최솟값 4
ok((1 - 6 + 2 * a).subs(a, R(9, 2)) == 4, '13번 원문 정답 4(④)')
# (가)가 일하는 자리: 원점을 지나는 접선의 접점 x=2의 오른쪽
ok([z for z in solve(sp.Eq(8 * t - 2 * t**2, diff(8 * t**2 - 2 * t**3, t)), t) if z != 0] == [2], '13번 (가)가 일하는 자리는 x>2 (3으로 둠)')

# =====================================================================
# 14번 (M25, 원문 교체 D30 → M25): f=−2x³+6x², x=p(양수)에서 극값, 접선의 y절편 g(t), [−p/2, p/2]에서 최솟값
# =====================================================================
ok(r"f(x)=-2x^3+6x^2" in IT[14]['body'] and r"\left[-\dfrac p2,\ \dfrac p2\right]" in IT[14]['body'] and r"접선의 \(y\)절편을 \(g(t)\)" in IT[14]['body'] and r"\(p\)는 양수" in IT[14]['body'] and 'cond' not in IT[14], '14번 본문 식')
def run14(ff, lo=None, hi=None):
    ps = [z for z in solve(diff(ff, x), x) if z > 0]; assert len(ps) == 1
    pv = ps[0]; lo = -pv / 2 if lo is None else lo; hi = pv / 2 if hi is None else hi
    gt = expand(ff.subs(x, t) - t * diff(ff, x).subs(x, t))
    cand = [lo, hi] + [z for z in solve(diff(gt, t), t) if lo < z < hi]
    return pv, gt, min(gt.subs(t, z) for z in cand), {z: gt.subs(t, z) for z in cand}
f14 = -2 * x**3 + 6 * x**2
p14, g14, m14, tab14 = run14(f14)
ok(solve(diff(f14, x), x) == [0, 2] and p14 == 2, '14번 극값은 x=0, 2에서, 양수 p=2 (유일)')
tl = sp.symbols('tl'); ln = diff(f14, x).subs(x, t) * (tl - t) + f14.subs(x, t)
ok(expand(ln.subs(tl, 0) - g14) == 0 and expand(g14 - (4 * t**3 - 6 * t**2)) == 0, "14번 접선의 y절편 g(t)=f(t)−tf′(t)=4t³−6t²")
ok(tab14 == {-1: -10, 1: -2, 0: 0} and m14 == -10, '14번 [−1,1]에서 g(−1)=−10, g(0)=0, g(1)=−2 → 최솟값 −10')
chk(14, R(-10), -4)
ok(g14.subs(t, 1) == -2 and -4 + 6 == 2, '14번 오답 경로 값 −2(극솟값), 2(부호 실수)'); wrong_in(14, -2, '극솟값을 최솟값으로'); wrong_in(14, 2, '부호 실수')
ok(f14.subs(x, -1) != m14, '14번 우회로: 함숫값 f(−1)=8은 정답이 아님')
# 조건 빼 보기
ablation(14, 'p는 양수', 0 in solve(diff(f14, x), x), 'p=0도 극값을 갖는 점이라 구간 [0, 0]이 되어 최솟값이 g(0)=0')
ablation(14, '구간의 왼쪽 끝 −p/2', run14(f14, lo=0)[2] == -2, '구간이 [0, p/2]이면 최솟값이 −2')
# 이웃 번호에 접선 글자 없음
ok('접선' in text(IT[14]) and all('접선' not in text(IT[n_]) for n_ in (13, 15, 16)), '접선 글자는 14번에만(13·15·16번에 없음)')
# 원문: −x³+6x² → −40
ok(run14(-x**3 + 6 * x**2)[2] == -40, '14번 원문 정답 −40(⑤)')

# =====================================================================
# 15번 (J58): f(1)=f(3)=0, f′(0)=−1, P(4,f(4)) → B−A
# =====================================================================
ok(r"f(1)=f(3)=0,\quad f'(0)=-1" in IT[15]['body'] and r"\mathrm{P}(4,\ f(4))" in IT[15]['body'] and r"\(B-A\)의 값은?" in IT[15]['body'] and 'fig_15.svg' in IT[15]['body'], '15번 본문 식')
def setup15(r1=1, r2=3, d0=-1, px=4, lead=1):
    ff = lead * (x - r1) * (x - r2) * (x - c)
    cs = solve(diff(ff, x).subs(x, 0) - d0, c)
    out = []
    for cv in cs:
        fv = expand(ff.subs(c, cv)); m_ = fv.subs(x, px) / px
        out.append((cv, fv, m_))
    return out
S15 = setup15(); ok(len(S15) == 1 and S15[0][0] == -1 and S15[0][1] == x**3 - 3 * x**2 - x + 3 and S15[0][2] == R(15, 4), '15번 c=−1, f=x³−3x²−x+3, 직선 OP의 기울기 15/4 (유일)')
f15, m15 = S15[0][1], S15[0][2]
hq = sp.quo(expand(f15 - m15 * x), x - 4); rq = [z for z in sp.real_roots(hq) if 0 < z < 4]
ok(rq == [R(1, 2)], '15번 선분 OP와 곡선이 만나는 P가 아닌 점 Q는 하나(x=1/2)')
qv = rq[0]
ok(all((f15 - m15 * x).subs(x, R(i, 20)) > 0 for i in range(0, 10)) and all((f15 - m15 * x).subs(x, R(i, 20)) < 0 for i in range(11, 80)), '15번 0≤x<q에서 곡선이 위, q<x<4에서 선분이 위(그림 구도)')
A15 = integrate(f15 - m15 * x, (x, 0, qv)); B15 = integrate(m15 * x - f15, (x, qv, 4))
ok(A15 > 0 and B15 > 0 and B15 - A15 == integrate(m15 * x - f15, (x, 0, 4)) == 26, f'15번 A={A15}, B={B15}, B−A=∫₀⁴(15x/4−f)=26')
T15 = R(1, 2) * 4 * f15.subs(x, 4); I15 = integrate(f15, (x, 0, 4)); ok((T15, I15) == (30, 4), '15번 삼각형 30, ∫₀⁴f=4')
chk(15, R(26), 4)
ar = integrate(f15, (x, 0, 1)) - integrate(f15, (x, 1, 3)) + integrate(f15, (x, 3, 4))
ok(T15 == 30 and T15 + I15 == 34 and ar == 12 and T15 - ar == 18, '15번 오답 경로 값 30(삼각형만), 34(더함), 18(x축과의 넓이 12를 뺌)')
wrong_in(15, 30, '삼각형만'); wrong_in(15, 34, '정적분을 더함'); wrong_in(15, 18, 'x축과의 넓이')
ok(A15 + B15 not in CH(15) and B15 not in CH(15), '15번 A+B, B만 구한 값은 선지에 없음')
# 조건 빼 보기
ffc = (x - 1) * (x - 3) * (x - c); vc = sp.simplify(R(1, 2) * 4 * ffc.subs(x, 4) - integrate(ffc, (x, 0, 4)))
ablation(15, "f′(0)=−1", sp.simplify(vc - (64 - 14 * c) / 3) == 0 and vc.subs(c, -1) == 26 and vc.subs(c, -2) != 26, f'B−A={sp.factor(vc)}가 남은 근 c에 따라 달라짐')
def val15(**kw):
    s_ = setup15(**kw); assert len(s_) == 1
    fv, mv = s_[0][1], s_[0][2]; px = kw.get('px', 4)
    return integrate(mv * x - fv, (x, 0, px))
ablation(15, 'f(1)=0', val15(r1=2) != 26, f'영점이 2, 3이면 {val15(r1=2)}')
ablation(15, 'f(3)=0', val15(r2=2) != 26, f'영점이 1, 2이면 {val15(r2=2)}')
ablation(15, '최고차항의 계수 1', val15(lead=2) != 26, f'최고차항의 계수가 2이면 {val15(lead=2)}')
ablation(15, 'P의 x좌표 4', val15(px=5) != 26, f'P의 x좌표가 5이면 {val15(px=5)}')
# 원문: f(1)=f(2)=0, f′(0)=−7, P(3,f(3)) → 45/4
ok(val15(r1=1, r2=2, d0=-7, px=3) == R(45, 4), '15번 원문 정답 45/4(⑤)')

# =====================================================================
# 16번 (I61): f=(x+3)(x−8)(x−a) (a>8), g=x²∫₀ˣf−∫₀ˣt²f, 극댓값을 갖지 않도록 하는 a의 최댓값
# =====================================================================
ok(r"(a&gt;8)" in IT[16]['body'] and r"f(x)=(x+3)(x-8)(x-a)" in IT[16]['body'] and r"g(x)=x^2\int_0^x f(t)\,dt-\int_0^x t^2f(t)\,dt" in IT[16]['body'] and r"극댓값을 갖지 않도록 하는 \(a\)의 최댓값은?" in IT[16]['body'], '16번 본문 식')
f16 = (x + 3) * (x - 8) * (x - a)
h16 = integrate(f16.subs(x, t), (t, 0, x))
g16 = x**2 * h16 - integrate((t**2 * f16.subs(x, t)), (t, 0, x))
ok(expand(diff(g16, x) - 2 * x * h16) == 0, "16번 g′(x)=2x∫₀ˣf(t)dt")
ok(expand(h16.subs(x, a) + a**2 * (a - 18) * (a + 8) / 12) == 0, '16번 ∫₀ᵃf=−a²(a−18)(a+8)/12')
def extrema(gp, av):
    """도함수 다항식 gp(x, a)에서 a=av일 때 (극대 개수, 극소 개수): 정확한 실근 분리(유리수 구간) 사이 표본점의 부호 변화로 직접 셈"""
    pp = Poly(gp.subs(a, av), x, domain='QQ')
    iv = sorted(pp.intervals())                                 # [((lo, hi), 중복도)] — 서로 겹치지 않는 유리수 구간
    if not iv: return (0, 0)
    sgn = lambda u: int(sp.sign(pp.eval(u)))
    pts = [iv[0][0][0] - 1] + [(iv[i][0][1] + iv[i + 1][0][0]) / 2 for i in range(len(iv) - 1)] + [iv[-1][0][1] + 1]
    sg = [sgn(u) for u in pts]
    mx = sum(1 for i in range(len(iv)) if sg[i] > 0 and sg[i + 1] < 0)
    mn = sum(1 for i in range(len(iv)) if sg[i] < 0 and sg[i + 1] > 0)
    return (mx, mn)
gp16 = expand(2 * x * h16)
GA16 = [R(i, 4) for i in range(33, 121)]                      # 8<a≤30, 간격 1/4
res16 = {av: extrema(gp16, av) for av in GA16}
ok(all((res16[av][0] == 0) == (av <= 18) for av in GA16), '16번 전수(a 격자 1/4, 8<a≤30): 극댓값 없음 ⇔ a≤18')
ok(all(res16[av] == ((0, 1) if av <= 18 else (1, 2)) for av in GA16), '16번 a≤18이면 극솟값 하나뿐, a>18이면 극댓값 하나·극솟값 둘(원문의 극값 하나 조건과 같은 조건)')
ok(extrema(gp16, R(18)) == (0, 1) and extrema(gp16, R(1801, 100)) == (1, 2), '16번 경계 a=18은 가능(등호 포함), 바로 위는 불가')
chk(16, R(18), 1)
i16 = integrate(f16, (x, -3, a))
ok(expand(i16 + (a + 3)**3 * (a - 19) / 12) == 0, '16번 오답 경로: ∫_{−3}^a f=−(a+3)³(a−19)/12≥0 → a≤19')
wrong_in(16, 17, '등호를 빼고 정수'); wrong_in(16, 19, '아래끝을 −3으로(넓이 비교)')
ok(extrema(gp16, R(19)) == (1, 2), '16번 a=19이면 극댓값을 가짐(19는 오답)')
# 조건 빼 보기
gpA = expand(diff(x**2 * h16, x))                                # 둘째 항이 없음
okA = [av for av in GA16 if extrema(gpA, av)[0] == 0]
ablation(16, 'g의 둘째 항', (max(okA) if okA else None) != 18, f'g′=2xh+x²f가 되어 극댓값이 없는 a의 격자 최댓값이 {max(okA) if okA else "없음"}(18이 아님)')
gpB = expand(diff(x * h16 - integrate((t**2 * f16.subs(x, t)), (t, 0, x)), x))   # 첫 항의 x²이 x
okB = [av for av in GA16 if extrema(gpB, av)[0] == 0]
ablation(16, '첫 항의 x²', (max(okB) if okB else None) != 18, f'극댓값이 없는 a의 격자 최댓값이 {max(okB) if okB else "없음"}(18이 아님)')
f16c = (x + 1) * (x - 8) * (x - a); hc = integrate(f16c, (x, 0, a))
ablation(16, 'f의 근 −3', 18 not in solve(hc, a), f'근이 −1이면 ∫₀ᵃf={factor(hc)}, 경계가 18이 아님')
# 단서 (a>8): 원문 (a>1)과 같은 구실(근의 순서 고정). 없어도 최댓값은 18 — 기록만 한다
GA16b = [R(i, 4) for i in range(-40, 33)]
okb = [av for av in GA16b if extrema(gp16, av)[0] == 0]
print(f'INFO 16 단서 (a>8): 없으면 a≤8에서도 극댓값이 없는 a가 격자에 {len(okb)}개' + (f'({min(okb)}~{max(okb)})' if okb else '') + ' 있으나 최댓값 18은 그대로 — 원문 단서 (a>1)과 같은 구실')
# 원문: (x+1)(x−1)(x−a), a>1 → √6
fo16 = (x + 1) * (x - 1) * (x - a); ok(expand(integrate(fo16, (x, 0, a)) - a**2 * (6 - a**2) / 12) == 0, '16번 원문 ∫₀ᵃf=a²(6−a²)/12 → 정답 √6(④)')

print('ALL OK')
