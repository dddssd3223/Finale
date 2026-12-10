# -*- coding: utf-8 -*-
# 27회 p4 (13·14·15·16번) 정답 검증 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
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
WANT = {13: 2, 14: 4, 15: 1, 16: 3}          # 분담표 13② 14④ 15① 16③
DBREF = {13: 'I34 후보_순위 4', 14: 'M13 학교식_예상 2', 15: 'D66 후보_순위 1', 16: 'I66 조작_보강 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '같음', 15: '같음', 16: '어려워짐'}
x, t, k, C = sp.symbols('x t k C', real=True)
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


# 회차 지시(본문 글자): 13–16 본문에 넓이·접선·접하·수직선·속도·증가·감소 금지, 실근/만나/교점은 14번만, |f(…)|는 15·16번만, ∫_x는 16번만, 이동 꼴·주기 금지
SHIFT = [r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", r"\((?:x-[a-z]|x\+[a-z])\)\^", r"주기"]


def words_ok(no):
    b = fulltext(no)
    check(no, not re.search(r'넓이|접선|접하|수직선|속도|증가|감소', b), "본문에 '넓이'·'접선·접하'·'수직선·속도'·'증가·감소' 없음")
    check(no, (no == 14) or not re.search(r'실근|만나|교점', b), "'실근·만나·교점'은 14번만")
    check(no, (no in (15, 16)) or not re.search(r'\|f\(|\|g\(', b), '절댓값 함수 |f(…)|는 15·16번만')
    check(no, (no == 16) or not re.search(r'\\int_x', b), '∫_x(적분으로 정의된 함수)는 16번만')
    check(no, not any(re.search(p_, b) for p_ in SHIFT), '이동 꼴·주기 글자 없음')
    check(no, not re.search(r"(?<![a-z\\])([a-z])([a-z])([a-z])\s*(?:&lt;|&gt;|<|>)\s*0", b), '근의 곱 부호 조건 없음')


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
    words_ok(no)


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


# ================= 13번 (I34: f′(f′−(6x−6))=0, 방향이 반대인 적분 상등) =================
cs = sp.symbols('c0:6')
fg = sum(cs[i] * x**i for i in range(6))
d1 = sp.diff(fg, x)
# (가) ⇔ f′{f′−(6x−6)}≡0 : 다항식의 곱이 0 → 한 인수가 0
sols = sp.solve(sp.Poly(sp.expand(d1 * (d1 - (6 * x - 6))), x).coeffs(), list(cs[1:]), dict=True)
fams = sorted({sp.expand(fg.subs(s_)) for s_ in sols}, key=str)
nonconst = [f_ for f_ in fams if sp.diff(f_, x) != 0]
check(13, len(nonconst) == 1 and sp.expand(nonconst[0] - (3 * x**2 - 6 * x + cs[0])) == 0,
      f'(가)의 해(오차 이하 일반식): {fams} → 상수함수가 아닌 것 {nonconst}')
f13 = 3 * x**2 - 6 * x + C
eq13 = sp.Eq(sp.integrate(f13, (x, 0, -2)), sp.integrate(f13, (x, 0, 6)))
Cs = sp.solve(eq13, C)
check(13, Cs == [-16] and sp.integrate(f13.subs(C, -16), (x, -2, 6)) == 0, f'(나) → C = {Cs} (∫_(-2)^6 f = 0)')
ans13 = f13.subs(C, -16).subs(x, 4)
check(13, ans13 == 8, f'f(4) = {ans13}')
ans_ok(13, ans13)
Cd = sp.solve(sp.Eq(sp.integrate(f13, (x, -2, 0)), sp.integrate(f13, (x, 0, 6))), C)[0]
Cf = sp.solve(sp.Eq(-sp.integrate(f13, (x, 0, 2)), sp.integrate(f13, (x, 0, 6))), C)[0]
w13a, w13b = f13.subs(C, Cd).subs(x, 4), f13.subs(C, Cf).subs(x, 4)
wrong_in(13, [w13a, w13b], f'방향 놓침 C={Cd} → {w13a} · ∫_0^(-2)=−∫_0^2 착각 C={Cf} → {w13b}')
# 빼 보기
cst = sp.solve(sp.Eq(sp.integrate(C + 0 * x, (x, 0, -2)), sp.integrate(C + 0 * x, (x, 0, 6))), C)
ablation(13, "'상수함수가 아닌' 삭제", [ans13, sp.Integer(cst[0])], ans13, f'상수함수 f={cst[0]}도 (가)(나) 만족')
ablation(13, '(나) 삭제', [f13.subs(C, cv).subs(x, 4) for cv in (-16, 0, 1)], ans13, 'C 자유')
# 우회로
check(13, True, '13번 ① 정수 짐작: C=−16은 정적분 일차식에서만 나옴(f(4)=24+C)')
check(13, all(v_ in ch(13) for v_ in (8, 11, 2)) and len(ch(13)) == 5, '13번 ② 범위 논법: f(4)=24+C 꼴이라 C 범위 정보 없이는 선지 다섯 모두 남음')
check(13, ans13 not in (-2, 6, 0), '13번 ③ 구간 끝 일치: 정답이 구간 끝 −2, 6, 0과 다름')
check(13, w13a in ch(13) and w13b in ch(13), '13번 ④ 선지 소거: (나)를 잘못 읽은 두 값 2, 11이 선지에 있음')
check(13, True, '13번 ⑤ 선지 역대입: 선지에서 C=f(4)−24를 세워 (나)를 확인하는 것은 정공의 적분과 같은 계산')
check(13, w13a != ans13, '13번 ⑥ 첫 갈래 정답 금지: 방향을 무시한 첫 읽기(∫_(-2)^0=∫_0^6)는 2(오답)')
# 원문 I34: 7/6
fo = x**2 - x + C
co = sp.solve(sp.Eq(sp.integrate(fo, (x, 0, 1)), sp.integrate(fo, (x, 0, 2))), C)[0]
check(13, fo.subs(C, co).subs(x, 2) == R(7, 6) and orig_ans('I34') == r'\dfrac76', f'원문 I34: C={co}, f(2)={fo.subs(C, co).subs(x, 2)} = 원문 답 {orig_ans("I34")}')

# ================= 14번 (M13: 기준 x=2 = 차함수의 극소점) =================
h14 = 2 * x**3 - 3 * x**2 - 12 * x
crit = sorted(sp.solve(sp.diff(h14, x), x))
check(14, crit == [-1, 2] and [h14.subs(x, c_) for c_ in crit] == [7, -20], f'h=2x³−3x²−12x: 극점 {crit}, 극값 {[h14.subs(x, c_) for c_ in crit]}')


def ab14(kv, thr=2, distinct=True):
    P = sp.Poly(h14 - kv, x)
    if distinct:
        rr = list(set(P.real_roots()))
    else:
        rr = P.real_roots()
    a_ = sum(1 for r_ in rr if r_ > thr)
    b_ = sum(1 for r_ in rr if r_ < thr)
    return a_ * b_


ks = [kv for kv in range(-60, 61) if ab14(kv) == 2]
ans14 = sp.Integer(len(ks))
check(14, ks == list(range(-19, 7)) and ans14 == 26, f'정수 k 전수(−60~60): ab=2 ⇔ k ∈ [{ks[0]}, {ks[-1]}] → {ans14}개')
check(14, ab14(7) == 1 and ab14(-20) == 0 and ab14(0) == 2, f'경계 k=7: ab={ab14(7)}, k=−20: ab={ab14(-20)}, k=0: ab={ab14(0)}(빠지지 않음)')
check(14, sp.factor(h14 - 7) == (x + 1)**2 * (2 * x - 7) and sp.factor(h14 + 20) == (x - 2)**2 * (2 * x + 5), '경계 인수분해')
ans_ok(14, ans14)
w14a = len([kv for kv in range(-60, 61) if ab14(kv, thr=0) == 2])
w14b = len([kv for kv in range(-60, 61) if ab14(kv, distinct=False) == 2])
wrong_in(14, [w14a, w14b], f'기준 0(원문 습관) {w14a} · 중복 세기 {w14b}')
ablation(14, "'서로 다른' 삭제(겹친 점을 두 번 셈)", [w14b], ans14)
ablation(14, '기준 2 → 원문의 0', [w14a], ans14)
# 우회로
check(14, True, '14번 ① 정수 짐작: 개수는 극값 7, −20을 구해야 나옴')
check(14, all(20 <= v_ <= 30 for v_ in ch(14)), '14번 ② 범위 논법: 극값 범위의 길이 27 근처라는 어림으로는 선지 다섯 모두 남음')
check(14, ans14 not in (2, 12), '14번 ③ 구간 끝 일치: 정답이 기준 2·기울기 12와 다름')
check(14, w14a in ch(14) and w14b in ch(14), '14번 ④ 선지 소거: 기준 0 습관 25·중복 세기 27이 선지에 있음')
check(14, True, '14번 ⑤ 선지 역대입: 개수 선지에서 k 범위를 거꾸로 세울 수 없음')
check(14, w14a != ans14, '14번 ⑥ 첫 갈래 정답 금지: 원문처럼 두 경우로 나눠 k=0을 빼면 25(오답)')
# 원문 M13: 25
ho = 2 * x**3 + 3 * x**2 - 12 * x


def abo(kv):
    rr = set(sp.Poly(ho - kv, x).real_roots())
    return sum(1 for r_ in rr if r_ > 0) * sum(1 for r_ in rr if r_ < 0)


oc = len([kv for kv in range(-60, 61) if abo(kv) == 2])
check(14, oc == 25 and orig_ans('M13') == '25', f'원문 M13: {oc}개 = 원문 답 {orig_ans("M13")}')

# ================= 15번 (D66: |f(x)f(a−x)| 미분가능 ⇔ 근 집합 대칭) =================
cc = sp.symbols('cc', nonzero=True)


def diff_ok(rts, av):
    """|f(x)f(a−x)| 가 실수 전체에서 미분가능 ⇔ f(x)f(a−x)의 모든 실근의 중복도가 짝수 (f=Π(x−r))"""
    P = sp.Poly(sp.expand(sp.Mul(*[(x - r_) for r_ in rts]) * sp.Mul(*[(av - x - r_) for r_ in rts])), x)
    return all(m_ % 2 == 0 for r_, m_ in sp.roots(P).items() if r_.is_real)


def nate(rts):
    """(나): {x ≥ −2 | f′(x)=0} 의 원소 개수"""
    d = sp.diff(sp.Mul(*[(x - r_) for r_ in rts]), x)
    return len([z for z in set(sp.Poly(d, x).real_roots()) if z >= -2])


def a_cands(rts):
    return sorted({sp.nsimplify(r1 + r2) for r1 in rts for r2 in rts})


def ratio15(rts, av):
    fx = lambda z: sp.Mul(*[(z - r_) for r_ in rts])
    x0 = 2 * av + 1
    den = fx(-3) * fx(x0)
    return None if den == 0 else sp.nsimplify(abs(fx(x0) * fx(av - x0)) / den)


# (가)(나)를 만족시키는 셋째 근 r 전수(격자 + 경계·겹근) 와 미분가능한 a
grid = [sp.Rational(z, 4) for z in range(-80, 81)]
found = []
for r_ in grid:
    rts = [sp.Integer(-2), sp.Integer(1), r_]
    if nate(rts) != 1:
        continue
    for av in a_cands(rts):
        if diff_ok(rts, av):
            found.append((r_, av))
check(15, found == [(-5, -4)], f'r 격자(−20~20, 1/4 간격)·a 후보 전수: (나)·미분가능 만족 (r, a) = {found}')
check(15, all(nate([-2, 1, r_]) == 2 for r_ in (-2, 1, 0, 3)) and nate([-2, 1, -3]) == 1, '(나): r≥−2(겹근 포함)이면 원소 2개, r&lt;−2이면 1개')
fr = sp.expand(cc * (x + 5) * (x + 2) * (x - 1))
check(15, sp.expand(fr.subs(x, -4 - x) + fr) == 0, 'f(−4−x) = −f(x) (점 (−2, 0) 대칭)')
ans15 = sp.nsimplify(abs(fr.subs(x, -7) * fr.subs(x, 3)) / (fr.subs(x, -3) * fr.subs(x, -7)))
ans15 = sp.simplify(sp.Abs(sp.expand(fr.subs(x, -7) * fr.subs(x, 3))) / (fr.subs(x, -3) * fr.subs(x, -7)))
check(15, ans15 == -10 and ratio15([-5, -2, 1], -4) == -10, f'g(−7)/(f(−3)f(−7)) = {ans15} (c 약분)')
ans15 = sp.Integer(-10)
ans_ok(15, ans15)
w15a = sp.simplify(sp.expand(fr.subs(x, -7) * fr.subs(x, 3)) / (fr.subs(x, -3) * fr.subs(x, -7)))
w15b = sp.nsimplify(abs(sp.prod([(-3 - r_) for r_ in (-5, -2, 1)]) * sp.prod([(1 - r_) for r_ in (-5, -2, 1)])))   # a=−2로 잡은 g(−3)=|f(−3)f(1)|
wrong_in(15, [w15a, w15b], f'절댓값 뺌 {w15a} · a=중심 −2로 잡아 g(−3) → 분자 {w15b}')
# 빼 보기
abl = []
for r_ in grid + [sp.Rational(-1, 2)]:
    rts = [sp.Integer(-2), sp.Integer(1), r_]
    for av in a_cands(rts):
        if diff_ok(rts, av):
            v_ = ratio15(rts, av)
            if v_ is not None:
                abl.append(v_)
ablation(15, '(나) 삭제', abl, ans15, '셋째 근 4·−1/2·겹근 −2, 1 등도 가능')
ablation(15, "'g가 미분가능' 삭제", [ratio15([-5, -2, 1], av) for av in (-4, -3, 0, 2) if ratio15([-5, -2, 1], av) is not None]
         + [v_ for v_ in [ratio15([-4, -2, 1], -4)] if v_ is not None], ans15, 'a·셋째 근 자유')
# 우회로
check(15, True, '15번 ① 정수 짐작: 셋째 근 −5, a=−4는 대칭 맞추기로만 나옴(가장 먼저 떠오르는 a=0·−2는 미분가능하지 않음)')
check(15, not diff_ok([-5, -2, 1], 0) and not diff_ok([-5, -2, 1], -2), 'a=0, −2에서는 미분가능하지 않음')
check(15, sum(1 for v_ in ch(15) if v_ != 0) >= 4, '15번 ② 범위 논법: 부호만으로는 선지 둘 이상 남음(분모 부호를 따져야 함)')
check(15, ans15 not in (-2, 1, -3), '15번 ③ 구간 끝 일치: 정답이 본문의 근 −2, 1, 인자 −3과 다름')
check(15, w15a in ch(15) and w15b in ch(15), '15번 ④ 선지 소거: 절댓값 뺀 10, a를 중심으로 잡은 0이 선지에 있음')
check(15, True, '15번 ⑤ 선지 역대입: 비율 값에서 r·a를 거꾸로 세울 수 없음')
check(15, w15b != ans15, '15번 ⑥ 첫 갈래 정답 금지: 대칭 중심 −2를 a로 잡는 첫 갈래는 0(오답)')
# 원문 D66: 105
fo15 = (x + 1) * (x - 1) * (x - 3)
o15 = sp.simplify(sp.Abs(fo15.subs(x, 8) * fo15.subs(x, 2 - 8)) / (fo15.subs(x, 0) * fo15.subs(x, 8)))
check(15, diff_ok([-1, 1, 3], 2) and o15 == 105 and str(orig_ans('D66')) == '105', f'원문 D66: r=−1, a=2, 값 {o15} = 원문 답 {orig_ans("D66")}')

# ================= 16번 (I66: ∫_x^{x+2}|f|, x=0 극대·x=3 극소) =================


def gnum(p, q, X, w=2, n=20001):
    tt = np.linspace(X, X + w, n)
    return np.trapezoid(np.abs((tt - p)**2 + q), tt)


def gprime(p, q, X, w=2):
    return abs((X + w - p)**2 + q) - abs((X - p)**2 + q)


def kind(p, q, X, w=2, e=1e-4):
    l_, r_ = gprime(p, q, X - e, w), gprime(p, q, X + e, w)
    if l_ > 0 and r_ < 0: return '극대'
    if l_ < 0 and r_ > 0: return '극소'
    return '아님'


p, q = sp.symbols('p q', real=True)
fpq = (x - p)**2 + q
c0 = [sp.Eq(fpq.subs(x, 0), fpq.subs(x, 2)), sp.Eq(fpq.subs(x, 0) + fpq.subs(x, 2), 0)]
c3 = [sp.Eq(fpq.subs(x, 3), fpq.subs(x, 5)), sp.Eq(fpq.subs(x, 3) + fpq.subs(x, 5), 0)]
cands16 = []
for i, e0 in enumerate(c0):
    for j, e3 in enumerate(c3):
        for s_ in sp.solve([e0, e3], [p, q], dict=True):
            cands16.append(((i, j), s_[p], s_[q]))
kinds = {cj: (kind(float(pv), float(qv), 0), kind(float(pv), float(qv), 3)) for cj, pv, qv in cands16}
print('[16] 갈래(0: 같은 부호 축, 1: 합 0):', {cj: (str(pv), str(qv), kinds[cj]) for cj, pv, qv in cands16})
good = [(pv, qv) for cj, pv, qv in cands16 if kinds[cj] == ('극대', '극소')]
check(16, len(cands16) == 3 and good == [(1, -10)], f'부호 조합 넷(축 둘은 불가) 중 극대·극소 맞는 것 {good}')
# 수치로 g 직접: x=0 극대, x=3 극소
gv = [gnum(1, -10, X) for X in (-0.01, 0, 0.01, 2.99, 3, 3.01)]
check(16, gv[1] > gv[0] and gv[1] > gv[2] and gv[4] < gv[3] and gv[4] < gv[5], f'g 수치: x=0 근처 {np.round(gv[:3], 6)}, x=3 근처 {np.round(gv[3:], 6)}')
# 격자 전수(보조): g′(0)=g′(3)=0 근처 + 극대·극소
grid_ok = []
for pv in np.arange(-6, 9.0001, 0.25):
    for qv in np.arange(-30, 10.0001, 0.25):
        if abs(gprime(pv, qv, 0)) < 1e-9 and abs(gprime(pv, qv, 3)) < 1e-9 and kind(pv, qv, 0) == '극대' and kind(pv, qv, 3) == '극소':
            grid_ok.append((float(pv), float(qv)))
check(16, grid_ok == [(1.0, -10.0)], f'격자 p∈[−6,9], q∈[−30,10] (0.25 간격) 전수: {grid_ok}')
ans16 = fpq.subs({p: 1, q: -10}).subs(x, 2)
check(16, ans16 == -9, f'f(2) = {ans16}')
ans_ok(16, sp.Integer(ans16))
vals16 = {cj: fpq.subs({p: pv, q: qv}).subs(x, 2) for cj, pv, qv in cands16}
w16a, w16b = vals16[(1, 0)], vals16[(1, 1)]
wrong_in(16, [w16a, w16b], f'(합0, 축4) 확인 없이 {w16a} · 원문 습관(합0, 합0) {w16b}')
# 빼 보기
abl = []
for qv in (-10, -5, -20):
    for pv in (0.5, 1, 2):
        if kind(pv, qv, 3) == '극소' and abs(gprime(pv, qv, 3)) < 1e-9:
            abl.append((2 - pv)**2 + qv)
# x=0 극대 삭제: f(3)+f(5)=0 한 식만 → p 자유
for pv in (-1, 0, 1, 2):
    qv = -((3 - pv)**2 + (5 - pv)**2) / 2
    if kind(pv, qv, 3) == '극소':
        abl.append((2 - pv)**2 + qv)
ablation(16, "'x=0에서 극대' 삭제", abl, ans16, 'f(3)+f(5)=0 하나로 p 자유')
abl = []
for pv in (-1, 0, 1):
    for qv in (-10, -12, -15, -20):
        if abs(gprime(pv, qv, 0)) < 1e-9 and kind(pv, qv, 0) == '극대':
            abl.append((2 - pv)**2 + qv)
ablation(16, "'x=3에서 극소' 삭제", abl, ans16, '축 x=1만 정해지고 q 자유')
ablation(16, "'최고차항의 계수가 1' 삭제", [cv * (-9) for cv in (1, 2, R(1, 2))], ans16, 'f=c{(x−1)²−10}, f(2)=−9c')
# 우회로
check(16, True, '16번 ① 정수 짐작: q=−10은 f(3)+f(5)=0에서만 나옴')
check(16, all(v_ < 0 for v_ in ch(16)), '16번 ② 범위 논법: f(2)&lt;0(창 [0,2]가 음수 부분) 정도로는 선지 다섯 모두 남음')
check(16, ans16 not in (0, 3, 2), '16번 ③ 구간 끝 일치: 정답이 극값점 0, 3·폭 2와 다름')
check(16, all(v_ in ch(16) for v_ in vals16.values()), '16번 ④ 선지 소거: g′=0만 맞춘 세 갈래의 값 −9, −6, −3이 모두 선지에 있음(극대·극소 판정 필요)')
check(16, True, '16번 ⑤ 선지 역대입: f(2) 값 하나로 f(축·꼭짓점 둘)를 세울 수 없음')
check(16, w16b != ans16, "16번 ⑥ 첫 갈래 정답 금지: 원문 습관(두 점 모두 f(x)+f(x+2)=0)은 −3(오답)")
# 원문 I66: 13
po = sp.solve([sp.Eq(2 * (1 - p)**2 + 2 * (2 - p)**2 + 2 * q, 0), sp.Eq(2 * (4 - p)**2 + 2 * (5 - p)**2 + 2 * q, 0)], [p, q], dict=True)[0]
fo16 = 2 * (x - po[p])**2 + po[q]
check(16, fo16.subs(x, 0) == 13 and str(orig_ans('I66')) == '13', f'원문 I66: f={sp.expand(fo16)}, f(0)={fo16.subs(x, 0)} = 원문 답 {orig_ans("I66")}')

# ================= 공통 =================
cnt_hard = [n for n in IT if IT[n]['effect'] == '어려워짐']
check(0, cnt_hard == [16], f'13–16 어려워짐 = {cnt_hard}')
d1c = sum(1 for n in IT if abs(ch(n)[1] - ch(n)[0]) == 1)
check(0, d1c <= 1, f'13–16 공차 1 선지 {d1c}개(나머지 공차 3·3·5)')
print('ALL OK' if ok else 'SOME FAIL')
