# -*- coding: utf-8 -*-
# A18 1판 (20회 18번 후보, 원문 J33, db_ref 'J33 킬러 설계A') 검증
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

# ---------- 변형 ----------
QB, BB, CC, V = -3, 2, 5, 20                                               # 기본식 -3x^2+ax+2, 이동식 상수 5, (나)의 값 20
assert 'f(x)=-3x^2+ax+2' in it['body'] and 'f(x)=kf(x-2)+5' in it['body'] and r'\int_0^2 f(x)' in it['body']
assert r'\int_{-1}^{7} f(x)\,dx=20' in it['cond'][1][1] and r'열린구간 \((-3,\,-1)\)에서 극솟값을 갖는다' in it['cond'][0][1]
def pieces(c=CC, q=QB, b=BB, lo=-2, hi=3):
    p = q*x**2 + a*x + b
    P = {0: p}
    for n in range(1, hi + 1): P[n] = sp.expand(k*P[n - 1].subs(x, x - 2) + c)
    for n in range(-1, lo - 1, -1): P[n] = sp.together((P[n + 1].subs(x, x + 2) - c)/k)
    return P
P = pieces()
I = {n: sp.expand(sp.integrate(P[n], (x, 2*n - 1, 2*n + 1))) for n in range(0, 4)}
assert I[0] == 2 and all(not I[n].has(a) for n in I)                       # 조각의 정적분에 a가 없다
assert all(sp.expand(I[n] - (k*I[n - 1] + 2*CC)) == 0 for n in (1, 2, 3))  # I_n = k I_{n-1} + 10
tot = sp.expand(sum(I.values()))
assert sp.expand(tot - V - 2*(k + 1)*(k + 2)*(k + 3)) == 0
KS = sorted(sp.real_roots(sp.Poly(tot - V, k))); assert KS == [-3, -2, -1]
cont = sp.Eq(P[0].subs(x, 1), k*P[0].subs(x, -1) + CC)                     # x=1에서 연속
assert sp.expand((cont.lhs - cont.rhs) - ((k + 1)*a - (6 - k))) == 0
def fval(t, kv, av, c=CC):
    """이동식으로 정의한 f(t) (정확한 유리수 계산)"""
    t = sp.nsimplify(t); n = int(sp.floor((t + 1)/2)); kv = sp.nsimplify(kv)
    v = P[0].subs({x: t - 2*n, a: av})
    for _ in range(abs(n)):
        v = kv*v + c if n > 0 else None
        if v is None: break
    if n < 0:
        v = P[0].subs({x: t - 2*n, a: av})
        for _ in range(-n): v = (v - c)/kv
    return sp.nsimplify(v)
def kind(kv, av):
    """열린구간 (-3,-1)에서의 모양: 촘촘한 점의 함숫값 비교 → '극소'/'극대'/'없음' (왼쪽 조각은 이차식 하나)"""
    N = 400; xs = [R(-3) + R(2*i, N) for i in range(1, N)]; ys = [fval(t, kv, av) for t in xs]
    mn = [xs[i] for i in range(1, len(xs) - 1) if ys[i - 1] > ys[i] < ys[i + 1]]
    mx = [xs[i] for i in range(1, len(xs) - 1) if ys[i - 1] < ys[i] > ys[i + 1]]
    return '극소' if mn else '극대' if mx else '없음'
def Q(kv, av): return sp.integrate(P[0].subs(a, av), (x, 0, 1)) + sp.integrate(P[1].subs({a: av, k: kv}), (x, 1, 2))
cands = []
for kv in KS:
    s = sp.solve(cont.subs(k, kv), a)
    if not s: print(f'k={kv}: 연속이 되는 a 없음'); assert kv == -1; continue
    av = s[0]
    for t in (-5, -3, -1, 1, 3, 5, 7):                                     # 모든 이음점에서 연속(왼쪽에서 다가간 값과 함숫값)
        assert abs(float(fval(t, kv, av) - fval(t - R(1, 10**8), kv, av))) < 1e-4, t
    lp = sp.expand(P[-1].subs({a: av, k: kv}))                              # 왼쪽 조각 [-3,-1)의 식
    assert all(lp.subs(x, t) == fval(t, kv, av) for t in (R(-3), R(-5, 2), R(-11, 4), R(-2), R(-3, 2)))
    axis = sp.solve(sp.diff(lp, x), x)[0]; up = sp.Poly(lp, x).LC() > 0
    kd = kind(kv, av)
    assert (kd == '극소') == (up and -3 < axis < -1) and axis == -2 + av/6
    cands.append((kv, av, axis, up, kd, Q(kv, av)))
    print(f'k={kv}, a={av}: 왼쪽 조각 {lp}, 축 x={axis}, 아래로 볼록 {up} → (-3,-1)에서 {kd}, ∫_0^2 f = {Q(kv, av)}')
assert [(c[0], c[1], c[2], c[4]) for c in cands] == [(-3, R(-9, 2), R(-11, 4), '극소'), (-2, -8, R(-10, 3), '없음')]
sol = [c for c in cands if c[4] == '극소']; assert len(sol) == 1
kA, aA, _, _, _, ansv = sol[0]
assert (kA, aA, ansv) == (-3, R(-9, 2), -6) and aA.q != 1                    # 정답의 a는 정수가 아니다
# 풀이에 적은 수치
assert sp.integrate(P[0].subs(a, aA), (x, 0, 1)) == R(-5, 4) and sp.integrate(P[0].subs(a, aA), (x, -1, 0)) == R(13, 4)
assert sp.expand(P[-1].subs({a: aA, k: kA}) - ((x + 2)**2 + R(3, 2)*(x + 2) + 1)) == 0 and sp.expand((x + R(11, 4))**2 + R(7, 16) - P[-1].subs({a: aA, k: kA})) == 0
assert sp.expand(P[-1].subs({a: -8, k: -2}) - (R(3, 2)*(x + 2)**2 + 4*(x + 2) + R(3, 2))) == 0
assert sp.simplify(P[-1] - (-3*(x + 2)**2 + a*(x + 2) - 3)/k) == 0
aa = sp.solve(cont, a)[0]
assert sp.simplify(aa + 6 - (5*k + 12)/(k + 1)) == 0 and sp.simplify(aa - 6 + 7*k/(k + 1)) == 0      # k<0에서 -6<a<6 ⇔ k<-12/5
CH = [sp.Integer(v) for v in it['choices']]
assert CH[it['ans'] - 1] == ansv and it['ans'] == 3
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in (-1, 1, -3, 2, 5, 7, 20, 0, 4, -2, 16, R(-9, 2), R(-11, 4), R(7, 16), R(-5, 4), R(-19, 4), R(13, 4))   # 본문 수 · 풀이 중간값
print('정답 유일: k =', kA, ', a =', aA, '→ ∫_0^2 f =', ansv, '(선지', it['ans'], ')')

# ---------- 갈래별 값 · 오답 경로 ----------
assert cands[1][5] == -8 and it['choices'][1] == '-8'                       # k=-2, a=-8 갈래 → ②
half = lambda av, drop=0: ((QB/sp.Integer(3) + av/2 + (0 if drop else BB)), (QB/sp.Integer(3) - av/2 + (0 if drop else BB)))   # (∫_0^1, ∫_-1^0)
rh, lh = half(aA); assert rh + kA*lh + CC == ansv
rh0, lh0 = half(aA, drop=1); assert rh0 + kA*lh0 + CC == -2 and it['choices'][4] == '-2'   # 상수항 2의 적분 누락 → ⑤
rh1, lh1 = half(sp.Integer(-8), drop=1); assert rh1 + (-2)*lh1 + CC == ansv  # 약점: k=-2 갈래 + 상수항 누락(실수 둘)이 겹치면 정답 값
print('갈래: k=-1(연속이 버림, 값 없음) / k=-2(가가 버림) → ② / k=-3 정답 ③ · 계산 실수(상수항 누락) → ⑤ · ①④ 채움')

# ---------- 습관 풀이(우회로) 점검 ----------
assert tot.subs(k, 1) == 68 and tot.subs(k, 1) != V                          # ① 원문처럼 평행이동(k=1): (나)에 안 맞음
assert all(c[3] for c in cands)                                             # ② 두 후보 모두 왼쪽 조각이 아래로 볼록: '위로 볼록'으로 보면 막힘
assert [c[0] for c in cands if c[1].q == 1] == [-2]                         # ③ 꼭짓점 자리를 안 보면 둘 다 남고, a가 정수인 쪽은 k=-2 (②)
for kv, av, axis, up, kd, _ in cands:                                       # ④ 왼쪽을 정방향 식 k f(x+2)+5로 잘못 세워도 축 · 볼록 방향이 같다
    wrongp = sp.expand(kv*P[0].subs({x: x + 2, a: av}) + CC)
    assert sp.solve(sp.diff(wrongp, x), x)[0] == axis and (sp.Poly(wrongp, x).LC() > 0) == up
print('습관 풀이: 평행이동(k=1) 막힘 / 왼쪽 조각을 위로 볼록으로 보면 막힘 / 꼭짓점 자리 미확인 + 정수 a → ② / 정방향 식으로 세워도 판정 같음 — 정답에 바로 닿는 우회로 없음')

# ---------- 조건 빼 보기 ----------
vals = sorted(c[5] for c in cands); assert vals == [-8, -6]
print('ABLATION 18 (가): 필요(빼면 값이 둘:', vals, ')')
Qk = sp.simplify(Q(k, aa)); assert Qk.has(k) and Qk.subs(k, -3) == -6 and Qk.subs(k, -4) != -6
print('ABLATION 18 (나): 필요(빼면 k<-12/5인 k마다 값이 다름, 예: k=-4 →', Qk.subs(k, -4), ')')
for kv in (R(-4), R(-5, 2)):                                               # (가)+연속만으로는 k<-12/5
    assert kind(kv, aa.subs(k, kv)) == '극소'
for kv in (R(-2), R(-23, 10), R(-3, 2)):
    assert kind(kv, aa.subs(k, kv)) != '극소'
assert sp.diff(Q(sp.Integer(-3), a), a) != 0
print('ABLATION 18 연속: 필요(빼면 a가 정해지지 않아 값이 a에 따라 달라지고 k=-1도 남음)')
P4 = pieces(c=4); tot4 = sp.expand(sum(sp.integrate(P4[n], (x, 2*n - 1, 2*n + 1)) for n in range(4)))
assert sorted(sp.real_roots(sp.Poly(tot4 - V, k))) != KS
print('ABLATION 18 이동식의 상수 5: 필요(4로 바꾸면 (나)의 근이 달라짐)')
print('ALL OK')
