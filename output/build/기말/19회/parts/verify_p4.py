# -*- coding: utf-8 -*-
# 19회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 5, 15: 4, 16: 2}          # 분담표 13②·14⑤·15④·16② 그대로
DBREF = {13: 'D69 예상밖 1', 14: 'D24 후보_순위 3', 15: 'D62 후보_순위 4', 16: 'M64 예상밖 1'}   # 16: 분담표 v3_추가 1에서 바꿈(보고)
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: True, 14: True, 15: False, 16: False}   # 16은 원문 평 7이라 계수 조작 없음(보고)
BOX = {13: False, 14: False, 15: False, 16: True}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
x, t, a, c, s = sp.symbols('x t a c s', real=True)
R = sp.Rational
ok = True


def check(no, cond, msg):
    global ok
    print(f'[{no}] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def choice_val(z):
    z = re.sub(r'\s', '', z)
    mm = re.fullmatch(r'(-?)\\dfrac\{?(\d+?)\}?\{?(\d+)\}?', z)
    if mm:
        return sp.Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return sp.Rational(z)


def ch(no):
    return [choice_val(z) for z in IT[no]['choices']]


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1, f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 지정 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and (cf or not NEED_COEF[no]),
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, ('cond' in IT[no]) == BOX[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], f'조건 상자 {"있음" if "cond" in IT[no] else "없음"}, 보기형 아님')
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')
    check(no, '이러한' not in body and '이와 같은' not in body and '오직' not in body, "'이러한'·'이와 같은'·'오직' 없음")
    check(no, '<br' not in body and '<div style' not in body and 'class="fig"' not in body, '본문에 <br>·들여쓴 줄·그림 없음')
    nums = set(re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|style="[^"]*"|&[lg]t;', ' ', body)))
    check(no, str(abs(val)) not in nums, f'정답 {val}이 본문에 나온 수 {sorted(nums, key=int)}와 다름')


def wrong_in(no, vals, why):
    v = ch(no)
    wv = [choice_val(z) for z in IT[no]['wrongs']]
    vals = [sp.nsimplify(z) for z in vals]
    check(no, all(z in v and z != v[IT[no]['ans'] - 1] for z in vals) and sorted(wv) == sorted(set(vals)) and len(set(vals)) >= 2,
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
    return o[1]['①②③④⑤'.index(o[2])]


# ================= 13번 (D69 예상밖 1: g = x (|x|>1), x² (|x|≤1), h = g(x+)·g((x+k)+), 최솟값 −9, h(−1)) =================
def gr(y, fin=lambda u: u**2):
    """g의 우극한 g(y+): −1 ≤ y < 1이면 f(y), 그 밖은 y"""
    return fin(y) if -1 <= y < 1 else y


def gr_expr(piece_in):
    return (lambda u: u**2) if piece_in else (lambda u: u)


def hmin13(kv, fin=lambda u: u**2):
    """h(x)=g(x+)g((x+k)+)의 하한과 그 값이 실제로 얻어지는지. 조각마다 정확 계산(우연속이라 왼끝은 얻어짐)"""
    bps = sorted(set([sp.Integer(-1), sp.Integer(1), -1 - kv, 1 - kv]))
    ivs = [(None, bps[0])] + [(bps[i], bps[i + 1]) for i in range(len(bps) - 1)] + [(bps[-1], None)]
    best = None   # (값, 얻어짐)
    for lo, hi in ivs:
        if lo is not None and hi is not None and lo == hi:
            continue
        mid = (lo - 1 if hi is None and lo is None else (hi - 1 if lo is None else (lo + 1 if hi is None else (lo + hi) / 2)))
        A_ = -1 <= mid < 1
        B_ = -1 <= mid + kv < 1
        expr = (fin(x) if A_ else x) * (fin(x + kv) if B_ else x + kv)
        cands = []
        if lo is not None:
            cands.append((expr.subs(x, lo), True))
        if hi is not None:
            cands.append((sp.limit(expr, x, hi, '-'), False))
        for r_ in sp.solve(sp.diff(expr, x), x):
            if r_.is_real and (lo is None or r_ > lo) and (hi is None or r_ < hi):
                cands.append((expr.subs(x, r_), True))
        # 무한 구간에서 −∞로 가는지
        if lo is None and sp.limit(expr, x, -sp.oo) == -sp.oo or hi is None and sp.limit(expr, x, sp.oo) == -sp.oo:
            return (-sp.oo, False)
        for v_, att in cands:
            v_ = sp.nsimplify(v_)
            if best is None or v_ < best[0] or (v_ == best[0] and att):
                best = (v_, att or (best is not None and v_ == best[0] and best[1]))
    return best


ks = [R(i, 4) for i in range(1, 81)]            # k ∈ (0, 20]
sol13 = [kv for kv in ks if hmin13(kv) == (-9, True)]
check(13, sol13 == [6], f'k 격자 전수(0<k≤20, 간격 1/4): 최솟값 −9(얻어짐)인 k = {sol13}')
check(13, hmin13(6) == (-9, True) and hmin13(8)[0] == -16, 'k=6 최솟값 −9(창 x=−3), k=8 최솟값 −16(창이 더 낮음)')
check(13, all(hmin13(kv)[0] >= -3 for kv in ks if kv <= 2), '0<k≤2이면 최솟값 ≥ −3')
ans13 = gr(sp.Integer(-1)) * gr(sp.Integer(-1) + 6)
check(13, ans13 == 5, f'h(−1) = f(−1)·g(5) = {ans13}')
ans_ok(13, ans13)
w13a = gr(sp.Integer(-1)) * gr(sp.Integer(-1) + 8)     # 창을 빠뜨림: −1−k=−9 → k=8
w13b = gr(sp.Integer(-1)) * gr(sp.Integer(-1) + 10)    # 창 끝값 −(k−1)=−9 → k=10
wrong_in(13, [w13a, w13b], '창 빠뜨림 k=8 → 7 · 창 끝값 k=10 → 9')
# 빼 보기
ablation(13, "'최솟값이 −9' 삭제", [gr(sp.Integer(-1)) * gr(sp.Integer(-1) + kv) for kv in (3, 4, 6, 8)], ans13, 'k 미정')
negk = [kv for kv in [-R(i, 4) for i in range(1, 81)] if hmin13(kv) == (-9, True)]
print('   13 음수 k에서 최솟값 −9:', negk, [gr(sp.Integer(-1)) * gr(sp.Integer(-1) + kv) for kv in negk])
ablation(13, "'양수' 삭제(k<0 허용)", [ans13] + [gr(sp.Integer(-1)) * gr(sp.Integer(-1) + kv) for kv in negk], ans13, f'음수 해 k={negk}')
# 원문 D69: 보기 ㄱ 참, ㄴ 거짓(반례), ㄷ 거짓 → ①
def h_orig(xv, fin):
    return gr(xv, fin) * gr(xv + 2, fin)
gi = h_orig(sp.Integer(1), lambda u: u**3) == 3 and h_orig(sp.Integer(1), lambda u: 5 * u) == 3
# ㄴ 반례 f=0: x=−3에서 좌극한 (−3)(−1)=3, h(−3)=−3·f(−1)=0
fz = lambda u: 0 * u
ni = sp.limit(x * (x + 2), x, -3, '-') == h_orig(sp.Integer(-3), fz)
# ㄷ: f(x)=−x/2−5/2 (감소, f(−1)=−2): [−1,1)에서 h=f(x)(x+2) 하한 3f(1)=−9 미도달
fd = lambda u: -u / 2 - R(5, 2)
expr = fd(x) * (x + 2)
crit = [r_ for r_ in sp.solve(sp.diff(expr, x), x) if -1 <= r_ < 1]
inner = min([expr.subs(x, -1)] + [expr.subs(x, r_) for r_ in crit])
di = bool(sp.limit(expr, x, 1, '-') >= inner)   # 열린 끝 하한 3f(1)이 얻어지는 값보다 작으면 최솟값 없음(ㄷ 거짓)
check(13, gi and not ni and not di and orig_ans('D69') == 'T:ㄱ', f'원문 D69: ㄱ {gi} ㄴ {ni}(반례 f=0) ㄷ {di}(하한 3f(1) 미도달) → 원문 답 {orig_ans("D69")}')

# ================= 14번 (D24 후보_순위 3: f=x³+6x²+12x+a|x|+6, 곱 135, 극값을 가질 때, 모든 극값의 합) =================
def fpieces(av):
    fL = x**3 + 6 * x**2 + (12 - av) * x + 6
    fR = x**3 + 6 * x**2 + (12 + av) * x + 6
    return fL, fR


def extrema14(av):
    fL, fR = fpieces(av)
    out = []
    for fx, keep in ((fL, lambda z: z < 0), (fR, lambda z: z > 0)):
        d1 = sp.diff(fx, x)
        for r_ in sp.solve(d1, x):
            if r_.is_real and keep(r_):
                e = R(1, 1000)
                if d1.subs(x, r_ - e) * d1.subs(x, r_ + e) < 0:
                    out.append((r_, fx.subs(x, r_)))
    l0, r0 = sp.diff(fL, x).subs(x, 0), sp.diff(fR, x).subs(x, 0)
    if l0 * r0 < 0:
        out.append((0, sp.Integer(6)))
    return sorted(out)


asol = sp.solve(sp.Eq((12 - a) * (12 + a), 135), a)
check(14, sorted(asol) == [-3, 3], f'곱 조건 (12−a)(12+a)=135 → a = {asol}')
check(14, extrema14(-3) == [], 'a=−3: 극값 없음(탈락)')
E14 = extrema14(3)
check(14, [p for p, _ in E14] == [-3, -1] and [v for _, v in E14] == [6, 2], f'a=3: 극점 {E14}, x=0은 좌우 미분계수 9, 15로 극값 아님')
ans14 = sum(v for _, v in E14)
check(14, ans14 == 8, f'모든 극값의 합 = {ans14}')
ans_ok(14, ans14)
w14a = ans14 + 6            # 꺾인 점 f(0)=6까지 더함
w14b = 6 + 6                # f(−3)+f(0)
wrong_in(14, [w14a, w14b], '꺾인 점 추가 14 · 원문 모양 f(−3)+f(0) 12')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
ablation(14, "'극값을 가질 때' 삭제", None, ans14, undef='a=±3 둘 다 곱 조건을 만족시켜 a 미정(a=−3이면 극값이 없음)')
ablation(14, '곱 조건 삭제', [sum(v for _, v in extrema14(av)) for av in (1, 2, 3, 6) if extrema14(av)], ans14, 'a 미정')
# 원문 D24: a=2 → 11/2
fo = lambda av: (x**3 + R(1, 2) * x**2 - av * x + 2, x**3 + R(1, 2) * x**2 + av * x + 2)
fL, fR = fo(2)
mx = [fL.subs(x, r_) for r_ in sp.solve(sp.diff(fL, x), x) if r_ < 0]
check(14, sp.nsimplify(sum(mx) + 2) == choice_val(orig_ans('D24')), f'원문 D24: a=2, 극대 {mx} + 꺾인 극소 2 = {sum(mx) + 2} = 원문 답 {orig_ans("D24")}')

# ================= 15번 (D62 후보_순위 4: h(0)=0, h(−2)=23, ∫₀²h) =================
p, q, r0, m, n = sp.symbols('p q r0 m n')


def diffable15(fx, gx):
    """h가 실수 전체에서 미분가능한지: x<1의 |f−g| 단순근, x=1 접합(값·미분계수) 확인"""
    d = sp.expand(fx - gx)
    for rt, mult in sp.roots(sp.Poly(d, x)).items():
        if rt.is_real and rt < 1 and mult % 2 == 1 and mult == 1:
            return False
    left = sp.Abs(d).subs(x, 1) if True else None
    # x=1 근방 왼쪽 부호
    sgn = sp.sign(d.subs(x, 1 - R(1, 10**6)))
    hl = sgn * d
    hr = fx + gx
    return sp.simplify(hl.subs(x, 1) - hr.subs(x, 1)) == 0 and sp.simplify(sp.diff(hl, x).subs(x, 1) - sp.diff(hr, x).subs(x, 1)) == 0


# f−g = x²(x−c) (h(0)=0, 미분가능), h(−2)=4|c+2|=23
cs = sp.solve(sp.Eq(4 * sp.Abs(c + 2), 23), c)
check(15, sorted(cs) == [R(-31, 4), R(15, 4)], f'4|c+2|=23 → c = {cs}')
check(15, R(-31, 4) < 1, 'c=−31/4는 x<1의 단순근 → |f−g| 미분불가(탈락)')
sols15 = []
for cv in cs:
    # f=x³+px²+qx+r0, g=f−x²(x−c) 일차 → f의 x² 계수 p=−c, x=1 접합: h=sign·(f−g)
    fx = x**3 + p * x**2 + q * x + r0
    gx = sp.expand(fx - x**2 * (x - cv))
    eqs = [sp.Eq(sp.Poly(gx, x).coeff_monomial(x**2), 0)]
    sg = sp.sign((x**2 * (x - cv)).subs(x, R(999, 1000)))
    hl = sg * x**2 * (x - cv)
    eqs += [sp.Eq(hl.subs(x, 1), (fx + gx).subs(x, 1)), sp.Eq(sp.diff(hl, x).subs(x, 1), sp.diff(fx + gx, x).subs(x, 1))]
    for so in sp.solve(eqs, [p, q, r0], dict=True):
        ff, gg = fx.subs(so), gx.subs(so)
        if sp.degree(gg, x) == 1 and diffable15(ff, gg):
            sols15.append((cv, sp.expand(ff), sp.expand(gg)))
check(15, len(sols15) == 1 and sols15[0][0] == R(15, 4), f'전수: 조건을 모두 만족시키는 (c, f, g) = {sols15}')
cv, ff, gg = sols15[0]
check(15, sp.expand(ff - (x - 1)**2 * (x - R(7, 4))) == 0 and sp.expand(gg - (R(9, 2) * x - R(7, 4))) == 0, 'f=(x−1)²(x−7/4), g=9x/2−7/4')
check(15, sp.Abs(sp.expand(ff - gg)).subs(x, -2) == 23 and (ff - gg).subs(x, 0) == 0, 'h(0)=0, h(−2)=23 확인')
I1 = sp.integrate(x**2 * (cv - x), (x, 0, 1)); I2 = sp.integrate(ff + gg, (x, 1, 2))
ans15 = I1 + I2
check(15, (I1, I2, ans15) == (1, 5, 6), f'∫₀²h = {I1} + {I2} = {ans15}')
ans_ok(15, ans15)
wrong_in(15, [-I1 + I2, I2], '부호 그대로 4 · x≥1 조각만 5')
# 빼 보기
fam = []
for cvv in (2, 3, R(15, 4), 5):
    sv = cvv - 2
    f_ = (x - 1)**2 * (x - sv); g_ = sp.expand(f_ - x**2 * (x - cvv))
    fam.append(sp.integrate(x**2 * (cvv - x), (x, 0, 1)) + sp.integrate(f_ + g_, (x, 1, 2)))
ablation(15, "'h(−2)=23' 삭제", fam, ans15, 'c 미정')
# h(0)=0 삭제: 중근 자리 u에서 f−g=(x−u)²(x−c') (u<1, c'≥1) — h(−2)=23만 맞춘 두 예
fam2 = []
for u in (0, R(-1, 2)):
    cc = sp.symbols('cc')
    for cvv in sp.solve(sp.Eq((-2 - u)**2 * (cc + 2), 23), cc):
        D_ = (x - u)**2 * (x - cvv)
        # x=1 접합: −D=f+g, f=(x−1)²(x−s'), g=f+D 일차 → x² 계수
        sv = sp.symbols('sv')
        f_ = (x - 1)**2 * (x - sv)
        svv = sp.solve(sp.Poly(sp.expand(f_ - D_), x).coeff_monomial(x**2), sv)[0]
        f_ = f_.subs(sv, svv); g_ = sp.expand(f_ - D_)
        if cvv >= 1 and sp.degree(g_, x) == 1:
            fam2.append(sp.integrate(-D_, (x, 0, 1)) + sp.integrate(f_ + g_, (x, 1, 2)))
ablation(15, "'h(0)=0' 삭제", fam2, ans15, '중근 자리 미정')
# 원문 D62: h(4)=39
so = 0.5
fo_ = (x - 1)**2 * (x - R(1, 2)); go_ = sp.expand(fo_ - x**2 * (x - R(5, 2)))
check(15, (fo_ + go_).subs(x, 2) == 5 and (fo_ + go_).subs(x, 4) == orig_ans('D62'), f'원문 D62: s=1/2, h(4)={(fo_ + go_).subs(x, 4)} = 원문 답 {orig_ans("D62")}')

# ================= 16번 (M64 예상밖 1: 접합점 x=1, (가) h=h(1)의 근의 합 2, (나) [−2,2] 차 32) =================
A, B, C, D, E = sp.symbols('A B C D E', real=True)


def solve16(sum_val=2, lo=-2, hi=2, diff=32, need_max=True):
    """f=A(x+1)²+C, g=Bx³+Dx+E, x=1 미분가능. (가)(나)를 A의 부호·B 전수로 풀어 (A, B, D) 목록"""
    out = []
    fx = A * (x + 1)**2 + C
    for Asgn in ((-1,) if need_max else (-1, 1)):
        # 근의 합: f쪽 1, −3. g쪽 (x−1)(Bx²+Bx+4A−2B)의 1보다 큰 근
        # 1보다 큰 근 r 하나라고 두면 r = sum_val+2; 둘 이상은 합 −1 때문에 불가 — 수치로도 확인
        rv = sum_val + 2
        Bv = sp.solve(sp.Eq(B * rv**2 + B * rv + 4 * A - 2 * B, 0), B)[0]
        for Av_try in [Asgn * R(i, 2) for i in range(1, 41)]:
            Bn = Bv.subs(A, Av_try)
            Dn = 4 * Av_try - 3 * Bn
            fxn = Av_try * (x + 1)**2
            gxn = Bn * x**3 + Dn * x + (fxn.subs(x, 1) - Bn - Dn)
            # (가) 전수
            rts = set(r_ for r_ in sp.Poly(sp.expand(fxn - fxn.subs(x, 1)), x).real_roots() if r_ <= 1)
            rts |= set(r_ for r_ in sp.Poly(sp.expand(gxn - gxn.subs(x, 1)), x).real_roots() if r_ > 1)
            if sum(rts) != sum_val:
                continue
            pts = [lo, hi, 1] + [z for z in sp.solve(sp.diff(fxn, x), x) if lo <= z <= 1] + [z for z in sp.solve(sp.diff(gxn, x), x) if z.is_real and 1 <= z <= hi]
            vals = [(fxn if P <= 1 else gxn).subs(x, P) for P in pts]
            if sp.nsimplify(max(vals) - min(vals)) == diff:
                out.append((Av_try, Bn, Dn, sorted(rts)))
    return out


S16 = solve16()
check(16, len(S16) == 1 and S16[0][:3] == (-R(9, 2), 1, -21), f'A 격자(−20…−1/2, 간격 1/2) 전수: (A, B, D, h=h(1)의 근) = {S16}')
check(16, S16[0][3] == [-3, 1, 4], '근 −3, 1, 4 (이차인수의 다른 근 −5는 x>1 밖)')
# 근의 합 조건을 B에 대해 일반 전수: B 격자에서 근의 합이 2인 B/A 비가 −2/9 하나
Av = -R(9, 2)
ratios = []
for i in range(-60, 61):
    if i == 0:
        continue
    Bn = R(i, 4)
    Dn = 4 * Av - 3 * Bn
    fxn = Av * (x + 1)**2
    gxn = Bn * x**3 + Dn * x + (fxn.subs(x, 1) - Bn - Dn)
    rts = set(r_ for r_ in sp.Poly(sp.expand(fxn - fxn.subs(x, 1)), x).real_roots() if r_ <= 1)
    rts |= set(r_ for r_ in sp.Poly(sp.expand(gxn - gxn.subs(x, 1)), x).real_roots() if r_ > 1)
    if sum(rts) == 2:
        ratios.append(Bn)
check(16, ratios == [1], f'A=−9/2에서 B 격자(−15…15, 간격 1/4) 전수: 근의 합 2인 B = {ratios}')
Av, Bv, Dv, _ = S16[0]
gp = lambda X: 3 * Bv * X**2 + Dv
check(16, sp.sqrt(-Dv / (3 * Bv)) > 2, '극솟점 √7 > 2 → [1,2]에서 g 감소, 최솟값은 끝값 g(2)')
ans16 = 2 * Av * (-3 + 1) + gp(4)
check(16, ans16 == 45, f"h′(−3)+h′(4) = {2 * Av * (-2)} + {gp(4)} = {ans16}")
ans_ok(16, ans16)
w16a = 2 * Av * (-2) + (3 * Bv * 16 + 4 * Av)            # D를 f′(1)로
w16b = 2 * Av * (-2) + (3 * Bv * 16 + 4 * Av + 3 * Bv)   # D=f′(1)+3B 부호 실수
wrong_in(16, [w16a, w16b], 'D=f′(1) 48 · D 부호 51')
# 빼 보기
ablation(16, '(나) 삭제', None, ans16, undef='A가 정해지지 않음(B=−2A/9만 남음)')
famB = []
for Bn in (R(1, 2), 1, 2):
    Dn = 4 * Av - 3 * Bn
    famB.append(2 * Av * (-2) + 3 * Bn * 16 + Dn)
ablation(16, '(가) 삭제', None, ans16, undef='B가 정해지지 않음')
Spos = solve16(need_max=False)
ablation(16, "'x=−1에서 극대' → 극값(부호 단서 삭제)", [2 * Av_ * (-2) + 3 * Bn_ * 16 + Dn_ for Av_, Bn_, Dn_, _ in Spos], ans16, f'해 {[(z[0], z[1]) for z in Spos]}')
# 원문 M64: A=−3, B=2/3, h′(−3)+h′(4)=38
Ao = -3; Bo = -2 * R(Ao) / 9
oa = 2 * Ao * (-2) + 3 * Bo * 16 + 2 * Ao
mn = (Ao + Ao * 4 * sp.sqrt(3) / 3)
check(16, sp.simplify(-mn - (3 + 4 * sp.sqrt(3))) == 0 and oa == orig_ans('M64'), f'원문 M64: A=−3, B=2/3, 차 {sp.simplify(-mn)}, 답 {oa} = 원문 답 {orig_ans("M64")}')

ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
