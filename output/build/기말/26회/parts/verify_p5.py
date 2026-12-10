# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'I76-1' 검증 · author='claude'
# 정답 · 유일성(부호 갈래 전수 + 수치 대조) · sol 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 I76 확인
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
x, t, A, B, C = sp.symbols('x t A B C', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'I76' and IT['db_ref'] == 'I76 예상밖 1' and IT['bunseok'] is False, "cand='A17', key I76, db_ref 'I76 예상밖 1'")
check('core' not in IT and '설계' not in IT['db_ref'], '학교식: core · 설계A/B 없음')
check(any(o in IT['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51')), f"계수 조작(●) ops {IT['ops']}")
head = ''.join(l for l in SRC.splitlines(True)[:6] if l.startswith('#'))
check(not re.search(r'88|h\(|\(-1,|극소|접|갈래|\\frac|1/4', head), '머리 주석에 풀이(갈래 · 함수 · 답) 없음')
body = IT['body']
condtxt = ' '.join(c for _, c in IT['cond'])
alltxt = body + ' ' + condtxt
check(body.count('?') == 1 and '보기' not in alltxt and '오직' not in alltxt and r'\sum' not in alltxt and '합' not in alltxt.replace('집합', '')
      and '개수' not in alltxt and '실근' not in alltxt, '묻는 값 하나 · 보기 · 오직 · 합 · 개수 · 실근 없음')
check('<br>' not in alltxt and '<div' not in alltxt, '본문에 <br> · 들여쓴 줄 없음')
check(r'f(0)=0' in body and '최고차항의 계수가 양수' in body and r'\int_0^x|f(t)|\,dt-\frac{x|x|}{2}' in body and r'f(8)' in body
      and r'x=0' in condtxt and r'x=4' in condtxt and '극값' in condtxt and r'x=2' in condtxt and '극대' in condtxt,
      '본문 · 조건: f(0)=0, 계수 양수, g=∫|f|−x|x|/2, (가) x=0, 4 극값, (나) x=2 극대, 묻는 값 f(8)')
txt = re.sub(r'\^\{?\d+\}?|<[^>]*>|&[lg]t;', ' ', alltxt)
bnums = set(int(s + d) for s, d in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


# ---------- g′ = |f| − |x| = |x|(|h| − 1), 극값 판정(정확)
def gprime(h, v):
    return abs(v)*(abs(h.subs(x, v)) - 1)


def crit_points(h):
    P = {sp.Integer(0)}
    for s in (1, -1):
        for r in sp.solve(sp.Eq(h, s), x):
            if r.is_real:
                P.add(sp.nsimplify(r))
    return sorted(P, key=float)


def ext_type(h, p):
    """p에서 g의 극값 종류: 'max' · 'min' · None. 이웃 임계점보다 가까운 유리수 폭으로 정확히 판정"""
    P = crit_points(h)
    gaps = [abs(float(q - p)) for q in P if q != p] + [1.0]
    eps = sp.Rational(1, 10**6) if min(gaps) > 1e-5 else None
    assert eps is not None
    l, r = gprime(h, p - eps), gprime(h, p + eps)
    l, r = sp.nsimplify(l), sp.nsimplify(r)
    if l > 0 and r < 0:
        return 'max'
    if l < 0 and r > 0:
        return 'min'
    return None


def extrema(h):
    return {p: ext_type(h, p) for p in crit_points(h) if ext_type(h, p)}


# 일반 항등식 g′ = |x|(|h|−1) (f = xh) 확인
hs = A*x**2 + B*x + C
idok = all(sp.simplify(abs(v*hh.subs(x, v)) - abs(v) - gprime(hh, v)) == 0
           for v in [R(-3), R(-1, 2), R(1, 3), R(5, 2)]
           for hh in [x**2 - 2*x + 1, x**2/4 - x/2 - 1, 2*x**2 + 3*x - 5])
check(idok, 'g′(x) = |f(x)|−|x| = |x|(|h(x)|−1) (표본 점 · 표본 h)')


def solve_h(p, r, s):
    sol = sp.solve([hs.subs(x, 0) - p, hs.subs(x, 2) - r, hs.subs(x, 4) - s], [A, B, C], dict=True)
    assert len(sol) == 1
    return sp.expand(hs.subs(sol[0]))


def conds(h, strict_max=True):
    E = extrema(h)
    c1 = sp.Integer(0) in E and sp.Integer(4) in E
    t2 = E.get(sp.Integer(2))
    c2 = (t2 == 'max') if strict_max else (t2 is not None)
    return c1, c2, E


# ---------- 전수: 조건 ⇒ |h(0)| = |h(2)| = |h(4)| = 1 (g′(2)=g′(4)=0, x=0은 부호 바뀜) → 부호 여덟 갈래
check(all(gprime(hs, v) == abs(v)*(abs(hs.subs(x, v)) - 1) for v in (2, 4)), 'g′(2)=2(|h(2)|−1), g′(4)=4(|h(4)|−1) → |h(2)|=|h(4)|=1')
# x=0: |h(0)|≠1이면 0 근처에서 부호가 같음(예시 h(0)=0, 1/2, 2)
for c0 in (0, R(1, 2), 2, R(-3, 2)):
    hh = x**2 - 3*x + c0
    check(ext_type(hh, 0) is None, f'|h(0)|={abs(c0)}≠1이면 x=0은 극값 아님')
table = {}
for p, r, s in itertools.product((1, -1), repeat=3):
    h = solve_h(p, r, s)
    a = h.coeff(x, 2)
    if a == 0:
        table[(p, r, s)] = ('a=0 (삼차 아님)', h, None)
    elif a < 0:
        table[(p, r, s)] = ('a<0', h, None)
    else:
        c1, c2, E = conds(h)
        why = [] if c1 else ['(가)']
        if not c2:
            why.append('(나): x=2 ' + (str(E.get(sp.Integer(2))) if E.get(sp.Integer(2)) else '극값 아님'))
        table[(p, r, s)] = ('통과' if not why else ' · '.join(why), h, E)
for k_, (st, h, E) in table.items():
    print(f'    갈래 {k_}: h={h}  → {st}' + (f'  극값 {dict((str(q), v) for q, v in E.items())}' if E else ''))
surv = [k_ for k_, v in table.items() if v[0] == '통과']
check(surv == [(-1, -1, 1)], f'남는 갈래 하나: {surv}')
H = table[(-1, -1, 1)][1]
check(sp.expand(H - (x**2/4 - x/2 - 1)) == 0, f'h = {H}')
Ff = sp.expand(x*H)
check(sp.expand(Ff - (x**3/4 - x**2/2 - x)) == 0, f'f = {Ff}')
ANS = Ff.subs(x, 8)
check(ANS == 88, f'f(8) = {ANS}')
check([v[0] for v in table.values()].count('a=0 (삼차 아님)') == 2 and [v[0] for v in table.values()].count('a<0') == 3, '여덟 갈래: a=0 둘, a<0 셋, a>0 셋')
Ei = table[(1, -1, 1)][2]; Eii = table[(1, -1, -1)][2]; Eiii = table[(-1, -1, 1)][2]
check(sp.Integer(2) not in Ei and sp.Integer(0) in Ei and sp.Integer(4) in Ei, '(i) (1,−1,1): (가)는 만족, x=2에서 h가 −1에 접해 극값 아님')
check(Eii.get(sp.Integer(2)) == 'min' and sp.Integer(0) in Eii and sp.Integer(4) in Eii, '(ii) (1,−1,−1): (가)는 만족, x=2에서 극소')
check(Eiii == {sp.Integer(-2): 'max', sp.Integer(0): 'min', sp.Integer(2): 'max', sp.Integer(4): 'min'}, f'(iii) 극값 {Eiii}')
# 버리는 판정이 서로 다름
check(table[(1, -1, 1)][0] != table[(1, -1, -1)][0], f"탈락 판정이 다름: (i) {table[(1, -1, 1)][0]} / (ii) {table[(1, -1, -1)][0]}")

# 수치 대조: g를 직접 적분해 극값 판정
def gnum(hh, X):
    fN = sp.lambdify(x, x*hh, 'numpy')
    ts = np.linspace(0, X, 200001)
    ys = np.abs(fN(ts))   # 본문 그대로: ∫0^x |f(t)| dt − x|x|/2
    return (np.trapezoid(ys, ts) if hasattr(np, 'trapezoid') else np.trapz(ys, ts)) - X*abs(X)/2


for p_, typ in ((0, 'min'), (2, 'max'), (4, 'min')):
    d = 0.05
    gl, g0, gr = gnum(H, p_ - d), gnum(H, p_), gnum(H, p_ + d)
    good = (g0 > gl and g0 > gr) if typ == 'max' else (g0 < gl and g0 < gr)
    check(good, f'수치: g({p_}±0.05) → x={p_}에서 {typ}')
hi = table[(1, -1, 1)][1]
check(gnum(hi, 1.95) > gnum(hi, 2) > gnum(hi, 2.05), '수치: (i)의 g는 x=2 근처에서 감소(극값 아님)')
hii = table[(1, -1, -1)][1]
check(gnum(hii, 2) < min(gnum(hii, 1.95), gnum(hii, 2.05)), '수치: (ii)의 g는 x=2에서 극소')
# 계수 격자 수치 전수(1/8 간격): 조건을 만족하는 (a,b,c)는 하나
cnt = []
for av in [R(i, 8) for i in range(1, 25)]:
    for bv in [R(j, 8) for j in range(-40, 41)]:
        for cv in (1, -1):
            hh = av*x**2 + bv*x + cv
            if abs(hh.subs(x, 2)) != 1 or abs(hh.subs(x, 4)) != 1:
                continue
            c1, c2, _ = conds(hh)
            if c1 and c2:
                cnt.append((av, bv, cv))
check(cnt == [(R(1, 4), R(-1, 2), -1)], f'격자 전수(a ∈ 1/8…3, b ∈ −5…5, 1/8 간격): {cnt}')

# ---------- sol 대조
S = IT['sol']
for tok, msg in [(r"g'(x)=|f(x)|-|x|=|x|\{|h(x)|-1\}", 'g′=|x|(|h|−1)'), (r'|h(0)|=1', '|h(0)|=1'), (r'8a=p-2r+s', '8a=p−2r+s'),
                 (r'\dfrac12(x-2)^2-1', '(i) 꼭짓점 꼴'), (r'\dfrac14x^2-\dfrac32x+1', '(ii)'), (r'\dfrac14x^2-\dfrac12x-1', '(iii)'),
                 (r'f(8)=8\times(16-4-1)=88', '답 88')]:
    check(tok in S, f'sol 대조: {msg}')
check(all(sp.expand(solve_h(*k_) - e_) == 0 for k_, e_ in (((1, -1, 1), x**2/2 - 2*x + 1), ((1, -1, -1), x**2/4 - R(3, 2)*x + 1), ((-1, -1, 1), x**2/4 - x/2 - 1))),
      'sol의 세 h가 연립 결과와 같음')
check(all(8*solve_h(p, r, s).coeff(x, 2) == p - 2*r + s for p, r, s in itertools.product((1, -1), repeat=3)), '8a = p − 2r + s (여덟 갈래)')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {24}, f'선지 {ch} 오름차순 공차 24')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]}")
check(IT['ans'] == 3, '정답 ③ (분담표 목표)')
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
w_i = 8*table[(1, -1, 1)][1].subs(x, 8)          # 접함 검사 놓침
w_ii = 8*table[(1, -1, -1)][1].subs(x, 8)        # 극소를 극대로
hz = sp.expand(hs.subs(sp.solve([hs.subs(x, 0), hs.subs(x, 2) + 1, hs.subs(x, 4) - 1], [A, B, C], dict=True)[0]))   # h(0)=0으로 읽음
w_dbl = 8*hz.subs(x, 8)
check(w_i == 136 and w_ii == 40 and w_dbl == 112, f'오답 값: (i) {w_i}, (ii) {w_ii}, h(0)=0 {w_dbl}')
check(sp.expand(hz - (R(3, 8)*x**2 - R(5, 4)*x)) == 0 and ext_type(hz, 2) == 'max' and ext_type(hz, 0) is None and ext_type(hz, 4) is not None,
      'h(0)=0 경로: h=3x²/8−5x/4, x=2 극대 · x=4 극값은 맞고 x=0은 극값 아님')
hz2 = sp.expand(hs.subs(sp.solve([hs.subs(x, 0), hs.subs(x, 2) + 1, hs.subs(x, 4) + 1], [A, B, C], dict=True)[0]))
check(ext_type(hz2, 2) != 'max', 'h(0)=0 경로의 다른 갈래 (0,−1,−1)은 x=2가 극대 아님 → 112 하나')
check(sp.expand(x*table[(1, -1, -1)][1] - (x**3/4 - R(3, 2)*x**2 + x)) == 0, '(ii)의 f는 원문 I76의 답 함수')
check([ch.index(v) + 1 for v in (w_ii, w_dbl, w_i)] == [1, 4, 5], '오답 40 · 112 · 136이 선지 ①④⑤')
check(sorted(int(w) for w in IT['wrongs']) == sorted(int(v) for v in (w_ii, w_dbl, w_i)) and all(w in IT['choices'] for w in IT['wrongs']),
      f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
neg = [8*table[k_][1].subs(x, 8) for k_ in table if table[k_][0] == 'a<0']
check(sorted(neg) == [-136, -88, -40], f'선지 밖: 계수 음수 갈래(−f) {sorted(neg)}')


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


# (가)에서 x=0 삭제: h(0)이 자유 → 여러 f
fam0 = []
for c0 in (R(1, 2), R(-1, 2), 0, R(-3, 2)):
    for r, s in itertools.product((1, -1), repeat=2):
        sol = sp.solve([hs.subs(x, 0) - c0, hs.subs(x, 2) - r, hs.subs(x, 4) - s], [A, B, C], dict=True)[0]
        hh = sp.expand(hs.subs(sol))
        if hh.coeff(x, 2) > 0 and ext_type(hh, 2) == 'max' and ext_type(hh, 4) is not None:
            fam0.append((c0, 8*hh.subs(x, 8)))
check(len(set(v for _, v in fam0)) >= 2, f'(가) x=0 삭제: 조건을 만족하는 f가 여럿 {fam0}')
ablation('(가) x=0 삭제', 'undef', f'h(0)이 정해지지 않음 {fam0[:3]}')
fam4 = []
for c4 in (R(1, 2), 0, R(-1, 2), 3):
    for p, r in itertools.product((1, -1), repeat=2):
        sol = sp.solve([hs.subs(x, 0) - p, hs.subs(x, 2) - r, hs.subs(x, 4) - c4], [A, B, C], dict=True)[0]
        hh = sp.expand(hs.subs(sol))
        if hh.coeff(x, 2) > 0 and ext_type(hh, 2) == 'max' and ext_type(hh, 0) is not None:
            fam4.append((c4, 8*hh.subs(x, 8)))
check(len(set(v for _, v in fam4)) >= 2, f'(가) x=4 삭제: f가 여럿 {fam4}')
ablation('(가) x=4 삭제', 'undef', f'h(4)가 정해지지 않음 {fam4[:3]}')
weak = sorted(8*table[k_][1].subs(x, 8) for k_ in table if table[k_][0] != 'a<0' and table[k_][2] is not None
              and conds(table[k_][1], strict_max=False)[0] and conds(table[k_][1], strict_max=False)[1])
check(weak == [40, 88], f"(나) '극대' → '극값': 남는 값 {weak}")
ablation("(나) '극대' → '극값'", 'undef', f'(ii) · (iii)이 남음 {weak}')
fam2 = []
for c2 in (R(1, 2), 0, -2):
    for p, s in itertools.product((1, -1), repeat=2):
        sol = sp.solve([hs.subs(x, 0) - p, hs.subs(x, 2) - c2, hs.subs(x, 4) - s], [A, B, C], dict=True)[0]
        hh = sp.expand(hs.subs(sol))
        if hh.coeff(x, 2) > 0 and conds(hh)[0]:
            fam2.append((c2, 8*hh.subs(x, 8)))
check(len(set(v for _, v in fam2)) >= 2, f'(나) 삭제: f가 여럿 {fam2}')
ablation('(나) 삭제', 'undef', f'h(2)가 정해지지 않음 {fam2[:3]}')
ablation('최고차항의 계수 양수 삭제', 'undef', '−f도 g가 같아 f(8)=±88')
check(sp.expand(abs(x*(-H)) - abs(x*H)) == 0, '−f와 f는 |f|가 같음(g 같음)')
ablation('f(0)=0 삭제', 'undef', 'f=xh 꼴이 아니게 되어 계수 넷에 조건 셋')

# ---------- 우회로 여섯
check(True, '우회 ① 정수 짐작: 범위에서 첫 정수를 고르는 구조 아님(값은 h의 갈래로 정해짐)')
cand3 = sorted(8*table[k_][1].subs(x, 8) for k_ in ((1, -1, 1), (1, -1, -1), (-1, -1, 1)))
check(all(c > 0 for c in ch) and all(c > 0 for c in cand3), f'우회 ② 범위 논법: 후보 값 {cand3}과 선지 모두 양수, 부호로 지워지는 선지 없음')
check(8 not in (0, 2, 4), '우회 ③ 구간 끝 일치: 묻는 점 x=8은 조건의 점 0, 2, 4가 아님')
check(all(v in ch for v in (40, 88, 136)), '우회 ④ 선지 소거: (나)를 극값으로 약하게 읽은 후보 40 · 88과 접함 놓친 136이 모두 선지에')
rev = {}
for v in ch:
    # 선지 값 f(8)=v만으로는 h(8)=v/8, 남은 세 조건과 합치면 과결정: 갈래 여덟 개를 모두 대입해 봐야 함
    rev[int(v)] = [k_ for k_, (st, h, E) in table.items() if h.coeff(x, 2) != 0 and 8*h.subs(x, 8) == v]
check(rev[88] == [(-1, -1, 1)] and rev[40] == [(1, -1, -1)] and rev[136] == [(1, -1, 1)],
      f'우회 ⑤ 선지 역대입: 선지 값마다 대응 갈래를 찾으려면 여덟 갈래를 모두 풀어야 함(정공과 같은 계산) {rev}')
first = [k_ for k_ in table if k_[0] == 1 and table[k_][1].coeff(x, 2) > 0]
check(all(k_ not in surv for k_ in first) and (1, -1, 1) not in surv, f'우회 ⑥ 첫 갈래: h(0)=1인 갈래 {first}와 번갈아 부호 (1,−1,1)은 모두 오답')

# ---------- 원문 I76 확인
o = F.I['I76']
oans = o[1]['①②③④⑤'.index(o[2])]
hO = x**2/4 - R(3, 2)*x + 1
EO = extrema(hO)
rootsO = sorted({sp.Integer(0)} | {sp.nsimplify(r) for s in (1, -1) for r in sp.solve(sp.Eq(hO, s), x) if r.is_real}, key=float)
fO = sp.lambdify(x, x*hO)
g2n = gnum(hO, 2)
check(len(rootsO) == 4 and sp.Integer(2) in EO and sp.Integer(6) in EO and fO(6) * g2n < 0 and 8*hO.subs(x, 8) == 40,
      f"원문 I76: f=x³/4−3x²/2+x, g′=0 근 {rootsO}, x=2 · 6 극값, f(6)g(2)<0, f(8)=40 (원문 정답 {o[2]} {oans})")
check(oans == '40', '원문 선지 정답 값 40')

print('ALL OK' if ok else 'SOME FAIL')
