# -*- coding: utf-8 -*-
# 32회 17번 K2 설계안 확인(스크래치). 원문 M36. 실행: python3 parts_cand/K2_설계_check.py (32회 폴더에서)
import sympy as sp, numpy as np
x, r = sp.symbols('x r', real=True)
S, Q = 2, 1            # (가): f'(S)=0, f(x)=f(Q) 가 서로 다른 세 실근
ANS = 6                # (p-1)^2
CHOICES = (8, 6, 4, 2, 0)

def F(rr):             # f'(x)=4x(x-S)(x-r) 인 f=x^4+ax^3+bx^2 전부(매개변수 r; a=-4(S+r)/3, b=2Sr)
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
    p = max(dr)                         # x>k 에서 늘 f>f(Q) 인 k의 최솟값 = f(x)=f(Q)의 가장 큰 실근(접점 포함)
    p_ge = max(cross)                   # 부등호를 >= 로 읽었을 때(원문 꼴)의 끝
    return dict(r=c, n=len(dr), roots=dr, fq=h, fs=np.polyval(co, S), p=p, val=(p-1)**2, p_ge=p_ge)

# 1) (가)를 만족시키는 f 전부: f-f(Q)가 중근을 갖는 r(판별식의 실근) 가운데 서로 다른 실근이 정확히 3개
g = sp.Poly(F(r) - F(r).subs(x, Q), x)
disc = sp.Poly(sp.discriminant(g, x), r)
cands = sorted(set(sp.real_roots(disc)), key=float)
table = []
for c in cands:
    d = info(c); d['sym'] = sp.radsimp(c); table.append(d)
    print('r=%-13s 실근 %d개 %s f(1)=%.4f f(2)=%.4f p=%.4f (p-1)^2=%.4f (나) %s' % (
        d['sym'], d['n'], [round(float(t), 4) for t in d['roots']], d['fq'], d['fs'], d['p'], d['val'], d['fq'] < d['fs'] - 1e-9))
ga = [d for d in table if d['n'] == 3]
assert len(ga) == 5, '(가)만으로 남는 함수는 다섯(중근 자리 0, 1, 2, r 둘)'
na = [d for d in ga if d['fq'] < d['fs'] - 1e-9]
assert len(na) == 1 and abs(na[0]['val'] - ANS) < 1e-5, '정답·유일성'
print('UNIQUE r =', na[0]['sym'], ' (p-1)^2 =', round(na[0]['val'], 9))

# 2) 정답 함수(정확): f-f(1)=(x-r)^2(x-1)(x-v), r=1+√6, v=(3-2√6)/3, p=r
R = 1 + sp.sqrt(6); V = (3 - 2*sp.sqrt(6))/3
f = F(R)
assert sp.simplify(sp.expand(f - f.subs(x, Q) - (x - R)**2*(x - 1)*(x - V))) == 0
assert sp.simplify(sp.diff(f, x).subs(x, S)) == 0
assert sp.simplify(f.subs(x, S) - f.subs(x, Q)) > 0 and V < 1 < R          # (나), 근의 배치
assert sp.simplify((R - 1)**2 - ANS) == 0 and ANS == CHOICES[1]
print('a =', sp.simplify(sp.Poly(f, x).coeff_monomial(x**3)), ' b =', sp.simplify(sp.Poly(f, x).coeff_monomial(x**2)))
print('f(r)-f(1) =', sp.factor(F(r).subs(x, r) - F(r).subs(x, Q)))      # -(r-1)^2 (r^2-2r-5)/3
v = sp.symbols('v')
P = sp.Poly(sp.expand((x - r)**2*(x - 1)*(x - v)), x)
vs = sp.solve(P.coeff_monomial(x), v)[0]
A, B = P.coeff_monomial(x**3), P.coeff_monomial(x**2)
print("x항 0: v =", sp.simplify(vs), " | f'(2)=0 :", sp.factor(sp.together((4*S**3 + 3*A*S**2 + 2*B*S).subs(v, vs))))

# 3) 짐작·습관 → 값 (모두 정답 6과 달라야 한다)
def val(p): return sp.nsimplify(sp.simplify((p - 1)**2))
guess = [
 ('G1 원문 꼴: 주어진 점 x=1이 중근(극점), f=x^2(x-2)^2 (대칭 짐작도 같음), p=1+√2', val(1 + sp.sqrt(2))),
 ('G2 접점을 못 봄·부등호를 ≥로 읽음(원문 습관): x>1이면 된다, p=1', val(1)),
 ('G3 원문 함수(극점 0,2,3)를 그대로 넣고 극점 3을 답함', val(3)),
 ('G4 경계 등호 f(1)=f(2): x=2에서 중근, p=2', val(2)),
 ('G5 x=0에서 중근(f(1)=0), f=x^2(x-1)(x-5/2), p=5/2', val(sp.Rational(5, 2))),
 ('G6 음의 근 r=1-√6을 고르고 바르게 읽음, p=(3+2√6)/3', val((3 + 2*sp.sqrt(6))/3)),
 ('G7 나머지 교점 v=(3-2√6)/3을 답함', val(V)),
 ('G8 정수 짐작 r=4 (f=x^2(x-4)^2)에서 가장 큰 근 2+√7', val(2 + sp.sqrt(7))),
 ('G9 큰 쪽 찍기', 8), ('G10 작은 쪽 찍기', 0),
]
for k, t in guess:
    print(k, '→', t, '(선지 ' + ('있음' if t in CHOICES else '밖') + ')'); assert t != ANS
for rr in (3, 4, -1, -2):          # 정수 짐작한 극점: (가)의 세 실근이 되지 않음
    d = info(rr); print('정수 r=%d: 실근 %d개, (나) %s, 그대로 밀면 (p-1)^2=%.4f' % (rr, d['n'], d['fq'] < d['fs'], d['val'])); assert d['n'] != 3 and abs(d['val'] - ANS) > 1e-6
# 선지 역대입: 선지 c 에서 p=1±√c 만 알 뿐, p가 접점인지 교점인지 모르면 a,b 를 세울 수 없다. 교점으로 두고 넣어 본 경우:
a_, b_ = sp.symbols('a b')
for cc in CHOICES:
    for sg in (1, -1):
        pp = 1 + sg*sp.sqrt(cc)
        if pp == 1: continue
        fx = x**4 + a_*x**3 + b_*x**2
        sol = sp.solve([sp.diff(fx, x).subs(x, S), fx.subs(x, pp) - fx.subs(x, Q)], [a_, b_], dict=True)
        if not sol: continue
        d = info(float(-sol[0][b_]/(2*S)) if False else float(sol[0][b_]/(2*S)))
        ok = d['n'] == 3 and d['fq'] < d['fs'] - 1e-9 and abs(d['p'] - float(pp)) < 1e-6
        print('역대입 c=%d p=%s → r=%.4f 실근 %d개 (나) %s → %s' % (cc, pp, d['r'], d['n'], d['fq'] < d['fs'], '성립' if ok else '탈락'))
        assert ok == (cc == ANS and sg == 1)
print('[기록] 이중 실수: 음의 근 r=1-√6을 고르고도 접점을 답하면', val(1 - sp.sqrt(6)), '(켤레라 같은 값)')

# 4) 조건 빼 보기
print('ABLATION (나): 필요 — (가)만으로 (p-1)^2 =', sorted(set(sp.nsimplify(round(d['val'], 6), rational=True) for d in ga)))
print("ABLATION (가) '세 실근': 필요 — f'(2)=0, (나)만으로는 r>… 의 r이 정해지지 않음(r=3, 4 모두 (나) 성립)")
print("ABLATION (가) f'(2)=0: 필요 — 없으면 a, b 두 문자에 식 하나")
print('ABLATION 부등호 >: ≥ 로 바꾸면 p=1 (값 0) — 답이 달라짐')
assert abs(na[0]['p_ge'] - 1) < 1e-6
# 5) 가까운 원문·N제의 함수가 그대로 나오지 않음
near = {'M36 원문': x**4 - sp.Rational(20, 3)*x**3 + 12*x**2, 'N제 218': x**4 - sp.Rational(32, 3)*x**3 + 30*x**2,
        'N제 217 둘째': x**4 - sp.Rational(25, 4)*x**3 + sp.Rational(43, 4)*x**2, 'N제 214(옮긴 꼴)': sp.expand(((x-1)**2*(x**2 - sp.Rational(22,3)*(x-1) ))) }
for nm, gf in near.items():
    for sgn in (1, -1):
        assert sp.simplify(f - sp.expand(gf).subs(x, sgn*x)) != 0
print('원문·N제 함수(거울상 포함)와 다름'); print('ALL OK')
