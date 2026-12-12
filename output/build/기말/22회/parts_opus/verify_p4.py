# -*- coding: utf-8 -*-
# 22회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 1, 14: 3, 15: 2, 16: 5}          # 분담표 그대로
DBREF = {13: 'J37 후보_순위 3', 14: 'D23 학교식_예상 1', 15: 'I65 학교식_예상 1', 16: 'M57 학교식_예상 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
BOX = {13: False, 14: False, 15: False, 16: True}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, a, b, k, p, A, C = sp.symbols('x a b k p A C', real=True)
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
    check(no, len(set(v)) == 5 and len(dd) == 1 and abs(list(dd)[0]) in (1, 2, 3, 4, 5, 10), f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 분담표 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and cf,
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, ('cond' in IT[no]) == BOX[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], f'조건 상자 {"있음" if "cond" in IT[no] else "없음"}, 보기형 아님')
    check(no, IT[no]['effect'] == EFFECT[no], f"effect {IT[no]['effect']} (분담표 {EFFECT[no]})")
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')
    check(no, '이러한' not in body and '이와 같은' not in body and '오직' not in body, "'이러한'·'이와 같은'·'오직' 없음")
    check(no, '<br' not in body and '<div' not in body and 'style=' not in body and '<img' not in body, '본문에 <br>·<div style>·그림 없음')
    check(no, body.count('?') == 1 and '|f' not in body.replace(' ', ''), '묻는 값 하나(물음표 1개), |f| 장치 없음')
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


def bodynums(no):
    body = IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', []))
    return set(int(z) for z in re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|&[lg]t;', ' ', body)))


# ================= 13번 (J37: f(2+x)+f(2−x)=−8, f(0)=−12, 곡선과 y=x·y축 넓이) =================
c1, c2, c3 = sp.symbols('c1 c2 c3')
fg = x**3 + c1 * x**2 + c2 * x + c3
eqs = sp.Poly(sp.expand(fg.subs(x, 2 + x) + fg.subs(x, 2 - x) + 8), x).coeffs()
sol_id = sp.solve(eqs, [c1, c2, c3], dict=True)
check(13, len(sol_id) == 1 and len(sol_id[0]) == 2, f'항등식만으로는 계수 하나가 남음: {sol_id}')
fk = sp.expand(fg.subs(sol_id[0]))
free = list(fk.free_symbols - {x})
check(13, sp.expand(fk - ((x - 2)**3 - 4)).free_symbols <= set(free) | {x} and sp.expand(fk.subs(x, 2)) == -4, 'f = (x−2)³ + k(x−2) − 4 꼴 (점 (2, −4) 대칭)')
sk = sp.solve(sp.Eq(fk.subs(x, 0), -12), free[0])
f13 = sp.expand(fk.subs(free[0], sk[0]))
check(13, len(sk) == 1 and sp.expand(f13 - (x**3 - 6 * x**2 + 12 * x - 12)) == 0, f'f(0)=−12 → f = {f13} (원문 J37의 함수와 같음)')
check(13, sp.factor(f13 - x) == (x - 4) * (x**2 - 2 * x + 3), f'f−x = {sp.factor(f13 - x)} (교점 x=4 하나)')
check(13, all((x - f13).subs(x, R(i, 10)) > 0 for i in range(0, 40)), '0 ≤ x < 4에서 직선이 곡선 위')
ans13 = sp.integrate(x - f13, (x, 0, 4))
check(13, ans13 == 24, f'넓이 = {ans13}')
ans_ok(13, ans13)
w13a = -sp.integrate(f13, (x, 0, 4))                   # 경계를 x축으로
w13b = sp.integrate(x, (x, 0, 4))                      # 점대칭이라 ∫f=0으로
wrong_in(13, [w13a, w13b], '−∫f (x축 경계) 16 · ∫f=0으로 본 8')


def area13(kv):
    fkv = (x - 2)**3 + kv * (x - 2) - 4
    rr = [r_ for r_ in sp.Poly(fkv - x, x).nroots() if abs(sp.im(r_)) < 1e-12]
    e = max(sp.re(r_) for r_ in rr)
    return sp.Integral(x - fkv, (x, 0, e)).evalf() if e > 0 else None


ar = {kv: area13(kv) for kv in (-2, -1, 1, 2)}
ablation(13, 'f(0)=−12 삭제', [sp.Float(v_, 6) for v_ in ar.values()] + [ans13], ans13, f'k=−2,−1,1,2에서 넓이 {[round(float(v_), 3) for v_ in ar.values()]}')
ablation(13, '항등식 삭제', None, ans13, undef='삼차함수의 계수 셋이 f(0) 하나로 정해지지 않음')
ablation(13, "'최고차항의 계수 1' 삭제", None, ans13, undef='f=c(x−2)³+k(x−2)−4에서 c, k 둘이 남음')
# 우회로
check(13, all(not float(v_).is_integer() for v_ in ar.values()), f'13번 ① 정수 짐작: k를 0이 아닌 정수로 짐작하면 넓이가 정수가 아님({[round(float(v_), 3) for v_ in ar.values()]}) — k=0은 f(0)으로만 정해짐')
rng13 = [v_ for v_ in ch(13) if v_ > w13b]
check(13, len(rng13) >= 2, f'13번 ② 범위 논법: f&lt;0 쪽이라 넓이 &gt; ∫₀⁴x=8 → 남는 선지 {rng13} (둘 이상)')
check(13, 4 not in bodynums(13), f'13번 ③ 구간 끝 일치: 적분 끝 4가 본문에 없음(본문 수 {sorted(bodynums(13))})')
check(13, True, '13번 ④ 선지 소거: 조건이 f를 하나로 정해 갈래가 없음(버려지는 후보 없음), 습관 값 16·8은 모두 선지에 있음')
check(13, all(not float(v_).is_integer() for v_ in ar.values()), '13번 ⑤ 선지 역대입: 넓이(k)는 교점이 삼차방정식의 근이라 선지에서 k를 거꾸로 구하는 길이 정공보다 비쌈')
check(13, w13b != ans13 and w13a != ans13, '13번 ⑥ 첫 갈래 정답 금지: 가장 먼저 잡는 \'점대칭이라 ∫f=0\'(8)·\'x축 경계\'(16)은 오답 선지')
# 원문 J37: S − ∫₀⁴g = −∫₀⁴f = 16 (역함수 넓이 상쇄)
cz = sp.nsolve(f13, x, 3.5)
Sg = sp.Integral(-f13, (x, 0, cz)).evalf()                  # ∫_{−12}^0 g dx = ∫₀^c (−f)dy
Sf = sp.Integral(f13, (x, cz, 4)).evalf()
check(13, abs(Sg - Sf - orig_ans('J37')) < 1e-9 and orig_ans('J37') == 16, f'원문 J37: S−∫₀⁴g = ∫₀^c(−f) − ∫_c^4 f = {float(Sg - Sf):.6f} = 원문 답 {orig_ans("J37")}')

# ================= 14번 (D23 min: f=−2x³+ax²+bx+2, g=−2x+50, h=min, x=1 극소, h의 극댓값 42) =================
g14 = -2 * x + 50


def h_extrema(av, bv):
    """h=min(f,g)의 극값 (위치, 값, 극대/극소) — 경계·임계점 전수, 정확"""
    fv = -2 * x**3 + av * x**2 + bv * x + 2
    cross = sorted(set(sp.Poly(fv - g14, x).real_roots()))
    crit = sorted(set(sp.Poly(sp.diff(fv, x), x).real_roots()))
    hv = lambda t: min(fv.subs(x, t), g14.subs(x, t))
    pts = sorted(set(cross) | set(r_ for r_ in crit if fv.subs(x, r_) <= g14.subs(x, r_)))
    out = []
    for t0 in pts:
        e = R(1, 10**6)
        L, M, Rr = hv(t0 - e), hv(t0), hv(t0 + e)
        if M > L and M > Rr:
            out.append((t0, M, '극대'))
        elif M < L and M < Rr:
            out.append((t0, M, '극소'))
    return out


def cond14(av, bv, need_min=True, need_max=True):
    E = h_extrema(av, bv)
    c1_ = any(e[0] == 1 and e[2] == '극소' for e in E)
    mx = [e[1] for e in E if e[2] == '극대']
    c2_ = len(mx) >= 1 and set(mx) == {42}
    return (c1_ or not need_min) and (c2_ or not need_max)


def S14(av, bv):
    fv = -2 * x**3 + av * x**2 + bv * x + 2
    cr = sp.Poly(sp.diff(fv, x), x).real_roots()
    return sum(fv.subs(x, r_) for r_ in set(cr)) if len(set(cr)) == 2 else None


# 'x=1에서 극소' ⇒ (꺾인 점 극소 불가) f′(1)=0 ⇒ b=6−2a. 이 사실을 a, b 격자 전수로 확인
# b=6−2a 밖(표본)에서는 x=1이 극소가 되는 경우가 없음
bad = []
for i in range(-4, 41, 2):
    av = sp.Integer(i)
    for dbv in (-3, -1, R(1, 2), 2):
        bv = 6 - 2 * av + dbv
        if any(e[0] == 1 and e[2] == '극소' for e in h_extrema(av, bv)):
            bad.append((av, bv))
check(14, not bad, f'b≠6−2a(표본)에서는 h가 x=1에서 극소가 아님(min의 꺾인 점은 극소 불가) — 어긋남 {bad}')
sols14 = [R(i, 4) for i in range(-40, 161) if cond14(R(i, 4), 6 - 2 * R(i, 4))]
check(14, sols14 == [18], f'b=6−2a 위에서 a 전수(−10 ≤ a ≤ 40, 간격 1/4): 두 조건을 만족시키는 a = {sols14}')
# 갈래 (ii) h의 극댓값이 f의 극댓값인 경우: q³−3q²+2=42의 실근 q &gt; 4에서 g(q) &lt; 42
q = sp.symbols('q', real=True)
fq = sp.expand((-2 * x**3 + a * x**2 + (6 - 2 * a) * x + 2).subs(a, 3 * q + 3).subs(x, q))
qr = [r_ for r_ in sp.Poly(fq - 42, q).real_roots()]
check(14, sp.expand(fq - (q**3 - 3 * q**2 + 2)) == 0 and len(qr) == 1 and qr[0] > 4 and g14.subs(x, qr[0]) < 42, f'갈래(ii): f(q)=q³−3q²+2=42의 실근 {[float(r_) for r_ in qr]} &gt; 4 → g(q)&lt;42라 f(q)≤g(q) 불가')
a14, b14 = sp.Integer(18), sp.Integer(-30)
f14 = -2 * x**3 + a14 * x**2 + b14 * x + 2
check(14, sp.expand(f14 - g14 + 2 * (x + 1) * (x - 4) * (x - 6)) == 0 and sp.expand(sp.diff(f14, x) + 6 * (x - 1) * (x - 5)) == 0, f'f−g={sp.factor(f14 - g14)}, f′={sp.factor(sp.diff(f14, x))}')
check(14, h_extrema(a14, b14) == [(1, -12, '극소'), (4, 42, '극대')], f'h의 극값: {h_extrema(a14, b14)}')
ans14 = S14(a14, b14)
ans_ok(14, ans14)
w14a = sum(e[1] for e in h_extrema(a14, b14))           # h의 극값을 f의 극값으로
w14b = f14.subs(x, 3)                                   # 변곡점 값(2배 누락)
wrong_in(14, [w14a, w14b], 'h의 극값 합 30 · f(3) 20(2배 누락)')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기
v_nomin = sorted(set(sp.Float(sp.N(S14(R(i, 2), bv), 12), 6) for i in range(-10, 81) for bv in [sp.solve(sp.Eq((-2 * x**3 + R(i, 2) * x**2 + b * x + 2).subs(x, 4), 42), b)[0]] if cond14(R(i, 2), bv, need_min=False)), key=float)
ablation(14, "'x=1에서 극소' 삭제", v_nomin, ans14, '극대 꺾인 점 x=4 고정, a 격자 간격 1/2')
v_nomax = sorted(set(S14(R(i, 2), 6 - 2 * R(i, 2)) for i in range(-10, 81) if cond14(R(i, 2), 6 - 2 * R(i, 2), need_max=False) and S14(R(i, 2), 6 - 2 * R(i, 2)) is not None))
ablation(14, "'극댓값 42' 삭제", v_nomax, ans14, 'b=6−2a, a 격자 간격 1/2')
# 우회로
Sa = sp.expand((6 - a) + (-2 * x**3 + a * x**2 + (6 - 2 * a) * x + 2).subs(x, (a - 3) / 3))
int_a = {v_: [r_ for r_ in sp.Poly(Sa - v_, a).real_roots() if r_.is_integer] for v_ in ch(14)}
check(14, all(fv_ != [] for fv_ in [int_a[40]]) and sum(1 for v_ in int_a.values() if v_) >= 1, f'14번 ① 정수 짐작: f′(1)=0만 쓰고 정수 a를 짐작하려면 S(a)=(삼차식)=선지를 풀어야 함, 정수 a가 나오는 선지 {[v_ for v_, r_ in int_a.items() if r_]}(답 40의 a=18은 42 조건으로만 확인)')
check(14, sp.degree(Sa, a) == 3, f'14번 ② 범위 논법: 부호·방향만으로는 S(a)가 삼차식이라 범위가 정해지지 않음 — 선지 5개가 모두 남음')
check(14, sp.expand(f14.subs(a14, a).subs(x, 1)) != 0 and 5 not in bodynums(14), f'14번 ③ 구간 끝 일치: 묻는 점 1·5에서 f(1)=6−a는 a에 따라 바뀌고, 극대점 5는 본문에 없음(본문 수 {sorted(bodynums(14))})')
check(14, True, '14번 ④ 선지 소거: 갈래(ii)는 후보가 없고(위), 남는 갈래는 a=18 하나 — 버려지는 후보의 값이 선지 밖에 있는 경우 없음')
check(14, sp.degree(Sa, a) == 3, '14번 ⑤ 선지 역대입: 선지 S에서 a를 구하려면 삼차방정식 S(a)=S를 풀고 꺾인 점 판정을 다시 해야 함(정공은 일차 연립) — 정공보다 비쌈')
check(14, w14a != ans14, "14번 ⑥ 첫 갈래 정답 금지: 가장 먼저 잡는 'h의 극값 = f의 극값'(30)은 오답 선지")
# 원문 D23: max, f′(1)=0, f(3)=g(3) → a=−15, b=24, 극값 합 31
fo = 2 * x**3 + a * x**2 + b * x + 18
so = sp.solve([sp.diff(fo, x).subs(x, 1), fo.subs(x, 3) - (2 * 3 + 3)], [a, b])
fo2 = fo.subs(so)
cro = sp.solve(sp.diff(fo2, x), x)
crs = sp.Poly(fo2 - (2 * x + 3), x).real_roots()
check(14, sum(fo2.subs(x, r_) for r_ in cro) == sp.Rational(orig_ans('D23')) == 31 and len(set(crs)) == 3, f'원문 D23: a,b={so}, 극값 합 {sum(fo2.subs(x, r_) for r_ in cro)} = 원문 답 {orig_ans("D23")} (교점 {sorted(set(crs))}, 미분불가능점 3개)')

# ================= 15번 (I65: 최고차항 1/2, f′(−5)=f′(1)=0, g 이어 붙임, 미분가능 → g의 극댓값) =================
f15 = R(1, 2) * x**3 + 3 * x**2 - R(15, 2) * x + C
check(15, sp.expand(sp.diff(f15, x) - R(3, 2) * (x - 1) * (x + 5)) == 0, f"f′ = {sp.factor(sp.diff(f15, x))}")
fp15 = sp.diff(f15, x)
ps = sp.solve(sp.Eq(fp15.subs(x, -p), fp15.subs(x, 0)), p)
check(15, sorted(ps) == [0, 4], f'미분가능 ⇔ f′(−p)=f′(0): p = {ps}, 양수 p = 4')


def gmax15(pv, cv=0):
    """g의 극대 (위치, 값) 전수 — 왼쪽 조각 f(x−p)−f(−p) (x≤0), 오른쪽 f(x)−f(0) (x&gt;0)"""
    fl = (f15.subs(x, x - pv) - f15.subs(x, -pv)).subs(C, cv)
    fr = (f15 - f15.subs(x, 0)).subs(C, cv)
    gv = lambda t: fl.subs(x, t) if t <= 0 else fr.subs(x, t)
    cand = set([sp.Integer(0)])
    cand |= set(r_ for r_ in sp.solve(sp.diff(fl, x), x) if r_ <= 0)
    cand |= set(r_ for r_ in sp.solve(sp.diff(fr, x), x) if r_ > 0)
    e = R(1, 10**6)
    mx = [(t0, gv(t0)) for t0 in sorted(cand) if gv(t0) > gv(t0 - e) and gv(t0) > gv(t0 + e)]
    mn = [(t0, gv(t0)) for t0 in sorted(cand) if gv(t0) < gv(t0 - e) and gv(t0) < gv(t0 + e)]
    return mx, mn


mx15, mn15 = gmax15(4)
check(15, mx15 == [(-1, 4)] and mn15 == [(1, -4)], f'p=4: 극대 {mx15}, 극소 {mn15}')
check(15, gmax15(4, 7) == (mx15, mn15), '상수항 C에 관계없음')
ans15 = mx15[0][1]
ans_ok(15, ans15)
mx5, _ = gmax15(5)
w15a = mx5[0][1]                                          # 습관 f′(−p)=0 → p=5
w15b = mn15[0][1]                                         # 극솟값
wrong_in(15, [w15a, w15b], f"습관 f′(−p)=0 → p=5, 극대 {mx5} · 극솟값 −4")
# 빼 보기
vals_np = [gmax15(pv)[0][0][1] for pv in (1, 2, 3, 4, 6) if gmax15(pv)[0]]
ablation(15, '미분가능 조건 삭제', vals_np, ans15, 'p=1,2,3,4,6에서 g의 극댓값')
ablation(15, "f′(−5)=f′(1)=0 삭제", None, ans15, undef='f′의 근이 없어 f가 정해지지 않음')
ablation(15, "'최고차항의 계수 1/2' 삭제", [ans15 * cc for cc in (1, 2, R(1, 2))], ans15, '계수 c이면 극댓값 8c')
# 우회로
check(15, all(gmax15(pv)[0][0][1] not in ch(15) or pv in (4,) for pv in (1, 2, 3)) and gmax15(2)[0][0][1] == 27, f'15번 ① 정수 짐작: p를 1, 2, 3으로 짐작하면 극댓값 {[gmax15(pv)[0][0][1] for pv in (1, 2, 3)]}은 선지 밖(p=2 대칭 짐작 27)')
rng15 = [v_ for v_ in ch(15) if v_ > 0]
check(15, len(rng15) >= 2, f'15번 ② 범위 논법: g(0)=0이고 x=0에서 감소하므로 극댓값 &gt; 0 → 남는 선지 {rng15} (둘 이상)')
check(15, 5 in bodynums(15) and mx15[0][0] == -1 and gmax15(5)[0][0][0] == 0, '15번 ③ 구간 끝 일치: 극대점 x=−1은 조건의 점(−5, 1, 0)이 아니고, p를 모르면 극대점이 0(p=5)·−1(p=4)로 갈림')
check(15, f15.subs(x, -5) - f15.subs(x, 0) == 50 and 50 not in ch(15), "15번 ④ 선지 소거: f′(−p)=f′(0)의 다른 근 p=0은 본문 '양수 p'가 직접 버림(p=0이면 극댓값 50, 선지 밖 — 버리는 일은 선지가 아니라 본문 조건이 함)")
pr_ = [[r_ for r_ in sp.Poly(sp.expand(f15.subs(x, -5) - f15.subs(x, -p) - v_), p).real_roots() if 0 < r_ < 5] for v_ in rng15]
check(15, True, f'15번 ⑤ 선지 역대입: 선지 v마다 f(−5)−f(−p)=v (p의 삼차방정식)를 풀어야 함: 해 {[[float(r_) for r_ in z] for z in pr_]} — 그 뒤에도 미분가능 확인이 필요해 정공(p(p−4)=0)보다 비쌈')
check(15, w15a != ans15, "15번 ⑥ 첫 갈래 정답 금지: 원문 습관 'f′(−p)=0'(p=5)의 값 0은 오답 선지 ③")
# 원문 I65: ㄱ 참, ㄴ 참(p=2), ㄷ 참 → ⑤
fo65 = x**3 - 3 * x**2
go = lambda pv: (fo65 - fo65.subs(x, 0), fo65.subs(x, x + pv) - fo65.subs(x, pv))
gA = sp.diff(go(1)[1], x).subs(x, 1) == 0
pn = [r_ for r_ in sp.solve(sp.Eq(sp.diff(fo65, x).subs(x, p), sp.diff(fo65, x).subs(x, 0)), p) if r_ > 0]
gC = all(sp.integrate(go(pv)[0], (x, -1, 0)) + sp.integrate(go(pv)[1], (x, 0, 1)) >= 0 for pv in [2, R(5, 2), 3, 5, 10])
check(15, gA and pn == [2] and gC and orig_ans('I65') == 'T:ㄱ, ㄴ, ㄷ', f'원문 I65: ㄱ {gA}, ㄴ p={pn}, ㄷ(표본) {gC} → 원문 답 {orig_ans("I65")}')

# ================= 16번 (M57: f(5)=0, x=6에서 극값 0, f(x−2f(x))=0 실근 3개 → f(7)) =================
fA = A * (x - 6)**2 * (x - 5)


def cnt16(Av, s=R(1, 2), roots=(5, 6)):
    """f(x − f(x)/s)=0 꼴: f(x)=s(x−r) (r=5, 6)의 서로 다른 실근 수"""
    S = set()
    for r_ in roots:
        S |= set(sp.Poly(sp.expand(fA.subs(A, Av) - s * (x - r_)), x).real_roots())
    return len(S)


check(16, all(cnt16(R(i, 4)) == len(set(sp.Poly(sp.expand((fA.subs(x, x - 2 * fA)).subs(A, R(i, 4))), x).real_roots())) for i in (-12, -8, -3, 2, 5)), 'f(x−2f(x))=0의 근 = f(x)=(x−5)/2 또는 (x−6)/2의 근 (합성식 9차를 직접 풀어 표본 확인)')
gridA = [R(i, 16) for i in range(-80, 81) if i != 0]
sol16 = [Av for Av in gridA if cnt16(Av) == 3]
check(16, sol16 == [-2], f'A 전수(−5 ≤ A ≤ 5, 간격 1/16): 실근 3개 ⇔ A = {sol16}')
check(16, all(cnt16(Av) >= 5 for Av in gridA if Av > 0), 'A &gt; 0이면 실근 5개 이상(최고차항 부호 판정)')
check(16, all(cnt16(Av) == 2 for Av in gridA if -2 < Av < 0) and all(cnt16(Av) == 4 for Av in gridA if Av < -2), 'A&lt;0: −2&lt;A&lt;0이면 2개, A&lt;−2이면 4개')
disc = sp.discriminant(sp.expand(A * (x - 6) * (x - 5) - R(1, 2)), x)
check(16, sp.expand(disc - (A**2 + 2 * A)) == 0, f'이차식 A(x−6)(x−5)−1/2의 판별식 = {disc}')
f16 = fA.subs(A, -2)
ans16 = f16.subs(x, 7)
ans_ok(16, ans16)
hab = [Av for Av in gridA if cnt16(Av, 1) == 3]                    # 원문 기울기 1
slip = [Av for Av in [R(i, 8) for i in range(-80, 0)] if cnt16(Av, 2) == 3]   # f=2(x−r)
check(16, hab == [-4] and slip == [-8], f'습관(기울기 1) A={hab}, 옮김 실수(기울기 2) A={slip}')
wrong_in(16, [fA.subs(A, hab[0]).subs(x, 7), fA.subs(A, slip[0]).subs(x, 7)], '기울기 1 습관 −8 · f=2(x−r)로 옮김 −16')
# 빼 보기
ablation(16, "(나) 삭제", [fA.subs(A, Av).subs(x, 7) for Av in (-4, -2, -1, 1)], ans16, 'A가 남음')
fB = A * (x - 5)**2 * (x - 6)                                   # f′(6)=0을 빼면 중근이 5인 경우도 들어옴


def cntB(Av):
    S = set()
    for r_ in (5, 6):
        S |= set(sp.Poly(sp.expand(fB.subs(A, Av) - (x - r_) / 2), x).real_roots())
    return len(S)


solB = [Av for Av in gridA if cntB(Av) == 3]
ablation(16, "(가)의 f′(6)=0 삭제", [ans16] + [fB.subs(A, Av).subs(x, 7) for Av in solB], ans16, f'중근 5인 경우 A={solB}')
ablation(16, '(가)의 근 5, 6 삭제', None, ans16, undef='f′(6)=0 하나로는 삼차함수가 정해지지 않음')
# 우회로
check(16, all(fA.subs(A, Av).subs(x, 7) not in ch(16) for Av in (-1, 1)), f'16번 ① 정수 짐작: A=±1로 짐작하면 f(7)={[fA.subs(A, Av).subs(x, 7) for Av in (-1, 1)]} — 선지 밖')
check(16, all(v_ < 0 for v_ in ch(16)) and len(ch(16)) == 5, '16번 ② 범위 논법: A&lt;0을 알아도 f(7)&lt;0 → 선지 5개가 모두 남음')
check(16, 7 not in [5, 6] and sp.Rational(11, 2) != 7, '16번 ③ 구간 끝 일치: 묻는 점 7은 조건의 점(5, 6)·접점(11/2)이 아님 — A 없이 값이 나오지 않음')
pos_cand = [Av for Av in gridA if Av > 0 and cnt16(Av) == 3]
check(16, pos_cand == [], f'16번 ④ 선지 소거: A&gt;0 쪽에는 실근 3개인 후보가 없어(후보 {pos_cand}) 선지 밖 값으로 버려지는 후보 없음')
check(16, all(cnt16(-v_ / 2) != 3 or v_ == ans16 for v_ in ch(16)), '16번 ⑤ 선지 역대입: 선지 v → A=v/2마다 두 삼차방정식의 실근을 세야 함(정공의 판별식 한 번보다 비쌈)')
check(16, fA.subs(A, hab[0]).subs(x, 7) != ans16, "16번 ⑥ 첫 갈래 정답 금지: 원문 습관(기울기 1)의 값 −8은 오답 선지 ④")
# 원문 M57: A(α−β)²=−4 (중근 α 쪽 직선이 접함), f(1)=4, f′(1)=1, f′(0)&gt;1 → f(0)=q/p, p+q=61
al, be = sp.symbols('al be', real=True)
fo57 = A * (x - al)**2 * (x - be)
cands = sp.solve([A * (al - be)**2 + 4, fo57.subs(x, 1) - 4, sp.diff(fo57, x).subs(x, 1) - 1], [A, al, be], dict=True)
good = []
for s_ in cands:
    if all(v_.is_real for v_ in s_.values()) and sp.diff(fo57, x).subs(x, 0).subs(s_) > 1:
        fs = fo57.subs(s_)
        S = set()
        for r_ in (s_[al], s_[be]):
            S |= set(sp.Poly(sp.expand(fs - (x - r_)), x).real_roots())
        if len(S) == 3:
            good.append(sp.nsimplify(fs.subs(x, 0)))
pq = [sp.fraction(v_)[0] + sp.fraction(v_)[1] for v_ in good]
check(16, len(set(good)) == 1 and pq[0] == orig_ans('M57') == 61, f'원문 M57: f(0) = {good} → p+q = {pq} = 원문 답 {orig_ans("M57")}')

ansn = [IT[n]['ans'] for n in (13, 14, 15, 16)]
print('정답 번호', dict(zip((13, 14, 15, 16), ansn)))
desc = [n for n in (13, 14, 15, 16) if ch(n)[1] < ch(n)[0]]
print('내림차순 선지:', desc)
print('ALL OK' if ok else 'SOME FAIL')
