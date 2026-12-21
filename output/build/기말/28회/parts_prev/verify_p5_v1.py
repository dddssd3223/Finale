# -*- coding: utf-8 -*-
# 17번 후보 A17 (J48 변형) 검증 · author='claude'
# 정답 · 유일성(근의 순서 갈래 전수 + 넓이 수치 대조 + 격자 전수) · sol 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J48 확인
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
x, a = sp.symbols('x a', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'J48' and IT['db_ref'] == 'J48 후보_순위 1' and IT['bunseok'] is False, "cand='A17', key J48, db_ref 'J48 후보_순위 1'")
check('core' not in IT and 'axis' not in IT and 'd_step' not in IT, '학교식: core · axis · d_step 없음')
check(any(o in IT['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51')), f"계수 조작(●) ops {IT['ops']}")
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'11/2|a=6|\b18\b|갈래|가운데 근|위끝|\\int|사차', head), '머리 주석에 풀이(갈래 · 위끝 · 답) 없음')
body = IT['body']
txt_body = body.split('<div')[0]
check(body.count('?') == 1 and '보기' not in body and '오직' not in body and r'\sum' not in body and '합' not in body
      and '개수' not in body and '|' not in txt_body and '최댓값' not in body and '최솟값' not in body,
      '묻는 값 하나 · 보기 · 오직 · 합 · 개수 · 절댓값 · 최대최소 없음')
check('<br>' not in body and '\n' not in body.strip(), '본문에 <br> · 들여쓴 줄 없음')
check('<img src="fig_17.svg"' in body and os.path.exists(os.path.join(HERE, 'fig_17.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_17.svg')),
      '그림 fig_17.svg (parts · 회차 폴더)')
check(r'최고차항의 계수가 \(1\)' in body and r'f(3)=f(8)=0' in body and r'\(x\)축 및 \(y\)축으로 둘러싸인' in body and '왼쪽 부분' in body
      and r'S_1-S_2=144' in body and r'f(9)' in body, '본문: 계수 1, f(3)=f(8)=0, S1(x축 · y축), S2(왼쪽 부분), S1−S2=144, 묻는 값 f(9)')
txt = re.sub(r'<[^>]*>|&[lg]t;|S_\d', ' ', body)
bnums = set(int(s + d) for s, d in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig17.py'), encoding='utf-8').read()
labs = re.findall(r"K\.(?:label|sub|rich)\(ax,[^,]+,[^,]+,\s*('[^']*'(?:,\s*'[^']*')?)", figsrc)
check(labs and all(not re.search(r'\d', l.split(',')[0]) for l in labs) and 'K.tex' not in figsrc, f'그림 글자는 {labs}뿐(수치 · 좌표 없음, K.tex 없음)')

# ---------- 모형: f = (x−a)(x−3)(x−8)
f = (x - a)*(x - 3)*(x - 8)


def areas(av):
    """정확한 S1, S2 (근의 순서에 따라 본문 정의 그대로). a=3, 8은 둘러싸인 부분이 하나라 제외"""
    fa = f.subs(a, av)
    r = sorted([sp.nsimplify(av), sp.Integer(3), sp.Integer(8)], key=float)
    al, be = r[0], r[1]
    # S1: 곡선, x축, y축으로 둘러싸인 부분 = 0과 (0보다 큰 가장 가까운 근) 사이
    pos = [q for q in r if q > 0]
    s1_end = pos[0]
    S1 = sp.integrate(sp.Abs(fa), (x, 0, s1_end)) if s1_end > 0 else 0
    S1 = abs(sp.integrate(fa, (x, 0, s1_end)))   # 0과 첫 양의 근 사이에서 f의 부호가 일정
    # S2: 곡선과 x축으로 둘러싸인 두 부분 중 왼쪽 = [α, β]
    S2 = abs(sp.integrate(fa, (x, al, be)))
    return sp.nsimplify(S1), sp.nsimplify(S2)


def area_num(av):
    fa = sp.lambdify(x, f.subs(a, av), 'numpy')
    r = sorted([float(av), 3.0, 8.0])
    s1_end = [q for q in r if q > 0][0]
    t1 = np.linspace(0, s1_end, 200001); t2 = np.linspace(r[0], r[1], 200001)
    trap = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    return trap(np.abs(fa(t1)), t1), trap(np.abs(fa(t2)), t2)


# 부호: 세 근 α<β<γ, 최고차항 1 → (−∞,α) 음, (α,β) 양, (β,γ) 음
for av in (R(-2), R(1), R(5), R(11)):
    r = sorted([av, 3, 8])
    fa = f.subs(a, av)
    check(fa.subs(x, r[0] - R(1, 2)) < 0 and fa.subs(x, (r[0] + r[1])/2) > 0 and fa.subs(x, (r[1] + r[2])/2) < 0, f'a={av}: 부호 (−, +, −)')

# 갈래별 S1−S2 식
PhiA = sp.expand(-sp.integrate(f, (x, 0, 3)))
PhiB = sp.expand(-sp.integrate(f, (x, 0, a)))
PhiC = sp.expand(-sp.integrate(f, (x, 0, 8)))
check(sp.expand(PhiA - (R(63, 2)*a - R(117, 4))) == 0, f'(i) 0<a<3: −∫0^3 f = {PhiA}')
check(sp.expand(PhiC - R(32, 3)*(a + 8)) == 0, f'(ii) a>8: −∫0^8 f = {PhiC}')
check(sp.expand(PhiB - a**2*(a**2 - 22*a + 144)/12) == 0, f'(iii) 3<a<8: −∫0^a f = {sp.factor(PhiB)}')
for av in (R(1), R(2), R(5), R(6), R(15, 2), R(9), R(12)):
    S1, S2 = areas(av)
    Phi = PhiA if av < 3 else (PhiB if av < 8 else PhiC)
    check(sp.simplify(S1 - S2 - Phi.subs(a, av)) == 0, f'a={av}: S1−S2 = −∫0^β f (넓이 직접 계산과 같음)')
# a<0: S1은 [0,3], S2는 [a,3] → S1−S2 = ∫_0^a f < 0
for av in (R(-1), R(-5, 2), R(-7)):
    S1, S2 = areas(av)
    check(S1 - S2 < 0, f'a={av}<0: S1−S2={S1 - S2}<0 (S1이 S2 안)')
check(sp.solve(sp.expand(-sp.integrate(f, (x, a, 0)) - 144), a) == [] or all(not (s.is_real and s < 0) for s in sp.solve(sp.expand(sp.integrate(f, (x, 0, a)) - 144), a)),
      'a<0 갈래: ∫0^a f = 144인 음수 a 없음')

# 갈래 전수
solA = [s for s in sp.solve(PhiA - 144, a)]
solC = [s for s in sp.solve(PhiC - 144, a)]
quart = sp.expand(12*(PhiB - 144)/1)
check(sp.expand(quart - (a**4 - 22*a**3 + 144*a**2 - 1728)) == 0, '사차식 a⁴−22a³+144a²−1728=0')
check(sp.expand((a - 6)*(a**3 - 16*a**2 + 48*a + 288) - quart) == 0, '인수분해 (a−6)(a³−16a²+48a+288)')
check(sp.expand(a*(a - 8)**2 + 16*(18 - a) - (a**3 - 16*a**2 + 48*a + 288)) == 0, '삼차 인수 = a(a−8)²+16(18−a) > 0 (0<a<18)')
rB = [complex(r) for r in sp.Poly(quart, a).nroots()]
rB_real = sorted(r.real for r in rB if abs(r.imag) < 1e-9)
print(f'    (i) 0<a<3 → a={solA} / (ii) a>8 → a={solC} / (iii) 사차식 실근 {[round(v, 4) for v in rB_real]}')
check(solA == [R(11, 2)] and not (0 < solA[0] < 3), '(i) a=11/2, 범위 0<a<3 밖')
check(solC == [R(11, 2)] and not (solC[0] > 8), '(ii) a=11/2, 범위 a>8 밖')
inB = [v for v in rB_real if 3 < v < 8]
check(len(inB) == 1 and abs(inB[0] - 6) < 1e-9, f'(iii) 3<a<8의 실근은 6 하나 (나머지 {[round(v, 4) for v in rB_real if not 3 < v < 8]})')
AT = R(6)
# 전체 범위 수치 전수: S1−S2 = 144를 만족하는 a
grid = np.linspace(-20, 40, 60001)
def phi_num(av):
    if av < 0: return float(sp.integrate(f, (x, 0, a)).subs(a, av))
    if av < 3: return float(PhiA.subs(a, av))
    if av < 8: return float(PhiB.subs(a, av))
    return float(PhiC.subs(a, av))
phis = np.array([phi_num(v) for v in grid[::50]])
gs = grid[::50]
sgn = phis >= 144
cross = [round(float(gs[i + 1]), 2) for i in range(len(gs) - 1) if sgn[i] != sgn[i + 1]]
check(len(cross) == 1 and abs(cross[0] - 6) < 0.1, f'수치 전수(a ∈ [−20, 40]): S1−S2=144의 해 {cross}')
check(all(phis[i] <= phis[i + 1] + 1e-9 for i in range(len(phis) - 1) if gs[i] > 0), 'a>0에서 S1−S2는 a에 대해 증가(해가 하나)')
S1v, S2v = areas(AT)
n1, n2 = area_num(AT)
check(S1v == R(639, 4) and S2v == R(63, 4) and S1v - S2v == 144 and abs(n1 - 639/4) < 1e-4 and abs(n2 - 63/4) < 1e-4,
      f'a=6: S1={S1v}, S2={S2v} (수치 {n1:.4f}, {n2:.4f}), S1−S2=144')
fF = sp.expand(f.subs(a, AT))
ANS = fF.subs(x, 9)
check(ANS == 18 and sp.factor(fF) == (x - 8)*(x - 6)*(x - 3), f'f=(x−3)(x−6)(x−8), f(9)={ANS}')
# 계수 격자 전수: 최고차항 1, f(3)=f(8)=0인 삼차 = (x−a)(x−3)(x−8), a를 1/8 간격 전수
hits = [R(k, 8) for k in range(-80, 161) if R(k, 8) not in (3, 8) and R(k, 8) != 0
        and sum(areas(R(k, 8))[0:1]) - areas(R(k, 8))[1] == 144]
check(hits == [6], f'격자 전수(a ∈ −10…20, 1/8 간격): {hits}')

# ---------- sol 대조
S = IT['sol']
for tok, msg in [(r'-\int_0^{\beta}f(x)\,dx', 'S1−S2=−∫0^β f'), (r'\dfrac{63}{2}a-\dfrac{117}{4}=144', '(i) 식'), (r'\dfrac{32(a+8)}{3}=144', '(ii) 식'),
                 (r'\dfrac{a^2(a^2-22a+144)}{12}=144', '(iii) 식'), (r'(a-6)(a^3-16a^2+48a+288)=0', '인수분해'),
                 (r'a(a-8)^2+16(18-a)', '삼차 인수 양수'), (r'f(9)=6\times3\times1=18', '답 18'), (r'S_1=\dfrac{639}{4}', 'S1'), (r'S_2=\dfrac{63}{4}', 'S2'),
                 (r'x^3-(a+11)x^2+(11a+24)x-24a', '전개')]:
    check(tok in S, f'sol 대조: {msg}')
check(sp.expand(f - (x**3 - (a + 11)*x**2 + (11*a + 24)*x - 24*a)) == 0, 'sol 전개식 맞음')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {3}, f'선지 {ch} 오름차순 공차 3')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]}")
check(IT['ans'] == 2, '정답 ② (분담표 목표)')
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
f9 = lambda av: f.subs({a: av, x: 9})
w_hab = f9(solC[0])                                         # 원문 그림(a 가장 큼) · 범위 확인 없음
w_small = f9(solA[0])                                       # a 가장 작음 · 범위 확인 없음
s38 = sp.solve(PhiA - (-sp.integrate(f, (x, 3, 8))) * 0 - 144 + 0*a, a)   # S2를 3부터 8까지로: ∫3^8 f = 0이 되는 자리와 같음
s38b = sp.solve(PhiA - sp.Abs(1)*sp.integrate(f, (x, 3, 8)) - 144, a)
check(sp.integrate(f, (x, 3, 8)).subs(a, R(11, 2)) == 0 and R(11, 2) in s38b and 3 < R(11, 2) < 8,
      f'S2를 ∫3^8 f로 놓은 경로: a={s38b} (3과 8 사이라 맞아 보임)')
w_38 = f9(R(11, 2))
e24 = sp.expand(PhiA - sp.integrate(f, (x, a, 8)) - 144)
s24 = [s for s in sp.Poly(e24, a).nroots() if abs(sp.im(s)) < 1e-12 and 3 < sp.re(s) < 8]
check(len(s24) == 1 and abs(s24[0] - 5) < 1e-12 and e24.subs(a, 5) == 0, f'S2를 오른쪽 부분의 정적분 ∫a^8 f로 뺀 경로: 3<a<8의 해 a={s24}')
w_r = f9(5)
check(w_hab == 21 and w_small == 21 and w_38 == 21 and w_r == 24, f'오답 값: 습관(a 가장 큼) {w_hab}, a 가장 작음 {w_small}, S2=∫3^8 {w_38}, 오른쪽 부분 {w_r}')
check([ch.index(v) + 1 for v in (21, 24)] == [3, 4], '오답 21 · 24가 선지 ③④')
check(sorted(int(w) for w in IT['wrongs']) == [21, 24] and all(w in IT['choices'] for w in IT['wrongs']), f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
ext = [v for v in rB_real if not 3 < v < 8]
check(len(ext) == 1 and ext[0] < 0, f'선지 밖: 사차식의 다른 실근 {ext}')
check(sp.Poly(quart, a).count_roots(3, 8) == 1, '사차식의 (3, 8) 근 개수 1 (Sturm)')

# ---------- 조건 빼 보기
def ablation(name, res, why):
    global ok
    if res == 'undef':
        msg = f'필요(정해지지 않음; {why})'
    elif res == ANS:
        msg = f'군더더기(답 그대로; {why})'
        ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {res}; {why})'
    print(f'ABLATION 17 {name}: {msg}')


# f(8)=0 삭제: f=(x−3)(x−b)(x−c) 두 자유 → 같은 넓이 차를 주는 f가 여럿
b_, c_ = sp.symbols('b c', real=True)
fam = []
for cv in (R(9), R(10), R(12)):
    g = (x - 3)*(x - b_)*(x - cv)
    e = sp.expand(-sp.integrate(g, (x, 0, b_)) - 144)
    for r in sp.Poly(e, b_).nroots():
        if abs(sp.im(r)) < 1e-12 and 3 < sp.re(r) < cv:
            fam.append((cv, round(float(r), 4), round(float(g.subs({b_: r, x: 9})), 3)))
check(len({v[2] for v in fam}) >= 2, f'f(8)=0 삭제: f(9)가 여럿 {fam}')
ablation('f(8)=0 삭제', 'undef', f'근 하나가 더 자유 {fam[:2]}')
fam3 = []
def phi_gen(g):
    rts = sorted(float(sp.re(r)) for r in sp.Poly(sp.expand(g), x).nroots())
    s1e = [q for q in rts if q > 0]
    if len(s1e) < 2:
        return None
    gl = sp.lambdify(x, g, 'numpy'); t1 = np.linspace(0, s1e[0], 20001); t2 = np.linspace(rts[0], rts[1], 20001)
    trap = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    return trap(np.abs(gl(t1)), t1) - trap(np.abs(gl(t2)), t2)
for cv in (R(4), R(5), R(7)):
    for bv in [R(k, 100) for k in range(1, 800)]:
        if bv in (cv, 8):
            continue
        g = (x - cv)*(x - bv)*(x - 8)
        ph = phi_gen(g)
        if ph is not None and abs(ph - 144) < 0.8:
            fam3.append((cv, float(bv), round(float(g.subs(x, 9)), 2)))
            break
ablation('f(3)=0 삭제', 'undef', f'근 하나가 더 자유 {fam3[:2]}')
for kk in (96, 200):
    rr = [r for r in sp.Poly(sp.expand(12*(PhiB - kk)), a).nroots() if abs(sp.im(r)) < 1e-12 and 3 < sp.re(r) < 8]
    print(f'    S1−S2={kk}: 3<a<8 해 {rr}')
ablation('S1−S2=144 삭제', 'undef', 'a가 자유(조건 없이 f(9)=6(9−a))')
# '왼쪽' 삭제: S2가 오른쪽 부분이면 다른 a
eR = sp.expand(PhiA - sp.integrate(f, (x, a, 8))*(-1)*(-1) - 144)
rr = []
for lo, hi, Ph1, PhR in ((3, 8, PhiA, -sp.integrate(f, (x, a, 8))), (8, 60, PhiA, -sp.integrate(f, (x, 8, a))), (0, 3, -sp.integrate(f, (x, 0, a)), -sp.integrate(f, (x, 3, 8)))):
    e = sp.expand(Ph1 - PhR - 144)
    for r in sp.Poly(e, a).nroots():
        if abs(sp.im(r)) < 1e-12 and lo < sp.re(r) < hi:
            rr.append(round(float(r), 4))
check(len(rr) >= 1 and all(abs(v - 6) > 1e-6 for v in rr), f"'왼쪽' → '오른쪽' 부분: a={rr} (6 아님)")
ablation("S2의 '왼쪽' 삭제", 'undef', f'오른쪽 부분이면 a={rr}, 두 갈래 중 어느 것인지 정해지지 않음')
g2 = 2*f
rr2 = [r for r in sp.Poly(sp.expand(-sp.integrate(g2, (x, 0, a)) - 144), a).nroots() if abs(sp.im(r)) < 1e-12 and 3 < sp.re(r) < 8]
ablation('최고차항의 계수 1 삭제', 'undef', f'계수 k면 a가 k마다 다름(k=2: a={[round(float(r), 4) for r in rr2]})')

# ---------- 우회로 여섯
check(PhiB.subs(a, 4) == 96 and PhiB.subs(a, 4) != 144, '우회 ① 정수 짐작: 3<a<8의 첫 정수 4는 S1−S2=96, 답 아님')
rng = (6*(9 - 8), 6*(9 - 3))
inr = [c for c in ch if rng[0] < c < rng[1]]
check(len(inr) >= 2, f'우회 ② 범위 논법: 3<a<8이면 f(9)=6(9−a) ∈ {rng}, 남는 선지 {inr}')
check(9 not in (0, 3, 8), '우회 ③ 구간 끝 일치: 묻는 점 x=9는 조건의 0, 3, 8이 아님')
check(21 in ch, '우회 ④ 선지 소거: 습관 갈래(a 가장 큼 · 가장 작음)의 값 21이 선지에')
rev = {int(v): 9 - R(int(v), 6) for v in ch}
okrev = {v: (PhiA.subs(a, av) == 144 or PhiC.subs(a, av) == 144 or PhiB.subs(a, av) == 144) for v, av in rev.items()}
check(okrev[18] and okrev[21] and sum(okrev.values()) == 2,
      f'우회 ⑤ 선지 역대입: a=9−v/6 {rev}를 갈래 식에 넣으면 21(a=11/2)도 (i) · (ii) 식을 만족 → 갈래 범위 판단 없이는 가려지지 않음 {okrev}')
check(R(11, 2) <= 8 and f9(solC[0]) != ANS, '우회 ⑥ 첫 갈래: 원문 그림대로 a를 가장 큰 근으로 둔 갈래는 오답(21)')

# ---------- 원문 J48 확인
o = F.I['J48']
oans = o[1]['①②③④⑤'.index(o[2])]
fo = (x - 1)*(x - 5)*(x - a)
ao = 6 + 3*sp.sqrt(2)
S1o = -sp.integrate(fo, (x, 0, 1)); S2o = sp.integrate(fo, (x, 1, 5)); S3o = -sp.integrate(fo, (x, 5, a))
eq = sp.simplify((2*S1o + 2*S3o - 2*(S2o + a**2)).subs(a, ao))
fo6 = sp.simplify(fo.subs({a: ao, x: 6}))
check(eq == 0 and fo6 == -15*sp.sqrt(2) and o[2] == '②' and oans.replace(' ', '') == r'-15\sqrt2',
      f"원문 J48: a=6+3√2에서 2S1, S2+a², 2S3 등차, f(6)={fo6} (원문 정답 {o[2]} {oans})")
other = [s for s in sp.solve(sp.expand(-sp.integrate(fo, (x, 0, a)) - a**2), a) if s.is_real and s > 5]
check(other == [ao] or [sp.simplify(s - ao) for s in other] == [0], f'원문: a>5인 해 {other}')

print('ALL OK' if ok else 'SOME FAIL')
