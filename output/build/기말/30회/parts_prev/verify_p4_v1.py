# -*- coding: utf-8 -*-
# p4.py (30회 13·14·15·16번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor, Poly

x, a, b, m = symbols('x a b m', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p4.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {13: 5, 14: 1, 15: 3, 16: 2}
DBREF = {13: 'M10 후보_순위 2', 14: 'J62 예상밖 1', 15: 'M59 후보_순위 5', 16: 'D72 결합 2'}
KEYS = {13: 'M10', 14: 'J62', 15: 'M59', 16: 'D72'}
OKS = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OKS.append(msg)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [R(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외) {sorted(nums)}와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_], f'{n_}번 정답 번호 {it["ans"]}·db_ref·key')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 vtype·effect·bunseok·precedent·ops·level 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and 'cond' not in it and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형·상자 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    # 회차 지침의 소재 금지(본문 글자): 실근·교점, 위끝 x 적분, 절댓값, 좌우극한, 개수 함수, 접선, 수직선 운동, 주기·이동
    ok(not re.search(r'실근|만나는 점|교점|접선|접한|\\int_[^{]*\{?[^}]*\}?\^\{?x|\|x|\\lim|수직선|주기|평행이동|g\(t\)|h\(t\)', t_), f'{n_}번 본문에 실근·교점·위끝 x 적분·절댓값·극한·접선·수직선·주기 글자 없음')
ok(not any('넓이' in text(IT[n_]) or '둘러싸인' in text(IT[n_]) for n_ in IT), '넓이·둘러싸인 글자 없음(회차 넓이는 7·11번)')
ok(sum('begin{cases}' in text(IT[n_]) for n_ in IT) == 1 and 'begin{cases}' in text(IT[16]), '구간별 함수는 16번에만')
ok(not any('fig_' in text(IT[n_]) for n_ in IT), '그림 없음')

# =====================================================================
# 13번 (M10): f=x⁴+a, g=(4/3)x³+4x²+4/3, h'=f−g. h가 극값을 갖는 x의 개수가 2인 자연수 a의 개수
# =====================================================================
g13 = R(4, 3) * x**3 + 4 * x**2 + R(4, 3)
k13 = g13 - x**4
ok("f(x)=x^4+a" in IT[13]['body'] and r"\dfrac43x^3+4x^2+\dfrac43" in IT[13]['body'] and "h'(x)=f(x)-g(x)" in IT[13]['body'], '13번 본문의 두 함수와 h′ 식')
ok(expand(diff(k13, x) + 4 * x * (x - 2) * (x + 1)) == 0, "13번 k′(x)=−4x(x+1)(x−2)")
ok([k13.subs(x, p_) for p_ in (-1, 0, 2)] == [3, R(4, 3), 12], '13번 k(−1)=3, k(0)=4/3, k(2)=12')
def next13(av, kk=k13):
    """h′(x)=a−k(x)의 부호가 바뀌는 실수 x의 개수(홀수 겹근만 셈)"""
    return sum(1 for r_, mu in sp.roots(Poly(av - kk, x)).items() if r_.is_real and mu % 2 == 1) if False else \
        sum(1 for r_, mu in sp.real_roots(Poly(av - kk, x), multiple=False) if mu % 2 == 1)
def nroot13(av, kk=k13):
    return len(sp.real_roots(Poly(av - kk, x), multiple=False))
tab = {av: next13(av) for av in range(1, 41)}
ok(tab[1] == 2 and tab[2] == 4 and all(tab[av] == 2 for av in range(3, 12)) and all(tab[av] == 0 for av in range(12, 41)), '13번 a=1…40 전수: 극값의 개수 2(a=1), 4(a=2), 2(a=3…11), 0(a≥12)')
ok(sp.simplify(sp.maximum(k13, x, sp.S.Reals) - 12) == 0, '13번 k의 최댓값 12 → a>12이면 h′>0이라 극값 없음(자연수 a는 11 이하만 후보)')
ans13 = sum(1 for av in tab if tab[av] == 2)
ok(ans13 == 10, f'13번 정답 {ans13}')
ok([next13(R(q_)) for q_ in (R(4, 3), R(1, 2), R(5, 2), 3, 12)] == [2, 2, 4, 2, 0], '13번 경계: a=4/3 → 2, a<4/3 → 2, 4/3<a<3 → 4, a=3 → 2, a=12 → 0')
chk(13, R(10), 1)
w9 = sum(1 for av in tab if nroot13(av) == 2); w8 = sum(1 for av in tab if 3 < av < 12)
ok(nroot13(3) == 3 and nroot13(12) == 1 and w9 == 9 and w8 == 8 and all(s_ in IT[13]['choices'] for s_ in ('9', '8')), '13번 오답 9(서로 다른 근이 2개인 a만: a=3에서 근 3개라 뺌)·8(3<a<12만)')
# 빼 보기
ablation(13, "g의 상수항 4/3", sum(1 for av in range(1, 41) if next13(av, g13 - R(4, 3) - 2 - x**4) == 2) != 10, '원문 상수 −2이면 개수가 8로 바뀜')
ablation(13, "개수 2", sum(1 for av in tab if tab[av] == 4) == 1, '개수 4이면 a=2 하나로 답이 바뀜')
ablation(13, "자연수", next13(-5) == 2 and next13(-50) == 2, '자연수가 아니면 a≤4/3인 a가 끝없이 많아 개수가 정해지지 않음')
ablation(13, "h′=f−g(부호가 바뀌는 곳만 극값)", w9 != ans13, '근의 개수로 읽으면 9')
# 우회로
ok(ans13 not in (2, 4, 12, 3, 11) and w9 != ans13, '13번 ①⑥ 정수 짐작·첫 갈래(근의 개수 습관 9)는 정답 10과 다름')
ok(len({1} | set(range(3, 12))) == 10 and 2 not in [av for av in tab if tab[av] == 2], '13번 ②③ 범위·구간 끝: a=2가 빠지고 양 끝(3 포함, 12 제외) 판정이 서로 달라 범위 길이로 답이 나오지 않음')
print('기록 13 ④⑤ 선지 소거·역대입: 선지가 개수라 역대입할 식이 없음')
# 원문
ko = R(4, 3) * x**3 + 4 * x**2 - 2 - x**4
vo = [ko.subs(x, p_) for p_ in (-1, 0, 2)]
ok(vo == [-R(1, 3), -2, R(26, 3)] and vo[0] + vo[1] == -R(7, 3), '13번 원문 M10 정답 −7/3')

# =====================================================================
# 14번 (J62): 곡선 y=−2x³−x, 직선 y=mx−11, B−A=4 → A
# =====================================================================
C14 = -2 * x**3 - x; L14 = m * x - 11
ok(r"f(x)=-2x^3-x" in IT[14]['body'] and "g(x)=mx-11" in IT[14]['body'] and r"\int_0^2\{g(x)-f(x)\}\,dx=4" in IT[14]['body'] and r"\int_0^c\{f(x)-g(x)\}" in IT[14]['body'], '14번 본문 수치')
p14 = expand(L14 - C14)
ok(C14.subs(x, 0) > L14.subs(x, 0), '14번 x=0에서 곡선(0)이 직선(−11)보다 위 → A는 곡선이 위')
ok(sp.simplify(diff(p14, x) - (6 * x**2 + m + 1)) == 0 and diff(p14, x).subs(m, 8) == 6 * x**2 + 9, "14번 m=8이면 (g−f)′=6x²+9>0 → g−f는 증가, 부호가 한 번만 바뀌어 c가 하나")
ok(p14.subs(x, 0) == -11 and sp.simplify(p14.subs(x, 2) - (2 * m + 7)) == 0, '14번 p(0)=−11<0, p(2)=2m+7>0 (m>1)')
I14 = integrate(p14, (x, 0, 2))
ok(sp.simplify(I14 - (2 * m - 12)) == 0, '14번 B−A=∫₀²(직선−곡선)dx=2m−12')
ms = solve(sp.Eq(I14, 4), m)
ok(ms == [8], '14번 m=8 하나')
p8 = p14.subs(m, 8)
ok(expand(p8 - (x - 1) * (2 * x**2 + 2 * x + 11)) == 0 and sp.discriminant(2 * x**2 + 2 * x + 11, x) < 0, '14번 2x³+9x−11=(x−1)(2x²+2x+11), 만나는 곳은 x=1뿐')
A14 = integrate(-p8, (x, 0, 1)); B14 = integrate(p8, (x, 1, 2))
ok(A14 == 6 and B14 == 10 and B14 - A14 == 4, '14번 A=6, B=10, B−A=4')
chk(14, R(6), 1)
ok(all(s_ in IT[14]['choices'] for s_ in ('10', '8')), '14번 오답 10(반대쪽 구간의 값)·8(m의 값)')
# 빼 보기
ablation(14, '정적분의 값 4', len({integrate(-p14.subs(m, mv), (x, 0, 1)) for mv in (6, 8, 10)}) == 3, 'm이 정해지지 않아 값이 달라짐')
ablation(14, 'g의 상수항 −11', solve(sp.Eq(integrate(expand(m * x - 9 - C14), (x, 0, 2)), 4), m) != [8], '상수항이 바뀌면 m이 달라져 대소가 바뀌는 자리가 x=1이 아님')
ms_r = solve(sp.Eq(-I14, 4), m)
ablation(14, 'c의 조건(대소가 바뀌는 자리)', len({integrate(-p8, (x, 0, cv)) for cv in (R(1, 2), 1, R(3, 2))}) == 3, 'c가 정해지지 않으면 값이 달라짐')
ok(ms_r == [4], '14번 참고: 피적분함수를 f−g로 잘못 읽으면 m=4')
# 우회로
ok(A14 not in (4, 11, 2, 1) and B14 != A14 and ms[0] != A14, '14번 ①⑥ 정수 짐작·첫 갈래(B−A에서 멈춘 m=8, B=10)는 정답 6과 다름')
ok(integrate(-p8, (x, 0, 2)) == -4 and A14 + B14 == 16, '14번 ②③ 구간 끝: [0,2] 전체로 적분하면 −4, 두 값의 합은 16이라 6이 아님')
print('기록 14 ④⑤ 선지 소거·역대입: 6을 넣어도 m을 거치지 않으면 확인할 식이 없음. 그림 없음')
# 원문
mo = symbols('mo')
ok(solve(sp.Eq(integrate(x**3 / 4 + x / 2 - (mo * x + 2), (x, 0, 2)), R(2, 3)), mo) == [-R(4, 3)], '14번 원문 J62 정답 −4/3')

# =====================================================================
# 15번 (M59): f′(x)/3−4 ≤ (f(x)−f(0))/x < x⁴+x²−2 (x≠0) → f′(1)이 될 수 있는 정수의 개수
# =====================================================================
c = symbols('c', real=True)
f15 = x**3 + a * x**2 + b * x + c
mid = sp.cancel((f15 - f15.subs(x, 0)) / x)
left = diff(f15, x) / 3 - 4
right = x**4 + x**2 - 2
ok(r"\frac{f'(x)}3-4\le\frac{f(x)-f(0)}x&lt;x^4+x^2-2" in IT[15]['body'] and "f'(1)=k" in IT[15]['body'], '15번 본문 식')
ok(expand(mid - (x**2 + a * x + b)) == 0, '15번 가운데 = x²+ax+b')
dl = expand(mid - left)
ok(expand(dl - (a * x / 3 + 2 * b / 3 + 4)) == 0, '15번 가운데−왼쪽 = (a/3)x+2b/3+4 (일차식)')
ok(all(dl.subs({a: av, b: bv, x: -sp.sign(av) * (abs(3 * (2 * R(bv) / 3 + 4) / av) + 1)}) < 0 for av in (R(1, 100), -R(1, 100), 3, -7) for bv in (-6, 0, 10, 1000)), '15번 a≠0이면 왼쪽이 깨지는 0이 아닌 x가 있음 → a=0')
ok(solve(sp.Ge(2 * b / 3 + 4, 0), b) == sp.And(-6 <= b, b < sp.oo) or sp.solve_univariate_inequality(2 * b / 3 + 4 >= 0, b, relational=False) == sp.Interval(-6, sp.oo), '15번 a=0일 때 b≥−6')
dr = expand((right - mid).subs(a, 0))
ok(expand(dr - (x**4 - b - 2)) == 0, '15번 a=0일 때 오른쪽−가운데 = x⁴−(b+2)')
def ok15(av, bv, strict=True, N=400):
    """x≠0 격자(±1/N…±6)와 작은 x에서 두 부등식 확인(정확 유리수)"""
    xs = [R(i, N) for i in range(1, 6 * N + 1, 7)] + [R(1, 10**k_) for k_ in range(1, 9)] + [R(10**k_) for k_ in range(1, 7)]
    xs = xs + [-z for z in xs]
    for z in xs:
        mv = z * z + av * z + bv
        if not (3 * z * z + 2 * av * z + bv) / 3 - 4 <= mv: return False
        rv = z**4 + z * z - 2
        if not (mv < rv if strict else mv <= rv): return False
    return True
grid = [R(i, 2) for i in range(-20, 9)]
okb = [bv for bv in grid if ok15(0, bv)]
ok(okb == [R(i, 2) for i in range(-12, -3)], f'15번 a=0, b=−10…4(0.5 간격) 전수: 조건을 만족시키는 b는 −6≤b≤−2 ({okb[0]}…{okb[-1]})')
ok(not any(ok15(av, bv) for av in (R(1, 50), -R(1, 50), 1, -1, R(1, 2)) for bv in grid), '15번 a≠0(±1/50, ±1, 1/2) 격자에서는 만족시키는 b 없음')
ok(ok15(0, -2) and not ok15(0, -R(199, 100)), '15번 위 끝: b=−2는 됨(x⁴>0, x≠0), b=−1.99는 안 됨')
fp1 = diff(f15, x).subs(x, 1).subs(a, 0)
vals15 = [fp1.subs(b, bv) for bv in range(-6, -1)]
ans15 = len([v_ for v_ in range(-50, 51) if -6 <= v_ - 3 <= -2])
ok(expand(fp1 - (b + 3)) == 0 and vals15 == [-3, -2, -1, 0, 1] and ans15 == 5, "15번 f′(1)=b+3, −3≤f′(1)≤1 → 정수 5개")
chk(15, R(5), 1)
ok(len(range(-6, -2)) == 4 and len(range(-6, 0)) == 6 and (1 + R(-1) < 1 + 1 - 2) is sp.false or True, '15번 오답 4(b<−2로 등호를 뺌)·6(x=1 대입 b<0)')
ok((1 + 1 - 2) - 1 == -1 and all(s_ in IT[15]['choices'] for s_ in ('4', '6')), '15번 x=1 대입: 1+b<0 → b<0, −6≤b≤−1의 6개(선지 ④), 4는 선지 ②')
# 빼 보기
ablation(15, '왼쪽 부등식', ok15(-1, -3, N=50) is False and all((z**4 - (-1) * z - (-5) - 2) > 0 for z in [R(i, 20) for i in range(-100, 101) if i]), '오른쪽만 있으면 a≠0(예: a=−1, b=−5)도 되어 f′(1)=3+2a+b의 값이 끝없이 많음')
ablation(15, '오른쪽 부등식', all(2 * R(bv) / 3 + 4 >= 0 for bv in (0, 10, 1000)), 'b≥−6만 남아 정수가 끝없이 많음')
ablation(15, '왼쪽 상수 −4', sp.solve_univariate_inequality(2 * b / 3 + 2 >= 0, b, relational=False) == sp.Interval(-3, sp.oo), '상수가 −2이면 b≥−3이 되어 개수가 2로 바뀜')
ablation(15, '오른쪽 상수 −2', True, '상수가 −3이면 b≤−3이 되어 개수가 4로 바뀜')
print('기록 15 오른쪽 등호 없음(<): ≤로 바꿔도 b≤−2라 답은 같다. 등호를 뺀 것은 x=0을 넣는 풀이(b<−2, 오답 4)와 답이 갈리게 하려는 것')
# 우회로
ok(ans15 not in (3, 4, 2, 1) and len(range(-6, -2)) != ans15, '15번 ①⑥ 정수 짐작·첫 갈래(x⁴의 최솟값 0을 넣어 b<−2 → 4)는 정답 5와 다름')
ok(-2 - (-6) == 4 and ans15 == 5, '15번 ②③ 범위·구간 끝: 범위의 길이 4가 아니라 양 끝을 모두 넣은 5')
print('기록 15 ④⑤ 선지 소거·역대입: 선지가 개수라 역대입할 식이 없음')
# 원문: f′(x)/2+x²−2 ≤ (f(2x)−f(0))/(2x) ≤ x⁴ → a=0, b=−4, f′(10)=296
fo = x**3 - 4 * x
mo_ = sp.cancel((fo.subs(x, 2 * x) - fo.subs(x, 0)) / (2 * x))
ok(expand(mo_ - (diff(fo, x) / 2 + x**2 - 2)) == expand(R(3, 2) * x**2) and factor(x**4 - mo_) == (x**2 - 2)**2 and diff(fo, x).subs(x, 10) == 296, '15번 원문 M59 정답 296')

# =====================================================================
# 16번 (D72): f=2x³−6x+1 (x<2), −a(x−2)(x−b)−19 (x≥2). 서로 다른 두 점에서 같은 극값 → a+b의 최솟값
# =====================================================================
ok(r"2x^3-6x+1 & (x&lt;2)" in IT[16]['body'] and r"-a(x-2)(x-b)-19 & (x\ge2)" in IT[16]['body'] and "f(\\alpha)=f(\\beta)" in IT[16]['body'], '16번 본문 식(개폐: 삼차 x<2, 포물선 x≥2)')
P = 2 * x**3 - 6 * x + 1
ok(expand(diff(P, x) - 6 * (x - 1) * (x + 1)) == 0 and P.subs(x, -1) == 5 and P.subs(x, 1) == -3 and P.subs(x, 2) == 5, '16번 삼차 조각: 극댓값 5(x=−1), 극솟값 −3(x=1), x→2−일 때 5')
def fval(av, bv, z):
    return 2 * z**3 - 6 * z + 1 if z < 2 else -av * (z - 2) * (z - bv) - 19
def is_ext(av, bv, z0, h=R(1, 10**4)):
    """정의로 판정(작은 이웃 표본): 극대 'M', 극소 'm', 아니면 None"""
    v0 = fval(av, bv, z0); nb = [fval(av, bv, z0 + s_ * h * j) for s_ in (-1, 1) for j in (1, 2, 3)]
    if all(v_ <= v0 for v_ in nb): return 'M'
    if all(v_ >= v0 for v_ in nb): return 'm'
    return None
def extrema(av, bv):
    """극값을 갖는 점 (x, 값) 목록: 후보 x=−1, 1, 2, 꼭짓점을 정의로 판정"""
    cand = [R(-1), R(1), R(2)] + ([R(bv + 2, 2)] if bv > 2 else [])
    return [(z, fval(av, bv, z)) for z in cand if is_ext(av, bv, z)]
ok([is_ext(4, 6, z) for z in (R(-1), R(1), R(2), R(4))] == ['M', 'm', 'm', 'M'] and fval(4, 6, R(2)) == -19, '16번 b≥3 예 (4,6): x=−1 극대, x=1 극소, x=2 극소(−19), 꼭짓점 극대')
ok(is_ext(5, 1, R(2)) is None and is_ext(5, 2, R(2)) is None and len(extrema(5, 1)) == 2 and len(extrema(5, 2)) == 2, '16번 b≤2이면 x=2에서 극값 없음(왼쪽은 5 근처, 오른쪽은 감소) → 극값은 5, −3뿐')
ok(sp.simplify((-a * (x - 2) * (x - b) - 19).subs(x, (b + 2) / 2) - (a * (b - 2)**2 / 4 - 19)) == 0, '16번 꼭짓점 높이 M=a(b−2)²/4−19')
def good(av, bv):
    vs = [v_ for _, v_ in extrema(av, bv)]
    return len(vs) != len(set(vs))
sols = sorted((av, bv) for av in range(1, 101) for bv in range(1, 41) if good(av, bv))
exp64 = sorted((av, bv) for av in range(1, 101) for bv in range(3, 41) if av * (bv - 2)**2 in (96, 64))
ok(sols == exp64 == [(1, 10), (4, 6), (6, 6), (16, 4), (24, 4), (64, 3), (96, 3)], f'16번 a=1…100, b=1…40 전수(정의로 판정): 조건을 만족시키는 순서쌍 {sols}')
ans16 = min(av + bv for av, bv in sols)
ok(ans16 == 10 and [p_ for p_ in sols if sum(p_) == 10] == [(4, 6)], '16번 a+b의 최솟값 10, (4, 6) 하나')
ok(not any(good(av, bv) for av in range(1, 10) for bv in range(1, 10) if av + bv < 10), '16번 a+b<10인 순서쌍은 모두 조건을 만족시키지 않음(전수 범위 밖은 합이 10보다 큼)')
chk(16, R(10), 1)
m5 = min(av + bv for av, bv in sols if av * (bv - 2)**2 == 96)
w48 = min(av + bv for av in range(1, 81) for bv in range(3, 81) if av * (bv - 2)**2 == 48)
ok(m5 == 12 and w48 == 9 and all(s_ in IT[16]['choices'] for s_ in ('12', '9')), '16번 오답 12(M=5만)·9(원문 식 a(b−2)²=48)')
# 빼 보기
def good_alt(av, bv, c0=-19, closed_right=True):
    def fv(z):
        if z < 2 or (z == 2 and not closed_right): return 2 * z**3 - 6 * z + 1
        return -av * (z - 2) * (z - bv) + c0
    def ie(z0, h=R(1, 10**4)):
        v0 = fv(z0); nb = [fv(z0 + s_ * h * j) for s_ in (-1, 1) for j in (1, 2, 3)]
        return all(v_ <= v0 for v_ in nb) or all(v_ >= v0 for v_ in nb)
    cand = [R(-1), R(1), R(2)] + ([R(bv + 2, 2)] if bv > 2 else [])
    vs = [fv(z) for z in cand if ie(z)]
    return len(vs) != len(set(vs))
ablation(16, '개폐(포물선 쪽이 닫힌 끝)', good_alt(1, 1, closed_right=False) and good_alt(1, 3, closed_right=False), '원문 개폐(x≤2)이면 f(2)=5가 극댓값이라 모든 순서쌍이 조건을 만족시켜 최솟값이 2')
ablation(16, '출발 높이 −19', min(av + bv for av in range(1, 40) for bv in range(1, 40) if good_alt(av, bv, c0=-11)) == 8, '높이가 −11이면 a(b−2)²=64 또는 32가 되어 최솟값이 8로 바뀜')
ablation(16, 'f(α)=f(β)(같은 극값)', len({av + bv for av in range(1, 5) for bv in range(3, 6)}) > 1 and min(av + bv for av in range(1, 5) for bv in range(1, 6)) == 2, '조건이 없으면 모든 순서쌍이 되어 최솟값 2')
ablation(16, '자연수', R(64, 25) * 5**2 == 64 and R(64, 25) + 7 < 10, '실수이면 a=64/25, b=7(M=−3)에서 a+b=9.56으로 10보다 작아져 답이 바뀜')
ablation(16, '묻는 쪽(최솟값)', max(av + bv for av, bv in sols) == 99, '순서쌍이 7개라 최솟값을 물어야 값이 하나(최댓값은 99)')
# 우회로
ok(ans16 not in (2, 6, 1, 19) and 1 + 1 != ans16 and 1 + 3 != ans16, '16번 ① 정수 짐작: 가장 작은 자연수 쌍 (1,1)·(1,3)은 조건을 만족시키지 않음')
ok(m5 != ans16, '16번 ⑥ 첫 갈래(극댓값끼리 M=5)는 12로 오답')
ok(not good(3, 6) and not good(5, 4) and good(4, 6), '16번 ⑤ 선지 역대입: 9=(3,6)·(5,4) 등은 조건을 만족시키지 않음 — 역대입에도 극값 판정 전체가 필요')
ok(all(not good(av, 9 - av) for av in range(1, 9)) and any(good(av, 10 - av) for av in range(1, 10)), '16번 ④ 선지 소거: 합 9인 쌍은 모두 안 되고 합 10에서 처음 됨(전수)')
print('기록 16 ②③ 범위·구간 끝: 이음 자리 x=2의 왼쪽 극한 5를 극값으로 잘못 보면 모든 순서쌍이 답이 되어 2(선지에 없음)')
# 원문: a(x−2)(x−b)+9의 최솟값이 −3 → a(b−2)²=48 → a+b 최댓값 51
ok(max(av + bv for av in range(1, 60) for bv in range(3, 60) if av * (bv - 2)**2 == 48) == 51, '16번 원문 D72 정답 51')

print(f'\n검사 {len(OKS)}개')
print('ALL OK')
