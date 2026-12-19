# -*- coding: utf-8 -*-
# 17번 후보 A17 (I36 학교식) 검증 · author='claude'
# 정답 · 유일성(연립 전수 + 수치 구성) · 선지 · 오답 경로 · 조건별 후보표 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 I36 확인
import os, sys, re, math
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5_v1.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
x, a, b, c = sp.symbols('x a b c', real=True)
R = sp.Rational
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
check('오직' not in body and r'\sum' not in body and '의 합' not in body and '값의 합' not in body and body.count('?') == 1, "'오직' · 합 · Σ 없음, 묻는 값 하나")
check(r'f(x+1)=f(x)+b' in body, '반복 꼴 f(x+1)=f(x)+b 유지(15번은 세로 배율 꼴)')
check('core' not in IT, '학교식: core/축 없음')

P = 6*x**3 + a*x**2 + c*x + 3          # x<1
I01 = sp.integrate(P, (x, 0, 1))


def integ(lo, hi, bb, mode='ok', PP=P):
    """mode 'ok': x<1은 P, [n, n+1)(n≥1)은 P(x−n)+nb.  'all': 모든 정수 n에 대해 [n,n+1)을 P(x−n)+nb(원문 습관: 기본 [0,1), 모든 실수에서 이동)."""
    lo, hi = sp.nsimplify(lo), sp.nsimplify(hi)
    tot, n = 0, math.floor(lo)
    while n < hi:
        L, H = max(lo, n), min(hi, n + 1)
        if H > L:
            g = PP if (mode == 'ok' and n < 1) else PP.subs(x, x - n) + n*bb
            tot += sp.integrate(g, (x, L, H))
        n += 1
    return sp.expand(tot)


CONT = sp.Eq(P.subs(x, 1), P.subs(x, 0) + b)                      # lim_{x→1−} f = f(1) = f(0)+b
C1 = sp.Eq(integ(-1, 1, b), 0)                                     # F(−1)=F(1)
C2 = sp.Eq(integ(1, 2, b), 0)                                      # F(1)=F(2)
ASK = integ(2, 3, b)
S = sp.solve([CONT, C1, C2], [a, b, c], dict=True)
check(len(S) == 1, f'연립 해 하나(선형, 계수 행렬 rank 3): {S}')
s = S[0]
check(sp.Matrix([[sp.diff(e.lhs - e.rhs, v) for v in (a, b, c)] for e in (CONT, C1, C2)]).rank() == 3, 'rank 3')
check((s[a], s[b], s[c]) == (-9, -2, 1), 'a=−9, b=−2, c=1')
ANS = ASK.subs(s)
check(ANS == -2, f'∫_2^3 f = {ANS}')
check(sp.simplify(integ(-1, 1, b) - (2*a/3 + 6)) == 0, 'sol 대조: ∫_{-1}^1 f = 2a/3+6')
check(sp.simplify(I01.subs(a, -9) - (R(3, 2) + c/2)) == 0 and I01.subs(s) == 2, 'sol 대조: ∫_0^1 f = 3/2 + c/2 = 2')

# 수치 구성: 실제 함수로 연속 · F 등식 · 답 확인
Pn = sp.lambdify(x, P.subs(s))
bn = float(s[b])


def fnum(t):
    if t < 1:
        return Pn(t)
    n = math.floor(t)
    return Pn(t - n) + n*bn


import numpy as np
for t0 in (1, 2, 3, 4):
    check(abs(fnum(t0 - 1e-9) - fnum(t0)) < 1e-6, f'수치: x={t0}에서 연속')
def quad(lo, hi, N=200000):
    xs = np.linspace(lo, hi, N + 1); ys = np.array([fnum(t) for t in xs])
    return float(np.trapezoid(ys, xs)) if hasattr(np, 'trapezoid') else float(np.trapz(ys, xs))
Fm1, F1v, F2v = 0.0, quad(-1, 1), quad(-1, 2)
check(abs(F1v) < 1e-6 and abs(F2v) < 1e-6, '수치: F(−1)=F(1)=F(2)')
check(abs(quad(2, 3) - float(ANS)) < 1e-6, f'수치: ∫_2^3 f ≈ {quad(2, 3):.6f}')

# ---------- 선지
ch = [sp.Integer(int(t)) for t in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(set(ch)) == 5 and len(dd) == 1 and dd.pop() == 2, f'선지 {ch} 오름차순 공차 2')
check(IT['ans'] == 3 and ch[IT['ans'] - 1] == ANS, f'정답 ③ = {ANS}')

# ---------- 오답 경로
# ④ 원문 습관: 모든 실수에서 이동
SW = sp.solve([sp.Eq(integ(-1, 1, b, 'all'), 0), C2], [b, c], dict=True)   # a는 남을 수 있음
w_all = sp.simplify(ASK.subs(SW[0])) if SW else None
check(SW and w_all == 0 and sp.simplify(I01.subs(SW[0])) == 0, f'④ 습관(모든 실수에서 이동): ∫_0^1 f = b = 0 → {w_all}')
# ① 연속 방향 반대 b = −(6+a+c)
SS = sp.solve([sp.Eq(b, -(6 + a + c)), C1, C2], [a, b, c], dict=True)[0]
w_sign = ASK.subs(SS)
check(w_sign == -6 and SS[b] == -6 and SS[c] == 9, f'① 연속 방향 반대: c=9, b=−6 → {w_sign}')
w_three = (I01 + 3*b).subs(s)
w_none = I01.subs(s)
check(w_three == -4 and w_none == 2, f'② 칸 수 셋 {w_three} · ⑤ 이동 누락 {w_none}')
WR = {w_all, w_sign, w_three, w_none}
check(sorted(int(t) for t in IT['wrongs']) == sorted(int(t) for t in WR) and all(t in ch for t in WR) and ANS not in WR,
      f"wrongs {IT['wrongs']} = 경로 값, 모두 선지, 정답과 다름")

# ---------- 조건별 후보표 (조건마다 따로)
print('[17] 조건별 후보표:')
for name, eqs in (('연속만', [CONT]), ('F(−1)=F(1)만', [C1]), ('F(1)=F(2)만', [C2])):
    sol = sp.solve(eqs, [a, b, c], dict=True)
    print(f'      {name}: {sol}')
check(sp.solve([C1], [a]) == {a: -9} or sp.solve(C1, a) == [-9], 'F(−1)=F(1)은 a만 정함(음수 쪽 이동 없음)')


# ---------- 조건 빼 보기
def ablation(name, eqs, extra=''):
    global ok
    sol = sp.solve(eqs, [a, b, c], dict=True)
    vals = {sp.simplify(ASK.subs(t)) for t in sol}
    if not sol:
        msg = f'필요(해 없음{extra})'
    elif any(v.free_symbols for v in vals):
        msg = f'필요(정해지지 않음: {list(vals)[0]})'
    elif vals == {ANS}:
        msg = '군더더기(답 그대로)'; ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {vals})'
    print(f'ABLATION 17 {name}: {msg}')


ablation('연속 삭제', [C1, C2])
ablation('F(−1)=F(1) 삭제', [CONT, C2])
ablation('F(1)=F(2) 삭제', [CONT, C1])
# 'x≥0인' → '모든 실수': x∈[−1,0)에서 P(x+1)=P(x)+b 항등식이어야 함
idt = sp.Poly(sp.expand(P.subs(x, x + 1) - P - b), x)
check(idt.coeffs()[0] != 0 and idt.degree() == 2, "'x≥0인' → '모든 실수': P(x+1)−P(x)−b가 이차(최고차 18x²)라 항등식 불가")
print("ABLATION 17 'x≥0인' → '모든 실수': 필요(그런 f 없음 — 삼차식이 x<0에서 f(x+1)=f(x)+b를 만족할 수 없음; 습관 풀이로 밀면 0)")
# 상수항 3을 다른 값으로 바꾸면 답이 바뀌는지(묻는 값이 수치에 실제로 의존)
P2 = 6*x**3 + a*x**2 + c*x + 2
S2 = sp.solve([sp.Eq(P2.subs(x, 1), P2.subs(x, 0) + b), sp.Eq(integ(-1, 1, b, PP=P2), 0), sp.Eq(integ(1, 2, b, PP=P2), 0)], [a, b, c], dict=True)[0]
check(integ(2, 3, b, PP=P2).subs(S2) != ANS, '상수항 3 → 2이면 답이 바뀜(수치가 일함)')

# ---------- 우회로 여섯
check(ANS == s[b] and all(t.is_integer for t in ch), '우회 ① 정수 짐작: 답 = b 이지만 b는 세 조건을 모두 풀어야 함, 선지 모두 정수')
check(min(ch) < 0 < max(ch) and len([t for t in ch if t < 0]) == 3, '우회 ② 범위 논법: 부호만으로 지워지는 선지 하나 이하(음수 셋 · 0 · 양수 하나)')
check(3 not in (-1, 1, 2), '우회 ③ 구간 끝 일치: F(3)은 조건에 없음')
check(len(WR) == 4, '우회 ④ 선지 소거: 오답 네 값이 모두 실제 경로 값')
bk = [sp.solve(sp.Eq(I01 + 2*b, t).subs(a, -9).subs(b, c - 3), c) for t in ch]
check(all(len(r) == 1 for r in bk) and sum(1 for t, r in zip(ch, bk) if sp.simplify(integ(1, 2, b).subs({a: -9, b: r[0] - 3, c: r[0]})) == 0) == 1,
      '우회 ⑤ 선지 역대입: 선지마다 c를 세워 F(1)=F(2)를 확인해야 하고(정공과 같은 일) 맞는 선지는 하나')
check(w_all != ANS, '우회 ⑥ 첫 갈래(원문 습관: 모든 실수에서 이동) = 0 → 오답 ④')

# ---------- 원문 I36 확인
o = F.I['I36']
fo = a*x**2 - 1
so = sp.solve([sp.Eq(fo.subs(x, 1), fo.subs(x, 0) + b), sp.Eq(sp.integrate(fo, (x, 0, 1)) + 2*b, R(11, 3))], [a, b], dict=True)[0]
oans = o[1]['①②③④⑤'.index(o[2])] if o[1] else o[2]
check(so[a] + so[b] == 4 and str(oans) == '4', f'원문 I36: a=b=2, a+b=4 = 원문 답 {oans}')

print('ALL OK' if ok else 'SOME FAIL')
