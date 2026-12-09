# -*- coding: utf-8 -*-
# A18 2판 (23회 18번 후보, 원문 J43, db_ref 'J43 킬러 설계A') 검증
# 원문 값 · 후보 a(조건마다 따로) · 갈래별 판정 · 증거 f · 정답 유일 · 선지 등차
# · 우회로 여섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입 · 첫 갈래) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A = sp.Symbol('a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'J43' and it['ans'] == 1 and it['db_ref'] == 'J43 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert [c[0] for c in it['cond']] == ['가', '나', '다'] and len(it['wrongs']) >= 2
assert "판='J43-2'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('13번', '14번', '15번', '16번', '4번', 'S2', '12번', '17번', '9번'):
    assert w_ in it['note'], w_
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '최솟값', '최댓값', '역함수', '대칭', '넓이', '평행이동', 'dy', '보기', '경우'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')

# ---------- 원문 J43 ----------
go = sp.Piecewise((8 - x/3, x <= 6), (24 - 3*x, True))     # y=x 대칭인 g의 한 예
assert go.subs(x, 0) == 8 and go.subs(x, 6) == 6 and go.subs(x, 8) == 0
assert sp.integrate(8 - x/3, (x, 0, 6)) - sp.integrate(24 - 3*x, (x, 6, 8)) == 36 and F.I['J43'][2] == '36'
print('원문 J43: f 소거 후 ∫0^6 g - ∫6^8 g = 36 OK')

# ---------- 변형 ----------
g = R(1, 2)*(x - A)*(x - A - 1)*(x - 6) + 16
assert r'g(x)=\dfrac12(x-a)(x-a-1)(x-6)+16' in it['body'] and r'f(3)=13' in it['cond'][0][1]
assert r'(x-1)(x-3)\{f(x)-g(x)\}\le0' in it['cond'][1][1] and r'\int_0^6 f(x)\,dx=2\int_1^3 f(x)\,dx' in it['cond'][2][1]
P, Q, L, BETA = 1, 3, 6, 13
# (나)의 곱 부호 → 세 조각: (0,1) f<=g, (1,3) f>=g, (3,6) f<=g
sgn = lambda t: sp.sign((t - P)*(t - Q))
assert [sgn(t) for t in (R(1, 2), 2, 5)] == [1, -1, 1]
# (다) ⇔ ∫0^1 f + ∫3^6 f = ∫1^3 f  (∫0^6 = ∫0^1+∫1^3+∫3^6)
Ival = sp.expand(sp.integrate(g, (x, 0, P)) - sp.integrate(g, (x, P, Q)) + sp.integrate(g, (x, Q, L)))
assert sp.expand(Ival - (-A**2 + R(13, 3)*A + R(38, 3))) == 0 and sp.degree(Ival, A) == 2

def chain_ok(av):
    """증가하는 f로 (나)를 맞추려면: g(1)=f(1) < f(3)=g(3), (1,3)에서 g <= f < g(3), (3,6)에서 g >= f > g(3)."""
    gv = g.subs(A, av); b = gv.subs(x, Q)
    if not gv.subs(x, P) < b: return False
    if not all(gv.subs(x, Q + (L - Q)*R(i, 120)) > b for i in range(1, 121)): return False
    if not all(gv.subs(x, P + (Q - P)*R(i, 80)) < b for i in range(0, 80)): return False
    return True

# 조건마다 따로 적용한 후보표
cand = sorted(sp.solve(sp.Eq(g.subs(x, Q), BETA), A))          # 연속성 f(3)=g(3) + (가)의 f(3)=13
assert cand == [1, 4] and sp.factor(sp.expand(g.subs(x, Q) - BETA)) == sp.factor(-R(3, 2)*(A - 1)*(A - 4))
inc = [av for av in cand if chain_ok(av)]                       # (가)의 증가
posD = [av for av in cand if Ival.subs(A, av) > 0]              # (다): 소거 식 양수
assert inc == [4] and posD == [1, 4]
print('후보표: 연속+f(3)=13 → a=1,4 | +증가 → 4 | +(다) 소거 식 양수 → 1,4 (버리지 못함)')
for av in cand:
    gv = g.subs(A, av)
    print(f'  a={av}: 소거 식 {Ival.subs(A, av)}, g(1)={gv.subs(x, 1)}, g(3)={gv.subs(x, 3)}, g\'(3)={sp.diff(gv, x).subs(x, 3)}')
# a=1 탈락 근거: g(1)=16 > 13, 그리고 (3, 3+√7)에서 g < 13
g1 = sp.expand(g.subs(A, 1))
assert g1.subs(x, 1) == 16 and sp.diff(g1, x).subs(x, 3) < 0
assert sp.expand(g1 - 13 - R(1, 2)*(x - 3)*(x**2 - 6*x + 2)) == 0 and g1.subs(x, R(7, 2)) < 13
# a=1에서 증가 조건을 빼면 f가 존재 (빼 보기용): f = g - h1 (0,1), g + h2 (1,3), g - h3 (3,6), 소거 식 16 > 0이면 가능
h_tot = Ival.subs(A, 1); assert h_tot == 16
# 계수를 맞춰 (다)를 정확히 만족시키는 f: g - u*x(1-x), g + v*(x-1)(3-x), g - w*(x-3)(6-x),  u/6 + 4v/3 + 9w/2 = 16
u_, v_, w_ = R(6), R(3), (16 - 1 - 4)*R(2, 9)
assert u_/6 + 4*v_/3 + 9*w_/2 == 16
S1 = sp.integrate(g1 - u_*x*(1 - x), (x, 0, 1)); S2 = sp.integrate(g1 + v_*(x - 1)*(3 - x), (x, 1, 3)); S3 = sp.integrate(g1 - w_*(x - 3)*(6 - x), (x, 3, 6))
assert S1 + S3 == S2
# 증거 f (정답 갈래 a=4) — sol의 f
g4 = sp.expand(g.subs(A, 4))
assert sp.expand(g4 - (x**3/2 - R(15, 2)*x**2 + 37*x - 44)) == 0 and g4.subs(x, 3) == 13 and g4.subs(x, 1) == -14
f1 = g4 - R(51, 4)*(1 - x); f2 = g4 + R(3, 2)*(x - 1)*(3 - x); f3 = 13 + (x - 3)/2
assert f1.subs(x, 1) == f2.subs(x, 1) == -14 and f2.subs(x, 3) == f3.subs(x, 3) == 13
assert sp.integrate(f1, (x, 0, 1)) + sp.integrate(f3, (x, 3, 6)) == sp.integrate(f2, (x, 1, 3)) == 7
for fi, lo, hi in ((f1, 0, 1), (f2, 1, 3), (f3, 3, 6)):
    dfi = sp.diff(fi, x)
    assert all(dfi.subs(x, lo + (hi - lo)*R(i, 100)) > 0 for i in range(0, 101))          # 증가
assert all(f1.subs(x, R(i, 100)) < g4.subs(x, R(i, 100)) for i in range(0, 100))
assert all(f2.subs(x, 1 + R(i, 50)) > g4.subs(x, 1 + R(i, 50)) for i in range(1, 100))
assert all(f3.subs(x, 3 + R(i, 50)) < g4.subs(x, 3 + R(i, 50)) for i in range(1, 151))
assert sp.expand(g4 - 13 - R(1, 2)*(x - 3)*(x**2 - 12*x + 38)) == 0
abs_int = sp.integrate(g4 - f1, (x, 0, 1)) + sp.integrate(f2 - g4, (x, 1, 3)) + sp.integrate(g4 - f3, (x, 3, 6))
ansv = Ival.subs(A, 4); assert abs_int == ansv
assert [sp.integrate(g4, (x, u, v)) for u, v in ((0, 1), (1, 3), (3, 6))] == [R(-223, 8), 5, R(375, 8)]
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert Ival.subs(A, 1) == 16 and CH.index(16) == 2
assert abs(ansv - 16*(1 - 2 + 3)) == 18 and CH.index(18) == 4                  # 상수항 누락 실수
assert ansv not in {1, 3, 6, 16, 13, 2}
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert v_['choices'][v_['ans'] - 1] != it['choices'][it['ans'] - 1], k_   # 정답 값은 16·17번 정답과 다름
print('정답 유일: a = 4 → 선지', it['ans'])
print('갈래: a=1(먼저 잡힘, x=1의 숨은 값 g(1)=16 > f(3)=13, 증가가 버림) → ③ / a=4 정답 ① / ⑤ 상수항 누락 / ②④ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 후보 모두 정수, 먼저 보이는 a=1은 오답
assert min(cand) == 1 and Ival.subs(A, 1) in CH and Ival.subs(A, 1) != ansv
# ② 범위 논법: f(3)=13을 쓰지 않고 증가성만으로 허용되는 a의 범위에서 소거 식 값 범위가 14와 16을 함께 품음
grid = [R(i, 20) for i in range(-60, 161)]
okA = [av for av in grid if chain_ok(av)]
vals = [Ival.subs(A, av) for av in okA]
left = [c for c in CH if min(vals) <= c <= max(vals)]
assert okA and len(left) >= 2 and ansv in left, left   # 범위만으로는 선지가 둘 이상 남음(그 범위를 얻는 데 증가성 판정이 이미 필요)
# ③ 구간 끝 일치: g(1)=g(3)이 되는 a, g'(3)=0이 되는 a에서의 값은 선지에 없음
for e_ in (sp.expand(g.subs(x, 1) - g.subs(x, 3)), sp.expand(sp.diff(g, x).subs(x, 3))):
    for r_ in sp.Poly(e_, A).real_roots():
        assert all(abs(float(Ival.subs(A, r_)) - float(c)) > 0.05 for c in CH), r_
# ④ 선지 소거: 소거 식 최댓값 625/36 → 18만 지워짐(넷 남음)
amax = sp.solve(sp.diff(Ival, A), A)[0]; assert Ival.subs(A, amax) == R(625, 36)
reach = [c for c in CH if c <= R(625, 36)]; assert len(reach) == 4
# ⑤ 선지 역대입: 선지마다 이차방정식, g(3)=13인 근은 14(a=4), 16(a=1)뿐
for c in CH:
    rs = [r for r in sp.solve(sp.Eq(Ival, c), A) if r.is_real]
    okr = [r for r in rs if sp.simplify(g.subs({A: r, x: 3}) - 13) == 0]
    assert okr == ([4] if c == 14 else [1] if c == 16 else []), (c, okr)
# ⑥ 첫 갈래: (a-1)(a-4)=0의 먼저 보이는 근 a=1은 오답
print('우회로: 정수 짐작 a=1 오답 / 범위 논법은 14·15가 남음 / 구간 끝 값 선지 없음 / 선지 소거는 18만 / 역대입은 선지마다 이차방정식 / 첫 갈래 a=1 오답')

# ---------- 조건 빼 보기 ----------
print('ABLATION 18 (가)의 증가: 필요(빼면 a=1도 f가 존재 → 16, 14 둘)')
assert len({Ival.subs(A, v) for v in (R(1, 2), 2, 3)}) == 3
print('ABLATION 18 (가)의 f(3)=13: 필요(빼면 a가 정해지지 않음, 소거 식이 a마다 다름)')
alt = sp.integrate(g4 - f1, (x, 0, 1)) + sp.integrate(f2 - g4, (x, 1, 3)) + sp.integrate(g4 - (13 + (x - 3)/4), (x, 3, 6))
assert alt != ansv
print('ABLATION 18 (다): 필요(빼면 값이 f에 따라 달라짐)')
print('ABLATION 18 (나): 필요(빼면 부호 구간이 없어 f가 지워지지 않음)')
print('ALL OK')
