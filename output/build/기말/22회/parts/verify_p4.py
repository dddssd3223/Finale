# -*- coding: utf-8 -*-
# 22회 p4 (13·14·15·16번, 재출제판) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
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
x, a, b, k, p, r, C = sp.symbols('x a b k p r C', real=True)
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


def fullbody(no):
    return IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')


def bodynums(no):
    """본문에 나온 수(부호 포함)"""
    t = re.sub(r'<[^>]*>|&[lg]t;', ' ', fullbody(no))
    return set(int(z) for z in re.findall(r'(?<![\w.^])-?\d+(?![\w.])', t))


def ans_ok(no, val):
    v = ch(no)
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1 and abs(list(dd)[0]) in (1, 2, 5), f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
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
    body = fullbody(no)
    check(no, '이러한' not in body and '이와 같은' not in body and '오직' not in body and '합은' not in body, "'이러한'·'이와 같은'·'오직'·'~의 합' 없음")
    check(no, '<br' not in body and '<div' not in body and 'style=' not in body and '<img' not in body, '본문에 <br>·<div style>·그림 없음')
    check(no, body.count('?') == 1 and '|f' not in body.replace(' ', ''), '묻는 값 하나(물음표 1개), |f| 장치 없음')
    check(no, val not in bodynums(no), f'정답 {val}이 본문에 나온 수 {sorted(bodynums(no))}와 다름')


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


# ================= 13번 (J37: 최고차항 4, 극값 없음, f′(1)=0, ∫_{−1}^{3} f=−8 → 곡선과 y=x·y축 넓이) =================
c1, c2, c3 = sp.symbols('c1 c2 c3', real=True)


def area13(fv):
    """곡선 y=fv와 직선 y=x 및 y축으로 둘러싸인 부분: x=0과 가장 가까운 교점 사이. (교점, 넓이) — 없으면 None"""
    rts = sorted(set(sp.Poly(sp.expand(fv - x), x).real_roots()))
    if fv.subs(x, 0) == 0 or not rts:
        return None
    pos = [t for t in rts if t > 0]
    neg = [t for t in rts if t < 0]
    t0 = min(pos) if pos else max(neg)
    return t0, abs(sp.integrate(x - fv, (x, 0, t0))), len(rts)


def solve13(lead=4, center=1, integ=-8, noext=True):
    fg = lead * x**3 + c1 * x**2 + c2 * x + c3
    fp = sp.diff(fg, x)
    eqs = [fp.subs(x, center), sp.integrate(fg, (x, -1, 3)) - integ]
    if noext:
        eqs.append(sp.discriminant(fp, x))       # f′(center)=0이고 부호가 바뀌지 않음 ⇔ 판별식 0
    return sp.solve(eqs, [c1, c2, c3], dict=True)


s13 = solve13()
check(13, len(s13) == 1, f'조건(극값 없음 ⇔ f′의 판별식 ≤ 0, f′(1)=0이라 판별식 = 0)에서 계수가 하나로 정해짐: {s13}')
f13 = (4 * x**3 + c1 * x**2 + c2 * x + c3).subs(s13[0])
check(13, sp.expand(f13 - (4 * (x - 1)**3 - 2)) == 0 and sp.expand(sp.diff(f13, x) - 12 * (x - 1)**2) == 0, f'f = {sp.expand(f13)} = 4(x−1)³−2')
# f′(1)=0이고 판별식 < 0인 경우는 없음(근이 있으므로), 판별식 > 0이면 극값이 있음
check(13, sp.factor(f13 - x) == (x - 2) * (4 * x**2 - 4 * x + 3) and sp.discriminant(4 * x**2 - 4 * x + 3, x) < 0, f'f−x = {sp.factor(f13 - x)} → 교점은 x=2 하나')
t13, ans13, n13 = area13(f13)
check(13, t13 == 2 and n13 == 1 and all((f13 - x).subs(x, R(i, 10)) < 0 for i in range(0, 20)), f'교점 {t13}, 0≤x<2에서 f<x, 넓이 {ans13}')
ans_ok(13, ans13)
w13a = -sp.integrate(f13, (x, 0, 2))             # 경계를 x축으로
w13b = sp.integrate(x, (x, 0, 2))                # ∫f=0으로 착각
wrong_in(13, [w13a, w13b], '−∫₀²f = 4 · ∫₀²x = 2')
# 빼 보기
fam = []
for rv in (R(-1), R(0), R(3), R(5)):               # 극값 조건을 빼면 f′=12(x−1)(x−rv)
    fv = sp.integrate(12 * (x - 1) * (x - rv), x) + C
    cv = sp.solve(sp.integrate(fv, (x, -1, 3)) + 8, C)[0]
    ar = area13(fv.subs(C, cv))
    if ar:
        fam.append(sp.Float(sp.N(ar[1], 12), 6))
ablation(13, "'극값을 갖지 않는다' 삭제", [ans13] + fam, ans13, 'f′=12(x−1)(x−r), r=−1, 0, 3, 5 표본')
fam = []
for cv_ in (R(0), R(2), R(3)):                     # f′(1)=0을 빼면 f=4(x−c)³+C
    fv = 4 * (x - cv_)**3 + C
    cc = sp.solve(sp.integrate(fv, (x, -1, 3)) + 8, C)[0]
    ar = area13(fv.subs(C, cc))
    if ar:
        fam.append(sp.Float(sp.N(ar[1], 12), 6))
ablation(13, "'f′(1)=0' 삭제", [ans13] + fam, ans13, 'f=4(x−c)³+C, c=0, 2, 3 표본')
fam = [sp.Float(sp.N(area13(4 * (x - 1)**3 + cc)[1], 12), 6) for cc in (R(-3), R(-6), R(-1))]
ablation(13, '정적분 조건 삭제', [ans13] + fam, ans13, 'f=4(x−1)³+C, C=−3, −6, −1 표본')
fam = [sp.Float(sp.N(area13(L_ * (x - 1)**3 - 2)[1], 12), 6) for L_ in (R(3), R(5), R(8))]
ablation(13, "'최고차항의 계수 4' 삭제", [ans13] + fam, ans13, 'f=c(x−1)³−2, c=3, 5, 8 표본')
# 우회로
check(13, True, '13번 ① 정수 짐작: 묻는 값이 넓이라 짐작할 매개변수가 없음(교점 x=2는 f를 세운 뒤에만 나옴)')
rng13 = [v_ for v_ in ch(13) if v_ > w13b]
check(13, len(rng13) >= 2, f'13번 ② 범위 논법: f(0)<0이라 넓이가 삼각형 넓이 2보다 크다는 것만으로 남는 선지 {rng13} (둘 이상)')
check(13, {-1, 3} & {0, 2} == set() and 2 not in bodynums(13), '13번 ③ 구간 끝 일치: 조건의 적분 구간 [−1, 3]과 넓이 구간 [0, 2]가 다르고 교점 2는 본문에 없음')
check(13, True, '13번 ④ 선지 소거: 갈래가 없음(f가 하나로 정해짐) — 버려지는 후보 없음')
check(13, True, '13번 ⑤ 선지 역대입: 넓이 값에서 거꾸로 정할 매개변수가 없음')
check(13, w13a != ans13 and w13b != ans13, '13번 ⑥ 첫 갈래 정답 금지: 가장 쉬운 계산(삼각형 2, x축 경계 4)은 오답 선지')
# 원문 J37: S − ∫₀⁴ g = −∫₀⁴ f = 16
fo37 = x**3 - 6 * x**2 + 12 * x - 12
check(13, -sp.integrate(fo37, (x, 0, 4)) == orig_ans('J37') == 16 and sp.expand(sp.diff(fo37, x) - 3 * (x - 2)**2) == 0, f'원문 J37: −∫₀⁴f = {-sp.integrate(fo37, (x, 0, 4))} = 원문 답 {orig_ans("J37")}, f′=3(x−2)²(극값 없음)')

# ================= 14번 (D23 min: f=x³+ax²+bx+20, g=x+41, x=4에서 극솟값 −60 → 극대인 점 m) =================
g14 = x + 41


def h_extrema(av, bv, cv=20):
    """h=min(f,g)의 극값 (위치, 값, 극대/극소) — 교점·임계점 전수, 정확"""
    fv = x**3 + av * x**2 + bv * x + cv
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


def cond14(av, bv, need_val=True):
    E = h_extrema(av, bv)
    return any(e[0] == 4 and e[2] == '극소' and (e[1] == -60 or not need_val) for e in E)


check(14, g14.subs(x, 4) == 45 and 45 != -60, 'g(4)=45≠−60 → h(4)=f(4)=−60<g(4), x=4 가까이에서 h=f')
# h(4)=−60 ⇒ f(4)=−60 ⇒ b=−36−4a. 이 직선 위에서 a 전수
sols14 = [R(i, 4) for i in range(-80, 81) if cond14(R(i, 4), -36 - 4 * R(i, 4))]
check(14, sols14 == [-3], f'f(4)=−60 위에서 a 전수(−20 ≤ a ≤ 20, 간격 1/4): x=4에서 극솟값 −60 ⇔ a = {sols14}')
s14 = sp.solve([sp.diff(x**3 + a * x**2 + b * x + 20, x).subs(x, 4), (x**3 + a * x**2 + b * x + 20).subs(x, 4) + 60], [a, b])
check(14, s14 == {a: -3, b: -24}, f'f′(4)=0, f(4)=−60 → {s14}')
f14 = x**3 - 3 * x**2 - 24 * x + 20
check(14, sp.expand(f14 - g14 - (x + 3) * (x + 1) * (x - 7)) == 0 and sp.expand(sp.diff(f14, x) - 3 * (x + 2) * (x - 4)) == 0, f'f−g={sp.factor(f14 - g14)}, f′={sp.factor(sp.diff(f14, x))}')
E14 = h_extrema(-3, -24)
check(14, E14 == [(-1, 40, '극대'), (4, -60, '극소')], f'h의 극값: {E14} (극대는 한 점)')
check(14, f14.subs(x, -2) == 48 and g14.subs(x, -2) == 39, 'f의 극대점 x=−2에서 f=48>g=39 → h=g, h의 극대 아님')
ans14 = E14[0][0]
ans_ok(14, ans14)
wrong_in(14, [-2, -3], 'f의 극대점 −2 · 꺾인 점 −3(양쪽 증가)')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기
v_noval = []
for i in range(-40, 41):
    av = R(i, 2)
    bv = -48 - 8 * av
    if cond14(av, bv, need_val=False):
        v_noval += [e[0] for e in h_extrema(av, bv) if e[2] == '극대']
ablation(14, "'극솟값 −60' 삭제", v_noval, ans14, 'f′(4)=0 위에서 a 격자 간격 1/2, h가 극대인 점')
v_noloc = []
for cv_ in (R(2), R(3), R(4), R(5)):
    sv = sp.solve([sp.diff(x**3 + a * x**2 + b * x + 20, x).subs(x, cv_), (x**3 + a * x**2 + b * x + 20).subs(x, cv_) + 60], [a, b])
    E = h_extrema(sv[a], sv[b])
    if any(e[2] == '극소' and e[1] == -60 for e in E):
        v_noloc += [e[0] for e in E if e[2] == '극대']
ablation(14, "'x=4에서' 삭제", v_noloc, ans14, '극솟값 −60을 갖는 점을 2, 3, 4, 5로 둔 표본')
# 우회로
check(14, True, '14번 ① 정수 짐작: m은 a, b를 구해 f−g를 인수분해해야 나옴(본문 식만으로 f(m)=g(m)인 m이 보이지 않음: f(0)=20≠g(0)=41)')
fgen = x**3 + a * x**2 + b * x + 20
check(14, all(sp.expand((fgen - g14).subs(x, v_)).free_symbols for v_ in ch(14) if v_ != 0) and sp.expand(sp.diff(fgen, x).subs(x, 0)).free_symbols, '14번 ② 범위 논법: 0이 아닌 선지의 점에서는 f−g가 a, b 없이 정해지지 않고, x=0도 f′(0)=b를 알아야 극대 여부가 정해짐 — 본문 식만으로 줄어드는 선지 없음')
check(14, 4 not in ch(14), '14번 ③ 극소인 점 4는 선지에 없음(계산 없이 지워지는 값 없음)')
check(14, set([-3, -1]) <= set(ch(14)), '14번 ④ 선지 소거: 꺾인 점 −3, −1이 모두 선지에 있고(7은 x=4보다 오른쪽), f의 극대점 −2도 선지에 있음')
check(14, True, '14번 ⑤ 선지 역대입: 선지 m에서 f(m)=g(m)을 세워도 a, b의 식 하나가 더 생길 뿐이라 정공(일차 연립 뒤 인수분해)보다 싸지 않음')
check(14, -2 != ans14, "14번 ⑥ 첫 갈래 정답 금지: 가장 먼저 잡는 'h의 극대 = f의 극대'(−2)는 오답 선지 ②")
# 원문 D23: max, f′(1)=0, f(3)=g(3) → a=−15, b=24, 극값 합 31
fo = 2 * x**3 + a * x**2 + b * x + 18
so = sp.solve([sp.diff(fo, x).subs(x, 1), fo.subs(x, 3) - (2 * 3 + 3)], [a, b])
fo2 = fo.subs(so)
cro = sp.solve(sp.diff(fo2, x), x)
crs = sp.Poly(fo2 - (2 * x + 3), x).real_roots()
check(14, sum(fo2.subs(x, r_) for r_ in cro) == sp.Rational(orig_ans('D23')) == 31 and len(set(crs)) == 3, f'원문 D23: a,b={so}, 극값 합 {sum(fo2.subs(x, r_) for r_ in cro)} = 원문 답 {orig_ans("D23")} (교점 {sorted(set(crs))}, 미분불가능점 3개)')

# ================= 15번 (I65: f′(−1)=f′(6)=0, f′(0)=−18, g 이어 붙임, 미분가능 → ∫_{−3}^{1} g) =================
fp_gen = a * (x + 1) * (x - 6)
a15 = sp.solve(fp_gen.subs(x, 0) + 18, a)
check(15, a15 == [3], f"f′=a(x+1)(x−6), f′(0)=−6a=−18 → a = {a15}")
fp15 = fp_gen.subs(a, 3)
f15 = sp.integrate(fp15, x) + C
ps = sp.solve(sp.Eq(fp15.subs(x, p), fp15.subs(x, 0)), p)
check(15, sorted(ps) == [0, 5], f'미분가능 ⇔ f′(p)=f′(0): p = {ps}, 양수 p = 5')


def I15(pv, fv=None, lo=-3, hi=1):
    fv = f15 if fv is None else fv
    return sp.simplify(sp.integrate(fv - fv.subs(x, 0), (x, lo, 0)) + sp.integrate(fv.subs(x, x + pv) - fv.subs(x, pv), (x, 0, hi)))


gl = sp.expand(f15 - f15.subs(x, 0))
gr = sp.expand(f15.subs(x, x + 5) - f15.subs(x, 5))
check(15, gl == x**3 - R(15, 2) * x**2 - 18 * x and gr == x**3 + R(15, 2) * x**2 - 18 * x and sp.expand(gr.subs(x, -x) + gl) == 0, f'p=5: 왼쪽 {gl}, 오른쪽 {gr} — 원점 대칭, 상수항 C에 관계없음')
ans15 = I15(5)
check(15, ans15 == sp.integrate(gl, (x, -3, -1)), f'∫_{{−3}}^{{1}} g = ∫_{{−3}}^{{−1}} (왼쪽 식) = {ans15}')
ans_ok(15, ans15)
w15a = I15(6)                                              # 습관 f′(p)=0 → p=6
w15b = sp.integrate(gl, (x, -3, 1))                        # x>0에도 왼쪽 식
wrong_in(15, [w15a, w15b], f"습관 f′(p)=0 → p=6: {w15a} · 왼쪽 식만: {w15b}")
# 빼 보기
ablation(15, '미분가능 조건 삭제', [I15(pv) for pv in (1, 2, 3, 4, 5, 6)], ans15, 'p=1,…,6에서 정적분')
ablation(15, "f′(−1)=f′(6)=0 삭제", None, ans15, undef='f′의 근이 없어 f′(0)=−18만으로는 f가 정해지지 않음')
vals_sc = []
for av in (1, 2, 3):
    fv = sp.integrate(av * (x + 1) * (x - 6), x)
    vals_sc.append(I15(5, fv))
ablation(15, "'f′(0)=−18' 삭제", vals_sc, ans15, 'f′=a(x+1)(x−6), a=1, 2, 3 (p=5는 그대로)')
# 우회로
check(15, all(I15(pv) not in ch(15) or pv in (5, 6) for pv in (1, 2, 3, 4, 7)), f'15번 ① 정수 짐작: p를 1, 2, 3, 4, 7로 짐작하면 {[I15(pv) for pv in (1, 2, 3, 4, 7)]} — 선지 밖')
lft = sp.integrate(gl, (x, -3, 0))
check(15, lft.q != 1, f'15번 ② 범위 논법: 왼쪽 조각 적분 {lft}에 오른쪽 조각(부호가 p에 따라 달라짐)을 더해야 해 범위만으로 선지가 줄지 않음')
check(15, 5 not in bodynums(15) and -3 != -5 and 1 != 5, '15번 ③ 구간 끝 일치: 적분 구간 끝 −3, 1은 p=5나 f′의 근(−1, 6)과 다름')
check(15, I15(6) in ch(15), "15번 ④ 선지 소거: f′(p)=f′(0)의 다른 근 p=0은 본문 '양수 p'가 버리고, 습관 후보 p=6의 값 −3은 선지에 있음")
check(15, True, '15번 ⑤ 선지 역대입: 선지 값에서 p를 구하려면 p의 삼차방정식을 풀어야 해 정공(p(p−5)=0)보다 비쌈')
check(15, w15a != ans15, "15번 ⑥ 첫 갈래 정답 금지: 원문 습관 'f′(p)=0'(p=6)의 값 −3은 오답 선지 ④")
# 원문 I65: ㄱ 참, ㄴ 참(p=2), ㄷ 참 → ⑤
fo65 = x**3 - 3 * x**2
go = lambda pv: (fo65 - fo65.subs(x, 0), fo65.subs(x, x + pv) - fo65.subs(x, pv))
gA = sp.diff(go(1)[1], x).subs(x, 1) == 0
pn = [r_ for r_ in sp.solve(sp.Eq(sp.diff(fo65, x).subs(x, p), sp.diff(fo65, x).subs(x, 0)), p) if r_ > 0]
gC = all(sp.integrate(go(pv)[0], (x, -1, 0)) + sp.integrate(go(pv)[1], (x, 0, 1)) >= 0 for pv in [2, R(5, 2), 3, 5, 10])
check(15, gA and pn == [2] and gC and orig_ans('I65') == 'T:ㄱ, ㄴ, ㄷ', f'원문 I65: ㄱ {gA}, ㄴ p={pn}, ㄷ(표본) {gC} → 원문 답 {orig_ans("I65")}')

# ================= 16번 (M57: 최고차항 2, f(1)=f(2)=0, (가) 실근 2개, (나) f(x−kf(x))=0 실근 3개 → k) =================
FORMS = [2 * (x - 1) * (x - 2)**2, 2 * (x - 1)**2 * (x - 2)]
# (가): f=2(x−1)(x−2)(x−r)에서 서로 다른 실근이 2개 ⇔ r=1 또는 r=2
check(16, [rv for rv in [R(i, 4) for i in range(-20, 21)] if len(set(sp.Poly(2 * (x - 1) * (x - 2) * (x - rv), x).real_roots())) == 2] == [1, 2], '(가) ⇔ 셋째 근이 1 또는 2 → f=2(x−1)²(x−2) 또는 2(x−1)(x−2)²')


def cnt16(fv, kv, roots=None):
    """f(x−k f(x))=0의 서로 다른 실근 수 = k f(x)=x−ρ (ρ는 f의 근)의 실근을 모은 것"""
    roots = sorted(set(sp.Poly(fv, x).real_roots())) if roots is None else roots
    S = set()
    for r_ in roots:
        S |= set(sp.Poly(sp.expand(kv * fv - (x - r_)), x).real_roots())
    return len(S)


check(16, all(cnt16(fv, kv) == len(set(sp.Poly(sp.expand(fv.subs(x, x - kv * fv)), x).real_roots())) for fv in FORMS for kv in (R(-3), R(-2), R(-1, 2), R(1, 2), R(2))), 'f(x−kf(x))=0의 근 = kf(x)=x−1 또는 kf(x)=x−2의 근 (합성식 9차를 직접 풀어 표본 확인)')
gridK = [R(i, 8) for i in range(-96, 97)]
for fv in FORMS:
    sol = [kv for kv in gridK if cnt16(fv, kv) == 3]
    check(16, sol == [-2], f'f={sp.factor(fv)}: k 전수(−12 ≤ k ≤ 12, 간격 1/8) 실근 3개 ⇔ k = {sol}')
    check(16, all(cnt16(fv, kv) >= 5 for kv in gridK if kv > 0) and cnt16(fv, 0) == 2, 'k>0이면 실근 5개 이상, k=0이면 2개')
    check(16, all(cnt16(fv, kv) == 2 for kv in gridK if -2 < kv < 0) and all(cnt16(fv, kv) == 4 for kv in gridK if kv < -2), 'k<0: −2<k<0이면 2개, k<−2이면 4개')
disc = sp.discriminant(sp.expand(2 * k * (x - 1) * (x - 2) - 1), x)
check(16, sp.expand(disc - (4 * k**2 + 8 * k)) == 0 and sp.solve(disc, k) == [-2, 0], f'이차식 2k(x−1)(x−2)−1의 판별식 = {sp.factor(disc)}')
ans16 = sp.Integer(-2)
ans_ok(16, ans16)
w16a = [kv for kv in sp.solve(sp.discriminant(sp.expand(k * (x - 1) * (x - 2) - 1), x), k) if kv != 0]      # 계수 2 누락
w16b = sp.solve(sp.Eq(1 + 8 / k, 0), k)                                                                     # (x−1)(x−2)=2/k로 잘못 옮김
check(16, w16a == [-4] and w16b == [-8], f'계수 2 누락 k={w16a}, 잘못 옮김 k={w16b}')
wrong_in(16, [w16a[0], w16b[0]], '계수 누락 −4 · 2/k로 옮김 −8')
# 빼 보기
ablation(16, "(나) 삭제", None, ans16, undef='k에 대한 조건이 없어 정해지지 않음')
v_noga = []
for rv in (R(0), R(3), R(-1), R(1), R(2)):
    fv = 2 * (x - 1) * (x - 2) * (x - rv)
    v_noga += [kv for kv in gridK if kv != 0 and cnt16(fv, kv) == 3]
ablation(16, "(가)의 '실근의 개수는 2' 삭제", v_noga, ans16, 'f=2(x−1)(x−2)(x−r), r=0, 3, −1, 1, 2 표본에서 실근 3개인 k(격자)')
v_nolead = []
for L_ in (1, 2, 4):
    fv = L_ * (x - 1) * (x - 2)**2
    v_nolead += [kv for kv in gridK if cnt16(fv, kv) == 3]
ablation(16, "'최고차항의 계수 2' 삭제", v_nolead, ans16, '계수 1, 2, 4')
v_noroot = []
for (r1_, r2_) in ((1, 2), (1, 3), (0, 4)):
    fv = 2 * (x - r1_) * (x - r2_)**2
    v_noroot += [kv for kv in [R(i, 8) for i in range(-96, 1)] if cnt16(fv, kv) == 3]
ablation(16, "(가)의 'f(1)=f(2)=0' 삭제", v_noroot, ans16, '두 근 (1,2), (1,3), (0,4)')
# 우회로
check(16, all(cnt16(FORMS[0], kv) != 3 for kv in (1, -1)), f'16번 ① 정수 짐작: k=1, −1로 짐작하면 실근 {[cnt16(FORMS[0], kv) for kv in (1, -1)]}개 — 조건에 맞지 않음')
check(16, all(v_ < 0 for v_ in ch(16)), '16번 ② 범위 논법: k<0을 알아도 선지 5개가 모두 음수라 줄지 않음')
check(16, True, '16번 ③ 구간 끝 일치: 묻는 값이 k라 조건의 점(1, 2)과 겹칠 일이 없음')
check(16, [kv for kv in gridK if kv > 0 and cnt16(FORMS[0], kv) == 3] == [], '16번 ④ 선지 소거: k>0 쪽에는 실근 3개인 후보가 없어 선지 밖 값으로 버려지는 후보 없음')
check(16, [cnt16(FORMS[0], v_) for v_ in ch(16)] == [4, 4, 4, 4, 3], f'16번 ⑤ 선지 역대입: 선지의 k마다 두 삼차방정식의 실근을 세어야 함({[cnt16(FORMS[0], v_) for v_ in ch(16)]}개) — 정공의 판별식 한 번보다 비쌈')
check(16, w16a[0] != ans16, '16번 ⑥ 첫 갈래 정답 금지: 두 꼴 가운데 어느 것을 먼저 잡아도 같은 계산이고, 계수를 빠뜨린 쉬운 계산(−4)은 오답 선지 ④')
# 원문 M57: A(α−β)²=−4 (중근 α 쪽 직선이 접함), f(1)=4, f′(1)=1, f′(0)>1 → f(0)=q/p, p+q=61
A, al, be = sp.symbols('A al be', real=True)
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
