# -*- coding: utf-8 -*-
# 17번 후보 A17 2판 (I36 학교식) 검증 · author='claude'
# 정답 · 유일성(연립 rank 4 + 수치 구성) · 선지 · 오답 경로 · 조건별 후보표 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 I36 확인
import os, sys, math
import numpy as np
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
x, p, q, r, b = sp.symbols('x p q r b', real=True)
R = sp.Rational
V = [p, q, r, b]
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 필드
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['db_ref'] == 'I36 후보_순위 2' and IT['key'] == 'I36' and IT['bunseok'] is False, "cand A17 · db_ref 'I36 후보_순위 2'")
body = IT['body']
check('넓이' not in body and '둘러싸인' not in body, "본문에 '넓이' · '둘러싸인' 없음")
check('오직' not in body and r'\sum' not in body and '의 합' not in body and body.count('?') == 1, "'오직' · 합 · Σ 없음, 묻는 값 하나")
check(r'f(x+1)=f(x)+b' in body, '반복 꼴 f(x+1)=f(x)+b 유지(15번은 세로 배율 꼴)')
check('미분가능한' in body and r'x\ge0' in body and 'x&lt;1' in body, '본문: 미분가능 · x<1 식 · x≥0 관계식')
check('core' not in IT, '학교식: core/축 없음')
head = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read().split('ITEMS')[0]
check('=' not in head.replace("author='claude'", '').replace("db_ref 'I36", ''), '머리 주석에 풀이(식) 없음')

G = 6*x**3 + p*x**2 + q*x + r          # x<1
dG = sp.diff(G, x)
I01 = sp.integrate(G, (x, 0, 1))
Im = sp.integrate(G, (x, -1, 1))


def integ(lo, hi, mode='ok', GG=G):
    """mode 'ok': x<1은 g, [n, n+1)(n≥1)은 g(x−n)+nb.  'all': 모든 정수 n에서 [n,n+1)을 g(x−n)+nb(원문 습관)."""
    lo, hi = sp.nsimplify(lo), sp.nsimplify(hi)
    tot, n = 0, math.floor(lo)
    while n < hi:
        L, H = max(lo, n), min(hi, n + 1)
        if H > L:
            g = GG if (mode == 'ok' and n < 1) else GG.subs(x, x - n) + n*b
            tot += sp.integrate(g, (x, L, H))
        n += 1
    return sp.expand(tot)


CONT = sp.Eq(G.subs(x, 1), G.subs(x, 0) + b)                 # f(1−)=f(1)=f(0)+b
DIFF = sp.Eq(dG.subs(x, 1), dG.subs(x, 0))                   # f'(1−)=g'(1), f'(1+)=g'(0)
C1 = sp.Eq(integ(-1, 2), 3)                                  # F(2)=F(−1)+3
C2 = sp.Eq(integ(R(1, 2), R(3, 2)), 0)                       # F(3/2)=F(1/2)
ASK = integ(2, 3)
EQS = [CONT, DIFF, C1, C2]
S = sp.solve(EQS, V, dict=True)
check(len(S) == 1, f'연립 해 하나: {S}')
s = S[0]
check(sp.Matrix([[sp.diff(e.lhs - e.rhs, v) for v in V] for e in EQS]).rank() == 4, '선형 연립 계수 행렬 rank 4(유일)')
check((s[p], s[q], s[r], s[b]) == (-9, -3, 6, -6), 'p=−9, q=−3, r=6, b=−6')
ANS = ASK.subs(s)
check(ANS == -9, f'∫_2^3 f = {ANS}')
check(sp.expand(integ(R(1, 2), R(3, 2)) - (I01 + b/2)) == 0, 'sol 대조: ∫_{1/2}^{3/2} f = ∫_0^1 g + b/2 (두 반 칸이 합쳐 한 칸)')
check(sp.expand(integ(-1, 2) - (Im + I01 + b)) == 0 and sp.expand(Im.subs(p, -9) - (2*r - 6)) == 0, 'sol 대조: ∫_{-1}^2 f = ∫_{-1}^1 g + ∫_0^1 g + b, ∫_{-1}^1 g = 2r−6')
check(sp.expand(ASK - (I01 + 2*b)) == 0 and I01.subs(s) == 3, 'sol 대조: ∫_2^3 f = ∫_0^1 g + 2b, ∫_0^1 g = 3')
check(sp.expand(G.subs(s) - (6*x**3 - 9*x**2 - 3*x + 6)) == 0, 'g = 6x³−9x²−3x+6')

# 수치 구성: 실제 함수로 연속 · 미분가능 · F 등식 · 답 확인
Gn = sp.lambdify(x, G.subs(s)); dGn = sp.lambdify(x, dG.subs(s)); bn = float(s[b])


def fnum(t):
    if t < 1:
        return Gn(t)
    n = math.floor(t)
    return Gn(t - n) + n*bn


for t0 in (1, 2, 3, 4):
    hh = 1e-6
    check(abs(fnum(t0 - 1e-9) - fnum(t0)) < 1e-6, f'수치: x={t0}에서 연속')
    lft = (fnum(t0) - fnum(t0 - hh))/hh; rgt = (fnum(t0 + hh) - fnum(t0))/hh
    check(abs(lft - rgt) < 1e-3, f'수치: x={t0}에서 미분가능(좌 {lft:.4f}, 우 {rgt:.4f})')
for t0 in (0.3, 1.7, 2.4, 5.5):
    check(abs(fnum(t0 + 1) - fnum(t0) - bn) < 1e-9, f'수치: f({t0}+1)=f({t0})+b')


def quad(lo, hi, N=200000):
    xs = np.linspace(lo, hi, N + 1); ys = np.array([fnum(t) for t in xs])
    return float(np.trapezoid(ys, xs)) if hasattr(np, 'trapezoid') else float(np.trapz(ys, xs))


check(abs(quad(-1, 2) - 3) < 1e-6 and abs(quad(0.5, 1.5)) < 1e-6, '수치: F(2)−F(−1)=3, F(3/2)=F(1/2)')
check(abs(quad(2, 3) - float(ANS)) < 1e-6, f'수치: ∫_2^3 f ≈ {quad(2, 3):.6f}')

# ---------- 선지
ch = [sp.Integer(int(t)) for t in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(set(ch)) == 5 and dd == {3}, f'선지 {ch} 오름차순 공차 3')
check(IT['ans'] == 1 and ch[IT['ans'] - 1] == ANS and sum(1 for t in ch if t == ANS) == 1, '정답 ① 하나')


# ---------- 오답 경로
def sv(eqs, ask=ASK):
    t = sp.solve(eqs, V, dict=True)
    return (sp.simplify(ask.subs(t[0])), t[0]) if len(t) == 1 else (None, None)


w_habit, sh = sv([CONT, DIFF, sp.Eq(integ(-1, 2, 'all'), 3), C2])
check(w_habit == -3 and sh[b] == -2 and I01.subs(sh) == 1, f'③ 원문 습관(모든 실수에서 이동): ∫_0^1 g=1, b=−2 → {w_habit}')
w_cut1, sc = sv([CONT, DIFF, C1, sp.Eq(I01 + b, 0)])
check(w_cut1 == -3 and sc[b] == -3, f'③ 끊는 구간을 한 칸 이동으로(∫_0^1 g + b = 0): b=−3 → {w_cut1}')
w_one = (I01 + b).subs(s)
w_none = I01.subs(s)
w_win1 = 0 + s[b]                      # 창 [1/2,3/2] → [2,3]을 한 칸으로: 0 + b
w_win0 = sp.Integer(0)                 # 길이 1 구간 적분이 모두 같다고 봄
check(w_one == -3 and w_none == 3 and w_win1 == -6 and w_win0 == 0, f'③ [2,3] 한 칸 {w_one} · ⑤ 이동 누락 {w_none} · ② 창 한 칸(=b) {w_win1} · ④ 창 그대로 {w_win0}')
WR = {w_habit, w_cut1, w_one, w_none, w_win1, w_win0}
check(len(WR) == 4 and sorted(int(t) for t in IT['wrongs']) == sorted(int(t) for t in WR) and all(t in ch for t in WR) and ANS not in WR,
      f"wrongs {IT['wrongs']} = 경로 값, 모두 선지, 정답과 다름")
# 정답으로 흘러드는 오류 경로가 없는지(대표 오류 넷)
for nm, eqs in (('미분에 b를 더함', [CONT, sp.Eq(dG.subs(x, 1), dG.subs(x, 0) + b), C1, C2]),
                ('연속 방향 반대', [sp.Eq(b, G.subs(x, 0) - G.subs(x, 1)), DIFF, C1, C2]),
                ('[1,2] 이동 누락', [CONT, DIFF, sp.Eq(Im + I01, 3), C2]),
                ('끊는 구간을 g 그대로', [CONT, DIFF, C1, sp.Eq(sp.integrate(G, (x, R(1, 2), R(3, 2))), 0)])):
    v, _ = sv(eqs)
    check(v != ANS, f'오류 경로 [{nm}] → {v} (정답 아님)')

# ---------- 조건별 후보표 (조건마다 따로)
print('[17] 조건별 후보표:')
for name, eqs in (('미분가능만', [CONT, DIFF]), ('F(3/2)=F(1/2)만', [C2]), ('F(2)=F(−1)+3만', [C1])):
    print(f'      {name}: {sp.solve(eqs, V, dict=True)}')
check(sp.solve([CONT, DIFF], [p, b], dict=True) == [{p: -9, b: q - 3}], '미분가능만: p=−9, b=q−3 (q, r 자유)')


# ---------- 조건 빼 보기
def ablation(name, eqs):
    global ok
    sol = sp.solve(eqs, V, dict=True)
    vals = {sp.simplify(ASK.subs(t)) for t in sol}
    if not sol:
        msg = '필요(해 없음)'
    elif any(v.free_symbols for v in vals):
        msg = f'필요(정해지지 않음: {list(vals)[0]})'
    elif vals == {ANS}:
        msg = '군더더기(답 그대로)'; ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {vals})'
    print(f'ABLATION 17 {name}: {msg}')


ablation('미분가능 → 연속(미분계수 식 삭제)', [CONT, C1, C2])
ablation('연속 식 삭제(미분계수 식만)', [DIFF, C1, C2])
ablation('F(2)=F(−1)+3 삭제', [CONT, DIFF, C2])
ablation('F(3/2)=F(1/2) 삭제', [CONT, DIFF, C1])
idt = sp.Poly(sp.expand(G.subs(x, x + 1) - G - b), x)
check(idt.degree() == 2 and idt.LC() == 18, "'x≥0인' → '모든 실수': g(x+1)−g(x)−b가 이차(18x²)라 항등식 불가")
print("ABLATION 17 'x≥0인' → '모든 실수': 필요(그런 f 없음; 습관 풀이로 밀면 −3)")
G2 = 4*x**3 + p*x**2 + q*x + r
I2 = sp.integrate(G2, (x, 0, 1))
S2 = sp.solve([sp.Eq(G2.subs(x, 1), G2.subs(x, 0) + b), sp.Eq(sp.diff(G2, x).subs(x, 1), sp.diff(G2, x).subs(x, 0)),
               sp.Eq(sp.integrate(G2, (x, -1, 1)) + I2 + b, 3), sp.Eq(I2 + b/2, 0)], V, dict=True)[0]
check((I2 + 2*b).subs(S2) != ANS, f'최고차항의 계수 6 → 4이면 답이 바뀜({(I2 + 2*b).subs(S2)}, 수치가 일함)')

# ---------- 우회로 여섯
bb = [sp.solve(sp.Eq(R(3, 2)*b, t), b)[0] for t in ch]       # 끊는 구간 조건만: ∫_2^3 f = 3b/2
check(sp.simplify((ASK - R(3, 2)*b).subs(sp.solve(C2, r, dict=True)[0])) == 0 and all(t.is_integer for t in bb),
      f'우회 ① 정수 짐작: 끊는 구간 조건만으로 3b/2까지 가도 선지 다섯 모두 b가 정수({bb}) — 짐작으로 줄지 않음')
check(len([t for t in ch if t < 0]) == 3 and 0 in ch and len([t for t in ch if t > 0]) == 1 and ANS != ch[2], '우회 ② 범위 논법: 부호 · 크기로 정답만 남길 수 없음(음수 셋 · 0 · 양수 하나)')
check(3 not in (-1, 2, R(1, 2), R(3, 2)), '우회 ③ 구간 끝 일치: F(3)은 조건에 없음')
check(len(WR) == 4 and WR == set(ch) - {ANS}, '우회 ④ 선지 소거: 오답 네 값이 모두 실제 경로 값')
cnt = 0
for t in ch:
    t0 = sp.solve([CONT, DIFF, C2, sp.Eq(ASK, t)], V, dict=True)
    cnt += int(len(t0) == 1 and sp.simplify((integ(-1, 2) - 3).subs(t0[0])) == 0)
check(cnt == 1, '우회 ⑤ 선지 역대입: 선지마다 계수를 모두 세워 F(2)=F(−1)+3을 확인해야 하고(정공과 같은 일) 맞는 선지는 하나')
check(w_habit != ANS and w_habit in ch, '우회 ⑥ 첫 갈래(원문 습관: 모든 실수에서 이동) = −3 → 오답 ③')

# ---------- 원문 I36 확인
o = F.I['I36']
a_ = sp.Symbol('a')
fo = a_*x**2 - 1
so = sp.solve([sp.Eq(fo.subs(x, 1), fo.subs(x, 0) + b), sp.Eq(sp.integrate(fo, (x, 0, 1)) + 2*b, R(11, 3))], [a_, b], dict=True)[0]
oans = o[1]['①②③④⑤'.index(o[2])] if o[1] else o[2]
check(so[a_] + so[b] == 4 and str(oans) == '4', f'원문 I36: a=b=2, a+b=4 = 원문 답 {oans}')

print('ALL OK' if ok else 'SOME FAIL')
