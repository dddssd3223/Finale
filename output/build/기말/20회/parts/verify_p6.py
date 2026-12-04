# -*- coding: utf-8 -*-
# A18 2판 (20회 18번 후보, 원문 J33, db_ref 'J33 킬러 설계A') 검증
# 원문 풀이 · (a, k) 전수 조사 · 정답 유일 · 선지 등차 · 갈래별 값 · 습관 풀이(우회로) 점검 · 오답 경로 · 조건 빼 보기 · 형식
import os, re, sys, math
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, k = sp.symbols('x a k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'J33' and it['ans'] == 3 and it['db_ref'] == 'J33 킬러 설계A'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}          # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and 'bogi' not in it and 'after' not in it
assert '값은?' in it['body'] and it['body'].startswith('두 상수') and '실수 전체의 집합에서 연속인 함수' in it['body'] and it['body'].rstrip().endswith('값은?')
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '이러한', '이와 같은', '<img', '<br', '<div', '가능한 모든', '값의 합', '개수', '실근', '넓이', '최댓값', '최솟값'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
plain = lambda s: re.sub(r'<[^>]+>', '', s)
assert len(plain(full)) >= 0.9*len(plain(F.I['J33'][0])), (len(plain(full)), len(plain(F.I['J33'][0])))

# ---------- 원문 J33 ----------
po = -x**2 + a*x
ao = sp.solve(sp.Eq(po.subs(x, 1), po.subs(x, -1) + 4), a); assert ao == [2]
po = po.subs(a, 2)
left = sp.expand(po.subs(x, x + 2) - 4); right = sp.expand(po.subs(x, x - 2) + 4)      # [-3,-1), [1,3)
Ao = -sp.integrate(left, (x, -2, -1)) - sp.integrate(po, (x, -1, 0))
Bo = sp.integrate(po, (x, 0, 1)) + sp.integrate(right, (x, 1, 3))
assert (Ao, Bo, Ao + Bo) == (R(14, 3), 8, R(38, 3)) and F.I['J33'][2] == '②' and F.I['J33'][1][1] == r'\dfrac{38}3'
print('원문 J33: a=2, A=14/3, B=8, A+B=38/3 (②) OK')

# ---------- 변형 (2판) ----------
QB, BB, CC, V = -3, 9, 10, 50                                              # 기본식 -3x^2+ax+9, 이동식 상수 10, (나)의 값 50
assert 'f(x)=-3x^2+ax+9' in it['body'] and 'f(x)=kf(x-2)+10' in it['body'] and r'\int_{-2}^{2} f(x)' in it['body']
assert r'\int_{-3}^{5} f(x)\,dx=50' in it['cond'][1][1] and r'열린구간 \((-3,\,-1)\)에서 극솟값을 갖는다' in it['cond'][0][1]
def pieces(c=CC, q=QB, b=BB, lo=-2, hi=3):
    p = q*x**2 + a*x + b
    P = {0: p}
    for n in range(1, hi + 1): P[n] = sp.expand(k*P[n - 1].subs(x, x - 2) + c)
    for n in range(-1, lo - 1, -1): P[n] = sp.together((P[n + 1].subs(x, x + 2) - c)/k)
    return P
P = pieces()
I = {n: sp.simplify(sp.integrate(P[n], (x, 2*n - 1, 2*n + 1))) for n in range(-1, 3)}
assert I[0] == 16 and all(not I[n].has(a) for n in I)                      # 조각의 정적분에 a가 없다
assert all(sp.simplify(I[n] - (k*I[n - 1] + 2*CC)) == 0 for n in (0, 1, 2)) and sp.simplify(I[-1] + 4/k) == 0
tot = sp.together(sum(I.values()))                                         # ∫_{-3}^{5} f
cub = sp.expand(sp.simplify((tot - V)*k/2))
assert sp.expand(cub - (8*k**3 + 18*k**2 + 3*k - 2)) == 0 and sp.expand(cub - (k + 2)*(2*k + 1)*(4*k - 1)) == 0
KS = sorted(sp.real_roots(sp.Poly(cub, k))); assert KS == [-2, R(-1, 2), R(1, 4)]
cont = sp.Eq(P[0].subs(x, 1), k*P[0].subs(x, -1) + CC)                     # x=1에서 연속
assert sp.expand((cont.lhs - cont.rhs) - ((k + 1)*a - (6*k + 4))) == 0
assert sp.solve(cont.subs(k, -1), a) == []                                 # k=-1이면 연속이 되는 a가 없다((나)의 근도 아니다)
from fractions import Fraction as Fr
def fval(t, kv, av, c=CC):
    """이동식으로 정의한 f(t) (정확한 유리수 계산, 조각 식 P와 독립)"""
    fr = lambda z: Fr(int(sp.Rational(z).p), int(sp.Rational(z).q))
    t, kv, av = fr(t), fr(kv), fr(av); n = int((t + 1)//2)
    u = t - 2*n; v = QB*u*u + av*u + BB
    for _ in range(abs(n)):
        v = kv*v + c if n > 0 else (v - c)/kv
    return sp.Rational(v.numerator, v.denominator)
def kind(kv, av):
    """열린구간 (-3,-1)에서의 모양: 촘촘한 점의 함숫값 비교 → '극소'/'극대'/'없음' (왼쪽 조각은 이차식 하나)"""
    N = 600; xs = [R(-3) + R(2*i, N) for i in range(1, N)]; ys = [fval(t, kv, av) for t in xs]
    mn = [xs[i] for i in range(1, len(xs) - 1) if ys[i - 1] > ys[i] < ys[i + 1]]
    mx = [xs[i] for i in range(1, len(xs) - 1) if ys[i - 1] < ys[i] > ys[i + 1]]
    return '극소' if mn else '극대' if mx else '없음'
def Q(kv, av):
    return (sp.integrate(P[-1].subs({a: av, k: kv}), (x, -2, -1)) + sp.integrate(P[0].subs(a, av), (x, -1, 1))
            + sp.integrate(P[1].subs({a: av, k: kv}), (x, 1, 2)))
def Qnum(kv, av, N=2000):                                                   # 독립 확인: fval로 중점 합
    h = R(4, N); return float(sum(fval(-2 + h*(i + R(1, 2)), kv, av) for i in range(N))*h)
cands = []
for kv in KS:
    av = sp.solve(cont.subs(k, kv), a)[0]
    for t in (-5, -3, -1, 1, 3, 5):                                        # 모든 이음점에서 연속(왼쪽에서 다가간 값과 함숫값)
        assert abs(float(fval(t, kv, av) - fval(t - R(1, 10**8), kv, av))) < 1e-4, t
    lp = sp.expand(P[-1].subs({a: av, k: kv}))                              # 왼쪽 조각 [-3,-1)의 식
    assert all(lp.subs(x, t) == fval(t, kv, av) for t in (R(-3), R(-5, 2), R(-11, 4), R(-2), R(-3, 2)))
    axis = sp.solve(sp.diff(lp, x), x)[0]; up = sp.Poly(lp, x).LC() > 0
    kd = kind(kv, av)
    assert (kd == '극소') == (up and -3 < axis < -1) and axis == -2 + av/6 and up == (kv < 0)
    cands.append((kv, av, axis, up, kd, Q(kv, av)))
    print(f'k={kv}, a={av}: 왼쪽 조각 {lp}, 축 x={axis}, 아래로 볼록 {up} → (-3,-1)에서 {kd}, ∫_-2^2 f = {Q(kv, av)}')
assert [(c[0], c[1], c[2], c[4], c[5]) for c in cands] == [(-2, 8, R(-2, 3), '없음', 17), (R(-1, 2), 2, R(-5, 3), '극소', R(49, 2)), (R(1, 4), R(22, 5), R(-19, 15), '극대', R(113, 4))]
sol = [c for c in cands if c[4] == '극소']; assert len(sol) == 1
kA, aA, _, _, _, ansv = sol[0]
assert (kA, aA, ansv) == (R(-1, 2), 2, R(49, 2)) and kA.q != 1               # 정답의 k는 정수가 아니다
assert abs(Qnum(kA, aA) - float(ansv)) < 1e-3
# 풀이에 적은 수치
assert sp.integrate(P[0].subs(a, aA), (x, 0, 1)) == 9 and sp.integrate(P[0].subs(a, aA), (x, -1, 0)) == 7
assert sp.integrate(P[-1].subs({a: aA, k: kA}), (x, -2, -1)) == 2 and sp.integrate(P[1].subs({a: aA, k: kA}), (x, 1, 2)) == R(13, 2)
assert sp.expand(P[-1].subs({a: aA, k: kA}) - (6*(x + 2)**2 - 4*(x + 2) + 2)) == 0 and sp.expand(6*(x + R(5, 3))**2 + R(4, 3) - P[-1].subs({a: aA, k: kA})) == 0
assert sp.expand(P[-1].subs({a: 8, k: -2}) - (R(3, 2)*(x + 2)**2 - 4*(x + 2) + R(1, 2))) == 0
assert sp.expand(P[-1].subs({a: R(22, 5), k: R(1, 4)}) - (-12*(x + 2)**2 + R(88, 5)*(x + 2) - 4)) == 0
assert sp.simplify(P[-1] - (-3*(x + 2)**2 + a*(x + 2) - 1)/k) == 0
assert [I[n].subs(k, kA) for n in (-1, 0, 1, 2)] == [8, 16, 12, 14]
aa = sp.solve(cont, a)[0]
assert sp.simplify(aa - (6*k + 4)/(k + 1)) == 0 and sp.simplify(aa - 6 + 2/(k + 1)) == 0      # k<0에서 -6<a<6 ⇔ -5/6<k<0
CH = [sp.nsimplify(v.replace(r'\dfrac{', '(').replace('}', ')/')) for v in it['choices']]
assert CH == [17, R(83, 4), R(49, 2), R(113, 4), 32]
assert CH[it['ans'] - 1] == ansv and it['ans'] == 3
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in (-1, 1, -3, 9, 2, 10, -2, 5, 50, 16, 8, 12, 14, 20, 7, R(13, 2), R(4, 3), R(-5, 3), R(22, 5), R(-1, 2), R(1, 4))   # 본문 수 · 풀이 중간값
for v17 in (4, R(9, 2)):                                                   # 17번(p5.py 2판)의 매개변수 값과 절댓값이 겹치지 않는다
    assert all(abs(c[1]) != v17 and abs(c[0]) != v17 for c in cands)
ns5 = {}; exec(open(os.path.join(HERE, 'p5.py')).read(), ns5)
assert not set(it['choices']) & set(ns5['ITEMS'][17]['choices'])
print('정답 유일: k =', kA, ', a =', aA, '→ ∫_-2^2 f =', ansv, '(선지', it['ans'], ')')

# ---------- 갈래별 값 · 오답 경로 ----------
assert CH.index(cands[0][5]) == 0 and CH.index(cands[2][5]) == 3            # k=-2 → ①, k=1/4 → ④
a1 = sp.solve(cont.subs(k, 1), a)[0]; assert a1 == 5 and Q(sp.Integer(1), a1) == 32 == CH[4] and tot.subs(k, 1) == 104   # 평행이동(k=1) → ⑤, (나)는 104
print('갈래: k=1/4(볼록 방향이 버림) → ④ / k=-2(꼭짓점 자리가 버림) → ① / k=-1/2 정답 ③ · 평행이동 k=1 → ⑤ · ② 채움')

# ---------- 습관 풀이(우회로) 점검 ----------
Qk = sp.simplify(Q(k, aa)); assert sp.expand(Qk - (5*k + 27)) == 0          # 연속을 쓰면 묻는 값은 5k+27
back = [sp.solve(sp.Eq(Qk, c), k)[0] for c in CH]; assert back == [-2, R(-5, 4), R(-1, 2), R(1, 4), 1]
assert sum(1 for b in back if cub.subs(k, b) == 0) == 3                     # 선지 역대입: 셋이 (나)를 만족 → 가려지지 않음
for kv in (R(-1, 2), R(-1, 3), R(-2, 3), R(-1, 4), R(-3, 4), R(-4, 5), R(-1, 100), R(-82, 100)):   # 연속+(가): -5/6<k<0
    assert kind(kv, aa.subs(k, kv)) == '극소', kv
for kv in (R(-84, 100), R(-9, 10), R(-3, 2), R(-2), R(-3), R(-10), R(1, 2), R(1), R(3)):
    assert kind(kv, aa.subs(k, kv)) != '극소', kv
guess = {kv: Qk.subs(k, kv) for kv in (R(-1, 3), R(-2, 3), R(-1, 4), R(-3, 4), R(-1, 5), R(-2, 5), R(-3, 5), R(-4, 5))}
assert not set(guess.values()) & set(CH) and Qk.subs(k, R(-1, 2)) == ansv   # 범위 안의 단순한 분수 중 -1/2만 선지 값(약점으로 적음)
assert [guess[kv] for kv in (R(-1, 3), R(-2, 3), R(-1, 4), R(-3, 4))] == [R(76, 3), R(71, 3), R(103, 4), R(93, 4)]
wrongeq = sp.expand((k*I[0] + 2*CC) + I[0] + I[1] + I[2] - V)               # 왼쪽 조각 정적분을 정방향 식으로 잘못 세움
assert sp.expand(wrongeq - 2*(8*k**2 + 26*k + 13)) == 0 and not sp.Poly(8*k**2 + 26*k + 13, k).ground_roots()
print('습관 풀이: k=1 → ⑤(나에 안 맞음) / 선지 역대입으로는 셋이 남음 / 연속+(가)는 -5/6<k<0(정수 없음, -1/2 짐작은 남음) / (나)의 정수 근 k=-2 → ① / 왼쪽 정적분을 정방향으로 세우면 유리근 없음')

# ---------- 조건 빼 보기 ----------
vals = sorted(c[5] for c in cands); assert vals == [17, R(49, 2), R(113, 4)]
print('ABLATION 18 (가): 필요(빼면 값이 셋:', vals, ')')
print('ABLATION 18 (나): 필요(빼면 -5/6<k<0인 k마다 값 5k+27이 다름, 예: k=-1/3 →', guess[R(-1, 3)], ')')
assert sp.diff(Q(kA, a), a) != 0
print('ABLATION 18 연속: 필요(빼면 a가 정해지지 않아 값이 a에 따라 달라짐)')
P9 = pieces(c=9); tot9 = sp.together(sum(sp.integrate(P9[n], (x, 2*n - 1, 2*n + 1)) for n in range(-1, 3)))
assert sorted(sp.real_roots(sp.Poly(sp.expand(sp.simplify((tot9 - V)*k)), k))) != KS
print('ABLATION 18 이동식의 상수 10: 필요(9로 바꾸면 (나)의 근이 달라짐)')
print('ALL OK')
