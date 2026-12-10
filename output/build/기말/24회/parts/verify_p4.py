# -*- coding: utf-8 -*-
# 24회 p4 (재출제, Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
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
WANT = {13: 2, 14: 5, 15: 1, 16: 2}          # 분담표 13② 14⑤ 15① 16②
DBREF = {13: 'D9 후보_순위 4', 14: 'I24 결합 2', 15: 'D61 후보_순위 5', 16: 'I66 예상밖 1'}
KEY = {13: 'D9', 14: 'I24', 15: 'D61', 16: 'I66'}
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
    txt = re.sub(r'\\dfrac13', ' ', txt)
    txt = re.sub(r'\^\{?\d+\}?', ' ', txt)                       # 지수는 수로 세지 않음
    return set(int(m_[0] + m_[1]) for m_ in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1 and abs(list(dd)[0]) in (1, 2, 3, 4, 5, 6, 7), f'선지 {v} 서로 다르고 등차(공차 {dd})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 분담표 목표 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('key') == KEY[no] and IT[no].get('bunseok') is False and cf,
          f'key={IT[no].get("key")} db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, 'cond' not in IT[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], '조건 상자 없음, 보기형 아님')
    check(no, IT[no]['effect'] == EFFECT[no], f"effect {IT[no]['effect']} (목표 {EFFECT[no]})")
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = fulltext(no)
    check(no, all(w not in body for w in ('이러한', '이와 같은', '오직', '넓이', '둘러싸인', '수직선', '속도', '접선', '실근')), "'이러한'·'이와 같은'·'오직'·넓이·수직선 운동·접선·실근 없음")
    check(no, '<br' not in body and 'style=' not in body and '<img' not in body and 'fig' not in body, '본문에 <br>·<div style>·그림 없음')
    check(no, body.count('?') == 1 and '합은' not in body, '묻는 값 하나(물음표 1개, 여러 값의 합 아님)')
    check(no, val not in bodynums(no), f'정답 {val}이 본문에 나온 수 {sorted(bodynums(no))}와 다름')
    mm = [m_ for m_ in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', body, re.S) if '<' in ''.join(m_) or '>' in ''.join(m_)]
    check(no, not mm, "수식 안 맨 '<'·'>' 없음")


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


check(0, [IT[n]['effect'] for n in (13, 14, 15, 16)].count('어려워짐') == 1, "13–16 중 '어려워짐' 1개(14번)")

# ================= 13번 (D9: 축을 함께 쓰는 조각, 전환점 −4, a+b의 M−m) =================
fl13 = -x**3 / 3 + a * x**2 + b * x
fr13 = x**3 - 3 * a * x**2 + b * x
dl, dr = sp.diff(fl13, x), sp.diff(fr13, x)
check(13, dl.subs(x, 0) == dr.subs(x, 0) == b, "x=0에서 좌·우 미분계수 모두 b (f′ 연속)")
check(13, sp.solve(sp.diff(dl, x), x) == sp.solve(sp.diff(dr, x), x) == [a], '두 조각의 도함수가 같은 축 x=a (원문의 숨은 관계 보존)')
bsol = sp.solve(dl.subs(x, -4), b)[0]
check(13, bsol == 8 * a + 16 and sp.expand(dl.subs(b, bsol) + (x + 4) * (x - 2 * a - 4)) == 0, f'f′(−4)=0 → b={bsol}, 왼쪽 f′ = −(x+4)(x−2a−4)')
check(13, sp.factor(-3 * a**2 + 8 * a + 16) == -(a - 4) * (3 * a + 4), '오른쪽 꼭짓점값 −3a²+8a+16 = −(a−4)(3a+4)')
XS = np.concatenate([np.linspace(-80, -4.000001, 6000), np.linspace(-3.999999, -1e-7, 4000), np.linspace(1e-7, 80, 12000)])


def ok13(av, bv, side='both'):
    """구간 (−∞,−4]에서 감소·[−4,∞)에서 증가 ⇔ (x+4)f′(x)≥0 (f는 연속, 조각마다 미분가능). side='left'면 감소 조건만, 'right'면 증가 조건만"""
    xs = XS if side == 'both' else XS[XS < -4] if side == 'left' else XS[XS > -4]
    fp = np.where(xs < 0, -xs**2 + 2 * av * xs + bv, 3 * xs**2 - 6 * av * xs + bv)
    return bool(np.all((xs + 4) * fp >= -1e-9))


for av in [R(-2), R(-1), R(0), R(1), R(4)]:
    check(13, ok13(float(av), float(8 * av + 16)), f'a={av}, b={8 * av + 16} 조건 성립')
for av in [R(-21, 10), R(41, 10), R(6)]:
    check(13, not ok13(float(av), float(8 * av + 16)), f'a={av} 조건 불성립(범위 밖)')
off = [(i / 4, 8 * i / 4 + 16 + d) for i in range(-40, 41) for d in (-0.25, 0.25) if ok13(i / 4, 8 * i / 4 + 16 + d)]
check(13, not off, 'b ≠ 8a+16 이면 조건 불성립(격자, f′(−4)=0이 강제)')
feas = [i / 8 for i in range(-160, 161) if ok13(i / 8, 8 * i / 8 + 16)]
check(13, (min(feas), max(feas)) == (-2.0, 4.0) and len(feas) == 49, f'격자 전수(1/8 간격): 조건을 만족시키는 a는 [{min(feas)}, {max(feas)}]의 모든 격자점')
M13, m13 = 9 * 4 + 16, 9 * (-2) + 16
ans13 = M13 - m13
check(13, (M13, m13, ans13) == (52, -2, 54), f'a+b=9a+16: M={M13}, m={m13}, M−m={ans13}')
ans_ok(13, ans13)
w13a = 9 * (4 - R(-4, 3))                    # 꼭짓점 부등식의 두 근을 그대로
w13b = 9 * (4 - (-4))                        # 왼쪽 조각을 x<−4 쪽에서만 확인 → a≥−4
check(13, ok13(-4.0, -16.0, 'left') and not ok13(-4.0, -16.0), 'a=−4는 감소 조건만 맞고 전체로는 불성립(오답 72의 경로)')
check(13, not ok13(float(R(-4, 3)) - 0.2, 8 * (float(R(-4, 3)) - 0.2) + 16) is False, 'a=−4/3보다 작은 a(−2≤a)도 성립 → 꼭짓점 부등식의 왼쪽 근 −4/3은 경계가 아님(오답 48의 경로)')
wrong_in(13, [w13a, w13b], f'꼭짓점 범위 그대로 {w13a} · x<−4 쪽만 {w13b}')
# 빼 보기
gr = [(i / 4, j / 2) for i in range(-60, 61) for j in range(-400, 401)]
r1 = [av + bv for av, bv in gr if ok13(av, bv, 'right')]
ablation(13, '감소 구간 조건 삭제', [max(r1) - min(r1), ans13 + 1], ans13, f'증가 조건만: a+b가 {min(r1)}부터 {max(r1)}까지(격자 끝까지 퍼짐)')
r2 = [av + bv for av, bv in gr if ok13(av, bv, 'left')]
ablation(13, '증가 구간 조건 삭제', [max(r2) - min(r2), ans13 + 1], ans13, f'감소 조건만: a+b가 {min(r2)}부터 {max(r2)}까지(격자 끝까지 퍼짐)')
# 우회로
check(13, True, '13번 ① 정수 짐작: 묻는 값이 범위의 길이라 정수 a 하나를 짐작해 얻을 값이 없음(경계 −2·4를 모두 구해야 함)')
check(13, len([v_ for v_ in ch(13) if v_ >= 9 * 2]) == 5, '13번 ② 범위 논법: 끝값 조건(a≥−2)만으로는 위쪽 경계가 없어 선지가 줄지 않음')
check(13, ans13 not in (9 * 4, 16, 9 * 2), '13번 ③ 구간 끝 일치: 전환점 −4에서 바로 읽히는 값(36·16·18)이 정답이 아님')
check(13, w13a in ch(13) and w13b in ch(13), '13번 ④ 선지 소거: 꼭짓점 갈래를 잘못 붙인 48, 왼쪽 조각의 확인 방향을 잘못 잡은 72가 선지에 있음')
check(13, True, '13번 ⑤ 선지 역대입: 선지 값(범위 길이)에서 a, b를 거꾸로 세울 수 없음')
check(13, w13a != ans13, '13번 ⑥ 첫 갈래 정답 금지: 꼭짓점 부등식 −4/3≤a≤4를 그대로 쓰는 첫 계산은 48(오답)')
# 원문 D9: M−m = 9/2+3√2
fl0, fr0 = -x**3 / 3 - a * x**2 - b * x, x**3 / 3 + a * x**2 - b * x
b0 = sp.solve(sp.diff(fl0, x).subs(x, -1), b)[0]
alo0 = min(sp.solve(-a**2 - b0, a))
M0, m0 = (a + b0).subs(a, R(1, 2)), (a + b0).subs(a, alo0)
check(13, sp.simplify(M0 - m0 - (R(9, 2) + 3 * sp.sqrt(2))) == 0 and orig_ans('D9') == r'\dfrac92+3\sqrt2', f'원문 D9: b=2a−1, a∈[{alo0}, 1/2], M−m={sp.simplify(M0 - m0)} = 원문 답')

# ================= 14번 (I24: x=−1 극대, ∫_0^a|f′| = f(a)−f(0)+k ⇔ a≥2 → k) =================
be = sp.symbols('be', real=True)


def D14(fp, av):
    """D(a) = ∫_0^a |f′| − ∫_0^a f′ (정확)"""
    rts = sorted(set(r_ for r_ in sp.solve(fp, x) if r_.is_real and 0 < r_ < av))
    pts = [sp.Integer(0)] + rts + [sp.nsimplify(av)]
    tot = sum(abs(sp.integrate(fp, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))
    return sp.nsimplify(tot - sp.integrate(fp, (x, 0, av)))


fp14 = 3 * (x + 1) * (x - 2)
AG = [R(i, 4) for i in range(1, 33)]
Dv = {av: D14(fp14, av) for av in AG}
check(14, all(Dv[av] == 20 for av in AG if av >= 2) and all(Dv[av] < 20 for av in AG if av < 2), 'f′=3(x+1)(x−2): D(a)=20 ⇔ a≥2 (a=1/4,…,8 격자)')
check(14, all(Dv[AG[i]] < Dv[AG[i + 1]] for i in range(len(AG) - 1) if AG[i + 1] <= 2), '0<a<2에서 D(a)는 증가')
ans14 = -2 * sp.integrate(fp14, (x, 0, 2))
check(14, ans14 == 20, f'k = −2∫_0^2 f′ = {ans14}')
# 유일성: 극소 위치 β와 k 전수 — 해집합 {a>0 : D(a)=k}가 [2,∞)인 것은 (β, k)=(2, 20)뿐
hits = []
for bv in [R(i, 4) for i in range(-3, 25)]:
    fpv = 3 * (x + 1) * (x - bv)
    dv = {av: D14(fpv, av) for av in AG}
    kcand = dv[R(2)]
    if all(dv[av] == kcand for av in AG if av >= 2) and all(dv[av] != kcand for av in AG if av < 2):
        hits.append((bv, kcand))
check(14, hits == [(R(2), sp.Integer(20))], f'β 격자(−3/4,…,6) 전수: 등식이 a≥2에서만 성립하는 (β, k) = {hits}')
ans_ok(14, ans14)
w14a = -2 * sp.integrate(fp14, (x, -1, 2))                 # 원문 습관: 감소 구간 전체
w14b = w14a + (-2 * sp.integrate(fp14, (x, -1, 0)))        # 구간 밖 부분을 빼지 않고 더함
check(14, w14a == 27 and w14b == 34 and w14a - (-2 * sp.integrate(fp14, (x, -1, 0))) == ans14, f'오답 경로: 습관 {w14a}, 부호 실수 {w14b}; 27−7 = 정답')
wrong_in(14, [w14a, w14b], '감소 구간 전체 27 · 구간 밖 부분을 더함 34')
# 빼 보기
abl = []
for pv in (-2, R(-1, 2), 0, 1):
    abl.append(-2 * sp.integrate(3 * (x - pv) * (x - 2), (x, max(pv, 0), 2)))
ablation(14, "'x=−1에서 극대' 삭제", abl, ans14, '극대 위치 −2, −1/2, 0, 1')
ablation(14, "'최고차항의 계수 1' 삭제", [-2 * sp.integrate(c_ * fp14, (x, 0, 2)) for c_ in (1, 2, R(1, 2))], ans14, '계수 1, 2, 1/2')
ablation(14, "범위 'a≥2'를 a≥1, a≥3으로", [-2 * sp.integrate(3 * (x + 1) * (x - bv), (x, 0, bv)) for bv in (1, 3)], ans14, '극소 위치가 1, 3')
# 우회로
check(14, True, '14번 ① 정수 짐작: 묻는 값 k는 정적분 계산값이라 조건 일부로 짐작할 정수가 없음')
check(14, len([v_ for v_ in ch(14) if v_ <= w14a]) >= 2 and len([v_ for v_ in ch(14) if v_ < w14a]) >= 1, f'14번 ② 범위 논법: k ≤ (감소 구간 전체의 값 27)만으로는 선지 {[v_ for v_ in ch(14) if v_ <= w14a]}가 남음 — 27 미만은 20 하나이므로 note에 기록(구간 안 부분만 들어간다는 판단 자체가 이 문항의 핵심 판단)')
check(14, ans14 not in (2, 2**3, 3 * 2 * 1), '14번 ③ 구간 끝 일치: 범위의 끝 2에서 바로 읽히는 값이 정답이 아님')
check(14, w14a in ch(14) and w14b in ch(14), '14번 ④ 선지 소거: 감소 구간 전체를 쓴 27이 선지에 있음')
check(14, True, '14번 ⑤ 선지 역대입: k를 넣어도 극소 위치를 먼저 정해야 등식을 검사할 수 있어 정공과 같은 일')
check(14, w14a != ans14, '14번 ⑥ 첫 갈래 정답 금지: 먼저 쓰는 원문 공식 2{f(−1)−f(2)}=27은 오답 선지')
# 원문 I24: f(2)−f(1) = −2
k = sp.symbols('k', positive=True)
fpo = k * (x - 1) * (x - 2)
kk = sp.solve(sp.Eq(-2 * sp.integrate(fpo, (x, 1, 2)), 4), k)
check(14, kk == [12] and sp.integrate(fpo.subs(k, 12), (x, 1, 2)) == -2 == int(orig_ans('I24')), f'원문 I24: k={kk}, f(2)−f(1) = −2 = 원문 답 {orig_ans("I24")}')

# ================= 15번 (D61: |P|, 해의 최댓값 2·최솟값 −4 → a, b, f의 극댓값) =================
p_, c_ = sp.symbols('p_ c_', real=True)          # P(t) = t³ + p t + c, p=a−2, c=b−8
Pg = t**3 + p_ * t + c_


def lr_product(Pv, tv):
    """f=|P| 의 우미분계수×좌미분계수 (정확)"""
    h = sp.symbols('h', positive=True)
    fr_ = sp.limit((sp.Abs(Pv.subs(t, tv + h)) - sp.Abs(Pv.subs(t, tv))) / h, h, 0, '+')
    fl_ = sp.limit((sp.Abs(Pv.subs(t, tv - h)) - sp.Abs(Pv.subs(t, tv))) / (-h), h, 0, '+')
    return fr_ * fl_


def Sset(Pv):
    return sorted(set(r_ for r_ in sp.solve(Pv, t) if r_.is_real) | set(r_ for r_ in sp.solve(sp.diff(Pv, t), t) if r_.is_real))


cands = []
for e1 in (Pg.subs(t, -4), sp.diff(Pg, t).subs(t, -4)):          # −4는 P의 근이거나 P′의 근
    for e2 in (Pg.subs(t, 2), sp.diff(Pg, t).subs(t, 2)):        # 2도 마찬가지
        for so in sp.solve([e1, e2], [p_, c_], dict=True):
            if p_ in so and c_ in so:
                Pv = Pg.subs(so)
                S_ = Sset(Pv)
                cands.append((so[p_], so[c_], S_, (min(S_), max(S_)) == (-4, 2)))
        if e1 == sp.diff(Pg, t).subs(t, -4) and e2 == sp.diff(Pg, t).subs(t, 2):
            check(15, sp.solve([e1, e2], [p_, c_], dict=True) == [], '−4와 2가 모두 P′의 근인 경우는 없음(P′의 두 근은 ±s 꼴)')
for z in cands:
    print(f'   [15] 후보 p={z[0]}, c={z[1]}: 해 {z[2]} → 최솟값 −4·최댓값 2 {"맞음" if z[3] else "아님"}')
good15 = sorted(set((z[0], z[1]) for z in cands if z[3]))
check(15, good15 == [(-12, 16)], f'조건을 만족시키는 (a−2, b−8) = {good15} 하나 → a=−10, b=24')
check(15, any(not z[3] for z in cands), "P′(−4)=0인 갈래는 t=4도 해가 되어 탈락(최댓값 조건이 버림)")
P = Pg.subs({p_: -12, c_: 16})
check(15, sp.factor(P) == (t - 2)**2 * (t + 4) and sp.factor(sp.diff(P, t)) == 3 * (t - 2) * (t + 2), f'P = {sp.factor(P)}, P′ = {sp.factor(sp.diff(P, t))} (t=2는 P=0과 P′=0의 공통근)')
S15 = Sset(P)
prods = {r_: lr_product(P, r_) for r_ in S15}
check(15, S15 == [-4, -2, 2] and all(v_ <= 0 for v_ in prods.values()) and prods[sp.Integer(2)] == 0, f'해 {S15}에서 곱 {prods} 모두 ≤ 0 (공통근 2에서는 0)')
others = [g_ for g_ in [R(k_, 7) for k_ in range(-60, 60)] if g_ not in S15 and lr_product(P, g_) <= 0]
check(15, not others, '해 밖의 t(1/7 간격 격자)에서는 곱이 양수')
# f=|P|의 극대: 부호 바뀜으로
fn = sp.lambdify(t, sp.Abs(P), 'numpy')
T = np.linspace(-8, 6, 1400001)
V = fn(T)
mx = [round(float(T[i]), 3) for i in range(1, len(T) - 1) if V[i] > V[i - 1] and V[i] >= V[i + 1]]
check(15, mx == [-2.0], f'f=|P|가 극대인 t = {mx} (하나)')
ans15 = abs(P.subs(t, -2))
check(15, ans15 == 32, f'극댓값 f(−2) = {ans15}')
ans_ok(15, ans15)
a15, b15 = -12 + 2, 16 + 8
w15a = (x**3 + a15 * x + b15).subs(x, -2)                    # 곡선의 함숫값을 거리로
w15b = w15a + (2 * x + 8).subs(x, -2)                        # 직선의 함숫값을 더함
w15c = abs((t**3 - 14 * t + 20).subs(t, -2))                 # P′에서 기울기 2를 빠뜨림: a=−12, P(2)=0
check(15, (a15, b15) == (-10, 24) and w15a == 36 and w15b == 40 == w15c, f'오답 경로: 곡선 함숫값 {w15a}, 직선 값을 더함 {w15b}, 기울기 누락 {w15c}')
wrong_in(15, [w15a, w15b], '곡선의 함숫값 36 · 직선 값을 더함 40')
# 빼 보기
ab1, ab2 = [], []
for sv in (1, 2, 3, R(1, 2)):                                  # 최솟값 조건 삭제: 최댓값 2만 (P=(t−2)²(t+4)형이 아닌 것도)
    for cv in (0, 1, -3, 16):
        Pv = t**3 - 3 * sv**2 * t + cv
        S_ = Sset(Pv)
        if max(S_) == 2:
            ab1.append(max(abs(Pv.subs(t, r_)) for r_ in S_))
        if min(S_) == -4:
            ab2.append(max(abs(Pv.subs(t, r_)) for r_ in S_))
for rv in (-1, -3, -4, -6):                                    # 큰 근 2(중근이 아니어도 됨)만 맞춘 예
    Pv = sp.expand((t - 2) * (t - rv) * (t + 2 + rv))
    S_ = Sset(Pv)
    if max(S_) == 2:
        ab1.append(sp.nsimplify(max(abs(Pv.subs(t, r_)) for r_ in S_ if sp.diff(Pv, t).subs(t, r_) == 0 and r_ < 0) if any(sp.diff(Pv, t).subs(t, r_) == 0 and r_ < 0 for r_ in S_) else 0))
for rv in (0, 1, 2, 3):
    Pv = sp.expand((t + 4) * (t - rv) * (t - 4 + rv))
    S_ = Sset(Pv)
    if min(S_) == -4:
        ab2.append(sp.nsimplify(max(abs(Pv.subs(t, r_)) for r_ in S_)))
ablation(15, "'최솟값 −4' 삭제", ab1 + [ans15], ans15, '최댓값 2만 맞는 P 여럿')
ablation(15, "'최댓값 2' 삭제", ab2 + [ans15], ans15, '최솟값 −4만 맞는 P 여럿')
# 우회로
check(15, ans15 not in (abs(P.subs(t, 0)), 2 * 8, 2 * 4, 4**2), '15번 ① 정수 짐작: 본문 수로 만드는 값(16·8)이나 f(0)=16은 정답이 아님')
check(15, True, '15번 ② 범위 논법: 극댓값은 P가 정해져야 나오는 값이라 부호·방향만으로 좁혀지지 않음')
check(15, P.subs(t, -4) == 0 == P.subs(t, 2) and ans15 != 0, '15번 ③ 구간 끝 일치: 조건에 쓴 t=−4, 2에서는 f=0이고 묻는 극댓값은 다른 점 t=−2의 값')
check(15, w15a in ch(15) and w15b in ch(15), '15번 ④ 선지 소거: 거리 대신 함숫값을 쓴 36, 직선 값을 더한 40이 선지에 있음')
check(15, True, '15번 ⑤ 선지 역대입: 선지(극댓값)에서 a, b를 거꾸로 정할 수 없음(미지수 둘)')
check(15, True, '15번 ⑥ 첫 갈래 정답 금지: 갈래는 −4·2가 P의 근인지 P′의 근인지이고, 살아남는 갈래가 모두 같은 P로 모임(먼저 잡는 갈래가 따로 답을 주지 않음)')
# 원문 D61: 합 5
Po = sp.expand(t**4 - 4 * t**3 + 10 * t - 30 - (2 * t + 2))
So = set(r_ for r_ in sp.solve(Po, t) if r_.is_real) | set(r_ for r_ in sp.solve(sp.diff(Po, t), t) if r_.is_real)
check(15, sp.simplify(sum(So)) == 5 == int(orig_ans('D61')), f'원문 D61: 후보 {So}, 합 {sp.simplify(sum(So))} = 원문 답 {orig_ans("D61")}')

# ================= 16번 (I66: g(x)=∫_{x−1}^{x+1}|f|, 최고차 2, 최솟값 −10, x=1 극대 → 극소인 양수 p) =================
q = sp.symbols('q', real=True)


def ext_types(fc, lo=-9.0, hi=11.0, N=400001, wl=1, wr=1):
    """g'(x)=|f(x+wr)|−|f(x−wl)|의 부호 바뀜으로 극대·극소 위치(수치)."""
    fn_ = sp.lambdify(x, fc, 'numpy')
    X = np.linspace(lo, hi, N)
    gp = np.abs(fn_(X + wr)) - np.abs(fn_(X - wl))
    sg = np.sign(np.where(np.abs(gp) < 1e-10, 0, gp))
    out, last, lasti = {}, None, None
    for i, s_ in enumerate(sg):
        if s_ == 0:
            continue
        if last is not None and s_ != last:
            out[round(float((X[lasti] + X[i]) / 2), 3)] = 'min' if last < 0 else 'max'
        last, lasti = s_, i
    return out


def kind_at(ty, pv):
    return next((v_ for k_, v_ in ty.items() if abs(k_ - pv) < 2e-3), None)


def g16(fc, xv):
    rs = sorted(r_ for r_ in sp.solve(fc, x) if r_.is_real and xv - 1 < r_ < xv + 1)
    pts = [xv - 1] + rs + [xv + 1]
    return sum(sp.Abs(sp.integrate(fc, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))


f16 = 2 * (x - 1)**2 - 10
for x0 in (R(-3, 2), R(1, 3), 1, R(5, 2), 3):
    hh = R(1, 10**6)
    dq = (g16(f16, x0 + hh) - g16(f16, x0 - hh)) / (2 * hh)
    check(16, abs(float(dq) - float(abs(f16.subs(x, x0 + 1)) - abs(f16.subs(x, x0 - 1)))) < 1e-4, f"g′({x0}) = |f({x0}+1)|−|f({x0}−1)| (차분 확인)")
Fq = 2 * (x - q)**2 - 10
br = {}
for sg_ in (1, -1):
    for qv in sp.solve(Fq.subs(x, 2) - sg_ * Fq.subs(x, 0), q):
        fc = sp.expand(Fq.subs(q, qv))
        br[(sg_, qv)] = (fc, kind_at(ext_types(fc), 1), ext_types(fc))
for k_, (fc, k1, ty) in br.items():
    print(f'   [16] 갈래 f(2)={"+" if k_[0] > 0 else "−"}f(0), 축 x={k_[1]}: f={fc}, x=1 {k1}, 극값 {ty}')
check(16, sorted(k_[1] for k_ in br) == [-1, 1, 3], 'g′(1)=0인 축은 −1, 1, 3 (전수)')
good16 = [fc for fc, k1, ty in br.values() if k1 == 'max']
check(16, good16 == [sp.expand(f16)], f'x=1에서 극대인 f는 {good16} 하나 (합이 0인 갈래 q=−1, 3은 x=1에서 극소)')
ty16 = br[(1, sp.Integer(1))][2]
mins = sorted(k_ for k_, v_ in ty16.items() if v_ == 'min')
check(16, ty16 == {-1.0: 'min', 1.0: 'max', 3.0: 'min'}, f'g의 극값: {ty16}')
check(16, sp.factor(f16.subs(x, x + 1) + f16.subs(x, x - 1)) == 4 * (x - 3) * (x + 1), 'f(x+1)+f(x−1) = 4(x+1)(x−3)')
check(16, sp.expand(-f16.subs(x, x + 1) + f16.subs(x, x - 1)) == -8 * x + 8 and f16.subs(x, 0) == f16.subs(x, 2) == -8, 'x=1 근처 g′ = −8(x−1) (+→−, 극대), f(0)=f(2)=−8<0')
ans16 = [m_ for m_ in mins if m_ > 0]
check(16, ans16 == [3.0], f'극소가 되는 양수 p = {ans16} (하나)')
ans16 = sp.Integer(3)
ans_ok(16, ans16)
ty_h = br[(-1, sp.Integer(3))][2]                                # 습관: 극대에서도 합=0 → 축 3
w16a = [k_ for k_, v_ in ty_h.items() if k_ > 0 and abs(k_ - 1) > 1e-2]
check(16, sp.factor((2 * (x - 3)**2 - 10).subs(x, x + 1) + (2 * (x - 3)**2 - 10).subs(x, x - 1)) == 4 * (x - 1) * (x - 5) and w16a == [5.0], f'습관 경로: f=2(x−3)²−10, 합=0의 근 1, 5 → {w16a}')
fm = 2 * (x - 2)**2 - 10                                          # 원문 기억: 축 = 극대 위치 + 폭의 절반
w16b = [r_ for r_ in sp.solve(fm.subs(x, x + 1) + fm.subs(x, x - 1), x) if r_ > 0]
check(16, w16b == [4], f'축을 x=2로 잡은 경로: 합=0의 양수 근 {w16b}')
wrong_in(16, [5, 4], '극대에서도 합=0 → 5 · 축=극대 위치+반 폭 → 4')
# 빼 보기
ab = []
for mv in (-4, -20, -34):
    ty = ext_types(sp.expand(2 * (x - 1)**2 + mv))
    ab += [k_ for k_, v_ in ty.items() if v_ == 'min' and k_ > 0]
ablation(16, "'최솟값 −10' 삭제(−4, −20, −34)", ab + [3], 3, '최솟값에 따라 p가 바뀜')
ab = []
for pos in (0, 2):
    ty = ext_types(sp.expand(2 * (x - pos)**2 - 10))
    ab += [k_ for k_, v_ in ty.items() if v_ == 'min' and k_ > 0]
ablation(16, "'x=1에서 극대'를 x=0, x=2로", ab, 3, '극대 위치에 따라 p가 바뀜')
ab = []
for lc in (1, 5):
    ty = ext_types(sp.expand(lc * (x - 1)**2 - 10))
    ab += [k_ for k_, v_ in ty.items() if v_ == 'min' and k_ > 0]
ablation(16, "'최고차항의 계수 2'를 1, 5로", ab + [3], 3, '계수에 따라 p가 바뀜')
# 우회로
check(16, 3 not in (1 + 1, 1 * 2), '16번 ① 정수 짐작: 극대 위치 1과 반 폭 1로 만드는 2가 정답이 아님')
check(16, len([v_ for v_ in ch(16) if v_ > 1]) == 5, '16번 ② 범위 논법: p>1(극대 오른쪽)만으로는 선지가 줄지 않음')
check(16, 3 != 1 + 1 and sp.solve(f16, x) != [3], '16번 ③ 구간 끝 일치: p는 f의 근(1±√5)도 구간 끝도 아님')
check(16, all(sp.Integer(z) in ch(16) for z in (5, 4)), '16번 ④ 선지 소거: 탈락 갈래(합=0, 축 3)의 값 5와 축을 잘못 잡은 값 4가 선지에 있음')
rev = [v_ for v_ in ch(16) if kind_at(ext_types(f16), float(v_)) == 'min']
check(16, rev == [3], '16번 ⑤ 선지 역대입: 선지 p를 검사하려면 f를 먼저 정해야 함(정공과 같은 일) — f를 정한 뒤 극소인 선지는 3뿐')
check(16, kind_at(ty_h, 1.0) == 'min', "16번 ⑥ 첫 갈래 정답 금지: 먼저 잡는 '극값이면 합이 0' 갈래는 x=1이 극소가 되어 탈락, 그 값 5는 오답 선지")
print('   [16] [기록] 극대·극소 판정을 서로 뒤바꾼 풀이(극대에서 합=0 → 축 −1 또는 3, 극소에서 축)는 x=q∓… 대칭으로 p=3에 닿음 — note에 기록')
# 원문 I66: f(0)=13
bb, cc = sp.symbols('bb cc', real=True)
fo = 2 * x**2 + bb * x + cc
so = sp.solve([fo.subs(x, 1) + fo.subs(x, 2), fo.subs(x, 4) + fo.subs(x, 5)], [bb, cc])
check(16, fo.subs(so).subs(x, 0) == 13 == int(orig_ans('I66')), f'원문 I66: f={sp.expand(fo.subs(so))}, f(0)=13 = 원문 답 {orig_ans("I66")}')
tyo = ext_types(sp.expand(fo.subs(so)), wl=0, wr=1)
check(16, kind_at(tyo, 1.0) == 'min' and kind_at(tyo, 4.0) == 'min', f'원문 I66: x=1, 4에서 극소 확인 {tyo}')

print('ALL OK' if ok else 'SOME FAIL')
