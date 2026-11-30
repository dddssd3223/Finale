# -*- coding: utf-8 -*-
# 17번 후보 A17 2판 (J46: f'의 그래프, P(1,0), Q(k,0), R=y절편, S1(PQ)=8·S2(PR), f(0)=1, x>=0에서 최솟값 -3) 검증 · author='claude'
import sympy as sp, os, itertools
x, p, k, c = sp.symbols('x p k c', real=True)
R = sp.Rational; I = sp.Integer
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
F0, MIN, ASK = 1, -3, 2

fp = p*(x - 1)*(x - k)                       # f'(x)
line = -fp.subs(x, 0)*(x - 1)                # 직선 PR: P(1,0), R(0, f'(0))
f = sp.expand(sp.integrate(fp, x)) + c

# ---------- 1) 넓이 식
assert sp.expand(line.subs(x, 0) - fp.subs(x, 0)) == 0 and line.subs(x, 1) == 0
assert sp.expand(fp - line - p*x*(x - 1)) == 0
S1 = lambda pv, kv: sp.Abs(sp.integrate(fp.subs({p: pv, k: kv}), (x, 1, kv)))
S2 = lambda pv, kv: sp.Abs(sp.integrate((fp - line).subs({p: pv, k: kv}), (x, 0, 1)))
for pv, kv in itertools.product((I(-6), I(-3), R(-1, 2), I(1), I(6)), (I(-5), I(-3), I(-1), R(-1, 2), R(1, 3), I(3), I(4))):
    assert S1(pv, kv) == sp.Abs(pv)*sp.Abs(kv - 1)**3/6 and S2(pv, kv) == sp.Abs(pv)/6
print("f'(x) - (직선 PR) = p·x(x-1), S1 = |p||k-1|^3/6, S2 = |p|/6")

# ---------- 2) S1 = 8 S2 → k 전수
kc = sorted(set(sp.solve(sp.Eq((k - 1)**3, 8), k) + sp.solve(sp.Eq(-(k - 1)**3, 8), k)))
assert kc == [-1, 3]
grid = [R(j, 6) for j in range(-60, 61) if R(j, 6) != 1]
assert [kv for kv in grid if S1(I(1), kv) == 8*S2(I(1), kv)] == [-1, 3]
assert S1(I(1), I(0)) == S2(I(1), I(0))
print('S1 = 8 S2 ⇔ k = 3 또는 k = -1')


# ---------- 3) x>=0에서 최솟값: 갈래 전수
def min_on_nonneg(ff):
    """다항함수 ff의 x>=0에서 최솟값. 없으면 None"""
    if sp.limit(ff, x, sp.oo) == -sp.oo:
        return None
    cr = [r for r in sp.solve(sp.diff(ff, x), x) if r.is_real and r >= 0]
    return min([ff.subs(x, 0)] + [ff.subs(x, r) for r in cr])


def branch(kv, sign, f0=F0, mn=MIN):
    """k=kv, 최고차항 부호 sign에서 f(0)=f0, x>=0에서 최솟값 mn인 (p, f) 목록"""
    fk = f.subs(k, kv).subs(c, f0)
    out = []
    cands = set()
    for pt in [0] + [r for r in (1, kv) if r >= 0]:        # 최솟값은 끝점 또는 임계점에서
        if fk.subs(x, pt).has(p):
            cands |= set(sp.solve(sp.Eq(fk.subs(x, pt), mn), p))
        elif fk.subs(x, pt) == mn:
            cands |= {sign*t for t in (R(1, 2), 1, 3, 6)}
    for pv in cands:
        if pv == 0 or (pv > 0) != (sign > 0):
            continue
        ff = fk.subs(p, pv)
        if min_on_nonneg(ff) == mn:
            out.append((pv, sp.expand(ff)))
    return out


sols = {(kv, s): branch(kv, s) for kv in kc for s in (1, -1)}
alive = [(key, v) for key, v in sols.items() if v]
assert len(alive) == 1 and alive[0][0] == (-1, 1), sols
PV, FF = alive[0][1][0]
assert PV == 6 and sp.expand(FF - (2*x**3 - 6*x + 1)) == 0
ANS = FF.subs(x, ASK); assert ANS == 5
assert FF.subs(x, 0) == F0 and min_on_nonneg(FF) == MIN and S1(PV, I(-1)) == 8*S2(PV, I(-1))
# 수치로 한 번 더: p 격자에서 조건을 만족시키는 것은 (k=-1, p=6)뿐
for kv in kc:
    for pv in [R(j, 2) for j in range(-40, 41) if j != 0]:
        ok = min_on_nonneg(f.subs({k: kv, c: F0, p: pv})) == MIN
        assert ok == ((kv, pv) == (-1, 6))
print('갈래 전수: (k, 부호) 네 가지 가운데 (-1, 양)만 남음 → f(x) = 2x^3-6x+1, f(2) =', ANS)

# k=3, p>0이면 x>=0에서 최솟값은 f(0)=f(3)
g3 = f.subs({k: 3, c: F0})
assert sp.expand(g3 - (p*x*(x - 3)**2/3 + 1)) == 0 and g3.subs(x, 3) == 1
assert all(min_on_nonneg(g3.subs(p, pv)) == 1 for pv in (R(1, 2), 1, 3, 6, 10))
assert all(min_on_nonneg(f.subs({k: kv, c: F0, p: pv})) is None for kv in kc for pv in (-6, -3, -1))
# f(2) = f(0) + 2p/3 (k와 무관)
assert sp.expand(f.subs(x, ASK) - (c + 2*p/3)) == 0
print('k=3, 양: 최솟값 f(0)=f(3)=1 / 음: 최솟값 없음 / f(2) = f(0) + 2p/3')

# ---------- 4) 선지
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ⑤, 선지 오름차순 등차', vs[1] - vs[0])


# ---------- 5) 오답 경로: 최솟값을 극솟값으로 읽은 값
def local_min_read(kv):
    fk = f.subs(k, kv).subs(c, F0); out = []
    for pv in set(sp.solve(sp.Eq(fk.subs(x, 1), MIN), p) + (sp.solve(sp.Eq(fk.subs(x, kv), MIN), p) if fk.subs(x, kv).has(p) else [])):
        ff = fk.subs(p, pv)
        for r in sp.solve(sp.diff(ff, x), x):
            if sp.diff(ff, x, 2).subs(x, r) > 0 and ff.subs(x, r) == MIN:
                out.append((pv, ff.subs(x, ASK)))
    return sorted(set(out))


assert local_min_read(3) == [(-3, -1)]                       # ②
assert local_min_read(-1) == [(-6, -3), (6, 5)]              # ①과 정답
p4 = sp.solve(sp.Eq(S1(p, I(-1)).subs(sp.Abs(p), p), F0 - MIN), p); assert p4 == [3]
assert F0 + 2*I(3)/3 == 3                                    # ④
assert set(IT['wrongs']) == {'-3', '-1', '3'} and all(w in ch for w in IT['wrongs'])
print('오답 근거 OK: -1(k=3, 극솟값으로 읽음), -3(k=-1, 범위를 보지 않음), 3(극값의 차 = f(0)-최솟값)')
assert ANS not in {1, 0, 8, -3, 2}
print('정답은 본문의 수와 다름')

# ---------- 6) 조건 빼 보기
left = sorted({v for kv in kc for _, v in local_min_read(kv)}); assert left == [-3, -1, 5]
print('ABLATION 17 범위 x>=0(최솟값 → 극솟값): 필요(바꾸면 f(2) = -3, -1, 5 셋이 남음)')
alt = set()
for kv in (I(-2), I(-3), R(-1, 2)):
    for s in (1, -1):
        alt |= {ff.subs(x, ASK) for _, ff in branch(kv, s)}
assert len(alt) >= 2 and ANS not in alt
print('ABLATION 17 S1=8S2: 필요(빼면 k가 정해지지 않음. k = -1/2, -2, -3에서 f(2) =', sorted(alt), ')')
fam = f.subs(k, -1)
cc = sp.solve(sp.Eq(fam.subs(x, 1), MIN), c)[0]
assert sp.expand(fam.subs(c, cc).subs(x, ASK) - (-3 + 4*p/3)) == 0
print('ABLATION 17 f(0)=1: 필요(빼면 f(2) = -3+4p/3 (p>0)로 정해지지 않음)')
assert sp.expand(fam.subs(c, F0).subs(x, ASK) - (1 + 2*p/3)) == 0
print('ABLATION 17 최솟값 -3: 필요(빼면 f(2) = 1+2p/3 (p>0)로 정해지지 않음)')
k1 = sorted(set(sp.solve(sp.Eq((k - 1)**3, 1), k) + sp.solve(sp.Eq(-(k - 1)**3, 1), k))); assert k1 == [0, 2]
r1 = [ff.subs(x, ASK) for s in (1, -1) for _, ff in branch(I(2), s)]
assert ANS not in r1
print('ABLATION 17 비 8: 필요(1로 바꾸면 k = 2(k=0은 Q=R), 조건을 만족시키는 f(2) =', r1, ')')

# ---------- 7) 원문 J46
ko = sp.solve(sp.Eq(sp.integrate(3*(x + 2)*(x - k), (x, -2, 0)), 0), k); assert ko == [R(-2, 3)]
fo = sp.integrate(sp.expand(3*(x + 2)*(x + R(2, 3))), x)
co = sp.solve(sp.Eq(fo.subs(x, -2) + c, 2), c)[0]
assert (fo + co).subs(x, R(-2, 3)) == R(22, 27)
print('원문 J46: k = -2/3, 극솟값 22/27 (원문 정답 ⑤)')
print('ALL OK')
