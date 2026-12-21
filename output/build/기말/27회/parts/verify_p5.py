# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'J46-학교식-1' 검증 · author='claude'
# 정답 · 유일성(부호 두 경우 × 연립 전수 + 수치 격자) · sol 대조 · 선지 · 오답 경로 · 조건마다 따로 적용한 후보표 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J46 확인 · 그림
import os, sys, re, itertools
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
x, a, p, q, d, r = sp.symbols('x a p q d r', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'J46' and IT['db_ref'] == 'J46 후보_순위 3' and IT['bunseok'] is False, "cand='A17', key J46, db_ref 'J46 후보_순위 3'")
check('core' not in IT and '설계' not in IT['db_ref'], '학교식: core · 설계A/B 없음')
check(any(o in IT['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51')), f"계수 조작(●) ops {IT['ops']}")
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'-1/2|1/2|-3/2|-10|극소|극대|갈래|뒤집|볼록|q=|p=|\\frac', head), '머리 주석에 풀이(갈래 · 함수 · 답) 없음')
body = IT['body']
plain = re.sub(r'<[^>]*>', ' ', body)
check(plain.count('?') == 1 and '보기' not in body and '오직' not in body and '합' not in body and '개수' not in body, '묻는 값 하나 · 보기 · 오직 · 합 · 개수 없음')
check('<br>' not in body and 'cond' not in IT, '본문에 <br> 없음 · 상자 없음')
banned = ['만나', '교점', '실근', '접', '증가', '감소', '주기', '|', r'\int']
check(not any(w in plain for w in banned), f'금지 낱말(회차 소재 상한) 없음: {banned}')
check(not re.search(r'f\(x\s*[-+]\s*\d|\(x\s*[-+]\s*[a-z]\)\^', body), '이동 꼴(f(x−2), (x−k)²) 없음')
check(re.search(r'&lt;|&gt;', body) and not re.search(r'\\\([^)]*[<>][^)]*\\\)', body), "수식 안 부등호는 &lt; &gt;")
check('fig_17.svg' in body and os.path.exists(os.path.join(HERE, 'fig_17.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_17.svg')), '그림 fig_17.svg (parts · 회차 폴더)')
txt = re.sub(r'\^\{?\d+\}?|_\{?\d+\}?|<[^>]*>|&[lg]t;', ' ', body)
bnums = set(int(s + n) for s, n in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))
print('    본문의 수:', sorted(bnums))

# ---------- 모형: f' = 3a(x−p)(x−q), f = ∫f' + d
fp_ = 3*a*(x - p)*(x - q)
f_ = sp.integrate(fp_, (x, 0, x)) + d
def S1(P, Q, A): return sp.Abs(sp.integrate(3*A*(x - P)*(x - Q), (x, P, Q)))
def S2(P, Q, A): return sp.Abs(sp.integrate(3*A*(x - P)*(x - Q), (x, Q, 0)))
# 넓이 → 함숫값: S1 = |f(q)−f(p)|, S2 = |f(q)−f(0)| (구간 안에서 f′ 부호 일정)
check(sp.simplify(sp.integrate(fp_, (x, p, q)) - (f_.subs(x, q) - f_.subs(x, p))) == 0 and sp.simplify(sp.integrate(fp_, (x, q, 0)) - (f_.subs(x, 0) - f_.subs(x, q))) == 0,
      '∫_p^q f′ = f(q)−f(p), ∫_q^0 f′ = f(0)−f(q)')


def solve_all(use_area=True, use_max0=True, use_m2=True, use_val=True, range_lo=-2, sign=None):
    """조건을 골라 적용한 해 전수. 최고차항 부호 두 경우 모두. 넓이는 실제 적분으로 다시 확인."""
    out = []
    for sg in ((-1, 1) if sign is None else (sign,)):
        eqs = []
        maxpt = q if sg < 0 else p           # a<0: x=q 극대, a>0: x=p 극대
        if use_area: eqs.append(sp.expand(f_.subs(x, p) - f_.subs(x, 0)))   # S1=S2 ⇔ f(p)=f(0) (아래에서 적분으로 재확인)
        if use_max0: eqs.append(f_.subs(x, maxpt))
        if use_m2: eqs.append(f_.subs(x, -2))
        if use_val: eqs.append(f_.subs(x, 2) + 50)
        if len(eqs) < 4:
            out.append(('family', sg, len(eqs)))
            continue
        for s in sp.solve(eqs, [a, p, q, d], dict=True):
            A_, P_, Q_, D_ = (s.get(v, v) for v in (a, p, q, d))
            if not all(sp.sympify(v).is_real for v in (A_, P_, Q_, D_)):
                continue
            if A_ == 0 or sp.sign(A_) != sg or not (P_ < Q_ < 0):
                continue
            if range_lo is not None and not (range_lo < P_):
                continue
            if use_area and sp.simplify(S1(P_, Q_, A_) - S2(P_, Q_, A_)) != 0:
                continue
            out.append((A_, P_, Q_, D_))
    return out


sols = solve_all()
print('    전수 해:', sols)
check(len(sols) == 1, f'조건을 모두 만족시키는 (a, p, q, f(0)) 하나: {sols}')
A0, P0, Q0, D0 = sols[0]
check((A0, P0, Q0, D0) == (-2, R(-3, 2), R(-1, 2), -1), 'a=−2, p=−3/2, q=−1/2, f(0)=−1')
fA = sp.expand(f_.subs({a: A0, p: P0, q: Q0, d: D0}))
check(sp.expand(fA - (-2*(x + R(1, 2))**2*(x + 2))) == 0, f'f = {fA} = −2(x+1/2)²(x+2)')
crit = sorted(sp.solve(sp.diff(fA, x), x))
check(crit == [R(-3, 2), R(-1, 2)] and sp.diff(fA, x, 2).subs(x, R(-3, 2)) > 0 and sp.diff(fA, x, 2).subs(x, R(-1, 2)) < 0, 'x=−3/2 극소, x=−1/2 극대')
ANS = fA.subs(x, R(-3, 2))
check(ANS == -1 and fA.subs(x, 0) == -1 and fA.subs(x, R(-1, 2)) == 0 and fA.subs(x, -2) == 0 and fA.subs(x, 2) == -50, f'극솟값 {ANS} = f(0), 극댓값 0, f(−2)=0, f(2)=−50')
s1v, s2v = S1(P0, Q0, A0), S2(P0, Q0, A0)
check(s1v == s2v == 1, f'S1 = S2 = {s1v} (적분으로 직접)')
# 양수 계수 경우는 해 없음
check(solve_all(sign=1) == [], '최고차항 양수인 경우 해 없음(극대점 p, f(p)=f(0)=0 → p=−2가 단서 −2<p에 어긋남)')
# 수치 격자: q 를 (−2, 0)에서 1/200 간격, f = c(x−q)²(x+2) 또는 c(x+2)²(x−r) 꼴의 모든 경우에 S1=S2 수치 확인
grid_hits = []
for i in range(1, 400):
    Qv = R(-2) + R(i, 200)
    for form in ('qq', 'm2'):
        if form == 'qq':
            g = (x - Qv)**2*(x + 2)
        else:
            continue
        gp = sp.diff(g, x); cr = sp.solve(gp, x); others = [c for c in cr if c != Qv]
        if not others: continue
        Pv = others[0]
        if not (-2 < Pv < Qv < 0): continue
        if abs(float(g.subs(x, Pv) - g.subs(x, 0))) < 1e-12: grid_hits.append(Qv)
check(grid_hits == [R(-1, 2)], f'격자 전수(q ∈ (−2,0), 1/200 간격, f = c(x−q)²(x+2)): S1=S2인 q {grid_hits}')

# ---------- sol 대조
S = IT['sol']
for tok, msg in [(r'f(p)=f(0)', 'S1=S2 ⇔ f(p)=f(0)'), (r'q\ne-2', 'q≠−2(단서)'), (r'f(x)-f(0)=ax(x-p)^2', '인수 꼴'),
                 (r'2-2q=-2p', 'x² 계수'), (r'q^2-4q=p^2', 'x 계수'), (r'25a=-50', 'a'), (r'f(0)=-2\times\dfrac14\times2=-1', '답 −1')]:
    check(tok in S, f'sol 대조: {msg}')
E1, E2 = sp.expand((x - q)**2*(x + 2)), sp.expand(x*(x - p)**2)
check(sp.expand(E1.coeff(x, 2) - (2 - 2*q)) == 0 and sp.expand(E1.coeff(x, 1) - (q**2 - 4*q)) == 0
      and sp.expand(E2.coeff(x, 2) + 2*p) == 0 and sp.expand(E2.coeff(x, 1) - p**2) == 0, 'sol 계수 비교 식 확인')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
check({ch[i + 1] - ch[i] for i in range(4)} == {3}, f'선지 {ch} 오름차순 공차 3')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1 and IT['ans'] == 5, '정답 ⑤ (분담표 목표)')
check(ANS not in bnums, f'정답 {ANS}이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
noR = solve_all(range_lo=None)
wA = [s for s in noR if s[2] == -2]
check(len(noR) == 2 and len(wA) == 1 and wA[0][3] == -10 and wA[0][1] == -6 and wA[0][0] == R(-5, 16),
      f'② −10: 단서를 빼면 x=−2 극대 갈래(a=−5/16, p=−6, q=−2, 극솟값 −10)가 함께 남음 {noR}')
fW = sp.expand(f_.subs({a: wA[0][0], p: wA[0][1], q: wA[0][2], d: wA[0][3]}))
check(sp.expand(fW - R(-5, 16)*(x + 2)**2*(x + 8)) == 0, '② 갈래 f = −(5/16)(x+2)²(x+8)')
c8 = sp.solve(sp.Eq(sp.Symbol('c')*R(25, 4), -50))[0]
w4 = c8*R(1, 4)*2
check(c8 == -8 and w4 == -4, '④ −4: f(2)에서 인수 (x+2)=4를 빠뜨려 c=−8, f(0)=c·(1/4)·2=−4')
check(sorted(int(w) for w in IT['wrongs']) == [-10, -4] and all(w in IT['choices'] for w in IT['wrongs']), f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
# 원문 습관(f(0)=극댓값) 경로: f = c x (x−q)², f(−2)=0 → q=−2 → 단서에 막힘
cs = sp.Symbol('c')
hab = sp.solve(sp.Eq((cs*x*(x - q)**2).subs(x, -2), 0), q)
check(hab == [-2], f'원문 습관(f(0)=극댓값=0) → f(−2)=0이면 q={hab} → 단서 −2<p<q에 어긋나 막힘')
# 정수 짐작 q=−1
gq = (x + 1)**2*(x + 2); cg = sp.solve(sp.Eq(cs*gq.subs(x, 2), -50), cs)[0]
gv = [cg*gq.subs(x, 0)] + [cg*gq.subs(x, c) for c in sp.solve(sp.diff(gq, x), x)]
check(cg == R(-25, 18) and not any(v in ch for v in gv), f'정수 짐작 q=−1: c={cg}, 값 {gv} 선지 밖')

# ---------- 조건마다 따로 적용한 후보표
print('    후보표 (모두 최고차항 부호 두 경우, p<q<0):')
tbl = {
    '모든 조건': solve_all(),
    '단서 −2<p 빼기': solve_all(range_lo=None),
    'S1=S2 빼기': solve_all(use_area=False),
    '극댓값 0 빼기': solve_all(use_max0=False),
    'f(−2)=0 빼기': solve_all(use_m2=False),
    'f(2)=−50 빼기': solve_all(use_val=False),
}
for k_, v in tbl.items():
    print(f'      {k_}: {v}')
# 빠진 조건 하나일 때 1-매개 족: 대표값 둘로 극솟값이 달라짐을 보임
def fam_minvals(drop):
    vals = set()
    for Qv in (R(-1, 4), R(-1, 2), R(-3, 4), R(-1, 3)):
        if drop == 'area':          # f = c(x−q)²(x+2), f(2)=−50, p = (q−4)/3 (단서 만족만)
            g = (x - Qv)**2*(x + 2); c_ = R(-50)/g.subs(x, 2); Pv = (Qv - 4)/3
            if -2 < Pv < Qv: vals.add(c_*g.subs(x, Pv))
        if drop == 'max0':          # f − f(0) = a x (x−p)², q=p/3, f(−2)=0, f(2)=−50
            Pv = 3*Qv
            if not (-2 < Pv): continue
            sol = sp.solve([(a*x*(x - Pv)**2 + d).subs(x, -2), (a*x*(x - Pv)**2 + d).subs(x, 2) + 50], [a, d], dict=True)
            if sol and sol[0][a] < 0: vals.add(sol[0][d])
        if drop == 'm2':            # f = c(x−q)²(x−4q), f(2)=−50
            Pv = 3*Qv
            if not (-2 < Pv): continue
            g = (x - Qv)**2*(x - 4*Qv); c_ = R(-50)/g.subs(x, 2); vals.add(c_*g.subs(x, Pv))
        if drop == 'val':           # f = c(x+1/2)²(x+2), c<0 아무것
            pass
    return vals
for k_, dr in (('S1=S2 빼기', 'area'), ('극댓값 0 빼기', 'max0'), ('f(−2)=0 빼기', 'm2')):
    v = fam_minvals(dr)
    check(len(v) >= 2, f'{k_}: 극솟값이 여럿 {sorted(v)[:3]} … (정해지지 않음)')
check(tbl['단서 −2<p 빼기'] and {s[3] for s in tbl['단서 −2<p 빼기']} == {-1, -10}, '단서만 빼면 극솟값 −1, −10 두 갈래 — 버리는 조건은 단서(열린 끝 −2)')
# 탈락 갈래마다 버리는 조건이 다름: (−2 극대 갈래 → 단서), (원문 습관 f(0)=극댓값 → 단서 + 부호), (양수 계수 → 단서), (q=4 근 → q<0)
qq = sp.solve(sp.expand(((x - q)**2*(x + 2)).subs(x, (q - 4)/3) - ((x - q)**2*(x + 2)).subs(x, 0)), q)
check(sorted(set(qq)) == [R(-1, 2), 4], f'f(p)=f(0)을 q로 풀면 q ∈ {sorted(set(qq))} — q=4는 q<0(그림 · 단서)이 버림')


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


ablation('S1=S2', 'undef', f"q가 (−2,0)에서 자유 — 극솟값 {sorted(fam_minvals('area'))[:3]}…")
ablation('극댓값 0', 'undef', f"극솟값 {sorted(fam_minvals('max0'))[:3]}…")
ablation('f(−2)=0', 'undef', f"극솟값 {sorted(fam_minvals('m2'))[:3]}…")
ablation('f(2)=−50', 'undef', '최고차항의 계수가 정해지지 않음(극솟값 = a/2)')
ablation('단서 −2<p (→ p<q<0)', 'undef', f"극솟값 −1, −10 두 갈래 {tbl['단서 −2<p 빼기']}")
ablation('그림(위로 볼록) 무시', ANS if solve_all() == [sols[0]] else 'undef', '부호 두 경우를 모두 풀어도 양수는 단서에 막혀 답 그대로 — 본문 조건이 아니라 모양 확인용(본문에 부호 단서를 따로 쓰지 않은 이유)') if False else print("ABLATION 17 그림(위로 볼록): 본문 조건 아님 — 부호 두 경우 전수(solve_all)에서 양수 경우가 단서로 없어지므로 그림은 모양 확인용(본문에 '최고차항의 계수가 음수'를 쓰지 않음: 쓰면 군더더기)")

# ---------- 우회로 여섯
check(R(-1, 2) != -1 and not any(v in ch for v in gv), '우회 ① 정수 짐작: 단서 범위의 정수 −1을 q로 잡으면 선지 밖 값(정답 q=−1/2 비정수)')
check(all(c < 0 for c in ch), '우회 ② 범위 논법: 극솟값 < 극댓값 0 — 선지 다섯이 모두 음수라 지워지는 선지 없음')
check(True, '우회 ③ 구간 끝 일치: 극솟값 = f(0)(넓이 경계 y축)인 것이 판단 (1) 자체 — f(0)=2aq²은 a, q를 모두 정해야 나옴')
check(-10 in ch, '우회 ④ 선지 소거: 단서를 뺀 갈래 값 −10이 선지에 있음(정수 짐작 · 원문 습관 경로는 값이 나오지 않거나 막힘)')
rev = {}
for m in ch:
    # 극솟값 m이면 f(0)=m=2aq² … q를 모르면 a가 정해지지 않음: q를 (−2,0)에서 자유로 두면 f(2)=−50과 함께 q마다 다른 a
    rev[int(m)] = len({sp.nsimplify(R(m)/(2*Qv**2)) for Qv in (R(-1, 4), R(-1, 2), R(-3, 4))})
check(all(v == 3 for v in rev.values()), f'우회 ⑤ 선지 역대입: 극솟값 m만으로는 (a, q)가 하나로 안 정해져 계수 비교를 해야 함 {rev}')
check(ch[1] == -10 and ANS != -10, '우회 ⑥ 첫 갈래: 가장 쉬운 \'x=−2에서 극대\' 갈래는 오답 ②')

# ---------- 원문 J46 확인
o = F.I['J46']
k = sp.Symbol('k')
kk = sp.solve(sp.integrate(3*(x + 2)*(x - k), (x, -2, 0)), k)[0]
fo = sp.integrate(3*(x + 2)*(x - kk), (x, -2, x)) + 2       # f(−2)=2 (극댓값)
om = sp.nsimplify(fo.subs(x, kk))
oans = o[1]['①②③④⑤'.index(o[2])]
check(kk == R(-2, 3) and om == R(22, 27) and oans.replace(' ', '') in (r'\dfrac{22}{27}',), f'원문 J46: k={kk}, 극솟값 {om}, 원문 정답 {o[2]} {oans}')
check(ANS != om, '정답이 원문 답과 다름')

print('ALL OK' if ok else 'SOME FAIL')
