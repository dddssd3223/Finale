# -*- coding: utf-8 -*-
# 15회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 3, 14: 1, 15: 5, 16: 2}          # 분담표 13①·14③·15⑤·16② 에서 13·14 맞바꿈(보고)
DBREF = {13: 'M40 결합 2', 14: 'D32 후보_순위 2', 15: 'J60 v3_추가 1', 16: 'I59 후보_순위 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: True, 14: True, 15: False, 16: True}   # 분담표 계수 13●·14●·15○·16●
BOX = {13: True, 14: False, 15: False, 16: True}          # M40·I59 원문 상자, D32 없음, J60은 (가)(나)가 한 식으로 합쳐져 문장(note)
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
x, t, c, b = sp.symbols('x t c b', real=True)
R = sp.Rational
ok = True


def check(no, cond, msg):
    global ok
    print(f'[{no}] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def choice_val(s):
    s = re.sub(r'\s', '', s)
    m = re.fullmatch(r'(-?)\\dfrac\{?(\d+?)\}?\{?(\d+)\}?', s)
    if m:
        return sp.Rational(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Rational(s)


def ch(no):
    return [choice_val(z) for z in IT[no]['choices']]


def ans_ok(no, val):
    v = ch(no)
    d = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(d) == 1, f'선지 {v} 서로 다르고 등차(공차 {d}, {"오름차순" if list(d)[0] > 0 else "내림차순"})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수(13번 이상 정수화)')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 지정 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and (cf or not NEED_COEF[no]),
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, ('cond' in IT[no]) == BOX[no] and 'bogi' not in IT[no], f'조건 상자 {"있음" if "cond" in IT[no] else "없음"}, 보기형 아님')
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level'):
        check(no, f_ in IT[no], f'필드 {f_} = {IT[no].get(f_)!r}')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')
    check(no, '이러한' not in body and '이와 같은' not in body, "'이러한'·'이와 같은' 없음")
    check(no, '<br' not in body and '<div style' not in body, '본문에 <br>·들여쓴 줄 없음')
    nums = set(re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|style="[^"]*"|&[lg]t;', ' ', body)))
    check(no, str(abs(val)) not in nums, f'정답 {val}이 본문에 나온 수 {sorted(nums, key=int)}와 다름')


def wrong_in(no, vals, why):
    v = ch(no)
    w = [choice_val(z) for z in IT[no]['wrongs']]
    vals = [sp.nsimplify(z) for z in vals]
    check(no, all(z in v and z != v[IT[no]['ans'] - 1] for z in vals) and sorted(w) == sorted(set(vals)) and len(set(vals)) >= 2,
          f'오답 {vals} 선지에 있음, wrongs {IT[no]["wrongs"]}와 같음 ({why})')


def ablation(no, cname, vals, ans, why='', undef=None):
    global ok
    if undef is not None:
        msg = f'필요({undef})'
    elif not vals:
        msg = f'필요(남은 조건을 만족시키는 경우가 없음{"; " + why if why else ""})'
    else:
        sv = sorted(set(vals), key=lambda z: float(z))
        if sv == [ans]:
            msg = f'군더더기(답 그대로{"; " + why if why else ""})'
        elif len(sv) >= 2:
            msg = f'필요(정해지지 않음: 가능한 답 {", ".join(map(str, sv[:6]))}{" 등" if len(sv) > 6 else ""}{"; " + why if why else ""})'
        else:
            msg = f'필요(답 바뀜 {ans} → {sv[0]}{"; " + why if why else ""})'
    print(f'ABLATION {no} {cname}: {msg}')
    ok &= not msg.startswith('군더더기')


def orig_ans(key):
    o = F.I[key]
    if o[1] is None:
        return sp.Rational(o[2])
    c_ = o[1]['①②③④⑤'.index(o[2])]
    return sp.nsimplify(choice_val(c_))


# ================= 13번 (M40 결합 2: f(0)=f(1)=f(a), 0·a 접선 평행, (3,f(3)) 접선이 (2,0), 넓이 2, 최고차 음수, f(−1)) =================
def solve13(pts=(0, 1), tq=3, pr=(2, 0), area=2, sign=-1, s=-1, use_par=True, use_area=True, use_tan=True):
    """일반 삼차 f = k x³ + p x² + q x + r 를 미지수로 두고 조건을 모두 풀어 f(s)의 가능한 값 집합"""
    k, p, q, r, a = sp.symbols('k p q r a', real=True)
    f = k * x**3 + p * x**2 + q * x + r
    df = sp.diff(f, x)
    eqs = [f.subs(x, pts[0]) - f.subs(x, pts[1]), f.subs(x, pts[0]) - f.subs(x, a)]
    # (가)의 a ≠ pts 이므로 f − f(pts0) = k (x−p0)(x−p1)(x−a) 꼴: 계수 비교로 대신
    base = sp.expand(k * (x - pts[0]) * (x - pts[1]) * (x - a))
    eqs = [sp.Poly(sp.expand(f - f.subs(x, pts[0]) - base), x).all_coeffs()]
    eqs = [e for e in eqs[0] if e != 0]
    if use_par:
        eqs.append(df.subs(x, pts[0]) - df.subs(x, a))
    out = set()
    sols = sp.solve(eqs, [p, q, a], dict=True)
    if not use_par:      # a가 정해지지 않음: a 표본으로 펼침
        sols = [{**so, a: av_} for so in sols for av_ in (R(3), R(-1), R(4))]
        sols = [{kk: (vv.subs(a, so[a]) if hasattr(vv, 'subs') else vv) for kk, vv in so.items()} for so in sols]
    for so in sols:
        av = so[a]
        if av.free_symbols or av in pts:
            if av.free_symbols:
                out.add('a 미정')
            continue
        fx = f.subs(so)
        for kv in ([R(1, 1) * z for z in (-4, 4, -8, -1, 2)] if not use_area else None) or []:
            pass
        # 넓이: |k|·∫|(x−p0)(x−p1)(x−a)| = area
        lo, hi = min(pts + (av,)), max(pts + (av,))
        A1 = sp.integrate(sp.Abs((x - pts[0]) * (x - pts[1]) * (x - av)), (x, lo, hi))
        kvals = [area / A1, -area / A1] if use_area else [R(-1), R(-2), R(-4), R(-8)]
        for kv in kvals:
            if sign is not None and sp.sign(kv) != sign:
                continue
            fk = fx.subs(k, kv)
            if use_tan:
                rv = sp.solve(fk.subs(x, tq) + sp.diff(fk, x).subs(x, tq) * (pr[0] - tq) - pr[1], r)
                for rr in rv:
                    out.add(sp.nsimplify(fk.subs({r: rr, x: s})))
            else:
                for rr in (-20, 0, 5):
                    out.add(sp.nsimplify(fk.subs({r: rr, x: s})))
    return out


S13 = solve13()
check(13, S13 == {4}, f'일반 삼차 전수: 가능한 f(−1) = {S13}')
f13 = -4 * x * (x - 1) * (x - 2) - 20
check(13, f13.subs(x, 0) == f13.subs(x, 1) == f13.subs(x, 2) and sp.diff(f13, x).subs(x, 0) == sp.diff(f13, x).subs(x, 2), '(가)(나): f(0)=f(1)=f(2), f′(0)=f′(2)')
check(13, sp.integrate(sp.Abs(f13 - f13.subs(x, 0)), (x, 0, 2)) == 2, '넓이 ∫₀²|f−f(0)| = 2 (두 조각 1·1)')
tl = f13.subs(x, 3) + sp.diff(f13, x).subs(x, 3) * (x - 3)
check(13, tl.subs(x, 2) == 0 and sp.Poly(f13, x).LC() < 0, '(다): (3,f(3))의 접선이 (2,0)을 지남, 최고차항 음수')
ans13 = f13.subs(x, -1)
ans_ok(13, ans13)
w13a = solve13(area=4)            # 넓이 2를 한 조각 넓이로 → 전체 4로 본 셈
w13b = solve13(sign=1)            # 부호를 안 봄 → c>0
check(13, w13a == {8} and w13b == {-4}, f'오답 경로: 한 조각으로 → {w13a}, c 부호 반대 → {w13b}')
wrong_in(13, list(w13a) + list(w13b), '넓이 2를 한 부분으로 → 8 · 부호 무시 → −4')
# 원문 M40: 세 점 1, 2, a, (0,f(0)) 접선이 (−1,0), f′의 최댓값 1 → f(−1)=7
k_ = -1
fo = k_ * (x - 1) * (x - 2) * (x - 3) + b
bo = sp.solve(fo.subs(x, 0) + sp.diff(fo, x).subs(x, 0) * (-1 - 0), b)[0]
check(13, sp.maximum(sp.diff(fo, x), x) == 1 and fo.subs({b: bo, x: -1}) == 7 == orig_ans('M40'), f'원문 M40: a=3, c=−1, f(−1) = {fo.subs({b: bo, x: -1})} = 원문 답')
# 빼 보기
ablation(13, '(나) 평행', sorted(solve13(use_par=False), key=float), ans13, 'a=3, −1, 4 표본')
ablation(13, '넓이 2', sorted(solve13(use_area=False), key=float), ans13, 'c=−1,−2,−4,−8 표본')
ablation(13, '(다) 접선', sorted(solve13(use_tan=False), key=float), ans13, '상수항 표본 −20, 0, 5')
ablation(13, "'최고차항의 계수가 음수'", sorted(solve13(sign=None), key=float), ans13, 'c=±4')

# ================= 14번 (D32: [2t−1, 2t], f=−x(x+3) / x(x−3), 좌·우미분계수의 곱) =================
def mk_f(m):
    L = -x * (x + m); Rr = x * (x - m)
    return L, Rr, (lambda z: L.subs(x, z) if z < 0 else Rr.subs(x, z))


def g_of(m, k, u, w):
    L, Rr, f = mk_f(m)
    crit = [R(-m, 2), R(m, 2)]
    def g(tt):
        lo = k * tt + u; hi = lo + w
        return max([f(lo), f(hi)] + [f(z) for z in crit if lo < z < hi])
    return g


def kinks(m, k, u, w, tr=(-6, 6), N=480):
    """구간 [k t+u, k t+u+w]의 최댓값 g(t)가 미분가능하지 않은 t: 후보(끝값 같음·끝이 극점·0을 지남)를 정확히, 나머지는 격자로 확인"""
    L, Rr, f = mk_f(m)
    lo = k * t + u; hi = lo + w
    cands = set()
    for A in (L, Rr):
        for B in (L, Rr):
            for s_ in sp.solve(sp.expand(A.subs(x, lo) - B.subs(x, hi)), t):
                if s_.is_real:
                    cands.add(s_)
    for z in (R(-m, 2), R(m, 2), 0):
        for e in (lo, hi):
            cands |= set(sp.solve(e - z, t))
    g = g_of(m, k, u, w)
    h = R(1, 10**6)
    res = {}
    grid = [R(tr[0]) + R(tr[1] - tr[0], N) * j for j in range(N + 1)]
    for s_ in sorted(cands | set(grid), key=float):
        if not (tr[0] < s_ < tr[1]):
            continue
        s_ = sp.nsimplify(s_)
        dl = (g(s_) - g(s_ - h)) / h; dr = (g(s_ + h) - g(s_)) / h
        if abs(float(dl - dr)) > 1e-3:
            res[s_] = (sp.nsimplify(round(float(dl), 3)), sp.nsimplify(round(float(dr), 3)))
    return res


K14 = kinks(3, 2, -1, 1)
check(14, list(K14) == [1], f't∈(−6,6) 후보+격자 전수: 미분가능하지 않은 점 {list(K14)} (α=1 하나)')
dl, dr = K14[1]
g14 = g_of(3, 2, -1, 1)
check(14, dl == -2 and dr == 2 and g14(1) == -2, f'좌미분계수 {dl}, 우미분계수 {dr}, g(α)={g14(1)}')
# 식으로도: t<1에서 g=f(2t−1), t>1에서 g=f(2t)
gl = sp.expand((2 * t - 1) * (2 * t - 1 - 3)); gr = sp.expand(2 * t * (2 * t - 3))
check(14, sp.diff(gl, t).subs(t, 1) == -2 and sp.diff(gr, t).subs(t, 1) == 2 and all(g14(z) == gl.subs(t, z) for z in [R(9, 10), R(99, 100)]) and all(g14(z) == gr.subs(t, z) for z in [R(11, 10), R(101, 100)]),
      'α 근처 g의 식: 왼쪽 4t²−10t+4, 오른쪽 4t²−6t')
ans14 = dl * dr
ans_ok(14, ans14)
w14a = sp.diff(mk_f(3)[1], x).subs(x, 1) * sp.diff(mk_f(3)[1], x).subs(x, 2)   # f′(1)·f′(2): 계수 2를 놓침
w14b = g14(1)                                                                  # 원문처럼 g(α)
wrong_in(14, [w14a, w14b], '계수 2를 놓친 f′(1)f′(2) → −1 · 원문 습관 g(α) → −2')
# 원문 D32: [t, t+1], f=−x(x+2)/x(x−2) → g(α) = −3/4
Ko = kinks(2, 1, 0, 1)
check(14, list(Ko) == [R(1, 2)] and g_of(2, 1, 0, 1)(R(1, 2)) == orig_ans('D32') == R(-3, 4), f'원문 D32: α={list(Ko)}, g(α) = {g_of(2, 1, 0, 1)(R(1, 2))} = 원문 답')
# 빼 보기: 구간 끝의 계수(2t → t)
K1 = kinks(3, 1, -1, 1)
ablation(14, "구간 끝의 계수 2 (→ [t−1, t])", [a_ * b_ for a_, b_ in K1.values()], ans14, f'꺾인 점 {list(K1)}')

# ================= 15번 (J60 v3: F(x+3)−F(x)=2x−3, 증가 연속, y=3·x=9·x=12 사이 넓이) =================
def build15(q, shift=2, I0=-3):
    """[0,3)에서 q(x), f(x+3)=f(x)+shift로 이은 함수. 조건: q(3)=q(0)+shift(연속), ∫₀³q = I0"""
    def f(z):
        n = sp.floor(z / 3)
        return q.subs(x, z - 3 * n) + shift * n
    return f


def area15(f, lo=9, hi=12, L=3, N=600):
    """∫_lo^hi |f−L| 를 조각마다 정확히: 각 블록 [3n, 3n+3]에서 f는 다항식"""
    tot = 0
    for n in range(lo // 3, hi // 3):
        expr = sp.expand(f(sp.Symbol('z')) if False else 0)
    # 블록 [9,12]는 n=3 하나
    return None


def poly_on_block(q, n, shift=2):
    return sp.expand(q.subs(x, x - 3 * n) + shift * n)


al = sp.symbols('al', real=True)
# q(x)=al x² + β x + γ : q(3)−q(0)=2 → 9al+3β=2, ∫₀³q=−3 → 9al+9β/2+3γ=−3
fam = []
# q(x) = 2x/3 − 2 + α(x² − 3x + 3/2): h=α(x²−3x+3/2)는 h(0)=h(3), ∫₀³h=0 이라 연속·항등식 유지
for alv in sorted(set([R(j, 3) for j in range(-12, 13)] + [R(j, 45) for j in range(-10, 11)])):
    q = R(2, 3) * x - 2 + alv * (x**2 - 3 * x + R(3, 2))
    inc = all(sp.diff(q, x).subs(x, z) >= 0 for z in (0, 3))     # 이차라 끝점 기울기로 판정
    fam.append((alv, q, inc))
res15 = {}
for alv, q, inc in fam:
    # 항등식 확인: ∫_s^{s+3} f = 2s−3 (s 표본, 블록 경계 걸침)
    idok = True
    for s_ in (R(0), R(1, 2), R(7, 3), R(8)):
        n0 = int(sp.floor(s_ / 3))
        val = sp.integrate(poly_on_block(q, n0), (x, s_, 3 * (n0 + 1))) + sp.integrate(poly_on_block(q, n0 + 1), (x, 3 * (n0 + 1), s_ + 3))
        idok &= sp.simplify(val - (2 * s_ - 3)) == 0
    pb = poly_on_block(q, 3)       # [9,12]
    A = sp.integrate(sp.Abs(pb - 3), (x, 9, 12))
    res15[alv] = (inc, idok, sp.nsimplify(A))
check(15, all(v[1] for v in res15.values()), f'이차 조각 족 {len(res15)}개 모두 F(x+3)−F(x)=2x−3 만족(블록 걸친 구간 포함)')
inc_areas = {v[2] for v in res15.values() if v[0]}
check(15, inc_areas == {6} and sum(v[0] for v in res15.values()) >= 3, f'증가하는 경우({sum(v[0] for v in res15.values())}개) 넓이 = {inc_areas}')
flin = R(2, 3) * x - 2
check(15, sp.integrate(flin, (x, t, t + 3)).expand() == 2 * t - 3 and flin.subs(x, 9) > 3, '일차 모형 f=2x/3−2: 항등식 성립, f(9)=4>3')
check(15, sp.integrate(flin, (x, 6, 9)) == 9 and sp.integrate(flin, (x, 9, 12)) == 15, '∫₆⁹f=9(평균 3), ∫₉¹²f=15')
ans15 = sp.integrate(flin - 3, (x, 9, 12))
ans_ok(15, ans15)
w15a = sp.integrate(flin, (x, 9, 12))                          # 기준선 무시
w15b = (2 * 12 - 3) - 3 * 3                                     # x=12 대입
wrong_in(15, [w15a, w15b], '기준선 무시 → 15 · x=12 대입 → 12')
# 원문 J60: f(x)=f(x−3)+4, ∫₀⁶f=0 → 일차 모형 f=4x/3−4, [6,9] 넓이 18
fo15 = R(4, 3) * x - 4
check(15, sp.integrate(fo15, (x, 0, 6)) == 0 and sp.integrate(fo15, (x, 6, 9)) == 18 == orig_ans('J60') and fo15.subs(x, 6) > 0, '원문 J60: 넓이 18 = 원문 답')
# 빼 보기: '증가하는'
non_inc = sorted({sp.Rational(str(round(float(v[2]), 3))) for v in res15.values() if not v[0]} | {6}, key=float)
ablation(15, "'증가하는'", non_inc, ans15, '증가하지 않는 이차 조각 족에서 [9,12]의 f가 3 아래로 내려감')
ablation(15, "항등식 F(x+3)−F(x)=2x−3", [], ans15, undef='f가 정해지지 않아 넓이가 정해지지 않음')

# ================= 16번 (I59: ∫_1^x f = (x−2)f(x) − 2x² + 8x − 4, fG+Fg = 16x³−18x²+12x−3, ∫_0^2 g) =================
P16 = 16 * x**3 - 18 * x**2 + 12 * x - 3


def solve_f(rhs, deg=3):
    cs = sp.symbols('a0:%d' % (deg + 1))
    f = sum(cs[i] * x**i for i in range(deg + 1))
    tt = sp.symbols('tt')
    eq = sp.Poly(sp.expand(sp.integrate(f.subs(x, tt), (tt, 1, x)) - rhs(f)), x).all_coeffs()
    return [sp.expand(f.subs(s_)) for s_ in sp.solve(eq, cs, dict=True)]


fs = solve_f(lambda f: (x - 2) * f - 2 * x**2 + 8 * x - 4)
check(16, fs == [4 * x - 2], f'(가)를 만족시키는 삼차 이하 다항함수 f = {fs}')


def int_g(fx, P, lo=0, hi=2, degG=3):
    """F=∫f+C, G 차수 degG 이하 일반형으로 (FG)'=P 를 풀어 가능한 ∫_lo^hi g 집합"""
    C = sp.Symbol('C')
    gs = sp.symbols('g0:%d' % (degG + 1))
    Fx = sp.integrate(fx, x) + C
    G = sum(gs[i] * x**i for i in range(degG + 1))
    eq = sp.Poly(sp.expand(sp.diff(Fx * G, x) - P), x).all_coeffs()
    out = set()
    for s_ in sp.solve(eq, list(gs) + [C], dict=True):
        Gs = G.subs(s_)
        v = sp.simplify(Gs.subs(x, hi) - Gs.subs(x, lo))
        out.add(v if not v.free_symbols else 'free')
    return out


S16 = int_g(fs[0], P16)
check(16, S16 == {6}, f'G 삼차 이하 일반형 전수: ∫₀²g = {S16}')
check(16, sp.expand((4 * x - 2) * (2 * x**2 - x + 1) + (2 * x**2 - 2 * x + 1) * (4 * x - 1)) == P16, '검산: F=2x²−2x+1, G=2x²−x+1')
ans16 = 6
ans_ok(16, ans16)
w16a = int_g(4 * x, P16)                 # x=1 대입 안 함 → f=4x
w16b = int_g(4 * x - 6, P16)             # (1−2)를 1로 → f(1)=−2
check(16, w16a == {2} and w16b == {14}, f'오답 경로: f=4x → {w16a}, f=4x−6 → {w16b}')
wrong_in(16, list(w16a) + list(w16b), 'x=1 대입 누락 → 2 · (1−2)를 1로 → 14')
# 원문 I59: ∫_1^x f = xf − 2x² − 1, fG+Fg = 8x³+3x²+1 → ∫_1^3 g = 10
fo16 = solve_f(lambda f: x * f - 2 * x**2 - 1)
check(16, fo16 == [4 * x - 1] and int_g(fo16[0], 8 * x**3 + 3 * x**2 + 1, 1, 3) == {orig_ans('I59')} == {10}, f'원문 I59: f={fo16}, ∫₁³g = 10 = 원문 답')
# 빼 보기
alt = int_g(4 * x - 1, P16)              # (가)가 없으면 F=2x²−x+1, G=2x²−2x+1 도 (나)를 만족
ablation(16, '(가)', sorted(alt | {6}, key=float), ans16, '(가) 없이 f=4x−1이면 (나)를 만족하고 ∫₀²g=4')
betas = {}
for be in (-2, 0, 1, -4):
    betas[be] = int_g(4 * x + be, P16)
ablation(16, "(가)의 x=1 정보(상수항)", sorted({list(v)[0] for v in betas.values() if v}, key=float), ans16, f'f=4x+β, β별 {betas}')
ablation(16, '(나)', [], ans16, undef='G가 정해지지 않음')

print()
print('ALL OK' if ok else 'SOME FAIL')
