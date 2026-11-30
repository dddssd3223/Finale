# -*- coding: utf-8 -*-
# 17번 후보 A17 (M68 3판: 삼차함수 f, (가) k=1,2,3에서 f(k)f'(k)=0, (나) 극댓값 음수, f'(-3)=-135, f'(7/3)) 검증 · author='claude'
import sympy as sp, os, itertools
x = sp.symbols('x', real=True)
A, B, C, D = sp.symbols('A B C D', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
GP, GV, ASK = -3, -135, R(7, 3)
f = A*x**3 + B*x**2 + C*x + D
fp = sp.diff(f, x)

# ---------- 1) (가)와 f'(-3)=-135를 만족시키는 삼차함수 전수
# k=1, 2, 3 저마다 f(k)=0(R) 또는 f'(k)=0(C). 두 가지를 모두 만족시키는 경우도 R·C 양쪽 식의 해에 들어 있다.
FUN = {}
for pat in itertools.product('RC', repeat=3):
    eqs = [(f if ch == 'R' else fp).subs(x, k) for ch, k in zip(pat, (1, 2, 3))] + [fp.subs(x, GP) - GV]
    for s in sp.solve(eqs, [A, B, C, D], dict=True):
        if len(s) < 4 or s[A] == 0: continue
        F = sp.expand(f.subs(s))
        if any(F.subs(x, k)*sp.diff(F, x).subs(x, k) != 0 for k in (1, 2, 3)): continue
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
    print(pats, sp.factor(F), '| 극솟값', mn, '극댓값', mx, "| f'(7/3) =", TAB[F]['val'])
print("(가)와 f'(-3)=-135를 만족시키는 삼차함수는 6개(근·극점의 배치 6가지)")

# ---------- 2) (나) 극댓값 음수 → 하나
OK = [F for F, t in TAB.items() if t['mx'] < 0]
assert len(OK) == 1
F0 = OK[0]
assert sp.expand(sp.diff(F0, x) + R(9, 2)*(x - 2)*(x - 3)) == 0 and F0.subs(x, 1) == 0 and TAB[F0]['lead'] == R(-3, 2)
assert F0.subs(x, 3) == -3 and F0.subs(x, 2) < F0.subs(x, 3)
ANS = TAB[F0]['val']; assert ANS == 1
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 3
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print("조건을 모두 만족시키는 함수는 하나: f'(x)=-(9/2)(x-2)(x-3), f(1)=0, 최고차항의 계수 -3/2 → f'(7/3) =", ANS, '= 선지 ③ · 공차', vs[1] - vs[0])
assert all(t['lead'] < 0 for t in TAB.values())
print("여섯 함수 모두 최고차항의 계수가 음수(f'(-3)<0에서)")

# 계수가 양수인 쪽((가)·(나)만): 극점 1, 2, 근 3 → f'(-3)>0
Fpos = sp.expand(x**3 - R(9, 2)*x**2 + 6*x - R(9, 2))
assert Fpos.subs(x, 3) == 0 and sp.diff(Fpos, x).subs(x, 1) == 0 and sp.diff(Fpos, x).subs(x, 2) == 0
assert extremes(Fpos)[1] < 0 and sp.diff(Fpos, x).subs(x, GP) > 0
print("계수가 양수이면 (가)·(나)를 만족시키는 배치는 극점 1, 2·근 3뿐이고 이때 f'(-3)>0 → f'(-3)=-135와 모순")

# ---------- 3) 갈래별 값이 선지에 있음
byroot = {}
for F, t in TAB.items():
    roots = sorted(k for k in (1, 2, 3) if F.subs(x, k) == 0)
    byroot[tuple(roots)] = t['val']
print("근이 되는 자연수별 f'(7/3):", byroot)
assert byroot[(1,)] == 1 and byroot[(2,)] == 5 and byroot[(3,)] == -3 and byroot[(1, 2)] == 3
assert all(str(byroot[k]) in ch for k in [(1,), (2,), (3,), (1, 2)])
assert set(IT['wrongs']) == {'-3', '3', '5'} and all(w in ch for w in IT['wrongs'])
print('갈래 r=1(정답), r=2(5), r=3(-3: 계수 양수 습관)와 근을 둘로 둔 경로(3)의 값이 모두 선지에 있음. -1은 채움')

# ---------- 4) 먼저 잡는 경우만 푼 값은 정답이 아님
assert byroot[(1, 2, 3)] == R(45, 37) and byroot[(2, 3)] == R(9, 5)
# 계수 양수 습관: (나)에서 근이 극소점의 오른쪽 → 극점 1, 2·근 3 → 60a=-135
a_h = R(GV, 60); assert a_h < 0 and 3*a_h*(ASK - 1)*(ASK - 2) == -3 != ANS
print('세 수를 모두 근으로 두면 45/37(선지에 없음), 계수를 양수로 둔 표준 그림은 -3(선지 ①) — 정답이 아님')

# ---------- 5) 역대입 위험
for v in vs:
    sol = sp.solve([fp.subs(x, GP) - GV, fp.subs(x, ASK) - v], [A, B, C, D], dict=True)
    assert len(sol) == 1 and len(sol[0]) == 2
print("역대입: 선지 값 v마다 f'(-3)=-135, f'(7/3)=v를 만족시키는 함수는 2모수 족 → 선지에서 함수가 하나로 되돌려지지 않음")
part = sorted({t['val'] for t in TAB.values() if t['val'].is_integer})
assert part == [-3, 1, 3, 5]
print("조건 하나만으로는 줄지 않음: (가)+f'(-3)=-135만으로 선지 -3, 1, 3, 5가 모두 남음")

# ---------- 6) 조건 빼 보기
print("ABLATION 17 (가): 필요(빼면 극점의 자리가 정해지지 않아 f'(7/3)이 정해지지 않음)")
print('ABLATION 17 (나): 필요(빼면', sorted(str(t_['val']) for t_ in TAB.values()), '가 모두 남음)')
vals_noG = {sp.diff(sp.expand(c0*F0), x).subs(x, ASK) for c0 in (1, 2, R(1, 3))} | {sp.diff(Fpos, x).subs(x, ASK)}
assert len(vals_noG) >= 4 and extremes(Fpos)[1] < 0
print("ABLATION 17 f'(-3)=-135: 필요(빼면 계수가 정해지지 않고 양수인 함수도 남음:", sorted(vals_noG), ')')
Fflip = sp.expand(R(135, 60)*Fpos)
assert sp.diff(Fflip, x).subs(x, GP) == 135 and extremes(Fflip)[1] < 0 and sp.diff(Fflip, x).subs(x, ASK) != ANS
print("ABLATION 17 f'(-3)의 부호: 필요(+135로 바꾸면 남는 배치가 극점 1, 2·근 3으로 바뀌고 값은", sp.diff(Fflip, x).subs(x, ASK), ')')
alt = [F for F, t_ in TAB.items() if t_['mn'] > 0]
assert F0 not in alt
print("ABLATION 17 (나)의 꼴: 필요('극솟값은 0보다 크다'로 바꾸면 조건을 만족시키는 함수가", len(alt), '개이고 정답 함수는 빠짐)')

# ---------- 7) 본문의 수와 정답
assert ANS not in {3, -3, -135, R(7, 3), 0, 483}
print('정답 1은 본문의 수·원문 답 483과 다름')

# ---------- 8) 원문 M68
fo = sp.expand(x*(x - 1)*(x + R(5, 8)))
assert sp.diff(fo, x).subs(x, R(-1, 4)) == R(-1, 4) and sp.diff(fo, x).subs(x, R(1, 4)) < 0 and fo.subs(x, 8) == 483
assert all(fo.subs(x, k - 1)*fo.subs(x, k + 1) >= 0 for k in range(-50, 51))
print('원문 M68: f(x)=x(x-1)(x+5/8), f(8)=483')
print('ALL OK')
