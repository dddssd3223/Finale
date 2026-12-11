# -*- coding: utf-8 -*-
# 17번 후보 A17 (J48 변형) 2판 검증 · author='claude'
# 정답 · 유일성(근 배치 갈래 전수 + 기호 유도 + 근 격자 수치 전수) · sol 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J48 확인
import os, sys, re, itertools
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
x = sp.symbols('x', real=True)
m, d = sp.symbols('m d', positive=True)
al_, be_, ga_ = sp.symbols('alpha beta gamma', real=True)
R = sp.Rational
ok = True
trap = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz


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
head = ''.join(l for l in SRC.splitlines(True)[:6] if l.startswith('#'))
check(not re.search(r'대칭|중점|\\int|d\^2|m\^2|\b10\b|sqrt|갈래', head), '머리 주석에 풀이(대칭 · 식 · 답) 없음')
body = IT['body']
txt_body = body.split('<div')[0]
check(body.count('?') == 1 and '보기' not in body and '오직' not in body and r'\sum' not in body and '합' not in body
      and '개수' not in body and '|' not in txt_body and '최댓값' not in body and '최솟값' not in body and '차' not in txt_body.replace('삼차', '').replace('최고차', ''),
      '묻는 값 하나 · 보기 · 오직 · 합 · 개수 · 절댓값 · 최대최소 · 넓이의 차 없음')
check('<br>' not in body and '\n' not in body.strip(), '본문에 <br> · 들여쓴 줄 없음')
check('<img src="fig_17.svg"' in body and os.path.exists(os.path.join(HERE, 'fig_17.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_17.svg')),
      '그림 fig_17.svg (parts · 회차 폴더)')
check(r'최고차항의 계수가 \(1\)' in body and r'\(x\)축 및 \(y\)축으로 둘러싸인' in body and '왼쪽 부분' in body and '오른쪽 부분' in body
      and r'S_1=S_2=S_3=1' in body and r"f'(0)" in body and 'f(3)' not in body, "본문: 계수 1, S1(x축 · y축), S2 왼쪽, S3 오른쪽, S1=S2=S3=1, 묻는 값 f'(0), 고정 근 없음")
txt = re.sub(r'<[^>]*>|&[lg]t;|S_\d', ' ', body)
bnums = set(int(s + dg) for s, dg in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig17.py'), encoding='utf-8').read()
labs = re.findall(r"K\.(?:label|sub|rich)\(ax,[^,]+,[^,]+,\s*('[^']*'(?:,\s*'[^']*')?)", figsrc)
check(labs and all(not re.search(r'\d', l.split(',')[0]) for l in labs) and 'K.tex' not in figsrc, f'그림 글자는 {labs}뿐(수치 · 좌표 없음, K.tex 없음)')
fD, fR = (float(v) for v in re.search(r'^D, RR, S = ([\d.]+), ([\d.]+),', figsrc, re.M).groups())
true_r = float((2 - sp.sqrt(2))/sp.sqrt(2))
check(true_r + 0.05 < fR < 1 - 0.05, f'그림 중립: (y축 조각 폭)/(반폭) = {fR} — 실제 {true_r:.3f}와 오답(간격 같음) 1.0 사이')


# ---------- 넓이 (본문 정의 그대로, 수치)
def areas_num(r1, r2, r3, n=40001):
    """세 근 r1<r2<r3, f=(x−r1)(x−r2)(x−r3). S1: 곡선 · x축 · y축으로 둘러싸인 부분(0이 근 사이면 y축이 자른 조각들), S2, S3: 두 조각"""
    fN = lambda t: (t - r1)*(t - r2)*(t - r3)
    def A(p, q):
        t = np.linspace(p, q, n); return trap(np.abs(fN(t)), t)
    S2, S3 = A(r1, r2), A(r2, r3)
    if r1 > 0:
        S1 = [A(0, r1)]
    elif r3 < 0:
        S1 = [A(r3, 0)]
    elif r1 < 0 < r2:
        S1 = [A(r1, 0), A(0, r2)]          # y축이 왼쪽 조각을 자름
    elif r2 < 0 < r3:
        S1 = [A(r2, 0), A(0, r3)]
    else:
        S1 = []                            # 0이 근: y축과 둘러싸인 부분 없음
    return S1, S2, S3


# ---------- 기호 유도
f3 = (x - al_)*(x - be_)*(x - ga_)
I_ag = sp.factor(sp.integrate(f3, (x, al_, ga_)))
check(sp.simplify(I_ag - (ga_ - al_)**3*(2*be_ - al_ - ga_)/12) == 0, f'∫α^γ f = (γ−α)³(2β−α−γ)/12 → S2=S3 ⇔ β=(α+γ)/2  ({I_ag})')
fs = (x - m)**3 - d**2*(x - m)
check(sp.expand(fs - (x - (m - d))*(x - m)*(x - (m + d))) == 0, 'f=(x−m)³−d²(x−m) = (x−m+d)(x−m)(x−m−d)')
S2s = sp.integrate(fs, (x, m - d, m)); S3s = -sp.integrate(fs, (x, m, m + d))
check(sp.simplify(S2s - d**4/4) == 0 and sp.simplify(S3s - d**4/4) == 0, 'S2 = S3 = d⁴/4')
check(sp.simplify(sp.integrate(x**3 - d**2*x, (x, -d, 0)) - d**4/4) == 0, 'S2 = ∫_{−d}^0 (x³−d²x)dx (평행이동)')
S1s = -sp.integrate(fs, (x, 0, m - d))
check(sp.simplify(S1s - (m**2 - d**2)**2/4) == 0, f'S1 = −∫0^α f = (m²−d²)²/4 (m>d)')
cmp_ = sp.expand(-sp.integrate(fs, (x, 0, m)))
check(sp.simplify(cmp_ - m**2*(m**2 - 2*d**2)/4) == 0 and sp.simplify(S1s - S2s - cmp_) == 0, 'S1−S2 = −∫0^m f = m²(m²−2d²)/4')
check(sp.expand(fs - (x**3 - 3*m*x**2 + (3*m**2 - d**2)*x - m**3 + m*d**2)) == 0, '전개식')
dv = sp.solve(sp.Eq(d**4/4, 1), d); mv = sp.solve(sp.Eq(m**2*(m**2 - 2*d**2)/4, 0).subs(d, dv[0]), m)
check(dv == [sp.sqrt(2)] and mv == [2], f'd={dv}, m={mv}')
Ff = sp.expand(fs.subs({m: 2, d: sp.sqrt(2)}))
ANS = sp.diff(Ff, x).subs(x, 0)
check(sp.expand(Ff - (x**3 - 6*x**2 + 10*x - 4)) == 0 and ANS == 10, f"f={Ff}, f'(0)={ANS}")
check(sp.simplify(S1s.subs({m: 2, d: sp.sqrt(2)})) == 1 and 2 - sp.sqrt(2) > 0, 'S1=1, α=2−√2>0')
# 모두 음수인 배치: −f(−x)
Fneg = sp.expand(-Ff.subs(x, -x))
check(sp.diff(Fneg, x).subs(x, 0) == ANS and sp.Poly(Fneg, x).LC() == 1, f"세 근이 모두 음수인 배치 −f(−x)={Fneg}: f'(0) 같음")

# ---------- 근 배치 갈래 전수(수치)
r2 = float(sp.sqrt(2))
for (r1, rr2, r3), nm in (((2 - r2, 2, 2 + r2), '양수 배치(정답)'), ((-2 - r2, -2, -2 + r2), '음수 배치(−f(−x))')):
    S1, S2, S3 = areas_num(r1, rr2, r3)
    check(len(S1) == 1 and all(abs(v - 1) < 1e-6 for v in (S1[0], S2, S3)), f'{nm}: S1={S1[0]:.6f}, S2={S2:.6f}, S3={S3:.6f}')
# 0이 두 근 사이: y축이 자른 조각은 그 조각의 일부 → S1 < S2 또는 S3 (모든 표본)
viol = 0
rng = np.random.default_rng(1)
for _ in range(400):
    r = np.sort(rng.uniform(-6, 6, 3))
    if r[0] < 0 < r[2] and abs(r).min() > 1e-3:
        S1, S2, S3 = areas_num(*r, n=4001)
        lobe = S2 if r[0] < 0 < r[1] else S3
        if any(v >= lobe for v in S1): viol += 1
check(viol == 0, '0이 두 근 사이인 배치: y축이 자른 조각은 언제나 그 조각보다 작음(S1=S2=S3 불가, 표본 400)')
# 근 격자 전수: 0<α<β<γ ≤ 5, 1/20 간격에서 S1, S2, S3가 모두 1에 가까운 것
best = []
g = np.arange(0.05, 5.0001, 0.05)
for i, a1 in enumerate(g):
    for b1 in g[i + 1:]:
        for c1 in g[g > b1]:
            # 빠른 정확 공식: S2 = (b−a)³(... ) 대신 다항 적분
            P = np.poly1d(np.poly([a1, b1, c1])).integ()
            s2 = P(b1) - P(a1); s3 = P(b1) - P(c1); s1 = P(0) - P(a1)
            if abs(s1 - 1) < 0.08 and abs(s2 - 1) < 0.08 and abs(s3 - 1) < 0.08:
                best.append((round(a1, 2), round(b1, 2), round(c1, 2)))
check(best and all(abs(b[1] - 2) < 0.11 and abs(b[0] - (2 - r2)) < 0.11 and abs(b[2] - (2 + r2)) < 0.11 for b in best),
      f'근 격자 전수(0<α<β<γ≤5, 0.05 간격, 오차 0.08): 근처 해 {best[:4]}… 모두 (2−√2, 2, 2+√2) 근처')

# ---------- sol 대조
S = IT['sol']
for tok, msg in [(r'\dfrac{(\gamma-\alpha)^3(2\beta-\alpha-\gamma)}{12}', '∫α^γ f 식'), (r'\beta=\dfrac{\alpha+\gamma}{2}', '중점'),
                 (r'f(x)=(x-m)^3-d^2(x-m)', '대칭 꼴'), (r'\dfrac{d^4}{4}=1', 'S2'), (r'd^2=2', 'd²=2'),
                 (r'\dfrac{m^2(m^2-2d^2)}{4}', 'S1−S2'), (r'm^2=2d^2=4', 'm²=4'), (r"f'(0)=3m^2-d^2=12-2=10", '답 10'),
                 (r'x^3-3mx^2+(3m^2-d^2)x-m^3+md^2', '전개'), (r'-f(-x)', '음수 배치'), (r'\dfrac{(m^2-d^2)^2}{4}=1', 'S1 확인')]:
    check(tok in S, f'sol 대조: {msg}')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {4}, f'선지 {ch} 오름차순 공차 4')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]}")
check(IT['ans'] == 2, '정답 ② (분담표 목표)')
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
v = lambda mm, dd_: 3*mm**2 - dd_**2
# ⑤ S1을 대칭 조각처럼 α⁴/4로 봄: α=m−d, d²=2 → (m−d)⁴/4=1 → m−d=√2
tt = sp.symbols('t', positive=True)
sw = [sp.sqrt(2) + t_ for t_ in sp.solve(sp.Eq(tt**4/4, 1), tt)]
w5 = sp.simplify(v(sw[0], sp.sqrt(2)))
check(sw == [2*sp.sqrt(2)] and w5 == 22 and sp.simplify(S1s.subs({m: sw[0], d: sp.sqrt(2)})) == 9, f'⑤ 경로: m={sw}, f\'(0)={w5}, 이때 실제 S1=9')
# ③ d⁴=4를 d²=4로 읽음, S1=(m²−d²)²/4=1 → m²=6
w3 = v(sp.sqrt(6), 2)
check(w3 == 14, f'③ 경로: d=2, m²=6 → {w3}')
check([ch.index(sp.Integer(w)) + 1 for w in (14, 22)] == [3, 5], '오답 14 · 22가 선지 ③⑤')
check(sorted(int(w) for w in IT['wrongs']) == [14, 22] and all(w in IT['choices'] for w in IT['wrongs']), f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
mo = [s for s in sp.solve(sp.Eq(m**2*(m**2 - 4)/4, 1), m) if s.is_real and s > 0]
check(all(sp.simplify(v(s, sp.sqrt(2))) not in ch for s in mo), f"선지 밖: S1=−∫0^m f=1로 놓으면 m={mo}, f'(0)={[sp.simplify(v(s, sp.sqrt(2))) for s in mo]}")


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


fam = sorted({sp.simplify(v(mm, sp.sqrt(2))) for mm in (sp.Rational(3, 2), 2, 3)})
check(len(fam) == 3, f'S1=1 삭제: 대칭 꼴 d²=2에서 m이 자유, f\'(0) {fam}')
ablation('S1=1 삭제', 'undef', f"m이 정해지지 않음 f'(0)={fam}")
# S2=1 삭제(S1=S3=1): 대칭이 아니어도 됨 — 두 해 이상
sols = []
a1s = sp.symbols('a1', positive=True)
for gv in (R(7, 2), 4, R(9, 2)):
    # 근 α<β<γ=gv에서 S3=1, S1=1을 수치로 푼다
    try:
        sol = sp.nsolve([(-sp.integrate(f3, (x, 0, al_))).subs(ga_, gv) - 1, (-sp.integrate(f3, (x, be_, ga_))).subs(ga_, gv) - 1],
                        [al_, be_], [0.6, gv - 1.3])
        aa, bb = float(sol[0]), float(sol[1])
        if 0 < aa < bb < gv:
            fp = float(sp.diff(f3.subs({al_: aa, be_: bb, ga_: gv}), x).subs(x, 0))
            sols.append((float(gv), round(aa, 3), round(bb, 3), round(fp, 3)))
    except Exception:
        pass
check(len({s_[3] for s_ in sols}) >= 2, f"S2=1 삭제(S1=S3=1만): f'(0)가 여럿 {sols}")
ablation('S2=1 삭제', 'undef', f'대칭이 정해지지 않음 {sols[:2]}')
sols3 = []
for aa0 in (R(1, 2), R(3, 5), R(7, 10)):
    try:
        sol = sp.nsolve([(-sp.integrate(f3, (x, 0, al_))).subs(al_, aa0) - 1, sp.integrate(f3, (x, al_, be_)).subs(al_, aa0) - 1],
                        [be_, ga_], [2, 3.5])
        bb, gg = float(sol[0]), float(sol[1])
        if aa0 < bb < gg:
            fp = float(sp.diff(f3.subs({al_: aa0, be_: bb, ga_: gg}), x).subs(x, 0))
            sols3.append((float(aa0), round(bb, 3), round(gg, 3), round(fp, 3)))
    except Exception:
        pass
check(len({s_[3] for s_ in sols3}) >= 2, f"S3=1 삭제(S1=S2=1만): f'(0)가 여럿 {sols3}")
ablation('S3=1 삭제', 'undef', f'대칭이 정해지지 않음 {sols3[:2]}')
kk = sp.symbols('k', positive=True)
dk = sp.sqrt(2/sp.sqrt(kk)); fpk = sp.simplify(kk*(3*(2*dk**2) - dk**2))
ablation('최고차항의 계수 1 삭제', 'undef', f"계수 k면 S2=kd⁴/4=1에서 d가 k마다 달라져 f'(0)={fpk}")
check(sp.simplify(fpk.subs(kk, 1)) == 10 and sp.simplify(fpk.subs(kk, 4)) != 10, f"계수 k: f'(0)={fpk} (k=4: {sp.simplify(fpk.subs(kk, 4))})")

# ---------- 우회로 여섯
check(not sp.sqrt(2).is_integer and not (2 - sp.sqrt(2)).is_integer, '우회 ① 정수 짐작: d=√2, 근 2±√2가 정수 아님 → 정수 근 대입 길 없음')
lo = 2*2   # d²=2를 알아도 f'(0)=3m²−d² > 2d² = 4
check(all(c > lo for c in ch), f"우회 ② 범위 논법: m>d에서 f'(0)>2d²; d²=2를 알아도 f'(0)>{lo}라 다섯 선지가 모두 남음")
two = [sp.simplify(sp.diff(fs.subs({d: sp.sqrt(2), m: mm}), x).subs(x, 0)) for mm in (sp.Rational(3, 2), 3)]
check(len(set(two)) == 2, f"우회 ③ 구간 끝 일치: x=0은 S1의 경계지만 S1·S2 조건 일부만으로는 f'(0)가 정해지지 않음 {two}")
check(22 in ch, '우회 ④ 선지 소거: 습관 경로(S1=α⁴/4)의 값 22가 선지에')
# ⑤ 선지 역대입: (a) f'(0)=v 하나로는 미정계수 셋 중 하나만 정해짐 (b) 대칭 · d²=2를 세운 뒤에도 m²=(v+2)/3만 나와
#     m의 부호(모두 양수 · 모두 음수 갈래)가 정해지지 않음 — 역산 후보가 한 갈래에 몰리지 않음 (c) 각 후보 확인에는 S1 식이 필요
b_, c_, e_ = sp.symbols('b c e')
gen = x**3 + b_*x**2 + c_*x + e_
free = [s for s in (b_, c_, e_) if s not in sp.diff(gen, x).subs(x, 0).free_symbols]
check(len(free) == 2, f"⑤-(a) f'(0)=v는 c만 정함, 자유 계수 {free}")
rev = {}
for c in ch:
    m2 = sp.Rational(int(c) + 2, 3)
    branches = []
    for sgn in (1, -1):
        mm = sgn*sp.sqrt(m2)
        r = sorted([mm - sp.sqrt(2), mm, mm + sp.sqrt(2)], key=float)
        if float(r[0]) > 0: branches.append('양수')
        elif float(r[2]) < 0: branches.append('음수')
        else: branches.append('0을 낌')
    S1c = sp.nsimplify((m2 - 2)**2/4)
    rev[int(c)] = (m2, branches, S1c)
print('    ⑤ 역산표 {v: (m², 갈래, S1)}:', {k_: (str(a_), b__, str(c__)) for k_, (a_, b__, c__) in rev.items()})
check(all(len(set(b__)) >= 2 for _, b__, _ in rev.values()), '⑤-(b) 선지마다 역산 후보가 두 갈래(모두 양수 · 모두 음수)로 갈려 한 갈래에 몰리지 않음')
check([k_ for k_, (_, _, s1) in rev.items() if s1 == 1] == [10], '⑤-(c) 다섯 후보 중 S1=1은 10 하나 — 가리려면 S1=(m²−d²)²/4(정공 (3))가 필요')
check(all(sp.Rational(int(c) + 2, 3) > 2 for c in ch), '⑤-(d) 다섯 후보 모두 m²>d²라 S2=S3=1까지는 만족 — 대칭 · S2 조건으로는 하나도 지워지지 않음')
check(sp.simplify(S1s.subs({m: 2*sp.sqrt(2), d: sp.sqrt(2)})) != 1, '우회 ⑥ 첫 갈래: 먼저 떠올리는 \'간격이 같다\'(m=2d)는 S1=9라 오답 ⑤')

# ---------- 원문 J48 확인
o = F.I['J48']
oans = o[1]['①②③④⑤'.index(o[2])]
a = sp.symbols('a', real=True)
fo = (x - 1)*(x - 5)*(x - a)
ao = 6 + 3*sp.sqrt(2)
S1o = -sp.integrate(fo, (x, 0, 1)); S2o = sp.integrate(fo, (x, 1, 5)); S3o = -sp.integrate(fo, (x, 5, a))
eq = sp.simplify((2*S1o + 2*S3o - 2*(S2o + a**2)).subs(a, ao))
fo6 = sp.simplify(fo.subs({a: ao, x: 6}))
check(eq == 0 and fo6 == -15*sp.sqrt(2) and o[2] == '②' and oans.replace(' ', '') == r'-15\sqrt2',
      f"원문 J48: a=6+3√2에서 2S1, S2+a², 2S3 등차, f(6)={fo6} (원문 정답 {o[2]} {oans})")

print('ALL OK' if ok else 'SOME FAIL')
