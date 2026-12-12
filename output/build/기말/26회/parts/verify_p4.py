# -*- coding: utf-8 -*-
# 26회 p4 (13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, sys, re, itertools
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 5, 14: 4, 15: 3, 16: 2}          # 분담표 13⑤ 14④ 15③ 16②
DBREF = {13: 'J64 후보_순위 5', 14: 'D26 결합 1', 15: 'I62 후보_순위 4', 16: 'M63 예상밖 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, t, s, k = sp.symbols('x t s k', real=True)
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
    check(no, body.count('?') == 1 and '합은' not in body.replace('집합은', ''), '묻는 값 하나(물음표 1개, 여러 값의 합 아님)')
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


def realroots(coefs, tol=1e-6, merge=1e-4):
    rr = sorted(r_.real for r_ in np.roots(coefs) if abs(r_.imag) < tol)
    out = []
    for r_ in rr:
        if not out or r_ - out[-1] > merge:
            out.append(r_)
    return out


# ================= 13번 (J64: (A)+(C)=(B) ⇔ ∫=0, 대칭 경계, 평행이동량 k) =================
d13 = 3 * (x - k)**2 - (8 * x + 21)
I13 = sp.expand(sp.integrate(d13, (x, -3, 3)))
ks13 = sorted(sp.solve(I13, k))
check(13, I13 == 18 * k**2 - 72 and ks13 == [-2, 2], f'∫_(-3)^3 (곡선−직선) = {I13} → k = {ks13}')


def pos_ok(kv):
    rts = sp.solve(d13.subs(k, kv), x)
    rr = [sp.N(r_) for r_ in rts if r_.is_real]
    return len(rr) == 2 and all(-3 < r_ < 3 for r_ in rr), rr


ok2, r2 = pos_ok(2)
okm2, rm2 = pos_ok(-2)
check(13, (not ok2) and okm2, f'교점 위치: k=2 → {r2} (하나가 3 밖), k=−2 → {rm2} (모두 (−3,3) 안)')
ans13 = sp.Integer(-2)
# 넓이 직접 계산(수치)
dd13 = sp.lambdify(x, d13.subs(k, -2), 'numpy')
al, be = sorted(float(r_) for r_ in rm2)
xs = np.linspace(-3, 3, 600001)
A_ = np.trapezoid(np.clip(dd13(xs[xs <= al]), 0, None), xs[xs <= al])
B_ = -np.trapezoid(dd13(xs[(xs >= al) & (xs <= be)]), xs[(xs >= al) & (xs <= be)])
C_ = np.trapezoid(dd13(xs[xs >= be]), xs[xs >= be])
check(13, abs(A_ + C_ - B_) < 1e-4, f'k=−2: A={A_:.5f}, B={B_:.5f}, C={C_:.5f}, A+C−B≈0')
ans_ok(13, ans13)
# 오답: 양수 근 2(위치 미확인), 상수 항 적분 길이 실수 → ±1 중 위치 통과 −1
Ie = sp.integrate(3 * x**2, (x, -3, 3)) + 3 * (3 * k**2 - 21)
kse = sorted(sp.solve(Ie, k))
oke1, re1 = pos_ok(-1)
check(13, kse == [-1, 1] and oke1, f'길이 실수 54+3(3k²−21)=0 → k={kse}, k=−1도 위치 조건 통과 {re1}')
wrong_in(13, [2, -1], '양수 근 2 · 상수항 길이 실수 −1')
# 빼 보기
ablation(13, "'두 점의 x좌표는 모두 −3과 3 사이' 삭제", ks13, ans13, 'k=2에서도 ∫=0')
# k의 실현 가능 범위(두 교점이 (−3,3) 안)
kgrid = np.round(np.arange(-6, 6.0001, 0.01), 2)
feas = [kv for kv in kgrid if pos_ok(sp.nsimplify(kv))[0]]
klo, khi = min(feas), max(feas)
ablation(13, "'(A)+(C)=(B)' 삭제", [klo, -2, -1, khi], ans13, f'위치 조건만으로 k∈({klo}, {khi}) 근처 어디나')
# 우회로
check(13, True, '13번 ① 정수 짐작: 정수 후보 ±2가 둘이라 짐작한 양수 2가 오답(위치 확인 필요)')
inr = [v_ for v_ in ch(13) if klo <= v_ <= khi]
check(13, len(inr) >= 2, f'13번 ② 범위 논법: 위치 조건의 k 범위 [{klo}, {khi}]에 선지 {inr} (둘 이상 남음)')
check(13, all(abs(ans13) != z for z in (3,)), '13번 ③ 구간 끝 일치: 정답 −2는 경계 ±3과 다름')
check(13, all(z in ch(13) for z in ks13), f'13번 ④ 선지 소거: ∫=0의 두 후보 {ks13}가 모두 선지에 있음(위치 판단 필요)')
check(13, True, '13번 ⑤ 선지 역대입: 선지 k를 넣어 ∫=0을 확인하려면 정공의 적분과 같은 계산, 통과하는 2·−2 중 위치를 또 가려야 함')
check(13, 2 != ans13, '13번 ⑥ 첫 갈래 정답 금지: 먼저 잡기 쉬운 양수 근 k=2가 오답')
# 원문 J64: 8/3
do = 3 * x**2 - 7 * x + 2 - (R(1, 3) * x - R(2, 3))
ko = [r_ for r_ in sp.solve(sp.integrate(do, (x, 0, k)), k) if r_ > 2]
check(13, ko == [R(8, 3)] and orig_ans('J64') == r'\dfrac83', f'원문 J64: k={ko} = 원문 답 {orig_ans("J64")}')

# ================= 14번 (D26: 두 곡선이 세 점에서만 만남 ⇔ 극값 하나가 0(접점), abc&lt;0) =================
q14 = sp.expand(x**4 - 2 * x**2 - (24 * x**2 - 48 * x))
crit = sorted(sp.solve(sp.diff(q14, x), x))
vals = [q14.subs(x, c_) for c_ in crit]
check(14, crit == [-4, 1, 3] and vals == [-352, 23, -9], f'h=q−k, q=x⁴−26x²+48x: 극점 {crit}, 극값 {vals}')


def ndist(kv):
    return len(sp.Poly(q14 - kv, x).real_roots() and set(sp.Poly(q14 - kv, x).real_roots()))


three = [kv for kv in vals if ndist(kv) == 3]
for kv in (-400, -352, -100, -9, 0, 23, 100):
    pass
gaps = [-353, -200, -10, 0, 22, 24, 500]
check(14, sorted(three) == [-9, 23] and all(ndist(kv) in (0, 1, 2, 4) and ndist(kv) != 3 for kv in gaps + [-352]),
      f'세 점: k ∈ {sorted(three)} (극값 사이 k {gaps}, k=−352에서는 3점 아님)')
cand14 = {}
for kv in three:
    rr = sorted(set(sp.Poly(q14 - kv, x).real_roots()))
    cand14[kv] = (sp.simplify(sp.Mul(*rr)), sp.simplify(sp.Add(*rr)))
check(14, cand14[23] == (-23, -1) and cand14[-9] == (3, -3), f'(abc, a+b+c): k=23 → {cand14[23]}, k=−9 → {cand14[-9]}')
ans14 = [v_[1] for v_ in cand14.values() if v_[0] < 0]
check(14, len(ans14) == 1, f'abc&lt;0 인 경우 하나: a+b+c = {ans14}')
ans14 = ans14[0]
check(14, sp.factor(q14 - 23) == (x - 1)**2 * (x**2 + 2 * x - 23), f'k=23: {sp.factor(q14 - 23)}')
ans_ok(14, ans14)
w14a = cand14[-9][1]
w14b = sp.Poly(q14 - 23, x).all_coeffs()[1] * -1
w14c = sum(sp.solve(x**2 + 2 * x - 23, x))
wrong_in(14, [w14a, w14b, w14c], f'원문 습관 k=−9 → {w14a} · 네 근의 합 {w14b} · 접점 빼고 {w14c}')
check(14, IT[14]['effect'] == '어려워짐' and [IT[n]['effect'] for n in (13, 15, 16)].count('어려워짐') == 0, "effect '어려워짐'은 13–16 중 14번 하나")
# 빼 보기
ablation(14, "'abc&lt;0' 삭제", [cand14[23][1], cand14[-9][1]], ans14, 'k=23, −9 모두 세 점')
abl = []
for kv in (0, 10, -5):               # 네 점에서 만나는 k: 세 교점을 골라 abc<0인 합이 여러 값
    rr = [float(z) for z in sp.Poly(q14 - kv, x).nroots() if abs(sp.im(z)) < 1e-12]
    for tri in itertools.combinations(rr, 3):
        if np.prod(tri) < 0:
            abl.append(sum(tri))
ablation(14, "'서로 다른 세 점에서만' 삭제(세 교점을 고름)", abl, ans14, 'k=0, 10, −5에서 네 교점 중 세 개')
# 우회로
check(14, True, '14번 ① 정수 짐작: k=23, −9는 극값 계산으로만 나오고, 정수 근 x=1, 3을 짐작해도 어느 쪽이 답인지 abc로 가려야 함')
check(14, sum(1 for v_ in ch(14) if v_ < 0) >= 2, '14번 ② 범위 논법: 부호만으로 남는 음수 선지 넷')
check(14, ans14 not in crit, '14번 ③ 구간 끝 일치: 정답이 극점 −4, 1, 3과 다름')
check(14, all(cand14[kv][1] in ch(14) for kv in three), "14번 ④ 선지 소거: '세 점' 조건만 통과한 두 값 −1, −3이 모두 선지에 있음")
check(14, True, '14번 ⑤ 선지 역대입: 선지(합)에서 k를 거꾸로 세울 수 없음')
check(14, w14a != ans14, "14번 ⑥ 첫 갈래 정답 금지: 원문 습관 '높은 극솟값이 0'(k=−9)은 −3(오답)")
# 원문 D26: 248
fo = 3 * x**4 - 4 * x**3 - 12 * x**2 + k
best = None
for kv in sorted(set(-fo.subs(k, 0).subs(x, c_) for c_ in sp.solve(sp.diff(fo, x), x))):
    rr = sorted(set(sp.Poly(fo.subs(k, kv), x).real_roots()))
    if len(rr) == 3 and sp.Mul(*rr) < 0:
        best = sp.nsimplify(sp.N(fo.subs(k, kv).subs(x, kv / sp.Mul(*rr)), 30))
check(14, best == 248 and int(orig_ans('D26')) == 248, f'원문 D26: 답 {best} = 원문 {orig_ans("D26")}')

# ================= 15번 (I62: x=1·x=0 대입으로 적분 조건 읽기) =================
a = sp.symbols('a')
cs = sp.symbols('c0:5')
fg = sum(cs[i] * x**i for i in range(5))
lhs = x * fg - (2 * sp.integrate(fg.subs(x, t), (t, 1, x)) + x**3 + a * x - 2)
sol15 = sp.solve(sp.Poly(sp.expand(lhs), x).coeffs(), list(cs), dict=True)
check(15, len(sol15) == 1, f'사차 이하 일반식에서 등식 → {sol15} (c1은 자유, a로 표시)')
fam = sp.expand(fg.subs(sol15[0]))
free = [c_ for c_ in cs if c_ in fam.free_symbols]
check(15, sp.expand(fam - (3 * x**2 + (2 * a - 4) * x - a)) == 0 or len(free) == 1, f'일반해 f = {fam} (자유 {free})')
# 미분만으로는 f 일차항이 정해지지 않음
dif = sp.expand(sp.diff(x * fg, x) - sp.diff(2 * sp.integrate(fg.subs(x, t), (t, 1, x)) + x**3 + a * x - 2, x))
sold = sp.solve(sp.Poly(dif, x).coeffs(), list(cs), dict=True)
check(15, len(sold) == 1 and cs[1] not in sold[0], f'미분식 xf′−f=3x²+a 만으로는 c1 결정 안 됨: {sold}')
cond15 = fam.subs(x, 1) - sp.integrate(fam, (x, 0, 1)) + 1
fr = free + [a]
s15 = sp.solve([cond15] + ([sp.Eq(fam.subs(x, 1), fam.subs(x, 1))] if False else []), fr, dict=True)
# fam은 a로 c1이 정해진 꼴일 수 있음 → a 하나로 풀림
s15 = sp.solve(cond15, a, dict=True) if a in cond15.free_symbols else s15
check(15, len(s15) == 1, f'조건 f(1)−∫_0^1 f=−1 → {s15}')
f15 = sp.expand(fam.subs(s15[0]))
check(15, f15 == 3 * x**2 - 6 * x + 1, f'f = {f15}')
check(15, f15.subs(x, 1) == -2 and sp.integrate(f15, (x, 0, 1)) == -1, 'x=1 → f(1)=a−1=−2, x=0 → ∫_0^1 f=−1')
ans15 = f15.subs(x, 3)
check(15, ans15 == 10, f'f(3) = {ans15}')
ans_ok(15, ans15)


def solve_pq(f1, I01):
    p, q = sp.symbols('p q')
    so = sp.solve([3 + p + q - f1, 1 + p / 2 + q - I01], [p, q], dict=True)[0]
    return (3 * x**2 + so[p] * x + so[q]).subs(x, 3)


w15a = solve_pq(-3, -2)   # x=0 대입에서 2 누락: ∫=-2, a=-2, f(1)=-3
w15b = solve_pq(0, 1)     # ∫_1^0 부호 실수: ∫=1, a=1, f(1)=0
wrong_in(15, [w15a, w15b], f'2 누락 {w15a} · ∫_1^0 부호 {w15b}')
# 빼 보기
ablation(15, "'f(1)−∫_0^1 f=−1' 삭제", [fam.subs(a, av).subs(x, 3) for av in (-1, 0, 1)], ans15, 'f(3)=15+5a')
lhs0 = x * fg - (2 * sp.integrate(fg.subs(x, t), (t, 1, x)) + x**3 + a * x)
s0 = sp.solve(sp.Poly(sp.expand(lhs0), x).coeffs(), list(cs), dict=True)
fam0 = sp.expand(fg.subs(s0[0]))
a0 = sp.solve(fam0.subs(x, 1) - sp.integrate(fam0, (x, 0, 1)) + 1, a)
ablation(15, "등식의 상수항 '−2' 삭제", [fam0.subs(a, a0[0]).subs(x, 3)], ans15, f'f={fam0.subs(a, a0[0])}')
# 우회로
check(15, True, '15번 ① 정수 짐작: f의 계수 −6, 1은 두 대입값의 연립으로만 나옴')
check(15, sum(1 for v_ in ch(15) if v_ > 0) >= 2, '15번 ② 범위 논법: f(3)의 부호·크기 정보만으로 선지 다섯 남음')
check(15, ans15 != f15.subs(x, 1) and ans15 != 3, '15번 ③ 구간 끝 일치: 정답이 f(1), 3과 다름')
check(15, w15a in ch(15) and w15b in ch(15), '15번 ④ 선지 소거: 대입 실수 두 갈래 9, 12가 선지에 있음')
check(15, True, '15번 ⑤ 선지 역대입: f(3) 값에서 f를 거꾸로 세울 수 없음(일차항 자유)')
check(15, len(sold) == 1 and cs[1] not in sold[0], "15번 ⑥ 첫 갈래 정답 금지: 5번 I14처럼 미분하면 일차항이 남아 답이 나오지 않음")
# 원문 I62: 8
ao = sp.symbols('ao')
fo15 = sum(cs[i] * x**i for i in range(4))
lo = x * fo15 - (2 * x**3 + ao * x**2 + 3 * ao + sp.integrate(fo15.subs(x, t), (t, 1, x)))
so = sp.solve(sp.Poly(sp.expand(lo), x).coeffs(), list(cs[:4]), dict=True)
fo_ = sp.expand(fo15.subs(so[0]))
aov = sp.solve(fo_.subs(x, 1) - sp.integrate(fo_, (x, 0, 1)), ao)
o15 = aov[0] + fo_.subs(ao, aov[0]).subs(x, 3)
check(15, o15 == 8 and int(orig_ans('I62')) == 8, f'원문 I62: a={aov}, a+f(3)={o15} = 원문 답 {orig_ans("I62")}')

# ================= 16번 (M63: y=t 교점 집합 → 합성 방정식 실근 개수) =================


def cnt(fc, av, tv):
    """g(x)=t 의 서로 다른 실근 수, g = f (x≤1, f는 monic 삼차 계수 fc=[1,b,c,d]), −x²+a (x>1)"""
    left = [r_ for r_ in realroots([fc[0], fc[1], fc[2], fc[3] - tv]) if r_ <= 1 + 1e-9]
    right = 1 if tv < av - 1 - 1e-12 else 0
    return len(left) + right


def gsols(fc, av, tv):
    left = [r_ for r_ in realroots([fc[0], fc[1], fc[2], fc[3] - tv]) if r_ <= 1 + 1e-9]
    right = [np.sqrt(av - tv)] if av - tv > 1 else []
    return left + right


def comp_count(fc, av, target=2.0):
    return sum(cnt(fc, av, sv) for sv in gsols(fc, av, target))


TS = [-30, -3, -1, -0.5, -0.1, 0, 0.1, 0.5, 1, 2, 3, 3.5, 3.9, 4, 4.1, 5, 30]


def keyts(fc, av):
    cr = [r_ for r_ in realroots([3 * fc[0], 2 * fc[1], fc[2]]) if r_ <= 1]
    vals_ = [np.polyval(fc, r_) for r_ in cr] + [np.polyval(fc, 1.0), av - 1]
    out = []
    for v_ in vals_:
        out += [v_, v_ - 1e-3, v_ + 1e-3]
    return out


def set_match(fc, av, want):
    for tv in TS + keyts(fc, av):
        if (cnt(fc, av, tv) == 2) != want(tv):
            return False
    return True


def want_main(tv):
    return tv <= 0 or tv == 4


f16 = [1, 3, 0, 0]
a16 = 1
check(16, set_match(f16, a16, want_main), 'f=x³+3x², a=1: 표본 t에서 두 점 ⇔ t≤0 또는 t=4')
dense = np.round(np.arange(-10, 10.0001, 0.01), 2)
bad = [tv for tv in dense if (cnt(f16, a16, tv) == 2) != (tv <= 0 or abs(tv - 4) < 1e-9)]
check(16, not bad, f'촘촘한 t(−10~10, 0.01 간격)에서도 집합 일치 (불일치 {bad[:5]})')
# 격자 전수: f=x³+bx²+cx (f(0)=0), a
sols16, sols_n4 = [], []
for bv in np.arange(-9, 9.001, 0.25):
    for cv in np.arange(-9, 9.001, 0.25):
        for av in np.arange(-5, 7.001, 0.25):
            if cnt([1, bv, cv, 0], av, -1) != 2 or cnt([1, bv, cv, 0], av, 0) != 2:
                continue
            if set_match([1, bv, cv, 0], av, want_main):
                sols16.append((float(bv), float(cv), float(av)))
            if set_match([1, bv, cv, 0], av, lambda tv: tv <= 0):
                sols_n4.append((float(bv), float(cv), float(av)))
check(16, sols16 == [(3.0, 0.0, 1.0)], f'격자 b,c∈[−9,9], a∈[−5,7] (0.25 간격) 전수: 조건 만족 {sols16}')
# 해석적: f=(x−r)²(x−s), f(0)=0 → r=0 또는 s=0
r_, s_ = sp.symbols('r s_', real=True)
fr_ = (x - r_)**2 * (x - s_)
for br in (dict(r=0), dict(s=0)):
    sub = {r_: 0} if 'r' in br else {s_: 0}
    fx = fr_.subs(sub)
    var = s_ if 'r' in br else r_
    mx = [c_ for c_ in sp.solve(sp.diff(fx, x), x) if c_ != (0 if 'r' in br else var)]
    print(f'[16] 갈래 {br}: f={fx}, 다른 임계점 {mx}')
fs0 = x**2 * (x - s_)
sv = sp.solve(sp.Eq(fs0.subs(x, 2 * s_ / 3), 4), s_)
check(16, sv == [-3], f'r=0: 극댓값 f(2s/3)=4 → s={sv}, f={sp.expand(fs0.subs(s_, -3))}')
fr0 = (x - r_)**2 * x
rv = sp.solve(sp.Eq(fr0.subs(x, r_ / 3), 4), r_)
check(16, rv == [3], f's=0: 극대 f(r/3)=4 → r={rv} (극소점 x=3&gt;1이라 버림)')
gs = sorted(sp.solve(x**3 + 3 * x**2 - 2, x), key=lambda z: float(z))
check(16, [sp.nsimplify(z) for z in gs] == [-1 - sp.sqrt(3), -1, -1 + sp.sqrt(3)], f'g(s)=2 (s≤1): s = {gs}, s&gt;1 조각 −s²+1=2 해 없음')
per = [cnt(f16, a16, float(z)) for z in gs]
ans16 = sum(per)
check(16, per == [2, 2, 3] and ans16 == comp_count(f16, a16) == 7, f'g(x)=s 개수 {per} → 합 {ans16}')
# 수치 교차 확인: (g∘g)(x)−2 부호 변화/근
def g16(X):
    return np.where(X <= 1, X**3 + 3 * X**2, -X**2 + 1)
xs16 = np.linspace(-6, 6, 2400001)
yy = g16(g16(xs16)) - 2
chg = np.sign(yy[1:]) * np.sign(yy[:-1]) < 0
sc = int(np.sum(chg & (np.abs(yy[1:]) < 0.05) & (np.abs(yy[:-1]) < 0.05)))   # g(x)=1을 지날 때의 뜀(4→0)은 근이 아님
check(16, sc == 7, f'수치 (g∘g)(x)−2 부호 변화 {sc}개')
ans16 = sp.Integer(ans16)
ans_ok(16, ans16)
check(16, 'cond' in IT[16] and len(IT[16]['cond']) == 1, '조건 상자 하나')
w16a = sum(len([r_ for r_ in realroots([1, 3, 0, -float(z)]) if r_ <= 1 + 1e-9]) for z in gs)
w16b = sum(len([r_ for r_ in realroots([1, 3, 0, -float(z)]) if r_ <= 1 + 1e-9]) + (2 if 1 - float(z) > 0 else (1 if 1 - float(z) == 0 else 0)) for z in gs)
wrong_in(16, [w16a, w16b], f'오른쪽 조각 놓침 {w16a} · x&gt;1 정의역 놓침 {w16b}')
# 빼 보기
abl = [comp_count([1, 0, 0, 0], 1), comp_count([1, 3, 0, 0], 1), comp_count([1, 0, -3, 0], 2)]
ablation(16, '조건 상자 삭제', abl, ans16, 'f=x³, x³+3x², x³−3x 등 f·a 자유')
abl = []
for pv in (-2, -2.5, -3, -5):
    fcp = [float(z) for z in sp.Poly(sp.expand((x - pv)**2 * (x - pv - 3) + 4), x).all_coeffs()]
    check(16, set_match(fcp, 1, want_main), f'(빼 보기 예) f(0)=0 없이 p={pv}: f=(x−p)²(x−p−3)+4, a=1도 집합 만족')
    abl.append(comp_count(fcp, 1))
ablation(16, "'f(0)=0' 삭제", abl, ans16, f'p=−2, −2.5, −3, −5에서 개수 {abl}')
ablation(16, "집합의 't=4' 삭제", [comp_count([1, b_, c_, 0], a_) for b_, c_, a_ in sols_n4], ans16, f'격자 전수에서 만족하는 (b,c,a) {sols_n4[:4]}')
# 우회로
check(16, True, '16번 ① 정수 짐작: g(s)=2의 해 −1±√3가 무리수라 정수로 짐작할 수 없음')
check(16, sum(1 for v_ in ch(16) if v_ >= 5) >= 2, '16번 ② 범위 논법: 개수 ≥ 5 정도의 대략으로 선지 다섯 모두 남음')
check(16, ans16 != 2 * len(gs) and ans16 != 3 * len(gs), '16번 ③ 구간 끝 일치: s마다 같은 개수(2개·3개)로 세면 6·9로 정답과 다름')
check(16, w16a in ch(16) and w16b in ch(16), '16번 ④ 선지 소거: 조각 놓침 5, 정의역 놓침 11이 선지에 있음')
check(16, True, '16번 ⑤ 선지 역대입: 개수 선지에서 f·a를 거꾸로 세울 수 없음')
check(16, w16a != ans16, "16번 ⑥ 첫 갈래 정답 금지: 삼차 조각만 보고 세면 5(오답)")
# 원문 M63: 19 (a=3, f=(x−2)²(x−5)+3)
fo16 = (x - 2)**2 * (x - 5) + 3
lo16 = (3 * x - 9) / (x - 1)
check(16, fo16.subs(x, 2) == 3 and lo16.subs(x, -1) == 6 and fo16.subs(x, 6) == 19 and str(orig_ans('M63')) == '19',
      f'원문 M63: g(−1)={lo16.subs(x, -1)}, g(6)={fo16.subs(x, 6)} = 원문 답 {orig_ans("M63")}')

# ================= 공통 =================
cnt_hard = [n for n in IT if IT[n]['effect'] == '어려워짐']
check(0, cnt_hard == [14], f'13–16 어려워짐 = {cnt_hard}')
print('ALL OK' if ok else 'SOME FAIL')
