# -*- coding: utf-8 -*-
# p3.py (18회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, Poly, sqrt

x, t = symbols('x t', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 3, 11: 3, 12: 2}
DBREF = {9: 'D70 예상밖 1', 10: '자체 (J64 적중 단서 ②: 위로 볼록 이차 + 수평선 y=c, y축·x=a 고정, A+C=B일 때 c)',
         11: 'D10 후보_순위 2', 12: 'I47 조작_보강 1'}
KEYS = {9: 'D70', 10: 'J64', 11: 'D10', 12: 'I47'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{(\d+)\}\{(\d+)\}', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작 있음')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')
    ok('<br' not in txt and '<div style' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄 없음')
    ok(('fig_' in txt) == (n_ == 10), f'{n_}번 그림은 10번에만')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    ok(it['body'].rstrip().endswith('?'), f'{n_}번 질문이 본문 끝(상자 앞)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[9]['cond']] == [''] and [c[0] for c in IT[11]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (10, 12)), '9번 라벨 없는 상자(원문), 11번 (가)(나)(원문), 10·12번 상자 없음')
ok(sum(1 for n_ in IT if IT[n_]['effect'] == '어려워짐') == 0, '9–12번 어려워짐 0개')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [1, 3, 3, 2], '9–12번 정답 ①③③② (분담표와 같음)')
ok(os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')), '10번 그림 parts/fig_10.svg·회차 폴더 fig_10.svg 있음')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    txt = IT[n_]['body'] + ''.join(c for _, c in IT[n_].get('cond', [])) + IT[n_].get('after', '')
    txt = re.sub(r'<div class="fig">.*?</div>', ' ', txt)
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>', ' ', txt))
    body_nums = {Rational(s_) for s_ in re.findall(r'-?\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외)와 다름')
    return v

# =====================================================================
# 9번 (D70): f=x²(2x−3a) (a 정수), 닫힌구간 [k, k+2]에서 평균변화율 곱 음수인 세 점 존재, 정수 k의 최댓값 4 → f(1)
# =====================================================================
a = symbols('a', real=True)
f9 = lambda av: x**2 * (2 * x - 3 * av)
ok(expand(diff(f9(a), x) - 6 * x * (x - a)) == 0, "9번 f'(x)=6x(x−a): 극점 후보 0, a")

def cond9(av, k, closed=True):
    """[k, k+2]에서 평균변화율 곱이 음수인 세 점이 존재 ⇔ f가 그 닫힌구간에서 단조가 아님.
    정확 판정: 닫힌구간 안 f'의 부호 변화(열린구간 안의 홀수 중복 근)가 있는가"""
    fp = Poly(expand(diff(f9(av), x)), x)
    for fac, m in sp.factor_list(fp.as_expr())[1]:
        if Poly(fac, x).degree() >= 1 and m % 2 == 1:
            for r in sp.real_roots(Poly(fac, x)):
                if k < r < k + 2: return True
    return False

def brute9(av, k):
    """직접 확인: 닫힌구간 [k,k+2]의 격자 세 점에서 곱이 음수인 조합이 있는가"""
    F = sp.lambdify(x, f9(av))
    pts = [k + Rational(i, 8) * 2 for i in range(9)]
    vals = [F(p) for p in pts]
    for i in range(9):
        for j in range(9):
            for l in range(9):
                if len({i, j, l}) == 3:
                    s1 = (vals[i] - vals[j]) / (pts[i] - pts[j]); s2 = (vals[j] - vals[l]) / (pts[j] - pts[l])
                    if s1 * s2 < 0: return True
    return False

# 정확 판정과 격자 판정 비교(작은 a, k 범위)
agree = all(cond9(av, k) == brute9(av, k) for av in range(-4, 6) for k in range(-6, 8))
ok(agree, '9번 정확 판정(열린구간 안 부호 변화) = 격자 세 점 직접 판정 (a −4..5, k −6..7)')
ok(not cond9(4, 2) and not cond9(4, 4) and cond9(4, 3) and not cond9(5, 5) and not cond9(5, 3), '9번 끝점에 놓인 극점(a=4의 k=2·4, a=5의 k=3·5)은 조건 불만족')

def kset(av, closed=True):
    return [k for k in range(-60, 60) if cond9(av, k)]
ok(kset(0) == [], '9번 a=0이면 f=2x³ 증가 → k 없음')
res9 = {}
for av in range(-30, 31):
    ks = kset(av)
    if ks: res9[av] = max(ks)
sol9 = [av for av, m in res9.items() if m == 4]
ok(sol9 == [5] and kset(5) == [-1, 4], f'9번 정수 a −30..30 전수: k 최댓값 4인 a = {sol9}, k 집합 {kset(5)}')
ok(all(res9[av] == -1 for av in res9 if av < 0), '9번 a<0이면 k 최댓값 −1')
ans9 = f9(5).subs(x, 1)
ok(ans9 == -13, f'9번 f(1)={ans9}')
chk(9, ans9)
# 오답: 끝점 극점을 포함해 세면 극점 c마다 k=c−2, c−1, c → 최댓값 a
def kset_wrong(av):
    roots = [0, av] if av != 0 else []
    return sorted({c + d for c in roots for d in (-2, -1, 0)})
ok([av for av in range(-30, 31) if kset_wrong(av) and max(kset_wrong(av)) == 4] == [4] and f9(4).subs(x, 1) == -10, '9번 오답 −10: 끝점 극점까지 세면 a=4, f(1)=−10')
# 빼 보기
ok(len({m for m in res9.values()}) > 3, '9번 최댓값 4가 없으면 a마다 최댓값이 달라 a가 정해지지 않음')
print('ABLATION 9 정수 k의 최댓값 4: 필요(없으면 a가 정해지지 않음)')
def kset_real(av):
    return [k for k in range(-20, 20) if cond9(av, k)]
reals = [Rational(9, 2), Rational(43, 10), 5]
ok(all(max(kset_real(av)) == 4 for av in reals) and len({f9(av).subs(x, 1) for av in reals}) == 3, '9번 "정수 a"가 없으면 a=9/2, 43/10, 5 등도 최댓값 4 → f(1) 여럿')
print('ABLATION 9 정수 a: 필요(없으면 a∈(4,5]로 정해지지 않음)')
# 닫힌구간 대신 열린구간 (k, k+2)여도 이 수치에서는 같다(끝점 극점은 어차피 단조) — 함정은 닫힌구간 표기에서 생김
ok(kset(5) == [-1, 4], '9번 닫힌구간 [k,k+2]: 끝점 극점 제외가 일함(위 a=4 오답과 대비)')
print('ABLATION 9 닫힌구간: 필요(끝점에 극점이 오는 k를 버리는 판단이 답을 가름, 세면 a=4)')
# 원문 D70: 380
def orig_set(av):
    out = []
    for k in range(-30, 30):
        for r in (0, Rational(4 * av, 3)):
            if k < r < k + Rational(3, 2): out.append(k); break
    return out
osol = [av for av in range(-10, 11) if av != 0 and orig_set(av) and sp.prod(orig_set(av)) == -12]
ok(osol == [-2] and diff(x**3 - 2 * (-2) * x**2, x).subs(x, 10) == 380, '9번 원문 D70 정답 380 (a=−2)')

# =====================================================================
# 10번 (J64 적중 단서 ②): f=−3x²+7x+1, y=c, y축·x=2, A+C=B → c
# =====================================================================
c = symbols('c', real=True)
f10 = -3 * x**2 + 7 * x + 1
def areas10(cv):
    r = sorted(solve(sp.Eq(f10, cv), x), key=lambda q: float(q))
    if len(r) != 2 or not all(0 < float(q) < 2 for q in r): return None
    r1, r2 = r
    A = integrate(cv - f10, (x, 0, r1)); B = integrate(f10 - cv, (x, r1, r2)); C = integrate(cv - f10, (x, r2, 2))
    return sp.nsimplify(sp.simplify(A)), sp.nsimplify(sp.simplify(B)), sp.nsimplify(sp.simplify(C))
# 영역 셋이 생기는 c의 범위: f(0)=1, f(2)=3, 꼭짓점 61/12 → 3<c<61/12
vx = Rational(7, 6)
ok(f10.subs(x, 0) == 1 and f10.subs(x, 2) == 3 and f10.subs(x, vx) == Rational(61, 12), '10번 f(0)=1, f(2)=3, 꼭짓점 (7/6, 61/12): 위로 볼록, 꼭짓점이 [0,2] 가운데와 어긋남')
ok(areas10(4) is not None, '10번 c=4: 교점 (7±√13)/6 둘 다 (0,2) 안 → 영역 A, B, C')
A4, B4, C4 = areas10(4)
ok(sp.simplify(A4 + C4 - B4) == 0 and A4 > 0 and B4 > 0 and C4 > 0, f'10번 c=4: A+C=B (A={sp.N(A4,5)}, B={sp.N(B4,5)}, C={sp.N(C4,5)})')
# 유일성: 일반 c에서 A+C−B = ∫₀²(c−f) = 2c−8 (구성이 맞는 c 전체)
ok(expand(integrate(c - f10, (x, 0, 2)) - (2 * c - 8)) == 0, '10번 A+C−B=∫₀²(c−f)dx=2c−8 → c=4 하나')
grid = [3 + Rational(i, 50) for i in range(1, 104)]
hits = [cv for cv in grid if areas10(cv) is not None and sp.simplify(sum(areas10(cv)[::2]) - areas10(cv)[1]) == 0]
ok(hits == [4], f'10번 c 격자(3.02..5.06, 0.02 간격) 전수: A+C=B인 c = {hits}')
ans10 = Rational(4)
chk(10, ans10)
ok((f10.subs(x, 0) + f10.subs(x, 2)) / 2 == 2 and f10.subs(x, 1) == 5, '10번 오답 2(양 끝값 평균), 5(가운데 함숫값 f(1))')
# 예시 PDF 2번(f=−x²+6x, x=6, c=6)과 다름
ok(f10 != -x**2 + 6 * x and ans10 != 6, '10번 예시 PDF 2번(−x²+6x, x=6, c=6)과 함수·끝·답이 다름')
# 빼 보기
ok(len({sp.simplify(sum(areas10(cv)[::2]) - areas10(cv)[1]) for cv in (Rational(7, 2), 4, Rational(9, 2))}) == 3, '10번 넓이 등식이 없으면 c가 정해지지 않음')
print('ABLATION 10 (A의 넓이)+(C의 넓이)=(B의 넓이): 필요(없으면 c가 정해지지 않음)')
ok(areas10(Rational(5, 2)) is None and areas10(Rational(11, 2)) is None, '10번 "0<x<2에서 두 점" 문장: c≤3이면 C가, c≥61/12이면 B가 생기지 않음(영역 셋의 전제)')
print('ABLATION 10 0<x<2에서 서로 다른 두 점: 필요(영역 A·B·C가 생기는 전제, 그림과 함께 원문 k>2 자리)')
# 원문 J64: 8/3
k = symbols('k', positive=True)
fo = 3 * x**2 - 7 * x + 2 - (x / 3 - Rational(2, 3))
ks = [kv for kv in solve(integrate(fo, (x, 0, k)), k) if kv > 2]
ok(ks == [Rational(8, 3)], '10번 원문 J64 정답 8/3')

# =====================================================================
# 11번 (D10): f=−x³+ax²+bx, (가) (−t,0) 증가 (나) (0,∞) 감소, f(−1)+f(1)의 최댓값 −12 → t
# =====================================================================
b = symbols('b', real=True)
f11 = -x**3 + a * x**2 + b * x
ok(expand(f11.subs(x, -1) + f11.subs(x, 1) - 2 * a) == 0, '11번 f(−1)+f(1)=2a (b·홀수차 상쇄)')
def feasible(av, bv, tv):
    """(가)(나) 정확 판정. f'=−3x²+2ax+b는 위로 볼록한 이차함수(항등적으로 0이 아님)이므로
    (가) ⇔ 닫힌구간 [−t,0]의 양 끝에서 f'≥0, (나) ⇔ [0,∞)에서 f'의 최댓값 ≤0 (꼭짓점 a/3이 양수면 꼭짓점 값, 아니면 f'(0))"""
    fp = lambda q: -3 * q**2 + 2 * av * q + bv
    L = fp(-tv) >= 0 and fp(0) >= 0
    R = (fp(Rational(av, 1) / 3) <= 0) if av > 0 else (fp(0) <= 0)
    return L and R
def feasible_sample(av, bv, tv):
    """격자 직접 판정(검산용): (−t,0)·(0,40)의 점에서 f' 부호"""
    fp = lambda q: -3 * q**2 + 2 * av * q + bv
    eps = [Rational(1, 10**k_) for k_ in range(2, 9)]
    left = [-tv + tv * Rational(i, 60) for i in range(1, 60)] + [-e_ for e_ in eps] + [-tv + e_ for e_ in eps]
    right = [Rational(i, 10) for i in range(1, 400)] + eps
    return all(fp(q) >= 0 for q in left) and all(fp(q) <= 0 for q in right)
ok(all(feasible(av, bv, tv) == feasible_sample(av, bv, tv) for av in range(-14, 4) for bv in range(-3, 4) for tv in (1, 2, 4)), '11번 정확 판정 = 격자 직접 판정 (a −14..3, b −3..3, t 1·2·4)')
# t=4에서 (a, b) 격자 전수: 가능한 (a,b)는 b=0, a≤−6
T = 4
feas = [(av, bv) for av in [Rational(i, 2) for i in range(-24, 9)] for bv in [Rational(j, 2) for j in range(-6, 7)] if feasible(av, bv, T)]
ok(all(bv == 0 and av <= -6 for av, bv in feas) and (Rational(-6), 0) in feas and (Rational(-12), 0) in feas, f'11번 t=4 격자 전수: 조건 ⇔ b=0, a≤−6 ({len(feas)}개)')
ok(max(2 * av for av, bv in feas) == -12, '11번 t=4에서 f(−1)+f(1)=2a의 최댓값 −12')
# 일반 t: 최댓값 −3t (t 여러 값 격자)
for tv in (1, 2, 3, 5, 6):
    fs = [av for av in [Rational(i, 2) for i in range(-30, 9)] if feasible(av, 0, tv)]
    ok(max(fs) == Rational(-3 * tv, 2) and not any(feasible(av, Rational(1, 2), tv) or feasible(av, Rational(-1, 2), tv) for av in fs[:3]), f'11번 t={tv}: a의 최댓값 −3t/2, b≠0 불가')
ans11 = solve(sp.Eq(-3 * t, -12), t)[0]
ok(ans11 == 4, f'11번 −3t=−12 → t={ans11}')
chk(11, ans11)
ok(solve(sp.Eq(-6 * t, -12), t)[0] == 2 and solve(sp.Eq(-2 * t, -12), t)[0] == 6, '11번 오답 2(다른 근 a/3 → 2a≤−6t), 6(다른 근 a → 2a≤−2t)')
# 빼 보기
onlyA = lambda av, bv, tv: (-3 * tv**2 - 2 * av * tv + bv) >= 0 and bv >= 0
ok(all(onlyA(av, 8 * av + 48 + 1, 4) for av in (0, 10, 100, 1000)), '11번 (나)를 빼면 (가)만으로 a=0, 10, 100, 1000(b=8a+49)도 가능 → 2a의 최댓값이 없음')
print('ABLATION 11 (나): 필요(없으면 b=0이 강제되지 않아 최댓값이 없음)')
ok(all(max(av for av in [Rational(i, 2) for i in range(-30, 9)] if feasible(av, 0, tv)) != max(av for av in [Rational(i, 2) for i in range(-30, 9)] if feasible(av, 0, tv + 1)) for tv in (1, 2, 3)), '11번 최댓값 조건이 없으면 t마다 최댓값이 달라 t가 정해지지 않음')
print('ABLATION 11 최댓값 −12: 필요(없으면 t가 정해지지 않음)')
onlyB = lambda av, bv: (bv <= 0) and ((av / 3)**2 * 3 + bv <= 0 if av > 0 else True)
ok(all(onlyB(av, -av**2) for av in (1, 10, 100)), '11번 (가)를 빼면 (나)만으로 a=1, 10, 100(b=−a²)도 가능 → t가 식에 없고 최댓값도 없음')
print('ABLATION 11 (가): 필요(없으면 t가 식에 들어오지 않고 2a의 최댓값도 없음)')
# 원문 D10: −10
ok(max(8 + 4 * av for av in [Rational(i, 2) for i in range(-30, 9)] if feasible(av, 0, 3)) == -10, '11번 원문 D10 정답 −10')

# =====================================================================
# 12번 (I47 조작_보강 1): g=f+∫₀ˣf, g(x)=g(2−x), g 최고차 1 사차, f(0)=0 → g(3)
# =====================================================================
u = symbols('u', real=True)
def G12(F):
    return expand(F + integrate(F.subs(x, u), (u, 0, x)))
cs = symbols('c0:6')
fo_ = 4 * x**3 - 12 * x**2
ok(expand(fo_ + integrate((x - u) * diff(fo_, x).subs(x, u), (u, 0, x)) - G12(fo_)) == 0, '12번 f(0)=0이면 원문 f+∫₀ˣ(x−t)f′dt = f+∫₀ˣf (등식 꼴 정리)')
sols12 = []
for n in range(0, 6):     # f의 차수 전수
    F = sum(cs[i] * x**i for i in range(n + 1))
    g = G12(F)
    gs = expand(g.subs(x, u + 1))
    P = Poly(g, x)
    eqs = [expand(gs.coeff(u, j)) for j in range(1, n + 2, 2)]           # x=1 대칭: u 홀수차 0
    eqs += [P.coeff_monomial(x**j) for j in range(5, n + 2)] + [P.coeff_monomial(x**4) - 1, F.subs(x, 0)]
    for s_ in solve(eqs, cs[:n + 1], dict=True):
        Fs = expand(F.subs(s_))
        if Fs.free_symbols - {x}: continue
        if Poly(Fs, x).degree() == n: sols12.append(Fs)
ok(len(sols12) == 1 and expand(sols12[0] - (4 * x**3 - 24 * x**2 + 28 * x)) == 0, f'12번 f 차수 0..5 전수: f = {sols12}')
g12 = G12(sols12[0])
ok(expand(g12 - (x**4 - 4 * x**3 - 10 * x**2 + 28 * x)) == 0 and expand(g12 - g12.subs(x, 2 - x)) == 0, '12번 g=x⁴−4x³−10x²+28x, g(x)=g(2−x), 최고차 1')
ok(expand(g12.subs(x, u + 1) - (u**4 - 16 * u**2 + 15)) == 0, '12번 g(u+1)=u⁴−16u²+15')
ans12 = g12.subs(x, 3)
ok(ans12 == -33, f'12번 g(3)={ans12}')
chk(12, ans12, dset=(2,))
ok((x**4 - 12 * x**2).subs(x, 3) == -27 and expand(G12(4 * x**3 - 12 * x**2) - (x**4 - 12 * x**2)) == 0, '12번 오답 −27: y축 대칭 습관(홀수차 0) → g=x⁴−12x², g(3)=−27')
# 빼 보기
F2 = 4 * x**3 + cs[2] * x**2 + cs[1] * x
ok(len({G12(F2.subs({cs[2]: p_, cs[1]: q_})).subs(x, 3) for p_, q_ in ((-24, 28), (-12, 0), (0, 0))}) == 3, '12번 g(x)=g(2−x)가 없으면 p, q가 정해지지 않음')
print('ABLATION 12 g(x)=g(2−x): 필요(없으면 f의 이차·일차항이 정해지지 않음)')
fam = []
for dv in (0, 1, 2):
    F = 4 * x**3 + cs[2] * x**2 + cs[1] * x + dv
    g = G12(F); gs = expand(g.subs(x, u + 1))
    s_ = solve([gs.coeff(u, 3), gs.coeff(u, 1)], [cs[2], cs[1]], dict=True)[0]
    fam.append(G12(F.subs(s_)).subs(x, 3))
ok(len(set(fam)) == 3, f'12번 f(0)=0이 없으면 f(0)=d마다 g(3)이 다름 {fam}')
print('ABLATION 12 f(0)=0: 필요(없으면 상수항이 정해지지 않음)')
F3 = 8 * x**3 + cs[2] * x**2 + cs[1] * x
g3 = G12(F3); s3 = solve([expand(g3.subs(x, u + 1)).coeff(u, 3), expand(g3.subs(x, u + 1)).coeff(u, 1)], [cs[2], cs[1]], dict=True)
ok(s3 and G12(F3.subs(s3[0])).subs(x, 3) != -33, '12번 최고차항 1 조건이 없으면(예: g 최고차 2) 값이 달라짐')
print('ABLATION 12 최고차항의 계수가 1인 사차함수: 필요(없으면 f의 최고차항이 정해지지 않음)')
# 원문 I47: −19
fo = 4 * x**3 - 12 * x**2
go = expand(fo + integrate(((x - u) * diff(fo, x).subs(x, u)), (u, 0, x)))
ok(expand(go - go.subs(x, -x)) == 0 and fo.subs(x, 1) + go.subs(x, 1) == -19, '12번 원문 I47 정답 −19')
# 같은 장치 확인: 6번(p2) F=(x−1)f+P 미분 소거, 16번(p4) x²∫f−∫t²f 와 달리 12번 본문에 x·f, x·∫ 곱 항 없음
ok('xf(x)' not in IT[12]['body'] and '(x-t)' not in IT[12]['body'] and 'x^2\\int' not in IT[12]['body'], '12번 본문에 곱의 미분으로 항이 상쇄되는 꼴 없음(6·16번과 장치 다름)')

print(f'{len(OK)} checks')
print('ALL OK')
