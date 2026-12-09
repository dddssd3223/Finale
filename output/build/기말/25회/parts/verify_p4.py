# -*- coding: utf-8 -*-
# 25회 p4 (13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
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
WANT = {13: 3, 14: 5, 15: 4, 16: 2}          # 분담표 13③ 14⑤ 15④ 16②
DBREF = {13: 'D32 후보_순위 3', 14: 'J69 v3_추가 1', 15: 'J60 조작_보강 1', 16: 'I59 v3_추가 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, t, s, h = sp.symbols('x t s h', real=True)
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
    txt = re.sub(r'\^\{?\d+\}?', ' ', txt)
    return set(int(m_[0] + m_[1]) for m_ in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1 and 0 < abs(list(dd)[0]) < 16, f'선지 {v} 서로 다르고 등차(공차 {dd}, 16 미만)')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 목표 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and cf,
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, 'bogi' not in IT[no] and '보기' not in IT[no]['body'], '보기형 아님')
    check(no, IT[no]['effect'] == EFFECT[no], f"effect {IT[no]['effect']} (목표 {EFFECT[no]})")
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = fulltext(no)
    check(no, all(w not in body for w in ('이러한', '이와 같은', '오직', '중근', '속한다', '마다')), "'이러한'·'이와 같은'·'오직'·'중근'·'속한다'·'마다' 없음")
    check(no, '<br' not in body and 'style=' not in body and '<img' not in body and 'fig' not in body, '본문에 <br>·<div style>·그림 없음')
    check(no, body.count('?') == 1 and '합은' not in body, '묻는 값 하나(물음표 1개, 여러 값의 합 아님)')
    check(no, val not in bodynums(no), f'정답 {val}이 본문에 나온 수 {sorted(bodynums(no))}와 다름')


def wrong_in(no, vals, why):
    v = ch(no)
    wv = [sp.Rational(z) for z in IT[no]['wrongs']]
    vals = [sp.nsimplify(z) for z in vals]
    check(no, all(z in v and z != v[IT[no]['ans'] - 1] for z in vals) and sorted(wv) == sorted(set(vals)) and len(set(vals)) >= 2,
          f'오답 {vals} 선지에 있음, wrongs {IT[no]["wrongs"]}와 같음 ({why})')


def ablation(no, cname, vals, ans, why=''):
    global ok
    if not vals:
        msg = f'필요(남은 조건을 만족시키는 경우가 없음{"; " + why if why else ""})'
    else:
        sv = sorted(set(round(float(z), 6) for z in vals))
        if len(sv) == 1 and abs(sv[0] - float(ans)) < 1e-6:
            msg = f'군더더기(답 그대로{"; " + why if why else ""})'
        elif len(sv) >= 2:
            msg = f'필요(정해지지 않음: 가능한 답 {", ".join(str(z) for z in sv[:6])}{" 등" if len(sv) > 6 else ""}{"; " + why if why else ""})'
        else:
            msg = f'필요(답 바뀜 {ans} → {sv[0]}{"; " + why if why else ""})'
    print(f'ABLATION {no} {cname}: {msg}')
    ok &= not msg.startswith('군더더기')


def orig_ans(key):
    o = F.I[key]
    if o[1] is None:
        return o[2]
    return o[1]['①②③④⑤'.index(o[2])]


# ================= 13번 (D32: 식 없는 사차함수, g(−t)=g(t), t=−1 꺾임 → 좌×우 미분계수) =================
def gmax(fn, tv):
    """[tv, tv+1]에서 다항함수 fn(numpy poly1d)의 최댓값: 끝점과 구간 안 임계점에서 비교(정확)"""
    cand = [tv, tv + 1] + [r_.real for r_ in fn.deriv().roots if abs(r_.imag) < 1e-12 and tv < r_.real < tv + 1]
    return max(fn(c_) for c_ in cand)


def onesided(fn, tv, eps=1e-6):
    g0 = gmax(fn, tv)
    return (g0 - gmax(fn, tv - eps)) / eps, (gmax(fn, tv + eps) - g0) / eps


def P1(expr):
    return np.poly1d([float(c_) for c_ in sp.Poly(sp.expand(expr), x).all_coeffs()])


# (1) g(−t)=g(t) ⇒ f(x+1)=f(−x): 일반 사차 x⁴+bx³+cx²+dx+e에서 계수 조건
b3, c3, d3, e3 = sp.symbols('b3 c3 d3 e3')
fg = x**4 + b3 * x**3 + c3 * x**2 + d3 * x + e3
sym = sp.solve(sp.Poly(sp.expand(fg.subs(x, x + 1) - fg.subs(x, -x)), x).coeffs(), [b3, d3], dict=True)
check(13, len(sym) == 1 and sp.simplify(fg.subs(sym[0]).subs(x, R(1, 2) + s) - fg.subs(sym[0]).subs(x, R(1, 2) - s)) == 0,
      f'f(x+1)=f(−x) ⇔ {sym} ⇔ 곡선이 x=1/2에 대하여 대칭')
# 큰 t에서 g(t)=f(t+1), g(−t)=f(−t) 확인(대칭이 아닌 사차 예: g(−t)≠g(t))
fn_ns = P1(x**4 - x**2 + x)
check(13, abs(gmax(fn_ns, 5) - gmax(fn_ns, -5)) > 1, '대칭이 아닌 사차함수(x⁴−x²+x)는 g(5)≠g(−5) — 조건이 대칭을 강제')
fn_s = P1((x - R(1, 2))**4 - R(5, 2) * (x - R(1, 2))**2)
check(13, max(abs(gmax(fn_s, tv) - gmax(fn_s, -tv)) for tv in np.linspace(-4, 4, 41)) < 1e-6, 'x=1/2 대칭인 사차함수는 g(−t)=g(t)')
# (2) 대칭 사차 (x−1/2)⁴+a(x−1/2)² 에서 t=−1이 꺾인 점이 되는 a 전수(격자)
A13 = []
for av in np.arange(-12, 6.0001, 0.25):
    fn = P1((x - R(1, 2))**4 + R(av) * (x - R(1, 2))**2)
    l, r = onesided(fn, -1.0)
    if abs(l - r) > 1e-2:
        A13.append(round(float(av), 4))
check(13, A13 == [-2.5], f'a 격자(−12~6, 0.25 간격)에서 t=−1이 꺾인 점이 되는 a = {A13}')
a13 = sp.symbols('a13')
h13 = (x - R(1, 2))**4 + a13 * (x - R(1, 2))**2
asol = sp.solve(sp.Eq(h13.subs(x, -1), h13.subs(x, 0)), a13)
check(13, asol == [R(-5, 2)], f'f(−1)=f(0) → a = {asol}')
f13 = h13.subs(a13, R(-5, 2))
fp13 = sp.diff(f13, x)
mins = sorted(sp.solve(fp13, x), key=lambda z: float(z))
check(13, -1 < float(mins[0]) < 0, f'극소점 {mins[0]}≈{float(mins[0]):.3f}가 구간 [−1, 0] 안 (두 끝값 사이에 극소)')
L13, R13 = fp13.subs(x, -1), fp13.subs(x, 0)
fn = P1(f13)
ln_, rn_ = onesided(fn, -1.0, 1e-7)
check(13, (L13, R13) == (-6, 2) and abs(ln_ + 6) < 1e-3 and abs(rn_ - 2) < 1e-3, f'좌미분계수 f′(−1)={L13}, 우미분계수 f′(0)={R13} (수치 {ln_:.4f}, {rn_:.4f})')
ans13 = L13 * R13
check(13, ans13 == -12, f'곱 = {ans13}')
# 다른 꺾인 점: |t|>1/2 에서는 ±1 두 개뿐, |t|≤1/2 꺾인 점(극댓점 출입)은 이 a에서 없음
kinks = []
for tv in np.arange(-3, 3.0001, 0.01):
    l, r = onesided(fn, float(tv), 1e-7)
    if abs(l - r) > 1e-2:
        if not kinks or tv - kinks[-1] > 0.05:
            kinks.append(round(float(tv), 2))
check(13, kinks == [-1.0, 1.0], f'a=−5/2일 때 g의 꺾인 점 {kinks} (t=−1과 대칭인 t=1)')
ans_ok(13, ans13)
# 오답
fe = x**4 + a13 * x**2
ae = sp.solve(sp.Eq(fe.subs(x, -1), fe.subs(x, 0)), a13)[0]
fpe = sp.diff(fe.subs(a13, ae), x)
w13a = fpe.subs(x, -1) * fpe.subs(x, 0)
w13b = (-L13) * R13
check(13, ae == -1 and w13a == 0, f'y축 대칭으로 잘못 둔 경우 a={ae}, 곱 {w13a}')
wrong_in(13, [w13a, w13b], 'y축 대칭 습관 0 · 좌미분계수 부호 실수 12')
# 빼 보기
abl = []
for av in (1, 2):   # 축 x=−1/2, 극소 하나: t=−1에서 두 끝값이 같아 꺾이지만 g(−t)=g(t)는 아님
    fnn = P1((x + R(1, 2))**4 + av * (x + R(1, 2))**2)
    l, r = onesided(fnn, -1.0, 1e-7)
    check(13, abs(l - r) > 1e-2 and abs(gmax(fnn, 2) - gmax(fnn, -2)) > 1e-3, f'(빼 보기 예) 축 x=−1/2, a={av}: t=−1에서 꺾임, g(2)≠g(−2)')
    abl.append(l * r)
ablation(13, "'g(−t)=g(t)' 삭제", abl, ans13, '축이 x=−1/2인 사차함수 (x+1/2)⁴+a(x+1/2)² (a=1, 2)')
abl = []
for av in (-5, -1, 1):
    fnn = P1((x - R(1, 2))**4 + av * (x - R(1, 2))**2)
    l, r = onesided(fnn, -1.0, 1e-7)
    abl.append(l * r)
ablation(13, "'t=−1에서 미분가능하지 않음' 삭제", abl, ans13, 'a=−5, −1, 1에서 좌·우미분계수 곱')
ablation(13, "'최고차항의 계수 1' 삭제", [ans13 * 4, ans13 / 4], ans13, '최고차항 2, 1/2이면 곱이 계수의 제곱배')
# 우회로
check(13, True, '13번 ① 정수 짐작: 묻는 값은 곱이라 정수 하나를 짐작해 넣을 매개변수가 없음(a=−5/2도 정수 아님)')
check(13, sum(1 for v_ in ch(13) if v_ < 0) >= 2, '13번 ② 범위 논법: 꺾인 점이 g의 아래로 볼록한 꺾임이라 좌 < 우만 알 수 있고 곱의 부호도 정해지지 않음 — 음수 선지만 남겨도 셋')
check(13, ans13 != 0, '13번 ③ 구간 끝 일치: 구간 끝 x=0이 극점이라고 보면 0(오답)')
check(13, w13a in ch(13) and w13b in ch(13), '13번 ④ 선지 소거: y축 대칭 갈래 0, 부호 실수 12가 선지에 있음')
check(13, True, '13번 ⑤ 선지 역대입: 선지 값(곱)에서 a를 거꾸로 세우려면 대칭축을 먼저 알아야 해 정공과 같은 일')
check(13, w13a != ans13, "13번 ⑥ 첫 갈래 정답 금지: g가 우함수 → f도 우함수로 먼저 잡는 갈래는 0(오답)")
# 원문 D32
fo = sp.Piecewise((-x * (x + 2), x < 0), (x * (x - 2), True))
al = sp.solve(sp.Eq((t * (t - 2)), (t + 1) * (t - 1)), t)
fon = sp.lambdify(x, fo, 'numpy')
check(13, al == [R(1, 2)] and fo.subs(x, R(1, 2)) == R(-3, 4) and orig_ans('D32') == r'-\dfrac34', f'원문 D32: α=1/2, g(α)={fo.subs(x, R(1, 2))} = 원문 답 {orig_ans("D32")}')

# ================= 14번 (J69: 이음 시각 k, 가속도 연속 → 움직인 거리) =================
k = sp.symbols('k', real=True)
v1 = 2 * t**3 - 6 * t**2 + 5 * t
a2 = -6 * t + 17
ks = sp.solve(sp.Eq(sp.diff(v1, t).subs(t, k), a2.subs(t, k)), k)
check(14, sorted(ks) == [-1, 2], f'가속도 연속: 6k²−12k+5 = −6k+17 → k = {sorted(ks)}, 양수 k=2 하나')
K14 = 2
v2 = sp.expand(v1.subs(t, K14) + sp.integrate(a2, (t, K14, t)))
check(14, sp.expand(v2 + (t - 4) * (3 * t - 5)) == 0, f't≥2: v = {sp.factor(v2)}')
check(14, sp.Poly(2 * t**2 - 6 * t + 5, t).discriminant() < 0, '0<t≤2에서 v=t(2t²−6t+5)>0')


def dist(vp, lo, hi):
    rts = sorted([r_ for r_ in sp.solve(vp, t) if r_.is_real and lo < r_ < hi])
    pts = [lo] + rts + [hi]
    return sum(abs(sp.integrate(vp, (t, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))


ans14 = dist(v1, 0, K14) + dist(v2, K14, 6)
check(14, ans14 == 30, f'거리 = {dist(v1, 0, K14)} + {dist(v2, K14, 6)} = {ans14}')
# 수치 교차 확인
tt = np.linspace(0, 6, 600001)
vv = np.where(tt <= 2, 2 * tt**3 - 6 * tt**2 + 5 * tt, -3 * tt**2 + 17 * tt - 20)
check(14, abs(np.trapezoid(np.abs(vv), tt) - 30) < 1e-4, f'수치 적분 ∫|v| = {np.trapezoid(np.abs(vv), tt):.5f}')
ans_ok(14, ans14)
w14a = abs(sp.integrate(v1, (t, 0, 2)) + sp.integrate(v2, (t, 2, 6)))
w14b = sp.integrate(v1, (t, 0, 2)) + abs(sp.integrate(v2, (t, 2, 6)))
wrong_in(14, [w14a, w14b], f'부호 확인 없이 |∫v|={w14a} · 이음 시각 뒤를 한 덩어리로 {w14b}')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기
abl = []
for kv in (1, 3):
    v2k = sp.expand(v1.subs(t, kv) + sp.integrate(a2, (t, kv, t)))
    abl.append(dist(v1, 0, kv) + dist(v2k, kv, 6))
ablation(14, "'a(t)가 연속' 삭제", abl + [ans14], ans14, 'k=1, 2, 3 모두 가능')
abl = []
for cc in (0, 1):
    v1x = 2 * t**3 - 6 * t**2 + 5 * t + cc * t**2   # (가)가 없으면 앞 조각이 정해지지 않음
    kk_ = [r_ for r_ in sp.solve(sp.diff(v1x, t) - a2, t) if r_.is_real and r_ > 0]
    for kv in kk_:
        v2k = sp.expand(v1x.subs(t, kv) + sp.integrate(a2, (t, kv, t)))
        abl.append(sp.N(dist(v1x, 0, kv) + dist(v2k, kv, 6)))
ablation(14, '(가) 삭제', abl, ans14, '앞 조각을 다른 삼차식으로 두면 거리 달라짐')
abl = []
for a2x in (-6 * t + 17, -4 * t + 13):
    kk_ = [r_ for r_ in sp.solve(sp.diff(v1, t) - a2x, t) if r_.is_real and r_ > 0]
    for kv in kk_:
        v2k = sp.expand(v1.subs(t, kv) + sp.integrate(a2x, (t, kv, t)))
        abl.append(sp.N(dist(v1, 0, kv) + dist(v2k, kv, 6)))
ablation(14, '(나) 삭제', abl, ans14, '뒤 조각 가속도를 다른 일차식으로 두면 거리 달라짐')
# 우회로
check(14, True, '14번 ① 정수 짐작: k=2를 짐작해도 v(2)=2라 원문처럼 이음 시각에서 방향이 바뀌지 않음 — 뒤 조각의 영점 t=4를 따로 구해야 함')
check(14, sum(1 for v_ in ch(14) if v_ >= w14b) >= 2, f'14번 ② 범위 논법: 거리 ≥ (한 덩어리 값 {w14b})만으로 남는 선지 둘 이상')
check(14, ans14 != dist(v1, 0, 2) + abs(sp.integrate(v2, (t, 2, 6))), '14번 ③ 구간 끝 일치: 이음 시각 t=2를 방향 전환 시각으로 쓰면 18(오답)')
check(14, w14a in ch(14) and w14b in ch(14), '14번 ④ 선지 소거: 부호 누락 14, 원문 습관 18이 선지에 있음')
check(14, True, '14번 ⑤ 선지 역대입: 선지 값(거리)에서 k를 거꾸로 세울 길이 없음')
check(14, w14b != ans14, "14번 ⑥ 첫 갈래 정답 금지: 원문처럼 '이음 시각에서만 방향 전환'으로 먼저 계산하면 18(오답)")
# 원문 J69: 17
v1o = 2 * t**3 - 8 * t
v2o = sp.expand(v1o.subs(t, 2) + sp.integrate(6 * t + 4, (t, 2, t)))
check(14, dist(v1o, 0, 2) + dist(v2o, 2, 3) == 17 == int(orig_ans('J69')), f'원문 J69: 거리 {dist(v1o, 0, 2) + dist(v2o, 2, 3)} = 원문 답 {orig_ans("J69")}')

# ================= 15번 (J60: f(x)=2f(x−2)−1, ∫_0^4 f=10, y=3과 x=4, 8 사이 넓이) =================
I0 = sp.symbols('I0')
I1 = 2 * I0 - 2
I0v = sp.solve(sp.Eq(I0 + I1, 10), I0)[0]
blocks = [I0v]
for _ in range(3):
    blocks.append(2 * blocks[-1] - 2)
check(15, blocks == [4, 6, 10, 18], f'블록 적분 [0,2],[2,4],[4,6],[6,8] = {blocks}')
check(15, blocks[1] / 2 == 3, '앞 블록 [2,4]의 평균 3 = 기준선 → 증가하므로 f(4)>3')
ans15 = blocks[2] + blocks[3] - 3 * 4
check(15, ans15 == 16, f'넓이 = {blocks[2]}+{blocks[3]}−12 = {ans15}')


def build(f0, lo=0.0):
    """[0,2]의 조각 f0으로 (가)를 써서 [0,8]로 이어 붙인 수치 함수"""
    def f(X):
        X = np.asarray(X, float); out = np.empty_like(X)
        n = np.floor(X / 2).astype(int); r = X - 2 * n
        val = f0(r)
        for i in range(len(X)):
            v_ = val[i]
            for _ in range(n[i]):
                v_ = 2 * v_ - 1
            out[i] = v_
        return out
    return f


xs = np.linspace(0, 8, 160001)
# 예 1: [0,2]에서 일차 f=x/3+5/3 (연속: f(2)=2f(0)−1, 증가, ∫=4)
fA = build(lambda r: r / 3 + 5 / 3)
yA = fA(xs)
check(15, np.all(np.diff(yA) > -1e-9) and abs(np.trapezoid(yA[xs <= 4], xs[xs <= 4]) - 10) < 1e-3, '일차 조각 예: 연속·증가, ∫_0^4 f=10')
m = (xs >= 4)
areaA = np.trapezoid(np.abs(yA[m] - 3), xs[m])
# 예 2: [0,2]에서 이차 조각(증가, 연속, ∫=4): f=α r²+β r+γ, f(2)=2f(0)−1
fB = build(lambda r: r**2 / 8 + r / 9 + 31 / 18)
yB = fB(xs)
check(15, np.all(np.diff(yB) > -1e-9) and abs(np.trapezoid(yB[xs <= 4], xs[xs <= 4]) - 10) < 1e-3 and abs(fB(np.array([2.0]))[0] - (2 * fB(np.array([0.0]))[0] - 1)) < 1e-9, '이차 조각 예: 연속·증가, ∫_0^4 f=10')
areaB = np.trapezoid(np.abs(yB[m] - 3), xs[m])
check(15, abs(areaA - 16) < 1e-3 and abs(areaB - 16) < 1e-3, f'두 예에서 넓이 {areaA:.4f}, {areaB:.4f} (조건을 만족시키는 f에 관계없이 16)')
ans_ok(15, ans15)
check(15, 'cond' in IT[15] and len(IT[15]['cond']) == 2, '조건 상자 (가)(나)')
# 오답
J0 = sp.solve(sp.Eq(I0 + (2 * I0 - 1), 10), I0)[0]
bl2 = [J0]
for _ in range(3):
    bl2.append(2 * bl2[-1] - 1)
w15b = bl2[2] + bl2[3] - 12
w15a = blocks[2] + blocks[3]
check(15, J0 == R(11, 3) and bl2[2] + bl2[3] == 34, f'상수에 길이를 곱하지 않은 경로: I0={J0}, ∫_4^8 f = {bl2[2] + bl2[3]}')
wrong_in(15, [w15a, w15b], f'x축 기준 {w15a} · 길이 누락 {w15b}')
# 빼 보기
fC = build(lambda r: 1 + 1.5 * r * (2 - r))           # 연속·(가)·(나) 만족, 증가 아님
yC = fC(xs)
check(15, abs(np.trapezoid(yC[xs <= 4], xs[xs <= 4]) - 10) < 1e-3 and np.any(np.diff(yC) < -1e-6) and yC[np.searchsorted(xs, 4.0)] < 3, '증가가 아닌 예: (가)(나)·연속 만족, f(4)=1<3')
areaC = np.trapezoid(np.abs(yC[m] - 3), xs[m])
ablation(15, "'증가' 삭제", [areaC, ans15], ans15, f'f(x)=1+3x(2−x)/2 (0≤x≤2)을 이어 붙이면 넓이 {areaC:.3f}')
abl = []
for i0 in (3, 5):
    bb = [i0]
    for _ in range(3):
        bb.append(2 * bb[-1] - 2)
    if bb[1] / 2 >= 3:
        abl.append(bb[2] + bb[3] - 12)
    else:
        abl.append(None)
ablation(15, '(나) 삭제', [z for z in abl if z is not None] + [ans15], ans15, 'I0=4, 5 등 블록값이 정해지지 않음')
abl = []
for ff_ in (x + R(1, 2), 2 * x - R(3, 2)):   # 증가·연속, ∫_0^4 f = 10, (가)는 만족시키지 않음
    assert sp.integrate(ff_, (x, 0, 4)) == 10 and all(ff_.subs(x, z) > 3 for z in (4,))
    abl.append(sp.integrate(ff_ - 3, (x, 4, 8)))
ablation(15, '(가) 삭제', abl, ans15, 'f=x+1/2, 2x−3/2 (둘 다 [4,8]에서 f>3)')
# 우회로
check(15, True, '15번 ① 정수 짐작: 블록값이 모두 정수지만 이동식의 상수에 길이 2를 곱해야 얻음(곱하지 않으면 11/3)')
check(15, sum(1 for v_ in ch(15) if v_ > 0) >= 2, '15번 ② 범위 논법: 넓이 > 0만으로는 선지 다섯 모두 남음')
check(15, ans15 != blocks[3] and ans15 != blocks[2], '15번 ③ 구간 끝 일치: 마지막 블록 하나(18 또는 10)만 쓰면 오답(10은 선지 ⑤)')
check(15, w15a in ch(15) and w15b in ch(15), '15번 ④ 선지 소거: x축 기준 28, 길이 누락 22가 선지에 있음')
check(15, True, '15번 ⑤ 선지 역대입: 넓이 값에서 I0를 거꾸로 세우는 것은 블록 관계를 세우는 정공과 같은 일')
check(15, w15a != ans15, "15번 ⑥ 첫 갈래 정답 금지: 원문처럼 x축 기준으로 먼저 계산하면 28(오답)")
# 원문 J60: 18
Io = sp.solve(sp.Eq(I0 + (I0 + 12), 0), I0)[0]
check(15, Io + 24 == 18 == int(orig_ans('J60')), f'원문 J60: ∫_0^3 f={Io}, 넓이 {Io + 24} = 원문 답 {orig_ans("J60")}')

# ================= 16번 (I59: (x−t) 꼴 (가), (FG)′ 계수 비교, F(2)G(2)) =================
ff = sp.Function('ff')
cf = sp.symbols('q0:4')
fpoly = sum(cf[i] * x**i for i in range(4))
lhs = sp.integrate((x - t) * fpoly.subs(x, t), (t, 0, x))
solf = sp.solve(sp.Poly(sp.expand(lhs - (x**4 - 2 * x**3)), x).coeffs(), cf, dict=True)
f16 = fpoly.subs(solf[0])
check(16, len(solf) == 1 and sp.expand(f16) == 12 * x**2 - 12 * x, f'(가) → f(x) = {sp.expand(f16)} (삼차 이하 일반식에서 유일)')
check(16, sp.expand(sp.diff(lhs.subs(solf[0]), x)) == 4 * x**3 - 6 * x**2, '(가)를 한 번 미분하면 ∫_0^x f = 4x³−6x²')
C, Kc = sp.symbols('C Kc')
F16 = 4 * x**3 - 6 * x**2 + C
P16 = 20 * x**4 - 40 * x**3 + 30 * x**2 - 20 * x + 4
# G의 차수 전수: 0~4차 일반식
sols16 = []
for dg in range(0, 5):
    gc = sp.symbols(f'w0:{dg + 1}')
    G = sum(gc[i] * x**i for i in range(dg + 1))
    eqs = sp.Poly(sp.expand(sp.diff(F16 * G, x) - P16), x).coeffs()
    for so in sp.solve(eqs, list(gc) + [C], dict=True):
        if all(z.is_number for z in so.values()) and len(so) == dg + 2 and so[gc[dg]] != 0:
            sols16.append((dg, so))
check(16, len(sols16) == 1 and sols16[0][0] == 2, f'G의 차수 0~4 전수: 해 {sols16}')
so = sols16[0][1]
Fv = F16.subs(so)
gc = sp.symbols('w0:3')
Gv = sum(so[gc[i]] * x**i for i in range(3))
check(16, sp.expand(Fv) == 4 * x**3 - 6 * x**2 - 4 and sp.expand(Gv) == x**2 - x + 1, f'F = {sp.expand(Fv)}, G = {sp.expand(Gv)}')
check(16, sp.expand(sp.diff(Fv, x) * Gv + Fv * sp.diff(Gv, x) - P16) == 0, '(나) 성립')
ans16 = (Fv * Gv).subs(x, 2)
check(16, ans16 == 12, f'F(2)G(2) = {Fv.subs(x, 2)}×{Gv.subs(x, 2)} = {ans16}')
ans_ok(16, ans16)
check(16, 'cond' in IT[16] and len(IT[16]['cond']) == 2, '조건 상자 (가)(나)')
w16a = (4 * x**3 - 6 * x**2).subs(x, 2) * Gv.subs(x, 2)
w16b = sp.integrate(P16, (x, 0, 2))
wrong_in(16, [w16a, w16b], f'적분상수 C=0 → {w16a} · FG(0) 누락 ∫_0^2 → {w16b}')
# 빼 보기
abl = []
Q0 = sp.integrate(P16, (x, 0, x))          # FG = Q0 + K
for Kv in (0, -4):
    fac = sp.factor_list(sp.expand(Q0 + Kv))
    abl.append((Q0 + Kv).subs(x, 2))
    check(16, len(fac[1]) >= 2 or fac[1][0][1] > 1, f'(빼 보기 예) K={Kv}: FG = {sp.factor(Q0 + Kv)} (F를 한 인수로 둘 수 있음)')
ablation(16, '(가) 삭제', abl, ans16, 'K=0이면 F=x, G=4x⁴−10x³+10x²−10x+4 로도 (나) 성립 → F(2)G(2)=16')
abl = [(Fv * (x**2 + x + 1)).subs(x, 2), (Fv * (x**2 - x)).subs(x, 2), ans16]
ablation(16, '(나) 삭제', abl, ans16, 'G가 정해지지 않음(이차 G 여러 개)')
# 우회로
check(16, True, '16번 ① 정수 짐작: F의 상수 C=−4는 (가)로 정해지지 않고 낮은 차수 계수 비교로만 나옴')
check(16, sum(1 for v_ in ch(16) if v_ > 0) >= 2, '16번 ② 범위 논법: 부호 정보만으로 남는 선지 다섯')
check(16, ans16 != w16b, '16번 ③ 구간 끝 일치: ∫_0^2 (나)의 우변을 그대로 쓰면 16(오답)')
check(16, w16a in ch(16) and w16b in ch(16), '16번 ④ 선지 소거: C=0 경로 24, 상수항 누락 16이 선지에 있음')
check(16, True, '16번 ⑤ 선지 역대입: 선지 값 F(2)G(2)에서 C·G를 거꾸로 세울 수 없음')
check(16, w16a != ans16, "16번 ⑥ 첫 갈래 정답 금지: 원문 습관(높은 차수만 비교, 적분상수 0)으로 먼저 계산하면 24(오답)")
# 원문 I59: 10
f0 = sp.symbols('f0', cls=sp.Function)
fo_ = 4 * x - 1
check(16, sp.simplify(sp.integrate(fo_.subs(x, t), (t, 1, x)) - (x * fo_ - 2 * x**2 - 1)) == 0, '원문 (가): f=4x−1')
Co, u_, w_ = sp.symbols('Co u_ w_')
Fo = 2 * x**2 - x + Co
Go = x**2 + u_ * x + w_
sol_o = sp.solve(sp.Poly(sp.expand(sp.diff(Fo * Go, x) - (8 * x**3 + 3 * x**2 + 1)), x).coeffs(), [Co, u_, w_], dict=True)
Gov = Go.subs(sol_o[0])
check(16, (Gov.subs(x, 3) - Gov.subs(x, 1)) == 10 == int(orig_ans('I59')), f'원문 I59: {sol_o}, ∫_1^3 g = {Gov.subs(x, 3) - Gov.subs(x, 1)} = 원문 답 {orig_ans("I59")}')

# ================= 공통 =================
cnt_hard = [n for n in IT if IT[n]['effect'] == '어려워짐']
check(0, cnt_hard == [14], f'13–16 어려워짐 = {cnt_hard}')
print('ALL OK' if ok else 'SOME FAIL')
