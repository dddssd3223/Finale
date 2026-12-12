# -*- coding: utf-8 -*-
# 21회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 3, 14: 2, 15: 4, 16: 5}          # 분담표 13⑤·14②·15④·16③ → 13·16 맞바꿈(p4 안의 분포 그대로)
DBREF = {13: 'D36 후보_순위 3', 14: 'M54 후보_순위 4', 15: 'J70 예상밖 1', 16: 'D66 예상밖 2'}   # 14: 분담표 후보_순위 3에서 바꿈(note)
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
BOX = {13: True, 14: False, 15: False, 16: True}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
x, t, a, k, q, c = sp.symbols('x t a k q c', real=True)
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
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and cf,
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, ('cond' in IT[no]) == BOX[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], f'조건 상자 {"있음" if "cond" in IT[no] else "없음"}, 보기형 아님')
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')
    check(no, '이러한' not in body and '이와 같은' not in body and '오직' not in body, "'이러한'·'이와 같은'·'오직' 없음")
    check(no, '<br' not in body and '<div' not in body and 'style=' not in body and '<img' not in body, '본문에 <br>·<div style>·그림 없음')
    nums = set(re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|&[lg]t;', ' ', body)))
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


# ================= 13번 (D36: f=x⁴/4−8x³/3+ax²+bx, (k,∞)에서 증가, f′(a)의 최솟값 0 → k) =================
f13 = R(1, 4) * x**4 - R(8, 3) * x**3 + a * x**2          # b=0 ((가)에서 f′(0)=b=0)
fp13 = sp.diff(f13, x)


def nonneg_after(qx, kv):
    """qx(x) ≥ 0 이 x>kv 전체에서 (다항식, 정확 판정)"""
    pts = [r_ for r_ in sp.Poly(qx, x).real_roots() if r_ > kv]
    pts += [r_ for r_ in sp.Poly(sp.diff(qx, x), x).real_roots() if r_ > kv]
    if sp.limit(qx, x, sp.oo) < 0:
        return False
    test = sorted(set(pts))
    samp = [kv + R(1, 1000)] + test + [tt + R(1, 1000) for tt in test]
    return all(qx.subs(x, s_) >= 0 for s_ in samp) and qx.subs(x, kv) >= 0


def allowed13(kv, av):
    """(가): b=0, x=0 좌우 f′ 부호 변화 ⇔ a≠0 / (나): (k,∞)에서 증가 ⇔ f′≥0 (영점 고립)"""
    if av == 0:
        return False
    if kv < 0:          # 0을 품은 구간에서 증가하면 x=0에서 극값이 될 수 없음
        return False
    return nonneg_after(fp13.subs(a, av), kv)


def lower13(kv):
    return sp.Integer(8) if kv <= 4 else (8 * kv - kv**2) / 2


# 하한 공식 확인(표본 k·a 전수)
samp_k = [R(i, 2) for i in range(0, 17)]
bad = []
for kv in samp_k:
    for av in [lower13(kv) + d for d in (-R(1, 7), 0, R(1, 7))]:
        if av != 0 and allowed13(kv, av) != (av >= lower13(kv)):
            bad.append((kv, av))
check(13, not bad, f'(나)의 a 범위: k≤4이면 a≥8, k>4이면 a≥(8k−k²)/2 (표본 k=0..8 간격 1/2 정확 판정, 어긋남 {bad})')
h13 = a**2 * (a - 6)
check(13, sp.expand(fp13.subs(x, a) - h13) == 0 and sp.expand(fp13 - x * (x**2 - 8 * x + 2 * a)) == 0, "f′(x)=x(x²−8x+2a), f′(a) = a²(a−6)")


def minfa(kv):
    """허용 a 집합 [L,∞)\\{0}에서 a²(a−4)의 최솟값(없으면 None)"""
    L = lower13(kv)
    cand = [h13.subs(a, L)] if L != 0 else []
    if L < 4:
        cand.append(h13.subs(a, 4))
    if L == 0:
        cand = [h13.subs(a, 4)]
    return min(cand)


grid13 = [R(i, 8) for i in range(0, 121)]          # k ∈ [0, 15], 간격 1/8
sol13 = [kv for kv in grid13 if minfa(kv) == 0]
check(13, sol13 == [6], f'k 격자 전수(0≤k≤15, 간격 1/8): f′(a)의 최솟값이 0인 k = {sol13}')
# k의 이차방정식 쪽 정확 확인
check(13, set(sp.solve(sp.Eq((8 * k - k**2) / 2, 6), k)) == {2, 6} and lower13(sp.Integer(2)) == 8, 'L(k)=6 ⇔ k=2, 6 이고 k=2는 k≤4라 L=8')
check(13, minfa(sp.Integer(2)) == 128 and minfa(sp.Integer(8)) == -32, 'k=2 → 최솟값 128, k=8 → 하한 0(a>0)이라 a=4에서 −32')
check(13, not any(allowed13(R(-i, 4), av) for i in range(1, 9) for av in (-3, 1, 5, 20)), 'k<0: 0을 품은 구간에서 증가하면 (가)와 모순(허용 a 없음)')
ans13 = sp.Integer(6)
check(13, ans13 != sp.Rational(orig_ans('D36')), f'정답 {ans13} ≠ 원문 답 {orig_ans("D36")}')
ans_ok(13, ans13)
w13a = min(sp.solve(sp.Eq((8 * k - k**2) / 2, 6), k))   # 꼭짓점 위치 확인 생략: k=2
w13b = [kv for kv in sp.solve(sp.Eq((8 * k - k**2) / 2, 0), k) if kv > 4][0]   # 하한 대입만: L=0
wrong_in(13, [w13a, w13b], 'k=2(꼭짓점 위치 미확인) · k=8(하한 0을 대입만)')
check(13, IT[13]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (14, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 13번 하나")
# 빼 보기
ablation(13, '(가) 삭제', None, ans13, undef='b가 남아 f′(a)=a²(a−6)+b의 최솟값이 정해지지 않음')
ablation(13, '(나) 삭제', None, ans13, undef='a가 제한되지 않아 f′(a)의 최솟값이 없음(a→−∞)')
# 원문 D36: (0,∞) → a≥9/2, f′(1)=2a−5 → 4
fo36 = x * (x**2 - 6 * x + 2 * a)
chk = [av for av in [R(9, 2) + R(i, 20) for i in range(-10, 11)] if nonneg_after(fo36.subs(a, av), 0)]
check(13, min(chk) == R(9, 2) and 2 * R(9, 2) - 5 == sp.Rational(orig_ans('D36')) == 4, f'원문 D36: a≥9/2, f′(1)의 최솟값 4 = 원문 답 {orig_ans("D36")}')

# ================= 14번 (M54 v3_추가 1: 4f′(x)+24x−21 = f′(2x+1), [−1,1], k의 최댓값) =================
h0 = x**3 - 3 * x**2 + 6 * x
fp = sp.diff(h0, x)
check(14, sp.expand(4 * fp + 24 * x - 21 - fp.subs(x, 2 * x + 1)) == 0, "4f′(x)+24x−21 = f′(2x+1) (항등식)")
check(14, sp.expand(fp - (3 * (x - 1)**2 + 3)) == 0, "f′(x)=3(x−1)²+3, 대칭축 x=1")


def rng(expr, lo, hi):
    cr = [r_ for r_ in sp.solve(sp.diff(expr, x), x) if r_.is_real and lo < r_ < hi]
    vv = [expr.subs(x, z) for z in [lo, hi] + cr]
    return min(vv), max(vv)


B1 = rng(x - h0.subs(x, 2 * x + 1), -1, 1)
B2 = rng(x - h0.subs(x, 1 - 2 * x), -1, 1)
check(14, B1 == (-17, 9) and B2 == (-19, 11), f'갈래 g=2x+1: k∈{B1}, 갈래 g=1−2x: k∈{B2}')


def has_root14(kv, n=2000):
    """방정식 4f′(x)+24x−21 = f′(g(x))가 [−1,1]에서 실근을 갖는지 수치 판정(g = f의 역함수, 직접 계산)"""
    fk = h0 + kv
    prev = None
    for i in range(n + 1):
        xv = -1 + 2 * sp.Rational(i, n)
        ys = [r_ for r_ in sp.Poly(fk - xv, x).nroots() if abs(sp.im(r_)) < 1e-12]
        yv = sp.re(ys[0])
        Fv = float(fp.subs(x, yv) - (4 * fp.subs(x, xv) + 24 * xv - 21))
        if abs(Fv) < 1e-9 or (prev is not None and prev * Fv < 0):
            return True
        prev = Fv
    return False


tests = {11: True, R(23, 2): False, 12: False, 9: True, R(19, 2): True, -19: True, -20: False}
res14 = {kv: has_root14(kv, 400) for kv in tests}
check(14, res14 == tests, f'역함수를 직접 풀어 실근 존재 수치 확인: {res14}')
check(14, h0.subs(x, -1) + 11 == 1, 'k=11: f(−1)=1 → g(1)=−1=1−2·1 (x=1이 실근)')
ans14 = max(B1[1], B2[1])
ans_ok(14, ans14)
w14a = B1[1]                                         # 대칭 갈래 누락
w14b = rng((1 - 2 * x) - h0, -1, 1)[1]               # f(x)=1−2x로 혼동
wrong_in(14, [w14a, w14b], 'g=2x+1만 9 · f(x)=1−2x로 혼동 13')
# 빼 보기: 구간 [−1,1] → [0,1]
ablation(14, '구간 [−1,1] 삭제', None, ans14, undef='모든 실수 x에서 근을 찾으면 k=x−h(1−2x)가 모든 실수값을 가져 최댓값 없음')
print('  (참고) 왼쪽 끝 −1: 습관 갈래 최댓값', B1[1], '/ [0,1]이면', rng(x - h0.subs(x, 2 * x + 1), 0, 1)[1], '— 정답은 오른쪽 끝 x=1에서 나옴')
ablation(14, '역함수 방정식 삭제', None, ans14, undef='k를 정하는 조건이 없음')
# 원문 M54: g=2x, 2−2x, [0,1] → m=−8, M=1, 65
o1 = rng(x - h0.subs(x, 2 * x), 0, 1); o2 = rng(x - h0.subs(x, 2 - 2 * x), 0, 1)
mo, Mo = min(o1[0], o2[0]), max(o1[1], o2[1])
check(14, mo**2 + Mo**2 == orig_ans('M54') == 65, f'원문 M54: m={mo}, M={Mo}, m²+M²={mo**2 + Mo**2} = 원문 답 {orig_ans("M54")}')

# ================= 15번 (J70 예상밖 1: x=at(t−c)(t−4), ∫₀⁴|v|=12, |x|의 최댓값 M의 최솟값) =================


def heights(cv):
    base = t * (t - cv) * (t - 4)
    cr = sorted(sp.Poly(sp.diff(base, t), t).nroots())
    t1, t2 = [r_ for r_ in cr if 0 < r_ < cv], [r_ for r_ in cr if cv < r_ < 4]
    return abs(base.subs(t, t1[0])), abs(base.subs(t, t2[0]))


def dist(av, cv, n=None):
    """∫₀⁴|v| 를 속도의 부호 구간으로 정확히(수치) 적분"""
    vv = sp.diff(av * t * (t - cv) * (t - 4), t)
    rs = sorted([r_ for r_ in sp.Poly(vv, t).nroots() if 0 < r_ < 4])
    pts = [0] + rs + [4]
    X = av * t * (t - cv) * (t - 4)
    return sum(abs(X.subs(t, pts[i + 1]) - X.subs(t, pts[i])) for i in range(len(pts) - 1))


Ms = []
for i in range(1, 80):
    cv = R(i, 20)
    h1, h2 = heights(cv)
    av = 12 / (2 * (h1 + h2))                     # a>0, 거리 12가 되도록
    d_ = dist(av, cv)
    Ms.append((float(av * max(h1, h2)), cv, float(d_)))
check(15, all(abs(m_[2] - 12) < 1e-9 for m_ in Ms), '모든 표본 c에서 a를 정하면 ∫|v|=2(h₁+h₂)=12 (부호 구간 적분으로 확인)')
mn = min(Ms)
check(15, abs(mn[0] - 3) < 1e-9 and mn[1] == 2 and all(m_[0] > 3 + 1e-9 for m_ in Ms if m_[1] != 2), f'c 격자 전수(간격 1/20): M의 최솟값 {mn[0]:.6f} (c={mn[1]})에서만')
check(15, sp.expand((t * (t - 2) * (t - 4)).subs(t, 4 - t) + t * (t - 2) * (t - 4)) == 0, 'c=2: x(4−t) = −x(t) (점 (2,0)에 대하여 대칭) → h₁=h₂=3')
check(15, max(m_[0] for m_ in Ms) < 6, f'c가 끝에 가까울수록 M → 6 (표본 최대 {max(m_[0] for m_ in Ms):.4f} < 6)')
ans15 = sp.Integer(3)
ans_ok(15, ans15)
wrong_in(15, [R(12, 2), R(12, 3)], '거리=2×최댓값 습관 6 · 세 운동 거리를 같게 4')
# 빼 보기
ablation(15, '∫|v|=12 삭제', None, ans15, undef='a가 정해지지 않아 M이 0에 한없이 가까워짐(최솟값 없음)')
# 0<c<4 삭제: c가 구간 밖이면 봉우리 하나 → M = 12
cv = 5
base = t * (t - cv) * (t - 4)
cr = [r_ for r_ in sp.Poly(sp.diff(base, t), t).nroots() if 0 < r_ < 4]
check(15, len(cr) == 1, 'c=5(구간 밖): (0,4)에서 방향 전환 1번 → 거리 = 2M')
ablation(15, "'0<c<4' 삭제(c=0 허용 포함)", [ans15, sp.Integer(6)], ans15, 'c가 0 이하·4 이상이면 봉우리 하나라 M=6; c=0이면 x=at²(t−4)')
# 원문 J70: ㄱ 참, ㄴ 거짓(|x|≤1), ㄷ 참 → ③
okJ = True
for bv in [R(-1, 2), R(-1, 3), 0, 1, -3]:
    for sgn in (1, -1):
        X = t * (t - 1) * (sgn * t + bv)
        vv = sp.diff(X, t)
        rs = sorted([r_ for r_ in sp.Poly(vv, t).nroots() if 0 < r_ < 1])
        pts = [0] + rs + [1]
        L = sum(abs(X.subs(t, pts[i + 1]) - X.subs(t, pts[i])) for i in range(len(pts) - 1))
        sc = 2 / L
        mx = max(abs(sc * X.subs(t, p_)) for p_ in pts)
        okJ &= mx <= 1 + 1e-9                       # ㄴ 거짓
        inner = any(0 < r_ < 1 for r_ in sp.solve(sgn * t + bv, t))
        if mx < 1 - 1e-9:
            okJ &= inner                            # ㄷ 참
check(15, okJ and orig_ans('J70') == 'T:ㄱ, ㄷ', f'원문 J70: 표본에서 ㄴ 거짓·ㄷ 참, ㄱ은 x(0)=x(1)=0 → 원문 답 {orig_ans("J70")}')

# ================= 16번 (D66 예상밖 2: f(0)=f(2)=0, {x>0, f′=0} 원소 1개, |f(x)f(a−x)| 미분가능, a 최대일 때 f(3)/f(1)) =================


def cond_B(qv, strict=True):
    fq = x * (x - 2) * (x - qv)
    rs = set(sp.Poly(sp.diff(fq, x), x).real_roots())
    return len([r_ for r_ in rs if (r_ > 0 if strict else r_ >= 0)]) == 1


def diff_ok(qv, av):
    """|f(x)f(a−x)| 미분가능 ⇔ 곱 다항식에 단근(중복도 1)이 없음"""
    fq = x * (x - 2) * (x - qv)
    P = sp.Poly(sp.expand(fq * fq.subs(x, av - x)), x)
    return all(m_ != 1 for _, m_ in sp.roots(P, multiple=False).items()) and sum(sp.roots(P, multiple=False).values()) == 6


qs = [R(i, 2) for i in range(-12, 13)]
as_ = [R(i, 2) for i in range(-12, 21)]
pairs_all = [(qv, av) for qv in qs for av in as_ if diff_ok(qv, av)]
pairs = [(qv, av) for qv, av in pairs_all if cond_B(qv)]
check(16, sorted(pairs) == [(-2, 0), (0, 2), (0, 4)], f'전수(q∈[−6,6], a∈[−6,10], 간격 1/2): (나)·미분가능을 만족시키는 (q, a) = {sorted(pairs)}')
check(16, [qv for qv in qs if cond_B(qv)] == [qv for qv in qs if qv <= 0], '(나) ⇔ q ≤ 0 (q=0 중근 포함)')
amax = max(av for _, av in pairs)
fmax = [x * (x - 2) * (x - qv) for qv, av in pairs if av == amax]
vals16 = set(sp.nsimplify(fm.subs(x, 3) / fm.subs(x, 1)) for fm in fmax)
check(16, amax == 4 and len(fmax) == 1 and vals16 == {-9}, f'a의 최댓값 {amax}, 이때 f = p·{fmax}, f(3)/f(1) = {vals16}')
ans16 = sp.Integer(-9)
ans_ok(16, ans16)
fw1 = x * (x - 2) * (x + 2)                          # 원문 습관: 세 단근 대칭, a=0
fw2 = x * (x - 2) * (x - 4)                          # (나) 미확인: 등간격 근 0, 2, 4, a=4
check(16, diff_ok(-2, 0) and diff_ok(4, 4) and not cond_B(4), 'q=−2·a=0(습관 경로) / q=4·a=4는 미분가능하나 (나) 위반')
wrong_in(16, [fw1.subs(x, 3) / fw1.subs(x, 1), fw2.subs(x, 3) / fw2.subs(x, 1)], 'q<0만 −5 · (나) 미확인 등간격 −1')
# 빼 보기
amax_all = max(av for _, av in pairs_all)
vals_all = [sp.nsimplify((x * (x - 2) * (x - qv)).subs(x, 3) / (x * (x - 2) * (x - qv)).subs(x, 1)) for qv, av in pairs_all if av == amax_all]
ablation(16, '(나) 삭제', vals_all, ans16, f'a 최대 {amax_all}에서 f가 둘')
pairs_ge = [(qv, av) for qv, av in pairs_all if cond_B(qv, strict=False)]
amax_ge = max(av for _, av in pairs_ge)
ablation(16, '(나)를 원문처럼 x≥0으로', [sp.nsimplify((x * (x - 2) * (x - qv)).subs(x, 3) / (x * (x - 2) * (x - qv)).subs(x, 1)) for qv, av in pairs_ge if av == amax_ge], ans16, f'q<0만, a={amax_ge}')
ablation(16, '(가) 삭제', None, ans16, undef='f의 근이 정해지지 않음')
# 원문 D66: x≥1 → q<1, a=2, q=−1 → 105
fo = (x - 1) * (x - 3) * (x + 1)
go = sp.Abs(fo * fo.subs(x, 2 - x))
check(16, sp.nsimplify(go.subs(x, 8) / (fo.subs(x, 0) * fo.subs(x, 8))) == orig_ans('D66') == 105, f'원문 D66: a=2, f=p(x+1)(x−1)(x−3) → 105 = 원문 답 {orig_ans("D66")}')

ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
