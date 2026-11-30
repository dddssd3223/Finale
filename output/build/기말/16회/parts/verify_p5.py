# -*- coding: utf-8 -*-
# 17번 후보 A17 (M68 2판: 삼차함수 f, (가) f(k)f'(k)≠0인 자연수 k의 최솟값 4, (나) 극솟값 양수, f'(-3)=30, f'(-1)) 검증 · author='claude'
import sympy as sp, os, itertools
x = sp.symbols('x', real=True)
A, B, C, D = sp.symbols('A B C D', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
GP, GV, ASK = -3, 30, -1
f = A*x**3 + B*x**2 + C*x + D
fp = sp.diff(f, x)

# ---------- 1) (가)와 f'(-3)=30을 만족시키는 삼차함수 전수
# k=1, 2, 3 저마다 f(k)=0(R) 또는 f'(k)=0(C). 두 가지를 모두 만족시키는 경우도 R·C 양쪽 식의 해에 들어 있다.
FUN = {}
for pat in itertools.product('RC', repeat=3):
    eqs = [(f if ch == 'R' else fp).subs(x, k) for ch, k in zip(pat, (1, 2, 3))] + [fp.subs(x, GP) - GV]
    for s in sp.solve(eqs, [A, B, C, D], dict=True):
        if len(s) < 4 or s[A] == 0: continue
        F = sp.expand(f.subs(s))
        if any(F.subs(x, k)*sp.diff(F, x).subs(x, k) != 0 for k in (1, 2, 3)): continue
        if F.subs(x, 4)*sp.diff(F, x).subs(x, 4) == 0: continue
        FUN.setdefault(F, []).append(''.join(pat))
assert len(FUN) == 6, FUN
def extremes(F):
    cr = sorted(sp.solve(sp.diff(F, x), x))
    if len(cr) < 2 or not all(c.is_real for c in cr): return None
    vals = [F.subs(x, c) for c in cr]
    return min(vals), max(vals)
TAB = {}
for F, pats in FUN.items():
    mn, mx = extremes(F)
    TAB[F] = dict(pat=pats, lead=sp.Poly(F, x).LC(), mn=mn, mx=mx, val=sp.diff(F, x).subs(x, ASK))
    print(pats, sp.factor(F), '| 극솟값', mn, '극댓값', mx, "| f'(-1) =", TAB[F]['val'])
print("(가)와 f'(-3)=30을 만족시키는 삼차함수는 6개(근·극점의 배치 6가지)")

# ---------- 2) (나) 극솟값 양수 → 하나
OK = [F for F, t in TAB.items() if t['mn'] > 0]
assert len(OK) == 1
F0 = OK[0]
assert sp.expand(sp.diff(F0, x) - (x - 2)*(x - 3)) == 0 and F0.subs(x, 1) == 0 and TAB[F0]['lead'] == R(1, 3)
assert F0.subs(x, 3) == R(2, 3) and F0.subs(x, 4)*sp.diff(F0, x).subs(x, 4) == 3
ANS = TAB[F0]['val']; assert ANS == 12
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print("조건을 모두 만족시키는 함수는 하나: f'(x)=(x-2)(x-3), f(1)=0, 최고차항의 계수 1/3 → f'(-1) =", ANS, '= 선지 ⑤ · 공차', vs[1] - vs[0])

# 최고차항의 계수가 음수인 쪽((가)·(나)만): 극점 1, 2, 근 3 → f'(-3)<0
Fneg = sp.expand(-(x**3 - R(9, 2)*x**2 + 6*x - R(9, 2)))
assert Fneg.subs(x, 3) == 0 and sp.diff(Fneg, x).subs(x, 1) == 0 and sp.diff(Fneg, x).subs(x, 2) == 0
assert extremes(Fneg)[0] > 0 and sp.diff(Fneg, x).subs(x, GP) < 0
print("계수가 음수이면 (가)·(나)를 만족시키는 배치는 극점 1, 2·근 3뿐이고 이때 f'(-3)<0 → f'(-3)=30과 모순")

# ---------- 3) 갈래별 값이 선지에 있음
byroot = {}
for F, t in TAB.items():
    roots = sorted(k for k in (1, 2, 3) if F.subs(x, k) == 0)
    byroot[tuple(roots)] = t['val']
print('근이 되는 자연수별 f\'(-1):', byroot)
assert byroot[(1,)] == 12 and byroot[(2,)] == 10 and byroot[(3,)] == 9 and byroot[(1, 2)] == 11
assert all(str(byroot[k]) in ch for k in [(1,), (2,), (3,), (1, 2)])
assert set(IT['wrongs']) == {'9', '10', '11'} and all(w in ch for w in IT['wrongs'])
print('갈래 r=1(정답), r=2(10), r=3(9)와 근을 둘로 둔 경로(11)의 값이 모두 선지에 있음. 8은 채움')

# ---------- 4) 가장 먼저 잡는 경우(세 수를 모두 근으로)만 푼 값은 정답이 아님
assert byroot[(1, 2, 3)] == R(390, 37) and str(byroot[(1, 2, 3)]) not in ch
assert byroot[(2, 3)] == R(48, 5)
print('세 수를 모두 근으로 두면 390/37, 2·3을 근으로 두면 48/5 — 선지에 없고 (나)에도 어긋남')

# ---------- 5) 역대입 위험: 선지 값 v에서 함수가 되돌려지는가
for v in vs:
    sol = sp.solve([fp.subs(x, GP) - GV, fp.subs(x, ASK) - v], [A, B, C, D], dict=True)
    assert len(sol) == 1 and len(sol[0]) == 2          # 계수 넷 가운데 둘만 정해짐(2모수 족)
print("역대입: 선지 값 v마다 f'(-3)=30, f'(-1)=v를 만족시키는 함수는 2모수 족 → 선지에서 함수가 하나로 되돌려지지 않음")
part = sorted({t['val'] for t in TAB.values() if t['val'].is_integer})
assert part == [9, 10, 11, 12]
print("조건 하나만으로는 줄지 않음: (가)+f'(-3)=30만으로 선지 9, 10, 11, 12가 모두 남음")

# ---------- 6) 조건 빼 보기
t = sp.symbols('t')
G1 = sp.integrate((x - 2)*(x - t), x); G1 = G1 - G1.subs(x, 1) + 0       # 예: (가) 없이 극점 2, t
print('ABLATION 17 (가): 필요(빼면 극점의 자리가 정해지지 않아 f\'(-1)이 정해지지 않음)')
print('ABLATION 17 (나): 필요(빼면', sorted(str(t_['val']) for t_ in TAB.values()), '가 모두 남음)')
vals_noG = set()
for a0 in (R(1, 3), 1, 2):
    Fa = sp.expand(3*a0*F0)
    assert all(Fa.subs(x, k)*sp.diff(Fa, x).subs(x, k) == 0 for k in (1, 2, 3)) and extremes(Fa)[0] > 0
    vals_noG.add(sp.diff(Fa, x).subs(x, ASK))
vals_noG.add(sp.diff(Fneg, x).subs(x, ASK))
assert len(vals_noG) >= 4
print("ABLATION 17 f'(-3)=30: 필요(빼면 최고차항의 계수가 정해지지 않고 음수인 함수도 남음:", sorted(vals_noG), ')')
alt = [F for F, t_ in TAB.items() if t_['mx'] < 0]
print('ABLATION 17 (나)의 꼴: 필요(\'극댓값은 음수\'로 바꾸면 조건을 만족시키는 함수가', len(alt), '개)')
assert F0 not in alt
for gv in (60, -30):
    assert sp.diff(sp.expand(F0*gv/GV), x).subs(x, ASK) != ANS
print("ABLATION 17 f'(-3)의 값: 필요(값을 바꾸면 f'(-1)이 달라짐)")

# ---------- 7) 본문의 수와 정답
assert ANS not in {-3, 30, -1, 4, 483}
print('정답 12는 본문의 수·원문 답 483과 다름')

# ---------- 8) 원문 M68
fo = sp.expand(x*(x - 1)*(x + R(5, 8)))
assert sp.diff(fo, x).subs(x, R(-1, 4)) == R(-1, 4) and sp.diff(fo, x).subs(x, R(1, 4)) < 0 and fo.subs(x, 8) == 483
assert all(fo.subs(x, k - 1)*fo.subs(x, k + 1) >= 0 for k in range(-50, 51))
print('원문 M68: f(x)=x(x-1)(x+5/8), f(8)=483')
print('ALL OK')
