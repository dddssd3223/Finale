# -*- coding: utf-8 -*-
# A18 3판 (24회 18번 후보, 원문 J42, db_ref 'J42 킬러 설계B') 검증
# 원문 값 · 최댓값 정확 판정과 격자 전수 · 조건마다 따로 적용한 후보표 · 지름길 반증 · 정답 유일 · 선지 등차
# · 우회로 여섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입 · 첫 갈래) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A = sp.Symbol('a', real=True); T = sp.Symbol('t', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'J42' and it['ans'] == 3 and it['db_ref'] == 'J42 킬러 설계B' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'cond' not in it and len(it['wrongs']) >= 2
assert "판='J42-3'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note'] and '후보표' in it['note']
assert 'A18_1판' in it['note'] and 'A18_2판' in it['note'] and '지름길 반증' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('4번', '6번', '7번', '8번', '10번', '12번', '13번', '14번', '15번', '16번', 'S1', 'S2', '17번', '12회'):
    assert w_ in it['note'], w_
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '역함수', '대칭', '이등분', '보기', '경우', 'dy', '이러한', '이와 같은', '최솟값', '모든'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0]
for w_ in ('7/2', 'a=3', '57/4', '15', '8/3', '9/4', '극대', '접점', '(x-1)'):
    assert w_ not in head, w_                                    # 머리 주석에 풀이 없음
assert 'x^3-5x^2' not in full                                     # 17번(p5) t^3-5t^2과 다른 계수 모양

# ---------- 원문 J42 ----------
ko = A**3 - R(5, 2)*A**2
S2o = sp.integrate(2*x**2 - x**3, (x, 0, 2)); assert S2o == R(4, 3)
S1o = sp.expand(sp.integrate(x**2/2, (x, A, A + 1)) + ko)
ro = [r for r in sp.solve(sp.Eq(S1o, 8*S2o), A) if r.is_real]
assert ro == [3] and ko.subs(A, 3) == R(9, 2) and 3 + ko.subs(A, 3) == R(15, 2)
assert F.I['J42'][2] == '⑤' and F.I['J42'][1][4] == r'\dfrac{15}2'
print('원문 J42: a=3, k=9/2, a+k=15/2 OK')

# ---------- 변형 ----------
assert r'x^3-7x^2+kx & (0\le x&lt;a)' in it['body'] and r'-2x^2+9x & (x\ge a)' in it['body']
assert r'최댓값은 \(9\)' in it['body'] and r'x\ge0' in it['body']
M = 9; AN = R(7, 2); KN = R(57, 4); AW = 3; KW = 15
g = lambda kv: x**3 - 7*x**2 + kv*x
h = -2*x**2 + 9*x
kA = sp.expand((h.subs(x, A) - A**3 + 7*A**2)/A)                  # a>0
assert sp.expand(kA - (-A**2 + 5*A + 9)) == 0
assert sp.expand(h - (-2*(x - R(9, 4))**2 + R(81, 8))) == 0 and R(81, 8) > M

def fmax(av, kv=None):
    """x>=0에서 f의 최댓값(정확). x<a: g의 [0,a] 위 최대(끝점 · 극대점), x>=a: 꼭짓점이 a 이상이면 꼭짓점 값."""
    if kv is None: kv = kA.subs(A, av)
    G = g(kv)
    cands = [G.subs(x, 0), G.subs(x, av), h.subs(x, av)]
    for c_ in sp.Poly(sp.diff(G, x), x).real_roots():
        if 0 < c_ < av: cands.append(G.subs(x, c_))
    if R(9, 4) >= av: cands.append(R(81, 8))
    return max(sp.nsimplify(sp.simplify(c_)) if not c_.is_Rational else c_ for c_ in cands)

def fmax_num(av, kv=None, N=4000):
    if kv is None: kv = kA.subs(A, av)
    a_ = float(av); k_ = float(kv)
    xl = [a_*i/N for i in range(N)]
    xr = [a_ + 12*i/N for i in range(N + 1)]
    return max(max(t**3 - 7*t*t + k_*t for t in xl), max(-2*t*t + 9*t for t in xr))

for av in (1, R(3, 2), 2, R(9, 4), 3, R(13, 4), R(7, 2), 4, 5, 6):
    assert abs(float(fmax(av)) - fmax_num(av)) < 2e-3, av

# 전수(양수 a 격자 + 정확 판정): 최댓값 9인 a는 7/2뿐
grid = [R(i, 240) for i in range(1, 240*10 + 1)]
sols = [av for av in grid if fmax(av) == M]
assert sols == [AN], sols
# 연속 a 전체에서 정확: 최댓값 9는 접합점 값 또는 내부 극댓값. 두 방정식의 실근이 후보 전부
J = sorted(r for r in sp.solve(sp.Eq(h.subs(x, A), M), A) if r > 0)           # 접합점 갈래
assert J == [R(3, 2), 3]
tC = sorted(sp.solve(sp.Eq(g(-3*T**2 + 14*T).subs(x, T), M), T))                # 극대 연립
assert tC == [-1, R(3, 2), 3] and sp.factor(2*T**3 - 7*T**2 + 9) == (T - 3)*(T + 1)*(2*T - 3)
Ck = {t_: -3*t_**2 + 14*t_ for t_ in tC}
assert Ck[R(3, 2)] == KN and Ck[3] == KW and Ck[-1] == -17
Cand = sorted(set(J) | {r for t_ in (R(3, 2), 3) for r in sp.solve(sp.Eq(kA, Ck[t_]), A) if r > 0})
assert Cand == [R(3, 2), 2, 3, AN]
assert [c_ for c_ in Cand if fmax(c_) == M] == [AN]
kv = kA.subs(A, AN); assert kv == KN
assert sp.factor(g(KN) - M) == (x - 4)*(2*x - 3)**2/4
S = sp.integrate(M - g(KN), (x, R(3, 2), AN)); assert S == R(8, 3)
assert sp.integrate(T**2*(R(5, 2) - T), (T, 0, 2)) == S
ansv = 3*S
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] == 2
assert CH[it['ans'] - 1] == ansv == 8
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in {7, 2, 9} and ansv != R(15, 2)
# 둘러싸인 부분: 정답 경우 곡선은 x=3/2에서만 y=9에 닿고 (3/2, 7/2]에서 아래, x>=7/2에서 h<=7
assert all((g(KN) - M).subs(x, R(3, 2) + R(i, 50)) < 0 for i in range(1, 101))
assert h.subs(x, AN) == 7 and sp.diff(h, x).subs(x, AN) < 0
print('정답 유일: a=7/2, k=57/4, S=8/3 → 3S=8 → 선지', it['ans'])

# ---------- 지름길 반증 · 후보표 ----------
# a=3 (k=15): 접합점 값 9, 기울기 g'(3)=0>=0, h'(3)=-3<=0 → 접합점 한 점 · 기울기 확인 통과
assert kA.subs(A, AW) == KW and h.subs(x, AW) == M and g(KW).subs(x, AW) == M
assert sp.diff(g(KW), x).subs(x, AW) == 0 and sp.diff(h, x).subs(x, AW) == -3
assert sp.factor(g(KW) - M) == (x - 3)**2*(x - 1)
assert all((g(KW) - M).subs(x, 1 + R(i, 20)) > 0 for i in range(1, 40))   # (1,3) 위 부호
assert g(KW).subs(x, 2) == 10                                     # 정수점 x=2로도 드러남(약점에 기록)
# a=3/2: 꼭짓점 9/4가 x>=a 안 → 81/8. a=2(k=15): f(2)=10
assert R(9, 4) >= R(3, 2) and fmax(R(3, 2)) == R(81, 8)
assert kA.subs(A, 2) == KW and h.subs(x, 2) == 10
# 두 후보(3, 7/2)의 k가 서로 다름 → 삼차 조각이 서로 다름
assert kA.subs(A, AW) != kA.subs(A, AN)
# 후보 전 범위: 포물선 쪽 a>9/4에는 3, 7/2 모두 남음. 'g<=9 on [0,a)'의 범위는 a>=7/2(극대 갈래 계산이 필요)
pre = [c_ for c_ in Cand if c_ > R(9, 4)]; assert pre == [3, AN]
le9 = [av for av in grid if av > R(9, 4) and fmax(av) <= M]
assert le9[0] == AN and all(av >= AN for av in le9)
pt_pass = [c_ for c_ in pre if h.subs(x, c_) <= M and sp.diff(h, x).subs(x, c_) <= 0
           and sp.diff(g(kA.subs(A, c_)), x).subs(x, c_) >= 0]
assert pt_pass == [3, AN]                                         # 접합점 값 · 기울기로는 버리지 못함
full_pass = [c_ for c_ in pre if fmax(c_) == M]; assert full_pass == [AN]
print('후보표: 접합점 갈래 → 3/2,3 | 극대 갈래 → 3/2,2,3,7/2 | +꼭짓점 a>9/4 → 3,7/2 | +접합점 값·기울기 → 3,7/2 (버리지 못함) | +구간 부호 → 7/2')

# ---------- 갈래 값 ----------
Sw = sp.integrate(g(KW) - M, (x, 1, 3)); assert Sw == R(4, 3) and 3*Sw == 4 and '4' in it['wrongs']
assert R(2)**4/12 == R(4, 3)                                       # (β-α)^4/12 공식 오용(접점~x=a)
assert 3*(Sw + S) == 12 and '12' in it['wrongs']                   # 두 갈래를 함께 센 값
print('갈래: a=3(첫 갈래, 구간 부호가 버림) → ① 4 / 두 갈래 함께 → ⑤ 12 / a=7/2 정답 ③ / ②④ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 최댓값 9인 정수 a 없음, 먼저 잡히는 정수 후보 3은 오답
assert [n for n in range(1, 40) if fmax(sp.Integer(n)) == M] == []
# ② 범위 논법: 미리 서는 범위 a>9/4에 두 후보가 남고 두 값 모두 선지
assert 3*Sw in CH and ansv in CH
# ③ 구간 끝 일치: a=9/4에서의 넓이 값은 선지 밖
k94 = kA.subs(A, R(9, 4)); assert k94 == R(243, 16)
G94 = g(k94)
cr = [c_ for c_ in sp.Poly(sp.diff(G94, x), x).real_roots() if 0 < c_ < R(9, 4)]
assert len(cr) == 1 and G94.subs(x, cr[0]) > M                    # 끝 a=9/4: 삼차 조각이 9를 넘음
rts = sorted(r_ for r_ in sp.Poly(sp.expand(16*(G94 - M)), x).real_roots() if 0 < r_ < R(9, 4))
v94 = 3*sum(abs(sp.Integral(G94 - M, (x, p_, q_)).evalf(30)) for p_, q_ in zip(rts, rts[1:] + [R(9, 4)]))
assert all(abs(v94 - c_) > 1e-6 for c_ in CH), v94                # a=9/4의 값(약 %.3f)은 선지 밖
# ④ 선지 소거: 갈래 값이 선지에 있음
assert {3*Sw, ansv, 3*(Sw + S)} <= set(CH)
# ⑤ 선지 역대입: 3S=c에서 a로 가려면 접점(극대점) 위치가 필요. 접점 t, 끝 a에 대해 S는 t와 a 둘의 식
tt, aa = sp.symbols('tt aa', positive=True)
Sgen = sp.integrate((x - tt)**2*(sp.Symbol('rho') - x), (x, tt, aa))
assert Sgen.free_symbols >= {tt, aa}
# ⑥ 첫 갈래: 접합점 갈래의 a=3은 오답
assert fmax(sp.Integer(3)) != M
print('우회로: 정수 짐작 없음(3 오답) / 범위 a>9/4에 두 후보 / 구간 끝 a=9/4 값 선지 밖 / 선지 소거 없음 / 역대입 접점 필요 / 첫 갈래 a=3 오답')

# ---------- 조건 빼 보기 ----------
assert len({fmax(v) for v in (3, 4, 5)}) == 3
print('ABLATION 18 최댓값: 필요(빼면 a가 정해지지 않음)')
for av_ in (AN, R(15, 4), 4):                                       # 연속 없이 k=57/4
    assert fmax(av_, KN) == M and abs(fmax_num(av_, KN) - 9) < 2e-3
assert len({sp.integrate(M - g(KN), (x, R(3, 2), av_)) for av_ in (AN, R(15, 4), 4)}) == 3
print('ABLATION 18 연속: 필요(빼면 k=57/4에서 a=7/2, 15/4, 4 등, 값이 정해지지 않음)')
aw2 = (5 + sp.sqrt(129))/2
assert sp.simplify(kA.subs(A, aw2) + 17) == 0
Gm = g(-17)
assert Gm.subs(x, -1) == 9 and sp.diff(Gm, x).subs(x, -1) == 0
xs = [-6 + float(aw2 + 6)*i/6000 for i in range(6000)]
assert max(t**3 - 7*t*t - 17*t for t in xs) < 9 + 1e-6 and float(h.subs(x, aw2)) < 9
print('ABLATION 18 정의역 x>=0: 필요(빼면 t=-1, k=-17, a=(5+√129)/2 도 최댓값 9)')
print('ALL OK')
