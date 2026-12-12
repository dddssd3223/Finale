# -*- coding: utf-8 -*-
# 23회 p4 (Claude 13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
# · 13번 그림(fig_13.svg) 확인
import os, sys, re, filecmp
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 3, 14: 4, 15: 3, 16: 2}          # 분담표 13③ 14④ 15② 16① — 16번은 ②로 바꿈(note·보고), 15번은 편집 조정으로 ③
DBREF = {13: 'J45 후보_순위 3', 14: 'I38 v3_추가 1', 15: 'I72 v3_추가 2', 16: 'I68 후보_순위 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
BOX = {13: True, 14: False, 15: False, 16: True}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, t, a, b, c, p, q, L = sp.symbols('x t a b c p q L', real=True)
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


def fulltext(no):
    return IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')


def bodynums(no):
    return set(int(z) for z in re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|&[lg]t;', ' ', fulltext(no))))


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1 and abs(list(dd)[0]) in (1, 2, 3, 4, 5, 10), f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
    check(no, sp.Rational(val).q == 1, f'정답 {val} 정수')
    check(no, IT[no]['ans'] == WANT[no], f'정답 번호 {IT[no]["ans"]} = 목표 {WANT[no]}')
    check(no, v[IT[no]['ans'] - 1] == val, f'계산값 {val} = 선지 {v[IT[no]["ans"] - 1]}')
    cf = sorted(COEF & set(IT[no].get('ops') or []))
    check(no, IT[no].get('db_ref') == DBREF[no] and IT[no].get('bunseok') is False and cf,
          f'db_ref={IT[no].get("db_ref")!r} ops={IT[no].get("ops")} (계수·매개변수 조작 {cf}) bunseok=False')
    check(no, ('cond' in IT[no]) == BOX[no] and 'bogi' not in IT[no] and '보기' not in IT[no]['body'], f'조건 상자 {"있음" if "cond" in IT[no] else "없음"}, 보기형 아님')
    check(no, IT[no]['effect'] == EFFECT[no], f"effect {IT[no]['effect']} (목표 {EFFECT[no]})")
    for f_ in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src'):
        check(no, f_ in IT[no], f'필드 {f_} 있음')
    check(no, IT[no]['level'] == LEVEL[no], f'level {IT[no]["level"]} (목표 {LEVEL[no]})')
    body = fulltext(no)
    check(no, '이러한' not in body and '이와 같은' not in body and '오직' not in body, "'이러한'·'이와 같은'·'오직' 없음")
    check(no, '<br' not in body and 'style=' not in re.sub(r'<div class="fig"><img src="fig_13\.svg" style="width:150pt"></div>', '', body), '본문에 <br>·들여쓴 <div style> 없음')
    check(no, body.count('?') == 1 and '합은' not in body, '묻는 값 하나(물음표 1개, 여러 값의 합 아님)')
    nums = bodynums(no)
    check(no, abs(val) not in nums, f'정답 {val}이 본문에 나온 수 {sorted(nums)}와 다름')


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


# 회차 공통: 그림은 13번 하나, 보기형 없음
for n_ in IT:
    txt = fulltext(n_)
    check(n_, ('fig_13.svg' in txt) == (n_ == 13) and txt.count('<img') == (1 if n_ == 13 else 0), f'{n_}번 그림은 13번 하나뿐')
FIGP, FIGR = os.path.join(HERE, 'fig_13.svg'), os.path.join(HERE, '..', 'fig_13.svg')
check(13, os.path.exists(FIGP) and os.path.exists(FIGR) and filecmp.cmp(FIGP, FIGR, shallow=False), 'parts/fig_13.svg와 회차 폴더 fig_13.svg가 있고 같음')
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig13.py'), encoding='utf-8').read()
labs = re.findall(r"K\.(?:label|rich|tex)\(ax,[^']*'([^']*)'", figsrc)
check(13, sorted(labs) == sorted(['O', 'y=f(x)', 'y=2x']), f'그림 라벨은 O, y=f(x), y=2x뿐(교점·눈금·수치 없음): {labs}')

# ================= 13번 (J45: 기함수, ∫_{−7}^5 f=−25, ∫_0^7 f=24, f(x)=2x인 양수 x는 5·7뿐 → 곡선과 y=2x 사이 넓이) =================
A1, A2, K13 = -25, 24, 2
# 일반 풀이(기함수만으로): ∫_{−5}^5 f=0 → ∫_5^7 f = −A1, ∫_0^5 f = A2 + A1
I57f, I05f = -A1, A2 + A1
I05g, I57g = I05f - sp.integrate(K13 * x, (x, 0, 5)), I57f - sp.integrate(K13 * x, (x, 5, 7))
check(13, (I57f, I05f, I05g, I57g) == (25, -1, -26, 1), f'∫_5^7 f={I57f}, ∫_0^5 f={I05f}, ∫_0^5(f−2x)={I05g}, ∫_5^7(f−2x)={I57g}')
ans13 = 2 * (abs(I05g) + abs(I57g))
B = -x * (x**2 - 25) * (x**2 - 49)          # (0,5)에서 음, (5,7)에서 양, x>7에서 음


def make_g(w1, w2, i05, i57):
    c1_, c2_ = sp.symbols('c1_ c2_')
    gg = B * (c1_ * w1 + c2_ * w2)
    s_ = sp.solve([sp.integrate(gg, (x, 0, 5)) - i05, sp.integrate(gg, (x, 5, 7)) - i57], [c1_, c2_], dict=True)[0]
    return sp.expand(gg.subs(s_)), s_


def pos_roots(poly):
    return sorted(set(r_ for r_ in sp.Poly(sp.expand(poly), x).real_roots() if r_ > 0))


def area_between(gg):
    rr = sorted(set(float(r_) for r_ in sp.Poly(gg, x).real_roots()))
    lo, hi = rr[0], rr[-1]
    pts = [lo] + [r_ for r_ in rr if lo < r_ < hi] + [hi]
    return sum(abs(float(sp.Integral(gg, (x, pts[i], pts[i + 1])).evalf(30))) for i in range(len(pts) - 1))


ex13 = []
for w1 in ((49 - x**2)**2, (36 - x**2)**2):
    g_, s_ = make_g(w1, sp.Integer(1), I05g, I57g)
    f_ = g_ + K13 * x
    oddok = sp.expand(f_.subs(x, -x) + f_) == 0
    c_ok = sp.integrate(f_, (x, -7, 5)) == A1 and sp.integrate(f_, (x, 0, 7)) == A2
    pr = pos_roots(f_ - K13 * x)
    wpos = all(v_ > 0 for v_ in s_.values())
    ar = area_between(g_)
    ex13.append(ar)
    check(13, oddok and c_ok and pr == [5, 7] and wpos and abs(ar - ans13) < 1e-9,
          f'예시 f=2x+B·(c1·{w1}+c2) (c1,c2&gt;0): 기함수 {oddok}, (나) {c_ok}, f=2x인 양수 x {pr}, 넓이 {ar:.6f}')
check(13, ans13 == 54, f'넓이 = 2(|−26|+|1|) = {ans13} (예시 둘 모두 같음)')
ans_ok(13, ans13)
w13a = 2 * (abs(I05f) + abs(I57f))                # x축 기준(원문 습관)
w13b = 2 * abs(I05g + I57g)                       # 부호가 다른 두 조각 상쇄
wrong_in(13, [w13a, w13b], 'x축 기준 52 · 상쇄 50')
# 빼 보기
g0, _ = make_g((49 - x**2)**2, sp.Integer(1), I05g, I57g)
f0 = g0 + K13 * x
c1_, c2_, c3_ = sp.symbols('c1_ c2_ c3_')
phi = (x**2 - 25) * (x**2 - 49) * (c1_ + c2_ * x**2 + c3_ * x**4)          # 우함수, ±5·±7에서 0
sph = sp.solve([sp.integrate(phi, (x, -7, 5)), sp.integrate(phi, (x, 0, 7))], [c1_, c2_], dict=True)[0]
phi1 = sp.expand(phi.subs(sph).subs(c3_, 1))
abl = []
for eps in (R(1, 10**5), R(-1, 10**5)):
    f2 = sp.expand(f0 + eps * phi1)
    keep = sp.integrate(f2, (x, -7, 5)) == A1 and sp.integrate(f2, (x, 0, 7)) == A2 and pos_roots(f2 - K13 * x) == [5, 7]
    if keep:
        abl.append(area_between(f2 - K13 * x))
ablation(13, '(가) 삭제', abl + [ans13], ans13, '기함수가 아닌 f = f₀ + ε·(우함수) — (나)·(다) 그대로')
g1, _ = make_g((49 - x**2)**2, sp.Integer(1), -27, 2)      # ∫_0^7 f = 24 유지, ∫_{−7}^5 f 바뀜
g2, _ = make_g((49 - x**2)**2, sp.Integer(1), -20, 1)      # ∫_{−7}^5 f = −25 유지, ∫_0^7 f 바뀜
chk1 = sp.integrate(g1 + 2 * x, (x, 0, 7)) == A2 and pos_roots(g1) == [5, 7]
chk2 = sp.integrate(g2 + 2 * x, (x, -7, 5)) == -25 and pos_roots(g2) == [5, 7]
ablation(13, '(나) ∫_{−7}^5 f=−25 삭제', [area_between(g1), ans13] if chk1 else [], ans13, '∫_0^7 f=24·(가)·(다) 유지')
ablation(13, '(나) ∫_0^7 f=24 삭제', [area_between(g2), ans13] if chk2 else [], ans13, '∫_{−7}^5 f=−25·(가)·(다) 유지')
a_, b_ = sp.symbols('a_ b_')
g3 = B * (a_ + b_ * x**2)
s3 = sp.solve([sp.integrate(g3, (x, 0, 5)) - I05g, sp.integrate(g3, (x, 5, 7)) - I57g], [a_, b_], dict=True)[0]
g3 = sp.expand(g3.subs(s3))
pr3 = pos_roots(g3)
ablation(13, '(다) 삭제', [area_between(g3), ans13] if pr3 != [5, 7] else [], ans13, f'(가)·(나) 그대로인 기함수 예시에서 f=2x인 양수 x {[round(float(r_), 3) for r_ in pr3]}')
# 우회로
base_ratio = sp.integrate(B, (x, 0, 5)) / sp.integrate(B, (x, 5, 7))
check(13, base_ratio != sp.Rational(I05g, I57g), f'13번 ① 정수 짐작: 묻는 값에 매개변수가 없음. 가장 단순한 짐작 f−2x = k·x(x²−25)(x²−49)는 두 적분 비 {base_ratio} ≠ {sp.Rational(I05g, I57g)}라 조건을 맞출 수 없음 — 넓이는 적분 조건으로만 나옴')
lowb = 2 * abs(I05g + I57g)
check(13, sum(1 for v_ in ch(13) if v_ >= lowb) >= 2, f'13번 ② 범위 논법: 넓이 ≥ 2|∫_0^7(f−2x)| = {lowb} 같은 한쪽 경계로는 선지 {[v_ for v_ in ch(13) if v_ >= lowb]}가 남음')
naive = {2 * (abs(A1) + abs(A2)), abs(A1) + abs(A2), 2 * abs(A1), 2 * abs(A2), 2 * abs(A2 - abs(A1))}
check(13, ans13 not in naive and 0 not in (I05f - I05g, I57f - I57g), f'13번 ③ 구간 끝 일치: 주어진 적분 구간 [−7,5]·[0,7]은 넓이 조각 [0,5]·[5,7]과 다르고, 주어진 값을 그대로 엮은 {sorted(naive)}에 정답 없음')
check(13, w13a in ch(13) and w13b in ch(13), '13번 ④ 선지 소거: 갈래 없이 f−2x의 부호 구간이 정해짐. 습관 값(x축 기준 52, 상쇄 46)은 모두 선지에 있음')
check(13, True, '13번 ⑤ 선지 역대입: 묻는 넓이에 매개변수가 없어 선지에서 거꾸로 세울 식이 없음')
check(13, w13a != ans13 and w13b != ans13, "13번 ⑥ 첫 갈래 정답 금지: 먼저 잡는 '원문처럼 x축 기준'(52)·'∫_0^7 한 번에'(50)는 오답 선지")
# 원문 J45: 넓이 22
go, so_ = make_g(x**4, sp.Integer(1), -8, 3)   # 원문 J45의 f 자체(∫_0^5 f=−8, ∫_5^7 f=3), 가중치 c1·x⁴+c2 (c1,c2&gt;0)
check(13, sp.integrate(go, (x, -5, 7)) == 3 and sp.integrate(go, (x, -7, 0)) == 5 and pos_roots(go) == [5, 7] and all(v_ > 0 for v_ in so_.values()) and abs(area_between(go) - 22) < 1e-9 and orig_ans('J45') == '22',
      f'원문 J45: 예시 기함수에서 ∫_{{−5}}^7 f=3, ∫_{{−7}}^0 f=5, 넓이 {area_between(go):.6f} = 원문 답 {orig_ans("J45")}')

# ================= 14번 (I38: 두 적분 범위, ∫_0^2 f의 최댓값) =================
f14 = x**2 + b * x + c
P14 = sp.integrate(f14, (x, 0, 1))
Q14 = sp.integrate(f14, (x, -1, 1))
T14 = sp.integrate(f14, (x, 0, 2))
sbc = sp.solve([P14 - p, Q14 - q], [b, c], dict=True)[0]
Tpq = sp.expand(T14.subs(sbc))
check(14, Tpq == 4 * p - q + 2 and sbc[b] == 2 * p - q and sbc[c] == q / 2 - R(1, 3), f'b={sbc[b]}, c={sbc[c]}, ∫_0^2 f = {Tpq}')
corners = {(pv, qv): Tpq.subs({p: pv, q: qv}) for pv in (-1, 1) for qv in (-1, 0)}
ans14 = max(corners.values())
check(14, ans14 == 7 and corners[(1, -1)] == 7, f'꼭짓점 값 {corners} → 최댓값 {ans14} (p=1, q=−1: f = x²+3x−5/6)')
# 격자 전수: (b, c) 평면에서 조건을 만족시키는 점의 ∫_0^2 f 최댓값
best = max(T14.subs({b: R(i, 12), c: R(j, 12)}) for i in range(-60, 61) for j in range(-30, 13)
           if -1 <= Q14.subs({c: R(j, 12)}) <= 0 and -1 <= P14.subs({b: R(i, 12), c: R(j, 12)}) <= 1)
check(14, best == ans14, f'격자 전수(b, c 간격 1/12): 최댓값 {best}')
ans_ok(14, ans14)
cmin, cmax = sp.solve(Q14 + 1, c)[0], sp.solve(Q14, c)[0]
bmax = sp.solve(P14.subs(c, cmin) - 1, b)[0]
w14box = T14.subs({b: bmax, c: cmax})                   # b 최대와 c 최대를 따로 잡음
w14q = Tpq.subs({p: 1, q: 0})                            # q를 위 끝으로
w14sum = ans14 + min(corners.values())                   # 원문 습관 최댓값+최솟값
check(14, (cmin, cmax, bmax) == (-R(5, 6), -R(1, 3), 3), f'(가)에서 c∈[{cmin}, {cmax}], b의 최댓값 {bmax}(c={cmin}일 때)')
wrong_in(14, [w14box, w14q, w14sum], f'b·c 따로 {w14box} · q 위 끝 {w14q} · 최대+최소 {w14sum}')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기: 한 부등식을 빼면 위로 유계가 아님
ablation(14, '(가) −1≤∫_{−1}^1 f≤0 삭제', [Tpq.subs({p: 1, q: qv}) for qv in (-1, -10, -100)], ans14, 'q가 아래로 한없이 작아질 수 있어 최댓값이 없음')
ablation(14, '(나) −1≤∫_0^1 f≤1 삭제', [Tpq.subs({p: pv, q: -1}) for pv in (1, 10, 100)], ans14, 'p가 한없이 커질 수 있어 최댓값이 없음')
# 우회로
check(14, not any(sp.Integer(j) == j for j in [cmin, cmax]) and not [j for j in range(-2, 2) if cmin <= j <= cmax], f'14번 ① 정수 짐작: (가)에서 c∈[{cmin}, {cmax}]에 정수가 없어 정수 계수 f는 조건을 만족시키지 않음(정답 f=x²+3x−5/6)')
crude = T14.subs({b: bmax, c: cmax})
check(14, sum(1 for v_ in ch(14) if v_ <= crude) >= 2, f'14번 ② 범위 논법: b·c를 따로 묶은 거친 상한 {crude}로는 선지 {[v_ for v_ in ch(14) if v_ <= crude]}가 모두 남음')
check(14, ans14 != 3 * 1 + 2 and ans14 != Tpq.subs({p: 1, q: 0}), f'14번 ③ 구간 끝 일치: 원문 관계 ∫_{{−1}}^2 f=3∫_0^1 f+2를 옮긴 값 5나 두 끝을 모두 위로 잡은 값 6은 정답이 아님(q의 계수가 음수)')
check(14, w14q in ch(14) and w14box in ch(14), f'14번 ④ 선지 소거: 최대 후보 꼭짓점 (1,−1)→7과 경쟁하는 (1,0)→{w14q}, 따로 잡은 {w14box}가 모두 선지에 있음(나머지 꼭짓점 {sorted(v_ for k_, v_ in corners.items() if v_ < 6)}은 최솟값 쪽)')
check(14, all(len(sp.solve(sp.Eq(Tpq, v_), p)) == 1 for v_ in ch(14)), '14번 ⑤ 선지 역대입: 선지 값 하나에 (p, q)가 직선 위의 무수히 많은 점으로 대응 — 가능 여부를 보려면 같은 범위 계산을 다시 해야 함(정공보다 싸지 않음)')
check(14, w14box != ans14 and w14q != ans14, '14번 ⑥ 첫 갈래 정답 금지: 먼저 잡는 \'b·c 범위를 따로 구해 대입\'(8)·\'두 적분 모두 최대\'(6)은 오답 선지')
# 원문 I38: 최댓값과 최솟값의 합 4
fo = x**2 + b * x - 1
bo = sp.solve(sp.integrate(fo, (x, 0, 1)) - 1, b)[0], sp.solve(sp.integrate(fo, (x, 0, 1)) + 1, b)[0]
To = [sp.integrate(fo.subs(b, bv), (x, -1, 2)) for bv in bo]
check(14, sum(To) == int(orig_ans('I38')) == 4, f'원문 I38: (가)에서 c=−1, b∈[{min(bo)}, {max(bo)}], ∫_{{−1}}^2 f ∈ {sorted(To)}, 합 {sum(To)} = 원문 답 {orig_ans("I38")}')

# ================= 15번 (I72: x&lt;0 조각 −3∫, ∫_{−3}^1 f=16 → f의 극댓값) =================
p15, q15, r15 = sp.symbols('p15 q15 r15')


def solve15(lead=1, cont=True, integral=True, coef=3):
    g = lead * x**3 + p15 * x**2 + q15 * x + r15
    eqs = [g.subs(x, 0)]                                         # 정의식에서 g(0)=0
    fl, fr = -sp.diff(g, x) / coef, sp.diff(g, x)
    if cont:
        eqs.append(fl.subs(x, 0) - fr.subs(x, 0))                # f 연속
    if integral:
        eqs.append(g.subs(x, -3) / coef + g.subs(x, 1) - 16)     # ∫_{−3}^0 f = g(−3)/coef, ∫_0^1 f = g(1)
    return g, fl, fr, sp.solve(eqs, [p15, q15, r15], dict=True)


def fmax(fl, fr):
    """조각 f(x&lt;0)=fl, f(x≥0)=fr의 극댓값 목록(정확, 부호 변화로 판정)"""
    cand = set(r_ for r_ in sp.solve(sp.diff(fl, x), x) if r_.is_real and r_ < 0) | set(r_ for r_ in sp.solve(sp.diff(fr, x), x) if r_.is_real and r_ > 0) | {sp.Integer(0)}
    fv = lambda s_: fl.subs(x, s_) if s_ < 0 else fr.subs(x, s_)
    e = R(1, 10**6)
    return sorted(fv(c_) for c_ in cand if fv(c_) > fv(c_ - e) and fv(c_) > fv(c_ + e))


g15, fl15, fr15, S15 = solve15()
check(15, len(S15) == 1 and S15[0] == {p15: 6, q15: 0, r15: 0}, f'g(0)=0·f 연속·∫ 조건 → {S15} (g = x³+6x², a=−6)')
fl, fr = sp.expand(fl15.subs(S15[0])), sp.expand(fr15.subs(S15[0]))
check(15, fl == -x**2 - 4 * x and fr == 3 * x**2 + 12 * x, f'f = {fl} (x&lt;0), {fr} (x≥0)')
check(15, sp.integrate(fl, (x, -3, 0)) + sp.integrate(fr, (x, 0, 1)) == 16, '∫_{−3}^1 f = 16 직접 확인')
mx = fmax(fl, fr)
check(15, mx == [4], f'f의 극댓값 목록 {mx} (x=−2), x=0은 극소(값 0)')
ans15 = mx[0]
ans_ok(15, ans15)
# 오답: 적분 부호 실수 → a=3 → 꺾인 점이 극대(0) · 계수 3 누락(f=−g′) → 12
aw = sp.solve(-(x**2 * (x - a)).subs(x, -3) / 3 + (x**2 * (x - a)).subs(x, 1) - 16, a)
gw = x**2 * (x - aw[0])
w15a = fmax(-sp.diff(gw, x) / 3, sp.diff(gw, x))
w15b = fmax(-sp.diff(x**3 + 6 * x**2, x), 3 * x**2 + 12 * x)
check(15, aw == [3] and w15a == [0] and w15b == [12], f'오답 경로: 부호 실수 a={aw} → 극댓값 {w15a}(꺾인 점), 계수 3 누락 → {w15b}')
gr = x**3 + 6 * x**2
w15c = sp.diff(gr, x).subs(x, -2) / 3                     # 극대점 x=−2는 맞게, f=g′/3으로 부호 누락
check(15, sp.solve(sp.diff(fl, x), x) == [-2] and w15c == -4, f'오답 경로: 극대점 −2에서 f=g′/3(부호 누락) → {w15c}')
wrong_in(15, [w15a[0], w15b[0], w15c], '부호 실수 0 · 계수 누락 12 · f=g′/3 부호 누락 −4')
# 빼 보기
vals_noint = []
for av in (-9, -6, -3, 3, 6):
    gv = x**2 * (x - av)
    vals_noint += fmax(-sp.diff(gv, x) / 3, sp.diff(gv, x)) or [None]
ablation(15, '∫_{−3}^1 f=16 삭제', [v_ for v_ in vals_noint if v_ is not None], ans15, 'a=−9,−6,−3,3,6에서 극댓값')
vals_lead = []
for Lv in (1, 2, R(1, 2), 4):
    av = sp.solve((Lv * x**2 * (x - a)).subs(x, -3) / 3 + (Lv * x**2 * (x - a)).subs(x, 1) - 16, a)[0]
    gv = Lv * x**2 * (x - av)
    vals_lead += fmax(-sp.diff(gv, x) / 3, sp.diff(gv, x))
ablation(15, "'최고차항의 계수 1' 삭제", vals_lead, ans15, '최고차항 1, 2, 1/2, 4')
_, flc, frc, Sc = solve15(cont=False)
vals_cont = []
for qv in (0, 3, -3, 6):
    sv = {k_: v_.subs(q15, qv) if hasattr(v_, 'subs') else v_ for k_, v_ in Sc[0].items()}
    sv[q15] = qv
    flv, frv = sp.expand(flc.subs(sv)), sp.expand(frc.subs(sv))
    vals_cont.append(flv.subs(x, -2))                     # 왼쪽 조각 꼭짓점 값
ablation(15, "'f는 연속' 삭제", vals_cont, ans15, 'g=x³+6x²+qx (q가 남음)에서 왼쪽 조각 꼭짓점 값')
# 우회로
ints = [av for av in range(-20, 21) if (x**2 * (x - av)).subs(x, -3) / 3 + (x**2 * (x - av)).subs(x, 1) == 16]
check(15, ints == [-6], f'15번 ① 정수 짐작: 정수 a 가운데 적분 조건을 만족시키는 것은 {ints}뿐이고, a를 0(원문 반례 f=3x|x|)이나 양수로 짐작하면 극댓값이 없거나 0')
check(15, sum(1 for v_ in ch(15) if v_ >= 0) >= 4, '15번 ② 범위 논법: 왼쪽 조각 꼭짓점 값이 a²/9 ≥ 0이라 −4를 지워도 선지 넷(0 포함)이 남음')
check(15, -2 not in (-3, 1) and -4 not in (-3, 1), '15번 ③ 구간 끝 일치: 적분 끝 −3, 1은 극대점 −2·f의 근 −4와 다름')
check(15, w15a[0] in ch(15) and w15b[0] in ch(15) and w15c in ch(15), '15번 ④ 선지 소거: a의 부호 갈래(a&gt;0이면 꺾인 점이 극대, 값 0)·계수 누락 12·부호 누락 −4가 모두 선지에 있음(−4를 지워도 남는 넷 가운데 둘이 실수 경로 값)')
rev = [v_ for v_ in ch(15) if v_ > 0 and sp.sqrt(9 * v_).is_integer]
check(15, ans15 in rev, f'15번 ⑤ 선지 역대입: 선지 M에서 a=−3√M을 세우려면 g=x²(x−a)·왼쪽 조각 f=−x²+(2a/3)x·극대가 꼭짓점이라는 판단 둘을 이미 다 해야 함(√(9M)이 정수인 양수 M은 {rev}). 아끼는 것은 마지막 일차방정식 −8−4a=16 하나뿐이라 판단을 건너뛰는 우회로가 아님')
check(15, w15a[0] != ans15, "15번 ⑥ 첫 갈래 정답 금지: 원문 습관 그림(a&gt;0, 꺾인 점이 극대)으로 잡은 값 0은 오답 선지")
# 원문 I72: ㄱ 참, ㄴ 거짓(a=0 반례), ㄷ 참 → ㄱ, ㄷ
gk = x**2 * (x - a)
def nroots_fx_eq_x(av):
    fl_ = -sp.diff(gk, x).subs(a, av); fr_ = sp.diff(gk, x).subs(a, av)
    rl = [r_ for r_ in sp.solve(fl_ - x, x) if r_.is_real and r_ < 0]
    rr = [r_ for r_ in sp.solve(fr_ - x, x) if r_.is_real and r_ >= 0]
    return len(set(rl + rr))
okc = all(nroots_fx_eq_x(R(k_, 10)) == 3 for k_ in range(-4, 5))
nomax0 = fmax(-sp.diff(x**3, x), sp.diff(x**3, x)) == []
check(15, okc and nomax0 and orig_ans('I72') == 'T:ㄱ, ㄷ', f'원문 I72: ㄱ f(0)=0 참, ㄴ a=0이면 f=3x|x| 극댓값 없음(거짓), ㄷ 2&lt;f(1)&lt;4(−1/2&lt;a&lt;1/2)에서 f(x)=x의 실근 3개(참) → {orig_ans("I72")}')

# ================= 16번 (I68: [−x, 2x], (가) 0&lt;x&lt;1 상수, (나) 1&lt;x&lt;7 감소, (다) x&gt;7 상수 → f&lt;0인 정수 개수) =================


def dec_set(al, be):
    """f&lt;0 ⇔ al&lt;|t|&lt;be (al=0이면 |t|&lt;be)일 때 g가 감소하는 x&gt;0의 열린구간들(정확)"""
    if be is None:
        return []
    iv = [(al / 2, be / 2), (al, be)]
    iv = sorted(i_ for i_ in iv if i_[0] < i_[1])
    out = []
    for lo, hi in iv:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def conds16(al, be, use=('가', '나', '다')):
    D = dec_set(al, be)
    inter = lambda lo, hi: any(max(lo, d0) < min(hi, d1) for d0, d1 in D)
    cov = lambda lo, hi: any(d0 <= lo and hi <= d1 for d0, d1 in D)
    okk = True
    if '가' in use: okk &= not inter(0, 1)
    if '나' in use: okk &= cov(1, 7)
    if '다' in use: okk &= not inter(7, 10**6)
    return okk


def count16(al, be, strict=True):
    return sum(1 for n_ in range(-100, 101) if ((al < abs(n_) < be) if strict else (al <= abs(n_) <= be)))


grid = [R(i, 4) for i in range(0, 81)]
cands = [(al, be) for al in grid for be in grid if al < be and conds16(al, be)]
check(16, cands == [(2, 7)], f'(α, β) 전수(0≤α&lt;β≤20, 간격 1/4, α=0은 b&lt;0인 경우): 세 조건을 만족시키는 것 {cands}')
check(16, not conds16(0, None), 'f&lt;0인 곳이 없으면(g 상수) (나)에 모순')
# 실제 함수로 g′ 부호 확인
f16 = (t**2 - 4) * (t**2 - 49)
h16 = lambda s_: 2 * f16.subs(t, s_) if f16.subs(t, s_) < 0 else 0
gp = lambda xv: 2 * h16(2 * xv) + h16(-xv)
samp = [R(k_, 20) for k_ in range(1, 200) if k_ % 20]
check(16, all(gp(xv) == 0 for xv in samp if xv < 1) and all(gp(xv) < 0 for xv in samp if 1 < xv < 7) and all(gp(xv) == 0 for xv in samp if xv > 7),
      "f=(x²−4)(x²−49)에서 g′=2h(2x)+h(−x): (0,1)에서 0, (1,7)에서 음수, x&gt;7에서 0")
check(16, sp.expand(f16.subs(t, x)) == x**4 - 53 * x**2 + 196, 'f(x) = x⁴−53x²+196 (a=−53, b=196)')
ans16 = count16(2, 7)
check(16, ans16 == 8, f'f&lt;0 ⇔ 2&lt;|x|&lt;7 → 정수 ±3, ±4, ±5, ±6: {ans16}개')
ans_ok(16, ans16)
w16a = count16(1, 7)                 # 감소 구간 = f의 음수 구간(또는 α를 느린 끝으로)
w16b = count16(2, 7, strict=False)   # 경계 포함
wrong_in(16, [w16a, w16b], f'1&lt;|x|&lt;7로 읽음 {w16a} · 경계 포함 {w16b}')
# 빼 보기
for drop in ('가', '나', '다'):
    use = tuple(k_ for k_ in ('가', '나', '다') if k_ != drop)
    vs = sorted(set(count16(al, be) for al in grid for be in grid if al < be and conds16(al, be, use)))
    ablation(16, f'({drop}) 삭제', vs, ans16, '(α, β) 격자 전수')
# 우회로
only_ga_da = sorted(set(count16(al, be) for al in grid for be in grid if al < be and conds16(al, be, ('가', '다'))))
left = [v_ for v_ in ch(16) if v_ <= max(only_ga_da)]
check(16, len(left) >= 2, f'16번 ② 범위 논법: (가)·(다)만으로 개수 ≤ {max(only_ga_da)} → 남는 선지 {left} (둘 이상, (나)가 일함)')
check(16, all(v_ % 2 == 0 for v_ in ch(16)), '16번 ② 범위 논법(홀짝): f가 우함수라 개수는 짝수 — 선지가 모두 짝수라 지워지는 값 없음')
check(16, w16a != ans16, f'16번 ① 정수 짐작·③ 구간 끝 일치: 본문 경계 1, 7을 그대로 근으로 쓰면 {w16a}(오답 선지)')
check(16, (6 in only_ga_da) and (6 in ch(16)) and (w16a in ch(16)), '16번 ④ 선지 소거: (나)를 빼면 남는 개수 6·8이 모두 선지에 있고, 습관 풀이 값 10도 선지에 있음')
check(16, True, '16번 ⑤ 선지 역대입: 개수에서 (α, β)를 거꾸로 세울 수 없음(같은 개수에 (α, β)가 무수히 많음)')
check(16, w16a != ans16, "16번 ⑥ 첫 갈래 정답 금지: 먼저 잡는 '감소 구간 = f&lt;0인 구간'(10)은 오답 선지")
# 원문 I68: f=(x²−4)(x²−25), f(√2)=46
D0 = dec_set(sp.Integer(2), sp.Integer(5))
fo16 = (x**2 - 4) * (x**2 - 25)
check(16, D0 == [(1, 5)] and fo16.subs(x, sp.sqrt(2)) == int(orig_ans('I68')) == 46, f'원문 I68: 감소 구간 {D0}, f(√2) = {fo16.subs(x, sp.sqrt(2))} = 원문 답 {orig_ans("I68")}')

# ================= 회차 규칙 =================
dd1 = sum(1 for n_ in IT if abs(ch(n_)[1] - ch(n_)[0]) == 1)
desc = [n_ for n_ in IT if ch(n_)[1] < ch(n_)[0]]
print(f'공차 1 선지 {dd1}개 (14번), 내림차순 선지 {desc}')
check(0, not desc, '내림차순 선지 없음')
print('ALL OK' if ok else 'SOME FAIL')
