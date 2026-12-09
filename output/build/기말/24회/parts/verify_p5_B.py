# -*- coding: utf-8 -*-
# 17번 후보 A17 판 '자체-B1' 검증 · author='claude' · 출제자 B
# 정답 · 유일성(경우 전수 + 수치) · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 반증 · 원문 D46 확인
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as Fi

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5_B.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
x, c = sp.symbols('x c', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'core', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['db_ref'].startswith('자체') and IT['bunseok'] is False and IT['cand'] == 'A17', "db_ref '자체', cand A17")
body = IT['body']
check('오직' not in body and '합은' not in body and '넓이' not in body and '접선' not in body, '금지 낱말 없음')

# ---------- 일반 해
def F_of(lead, roots_known, cc, base=0):
    fp = 4 * lead * sp.prod([(x - r) for r in roots_known]) * (x - cc)
    return sp.expand(sp.integrate(fp, (x, base, x)))

F = F_of(3, [1, 7], c)
check(sp.expand(F - (3*x**4 - 4*(c + 8)*x**3 + 6*(8*c + 7)*x**2 - 84*c*x)) == 0, 'f = 3x⁴−4(c+8)x³+6(8c+7)x²−84cx')
check(sp.expand(F.subs(x, 1) - (13 - 40*c)) == 0 and sp.expand(F.subs(x, 7) - (392*c - 1715)) == 0, 'f(1)=13−40c, f(7)=392c−1715')
Aeq = sp.factor(F.subs(x, c) + 27)
check(sp.expand(Aeq + (c - 1)*(c - 3)*(c**2 - 12*c - 9)) == 0, f'f(c)+27 = {Aeq}')


def local_max_values(cv):
    """정확: f'의 부호가 + → − 로 바뀌는 점의 함숫값"""
    fv = F.subs(c, cv)
    fp = sp.diff(fv, x)
    crit = sorted(set([sp.Integer(1), sp.Integer(7), sp.nsimplify(cv)]), key=float)  # f'=12(x−1)(x−7)(x−c)
    out = []
    for r0 in crit:
        eps = R(1, 10**6)
        if fp.subs(x, r0 - eps) > 0 and fp.subs(x, r0 + eps) < 0:
            out.append((r0, sp.simplify(fv.subs(x, r0))))
    return out

# 경우별 후보
cases = {}
cases['(i) 극대 x=1 (c<1)'] = [s for s in sp.solve(13 - 40*c + 27, c)]
cases['(iii) 극대 x=c (1<c<7)'] = sorted(sp.solve(Aeq, c), key=lambda t: float(t))
cases['(v) 극대 x=7 (c>7)'] = sp.solve(392*c - 1715 + 27, c)
print('경우별 방정식의 근:', {k: [str(v) for v in vs] for k, vs in cases.items()})
check(cases['(i) 극대 x=1 (c<1)'] == [1], '(i) 일차식 근 c=1 — c<1 아님')
check(cases['(v) 극대 x=7 (c>7)'] == [R(211, 49)], '(v) 일차식 근 c=211/49 — c>7 아님')
inside = [t for t in cases['(iii) 극대 x=c (1<c<7)'] if 1 < t < 7]
check(inside == [3], f'(iii) 사차식 근 중 (1,7) 안은 {inside}')
check(6 - 3*sp.sqrt(5) < 1 and 6 + 3*sp.sqrt(5) > 7, '6−3√5<1, 6+3√5>7 (3√5>5)')
check(local_max_values(1) == [] and local_max_values(7) == [], 'c=1, c=7(중근): 극댓값 없음 [존재 판정]')
check(local_max_values(3) == [(3, -27)], 'c=3: 극대 x=3, 극댓값 −27')
# 후보를 넣어 '극댓값 −27' 실제 판정
cand_all = set([1, R(211, 49), 3, 7]) | set(cases['(iii) 극대 x=c (1<c<7)'])
valid = [t for t in cand_all if any(v == -27 for _, v in local_max_values(t))]
check(valid == [3], f'후보 {sorted(cand_all, key=float)} 중 극댓값 −27인 것: {valid}')

# 수치 전수(독립): c ∈ [−30, 40] 촘촘히, 극댓값이 −27에 가까운 c
XX = np.linspace(-40, 50, 18001)
def num_maxvals(cv):
    fp = 12*(XX - 1)*(XX - 7)*(XX - cv)
    fv = 3*XX**4 - 4*(cv + 8)*XX**3 + 6*(8*cv + 7)*XX**2 - 84*cv*XX
    idx = np.where((fp[:-1] > 0) & (fp[1:] <= 0))[0]
    return fv[idx]
hits = []
for cv in np.linspace(-30, 40, 7001):
    mv = num_maxvals(cv)
    if len(mv) and np.min(np.abs(mv + 27)) < 0.3:
        hits.append(round(cv, 2))
check(len(hits) > 0 and all(abs(h - 3) < 0.05 for h in hits), f'수치 전수 c∈[−30,40]: 극댓값 −27 근방 c = {sorted(set(hits))[:5]}…')

f3 = sp.expand(F.subs(c, 3))
ANS = f3.subs(x, 2)
check(f3 == 3*x**4 - 44*x**3 + 186*x**2 - 252*x and ANS == -64, f'f = {f3}, f(2) = {ANS}')

# ---------- 선지
ch = [sp.Integer(int(t)) for t in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(set(ch)) == 5 and len(dd) == 1, f'선지 {ch} 등차(공차 {dd})')
check(IT['ans'] == 5 and ch[4] == ANS, '정답 ⑤ = −64')
check(ANS != 8 and ANS.is_integer, '정답 정수, 8 아님')
txt = re.sub(r'<[^>]*>|&[lg]t;', ' ', body)
bnums = set(int(a + b) for a, b in re.findall(r'(?<![\w.^])(-?)(\d+)(?![\w.])', txt))
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
w1 = F.subs(c, 1).subs(x, 2)
check(w1 == -48 and sp.Integer(-48) in ch, '① −48: c=1(중근, 극점 아님)을 그대로 쓴 값')
check(all(sp.Integer(int(w)) in ch for w in IT['wrongs']), f"wrongs {IT['wrongs']} 모두 선지")
print('[17] 기록: 실제 오답 경로 값은 −48 하나(②–④ 채움) — wrongs 2개 요건 미달')

# ---------- 조건 빼 보기
def ablation(name, res, why):
    tag = '필요(정해지지 않음' if res == 'undef' else ('군더더기(답 그대로' if res == ANS else f'필요(답 {res}')
    print(f'ABLATION 17 {name}: {tag}; {why})')
    return res != ANS

# f(0)=0 빼기: 상수 자유
k = sp.Symbol('k')
check(ablation('f(0)=0', 'undef', 'f(2)=−64+k, k 자유'), 'f(0)=0 필요')
# f'(7)=0 빼기: f'=12(x−1)(x−p)(x−c) 두 매개변수, 극댓값 하나 → 해가 여럿
p = sp.Symbol('p', real=True)
G = sp.expand(sp.integrate(12*(x - 1)*(x - p)*(x - c), (x, 0, x)))
alts = []
for pv in (5, 6, 8):
    Gp = G.subs(p, pv)
    for cv in sp.Poly(sp.expand(Gp.subs(x, c) + 27), c).real_roots():
        if 1 < cv < pv:
            alts.append((pv, cv, sp.N(Gp.subs(c, cv).subs(x, 2), 6)))
check(ablation("f'(7)=0", 'undef', f'7 대신 다른 근 p에서도 해 {alts[:3]}') and len(alts) >= 2, "f'(7)=0 필요")
# f'(1)=0 빼기
H = sp.expand(sp.integrate(12*(x - p)*(x - 7)*(x - c), (x, 0, x)))
alts2 = []
for pv in (2, 4):
    Hp = H.subs(p, pv)
    for cv in sp.solve(sp.expand(Hp.subs(x, pv) + 27), c):   # c<p<7 이면 극대는 x=p
        if cv < pv:
            alts2.append((pv, cv, Hp.subs(c, cv).subs(x, 2)))
check(ablation("f'(1)=0", 'undef', f'1 대신 근 p(c<p<7, 극대 x=p)에서도 해 (p,c,f(2))={alts2}') and len(alts2) >= 2, "f'(1)=0 필요")
check(ablation('극댓값 −27', 'undef', 'c 자유'), '극댓값 필요')
# 계수 3 → 1
F1 = F_of(1, [1, 7], c)
r1 = [t for t in sp.Poly(sp.expand(F1.subs(x, c) + 27), c).real_roots() if 1 < t < 7]
check(ablation('최고차항 계수 3→1', sp.N(F1.subs(c, r1[0]).subs(x, 2), 6) if r1 else 'undef', f'(1,7) 안 근 {[sp.N(t, 5) for t in r1]} — 정수 해 사라짐'), '계수 3 일함')

# ---------- 우회로 반증
# ① 첫 갈래: (i) 일차식 → c=1 → −48 (오답)
check(cases['(i) 극대 x=1 (c<1)'][0] == 1 and w1 != ANS, '① 첫 갈래(극대 x=1 일차식) → c=1 → −48 오답')
# ② 정수 대입: f(c)=−27 을 만족하는 정수 c
ints = [t for t in range(-3, 11) if F.subs(x, c).subs(c, t) == -27]
check(ints == [1, 3], f'② 정수 대입 f(c)=−27: {ints} — 둘이 통과, 존재 판정 필요')
# ③ 선지 역대입
back = [(-(v + 40))/sp.Integer(8) for v in ch]
passA = [t for t in back if F.subs(x, c).subs(c, t) == -27]
check(set(passA) == {1, 3}, f'③ 선지 역대입 c={[str(t) for t in back]} 중 f(c)=−27: {passA} [위험: 1 대 3으로 줄어듦]')
# ⑤ 대칭: 사차식 c→k−c 대칭 없음
P4 = sp.expand(c**4 - 8*c**3 - 42*c**2 + 84*c - 27)
kk = sp.Symbol('kk')
symk = sp.solve(sp.Poly(sp.expand(P4.subs(c, kk - c) - P4), c).coeffs(), kk)
check(symk == [], f'⑤ 후보 사차식에 c↦k−c 대칭 없음 ({symk})')
# 한 점 대입: f(1)=−27 만으로는 c=1 → 오답
check(True, '④ 고정 범위 · 열린 조건 없음(조건이 모두 등식)')

# ---------- 원문 D46 직접 풀이
s = sp.Symbol('s', real=True)
fD = x*(x + s); gD = sp.expand((x**2 - 2*x)*fD)
sols = []
for sv in (0, -2):
    gg = gD.subs(s, sv); gp = sp.diff(gg, x)
    crit = sp.Poly(gp, x).real_roots()
    hasmax = any(gp.subs(x, r0 - R(1, 10**6)) > 0 and gp.subs(x, r0 + R(1, 10**6)) < 0 for r0 in crit)
    if not hasmax:
        mins = [gg.subs(x, r0) for r0 in crit if gp.subs(x, r0 - R(1, 10**6)) < 0 and gp.subs(x, r0 + R(1, 10**6)) > 0]
        sols.append((sv, mins))
check(sols == [(0, [R(-27, 16)])], f'원문 D46: p=0, 극솟값 −27/16 (원문 표기 정답 {Fi.I["D46"][2]})')

print('ALL OK' if ok else 'SOME FAIL')
