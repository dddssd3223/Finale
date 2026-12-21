# -*- coding: utf-8 -*-
# A18 3판 (23회 18번 후보, 원문 J43, db_ref 'J43 킬러 설계A') 검증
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
assert "판='J43-3'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('13번', '14번', '15번', '16번', '4번', 'S2', '12번', '17번', '9번', '8번'):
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
g = -R(3, 4)*(x - A)*(x - A - 6)*(x + 4) + 2
assert r'g(x)=-\dfrac34(x-a)(x-a-6)(x+4)+2' in it['body'] and r'f(4)=50' in it['cond'][0][1]
assert r'(x-2)(x-4)\{f(x)-g(x)\}\le0' in it['cond'][1][1] and r'\int_0^6 f(x)\,dx=2\int_2^4 f(x)\,dx' in it['cond'][2][1]
P, Q, L, BETA = 2, 4, 6, 50
# (나)의 곱 부호 → 세 조각: (0,2) f<=g, (2,4) f>=g, (4,6) f<=g
sgn = lambda t: sp.sign((t - P)*(t - Q))
assert [sgn(t) for t in (1, 3, 5)] == [1, -1, 1]
# (다) ⇔ ∫0^2 f + ∫4^6 f = ∫2^4 f
Ival = sp.expand(sp.integrate(g, (x, 0, P)) - sp.integrate(g, (x, P, Q)) + sp.integrate(g, (x, Q, L)))
assert sp.expand(Ival - (-R(21, 2)*A**2 + 25*A + 11)) == 0 and sp.degree(Ival, A) == 2   # 일차식 아님

def chain_ok(av):
    """증가하는 f로 (나)를 맞추려면: g(2)=f(2) < f(4)=g(4), (2,4)에서 g <= f < g(4), (4,6)에서 g >= f > g(4)."""
    gv = g.subs(A, av); b = gv.subs(x, Q)
    if not gv.subs(x, P) < b: return False
    if not all(gv.subs(x, Q + (L - Q)*R(i, 120)) > b for i in range(1, 121)): return False
    if not all(gv.subs(x, P + (Q - P)*R(i, 120)) < b for i in range(0, 120)): return False
    return True

# 조건마다 따로 적용한 후보표
cand = sorted(sp.solve(sp.Eq(g.subs(x, Q), BETA), A))          # 연속성 f(4)=g(4) + (가)의 f(4)=50
assert cand == [0, 2] and sp.expand(g.subs(x, Q) - BETA + 6*A*(A - 2)) == 0
pt = [av for av in cand if g.subs({A: av, x: P}) < BETA]         # 엇갈림점 x=2 한 점 비교: 둘 다 통과(버리지 못함)
inc = [av for av in cand if chain_ok(av)]                       # (가)의 증가 → 구간 부호
posD = [av for av in cand if Ival.subs(A, av) > 0]              # (다): 소거 식 양수
assert pt == [0, 2] and inc == [2] and posD == [0, 2]
print('후보표: 연속+f(4)=50 → a=0,2 | +x=2 한 점 비교 g(2)<50 → 0,2 (버리지 못함) | +증가(구간 부호) → 2 | +(다) 소거 식 양수 → 0,2 (버리지 못함)')
for av in cand:
    gv = g.subs(A, av)
    print(f'  a={av}: 소거 식 {Ival.subs(A, av)}, g(2)={gv.subs(x, 2)}, g(4)={gv.subs(x, 4)}, g(6)={gv.subs(x, 6)}, g\'(4)={sp.diff(gv, x).subs(x, 4)}')
# a=0 탈락 근거: 한 점(x=2)은 통과, (2,4) 안의 이차식 근 -1+√17 때문에 구간 부호가 깨짐
g0 = sp.expand(g.subs(A, 0))
assert g0.subs(x, 2) == 38 and g0.subs(x, 2) < BETA
assert sp.expand(g0 - 50 + R(3, 4)*(x - 4)*(x**2 + 2*x - 16)) == 0
r0 = -1 + sp.sqrt(17); assert 2 < r0 < 4 and g0.subs(x, R(7, 2)) > 50 and g0.subs(x, 5) < 50 and g0.subs(x, 6) == 2
# a=0에서 증가 조건을 빼면 f가 존재 (빼 보기용): g - u x(2-x), g + v (x-2)(4-x), g - w (x-4)(6-x), (4/3)(u+v+w) = 11
assert Ival.subs(A, 0) == 11
u_ = v_ = w_ = R(11, 4)
S1 = sp.integrate(g0 - u_*x*(2 - x), (x, 0, 2)); S2 = sp.integrate(g0 + v_*(x - 2)*(4 - x), (x, 2, 4)); S3 = sp.integrate(g0 - w_*(x - 4)*(6 - x), (x, 4, 6))
assert S1 + S3 == S2
# 증거 f (정답 갈래 a=2) — sol의 f
g2 = sp.expand(g.subs(A, 2))
assert sp.expand(g2 - (-R(3, 4)*x**3 + R(9, 2)*x**2 + 18*x - 46)) == 0 and g2.subs(x, 4) == 50 and g2.subs(x, 2) == 2
assert sp.expand(g2 - 50 + R(3, 4)*(x - 4)*(x**2 - 2*x - 32)) == 0 and not (0 <= 1 + sp.sqrt(33) <= 6) and not (0 <= 1 - sp.sqrt(33) <= 6)
f1 = g2 - (2 - x); f2 = g2 + R(3, 2)*(x - 2)*(4 - x); f3 = 50 + 3*(x - 4)
assert f1.subs(x, 2) == f2.subs(x, 2) == 2 and f2.subs(x, 4) == f3.subs(x, 4) == 50
assert sp.integrate(f1, (x, 0, 2)) + sp.integrate(f3, (x, 4, 6)) == sp.integrate(f2, (x, 2, 4)) == 57
for fi, lo, hi in ((f1, 0, 2), (f2, 2, 4), (f3, 4, 6)):
    dfi = sp.diff(fi, x)
    assert all(dfi.subs(x, lo + (hi - lo)*R(i, 100)) > 0 for i in range(0, 101))          # 증가
assert all(f1.subs(x, R(i, 50)) < g2.subs(x, R(i, 50)) for i in range(0, 100))
assert all(f2.subs(x, 2 + R(i, 50)) > g2.subs(x, 2 + R(i, 50)) for i in range(1, 100))
assert all(f3.subs(x, 4 + R(i, 50)) < g2.subs(x, 4 + R(i, 50)) for i in range(1, 101))
abs_int = sp.integrate(g2 - f1, (x, 0, 2)) + sp.integrate(f2 - g2, (x, 2, 4)) + sp.integrate(g2 - f3, (x, 4, 6))
ansv = Ival.subs(A, 2); assert abs_int == ansv
assert [sp.integrate(g2, (x, u, v)) for u, v in ((0, 2), (2, 4), (4, 6))] == [-47, 55, 121]
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert Ival.subs(A, 0) in CH and CH.index(Ival.subs(A, 0)) == 4
assert ansv - 2*(2 - 2 + 2) in CH and CH.index(ansv - 4) == 2                  # 상수항 누락 실수
assert ansv not in {sp.Rational(3, 4), 6, 4, 2, 50, 0}
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert not set(it['choices']) & set(v_['choices']), k_   # 선지 집합이 겹치지 않음
print('정답 유일: a = 2 → 선지', it['ans'])
print('갈래: a=0(먼저 잡힘, g(2)<50은 통과, (2,4)에서 g가 50을 넘어 증가가 버림) → ⑤ / a=2 정답 ① / ③ 상수항 누락 / ②④ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 후보 모두 정수, 먼저 보이는 a=0은 오답
assert min(cand) == 0 and Ival.subs(A, 0) in CH and Ival.subs(A, 0) != ansv
# ② 범위 논법: f(4)=50을 쓰지 않고 증가성만으로 허용되는 a의 범위에서 소거 식 값 범위가 선지 둘 이상을 남김
grid = [R(i, 20) for i in range(-60, 101)]
okA = [av for av in grid if chain_ok(av)]
vals = [Ival.subs(A, av) for av in okA]
left = [c for c in CH if min(vals) <= c <= max(vals)]
assert okA and len(left) >= 2 and ansv in left, left
print('  범위 논법: 허용 a', float(min(okA)), '~', float(max(okA)), '남는 선지', left)
# ③ 구간 끝 일치: g(2)=g(4)가 되는 a, g'(4)=0이 되는 a, g'(2)=0이 되는 a에서의 값은 선지에 없음
for e_ in (sp.expand(g.subs(x, P) - g.subs(x, Q)), sp.expand(sp.diff(g, x).subs(x, Q)), sp.expand(sp.diff(g, x).subs(x, P))):
    for r_ in sp.Poly(e_, A).real_roots():
        assert all(abs(float(Ival.subs(A, r_)) - float(c)) > 0.05 for c in CH), r_
# ④ 선지 소거: 소거 식 최댓값 > 19 → 다섯 값 모두 도달(지워지는 선지 없음)
amax = sp.solve(sp.diff(Ival, A), A)[0]; assert Ival.subs(A, amax) > max(CH)
# ⑤ 선지 역대입: 선지마다 이차방정식, g(4)=50인 근은 19(a=2), 11(a=0)뿐
for c in CH:
    rs = [r for r in sp.solve(sp.Eq(Ival, c), A) if r.is_real]
    okr = [r for r in rs if sp.simplify(g.subs({A: r, x: 4}) - 50) == 0]
    assert okr == ([2] if c == ansv else [0] if c == 11 else []), (c, okr)
# ⑥ 첫 갈래: a(a-2)=0의 먼저 보이는 근 a=0은 오답
print('우회로: 정수 짐작 a=0 오답 / 범위 논법은 선지 둘 이상 남음 / 구간 끝 값 선지 없음 / 선지 소거 없음 / 역대입은 선지마다 이차방정식 / 첫 갈래 a=0 오답')

# ---------- 조건 빼 보기 ----------
print('ABLATION 18 (가)의 증가: 필요(빼면 a=0도 f가 존재 → 값 둘)')
assert len({Ival.subs(A, v) for v in (R(1, 2), 1, 3)}) == 3
print('ABLATION 18 (가)의 f(4)=50: 필요(빼면 a가 정해지지 않음, 소거 식이 a마다 다름)')
alt = sp.integrate(g2 - f1, (x, 0, 2)) + sp.integrate(f2 - g2, (x, 2, 4)) + sp.integrate(g2 - (50 + (x - 4)), (x, 4, 6))
assert alt != ansv
print('ABLATION 18 (다): 필요(빼면 값이 f에 따라 달라짐)')
print('ABLATION 18 (나): 필요(빼면 부호 구간이 없어 f가 지워지지 않음)')
print('ALL OK')
