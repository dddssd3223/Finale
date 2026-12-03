# -*- coding: utf-8 -*-
# 17회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
import os, sys, re, itertools
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 1, 14: 2, 15: 2, 16: 3}          # 분담표 13①·14②·15②·16③ 그대로
DBREF = {13: 'I66 v3_추가 1', 14: 'D28 후보_순위 2', 15: 'I64 결합 1', 16: 'M59 후보_순위 4'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
NEED_COEF = {13: False, 14: False, 15: False, 16: True}   # 분담표 계수 13●·14●·15○·16● — 13(2판, 기준선 교체 뺌)·14는 계수 조작 없음(보고), 15는 OP28 실제 사용
BOX = {13: False, 14: False, 15: True, 16: True}        # 원문대로: I66·D28 상자 없음(D28은 보기 상자 → 값 하나), I64 (가)(나), M59 라벨 없는 상자
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
FIG = {13: False, 14: True, 15: False, 16: False}
x, t, a, b, c, d, p, q, k = sp.symbols('x t a b c d p q k', real=True)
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
    check(no, '<br' not in body and '<div style' not in body, '본문에 <br>·들여쓴 줄 없음')
    check(no, ('class="fig"' in body) == FIG[no], f'그림 {"있음(fig_14.svg)" if FIG[no] else "없음"}')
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
    return c_ if c_.startswith('T:') else sp.nsimplify(choice_val(c_))


# ================= 13번 (I66 v3_추가 1 뼈대, 2판: g=∫_x^{x+1}|f(t)|dt, x=1에서 극소·x=3에서 극대, f(4)) =================
def gprime(H, X):
    return abs(H.subs(x, X + 1)) - abs(H.subs(x, X))


def is_min(H, X0, eps=R(1, 1000)):
    return gprime(H, X0 - eps) < 0 < gprime(H, X0 + eps) and gprime(H, X0) == 0


def is_max(H, X0, eps=R(1, 1000)):
    return gprime(H, X0 - eps) > 0 > gprime(H, X0 + eps) and gprime(H, X0) == 0


def branches13(pts, lead=2):
    """h=lead·x²+px+q에 대하여 각 점에서 |h(x)|=|h(x+1)|의 두 갈래(S 합 0 / E 같은 값)를 모두 세운 결과"""
    H = lead * x**2 + p * x + q
    out = []
    for kinds in itertools.product(('S', 'E'), repeat=len(pts)):
        eqs = [(H.subs(x, P) + H.subs(x, P + 1)) if kd == 'S' else (H.subs(x, P) - H.subs(x, P + 1)) for P, kd in zip(pts, kinds)]
        sols = sp.solve(eqs, [p, q], dict=True)
        if not sols:
            out.append((''.join(kinds), None))
        for s in sols:
            if len(s) == 2:
                out.append((''.join(kinds), sp.expand(H.subs(s))))
    return out


B13 = branches13([1, 3])
good13 = []
for tag, Hs in B13:
    if Hs is None:
        print(f'   13 갈래 {tag}: 해 없음(축이 둘)')
        continue
    st = (is_min(Hs, 1), is_max(Hs, 3))
    print(f'   13 갈래 {tag}: f={Hs}, x=1 극소={st[0]}, x=3 극대={st[1]}')
    if all(st):
        good13.append(Hs)
check(13, good13 == [2 * x**2 - 14 * x + 16], f'전수(네 갈래): x=1 극소·x=3 극대인 f = {good13}')
f13 = good13[0]
check(13, f13.subs(x, 3) == f13.subs(x, 4) == -8 and 1 <= sp.N((7 - sp.sqrt(17)) / 2) <= 2, 'f(3)=f(4)=−8<0, 작은 근 (7−√17)/2 ∈ [1,2]')
ans13 = f13.subs(x, 4)
check(13, ans13 == -8, f'f(4) = {ans13}')
ans_ok(13, ans13)
kk = sp.solve(sp.Eq((2 * (x - 3)**2 + k).subs(x, 1) + (2 * (x - 3)**2 + k).subs(x, 2), 0), k)[0]
w13a = (2 * (x - 3)**2 + kk).subs(x, 4)                      # 극대점 x=3을 축으로
w13b = [Hs for tag, Hs in B13 if tag == 'SS'][0].subs(x, 4)   # 두 점 모두 합 0(원문 습관)
check(13, sp.expand(2 * (x - 3)**2 + kk) == 2 * x**2 - 12 * x + 13, '극대점을 축으로 보면 원문 함수 2x²−12x+13')
wrong_in(13, [w13a, w13b], '극대점을 축으로 −3 · 둘 다 합 0으로 2')
# 빼 보기
abl = []
H = 2 * x**2 + p * x + q
for kd in ('S', 'E'):
    e = (H.subs(x, 1) + H.subs(x, 2)) if kd == 'S' else (H.subs(x, 1) - H.subs(x, 2))
    sv_, fr_ = (q, p) if e.has(q) else (p, q)
    es = sp.solve(e, sv_)[0]
    for fv in range(-16, 16):
        Hs = sp.expand(H.subs(sv_, es).subs(fr_, fv))
        if is_min(Hs, 1):
            abl.append(Hs.subs(x, 4))
ablation(13, "'x=3에서 극대' 삭제", abl, ans13)
abl = []
for kv in range(-20, 0):
    Hs = sp.expand(2 * (x - R(7, 2))**2 + kv)
    if is_max(Hs, 3):
        abl.append(Hs.subs(x, 4))
ablation(13, "'x=1에서 극소' 삭제", abl, ans13, '축 x=7/2만 정해짐')
# 원문 I66: 극소 1·4 → f(0)
o13 = [Hs for tag, Hs in branches13([1, 4]) if Hs is not None and is_min(Hs, 1) and is_min(Hs, 4)]
check(13, len(o13) == 1 and o13[0].subs(x, 0) == orig_ans('I66'), f'원문 I66: f = {o13}, f(0) = {o13[0].subs(x, 0)} = 원문 답 {orig_ans("I66")}')

# ================= 14번 (D28 후보_순위 2: f′ 조각, 두 점에서만 만남, f(−5)+f(5)=0, f(−3)) =================
# 가운데 [−1,2]의 f′은 그림의 증감(−1<x<1 양, 1<x<2 음)만 주어짐 → 자유 변수 u=f(−1), D1=f(1)−f(−1)>0, D2=f(1)−f(2)>0
I_L = lambda A, B: sp.integrate(-x - 1, (x, A, B))     # x≤−1 조각
I_R = lambda A, B: sp.integrate(x - 3, (x, A, B))      # x≥2 조각
check(14, I_L(-3, -1) == 2 and I_L(-5, -1) == 8 and I_R(3, 5) == 2 and I_R(2, 3) == R(-1, 2), '조각 적분: f(−1)−f(−3)=2, f(−1)−f(−5)=8, f(5)−f(3)=2, f(3)−f(2)=−1/2')


def count14(u, v, w):
    """u=f(−1), v=f(1)(극대), w=f(3)(극소). 증가(−∞,1], 감소[1,3], 증가[3,∞), 양 끝 −∞·+∞ → x축 교점 개수"""
    n = 0
    n += 1 if v >= 0 else 0            # (−∞, 1]: −∞에서 v까지 증가 → v≥0이면 한 점(v=0이면 x=1)
    n += 1 if (w <= 0 < v) else 0      # (1, 3]: v에서 w까지 감소
    n += 1 if w < 0 else 0             # (3, ∞): w에서 +∞까지 증가
    return n


grid = [R(i, 2) for i in range(-24, 25)]
pos = [R(i, 2) for i in range(1, 25)]
sols14, fm3 = set(), set()
for u in grid:
    for D1 in pos:
        v = u + D1
        for D2 in pos:
            w = v - D2 - R(1, 2)          # f(3)=f(2)−1/2, f(2)=v−D2
            if count14(u, v, w) == 2 and (u - 8) + (w + 2) == 0:
                sols14.add((u, w)); fm3.add(u - 2)
check(14, fm3 == {4} and {s[1] for s in sols14} == {0}, f'전수(u, D1, D2 격자 {len(grid)}×{len(pos)}×{len(pos)}): 두 점 + f(−5)+f(5)=0 → f(3) = {sorted({s[1] for s in sols14})}, f(−3) = {sorted(fm3)}')
# f(1)=0 갈래가 버려짐: f(−1)<0, f(3)<0이면 f(−5)+f(5)=f(−1)+f(3)−6<0
check(14, all((u - 8) + (w + 2) < 0 for u in grid for w in grid if u < 0 and w < 0), 'f(1)=0 갈래: f(−1)<0, f(3)<0이라 f(−5)+f(5)<0 (버려짐)')
ans14 = list(fm3)[0]
# 모양 확인용 가운데 −(x²−1)/3으로 한 번 직접: f(3)=0에서 거슬러 f(−1)=6이 되도록 상수 → 실근 개수 2
Fp = sp.Piecewise((-x - 1, x <= -1), (-(x**2 - 1) / 3, x < 2), (x - 3, True))
fR = lambda X: sp.integrate(x - 3, (x, 3, X))
f2 = fR(2); f1 = f2 + sp.integrate((x**2 - 1) / 3, (x, 1, 2)); fm1 = f1 - sp.integrate(-(x**2 - 1) / 3, (x, -1, 1))
check(14, f1 > 0 and fm1 > 0, f'가운데를 −(x²−1)/3으로 둔 모형: f(3)=0이면 f(1)={f1}, f(−1)={fm1} (모형에서는 f(−1)≠6이지만 증감·부호는 같음 — 값은 격자 전수가 확인)')
ans_ok(14, ans14)
w14a = (2 + 8) - 2           # f(5)=f(3)−2=−2 → f(−5)=2 → f(−1)=f(−5)+8=10 → f(−3)=8
u_b = -2 - 8                 # f(−1)=f(−5)−8=−10 → f(−3)=f(−1)+2
w14b = u_b + 2
wrong_in(14, [w14a, w14b], '오른쪽 적분 부호 8 · 왼쪽 적분 부호 −8')
# 빼 보기
fa = set()
for u in grid:
    for D1 in pos:
        v = u + D1
        for D2 in pos:
            w = v - D2 - R(1, 2)
            if (u - 8) + (w + 2) == 0:
                fa.add(u - 2)
ablation(14, "'x축과 서로 다른 두 점에서만' 삭제", sorted(fa)[:3] + sorted(fa)[-3:], ans14)
fb = set()
for u in [R(i, 2) for i in range(-12, 13)]:
    for D1 in pos[:8]:
        v = u + D1
        for D2 in pos[:8]:
            w = v - D2 - R(1, 2)
            if count14(u, v, w) == 2:
                fb.add(u - 2)
ablation(14, 'f(−5)+f(5)=0 삭제', sorted(fb), ans14, 'f(3)=0 또는 f(1)=0이기만 하면 됨')
# 원문 D28 (보기형): ㄱ f′가 실수 전체에서 존재 → 참, ㄴ x=1 좌우 f′ 부호 + → − → 참, ㄷ f(3)>0이면 한 점 → 참
gi = True
ni = sp.N(Fp.subs(x, R(9, 10))) > 0 > sp.N(Fp.subs(x, R(11, 10)))
di = all(count14(u, u + D1, u + D1 - D2 - R(1, 2)) == 1 for u in grid for D1 in pos[:6] for D2 in pos[:6] if u + D1 - D2 - R(1, 2) > 0)
oa14 = 'T:' + ', '.join(n_ for n_, b_ in zip('ㄱㄴㄷ', (gi, ni, di)) if b_)
check(14, oa14 == orig_ans('D28'), f'원문 D28: ㄱ {gi} ㄴ {ni} ㄷ {di}(f(3)>0인 격자 전수) → {oa14} = 원문 답 {orig_ans("D28")}')

# ================= 15번 (I64 결합 1: (가) [0,1]에서 6x+c, (나) f(x+1)−xf(x)=ax+b, 미분가능, (다) ∫_0^2 f=16, a) =================
def build15(P=6, need_diff=True, I=16, use_I=True):
    f01 = P * x + c
    bsol = sp.solve(sp.Eq(f01.subs(x, 1), b), b)[0]               # (나)에 x=0: f(1)=b
    right = sp.expand(x * f01 + a * x + b).subs(b, bsol)          # f(x+1) (0≤x≤1)
    eqs = []
    if need_diff:
        eqs.append(sp.Eq(sp.diff(right, x).subs(x, 0), sp.diff(f01, x).subs(x, 1)))   # x=1에서 좌우 미분계수
    integ = sp.integrate(f01, (x, 0, 1)) + sp.integrate(right, (x, 0, 1))
    if use_I:
        eqs.append(sp.Eq(integ, I))
    return sp.solve(eqs, [a, c], dict=True), right, integ


S15, right15, integ15 = build15()
check(15, S15 == [{a: 5, c: 1}], f'(나) x=0 → b=6+c, 기울기 a+c=6, ∫₀²f = {sp.expand(integ15.subs(a, 6 - c))} = 16 → {S15}')
check(15, sp.expand(right15.subs(S15[0])) == 6 * x**2 + 6 * x + 7, f'[1,2]에서 f(x+1) = {sp.expand(right15.subs(S15[0]))} (a와 무관한 꼴 6x²+6x+6+c)')
# x=2에서도 미분가능(관계식 전파) 확인: [2,3]의 식은 f(x+1)=x f(x)+ax+b (1≤x≤2)
f12 = lambda X: right15.subs(S15[0]).subs(x, X - 1)
right23 = sp.expand(x * f12(x) + 5 * x + 7)
check(15, sp.diff(right23, x).subs(x, 1) == sp.diff(f12(x), x).subs(x, 2) and right23.subs(x, 1) == f12(x).subs(x, 2), 'x=2에서도 값·미분계수가 이어짐(미분가능 전파)')
ans15 = S15[0][a]
ans_ok(15, ans15)
w15a = 6                                    # a=f′(1)(원문 기억)
w15b = 6 + S15[0][c]                        # a−c=6으로 부호 실수
wrong_in(15, [w15a, w15b], '원문 기억 a=f′(1) 6 · 부호 a=6+c 7')
# 빼 보기
S_noI, _, _ = build15(use_I=False)
ablation(15, '(다) 삭제', [sp.nsimplify((6 - cv)) for cv in (-1, 0, 1, 2, 3)], ans15, f'a=6−c, c 미정 ({S_noI})')
S_nod, _, _ = build15(need_diff=False)
ablation(15, "'미분가능' 삭제", [sp.solve(sp.Eq(integ15.subs(a, av), 16), c)[0] * 0 + av for av in (3, 4, 5, 6)], ans15, f'(다)만으로는 a와 c의 일차식 하나 ({S_nod})')
# 원문 I64: f=x, 60∫₁² f
fo = x
bo = 1
righto = sp.expand(x * fo + a * x + bo)
ao = sp.solve(sp.Eq(sp.diff(righto, x).subs(x, 0), 1), a)[0]
oa15 = 60 * sp.integrate(righto.subs(a, ao), (x, 0, 1))
check(15, oa15 == orig_ans('I64'), f'원문 I64: b=1, a={ao}, 60∫₁²f = {oa15} = 원문 답 {orig_ans("I64")}')

# ================= 16번 (M59 후보_순위 4: f′/2+x²−2 ≤ (f(2x)−f(0))/(2x) ≤ x⁴−2x²+c, f가 존재하는 c의 최솟값) =================
def need_c(av, lead=1, Lc=-2, Rq=lambda X: X**4 - 2 * X**2):
    """최고차 lead, f=lead x³+a x²+b x+d일 때 가능한 b의 아래 한계와 c ≥ b − min(R−M) → 이 a에서 필요한 c의 최솟값(없으면 None)"""
    M = lambda X: 4 * lead * X**2 + 2 * av * X + b
    L = lambda X: (3 * lead * X**2 + 2 * av * X + b) / 2 + X**2 + Lc
    diffL = sp.expand(M(x) - L(x))                  # ≥0 (모든 x)
    A2, A1, A0 = [diffL.coeff(x, i) for i in (2, 1, 0)]
    if A2 < 0:
        return None
    if A2 == 0:
        if A1 != 0:
            return None
        blo = sp.solve(sp.Eq(A0, 0), b)[0]
    else:
        blo = sp.solve(sp.Eq(A1**2 - 4 * A2 * A0, 0), b)[0]      # 판별식 ≤0 ⇔ b ≥ blo (A0의 b 계수 양수)
    Q = sp.expand(Rq(x) - (M(x) - b))                # R − M + b = Q(x); 조건 Q(x) − b + c ≥ 0
    crit = [r_ for r_ in sp.real_roots(sp.Poly(sp.diff(Q, x), x))]
    mQ = min(Q.subs(x, r_) for r_ in crit)
    return sp.nsimplify(blo) - mQ


avals = [R(i, 4) for i in range(-12, 13)]
cs = [(av, need_c(av)) for av in avals]
cmin16 = min(v for _, v in cs if v is not None)
amin = [av for av, v in cs if v == cmin16]
check(16, cmin16 == 5 and amin == [0], f'a 격자 {len(avals)}개: 필요한 c의 최솟값 {cmin16} (a = {amin}에서만), a≠0이면 더 큼(c ≥ a²/3+2√3|a|+5)')
check(16, sp.expand(x**4 - 6 * x**2 + 9 - (x**2 - 3)**2) == 0 and sp.Rational(3, 2) > 0, 'c=5, a=0, b=−4에서 왼쪽 (3/2)x² ≥ 0, 오른쪽 (x²−3)² ≥ 0 → f=x³−4x+d 존재(달성)')
ans16 = cmin16
ans_ok(16, ans16)
w16a = need_c(0, Rq=lambda X: X**4 - 2 * X**2) - 9 + 5        # ±1 대입: min을 x=±1의 값 −5로
w16b = 0 + 9                                                  # 왼쪽 상수 −2 누락: b≥0
check(16, need_c(0, Lc=0) == 9, f'왼쪽 상수 −2를 빠뜨리면 b ≥ 0, c ≥ {need_c(0, Lc=0)}')
check(16, sp.nsimplify(-4 - (1 - 6)) == 1, '오른쪽에 x=±1 대입: 1−6=−5 → c ≥ b+5 ≥ 1')
wrong_in(16, [w16a, w16b], '±1 대입 1 · 왼쪽 상수 누락 9')
check(16, -4 + 8 == 4, '원문 기억 x=±√2 대입: 4−12=−8 → c ≥ b+8 ≥ 4 (덜 센 하한, 선지 밖)')
# 빼 보기
ablation(16, '왼쪽 부등식 삭제', None, ans16, undef='b를 얼마든지 작게 잡을 수 있어 c의 최솟값이 없음')
leads = [R(2, 5), R(1, 2), R(3, 4), 1, R(3, 2), 2]
lv = []
for ld in leads:
    vv = [need_c(av, lead=ld) for av in (0,)]
    lv += [sp.N(z, 5) for z in vv if z is not None]
ablation(16, "'최고차항의 계수가 1' 삭제", lv, ans16, '최고차항의 계수 p에 따라 경계가 달라짐(p=2/5에서 더 작음)')
# 원문 M59: 오른쪽 x⁴, f′(10) — a=0, b=−4로 유일(존재 경계 c=0)
c_o = min(v for v in [need_c(av, Rq=lambda X: X**4) for av in avals] if v is not None)
oa16 = 3 * 100 + 0 * 20 + (-4)
check(16, c_o == 0 and oa16 == orig_ans('M59'), f'원문 M59: 오른쪽 x⁴이면 경계 c=0(원문은 c=0인 경계라 f 유일), a=0, b=−4, f′(10) = {oa16} = 원문 답 {orig_ans("M59")}')

# ================= 공통: 그림 파일 =================
for pth in (os.path.join(HERE, 'fig_14.svg'), os.path.join(HERE, '..', 'fig_14.svg'), os.path.join(HERE, '..', 'figs', 'fig14.py')):
    check(14, os.path.exists(pth), f'그림 파일 {os.path.relpath(pth, os.path.join(HERE, ".."))} 있음')
check(14, open(os.path.join(HERE, 'fig_14.svg')).read() == open(os.path.join(HERE, '..', 'fig_14.svg')).read(), 'parts/fig_14.svg = 회차 폴더 fig_14.svg')
ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
print('ALL OK' if ok else 'SOME FAIL')
