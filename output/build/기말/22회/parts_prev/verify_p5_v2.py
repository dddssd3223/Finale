# -*- coding: utf-8 -*-
# 17번 후보 A17 (I47 재출제 · 수정 1회차: 최고차항 4인 삼차 f, g=f+∫_0^x(x-t)f'(t)dt, g(0)=-9,
#  (가) g'-f' 의 극솟값 0, (나) g가 x=-3/2에서 극소, g(2)) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
x, t, p, q, r, m, n = sp.symbols('x t p q r m n', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
LC, X0, G0, XM = 4, 2, -9, R(-3, 2)

f = LC*x**3 + p*x**2 + q*x + r
fp = sp.diff(f, x)
g = sp.expand(f + sp.integrate((x - t)*fp.subs(x, t), (t, 0, x)))
gp = sp.diff(g, x)
F = f - r
assert sp.expand(gp - (fp + f - f.subs(x, 0))) == 0                    # g'=f'+f-f(0)
assert sp.expand(gp - fp - F) == 0                                      # g'-f'=f-f(0): (가)가 말하는 함수
assert sp.expand(g.subs(x, 0) - r) == 0                                 # g(0)=f(0)
assert sp.expand(g - f - sp.integrate(F.subs(x, t), (t, 0, x))) == 0    # g-f=∫_0^x F
print("g'-f'=f-f(0), g(0)=f(0), g-f=∫_0^x(f-f(0))")

def ext(pv, qv):
    """F=f-f(0) 의 (극댓값, 극솟값). 극값이 없으면 None"""
    Fx = F.subs({p: pv, q: qv})
    rts = sorted(set(sp.real_roots(sp.Poly(sp.diff(Fx, x), x))))
    if len(rts) < 2: return None
    return sp.simplify(Fx.subs(x, rts[0])), sp.simplify(Fx.subs(x, rts[-1]))   # 최고차항 양수: 작은 쪽 극대, 큰 쪽 극소

def kind(pv, qv, x0=XM):
    """g의 x0에서의 상태: '극대'·'극소'·'극값 아님'·None(g'(x0)≠0)"""
    d = sp.expand(gp.subs({p: pv, q: qv, r: G0}))
    if sp.simplify(d.subs(x, x0)) != 0: return None
    k, e = 0, d
    while sp.simplify(e.subs(x, x0)) == 0: k += 1; e = sp.diff(e, x)
    if k % 2 == 0: return '극값 아님'
    return '극대' if sp.simplify(e.subs(x, x0)) < 0 else '극소'

def Q(pv, qv, X=X0, rv=G0): return sp.simplify(g.subs({p: pv, q: qv, r: rv, x: X}))

# ---------- 후보 전수: F 가 극값 0 을 갖는다(겹친 근 m) + g'(-3/2)=0
S = sp.solve([F.subs(x, m), sp.diff(F, x).subs(x, m), gp.subs(x, XM)], [p, q, m], dict=True)
S = sorted(S, key=lambda s: s[m])
assert [(s[m], s[p], s[q]) for s in S] == [(R(-3, 2), 12, 9), (0, 18, 0), (R(9, 2), -36, 81)], S
rows = {}
for s, nm in zip(S, 'BAC'):
    pv, qv = s[p], s[q]
    rows[nm] = dict(m=s[m], p=pv, q=qv, F=sp.factor(F.subs({p: pv, q: qv})), ext=ext(pv, qv), kind=kind(pv, qv), val=Q(pv, qv),
                    gp=sp.factor(gp.subs({p: pv, q: qv, r: G0})))
    print('%s (겹친 근 %s): F=%s · F의 (극댓값, 극솟값)=%s · g\'=%s · g는 x=-3/2에서 %s · g(2)=%s'
          % (nm, s[m], rows[nm]['F'], rows[nm]['ext'], rows[nm]['gp'], rows[nm]['kind'], rows[nm]['val']))
A, B, C = rows['A'], rows['B'], rows['C']
# A: 꼴 (i) F=2x^2(2x+9) (b=-9/2<0, (가) 만족) · g는 극대 → (나) 탈락
assert A['ext'][1] == 0 and A['kind'] == '극대' and A['val'] == 159
# B: 꼴 (ii) a=-3/2 : 0은 F의 극댓값(극솟값은 음수) → (가) 탈락, g도 극대 → (나)도 탈락
assert B['ext'][0] == 0 and B['ext'][1] < 0 and B['kind'] == '극대' and B['val'] == 155
# C: 꼴 (ii) a=9/2 : (가) 만족, g는 극소
assert C['ext'][1] == 0 and C['kind'] == '극소' and C['val'] == 123
ok = [k for k, v in rows.items() if v['ext'][1] == 0 and v['kind'] == '극소']
assert ok == ['C']
PV, QV = C['p'], C['q']
fsol = sp.expand(f.subs({p: PV, q: QV, r: G0})); gsol = sp.expand(g.subs({p: PV, q: QV, r: G0}))
assert sp.expand(fsol - (x*(2*x - 9)**2 - 9)) == 0
assert sp.expand(sp.diff(gsol, x) - (2*x - 9)*(2*x + 3)*(x - 3)) == 0
assert sp.expand(gp.subs({p: A['p'], q: A['q'], r: G0}) - 2*x*(2*x + 3)*(x + 6)) == 0
ANS = Q(PV, QV); assert ANS == 123
assert fsol.subs(x, X0) == 41 and sp.integrate((fsol + 9).subs(x, t), (t, 0, X0)) == 82
assert sp.integrate(sp.diff(gsol, x), (x, 0, X0)) == 132                 # 다른 길: g(2)=g(0)+∫_0^2 g'

# 독립 확인(꼴을 쓰지 않고): 일반형에서 g'(-3/2)=0 으로 q 소거 → 'F 와 F' 의 공통근' 종결식으로 p 전수
qe = sp.solve(gp.subs(x, XM), q)[0]
res = sp.factor(sp.resultant(sp.cancel(F.subs(q, qe)/x), sp.diff(F, x).subs(q, qe), x))     # x=0 이 단순근인 경우
res0 = sp.factor(sp.diff(F, x).subs(q, qe).subs(x, 0))                                       # x=0 이 겹친 근인 경우
ps = sorted(set(sp.solve(res, p)) | set(sp.solve(res0, p)))
assert ps == [-36, 12, 18], ps
print('종결식 전수: p ∈', ps, '→ 후보는 A, B, C 셋뿐')

# sol 의 인수 꼴
a, b = sp.symbols('a b', real=True)
FA = 4*x*(x - a)**2; FB = 4*x**2*(x - b)
assert sp.expand(FA + sp.diff(FA, x) - 4*(x - a)*(x**2 + (3 - a)*x - a)) == 0
assert sp.expand(FB + sp.diff(FB, x) - 4*x*(x**2 + (3 - b)*x - 2*b)) == 0
assert sorted(sp.solve((FA + sp.diff(FA, x)).subs(x, XM), a)) == [R(-3, 2), R(9, 2)]
assert sp.solve((FB + sp.diff(FB, x)).subs(x, XM), b) == [R(-9, 2)]
assert sp.expand((FB + sp.diff(FB, x)).subs(x, XM) - 4*XM*(-R(9, 4) - b/2)) == 0
assert sp.expand((x**2 + (3 - a)*x - a).subs(x, XM) - (a/2 - R(9, 4))) == 0
assert sp.expand((FB + sp.diff(FB, x)).subs(x, XM) - 3*(b + R(9, 2))) == 0                 # sol: g'(-3/2)=3(b+9/2)
assert sp.expand((FA + sp.diff(FA, x)).subs(x, XM) + R(1, 2)*(2*a + 3)*(2*a - 9)) == 0   # sol: g'(-3/2)=-(2a+3)(2a-9)/2

# 격자 전수(독립 확인): (가)의 두 꼴 가운데 g가 x=-3/2에서 극소인 것
hits = []
for av in [R(j, 12) for j in range(1, 121)]:                             # F=4x(x-a)^2, a>0
    pv, qv = -8*av, 4*av**2
    assert ext(pv, qv)[1] == 0
    if kind(pv, qv) == '극소': hits.append(('a', av))
for bv in [R(-j, 12) for j in range(1, 121)]:                            # F=4x^2(x-b), b<0
    pv, qv = -4*bv, 0
    assert ext(pv, qv)[1] == 0
    if kind(pv, qv) == '극소': hits.append(('b', bv))
assert hits == [('a', R(9, 2))], hits
print('격자 확인: (가)의 두 꼴 가운데 (나)를 만족하는 것은 F=x(2x-9)^2 뿐')

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 3
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert ANS not in (LC, G0, X0, XM, 41, 82, 50, 132, 0, 9)                # 본문 수·풀이 중간값과 다름
print('선지', [int(c) for c in ch], '정답 ③', ANS)

# ---------- 갈래 값·오답 경로
habit = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x))).subs({p: pv, q: qv, r: G0, x: X0})          # -xf(0) 누락
sign = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x)) + x*r).subs({p: pv, q: qv, r: G0, x: X0})   # 부호 실수
assert sign(PV, QV) == 87 == ch[0]
assert habit(PV, QV) == 105 == ch[1]
assert habit(A['p'], A['q']) == 141 == ch[3]
assert A['val'] == 159 == ch[4]
assert Fraction(int(B['val'])) not in ch
print('갈래 값: 꼴 (ii) a=9/2 → 123(정답) · 꼴 (i) b=-9/2 → 159(⑤) · ⑤+습관 141(④) · 습관(-xf(0) 누락) 105(②) · 부호 실수 87(①) · a=-3/2 → 155(선지에 없음)')

# ---------- 우회로 여섯 가지
va = sp.expand(Q(-8*a, 4*a**2)); vb = sp.expand(Q(-4*b, 0))
print('꼴 (ii) g(2) =', va, '(a>0) · 꼴 (i) g(2) =', vb, '(b<0)')
# ① 정수 짐작: (가)만으로 a>0 또는 b<0 → 첫 정수 a=1, b=-1 의 값은 정답이 아니고, 정답의 a 는 정수가 아니다
assert va.subs(a, 1) != ANS and vb.subs(b, -1) != ANS and all(va.subs(a, k) != ANS for k in range(1, 30))
# ② 범위 논법: (가)만으로는 꼴 (ii)의 값이 최솟값 -49/9 이상의 모든 수 → 선지 다섯이 모두 들어간다
vmin = va.subs(a, sp.solve(sp.diff(va, a), a)[0]); assert vmin == R(-49, 9) and vmin < ch[0]
for c in ch: assert any(z.is_real and z > 0 for z in sp.solve(va - int(c), a))
# ③ 구간 끝 일치: 묻는 점 2 는 조건의 점(0, -3/2)·f의 극값점(3/2, 9/2)·g의 극값점(-3/2, 3, 9/2)과 다르고,
#    탈락 갈래의 f·g 극값점(-3, 0 / -6, -3/2, 0)과도 다르다
fx = [z for z in sp.solve(sp.diff(fsol, x), x)]; gx = [z for z in sp.solve(sp.diff(gsol, x), x)]
assert sorted(fx) == [R(3, 2), R(9, 2)] and sorted(gx) == [R(-3, 2), 3, R(9, 2)]
assert X0 not in [0, XM] + fx + gx + [-3, -6]
# ④ 선지 소거: (가)+g'(-3/2)=0 으로 남는 두 후보(꼴 (i) b=-9/2, 꼴 (ii) a=9/2)의 값 159, 123 이 모두 선지
assert Fraction(int(A['val'])) in ch and Fraction(int(C['val'])) in ch
# ⑤ 선지 역대입: 선지 값마다 꼴 (ii)는 a 의 이차방정식, 꼴 (i)는 b 의 일차방정식 → 값마다 (나)를 그대로 검사해야 한다
for c in ch:
    assert len([z for z in sp.solve(va - int(c), a) if z.is_real and z > 0]) >= 1
    assert len([z for z in sp.solve(vb - int(c), b) if z < 0]) == 1
# ⑥ 첫 갈래 정답 금지: 먼저 잡는 꼴 (i)(0이 극소인 점, b 의 일차식)은 ⑤, 꼴 (ii)에서 먼저 보이는 a=-3/2 는 (가)·(나) 모두 탈락
assert A['val'] != ANS and B['val'] != ANS and A['kind'] == B['kind'] == '극대'
print('우회로: 첫 정수 a=1·b=-1 은 정답 아님(정답의 a 는 9/2) · (가)만의 범위에 선지 다섯 모두 · 묻는 점 2 ≠ 조건 점·f, g 의 극값점 · 소거 후보 159, 123 모두 선지 · 역대입은 값마다 (나) 검사 · 첫 갈래(꼴 (i)) → ⑤')

# ---------- 원문 I47 확인
c1, c2 = sp.symbols('c1 c2')
fo = 4*x**3 + c1*x**2 + c2*x
go = sp.expand(fo + sp.integrate((x - t)*sp.diff(fo, x).subs(x, t), (t, 0, x)))
so = sp.solve([sp.expand(go - go.subs(x, -x)).coeff(x, k) for k in (1, 3)], [c1, c2], dict=True)[0]
assert sp.Poly(go, x).LC() == 1 and (fo + go).subs(so).subs(x, 1) == -19
print('원문 답 -19 확인')

# ---------- 조건 빼 보기
# (가) 빼기: g가 x=-3/2에서 극소인 한 덩어리
vals = set()
for pv in [R(j, 2) for j in range(-80, 81)]:
    qv = qe.subs(p, pv)
    if kind(pv, qv) == '극소': vals.add(Q(pv, qv))
assert len(vals) > 5
print("ABLATION 17 (가) 'g'-f' 의 극솟값 0': 필요((나)만으로는 g'(-3/2)=0 인 한 덩어리, g(2)가 여러 값)")
# (나) 빼기: a>0 또는 b<0 인 모든 꼴
assert len({va.subs(a, k) for k in (1, 2, 3)} | {vb.subs(b, -k) for k in (1, 2, 3)}) == 6
print("ABLATION 17 (나) 'g가 x=-3/2에서 극소': 필요(빼면 F=4x(x-a)^2 (a>0), 4x^2(x-b) (b<0)가 모두 남아 값이 여럿)")
# (나)의 '극소'를 '극값'으로: 꼴 (i) b=-9/2, 꼴 (ii) a=9/2 두 갈래 ; '극대'로: 꼴 (i)이 답(159)
both = [k for k, v in rows.items() if v['ext'][1] == 0]
assert both == ['A', 'C'] and {A['val'], C['val']} == {159, 123}
assert [k for k, v in rows.items() if v['ext'][1] == 0 and v['kind'] == '극대'] == ['A']
print("ABLATION 17 (나)의 '극솟값': 필요('극값'이면 두 꼴이 모두 남아 값 159, 123 · '극댓값'이면 답이 159로 바뀜)")
# (가)의 '극솟값'을 '극댓값'으로: 0이 F의 극댓값인 후보는 B 뿐이고 B 는 g가 극대 → 해 없음
assert [k for k, v in rows.items() if v['ext'][0] == 0 and v['kind'] == '극소'] == []
print("ABLATION 17 (가)의 '극솟값'을 '극댓값'으로: 해가 없어짐(0이 극댓값인 후보 a=-3/2 는 g가 극대). 부호 조건 a>0 은 a=-3/2 를 바로 버리는 데 쓰이고, (나)의 판정으로도 같은 후보가 버려진다")
# g(0)=-9 빼기: f(0) 이 자유 → g(2) 가 f(0) 만큼 달라짐
rr = sp.symbols('rr')
assert sp.diff(g.subs({p: PV, q: QV, r: rr, x: X0}), rr) == 1
print("ABLATION 17 'g(0)=-9': 필요((가)(나)는 f-f(0) 만 정하고 f(0) 은 정하지 않음 → g(2)=f(0)+132)")
# 최고차항의 계수 4 빼기(계수 k): 값이 k 에 따라 달라짐
kk = sp.symbols('kk')
Fk = kk*x*(x - R(9, 2))**2
assert sp.expand(sp.diff(Fk, x) + Fk).subs(x, XM) == 0
assert sp.diff((G0 + Fk + sp.integrate(Fk.subs(x, t), (t, 0, x))).subs(x, X0), kk) != 0
print("ABLATION 17 '최고차항의 계수 4': 필요(a=9/2 는 계수와 무관하게 정해지고 g(2)는 계수에 비례해 달라짐)")
print('ALL OK')
