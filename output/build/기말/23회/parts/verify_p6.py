# -*- coding: utf-8 -*-
# A18 1판 (23회 18번 후보, 원문 J43, db_ref 'J43 킬러 설계A') 검증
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
assert "판='J43-1'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('13번', '14번', '15번', '16번', '4번', 'S2', '12번', '17번', '8번'):
    assert w_ in it['note'], w_
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '최솟값', '최댓값', '역함수', '대칭', 'x=3', 'dy', '보기', '경우'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')

# ---------- 원문 J43: 대칭 g(예: g(x)=-x+12 꼴이 아닌 일반 대칭이라도) f 소거 후 ∫0^6 g - ∫6^8 g = 36 ----------
# 원문 g의 한 예: y=x에 대칭, (0,8), (6,6), (8,0)을 지나는 꺾인 직선 → 소거 후 값 36
go = sp.Piecewise((8 - x/3, x <= 6), (24 - 3*x, True))
assert go.subs(x, 0) == 8 and go.subs(x, 6) == 6 and go.subs(x, 8) == 0
assert sp.integrate(8 - x/3, (x, 0, 6)) - sp.integrate(24 - 3*x, (x, 6, 8)) == 36
assert F.I['J43'][2] == '36'
print('원문 J43: f 소거 후 ∫0^6 g - ∫6^8 g = 36 (대칭 → 정사각형) OK')

# ---------- 변형 ----------
h = x**3/4 - R(3, 2)*x**2 + 2*x + 20
assert sp.expand(h - 20 - x*(x - 2)*(x - 4)/4) == 0
assert r'y=\dfrac14x^3-\dfrac32x^2+2x+20' in it['body'] and r'f(4)=20' in it['cond'][0][1] and r'f(6)=24' in it['cond'][0][1]
g = h.subs(x, x - A)
Ival = sp.expand(sp.integrate(g, (x, 0, 4)) - sp.integrate(g, (x, 4, 6)))   # f 소거 후 넓이 식
assert sp.expand(Ival - (-A**3/2 - R(9, 2)*A**2 + 12*A + 31)) == 0 and sp.degree(Ival, A) == 3
F4, F6 = 20, 24

def lin_pieces(av):
    """증거 f 찾기: [0,4], [4,6] 각각 꺾인 직선 두 조각까지 허용해 (나)·(다)를 만족시키는 f를 격자로 찾는다."""
    gg = sp.lambdify(x, g.subs(A, av)); I2 = None
    xs_l = [4*i/200 for i in range(1, 200)]; xs_r = [4 + 2*i/200 for i in range(1, 200)]
    if gg(6) > F6: return None                         # x→6에서 f>g 불가
    # 오른쪽: f = 20 + (F6-20)(x-4)/2 위에 볼록한 꺾임 허용 → 적분 범위 [lo, hi]
    for kr in range(0, 41):
        c = 20 + (F6 - 20)*kr/40.0                     # x=5에서의 값
        fr = lambda t: (20 + (c - 20)*(t - 4)) if t <= 5 else (c + (F6 - c)*(t - 5))
        if not all(fr(t) > gg(t) for t in xs_r): continue
        S = (20 + c)/2 + (c + F6)/2
        # 왼쪽: f(0)=b, f(2)=d 꺾인 직선, 적분 = (b+d) + (d+20) = S
        for kd in range(-100, 101):
            d = kd/5.0; b = S - 2*d - 20
            fl = lambda t: (b + (d - b)*t/2) if t <= 2 else (d + (20 - d)*(t - 2)/2)
            if all(fl(t) < gg(t) for t in xs_l): return (b, d, c, S)
    return None

# 조건마다 따로 적용한 후보표
cand_N = sorted({sp.nsimplify(r) for r in sp.solve(sp.Eq(g.subs(x, 4), F4), A)})   # (가)의 f(4)=20 + (나)의 연속성
assert cand_N == [0, 2, 4], cand_N
pos_D = [av for av in cand_N if Ival.subs(A, av) > 0]                            # (다): 소거된 식이 양수여야 f 존재
end_F6 = [av for av in cand_N if g.subs({A: av, x: 6}) <= F6]                     # (가)의 f(6)=24 + (나): f(6) >= g(6)
both = [av for av in cand_N if av in pos_D and av in end_F6]
assert pos_D == [0, 2] and end_F6 == [2, 4] and both == [2]
print('후보표: (가)f(4)+(나) → a=0,2,4 | +(다)만 → 0,2 | +f(6)만 → 2,4 | 모두 → 2')
for av in cand_N:
    print(f'  a={av}: 소거 식 {Ival.subs(A, av)}, g(6)={g.subs({A: av, x: 6})}, g(0)={g.subs({A: av, x: 0})}')
# 증거 f (정답 갈래) — sol의 f
fs = sp.Piecewise((R(9, 2)*x + 2, x <= 4), (2*x + 12, True))
g2 = sp.expand(g.subs(A, 2))
assert sp.expand(g2 - (x**3/4 - 3*x**2 + 11*x + 8)) == 0
assert fs.subs(x, 4) == 20 and fs.subs(x, 6) == 24
assert sp.integrate(R(9, 2)*x + 2, (x, 0, 4)) == sp.integrate(2*x + 12, (x, 4, 6)) == 44
dl = sp.factor(g2 - (R(9, 2)*x + 2)); dr = sp.factor((2*x + 12) - g2)
assert sp.expand(dl - (x - 4)*(x**2 - 8*x - 6)/4) == 0 and sp.expand(dr + (x - 4)*(x**2 - 8*x + 4)/4) == 0
assert all(dl.subs(x, R(i, 50)) > 0 for i in range(1, 200)) and all(dr.subs(x, 4 + R(i, 50)) > 0 for i in range(1, 100))
assert sp.integrate(g2 - (R(9, 2)*x + 2), (x, 0, 4)) + sp.integrate(2*x + 12 - g2, (x, 4, 6)) == Ival.subs(A, 2)
assert lin_pieces(2) is not None and lin_pieces(0) is None and lin_pieces(4) is None
# a=4: 소거 식 음수 → 어떤 f로도 (다) 불가 (왼쪽 적분 < ∫g, 오른쪽 적분 > ∫g 인데 ∫0^4 g < ∫4^6 g)
g4 = g.subs(A, 4); assert sp.integrate(g4, (x, 0, 4)) == 16 and sp.integrate(g4, (x, 4, 6)) == 41 and Ival.subs(A, 4) == -25
# a=0: g(6)=32 > 24
assert g.subs({A: 0, x: 6}) == 32 and Ival.subs(A, 0) == 31
ansv = Ival.subs(A, 2)
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert CH.index(Ival.subs(A, 0)) == 1 and CH.index(-Ival.subs(A, 4)) == 4
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert not set(it['choices']) & set(v_['choices']), k_
print('정답 유일: a =', 2, '→ 선지', it['ans'])
print('갈래: a=0(먼저 잡힘, f(6)=24 끝점 비교가 버림) → ② / a=4(소거 식 음수, (다)가 버림, 절댓값) → ⑤ / a=2 정답 ① · ③④ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 평행이동 없음(a=0)이 가장 쉬운 짐작 → 오답
assert Ival.subs(A, 0) != ansv and Ival.subs(A, 0) in CH
# 직선 짐작: f(4), f(6)을 지나는 직선은 (다)를 만족시키지 않음
fl_ = 2*x + 12; assert sp.integrate(fl_, (x, 0, 4)) == 64 and sp.integrate(fl_, (x, 4, 6)) == 44
# ② 범위 논법: Ival>0 이고 g(6)<=24 인 a의 범위에서 Ival의 값 범위가 선지를 모두 품음
gs = [R(i, 200) for i in range(-2000, 2001)]
ok_a = [av for av in gs if Ival.subs(A, av) > 0 and g.subs({A: av, x: 6}) <= F6]
vals = [Ival.subs(A, av) for av in ok_a]
assert min(vals) < min(CH) and max(vals) > max(CH), (float(min(vals)), float(max(vals)))
# ③ 구간 끝 일치: g(6)=24인 a(무리수), Ival=0인 a에서의 Ival 값은 선지에 없음
for r_ in sp.Poly(sp.expand(g.subs(x, 6) - F6), A).real_roots():
    assert not r_.is_rational and all(abs(float(Ival.subs(A, r_)) - float(c)) > 0.1 for c in CH)
for r_ in sp.Poly(sp.expand(2*Ival), A).real_roots():
    assert abs(float(g.subs({A: r_, x: 4})) - F4) > 0.01   # 넓이 식이 0인 경계 a는 후보가 아님
assert 0 not in CH
# ④ 선지 소거: 다섯 값 모두 어떤 실수 a에서 나옴
roots = {c: sp.Poly(sp.expand(Ival - c), A).real_roots() for c in CH}
assert all(len(rs) >= 1 for rs in roots.values())
# ⑤ 선지 역대입: 선지마다 삼차방정식, 29와 27은 유리근 없음, 근에서 g(4)=20인 것은 33(a=2), 31(a=0)뿐
assert all(sp.Poly(sp.expand(2*(Ival - c)), A).is_irreducible for c in (29, 27))
for c, rs in roots.items():
    okr = [r for r in rs if sp.simplify(g.subs({A: r, x: 4}) - F4) == 0]
    assert okr == ([2] if c == 33 else [0] if c == 31 else []), (c, okr)
# ⑥ 첫 갈래: 인수분해 a(a-2)(a-4)=0에서 먼저 보이는 a=0(주어진 곡선 그대로)은 오답
assert min(cand_N, key=abs) == 0 and 0 != 2
print('우회로: 정수 짐작 a=0 오답 / 직선 짐작은 (다) 불가 / 범위 논법은 지우는 선지 없음 / 구간 끝 값 선지 없음 / 선지 소거 없음 / 역대입은 선지마다 삼차방정식 / 첫 갈래 a=0 오답')

# ---------- 조건 빼 보기 ----------
assert sorted(pos_D) == [0, 2] and len({Ival.subs(A, v) for v in pos_D}) == 2
print('ABLATION 18 (가)의 f(6)=24: 필요(빼면 a=0, 2 둘 → 31, 33)')
print('ABLATION 18 (다): 필요(빼면 넓이가 f에 따라 달라지고 a=4도 남음)')
# (다) 없이 a=2에서 넓이가 f에 따라 다름: 오른쪽 f를 위로 올리면 넓이 증가
f_alt = sp.Piecewise((R(9, 2)*x + 2, x <= 4), (20 + 2*(x - 4) + (x - 4)*(6 - x), True))
a1 = sp.integrate(g2 - (R(9, 2)*x + 2), (x, 0, 4)) + sp.integrate(20 + 2*(x - 4) + (x - 4)*(6 - x) - g2, (x, 4, 6))
assert a1 != ansv
print('ABLATION 18 (가)의 f(4)=20: 필요(빼면 a가 정해지지 않음, 소거 식이 a마다 다름)')
assert len({Ival.subs(A, v) for v in (R(1, 2), 1, R(3, 2))}) == 3
print('ABLATION 18 (나): 필요(빼면 부호 구간이 없어 f가 지워지지 않음)')
print('ALL OK')
