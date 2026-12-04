# -*- coding: utf-8 -*-
# 20회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 4, 15: 5, 16: 1}          # 분담표 13②·14④·15⑤·16① 그대로
DBREF = {13: 'J1 후보_순위 5', 14: 'D45 학교식_예상 1', 15: 'I73 예상밖 1', 16: 'M58 후보_순위 2'}   # 15: 분담표 결합 1에서 바꿈(보고)
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: True, 14: True, 15: False, 16: True}
BOX = {13: False, 14: True, 15: True, 16: True}
FIG = {13: True, 14: False, 15: False, 16: False}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
x, t, u, k, p, q, al = sp.symbols('x t u k p q alpha', real=True)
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
    nofig = re.sub(r'<div class="fig"><img src="fig_13.svg" style="width:150pt"></div>', '', body)
    check(no, '<br' not in body and '<div style' not in nofig and 'style=' not in nofig and ('class="fig"' in body) == FIG[no],
          f'본문에 <br>·들여쓴 줄 없음, 그림 {"1개(fig_13.svg)" if FIG[no] else "없음"}')
    nums = set(re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|style="[^"]*"|&[lg]t;|fig_13', ' ', body)))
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


# ================= 13번 (J1 결합 1: f=2/3·x(x−3)(x−9), 0<t<3, 기울기 −k, S(t) 증가하는 k의 최솟값) =================
f13 = R(2, 3) * x * (x - 3) * (x - 9)


def S13(kv, fx=f13):
    """S(t) = ∫0^t f + f(t)²/(2k)  (0<t<a에서 f>0)"""
    return sp.integrate(fx, (x, 0, t)) + fx.subs(x, t)**2 / (2 * kv)


def increasing13(kv, a=3, fx=f13, n=600):
    """S′(t) ≥ 0 이 (0,a)의 모든 t에서(격자 + 정확 판정: S′ = f(k+f′)/k, f>0이라 k+f′(t) ≥ 0)"""
    fp = sp.diff(fx, x)
    h = sp.expand(kv + fp)
    # (0,a)에서 h의 최솟값(열린 구간: 끝 극한 포함)
    crit = [r_ for r_ in sp.solve(sp.diff(h, x), x) if 0 < r_ < a]
    vals = [h.subs(x, 0), h.subs(x, a)] + [h.subs(x, r_) for r_ in crit]
    m = min(vals)
    if m > 0:
        return True
    if m < 0:
        # 열린 끝에서만 음수가 될 수는 없음(연속) — 내부에 음수인 점이 있는지 격자로 확인
        return not any(h.subs(x, R(i, n) * a) < 0 for i in range(1, n))
    # m == 0: 0이 되는 점이 고립점이면 증가
    return all(h.subs(x, R(i, n) * a) >= 0 for i in range(1, n))


# 넓이 식 확인: 한 경우(t=1, k=12)에서 영역을 직접 적분
tv, kv0 = 1, 12
xe = tv + f13.subs(x, tv) / kv0
area = sp.integrate(f13, (x, 0, tv)) + sp.integrate(-kv0 * (x - tv) + f13.subs(x, tv), (x, tv, xe))
check(13, sp.simplify(area - S13(kv0).subs(t, tv)) == 0, f'넓이 식 S(t)=∫f+f(t)²/(2k) 확인 (t=1, k=12: {area})')
Sp = sp.diff(S13(k), t)
check(13, sp.simplify(Sp - f13.subs(x, t) * (k + sp.diff(f13, x).subs(x, t)) / k) == 0, "S′(t) = f(t){k+f′(t)}/k")
check(13, all(f13.subs(x, R(i, 100)) > 0 for i in range(1, 300)), '0<t<3에서 f(t)>0')
grid = [R(i, 4) for i in range(1, 121)]      # k ∈ (0, 30], 간격 1/4
inc = [kv for kv in grid if increasing13(kv)]
check(13, min(inc) == 12 and all(kv in inc for kv in grid if kv >= 12) and not any(kv < 12 for kv in inc), f'k 격자 전수(간격 1/4): 증가하는 k의 최솟값 = {min(inc)}')
check(13, sp.factor(12 + sp.diff(f13, x)) == 2 * (x - 3) * (x - 5), 'k=12: 12+f′(t)=2(t−3)(t−5) > 0 (0<t<3)')
check(13, sp.solve(sp.diff(f13, x, 2), x) == [4], "f′의 꼭짓점 t=4 (구간 (0,3) 밖)")
ans13 = min(inc)
ans_ok(13, ans13)
w13a = -sp.diff(f13, x).subs(x, 4)      # 꼭짓점 습관
w13b = sp.diff(f13, x).subs(x, 0)       # |f′| 최댓값
wrong_in(13, [w13a, w13b], '꼭짓점 −f′(4)=14 · |f′| 최댓값 f′(0)=18')
check(13, IT[13]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (14, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 13번 하나")
ablation(13, "'열린구간 (0,3)에서 증가' 삭제", None, ans13, undef='k를 정하는 조건이 없음')
inc2 = [kv for kv in grid if increasing13(kv, a=2)]
ablation(13, "구간 (0,3) → (0,2) (구간 끝이 일하는지)", [min(inc2)], ans13, '기준이 −f′(2)')
# 원문 J1: f=x(x−6)(x−9)/9, 기울기 −1 → S′=f(1+f′)=0 → t=3, S(3)=129/4
fo = R(1, 9) * x * (x - 6) * (x - 9)
So = sp.integrate(fo, (x, 0, t)) + fo.subs(x, t)**2 / 2
tc = [r_ for r_ in sp.solve(1 + sp.diff(fo, x), x) if 0 < r_ < 6]
mx = max([So.subs(t, r_) for r_ in tc] + [sp.limit(So, t, 0), sp.limit(So, t, 6)])
check(13, tc == [3] and mx == choice_val(orig_ans('J1')), f'원문 J1: t=3, 최댓값 {mx} = 원문 답 {orig_ans("J1")}')

# ================= 14번 (D45 학교식_예상 1 + 조작_보강 1: lim_{x→0}(f(x−1)−4)/x²=k, f(x)+f(2−x) 일정) =================
a1, b1, c1 = sp.symbols('a1 b1 c1')
f14 = x**3 + a1 * x**2 + b1 * x + c1
# (나): f(x)+f(2−x)가 x에 대한 상수
sym = sp.Poly(sp.expand(f14 + f14.subs(x, 2 - x)), x)
eqN = [cf for (deg,), cf in sym.terms() if deg > 0]
# (가): f(x−1)−4 = x²(x+…): x⁰·x¹ 계수 0
g14 = sp.Poly(sp.expand(f14.subs(x, x - 1) - 4), x)
eqG = [g14.coeff_monomial(1), g14.coeff_monomial(x)]
S14 = sp.solve(eqN + eqG, [a1, b1, c1], dict=True)
check(14, len(S14) == 1, f'전수(연립 해): (a, b, c) = {S14}')
ff14 = f14.subs(S14[0])
check(14, sp.expand(ff14 - ((x + 1)**2 * (x - 5) + 4)) == 0, 'f(x) = (x+1)²(x−5)+4 = x³−3x²−9x−1')
ans14 = sp.limit((ff14.subs(x, x - 1) - 4) / x**2, x, 0)
check(14, ans14 == -6, f'k = {ans14}')
check(14, sp.simplify(ff14 + ff14.subs(x, 2 - x)).is_number, f'f(x)+f(2−x) = {sp.simplify(ff14 + ff14.subs(x, 2 - x))} (일정)')
ans_ok(14, ans14)
# 오답: 선대칭(f′(1)=0)으로 읽음
eqL = [sp.diff(f14, x).subs(x, 1)] + eqG
SL = sp.solve(eqL, [a1, b1, c1], dict=True)
w14a = sp.limit((f14.subs(SL[0]).subs(x, x - 1) - 4) / x**2, x, 0)
w14b = -5    # f(x−1)−4 = x²(x−r), r=5 (단순근을 옮기지 않음)
check(14, len(SL) == 1 and w14a == -3, f'선대칭 오독: f = {sp.expand(f14.subs(SL[0]))}, k = {w14a}')
wrong_in(14, [w14a, w14b], '선대칭 오독 −3 · 단순근 이동 누락 −5')
# 빼 보기
fam = []
for r_ in (3, 4, 5, 6, 7):
    fr = (x + 1)**2 * (x - r_) + 4
    fam.append(sp.limit((fr.subs(x, x - 1) - 4) / x**2, x, 0))
ablation(14, '(나) 삭제', fam, ans14, 'f(x)−4=(x+1)²(x−r)의 r 미정')
famG = [sp.limit((((x - 1)**3 + bb * (x - 1) + cc).subs(x, x - 1) - 4) / x**2, x, 0) for bb, cc in ((0, 0), (-3, 1))]
ablation(14, '(가) 삭제', None, ans14, undef=f'점대칭 삼차함수 (x−1)³+b(x−1)+c 중 극한이 존재하지 않는 것이 있어 k가 정의되지 않음(예: b=0,c=0 → {famG[0]})')
# 원문 D45: f−2=(x+2)²(x−r), 극소점 4 → r=7, f(8)=102
fo14 = (x + 2)**2 * (x - 7) + 2
check(14, sp.diff(fo14, x).subs(x, 4) == 0 and fo14.subs(x, 8) == orig_ans('D45'), f'원문 D45: f(8) = {fo14.subs(x, 8)} = 원문 답 {orig_ans("D45")}')

# ================= 15번 (I73 예상밖 1: 3x−k, 극값을 갖지 않음, 원문 (나), g(4)의 값이 될 수 있는 15 이하 자연수의 개수) =================
w1 = lambda tt: abs(tt * (tt - 1)) + tt * (tt - 1)
w2 = lambda tt: abs((tt - 1) * (tt + 2)) - (tt - 1) * (tt + 2)


def make_g(kv, pv, m=3):
    """g = m x − k (x≤k), f = u³+pu²+m u+(m−1)k (u=x−k): 이음점에서 값·미분계수 일치"""
    fx = (x - kv)**3 + pv * (x - kv)**2 + m * (x - kv) + (m - 1) * kv
    return sp.Piecewise((m * x - kv, x <= kv), (fx, True)), fx


def no_extremum(kv, pv, m=3):
    """f′ = 3u²+2pu+m 가 u>0에서 부호를 바꾸지 않음(+ 쪽) ⇔ g가 극값을 갖지 않음(직선 쪽 기울기 m>0)"""
    fp = 3 * u**2 + 2 * pv * u + m
    rts = [r_ for r_ in sp.Poly(fp, u).real_roots() if r_ > 0]
    # 부호가 바뀌는 근(홀수 중복)이 있으면 극값
    for r_ in set(rts):
        if rts.count(r_) % 2 == 1:
            return False
    return True


def cond_N(kv, pv, which=(1, 2), m=3, X=None):
    """(나)의 두 적분 부등식: 누적 적분 Φ(x)의 최솟값 ≥ 0. Φ는 가중치·g의 곱의 적분이라 조각마다 정확 적분"""
    gg, fx = make_g(kv, pv, m)
    res = True
    if 1 in which:
        # Φ1(x) = ∫_0^x g w1: w1=0 on [0,1]. Φ1 ≥ 0 ⇔ 모든 x>1: ∫_1^x 2t(t−1)g ≥0, 모든 x<0: −∫_x^0 2t(t−1)g ≥0
        for xx in [R(i, 8) for i in range(-40, 0)] + [R(i, 8) for i in range(9, 81)]:
            lo, hi = (0, xx) if xx > 0 else (xx, 0)
            pts = sorted(set([lo, hi] + [z for z in (0, 1, kv) if lo < z < hi]))
            val = 0
            for a_, b_ in zip(pts[:-1], pts[1:]):
                mid = (a_ + b_) / 2
                gexpr = (m * t - kv) if mid <= kv else fx.subs(x, t)
                wexpr = 0 if 0 <= mid <= 1 else 2 * t * (t - 1)
                val += sp.integrate(sp.expand(gexpr * wexpr), (t, a_, b_))
            if xx < 0:
                val = -val
            if val < 0:
                res = False; break
    if res and 2 in which:
        for xx in [R(i, 8) for i in range(-40, 24)]:
            lo, hi = (xx, 3) if xx < 3 else (3, xx)
            pts = sorted(set([lo, hi] + [z for z in (-2, 1, kv) if lo < z < hi]))
            val = 0
            for a_, b_ in zip(pts[:-1], pts[1:]):
                mid = (a_ + b_) / 2
                gexpr = (m * t - kv) if mid <= kv else fx.subs(x, t)
                wexpr = -2 * (t - 1) * (t + 2) if -2 < mid < 1 else 0
                val += sp.integrate(sp.expand(gexpr * wexpr), (t, a_, b_))
            if xx < 3:
                val = -val
            if val < 0:
                res = False; break
    return res


def g4(kv, pv, m=3):
    return (m * 4 - kv) if 4 <= kv else ((4 - kv)**3 + pv * (4 - kv)**2 + m * (4 - kv) + (m - 1) * kv)


# (나) → g(1)=0: k 격자 전수 (p=0으로 f를 고정해도 판정은 k에서 갈림)
kgrid = [R(i, 4) for i in range(0, 41)]       # k ∈ [0, 10]
okk = [kv for kv in kgrid if no_extremum(kv, 0) and cond_N(kv, 0)]
check(15, okk == [3], f'k 격자 전수([0,10], 간격 1/4, p=0): (가)(나)를 만족시키는 k = {okk}')
# k=3에서 p의 범위: no_extremum ⇔ p ≥ −3
pgrid = [R(i, 4) for i in range(-40, 41)]     # p ∈ [−10, 10]
okp = [pv for pv in pgrid if no_extremum(3, pv)]
check(15, min(okp) == -3 and okp == [pv for pv in pgrid if pv >= -3], f'k=3: 극값이 없는 p = [−3, ∞) (격자 최솟값 {min(okp)}, 위쪽 제한 없음)')
check(15, all(cond_N(3, pv) for pv in (-3, 0, 5)), 'k=3, p=−3·0·5에서 (나) 성립')
check(15, sp.factor(3 * u**2 - 6 * u + 3) == 3 * (u - 1)**2, 'p=−3: f′=3(u−1)² ≥ 0 (극값 없음, 포함)')
vals15 = sorted(set(int(g4(3, pv)) for pv in range(-3, 40) if 1 <= g4(3, pv) <= 15))
check(15, vals15 == list(range(7, 16)), f'g(4)=10+p, p≥−3 → 15 이하 자연수 {vals15}')
ans15 = len(vals15)
ans_ok(15, ans15)
w15a = len([v for v in range(1, 16) if v >= 10])                 # p ≥ 0만
w15b = len([v for v in range(1, 16) if 7 <= v <= 13])            # 판별식 −3 ≤ p ≤ 3
w15c = len([v for v in range(1, 16) if v > 7])                   # p > −3
wrong_in(15, [w15a, w15b, w15c], 'p≥0만 6 · 판별식 양쪽 7 · 경계 제외 8')


def count15(pairs):
    """(k, p) 표본에서 g(4)가 될 수 있는 15 이하 자연수 — g(4)는 p에 대해 연속이라 p 구간의 끝값으로 범위를 셈"""
    S = set()
    for kv, plo in pairs:
        lo = g4(kv, plo)
        if 4 <= kv:
            vs = [lo]
        else:
            vs = [lo + j for j in range(0, 60)]   # p를 올리면 g(4)=f(4)가 (4−k)²p만큼 증가(연속) — 정수 단위 표본
            vs = [sp.nsimplify(lo) + sp.Rational(j, 1) for j in range(0, 60)]
        for v in vs:
            if v.is_integer and 1 <= v <= 15:
                S.add(int(v))
        # 연속 범위 [lo, ∞)의 자연수
        if kv < 4:
            S |= set(range(max(1, int(sp.ceiling(lo))), 16))
    return len(S)


# 빼 보기: (나) 첫째 식 삭제 → 영점 z ≥ 1, k = 3z ≥ 3 (k=4 이상이면 g(4)=12−k)
kk1 = [kv for kv in [R(i, 2) for i in range(0, 25)] if no_extremum(kv, -3) and cond_N(kv, -3, which=(2,))]
c1 = count15([(kv, -3) for kv in kk1])
ablation(15, '(나) 첫째 식 삭제', [c1], ans15, f'k 후보 {kk1[:4]}…')
kk2 = [kv for kv in [R(i, 4) for i in range(0, 17)] if no_extremum(kv, -3) and cond_N(kv, -3, which=(1,))]
c2 = count15([(kv, -3) for kv in kk2])
ablation(15, '(나) 둘째 식 삭제', [c2], ans15, f'k 후보 {kk2[:5]}…')
# '극값을 갖지 않는다' 삭제(미분가능만): k=3이어도 p 제한 없음 → g(4)=10+p 모든 값
ablation(15, "(가) '극값을 갖지 않는다' 삭제", [15], ans15, 'k=3에서 p 제한이 없어 1–15 모두')
# 'k≥0' 삭제: k<0이면 g(k)=2k<0이라 g(1)=f(1)=0인 경우가 생김 — k=−1/2, −1에서 (가)(나)를 만족시키는 p를 찾아 g(4)
extra = []
for kv in (R(-1, 2), -1, -2):
    # f(1)=0: (1−k)³+p(1−k)²+3(1−k)+2k=0 → p
    pv = sp.solve(sp.Eq((1 - kv)**3 + sp.Symbol('P') * (1 - kv)**2 + 3 * (1 - kv) + 2 * kv, 0), sp.Symbol('P'))[0]
    if no_extremum(kv, pv) and cond_N(kv, pv):
        extra.append((kv, pv, g4(kv, pv)))
print('   15 k<0 해(k, p, g(4)):', extra)
cK = len(set(vals15) | {int(v) for _, _, v in extra if v.is_integer and 1 <= v <= 15})
ablation(15, "'k≥0' 삭제", [cK] if extra else [ans15], ans15, f'k<0인 해 {[(e[0], e[2]) for e in extra]}')
# 원문 I73: 2x−k, g(1)=0 → k=2, p ≥ −√6, g(3) 최솟값 5−√6
okk_o = [kv for kv in kgrid if no_extremum(kv, 0, m=2) and cond_N(kv, 0, m=2)]
pmin = sp.solve(sp.Eq(p**2, 6), p)
check(15, okk_o == [2] and min(pmin) == -sp.sqrt(6) and orig_ans('I73') == '5-\\sqrt6', f'원문 I73: k = {okk_o}, p ≥ −√6, g(3)=5+p 최솟값 5−√6 = 원문 답 {orig_ans("I73")}')

# ================= 16번 (M58 후보_순위 2: 자연수 p, q ≤ 29, (나) −k≤f≤k의 k 최솟값이 같음) =================
def maxabs(fx, a, b):
    pts = [sp.Integer(a), sp.Integer(b)] + [z for z in sp.solve(sp.diff(fx, x), x) if a < z < b]
    return max(abs(fx.subs(x, P)) for P in pts)


def condA(pv, qv):
    """|f|의 극점 개수 5 ⇔ f=0이 서로 다른 세 실근(직접: f의 극점 2개 + 단순근 3개)"""
    fx = x**3 - 3 * pv * x**2 + qv
    rts = sp.Poly(fx, x).real_roots()
    return len(set(rts)) == 3


def condB(pv, qv):
    fx = x**3 - 3 * pv * x**2 + qv
    return maxabs(fx, -1, 1) == maxabs(fx, -2, 2)


sol16 = [(pv, qv) for pv in range(1, 41) for qv in range(1, 30) if condA(pv, qv) and condB(pv, qv)]
ans16 = len(sol16)
check(16, ans16 == 24 and sorted(set(pv for pv, _ in sol16)) == [2, 3, 4], f'전수(1≤p≤40, 1≤q≤29): 순서쌍 {ans16}개, p ∈ {sorted(set(pv for pv, _ in sol16))}')
check(16, all(qv >= 6 * pv + 4 for pv, qv in sol16) and all((pv, qv) in sol16 for pv in range(2, 5) for qv in range(6 * pv + 4, 30)), '해집합 = {6p+4 ≤ q ≤ 29}')
# |f|의 극점 개수 직접 확인 (한 점 표본)
fx_s = x**3 - 6 * x**2 + 20
ext = [z for z in sp.solve(sp.diff(fx_s, x), x)] + list(sp.Poly(fx_s, x).real_roots())
check(16, len(set(ext)) == 5, '(p,q)=(2,20): |f|의 극점 = f′=0의 2개 + 단순근 3개 = 5')
ans_ok(16, ans16)
w16a = len([1 for pv, qv in sol16 if pv <= 3])               # p=4 누락
w16b = len([1 for pv, qv in sol16 if qv != 6 * pv + 4])     # 등호 제외
wrong_in(16, [w16a, w16b], 'p=4 누락 22 · 등호 제외 21')
# 빼 보기
nA = len([1 for pv in range(1, 41) for qv in range(1, 30) if condB(pv, qv)])
ablation(16, '(가) 삭제', [nA], ans16)
nB = len([1 for pv in range(1, 41) for qv in range(1, 30) if condA(pv, qv)])
ablation(16, '(나) 삭제', [nB], ans16, '1≤p≤40 표본')
# 원문 M58: p, q ≤ 25 → 14
no = len([1 for pv in range(1, 26) for qv in range(1, 26) if condA(pv, qv) and condB(pv, qv)])
check(16, no == orig_ans('M58') == 14, f'원문 M58: {no} = 원문 답 {orig_ans("M58")}')

ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
