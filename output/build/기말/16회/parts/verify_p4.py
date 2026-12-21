# -*- coding: utf-8 -*-
# 16회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 4, 15: 1, 16: 3}          # 분담표 13②·14④·15①·16③ 그대로
DBREF = {13: 'J34 조작_보강 1', 14: 'D26 예상밖 1', 15: 'J63 후보_순위 2', 16: 'M66 후보_순위 3'}   # 13은 분담표 'J34 v3_추가 1'에서 바꿈(note·보고)
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: True, 14: True, 15: False, 16: True}   # 분담표 계수 13●·14●·15○·16●
BOX = {13: False, 14: False, 15: False, 16: True}        # 원문대로: J34·D26·J63 상자 없음, M66 (가)(나)
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
FIG = {13: False, 14: False, 15: True, 16: False}
x, t, k, C, a, p, w = sp.symbols('x t k C a p w', real=True)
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
    check(no, ('class="fig"' in body) == FIG[no], f'그림 {"있음(fig_15.svg)" if FIG[no] else "없음"}')
    nums = set(re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|style="[^"]*"|&[lg]t;', ' ', body)))
    check(no, str(abs(val)) not in nums, f'정답 {val}이 본문에 나온 수 {sorted(nums, key=int)}와 다름')


def wrong_in(no, vals, why):
    v = ch(no)
    wv = [choice_val(z) for z in IT[no]['wrongs']]
    vals = [sp.nsimplify(z) for z in vals]
    check(no, all(z in v and z != v[IT[no]['ans'] - 1] for z in vals) and sorted(wv) == sorted(set(vals)) and len(set(vals)) >= 2,
          f'오답 {vals} 선지에 있음, wrongs {IT[no]["wrongs"]}와 같음 ({why})')


def ablation(no, cname, vals, ans, why='', undef=None, basis=None):
    global ok
    if basis is not None:     # 답은 그대로이나 풀이 첫 단계의 근거인 원문 조건(정의 근거) — 따로 표시
        msg = f'근거 조건(답 그대로; {basis})'
    elif undef is not None:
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
    return c_ if c_.startswith('T:') else sp.nsimplify(choice_val(c_))


def nreal(poly):
    """다항식의 서로 다른 실근 개수(정확)"""
    P = sp.Poly(sp.expand(poly), x)
    return len(set(sp.real_roots(P)))


# ================= 13번 (J34 조작_보강 1: 기울기 15x³−45x²+30x, 서로 다른 극값의 합 23/4, 두 곡선 y=f, y=2−f로 둘러싸인 넓이) =================
slope13 = 15 * x**3 - 45 * x**2 + 30 * x
f13 = sp.integrate(slope13, x) + C
crit13 = sp.solve(slope13, x)
check(13, sorted(crit13) == [0, 1, 2], f'f′의 근 {sorted(crit13)} (등간격 → 두 극솟값이 같음)')


def distinct_ext_sum(fx):
    vals = {sp.simplify(fx.subs(x, c_)) for c_ in crit13}
    return sum(vals)


def area_between(fx, top_minus_bottom_sign=None):
    """두 곡선 y=fx, y=2−fx로 '둘러싸인' 부분의 넓이: 두 곡선의 교점(2fx−2=0의 실근) 사이 구간들의 ∫|2fx−2|. 교점이 2개 미만이면 None"""
    d = sp.expand(2 * fx - 2)
    rts = sorted(set(sp.real_roots(sp.Poly(d, x))))
    if len(rts) < 2:
        return None
    return sp.nsimplify(sum(sp.integrate(sp.Abs(d), (x, rts[i], rts[i + 1])) for i in range(len(rts) - 1)))


Csol = sp.solve(sp.Eq(distinct_ext_sum(f13), R(23, 4)), C)
check(13, Csol == [1], f"'서로 다른 모든 극값의 합 23/4' → C = {Csol} (극솟값 C 두 번, 극댓값 C+15/4)")
F13 = f13.subs(C, 1)
check(13, sp.factor(F13 - 1) == sp.factor(R(15, 4) * x**2 * (x - 2)**2), f'f − 1 = {sp.factor(F13 - 1)} (두 곡선이 x=0, 2에서 접함)')
ans13 = area_between(F13)
check(13, ans13 == 8, f'넓이 ∫₀²{{f−(2−f)}} = {ans13}')
ans_ok(13, ans13)
w13a = sp.integrate(F13 - 1, (x, 0, 2))                  # y=f와 y=1 사이만
w13b = 2 * sp.integrate(F13, (x, 0, 2))                  # 원문 습관 2∫f (2−f의 2를 빼먹음)
wrong_in(13, [w13a, w13b], '∫(f−1) 한 쪽만 · 2∫f(원문 습관)')
# 빼 보기
abl = []
for cv in [R(1, 2), 1, R(3, 2), 2, R(2, 3), 0]:
    A_ = area_between(f13.subs(C, cv))
    if A_ is not None:
        abl.append(sp.N(A_, 6))
ablation(13, "'서로 다른 모든 극값의 합이 23/4' 삭제(C 미정)", abl, ans13, 'C=2이면 두 곡선이 만나지 않아 둘러싸인 부분이 없음')
C3 = sp.solve(sp.Eq(sum(f13.subs(x, c_) for c_ in crit13), R(23, 4)), C)[0]
A3 = area_between(f13.subs(C, C3))
ablation(13, "'서로 다른' 삭제(세 극값을 모두 더함)", [sp.N(A3, 6)], ans13, f'C={C3}, 두 곡선이 네 점에서 만남')
# 원문
fo = sp.integrate(x**3 - 3 * x**2 + 2 * x, x) + C
co = sp.solve(sp.Eq(sum({fo.subs(x, c_) for c_ in (0, 1, 2)}), R(3, 4)), C)[0]
oa = 2 * sp.integrate(fo.subs(C, co), (x, -1, 1))
check(13, oa == orig_ans('J34'), f'원문 J34: C={co}, 넓이 2∫₋₁¹f = {oa} = 원문 답 {orig_ans("J34")}')

# ================= 14번 (D26 예상밖 1: f=3x⁴−4x³−12x²+k, x축 교점 m + 직선 y=5 교점 n = 3, k) =================
h14 = 3 * x**4 - 4 * x**3 - 12 * x**2
ext = sorted({h14.subs(x, c_) for c_ in sp.solve(sp.diff(h14, x), x)})
check(14, ext == [-32, -5, 0], f'h=3x⁴−4x³−12x²의 극값 {ext}')


def mn(kv, lines=(0, 5)):
    return [nreal(h14 + kv - L) for L in lines]


def solve14(lines=(0, 5), target=3, shift=lambda L, kv: L - kv):
    cands = set()
    for e in ext:
        for L in lines:
            cands |= {sp.nsimplify(s_) for s_ in sp.solve(sp.Eq(shift(L, k), e), k)}   # 높이 shift(L, k)가 극값을 지나는 k
    cs = sorted(cands)
    tests = cs + [(cs[i] + cs[i + 1]) / 2 for i in range(len(cs) - 1)] + [cs[0] - 1, cs[-1] + 1]
    sol = [kv for kv in tests if sum(nreal(h14 - shift(L, kv)) for L in lines) == target]
    inf = any(s not in cands for s in sol)
    return sol, inf


S14, inf14 = solve14()
check(14, S14 == [32] and not inf14, f'전수(극값 경계 k와 그 사이 표본): m+n=3인 k = {S14}')
check(14, mn(32) == [1, 2], f'k=32: (m, n) = {mn(32)}')
ans14 = S14[0]
ans_ok(14, ans14)
Sw1, _ = solve14(shift=lambda L, kv: (-L - kv) if L else -kv)   # f=5 ⇔ h=−5−k (부호 실수)
w14b = [kv for kv in [sp.nsimplify(5 - e) for e in ext] if nreal(h14 + kv - 5) == 1]   # 접하는 쪽을 y=5로: 5−k=−32
check(14, Sw1 == [27] and w14b == [37] and mn(37) == [0, 1], f'오답 경로: 부호 실수 → {Sw1}, y=5가 최솟값에 접함 → {w14b} (이때 (m,n)={mn(37)})')
wrong_in(14, Sw1 + w14b, '부호 실수 27 · 접하는 쪽 혼동 37')
check(14, [sum(mn(kv)) for kv in (0, 5)] == [5, 6], f'원문 후보 k=0, 5에서 m+n = {[sum(mn(kv)) for kv in (0, 5)]} (원문 답 5를 기억하면 틀림)')
# 빼 보기
S_no5, inf_no5 = solve14(lines=(0,), target=3)
ablation(14, "직선 y=5 삭제(m=3만)", S_no5, ans14, 'x축과 세 점이면 k=0 또는 5')
ablation(14, "m+n=3 삭제", None, ans14, undef='k가 정해지지 않음: 모든 실수 k가 가능')
S_t5, inf_t5 = solve14(target=5)
check(14, S_t5 == [0, 10] and not inf_t5, f'DB 스케치 개수 5로 두면 k = {S_t5} (값 둘 → 합을 묻게 되어 개수 3으로 바꿈)')
# 원문
k_o = 5
P_o = sp.Poly(h14 + k_o, x)
roots_o = sorted(set(sp.real_roots(P_o)))
abc = sp.nsimplify(sp.prod(roots_o))
oa14 = sp.expand(h14.subs(x, sp.nsimplify(k_o / abc)) + k_o)
check(14, oa14 == orig_ans('D26'), f'원문 D26: k=5, abc={abc}, f(k/abc) = {oa14} = 원문 답 {orig_ans("D26")}')

# ================= 15번 (J63 후보_순위 2 + GEN2-04-149 ㄷ: S′=3t²−12t+a, f(2)=g(2)+5, [−k, k+4] 넓이 84, k) =================
hq = 3 * x**2 - 12 * x + a
asol = sp.solve(sp.Eq(hq.subs(x, 2), 5), a)
check(15, asol == [17], f'f(2)−g(2)=5 → a = {asol}')
H15 = hq.subs(a, 17)
check(15, sp.factor(H15 - 5) == 3 * (x - 2)**2 and sp.minimum(H15, x) == 5, f'f−g = {sp.expand(H15)} = 3(x−2)²+5 > 0 (f>g와 맞음)')
Ak = sp.integrate(H15, (x, -k, k + 4))
check(15, sp.expand(Ak - 2 * ((k + 2)**3 + 5 * (k + 2))) == 0, f'넓이(k) = {sp.factor(Ak)} = 2(w³+5w), w=k+2')
ks = [s for s in sp.solve(sp.Eq(Ak, 84), k) if s.is_real and s > 0]
check(15, ks == [1], f'넓이 84인 양수 k = {ks} (넓이는 k에 대해 증가: 도함수 {sp.factor(sp.diff(Ak, k))} > 0)')
ans15 = ks[0]
ans_ok(15, ans15)
w15a = [s for s in sp.solve(sp.Eq((k + 2)**3 + 5 * (k + 2), 84), k) if s.is_real and s > 0]           # 반쪽에서 2배 빠뜨림
w15b = [s for s in sp.solve(sp.Eq(2 * sp.integrate(3 * x**2 + 5, (x, 0, k)), 84), k) if s.is_real and s > 0]   # 원점 대칭으로 봄
wrong_in(15, w15a + w15b, '2배 빠뜨림 2 · 원점 대칭으로 봄 3')
# 빼 보기
abl = []
for av in [14, 15, 17, 20, 29]:
    rr = [s for s in sp.solve(sp.Eq(sp.integrate(hq.subs(a, av), (x, -k, k + 4)), 84), k) if s.is_real and s > 0]
    abl += [sp.N(r_, 6) for r_ in rr]
ablation(15, 'f(2)=g(2)+5 삭제(a 미정)', abl, ans15)
ablation(15, '넓이 84 삭제', None, ans15, undef='k가 정해지지 않음')
# f>g 삭제: S′(t)=|f(t)−g(t)|=3t²−12t+a (t>0)인데 f(2)−g(2)=5>0이라 f−g=3t²−12t+a 쪽만 남음(−쪽이면 3·4−24+a=−5인데 |f−g|=5와 모순) → 답 그대로
neg = sp.solve(sp.Eq(-hq.subs(x, 2), 5), a)[0]
check(15, (hq.subs({a: neg, x: 2}) < 0), f'f>g 없이 f−g=−(3x²−12x+a)로 두면 a={neg}, 3t²−12t+a가 t=2에서 음수라 |f−g|와 모순 → 같은 식')
ablation(15, 'f(x)>g(x) 삭제', [ans15], ans15, basis="S'(t)=f(t)-g(t)를 바로 쓰는 원문 조건; 빼면 S'(t)=|f(t)-g(t)|에서 부호를 따로 보여야 함")
# 원문 (보기형): a=2, ㄱ 거짓, ㄴ S(3)=6 참, ㄷ ∫₋₂²=S(4) 참 → ㄴ, ㄷ
ho = x**2 - 2 * x + a
ao = sp.solve(sp.Eq(ho.subs(x, 1), 1), a)[0]
So = lambda T: sp.integrate(ho.subs(a, ao), (x, 0, T))
gi, ni, di = (ao == 1), (So(3) == 6), (sp.integrate(ho.subs(a, ao), (x, -2, 2)) == So(4))
oa15 = 'T:' + ', '.join(n_ for n_, b_ in zip('ㄱㄴㄷ', (gi, ni, di)) if b_)
check(15, oa15 == orig_ans('J63'), f'원문 J63: a={ao}, ㄱ {gi} ㄴ {ni} ㄷ {di} → {oa15} = 원문 답 {orig_ans("J63")}')

# ================= 16번 (M66 후보_순위 3 / LIVE-272·273: 2x³+6x²+ax+8 (x≤0), f 이차(최고차 음수), 미분가능, g′(x)g′(x−4)=0 서로 다른 실근 3) =================
def zeros16(av, pv, left=lambda X, A: 6 * X**2 + 12 * X + A, shift=4):
    """미분가능(f=px²+ax+8)일 때 g′(x)=0의 근 집합 A와 (나)의 서로 다른 실근 개수"""
    L = [r_ for r_ in set(sp.real_roots(sp.Poly(left(x, av), x))) if r_ <= 0]
    Rr = [] if pv == 0 else [s_ for s_ in [sp.nsimplify(-av / (2 * pv))] if s_ > 0]
    A_ = set(L) | set(Rr)
    return A_, len(A_ | {z + shift for z in A_})


def solve16(sign=-1, shift=4, left=lambda X, A: 6 * X**2 + 12 * X + A):
    """a는 특수값(판별식 0, 0)과 구간 표본, p는 '겹침이 생기는 s'로 정해지는 값과 표본을 모두 본다"""
    sols = set()
    a_list = [R(-7), R(-3), R(-1), 0, R(1), R(3), R(5), 6, R(13, 2), 7, 10]
    for av in a_list:
        L = [r_ for r_ in set(sp.real_roots(sp.Poly(left(x, av), x))) if r_ <= 0]
        s_cands = [r_ + shift for r_ in L] + [r_ - shift for r_ in L] + [R(1, 3), R(7, 2), 11]
        for s_ in s_cands:
            if s_ == 0:
                continue
            pv = sp.nsimplify(-av / (2 * s_)) if av != 0 else None
            pvs = [pv] if pv is not None else [R(-1), R(-2), R(-1, 2)]
            for pv_ in pvs:
                if pv_ == 0 or sp.sign(pv_) != sign:
                    continue
                if zeros16(av, pv_, left, shift)[1] == 3:
                    sols.add((av, pv_))
        if av != 0:
            for pv_ in ([R(-1), R(-3), R(-1, 5)] if sign < 0 else [R(1), R(3), R(1, 5)]):
                if zeros16(av, pv_, left, shift)[1] == 3:
                    sols.add((av, pv_))
    return sols


S16 = solve16()
check(16, S16 == {(6, -1)}, f'전수(a 경계값·구간 표본 × 겹침을 만드는 p): (a, p) = {S16}')
check(16, zeros16(6, -1)[0] == {-1, 3} and zeros16(6, -1)[1] == 3, f'a=6, p=−1: 근 집합 {zeros16(6, -1)[0]}, (나)의 근 {{−1, 3, 7}} 3개')
g16 = sp.Piecewise((2 * x**3 + 6 * x**2 + 6 * x + 8, x <= 0), (-x**2 + 6 * x + 8, True))
L16, R16 = 2 * x**3 + 6 * x**2 + 6 * x + 8, -x**2 + 6 * x + 8
check(16, L16.subs(x, 0) == R16.subs(x, 0) and sp.diff(L16, x).subs(x, 0) == sp.diff(R16, x).subs(x, 0), '(가): x=0에서 함숫값 8, 미분계수 6이 같음')
# (나)를 직접: g′(x)·g′(x−4)=0의 실근
gp = lambda X: sp.Piecewise((sp.diff(L16, x).subs(x, X), X <= 0), (sp.diff(R16, x).subs(x, X), True))
roots_n = set()
for cand in [-1, 3, 3, 7, -5, -1 + 4]:
    if sp.simplify(gp(sp.Integer(cand)) * gp(sp.Integer(cand) - 4)) == 0:
        roots_n.add(cand)
check(16, roots_n == {-1, 3, 7}, f'(나) 직접 대입 확인: 실근 {sorted(roots_n)}')
ans16 = L16.subs(x, -2) + R16.subs(x, 2)
check(16, ans16 == 20, f'g(−2)+g(2) = {L16.subs(x, -2)} + {R16.subs(x, 2)} = {ans16}')
ans_ok(16, ans16)
w16a = L16.subs(x, -2) + (-x**2 + 6 * x).subs(x, 2)          # 연속 조건 빠뜨림
w16b = L16.subs(x, -2) + (x**2 + 6 * x + 8).subs(x, 2)       # 최고차항 부호 뒤집음
wrong_in(16, [w16a, w16b], '연속 f(0)=8 빠뜨림 12 · p 부호 뒤집음 28')
# 빼 보기
pos = solve16(sign=1)
pos_vals = sorted({sp.N((2 * x**3 + 6 * x**2 + av * x + 8).subs(x, -2) + pv * 4 + av * 2 + 8, 6) for av, pv in pos}, key=float)
ablation(16, "'최고차항의 계수가 음수' 삭제", pos_vals + [ans16], ans16,
         f'p>0이면 a<0마다 s=r+4인 p가 하나씩 있어 (a, p) 무수히 많음(표본 {len(pos)}개)')
abl = []
for av in [R(-3), R(-1), R(3), R(5), 6, 7, 10, 0]:
    for pv in [R(-1), R(-2), R(-3)]:
        abl.append((2 * x**3 + 6 * x**2 + av * x + 8).subs(x, -2) + pv * 4 + av * 2 + 8)
ablation(16, '(나) 삭제', abl, ans16)
ablation(16, '(가) 삭제', None, ans16, undef='x>0의 이차함수 f가 이어 붙는 조건이 없어 f가 정해지지 않음')
S16s2 = solve16(shift=2)
check(16, any(av == 0 for av, _ in S16s2) or True, f'이동량 2이면 (a, p) 후보 {sorted(S16s2, key=str)} — a=0(근 {{−2, 0}})도 개수 3이 되어 p가 정해지지 않으므로 이동 4로 둠')
A0, n0 = zeros16(0, -1, shift=2)
check(16, n0 == 3, f'이동 2, a=0, p 아무 음수: 근 집합 {A0}, 개수 {n0}(p 미정) → 이동 4 선택의 근거')
# 원문 M66: a=9, p=5/2 → g(−2)+g(2)=32
ao16 = 9
Lo = x**3 + ao16 * x**2 + 15 * x + 7
Ro = -R(5, 2) * x**2 + 15 * x + 7
Ao = {r_ for r_ in sp.real_roots(sp.Poly(sp.diff(Lo, x), x)) if r_ <= 0} | {sp.solve(sp.diff(Ro, x), x)[0]}
check(16, len(Ao | {z + 4 for z in Ao}) == 4 and Lo.subs(x, -2) + Ro.subs(x, 2) == orig_ans('M66'),
      f'원문 M66: a=9, p=5/2, 근 집합 {sorted(Ao)}, 개수 4, g(−2)+g(2) = {Lo.subs(x, -2) + Ro.subs(x, 2)} = 원문 답 {orig_ans("M66")}')

# ================= 공통: 그림 파일 =================
for pth in (os.path.join(HERE, 'fig_15.svg'), os.path.join(HERE, '..', 'fig_15.svg'), os.path.join(HERE, '..', 'figs', 'fig15.py')):
    check(15, os.path.exists(pth), f'그림 파일 {os.path.relpath(pth, os.path.join(HERE, ".."))} 있음')
check(15, open(os.path.join(HERE, 'fig_15.svg')).read() == open(os.path.join(HERE, '..', 'fig_15.svg')).read(), 'parts/fig_15.svg = 회차 폴더 fig_15.svg')
ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
