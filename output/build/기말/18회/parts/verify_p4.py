# -*- coding: utf-8 -*-
# 18회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 4, 14: 4, 15: 5, 16: 4}          # 분담표 13④·14④·15⑤·16④ 그대로
DBREF = {13: 'M1 v3_추가 1', 14: 'D44 학교식_예상 1', 15: 'J59 후보_순위 3', 16: 'I61 학교식_예상 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: True, 14: False, 15: False, 16: True}   # 분담표 계수 13●·14●·15○·16● — 14는 원문 LU 7이라 계수 조작 없음(보고)
BOX = {13: False, 14: True, 15: False, 16: False}         # 원문대로: M1·J59·I61 상자 없음, D44 (가)(나)
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
x, t, a, b, c, k, m = sp.symbols('x t a b c k m', real=True)
R = sp.Rational
ok = True


def check(no, cond, msg):
    global ok
    print(f'[{no}] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def choice_val(s):
    s = re.sub(r'\s', '', s)
    mm = re.fullmatch(r'(-?)\\dfrac\{?(\d+?)\}?\{?(\d+)\}?', s)
    if mm:
        return sp.Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return sp.Rational(s)


def ch(no):
    return [choice_val(z) for z in IT[no]['choices']]


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1, f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수(13번 이상 정수화)')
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
    check(no, '이러한' not in body and '이와 같은' not in body, "'이러한'·'이와 같은' 없음")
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
    c_ = o[1]['①②③④⑤'.index(o[2])]
    return c_ if c_.startswith('T:') else c_


# ================= 13번 (M1 v3_추가 1: g = x³−3x²+c (x<k), 5 (x≥k), 미분가능, 최댓값 > 5, g(1)) =================
f13 = x**3 - 3 * x**2 + c
CONST = 5


def sup_g13(kv, cv):
    """g의 상한(최댓값): x<k 쪽 f의 극댓값·끝값 상한과 상수 5 비교 (정확 계산)"""
    fx = f13.subs(c, cv)
    cands = [sp.Integer(CONST)]                      # x ≥ k 쪽
    for r in sp.solve(sp.diff(fx, x), x):
        if r < kv:
            cands.append(fx.subs(x, r))              # x<k 안의 임계점
    cands.append(fx.subs(x, kv))                     # x→k⁻ 상한(연속)
    return max(cands)


branch13 = []
for kv in sp.solve(sp.diff(f13, x), x):              # 미분가능 ⇒ f′(k)=0
    cv = sp.solve(sp.Eq(f13.subs(x, kv), CONST), c)[0]   # 연속 ⇒ f(k)=5
    M = sup_g13(kv, cv)
    g1 = f13.subs({c: cv, x: 1}) if 1 < kv else sp.Integer(CONST)
    branch13.append((kv, cv, M, g1))
    print(f'   13 갈래 k={kv}: c={cv}, g의 최댓값 {M}, g(1)={g1}')
good13 = [br for br in branch13 if br[2] > CONST]
check(13, len(branch13) == 2 and len(good13) == 1 and good13[0][:2] == (2, 9), f'전수(접합점 후보 k=0, 2): 최댓값 > 5인 것은 k=2, c=9 하나 ({good13})')
# x<0에서 g<5 (k=0 갈래)·미분가능 확인
check(13, all(sp.diff(f13.subs(c, 5), x).subs(x, R(-i, 10)) > 0 for i in range(1, 50)), 'k=0 갈래: x<0에서 f′>0이라 g<5, 최댓값 5 (탈락)')
fk = f13.subs(c, 9)
check(13, fk.subs(x, 2) == 5 and sp.diff(fk, x).subs(x, 2) == 0, 'k=2: f(2)=5, f′(2)=0 → x=2에서 연속·미분가능')
ans13 = good13[0][3]
check(13, ans13 == 7, f'g(1) = f(1) = {ans13}')
ans_ok(13, ans13)
bad0 = [br for br in branch13 if br[0] == 0][0]
w13a = f13.subs({c: bad0[1], x: 1})                  # k=0인데 f(1)로 계산
w13b = bad0[3]                                       # k=0 갈래 그대로 g(1)=5
wrong_in(13, [w13a, w13b], 'k=0에서 f(1) 계산 3 · k=0 갈래 5')
# 빼 보기
ablation(13, "'최댓값이 5보다 클 때' 삭제", [br[3] for br in branch13], ans13, 'k=0, 2 두 경우')
abl = []
for kv in (R(1, 2), 1, 3, 4):                         # 미분가능을 빼면 연속만: c=5−f0(k), k 자유 (최댓값>5인 것만)
    cv = sp.solve(sp.Eq(f13.subs(x, kv), CONST), c)[0]
    if sup_g13(kv, cv) > CONST:
        abl.append(f13.subs({c: cv, x: 1}) if 1 < kv else sp.Integer(CONST))
ablation(13, "'미분가능' 삭제(연속만 남김)", abl, ans13, 'k가 정해지지 않음')
# 원문 M1: f=x³+ax²+1/2 (a<0), ㄱ ㄴ ㄷ
fo = x**3 + a * x**2 + R(1, 2)
gi = (fo.subs(x, 0) + sp.diff(fo, x).subs(x, 0)) == R(1, 2)
ni = all((fo.subs(x, 1) < R(3, 2)).subs(a, av) for av in (-R(1, 10), -1, -3, -10))
amin = sp.solve(sp.Eq(fo.subs(x, -2 * a / 3), 0), a)
amin = [z for z in amin if z.is_real and z < 0]
di = len(amin) == 1 and fo.subs(a, amin[0]).subs(x, 2) == R(5, 2)
oa13 = 'T:' + ', '.join(n_ for n_, b_ in zip('ㄱㄴㄷ', (gi, ni, di)) if b_)
check(13, oa13 == orig_ans('M1'), f'원문 M1: ㄱ {gi} ㄴ {ni} ㄷ {di}(a={amin}) → {oa13} = 원문 답 {orig_ans("M1")}')

# ================= 14번 (D44 학교식_예상 1: (0,3]에서 −x²+3x, 주기 3, g=f−mx, α1+…+α4=14, g′(7/2)) =================
P14 = 3
fp14 = lambda X: -2 * X + 3                           # 한 주기 안 f′


def gprime14(X, mv):
    r_ = X - P14 * sp.floor(X / P14)
    if r_ == 0:
        return None
    return fp14(r_) - mv


def extrema14(mv, upto=20, eps=R(1, 10**6)):
    """(0, upto)에서 g의 극점 전수: 정류점(주기 안 g′=0)과 꺾인 점 x=3n에서 좌우 g′ 부호 비교"""
    pts = []
    for n in range(0, upto // P14 + 1):
        for r_ in sp.solve(sp.Eq(fp14(x), mv), x):
            X = n * P14 + r_
            if 0 < r_ < P14 and 0 < X < upto and gprime14(X - eps, mv) * gprime14(X + eps, mv) < 0:
                pts.append(X)
        X = n * P14
        if 0 < X < upto and gprime14(X - eps, mv) * gprime14(X + eps, mv) < 0:
            pts.append(X)
    return sorted(pts)


msol = []
for mv in [R(i, 20) for i in range(1, 100)]:          # m ∈ (0, 5) 격자
    E = extrema14(mv)
    if len(E) >= 4 and sum(E[:4]) == 14:
        msol.append(mv)
check(14, msol == [1], f'm 격자 전수(0<m<5, 간격 1/20): α1+…+α4=14인 m = {msol}')
E1 = extrema14(1)
check(14, E1[:4] == [1, 3, 4, 6], f'm=1: 극점 {E1[:6]} (x=3, 6은 꺾인 점에서 극소)')
check(14, extrema14(3) == [] and extrema14(4) == [], 'm≥3이면 극점 없음')
mm = sp.symbols('mm')
check(14, sp.expand(sum([(3 - mm) / 2, 3, 3 + (3 - mm) / 2, 6]) - (15 - mm)) == 0, '0<m<3에서 합 = 15 − m')
ans14 = gprime14(R(7, 2), 1)
check(14, ans14 == 1, f"g′(7/2) = f′(1/2) − 1 = {ans14}")
ans_ok(14, ans14)
w14a = fp14(R(7, 2)) - 1                             # 주기로 옮기지 않음
w14b = fp14(R(1, 2)) + 1                             # 부호 실수 g′=f′+m
wrong_in(14, [w14a, w14b], '주기 무시 −5 · 부호 3')
# 꺾인 점을 빼먹으면: 정류점 넷의 합 24−2m=14 → m=5 (범위 밖)
check(14, sp.solve(sp.Eq(4 * (3 - mm) / 2 + 3 * (0 + 1 + 2 + 3), 14), mm) == [5], '꺾인 점을 빼면 m=5(0<m<3에 어긋남, 선지 오답 아님)')
# 빼 보기
ablation(14, "'α1+α2+α3+α4=14' 삭제", [gprime14(R(7, 2), mv) for mv in (R(1, 2), 1, 2)], ans14, 'm 미정')


def extrema14_noper(mv):                               # (나) 삭제: (0,3]에서만 정의
    out = []
    for r_ in sp.solve(sp.Eq(fp14(x), mv), x):
        if 0 < r_ < 3:
            out.append(r_)
    return out


ablation(14, '(나) 삭제', [mv for mv in [R(i, 20) for i in range(1, 60)] if len(extrema14_noper(mv)) >= 4], ans14, '극점이 하나뿐이라 α4가 없음')
# 원문 D44: m<1, 극점 (1−m)/2, 1, 2−m/2, 3, ... α8=6, 합 19−2m=18 → m=1/2, g′(11/3)=f′(2/3)−1/2
mo = sp.solve(sp.Eq(19 - 2 * mm, 18), mm)[0]
oa14 = (-2 * R(2, 3) + 1) - mo
check(14, sp.nsimplify(oa14) == choice_val(orig_ans('D44')), f'원문 D44: m={mo}, g′(11/3)={oa14} = 원문 답 {orig_ans("D44")}')

# ================= 15번 (J59 후보_순위 3: f=x³+3x²−4x, g=4|x|+k (k>0), 교점 2개, 넓이) =================
f15 = x**3 + 3 * x**2 - 4 * x
S_ = 4
hL = sp.expand(f15 + S_ * x)                           # x<0: f = −4x + k ⇔ hL = k
hR = sp.expand(f15 - S_ * x)                           # x≥0: f = 4x + k ⇔ hR = k


def roots15(kv):
    """교점의 x좌표: 유리수 k는 정확 계산, 무리수 k(오른쪽 접함)는 50자리 수치 근을 모아 중근을 하나로 셈"""
    if sp.nsimplify(kv).is_rational:
        rs = set()
        for r_ in sp.Poly(hL - kv, x).real_roots():
            if r_ < 0:
                rs.add(r_)
        for r_ in sp.Poly(hR - kv, x).real_roots():
            if r_ >= 0:
                rs.add(r_)
        return sorted(rs)
    rs = []
    for h_, keep in ((hL, lambda z: z < 0), (hR, lambda z: z >= 0)):
        for z in sp.Poly(sp.expand(h_ - kv), x).nroots(n=50, maxsteps=200):
            if abs(sp.im(z)) < 1e-20 and keep(sp.re(z)) and all(abs(sp.re(z) - w) > 1e-12 for w in rs):
                rs.append(sp.re(z))
    return sorted(rs)


crit = {sp.Integer(0)}
for r_ in sp.solve(sp.diff(hL, x), x):
    if r_.is_real and r_ < 0:
        crit.add(sp.nsimplify(hL.subs(x, r_)))
for r_ in sp.solve(sp.diff(hR, x), x):
    if r_.is_real and r_ > 0:
        crit.add(sp.simplify(hR.subs(x, r_)))
crit = sorted(crit, key=lambda z: float(z))
tests = list(crit) + [(crit[i] + crit[i + 1]) / 2 for i in range(len(crit) - 1)] + [crit[0] - 1, crit[-1] + 1]
two = [kv for kv in tests if len(roots15(kv)) == 2]
print(f'   15 임계값 {crit}, 교점 수 {[(sp.N(kv, 4), len(roots15(kv))) for kv in sorted(tests, key=lambda z: float(z))]}')
check(15, len(two) == 2 and sorted(two, key=float)[1] == 4 and float(sorted(two, key=float)[0]) < 0,
      f'교점 2개인 k: {two} → k>0인 것은 k=4 하나(다른 하나는 오른쪽 접함, 음수)')
k15 = 4
rr = roots15(k15)
check(15, rr == [-2, 2] and sp.diff(hL, x).subs(x, -2) == 0, f'k=4: 교점 {rr}, x=−2에서 왼쪽 접함(f+4x의 극댓값 4)')
gk = sp.Piecewise((-S_ * x + k15, x < 0), (S_ * x + k15, True))
check(15, all((gk - f15).subs(x, R(i, 10)) >= 0 for i in range(-20, 21)), '[−2, 2]에서 g ≥ f (한 영역)')
S1 = sp.integrate(k15 - hL, (x, -2, 0)); S2 = sp.integrate(k15 - hR, (x, 0, 2))
ans15 = S1 + S2
check(15, (S1, S2, ans15) == (4, 12, 16), f'S = {S1} + {S2} = {ans15}')
ans_ok(15, ans15)
w15a = 2 * S1                                          # 대칭으로 보고 왼쪽 조각 두 배
w15b = S2                                              # 오른쪽 조각만
wrong_in(15, [w15a, w15b], '왼쪽 조각 두 배 8 · 오른쪽 조각만 12')
kneg = [kv for kv in two if kv != 4][0]
check(15, sp.simplify(kneg - (10 - 22 * sp.sqrt(33) / 9)) == 0, f'오른쪽에서 접하는 k = 10 − 22√33/9 ≈ {sp.N(kneg, 5)} < 0 (note와 같음)')
# 빼 보기
rn = roots15(kneg)
gneg = sp.Piecewise((-S_ * x + kneg, x < 0), (S_ * x + kneg, True))
Sneg = sp.N(sp.Abs(sp.integrate(sp.expand(-S_ * x + kneg - f15), (x, rn[0], 0))) + sp.Abs(sp.integrate(sp.expand(S_ * x + kneg - f15), (x, 0, rn[1]))), 6)
ablation(15, "단서 'k>0' 삭제", [ans15, sp.Float(Sneg)], ans15, f'k={sp.N(kneg, 4)}에서도 교점 2개(넓이 ≈ {Sneg})')
ablation(15, "'만나는 점의 개수가 2' 삭제", None, ans15, undef='k>0이면 모든 k에서 교점이 1–3개로 k가 정해지지 않음')
# 원문 J59: f=x³+x²−x, 4|x|+k, k<0 → k=−3, 30S=80
fo = x**3 + x**2 - x
kr = [sp.nsimplify((fo - 4 * x).subs(x, r_)) for r_ in sp.solve(sp.diff(fo - 4 * x, x), x) if r_ > 0][0]
So = sp.integrate(fo - (-4 * x + kr), (x, -1, 0)) + sp.integrate(fo - (4 * x + kr), (x, 0, 1))
check(15, kr == -3 and 30 * So == orig_ans('J59'), f'원문 J59: k={kr}, 30S={30 * So} = 원문 답 {orig_ans("J59")}')

# ================= 16번 (I61 학교식_예상 1 + OP51 3판: f=(x+5)(x−10)(x−a), a>0, g=∫₀ˣ(x²−t²)f, 극댓값을 갖지 않는 a의 최솟값 — 어려워짐) =================
def n_extrema(fx):
    H = sp.integrate(fx.subs(x, t), (t, 0, x))
    gp = sp.Poly(sp.expand(2 * x * H), x)
    if not all(cf.is_rational for cf in gp.all_coeffs()):
        # 무리수 계수(a=−8√6 등): 60자리 수치 근을 1e-15 안에서 묶어 중복도를 셈
        cl = []
        for z in gp.nroots(n=60, maxsteps=300):
            if abs(sp.im(z)) > 1e-15:
                continue
            for cc in cl:
                if abs(cc[0] - sp.re(z)) < 1e-15:
                    cc[1] += 1
                    break
            else:
                cl.append([sp.re(z), 1])
        return sum(1 for _, e in cl if e % 2 == 1)
    # 실근별 중복도 → 홀수 중복도인 실근만 부호가 바뀜
    fac = sp.factor_list(gp.as_expr())[1]
    rts = {}
    for q, e in fac:
        for r_ in sp.Poly(q, x).real_roots():
            rts[r_] = rts.get(r_, 0) + e
    return sum(1 for r_, e in rts.items() if e % 2 == 1)


def n_max(fx):
    """g′=2x·∫₀ˣf의 부호가 +에서 −로 바뀌는 점(극대)의 개수: 서로 다른 실근 사이·바깥에서 g′의 부호를 계산"""
    H = sp.integrate(fx.subs(x, t), (t, 0, x))
    gpe = sp.expand(2 * x * H)
    gp = sp.Poly(gpe, x)
    if all(cf.is_rational for cf in gp.all_coeffs()):
        rs = sorted(set(r_ for q, _ in sp.factor_list(gpe)[1] for r_ in sp.Poly(q, x).real_roots()), key=lambda z: float(z))
        rsn = [sp.N(r_, 40) for r_ in rs]
    else:
        rsn = []
        for z in gp.nroots(n=60, maxsteps=300):
            if abs(sp.im(z)) < 1e-15 and all(abs(sp.re(z) - w) > 1e-15 for w in rsn):
                rsn.append(sp.re(z))
        rsn.sort()
    pts = [rsn[0] - 1] + [(rsn[i] + rsn[i + 1]) / 2 for i in range(len(rsn) - 1)] + [rsn[-1] + 1]
    sg = [sp.sign(sp.N(gpe.subs(x, P_), 40)) for P_ in pts]
    return sum(1 for i in range(len(sg) - 1) if sg[i] > 0 > sg[i + 1])


fa = lambda av: (x + 5) * (x - 10) * (x - av)
# 본문 g(x)=∫₀ˣ(x²−t²)f(t)dt 는 원문 꼴 x²∫₀ˣf − ∫₀ˣt²f 와 같은 함수
gA = sp.integrate((x**2 - t**2) * fa(a).subs(x, t), (t, 0, x))
gB = x**2 * sp.integrate(fa(a).subs(x, t), (t, 0, x)) - sp.integrate(t**2 * fa(a).subs(x, t), (t, 0, x))
check(16, sp.expand(gA - gB) == 0 and sp.expand(sp.diff(gA, x) - 2 * x * sp.integrate(fa(a).subs(x, t), (t, 0, x))) == 0, "∫₀ˣ(x²−t²)f(t)dt = x²∫₀ˣf − ∫₀ˣt²f, g′ = 2x∫₀ˣf")
grid = [R(i, 4) for i in range(1, 121)]                 # a ∈ (0, 30]
nomax = [av for av in grid if n_max(fa(av)) == 0]
hi = 5 + 5 * sp.sqrt(13)
check(16, min(nomax) == 4 and all(4 <= av <= hi for av in nomax) and all(n_max(fa(av)) == 1 for av in grid if av < 4 or av > hi),
      f'a 격자 전수(0<a≤30, 간격 1/4): 극댓값이 없는 a는 4 ≤ a ≤ 5+5√13 ({min(nomax)}…{max(nomax)}), 그 밖에는 극댓값 1개')
check(16, all((n_max(fa(av)) == 0) == (n_extrema(fa(av)) == 1) for av in grid), '극댓값 없음 ⇔ 극값이 음수 쪽 극솟값 하나뿐(원문 조건과 같은 뜻)')
H10 = sp.integrate(fa(a).subs(x, t), (t, 0, 10))
check(16, sp.expand(H10 - (R(1250, 3) * a - R(5000, 3))) == 0 and sp.solve(H10, a) == [4], f'(i) 0<a<10: 극소 x=10, H(10) = {sp.expand(H10)} ≥ 0 ⇔ a ≥ 4')
Ha = sp.integrate(fa(a).subs(x, t), (t, 0, a))
check(16, sp.expand(Ha + a**2 * (a**2 - 10 * a - 300) / 12) == 0 and n_max(fa(10)) == 0 and n_max(fa(23)) == 0 and n_max(fa(24)) == 1,
      '(ii) a≥10: H(a) = −a²(a²−10a−300)/12 ≥ 0 ⇔ 10 ≤ a ≤ 5+5√13 (a=10, 23 극댓값 없음, 24 있음)')
br1 = min(av for av in nomax if av < 10); br2 = min(av for av in nomax if av >= 10)
check(16, (br1, br2) == (4, 10), f'두 갈래가 답을 가름: 0<a<10 갈래 최솟값 {br1}, a≥10 갈래 최솟값 {br2}')
check(16, n_max(fa(4)) == 0 and n_max(fa(R(3999, 1000))) == 1, 'a=4(경계, x=10에서 H 중근)이면 극댓값 없음, a=3.999면 있음')
ans16 = sp.Integer(4)
ans_ok(16, ans16)
check(16, IT[16]['effect'] == '어려워짐', "effect '어려워짐'(13–16 중 이 문항 하나)")
check(16, [IT[n]['effect'] for n in (13, 14, 15)].count('어려워짐') == 0, '13–15는 어려워짐 아님')
check(16, '오직' not in IT[16]['body'] and '하나' not in IT[16]['body'], "본문에 '오직 하나' 없음")
w16a = br2                                              # 원문 습관: a가 가장 큰 근인 갈래만
w16b = min(choice_val(z) for z in IT[16]['choices'] if choice_val(z) > 4)   # 등호 제외 → 4 초과 중 가장 작은 선지
check(16, w16a == 10 and w16b == 6, f'a≥10 갈래만 보면 최솟값 {w16a}, 4 초과 선지 중 최소 {w16b}')
wrong_in(16, [w16a, w16b], 'a≥10 갈래만 10 · 등호 제외 6')
# 빼 보기
lo = 5 - 5 * sp.sqrt(13)
check(16, n_max(fa(lo)) == 0 and n_max(fa(lo - R(1, 10))) == 1 and n_max(fa(-2)) == 0 and n_max(fa(-5)) == 0 and n_max(fa(-1)) == 1,
      f'a>0을 풀면 a<0에서도 극댓값 없음(5−5√13 ≤ a ≤ −2), 하한 5−5√13 ≈ {sp.N(lo, 5)}')
ablation(16, "'a>0' 삭제", [lo], ans16, '최솟값 5−5√13')
ablation(16, "a를 가장 큰 근으로 한정(원문 단서처럼)", [w16a], ans16, '0<a<10 갈래가 일함')
# 원문 I61: (x+1)(x−1)(x−a), a>1, 최댓값 √6
Hao = sp.integrate(((t + 1) * (t - 1) * (t - a)), (t, 0, a))
amax = [z for z in sp.solve(Hao, a) if z.is_real and z > 1][0]
oc = F.I['I61'][1]['①②③④⑤'.index(F.I['I61'][2])]
check(16, amax == sp.sqrt(6) and oc == r'\sqrt6' and n_extrema((x + 1) * (x - 1) * (x - amax)) == 1,
      f'원문 I61: H(a)=0 → a={amax}, 원문 답 {oc}')

ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
