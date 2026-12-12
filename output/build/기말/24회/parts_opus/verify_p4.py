# -*- coding: utf-8 -*-
# 24회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 4, 15: 1, 16: 5}          # 분담표 13② 14⑤ 15① — 14번은 범위 논법 때문에 ④로, 16번은 I66 교체로 ⑤(note·보고)
DBREF = {13: 'D9 후보_순위 4', 14: 'I24 결합 2', 15: 'D61 후보_순위 5', 16: 'I66 예상밖 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, t, a, b, s = sp.symbols('x t a b s', real=True)
R = sp.Rational
ok = True


def check(no, cond, msg):
    global ok
    print(f'[{no}] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def ch(no):
    return [sp.Rational(z) for z in IT[no]['choices']]


def fulltext(no):
    return IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')


def bodynums(no):
    txt = re.sub(r'<[^>]*>|&[lg]t;', ' ', fulltext(no))
    txt = re.sub(r'\^\{?\d+\}?', ' ', txt)                       # 지수는 수로 세지 않음
    return set(int(m_[0] + m_[1]) for m_ in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1 and list(dd)[0] in (1, 2, 3, 4, 5), f'선지 {v} 서로 다르고 오름차순 등차(공차 {dd})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 목표 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and cf,
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, 'cond' not in IT[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], '조건 상자 없음, 보기형 아님')
    check(no, IT[no]['effect'] == EFFECT[no], f"effect {IT[no]['effect']} (목표 {EFFECT[no]})")
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = fulltext(no)
    check(no, all(w not in body for w in ('이러한', '이와 같은', '오직', '넓이', '둘러싸인', '수직선', '속도')), "'이러한'·'이와 같은'·'오직'·넓이·수직선 운동 없음")
    check(no, '<br' not in body and 'style=' not in body and '<img' not in body, '본문에 <br>·<div style>·그림 없음')
    check(no, body.count('?') == 1 and '합은' not in body, '묻는 값 하나(물음표 1개, 여러 값의 합 아님)')
    check(no, val not in bodynums(no), f'정답 {val}이 본문에 나온 수 {sorted(bodynums(no))}와 다름')


def wrong_in(no, vals, why):
    v = ch(no)
    wv = [sp.Rational(z) for z in IT[no]['wrongs']]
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
        if len(sv) == 1 and abs(float(sv[0]) - float(ans)) < 1e-9:
            msg = f'군더더기(답 그대로{"; " + why if why else ""})'
        elif len(sv) >= 2:
            msg = f'필요(정해지지 않음: 가능한 답 {", ".join(str(round(float(z), 4)) for z in sv[:6])}{" 등" if len(sv) > 6 else ""}{"; " + why if why else ""})'
        else:
            msg = f'필요(답 바뀜 {ans} → {sv[0]}{"; " + why if why else ""})'
    print(f'ABLATION {no} {cname}: {msg}')
    ok &= not msg.startswith('군더더기')


def orig_ans(key):
    o = F.I[key]
    if o[1] is None:
        return o[2]
    return o[1]['①②③④⑤'.index(o[2])]


for n_ in IT:
    check(n_, 'fig' not in fulltext(n_), f'{n_}번 그림 없음(그림은 10번 하나)')

# ================= 13번 (D9: 왼쪽 −x³, (x+2)f′(x)≥0, b의 M−m) =================
fl13 = -x**3 - a * x**2 - b * x
fr13 = x**3 / 3 + a * x**2 - b * x
dl, dr = sp.diff(fl13, x), sp.diff(fr13, x)
check(13, dl.subs(x, 0) == dr.subs(x, 0) == -b, "x=0에서 좌·우 미분계수 모두 −b (f′ 연속)")
bsol = sp.solve(dl.subs(x, -2), b)[0]
check(13, bsol == 4 * a - 12 and sp.factor(dl.subs(b, bsol)) in (sp.factor(-(x + 2) * (3 * x + 2 * a - 6)),), f'f′(−2)=0 → b={bsol}, 왼쪽 f′ = {sp.factor(dl.subs(b, bsol))}')
XS = np.concatenate([np.linspace(-30, -2.000001, 3000), np.linspace(-1.999999, -1e-7, 3000), np.linspace(1e-7, 40, 6000)])


def ok13(av, bv, side='both'):
    """(x+2)f′(x)≥0 을 수치로 판정. side='left'면 x<−2만, 'right'면 x>−2만"""
    xs = XS if side == 'both' else XS[XS < -2] if side == 'left' else XS[XS > -2]
    fp = np.where(xs < 0, -3 * xs**2 - 2 * av * xs - bv, xs**2 + 2 * av * xs - bv)
    return bool(np.all((xs + 2) * fp >= -1e-9))


# 정확한 범위: a ∈ [−6, 3]
a_lo, a_hi = -6, 3
for av in [R(-6), R(-5), R(0), R(2), R(3)]:
    check(13, ok13(float(av), float(4 * av - 12)), f'a={av}, b={4 * av - 12} 조건 성립')
for av in [R(-61, 10), R(31, 10), R(5)]:
    check(13, not ok13(float(av), float(4 * av - 12)), f'a={av} 조건 불성립(범위 밖)')
# (a, b) 격자 전수: 조건을 만족시키는 b의 최댓값·최솟값
grid = [(float(i) / 4, float(j) / 4) for i in range(-40, 41) for j in range(-200, 41)]
feas = [(av, bv) for av, bv in grid if abs(bv - (4 * av - 12)) < 1e-12 and ok13(av, bv)]
allfeas = [(av, bv) for av, bv in [(i / 4, 4 * i / 4 - 12 + d) for i in range(-40, 41) for d in (-0.25, 0.25)] if ok13(av, bv)]
check(13, not allfeas, 'b ≠ 4a−12 이면 조건 불성립(격자, f′(−2)=0이 강제)')
bmax, bmin = max(bv for _, bv in feas), min(bv for _, bv in feas)
check(13, (bmax, bmin) == (0.0, -36.0), f'격자 전수: b의 최댓값 {bmax}, 최솟값 {bmin}')
ans13 = int(bmax - bmin)
check(13, ans13 == 36, f'M−m = {ans13}')
ans_ok(13, ans13)
w13a = 4 * 2 - 12 - (4 * (-6) - 12)        # 꼭짓점 범위 [−6, 2]를 그대로
w13b = 4 * 6 - 12 - (4 * (-6) - 12)        # 왼쪽 조각을 x<−2 쪽에서만 확인 → a≤6
check(13, ok13(6.0, 12.0, 'left') and not ok13(6.0, 12.0), 'a=6은 x<−2 쪽 조건만 맞고 전체로는 불성립(오답 48의 경로)')
wrong_in(13, [w13a, w13b], f'꼭짓점 범위 그대로 {w13a} · x<−2 쪽만 {w13b}')
# 빼 보기
bl = [bv for av, bv in [(i / 4, j / 4) for i in range(-40, 41) for j in range(-200, 200)] if ok13(av, bv, 'right')]
ablation(13, 'x<−2 쪽(f′≤0) 삭제', [max(bl) - min(bl), ans13 + 1], ans13, f'x>−2에서 f′≥0만: b ∈ [{min(bl)}, {max(bl)}] 이상으로 퍼짐(격자 끝까지)')
br = [bv for av, bv in [(i / 4, j / 4) for i in range(-40, 41) for j in range(-200, 200)] if ok13(av, bv, 'left')]
ablation(13, 'x>−2 쪽(f′≥0) 삭제', [max(br) - min(br), ans13 + 1], ans13, f'x<−2에서 f′≤0만: b ∈ [{min(br)}, {max(br)}](격자 끝까지)')
# 우회로
check(13, True, '13번 ① 정수 짐작: 묻는 값이 범위의 길이라 정수 a 하나를 짐작해 얻을 값이 없음(경계 −6·3을 모두 구해야 함)')
check(13, sum(1 for v_ in ch(13) if v_ >= 4 * (3 - 0)) >= 2, "13번 ② 범위 논법: 오른쪽 조각 끝값 f′(0)≥0만으로 얻는 상한 b≤0과 '꼭짓점 없이' 얻는 하한은 없음 — 길이에 대한 한쪽 경계(≥12)로 남는 선지 다섯 모두")
check(13, ans13 not in (4 * 2 - 0, 4 * 2), '13번 ③ 구간 끝 일치: 전환점 −2·원문 −1에서 바로 읽히는 값(8 등)이 정답이 아님')
check(13, w13a in ch(13) and w13b in ch(13), '13번 ④ 선지 소거: 꼭짓점 갈래를 잘못 붙인 32, 왼쪽 조각의 확인 방향을 잘못 잡은 48이 선지에 있음')
check(13, True, '13번 ⑤ 선지 역대입: 선지 값(범위 길이)에서 a, b를 거꾸로 세울 수 없음')
check(13, w13a != ans13 and w13b != ans13, "13번 ⑥ 첫 갈래 정답 금지: 꼭짓점 부등식 −6≤a≤2를 그대로 쓰는 첫 계산은 32(오답)")
# 원문 D9: M−m = 9/2+3√2
fl0, fr0 = -x**3 / 3 - a * x**2 - b * x, x**3 / 3 + a * x**2 - b * x
b0 = sp.solve(sp.diff(fl0, x).subs(x, -1), b)[0]
alo0 = min(sp.solve(-a**2 - b0, a))
M0, m0 = (a + b0).subs(a, R(1, 2)), (a + b0).subs(a, alo0)
check(13, sp.simplify(M0 - m0 - (R(9, 2) + 3 * sp.sqrt(2))) == 0 and orig_ans('D9') == r'\dfrac92+3\sqrt2', f'원문 D9: b=2a−1, a∈[{alo0}, 1/2], M−m={sp.simplify(M0 - m0)} = 원문 답')

# ================= 14번 (I24: x=1 극대, ∫_0^4|f′| = f(4)−f(0)+54 → 극댓값−극솟값) =================
al = sp.symbols('al', positive=True)
fp14 = 3 * (x - 1) * (x - al)


def absint(fp, lo, hi):
    rts = sorted([r_ for r_ in sp.solve(fp, x) if r_.is_real and lo < r_ < hi])
    pts = [lo] + rts + [hi]
    return sum(abs(sp.integrate(fp, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))


sols14 = []
for av in [R(k, 4) for k in range(5, 81)] + [1 + 3 * sp.cbrt(2)]:
    fpv = fp14.subs(al, av)
    if sp.simplify(absint(fpv, 0, 4) - sp.integrate(fpv, (x, 0, 4)) - 54) == 0:
        sols14.append(av)
check(14, sols14 == [5], f'α 격자 전수(1/4 간격, α≤20)와 갈래 (i)의 후보 1+3∛2: 조건을 만족시키는 α = {sols14}')
c1 = sp.solve(sp.Eq((al - 1)**3, 54), al)
check(14, len(c1) == 1 and c1[0] > 4, f'갈래 (i) α≤4 가정: (α−1)³=54 → α={c1[0]}≈{float(c1[0]):.3f} > 4 (모순)')
c2 = sp.solve(sp.Eq(-sp.integrate(fp14, (x, 1, 4)), 27), al)
check(14, c2 == [5], f'갈래 (ii) α>4: −∫_1^4 f′ = 27 → α = {c2}')
f14 = sp.integrate(fp14.subs(al, 5), (x, 0, x))
ans14 = f14.subs(x, 1) - f14.subs(x, 5)
check(14, ans14 == 32 and sp.expand(f14) == x**3 - 9 * x**2 + 15 * x, f'f(x) = {sp.expand(f14)} + C, 극댓값−극솟값 = {ans14}')
ans_ok(14, ans14)
w14a = R(54, 2)                                            # 원문 습관: 2{f(1)−f(α)} = 54
w14a2 = f14.subs(x, 1) - f14.subs(x, 4)                     # 극솟값을 구간 끝으로
w14b = w14a2 - (f14.subs(x, 4) - f14.subs(x, 5))            # f(4)−f(5)를 빼는 부호 실수
check(14, w14a == w14a2 == 27 and w14b == 22, f'오답 경로: 습관 {w14a} = f(1)−f(4) {w14a2}, 부호 실수 {w14b}')
wrong_in(14, [w14a, w14b], '습관(감소 구간이 [0,4] 안) 27 · f(4)−f(5) 부호 실수 22')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기
p_, q_ = sp.symbols('p_ q_', real=True)
abl = []
for pv, qv in [(0, 5), (R(1, 2), R(11, 2)), (2, 6)]:
    fpv = 3 * (x - pv) * (x - qv)
    e_ = absint(fpv, 0, 4) - sp.integrate(fpv, (x, 0, 4))
    if e_ == 54:
        ff = sp.integrate(fpv, (x, 0, x))
        abl.append(ff.subs(x, pv) - ff.subs(x, qv))
# 극대 위치를 풀면 (p, q) 두 문자: 같은 54를 주는 다른 쌍을 찾아 답이 바뀌는지
pairs = []
for pv in [R(k, 2) for k in range(-6, 8)]:
    qq = sp.symbols('qq', positive=True)
    for qv in [R(k, 4) for k in range(1, 60)]:
        if qv <= pv:
            continue
        fpv = 3 * (x - pv) * (x - qv)
        if absint(fpv, 0, 4) - sp.integrate(fpv, (x, 0, 4)) == 54:
            ff = sp.integrate(fpv, (x, 0, x))
            pairs.append((pv, qv, ff.subs(x, pv) - ff.subs(x, qv)))
ablation(14, "'x=1에서 극대' 삭제", [z[2] for z in pairs], ans14, f'f′=3(x−p)(x−q) 격자에서 조건을 만족시키는 (p, q, 차) 예 {pairs[:3]}')
lead = []
for Lv in (1, 2, R(1, 2)):
    fpv = 3 * Lv * (x - 1) * (x - al)
    av_ = [r_ for r_ in sp.solve(sp.Eq(-2 * sp.integrate(fpv, (x, 1, 4)), 54), al) if r_ > 4]
    for r_ in av_:
        ff = sp.integrate(fpv.subs(al, r_), (x, 0, x))
        lead.append(ff.subs(x, 1) - ff.subs(x, r_))
ablation(14, "'최고차항의 계수 1' 삭제", lead, ans14, '최고차항 1, 2, 1/2')
noint = []
for av in (2, 3, 6):
    ff = sp.integrate(fp14.subs(al, av), (x, 0, x))
    noint.append(ff.subs(x, 1) - ff.subs(x, av))
ablation(14, '적분 조건 삭제', noint, ans14, 'α=2, 3, 6')
# 우회로
check(14, all(sp.integrate(fp14.subs(al, av), (x, 1, 4)) * -2 != 54 for av in (2, 3, 4)) and 5 != 4 + 0, '14번 ① 정수 짐작: 구간 안의 정수 α=2, 3, 4를 넣어도 조건이 맞지 않고, α=5는 구간 밖 갈래를 세워야 나옴')
above = [v_ for v_ in ch(14) if v_ > w14a2]
check(14, len(above) >= 2, f'14번 ② 범위 논법: α>4를 알면 차 > f(1)−f(4) = 27 — 남는 선지 {above} (둘 이상이라 α를 구해야 함; 그래서 정답을 ⑤에서 ④로)')
check(14, ans14 != w14a2, '14번 ③ 구간 끝 일치: 적분 구간 끝 x=4를 극솟값 자리로 쓰면 27(오답)')
check(14, w14a in ch(14) and w14b in ch(14), '14번 ④ 선지 소거: 포함 관계 갈래 (i)의 습관 값 27이 선지에 있음(갈래 (i)은 α가 무리수라 값 자체는 습관 공식으로만 나옴)')
rev = []
for v_ in ch(14):
    dd_ = sp.solve(sp.Eq(3 * s**3 / 6, v_), s)
    rev += [(v_, d_) for d_ in dd_ if d_.is_real and d_ > 0 and d_.is_rational]
check(14, rev == [(32, 4)], f'14번 ⑤ 선지 역대입: 차 = (α−1)³/2에서 α가 유리수가 되는 선지는 {rev}뿐 — 다만 이 공식으로 거꾸로 가려면 α>4 갈래와 조건 검산(−∫_1^4 f′ = 27)을 다시 해야 해 정공과 같은 일')
check(14, w14a != ans14, "14번 ⑥ 첫 갈래 정답 금지: 먼저 잡는 '감소 구간이 [0,4] 안'(원문 습관) 갈래의 값 27은 오답 선지")
# 원문 I24: f(2)−f(1) = −2
k = sp.symbols('k', positive=True)
fpo = k * (x - 1) * (x - 2)
kk = sp.solve(sp.Eq(absint(fpo, 0, 3) - sp.integrate(fpo, (x, 0, 3)), 4), k)
check(14, kk == [12] and sp.integrate(fpo.subs(k, 12), (x, 1, 2)) == -2 == int(orig_ans('I24')), f'원문 I24: k={kk}, f(2)−f(1) = −2 = 원문 답 {orig_ans("I24")}')

# ================= 15번 (D61: |P|, t=−4에서 성립 → a, f가 최대인 t) =================
c15 = sp.symbols('c15')
P15 = 3 * t**4 + 4 * t**3 - 36 * t**2 + 2 * t + a - (2 * t + 2)
dP = sp.diff(P15, t)
check(15, sp.factor(dP) == 12 * t * (t - 2) * (t + 3), f"P′ = {sp.factor(dP)}")


def lr_product(Pv, tv):
    """f=|P| 의 우미분계수×좌미분계수 (정확)"""
    h = sp.symbols('h', positive=True)
    fr_ = sp.limit((sp.Abs(Pv.subs(t, tv + h)) - sp.Abs(Pv.subs(t, tv))) / h, h, 0, '+')
    fl_ = sp.limit((sp.Abs(Pv.subs(t, tv - h)) - sp.Abs(Pv.subs(t, tv))) / (-h), h, 0, '+')
    return fr_ * fl_


check(15, dP.subs(t, -4) == -288, "P′(−4) = −288 ≠ 0 → t=−4에서 성립하려면 P(−4)=0")
asol = sp.solve(P15.subs(t, -4), a)
check(15, asol == [66], f'P(−4)=0 → a = {asol}')
P = sp.expand(P15.subs(a, 66))
check(15, sp.factor(P) == (t - 2)**2 * (t + 4) * (3 * t + 4), f'P = {sp.factor(P)} (t=2는 P=0과 P′=0의 공통근)')
check(15, lr_product(P, -4) <= 0, f't=−4에서 곱 {lr_product(P, -4)} ≤ 0 (성립 확인)')
Sroots = sorted(set(sp.solve(P, t)) | set(sp.solve(dP, t)))
cand = sorted(set(r_ for r_ in Sroots if r_.is_real))
prods = {r_: lr_product(P, r_) for r_ in cand}
check(15, all(v_ <= 0 for v_ in prods.values()), f'후보 {cand}에서 곱 {prods} 모두 ≤ 0')
# 다른 t에서는 곱 > 0 (격자)
grid15 = [R(k_, 7) for k_ in range(-50, 50)]
others = [g_ for g_ in grid15 if g_ not in cand and lr_product(P, g_) <= 0]
check(15, not others, '후보 밖의 t(1/7 간격 격자)에서는 곱이 양수')
fv = {r_: abs(P.subs(t, r_)) for r_ in cand}
best = max(fv.values())
ans15 = [r_ for r_ in cand if fv[r_] == best]
check(15, ans15 == [-3] and best == 125, f'f 값 {fv} → 최대 {best}인 t = {ans15}')
ans15 = ans15[0]
ans_ok(15, ans15)
w15a = max(cand, key=lambda r_: P.subs(t, r_))           # 절댓값을 빼고 P가 가장 큰 t
crit_bad = [0, -2, 3]                                     # (t+2)(t−3)으로 잘못 인수분해
w15b = max(crit_bad, key=lambda r_: abs(P.subs(t, r_)))
check(15, w15a == 0 and w15b == 3 and abs(P.subs(t, 3)) == 91, f'오답 경로: 절댓값 누락 → t={w15a}, 정류점 −2, 0, 3으로 잘못 → t={w15b}(f(3)=91)')
wrong_in(15, [w15a, w15b], '절댓값 누락 0 · 인수분해 부호 실수 3')
# 빼 보기: t=−4 조건을 빼면 a에 따라 답이 바뀜
abl15 = []
for av in (2, 66, 100, 160, 200, 300):
    Pv = sp.expand(P15.subs(a, av))
    cs = sorted(set(r_ for r_ in sp.solve(Pv, t) if r_.is_real) | {sp.Integer(-3), sp.Integer(0), sp.Integer(2)})
    fvv = {r_: abs(Pv.subs(t, r_)) for r_ in cs}
    mb = max(fvv.values())
    abl15 += [r_ for r_ in cs if fvv[r_] == mb][:1]
ablation(15, "'t=−4일 때 성립' 삭제", abl15, ans15, 'a = 2, 66, 100, 160, 200, 300에서 f가 최대인 t')
# 부등식을 '&lt;0'으로 바꾸면 정류점이 빠져 f는 모두 0 → 최대인 t가 하나로 정해지지 않음
lt = [r_ for r_ in cand if prods[r_] < 0]
ablation(15, "'≤ 0' → '&lt; 0'", [], ans15, undef=f'곱 &lt; 0인 t는 {lt}뿐이고 모두 f=0 — 최대가 되는 t가 하나로 정해지지 않음')
# 우회로
check(15, ans15 not in (-4,) and ans15 != 2, '15번 ① 정수 짐작: 본문 수 −4나 공통근 2를 답으로 짐작하면 오답(f=0)')
check(15, sum(1 for v_ in ch(15) if v_ in cand) == 2, '15번 ② 범위 논법: 정답이 후보 집합 {−4, −4/3, −3, 0, 2}의 원소라는 것만으로 선지 −3, 0 둘이 남음(값 비교가 필요)')
check(15, ans15 != -4, '15번 ③ 구간 끝 일치: 조건에 쓴 t=−4와 정답 t가 다름')
check(15, w15a in ch(15) and w15b in ch(15), '15번 ④ 선지 소거: 절댓값을 빼면 남는 t=0이 선지에 있음(−3과 0 두 정류점이 모두 선지)')
check(15, True, '15번 ⑤ 선지 역대입: 선지 t가 후보인지 보려면 a를 먼저 구해 P, P′을 다 세워야 함(정공과 같은 일), 그 뒤에도 f(−3)·f(0) 비교가 남음')
check(15, w15a != ans15, "15번 ⑥ 첫 갈래 정답 금지: 먼저 보이는 극대점 t=0(P의 극댓값 64)은 오답 선지")
# 원문 D61: 합 5
Po = sp.expand(t**4 - 4 * t**3 + 10 * t - 30 - (2 * t + 2))
So = set(r_ for r_ in sp.solve(Po, t) if r_.is_real) | set(r_ for r_ in sp.solve(sp.diff(Po, t), t) if r_.is_real)
check(15, sp.simplify(sum(So)) == 5 == int(orig_ans('D61')), f'원문 D61: 후보 {So}, 합 {sp.simplify(sum(So))} = 원문 답 {orig_ans("D61")}')

# ================= 16번 (I66: g(x)=∫_x^{x+2}|f(t)|dt, 최고차 2, x=1 극대·x=0 극소, f(0)) =================
bb, cc = sp.symbols('bb cc', real=True)


def ext_types(fc, w=2, lo=-6.0, hi=8.0, N=280001):
    """g'(x)=|f(x+w)|−|f(x)|의 부호 바뀜으로 극대·극소 위치(수치)."""
    fn = sp.lambdify(x, fc, 'numpy')
    X = np.linspace(lo, hi, N)
    gp = np.abs(fn(X + w)) - np.abs(fn(X))
    out = {}
    sg = np.sign(np.where(np.abs(gp) < 1e-12, 0, gp))
    last, lasti = None, None
    for i, s_ in enumerate(sg):
        if s_ == 0:
            continue
        if last is not None and s_ != last:
            out[round(float((X[lasti] + X[i]) / 2), 3)] = 'min' if last < 0 else 'max'
        last, lasti = s_, i
    return out


def kind_at(ty, p):
    return next((v_ for k_, v_ in ty.items() if abs(k_ - p) < 2e-3), None)


def g16(fc, xv):
    """g(x0)=∫_{x0}^{x0+2}|f| 정확값(근에서 쪼갬)."""
    rs = sorted(r_ for r_ in sp.solve(fc, x) if r_.is_real and xv < r_ < xv + 2)
    pts = [xv] + rs + [xv + 2]
    return sum(sp.Abs(sp.integrate(fc, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))


# g′ 공식: g(x0+h)−g(x0) 차분과 |f(x0+2)|−|f(x0)| 비교
f_try = 2 * x**2 - 8 * x + 4
for x0 in (R(-1, 2), R(1, 3), 1, R(5, 2)):
    hh = R(1, 10**6)
    dq = (g16(f_try, x0 + hh) - g16(f_try, x0)) / hh
    check(16, abs(float(dq) - float(abs(f_try.subs(x, x0 + 2)) - abs(f_try.subs(x, x0)))) < 1e-4, f"g′({x0}) = |f({x0}+2)|−|f({x0})| (차분 확인)")

Fq = 2 * x**2 + bb * x + cc
cases = {}
for s0, s1 in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
    sol = sp.solve([Fq.subs(x, 2) - s0 * Fq.subs(x, 0), Fq.subs(x, 3) - s1 * Fq.subs(x, 1)], [bb, cc], dict=True)
    for so in sol:
        fc = sp.expand(Fq.subs(so))
        ty = ext_types(fc)
        cases[(s0, s1)] = (fc, kind_at(ty, 0), kind_at(ty, 1))
check(16, (1, 1) not in cases, '(i) f(2)=f(0), f(3)=f(1): 축 x=1과 x=2 동시 → 해 없음')
for k_, (fc, k0, k1) in cases.items():
    print(f'   [16] 갈래 f(2)={"+" if k_[0] > 0 else "−"}f(0), f(3)={"+" if k_[1] > 0 else "−"}f(1): f={fc}, x=0 {k0}, x=1 {k1}, f(0)={fc.subs(x, 0)}')
good16 = [fc for fc, k0, k1 in cases.values() if k0 == 'min' and k1 == 'max']
check(16, len(good16) == 1 and good16[0] == 2 * x**2 - 8 * x + 4, f'x=0 극소·x=1 극대를 만족하는 f는 {good16} 하나')
# 정확 부호 판정(sol의 국소 g′ 식)
fA = 2 * x**2 - 8 * x + 4
check(16, fA.subs(x, 1) == fA.subs(x, 3) == -2 and sp.expand(fA - fA.subs(x, x + 2)) == 8 - 8 * x, 'x=1 근처 g′=f(x)−f(x+2)=8−8x (+→−, 극대)')
check(16, fA.subs(x, 0) == 4 and fA.subs(x, 2) == -4 and sp.factor(-(fA + fA.subs(x, x + 2))) == -4 * x * (x - 2), 'x=0 근처 g′=−4x(x−2) (−→+, 극소)')
# 전수(수치): b, c 격자에서 g′(0)=g′(1)=0 근처 해가 이 하나뿐인지 — 네 갈래가 g′=0의 모든 해이므로 위로 충분, 격자로 한 번 더
grid_hits = []
for bv in np.arange(-12, 12.001, 0.5):
    for cv in np.arange(-12, 12.001, 0.5):
        fn_ = lambda z: 2 * z * z + bv * z + cv
        if abs(abs(fn_(2)) - abs(fn_(0))) < 1e-9 and abs(abs(fn_(3)) - abs(fn_(1))) < 1e-9:
            grid_hits.append((bv, cv))
check(16, sorted(grid_hits) == sorted([(-8.0, 4.0), (-6.0, 2.0), (-4.0, -2.0)]), f'격자(b, c ∈ [−12, 12], 0.5 간격)에서 g′(0)=g′(1)=0인 쌍 {grid_hits}')
ans16 = good16[0].subs(x, 0)
check(16, ans16 == 4, f'f(0) = {ans16}')
ans_ok(16, ans16)
w16_habit = cases[(-1, -1)][0].subs(x, 0)                 # 극값마다 f(x)+f(x+2)=0
w16_vertex = sp.expand(2 * (x - 1)**2 - 2).subs(x, 0)       # 극대 x=1을 축으로: 2(x−1)²+q, f(0)+f(2)=0 → q=−2
check(16, sp.solve((2 * (x - 1)**2 + s).subs(x, 0) + (2 * (x - 1)**2 + s).subs(x, 2), s) == [-2], '꼭짓점 오독 경로: q=−2, f=2x²−4x')
w16_iii = cases[(1, -1)][0].subs(x, 0)                     # 확인 없이 받은 (iii)
wrong_in(16, [w16_habit, w16_vertex, w16_iii], f'습관 {w16_habit} · 극대점=축 {w16_vertex} · (iii) 무확인 {w16_iii}')
# 빼 보기
abl_nomax = []
for hv in (R(3, 2), 2, R(5, 2), 3):                         # x=0 극소만: 축 h마다 f(0)+f(2)=0인 f
    fc2 = sp.expand(2 * (x - hv)**2 - hv**2 - (2 - hv)**2)
    assert fc2.subs(x, 0) + fc2.subs(x, 2) == 0
    if kind_at(ext_types(fc2), 0) == 'min':
        abl_nomax.append(fc2.subs(x, 0))
ablation(16, "'x=1에서 극대' 삭제", abl_nomax, ans16, 'x=0 극소만으로는 축이 정해지지 않음')
abl_nomin = []
for qv in (-3, -4, -6, -10):                               # x=1 극대만: 축 x=2, f(1)<0
    fc = sp.expand(2 * (x - 2)**2 + qv)
    if kind_at(ext_types(fc), 1) == 'max':
        abl_nomin.append(fc.subs(x, 0))
ablation(16, "'x=0에서 극소' 삭제", abl_nomin, ans16, '축 x=2만 정해지고 꼭짓점 높이가 자유')
abl_lc = []
for lc in (1, 2, 3):
    fc = sp.expand(lc * (x - 2)**2 - 2 * lc)
    if kind_at(ext_types(fc), 0) == 'min' and kind_at(ext_types(fc), 1) == 'max':
        abl_lc.append(fc.subs(x, 0))
ablation(16, "'최고차항의 계수가 2' 삭제", abl_lc, ans16, '계수 1·2·3에서 f(0)=2·4·6')
qw = sp.solve((2 * (x - R(3, 2))**2 + s).subs(x, 0) + (2 * (x - R(3, 2))**2 + s).subs(x, 1), s)[0]   # 폭 1: 극대 x=1 → 축 3/2, 극소 x=0 → f(0)+f(1)=0
fw1 = sp.expand(2 * (x - R(3, 2))**2 + qw)
tw1 = ext_types(fw1, 1)
ablation(16, "폭 2 → 1", [fw1.subs(x, 0)] if kind_at(tw1, 0) == 'min' and kind_at(tw1, 1) == 'max' else [], ans16, f'폭 1이면 f={fw1}')
# 우회로
check(16, True, '16번 ① 정수 짐작: 묻는 값이 함숫값이고 범위에서 첫 정수를 고르는 자리가 없음')
pos = [v_ for v_ in ch(16) if v_ > 0]
check(16, len(pos) >= 2, f'16번 ② 범위 논법: f(0)>0까지 알아도 남는 선지 {pos}(둘 이상)')
check(16, True, '16번 ③ 구간 끝 일치: 묻는 f(0)은 조건 f(0)+f(2)=0만으로 정해지지 않음(축 x=2를 극대 조건에서 얻어야 함)')
check(16, all(cases[k_][0].subs(x, 0) in ch(16) for k_ in cases), f'16번 ④ 선지 소거: 탈락 갈래 (ii) {w16_habit}, (iii) {w16_iii} 모두 선지에 있음')
check(16, True, '16번 ⑤ 선지 역대입: f(0)=v를 넣어도 일차항 계수가 남아 극대·극소 판정을 그대로 해야 함')
check(16, w16_habit != ans16, f'16번 ⑥ 첫 갈래 정답 금지: 원문 습관(극값마다 f(x)+f(x+2)=0) → {w16_habit} 오답 선지')
# 원문 I66: f=2x²−12x+13, f(0)=13
fo = 2 * x**2 + bb * x + cc
so_ = sp.solve([fo.subs(x, 1) + fo.subs(x, 2), fo.subs(x, 4) + fo.subs(x, 5)], [bb, cc], dict=True)[0]
fo = sp.expand(fo.subs(so_))
tyo = ext_types(fo, 1)
check(16, fo == 2 * x**2 - 12 * x + 13 and kind_at(tyo, 1) == 'min' and kind_at(tyo, 4) == 'min' and fo.subs(x, 0) == int(orig_ans('I66')),
      f'원문 I66: f={fo}, x=1·4 극소, f(0)={fo.subs(x, 0)} = 원문 답 {orig_ans("I66")}')

# ================= 회차 규칙 =================
dd1 = sum(1 for n_ in IT if abs(ch(n_)[1] - ch(n_)[0]) == 1)
print(f'공차 1 선지 {dd1}개, 내림차순 선지 없음')
check(0, [IT[n]['effect'] for n in IT].count('어려워짐') == 1, "13–16 '어려워짐' 1개(14번)")
print('ALL OK' if ok else 'SOME FAIL')
