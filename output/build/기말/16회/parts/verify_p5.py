# -*- coding: utf-8 -*-
# 17번 후보 A17 (M68 1판: 정수 a, b, f=3x^3+ax^2+bx, f'(-1/3)=-11/3, 상자: f(k)f(k+1)<0인 정수 k 없음, f(-1)) 검증 · author='claude'
import sympy as sp, os
from fractions import Fraction as Fr
x = sp.symbols('x', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
LEAD, PT, DV, ASK = 3, R(-1, 3), R(-11, 3), -1


def fval(a, b, n, lead=LEAD):
    return n*(lead*n*n + a*n + b)


def box(a, b, lead=LEAD, step=1):
    """상자 조건: f(k)f(k+step)<0인 정수 k가 없다. 근은 모두 |x|<=|a|+|b|+lead 안에 있으므로 그 바깥은 부호가 일정하다."""
    B = int(abs(a) + abs(b)) + lead + 3
    return all(fval(a, b, n, lead)*fval(a, b, n + step, lead) >= 0 for n in range(-B - step, B + 1))


def box2(a, b):
    """원문 꼴: f(k-1)f(k+1)<0인 정수 k가 없다."""
    return box(a, b, step=2)


# ---------- 1) 미분계수 조건 → 2a-3b=14
a, b = sp.symbols('a b')
f = LEAD*x**3 + a*x**2 + b*x
rel = sp.simplify(sp.diff(f, x).subs(x, PT) - DV)
assert sp.simplify(3*rel - (-2*a + 3*b + 14)) == 0
g = LEAD*x**2 + a*x + b
assert sp.simplify(g.subs(x, R(-2, 3)).subs(b, (2*a - 14)/3)) == R(-10, 3)
print("f'(-1/3)=-11/3 ⇔ 2a-3b=14, g(-2/3)=-10/3<0 (두 근이 -2/3의 양쪽)")

# ---------- 2) 정수 쌍 전수: (a, b)=(7+3k, 2k)
LINE = [(7 + 3*k, 2*k) for k in range(-3000, 3001)]
assert all(2*p - 3*q == 14 for p, q in LINE)
VAL = [(p, q) for p, q in LINE if box(p, q)]
assert VAL == [(13, 4)], VAL
print('2a-3b=14인 정수 쌍 6001개 전수: 상자 조건을 만족시키는 것은 (a, b)=(13, 4)뿐')

# ---------- 3) 풀이의 후보: 정수근 n ⇒ 3n+2 | 10
n = sp.symbols('n')
assert sp.expand((14 - 9*n**2) - (-(3*n + 2)*(3*n - 2) + 10)) == 0
CAND = {}
for nn in range(-200, 201):
    if (14 - 9*nn*nn) % (3*nn + 2) == 0:
        aa = (14 - 9*nn*nn)//(3*nn + 2); bb = R(2*aa - 14, 3)
        assert bb.q == 1
        CAND[nn] = (aa, int(bb))
assert CAND == {-4: (13, 4), -1: (-5, -8), 0: (7, 0), 1: (1, -4)}, CAND
print('정수근 n의 후보:', CAND)
ROOT_OTHER = {}
for nn, (aa, bb) in CAND.items():
    rts = sp.roots(sp.Poly(LEAD*x**2 + aa*x + bb, x))
    if rts.get(sp.Integer(nn), 0) == 2: oth = sp.Integer(nn)
    else: oth = [r for r in rts if r != nn][0]
    ROOT_OTHER[nn] = oth
assert ROOT_OTHER == {-4: R(-1, 3), -1: R(8, 3), 0: R(-7, 3), 1: R(-4, 3)}
assert fval(-5, -8, 2) == -12 and fval(-5, -8, 3) == 12          # (i)
assert fval(7, 0, -3) == -18 and fval(7, 0, -2) == 4              # (ii)
assert fval(1, -4, -2) == -12 and fval(1, -4, -1) == 2            # (iii)
assert [box(*CAND[k]) for k in (-1, 0, 1, -4)] == [False, False, False, True]
print('나머지 근:', ROOT_OTHER, '→ 근 0의 옆 구간 (-1, 1)에 있는 것은 n=-4뿐')

# 정수근이 반드시 있음: 두 근이 모두 (-1, 1)에 있으면 g(-1)>0, g(1)>0 → a<-5, a>1 모순
gm = sp.simplify(g.subs(x, -1).subs(b, (2*a - 14)/3)); gp = sp.simplify(g.subs(x, 1).subs(b, (2*a - 14)/3))
assert sp.simplify(gm + (a + 5)/3) == 0 and sp.simplify(gp - 5*(a - 1)/3) == 0
print('g(-1)=-(a+5)/3, g(1)=5(a-1)/3: 둘 다 양수일 수 없음 → 정수근 존재')

# ---------- 4) 정답
A0, B0 = VAL[0]
F0 = LEAD*x**3 + A0*x**2 + B0*x
assert sp.factor(F0) == x*(x + 4)*(3*x + 1) and sp.diff(F0, x).subs(x, PT) == DV
ANS = F0.subs(x, ASK); assert ANS == 6
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('f(x)=x(x+4)(3x+1), f(-1) =', ANS, '= 선지 ⑤ · 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 5) 갈래별 값이 선지에 있음 (탈락 갈래 포함)
BR = {nn: fval(*CAND[nn], ASK) for nn in CAND}
assert BR == {-4: 6, -1: 0, 0: 4, 1: 2}
assert all(str(v) in ch for v in BR.values())
assert set(IT['wrongs']) == {'0', '2', '4'} and all(w in ch for w in IT['wrongs'])
print('갈래별 f(-1):', BR, '— 모두 선지에 있음(오답 0·2·4는 탈락 갈래의 값)')
assert fval(-11, -12, ASK) == -2 and not box(-11, -12)
print('선지 ① -2는 채움(다음 정수 쌍 (-11, -12)의 값)')

# ---------- 6) 먼저 잡는 경우만 푼 값은 정답이 아님
s1 = sp.solve([sp.Eq(f.subs(x, 1), 0), sp.Eq(2*a - 3*b, 14)], [a, b]); assert (s1[a], s1[b]) == (1, -4)
s2 = sp.solve([sp.Eq(f.subs(x, -1), 0), sp.Eq(2*a - 3*b, 14)], [a, b]); assert (s2[a], s2[b]) == (-5, -8)
assert fval(1, -4, ASK) == 2 != ANS and fval(-5, -8, ASK) == 0 != ANS and fval(7, 0, ASK) == 4 != ANS
print('f(1)=0을 먼저 넣으면 2, f(-1)=0이면 0, b=0이면 4 — 어느 것도 정답 6이 아니고 상자 조건에 어긋남')
# 원문 원리(이웃한 두 정수근 m, m+1, 나머지 근은 [m-1, m+2])는 통하지 않음
r = sp.symbols('r')
for m in (0, -1):
    ff = sp.expand(LEAD*x*(x - (m if m else 1))*(x - r)) if m == 0 else sp.expand(LEAD*x*(x + 1)*(x - r))
    rr = sp.solve(sp.diff(ff, x).subs(x, PT) - DV, r)[0]
    assert not (m - 1 <= rr <= m + 2)
    print('원문 정리대로 두 정수근을 %s로 두면 나머지 근 %s — 원문의 범위 밖(해 없음)' % ((0, 1) if m == 0 else (-1, 0), rr))
assert sorted(sp.roots(sp.Poly(F0, x))) == [-4, R(-1, 3), 0]
print('정답 함수의 근 -4, -1/3, 0: 이웃한 두 정수근이 없음 → 원문 원리 줄 불통')

# ---------- 7) 조건 하나만으로는 선지가 줄지 않음
assert {fval(7 + 3*k, 2*k, ASK) for k in range(-6, 3)} >= set(vs)
print('미분계수 조건만: f(-1)=4+k (k는 정수) → 선지 다섯이 모두 남음')
ONLY_BOX = {(1, 0): -2, (3, 0): 0, (7, 2): 2, (10, 3): 4, (13, 4): 6}
for (p, q), v in ONLY_BOX.items():
    assert box(p, q) and fval(p, q, ASK) == v
print('상자 조건만(정수 a, b): x^2(3x+1), 3x^2(x+1), x(3x+1)(x+2), x(3x+1)(x+3), x(3x+1)(x+4) → -2, 0, 2, 4, 6이 모두 남음')

# ---------- 8) 조건 빼 보기
print('ABLATION 17 상자 조건: 필요(빼면 2a-3b=14인 정수 쌍이 모두 남아 f(-1)=4+k가 정해지지 않음)')
print('ABLATION 17 미분계수 조건: 필요(빼면 상자 조건을 만족시키는 정수 계수 함수가 여럿: 위 다섯 함수)')
# 정수 조건: alpha=-2, beta=1/6
aa, bb = R(11, 2), -1
assert 2*aa - 3*bb == 14 and sorted(sp.roots(sp.Poly(LEAD*x**2 + aa*x + bb, x))) == [-2, R(1, 6)]
Bq = 12
assert all((nn*(LEAD*nn*nn + aa*nn + bb))*((nn + 1)*(LEAD*(nn + 1)**2 + aa*(nn + 1) + bb)) >= 0 for nn in range(-Bq, Bq))
assert LEAD*(-1)**3 + aa - bb == R(7, 2)
print('ABLATION 17 정수 a, b: 필요(빼면 a=11/2, b=-1, 근 -2, 0, 1/6도 조건을 만족시켜 f(-1)=7/2)')
# 미분계수의 값: -11/3 대신 다른 값
alt = {}
for c in range(-40, 41):
    if c == 14: continue
    sols = [(p, q) for p in range(-300, 301) for q in [R(2*p - c, 3)] if q.q == 1 and box(p, int(q))]
    alt[c] = sols
changed = [c for c, s in alt.items() if not s or any(fval(p, int(q), ASK) != ANS for p, q in s)]
assert len(changed) >= 60
print('ABLATION 17 미분계수의 값: 필요(2a-3b=c에서 c를 14가 아닌 -40~40으로 바꾼 80가지 가운데 %d가지에서 해가 없거나 f(-1)이 달라짐)' % len(changed))
# 곱하는 점의 간격: 원문 꼴 f(k-1)f(k+1)
V2 = [(p, q) for p, q in LINE[2700:3301] if box2(p, q)]
print('ABLATION 17 곱의 간격: 필요(원문 꼴 f(k-1)f(k+1)로 두면 2a-3b=14 위에서 조건을 만족시키는 정수 쌍:', V2, ')')
assert (13, 4) not in V2
# 최고차항의 계수 3 → 1
V1 = [(p, q) for p in range(-400, 401) for q in [R(-(R(1, 3) - R(2, 3)*p + R(11, 3)), 1)] if q.q == 1 and box(p, int(q), lead=1)]
assert (13, 4) not in V1
print('ABLATION 17 최고차항의 계수 3: 필요(1로 바꾸면 조건을 만족시키는 정수 쌍이', V1, '로 바뀌어 값이 하나로 정해지지 않음)')

# ---------- 9) 본문의 수와 정답
assert ANS not in {3, -1, R(-1, 3), R(-11, 3), 483}
print('정답 6은 본문의 수·원문 답 483과 다름')

# ---------- 10) 원문 M68: f=x(x-1)(x+5/8)
fo = sp.expand(x*(x - 1)*(x + R(5, 8)))
assert sp.diff(fo, x).subs(x, R(-1, 4)) == R(-1, 4) and sp.diff(fo, x).subs(x, R(1, 4)) < 0 and fo.subs(x, 8) == 483
fo8 = lambda t: 8*fo.subs(x, t)
assert all(fo8(k - 1)*fo8(k + 1) >= 0 for k in range(-50, 51))
alt_o = sp.expand(x*(x + 1)*(x + R(1, 8)))
assert sp.diff(alt_o, x).subs(x, R(-1, 4)) == R(-1, 4) and sp.diff(alt_o, x).subs(x, R(1, 4)) > 0
print('원문 M68: f(x)=x(x-1)(x+5/8), f(8)=483 (쌍 (-1, 0)은 f\'(1/4)>0으로 탈락)')
print('ALL OK')
