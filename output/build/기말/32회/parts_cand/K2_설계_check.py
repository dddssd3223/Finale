# -*- coding: utf-8 -*-
# 32회 17번 K2 설계안 확인(스크래치). 원문 M36. 실행: python3 parts_cand/K2_설계_check.py
import sympy as sp, numpy as np
x, r = sp.symbols('x r', real=True)
S, Q = -2, -1          # (가): f'(S)=0, f(x)=f(Q)
ANS = 8                # 3(p+1)^2

def F(rr):             # f'(x)=4x(x-S)(x-r) 인 f=x^4+ax^3+bx^2 전부(매개변수 r)
    return sp.expand(x**4 - sp.Rational(4, 3)*(S + rr)*x**3 + 2*S*rr*x**2)

def info(rr):
    c = float(rr)
    co = [1.0, -4/3*(S + c), 2*S*c, 0.0, 0.0]
    h = np.polyval(co, Q); co2 = co[:]; co2[-1] = -h
    re = sorted(t.real for t in np.roots(co2) if abs(t.imag) < 1e-5)
    dr = []
    for t in re:
        if not dr or abs(t - dr[-1]) > 1e-4: dr.append(t)
    cross = [t for t in dr if (np.polyval(co2, t-1e-3) < 0) != (np.polyval(co2, t+1e-3) < 0)]
    p = max(cross)                      # x>=k 에서 늘 f>=f(Q) 인 k의 최솟값
    return dict(r=c, n=len(dr), roots=dr, fq=h, fs=np.polyval(co, S), p=p, val=3*(p+1)**2)

# 1) (가)를 만족시키는 f 전부: f-f(Q)가 중근을 갖는 r(판별식) 가운데 서로 다른 실근이 정확히 3개인 것
g = sp.Poly(F(r) - F(r).subs(x, Q), x)
disc = sp.Poly(sp.discriminant(g, x), r)
cands = sorted(set(sp.real_roots(disc)), key=float)
table = []
for c in cands:
    d = info(c); d['sym'] = sp.radsimp(c); table.append(d)
    print('r=%-14s n=%d roots=%s f(-1)=%.4f f(-2)=%.4f p=%.4f 3(p+1)^2=%.4f (나)=%s' % (
        d['sym'], d['n'], [round(t, 4) for t in d['roots']], d['fq'], d['fs'], d['p'], d['val'], d['fq'] < d['fs'] - 1e-9))
ga = [d for d in table if d['n'] == 3]
assert len(ga) == 5, '(가)만으로 남는 함수는 다섯'
na = [d for d in ga if d['fq'] < d['fs'] - 1e-9]
assert len(na) == 1 and abs(na[0]['val'] - ANS) < 1e-9, '정답·유일성'
print('UNIQUE r =', na[0]['sym'], ' 3(p+1)^2 =', round(na[0]['val'], 9))

# 2) 정답 함수의 식(정확): f-f(-1)=(x-r)^2(x+1)(x-v), r=-1-√6, v=(2√6-3)/3
R = -1 - sp.sqrt(6); V = (2*sp.sqrt(6) - 3)/3
f = F(R)
assert sp.simplify(sp.expand(f - f.subs(x, Q) - (x - R)**2*(x + 1)*(x - V))) == 0
assert sp.simplify(sp.diff(f, x).subs(x, S)) == 0
assert sp.simplify(3*(V + 1)**2 - ANS) == 0
assert sp.simplify(f.subs(x, S) - f.subs(x, Q)) > 0          # (나)
print('a =', sp.simplify(sp.Poly(f, x).coeff_monomial(x**3)), ' b =', sp.simplify(sp.Poly(f, x).coeff_monomial(x**2)))
# r의 방정식: x항 0 + f'(-2)=0  →  (r+2)(r^2+2r-5)=0,  직접 f(r)=f(-1) → (r+1)^2(r^2+2r-5)=0
v = sp.symbols('v')
e = sp.expand((x - r)**2*(x + 1)*(x - v)); P = sp.Poly(e, x)
vs = sp.solve(P.coeff_monomial(x), v)[0]
A, B = P.coeff_monomial(x**3), P.coeff_monomial(x**2)
print('v =', sp.simplify(vs), ' | f\'(-2)=0 :', sp.factor(sp.together((4*S**3 + 3*A*S**2 + 2*B*S).subs(v, vs))))
print('f(r)-f(-1) =', sp.factor(F(r).subs(x, r) - F(r).subs(x, Q)))

# 3) 짐작·습관 → 값 (모두 정답 8과 달라야 한다. 이중 실수 경로만 따로 기록)
def val_p(p): return sp.nsimplify(sp.simplify(3*(p + 1)**2))
guess = {
 'G1 원문 꼴(주어진 점 x=-1이 중근·극점, f=x^2(x+2)^2, 대칭 짐작도 같음)': val_p(sp.sqrt(2) - 1),
 'G2 x=-2(주어진 극점)에서 중근: 경계 등호 f(-1)=f(-2)': val_p(sp.Rational(1, 2)),
 'G3 x=0에서 중근(f(-1)=0), p=-1': val_p(-1),
 'G4 양수 근 r=-1+√6을 고름, 해집합 바르게 읽음 p=-1': val_p(-1),
 'G5 접점부터라고 봄 p=r(=-1±√6)': val_p(-1 + sp.sqrt(6)),
 'G6 근호 정리 실수 √24→√6, p=(-3+√6)/3': val_p((-3 + sp.sqrt(6))/3),
 'G7 방향을 거꾸로 읽어 작은 교점 p=-1': val_p(-1),
}
for k, t in guess.items():
    print(k, '→', t, '(선지 ' + ('있음' if t in (10, 8, 6, 4, 2) else '밖') + ')')
    assert t != ANS
# 정수 짐작: r=-3(원문 거울상), r=-4 → (가)의 세 실근이 안 됨
for rr in (-3, -4, 1, 2):
    d = info(rr); print('정수 r=%d: 실근 %d개, (나) %s' % (rr, d['n'], d['fq'] < d['fs'])); assert d['n'] != 3
# 선지 역대입: 선지 c → p=-1+sqrt(c/3) 를 f(p)=f(-1), f'(-2)=0 에 넣어 a,b 를 정한 뒤 세 실근·(나)를 다시 검사해야 함(무리수 계산 다섯 번)
a_, b_ = sp.symbols('a b')
for cchoice in (10, 8, 6, 4, 2):
    pp = -1 + sp.sqrt(sp.Rational(cchoice, 3))
    fx = x**4 + a_*x**3 + b_*x**2
    sol = sp.solve([sp.diff(fx, x).subs(x, S), fx.subs(x, pp) - fx.subs(x, Q)], [a_, b_], dict=True)[0]
    rr = float(-sol[b_]/4); d = info(rr)
    ok = d['n'] == 3 and d['fq'] < d['fs'] and abs(d['p'] - float(pp)) < 1e-7
    print('역대입 선지', cchoice, '→ r=%.4f 실근 %d개 (나)%s p일치 %s' % (rr, d['n'], d['fq'] < d['fs'], abs(d['p'] - float(pp)) < 1e-7), '→', '성립' if ok else '탈락')
    assert ok == (cchoice == ANS)
# [기록] 이중 실수: 양수 근 r=-1+√6 을 고르고, 해집합도 잘못 읽어 '나머지 교점'을 답하면 8(켤레라 같은 값)
print('[기록] 이중 실수 값:', val_p((-3 - 2*sp.sqrt(6))/3))

# 4) 조건 빼 보기
print('ABLATION (나): 필요 — (가)만으로 값', sorted(set(round(d['val'], 4) for d in ga)))
print("ABLATION (가)의 '세 실근': 필요 — f'(-2)=0, (나)만으로는 r이 정해지지 않음(예 r=-3, -4 모두 (나) 성립)")
print("ABLATION (가)의 f'(-2)=0: 필요 — 없으면 a, b 두 문자에 식이 하나")
# 5) 가까운 원문·N제의 핵심 방정식이 그대로 나오지 않음
orig = sp.expand(x**4 - sp.Rational(20, 3)*x**3 + 12*x**2)        # M36 원문
n218 = sp.expand(x**4 - sp.Rational(32, 3)*x**3 + 30*x**2)        # N제 218
n217 = sp.expand(x**4 - sp.Rational(25, 4)*x**3 + sp.Rational(43, 4)*x**2)  # N제 217 둘째 함수
for nm, gfun in (('M36', orig), ('N218', n218), ('N217b', n217)):
    for sgn in (1, -1):
        assert sp.simplify(f - gfun.subs(x, sgn*x)) != 0
print('원문·N제 함수(거울상 포함)와 다름')
print('ALL OK')
