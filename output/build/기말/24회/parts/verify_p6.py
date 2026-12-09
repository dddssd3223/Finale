# -*- coding: utf-8 -*-
# A18 1판 (24회 18번 후보, 원문 J42, db_ref 'J42 킬러 설계B') 검증
# 원문 값 · 최솟값 판정(전수) · 조건마다 따로 적용한 후보표 · 정답 유일 · 선지 등차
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
assert it['cand'] == 'A18' and it['key'] == 'J42' and it['ans'] == 3 and it['db_ref'] == 'J42 킬러 설계B' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'cond' not in it and len(it['wrongs']) >= 2
assert "판='J42-1'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note'] and '후보표' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('4번', '6번', '7번', '8번', '10번', '12번', '13번', '14번', '15번', '16번', 'S1', 'S2', '17번', '12회'):
    assert w_ in it['note'], w_
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '역함수', '대칭', '이등분', '보기', '경우', 'dy', '최댓값', '이러한', '이와 같은'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0]
for w_ in ('a=2', 'k=-8', '244', '10/3', '꼭짓점'):
    assert w_ not in head, w_                                    # 머리 주석에 풀이 없음

# ---------- 원문 J42 ----------
ko = A**3 - R(5, 2)*A**2
S2o = sp.integrate(2*x**2 - x**3, (x, 0, 2)); assert S2o == R(4, 3)
S1o = sp.expand(sp.integrate(x**2/2, (x, A, A + 1)) + ko)
ro = [r for r in sp.solve(sp.Eq(S1o, 8*S2o), A) if r.is_real]
assert ro == [3] and ko.subs(A, 3) == R(9, 2) and 3 + ko.subs(A, 3) == R(15, 2)
assert F.I['J42'][2] == '⑤' and F.I['J42'][1][4] == r'\dfrac{15}2'
print('원문 J42: a=3, k=9/2, a+k=15/2 OK')

# ---------- 변형 ----------
B = 5
cub = x**3 - B*x**2
assert r'x^3-5x^2 & (x&lt;a)' in it['body'] and r'x^2+kx & (x\ge a)' in it['body'] and r'-16' in it['body'] and r'x\ge0' in it['body']
M = -16
kA = sp.expand((A**3 - B*A**2 - A**2)/A)                       # a>0: a^2+ka=a^3-5a^2
assert sp.expand(kA - (A**2 - 6*A)) == 0
XMIN = R(2*B, 3); CMIN = cub.subs(x, XMIN)
assert XMIN == R(10, 3) and CMIN == R(-500, 27) and CMIN < M

def fpw(av, kv):
    return lambda t: (cub.subs(x, t) if t < av else t**2 + kv*t)

def true_min(av, kv=None):
    """x>=0에서 f의 최솟값(정확): 후보 = 0, 삼차 극소(있으면), 접합점, 꼭짓점(있으면)."""
    if kv is None: kv = kA.subs(A, av)
    cs = [sp.Integer(0)]
    if XMIN < av: cs.append(CMIN)
    cs.append(av**2 + kv*av)
    v = -kv/2
    if v > av: cs.append(v**2 + kv*v)
    return min(cs)

def num_min(av, kv=None, N=4000, X=12):
    if kv is None: kv = kA.subs(A, av)
    f = fpw(av, kv)
    return min(float(f(R(i*X, N))) for i in range(0, N + 1))

# true_min이 격자 최솟값과 맞는지 표본 확인
for av in (R(1, 2), 1, 2, R(5, 2), 3, R(10, 3), R(7, 2), 4, 5, 6):
    assert abs(float(true_min(av)) - num_min(av)) < 0.02, av

# 전수(양수 a 격자 + 정확 판정): 최솟값 -16인 a는 2뿐
sols = [av for av in (R(i, 600) for i in range(1, 6001)) if true_min(av) == M]
assert sols == [2], sols
# 연속 함수 g(a)=true_min(a)+16 의 부호: (0,2)에서 양, a>2에서 음 → 근 하나
assert all(true_min(R(i, 100)) > M for i in range(1, 200)) and all(true_min(R(i, 100)) < M for i in range(201, 1201))
av = 2; kv = kA.subs(A, av); assert kv == -8
z = -kv
assert all(fpw(av, kv)(R(i, 10)) < 0 for i in range(1, 80)) and fpw(av, kv)(8) == 0 and fpw(av, kv)(0) == 0
assert all(cub.subs(x, -R(i, 10)) < 0 for i in range(1, 50))                  # x<0에서 x축 아래: 둘러싸인 부분은 [0,8]
S = sp.integrate(-cub, (x, 0, 2)) + sp.integrate(-(x**2 - 8*x), (x, 2, 8))
assert sp.integrate(-cub, (x, 0, 2)) == R(28, 3) and sp.integrate(-(x**2 - 8*x), (x, 2, 8)) == 72 and S == R(244, 3)
ansv = 3*S
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert CH[it['ans'] - 1] == ansv == 244
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in {5, 3, 0, -16, 16} and ansv != R(15, 2)
print('정답 유일: a=2, k=-8, S=244/3 → 3S=244 → 선지', it['ans'])

# ---------- 갈래 · 조건마다 따로 적용한 후보표 ----------
def S_of(av):
    """연속 k=a^2-6a인 f에서 그래프와 x축으로 둘러싸인 부분의 넓이(0<a<5)."""
    kv = kA.subs(A, av); zz = -kv
    assert zz > av
    return sp.integrate(-cub, (x, 0, av)) + sp.integrate(-(x**2 + kv*x), (x, av, zz))
vert = sorted(r for r in sp.solve(sp.Eq(-(kA)**2/4, M), A) if r.is_real and r > 0 and -kA.subs(A, r)/2 > 0)
junc = sorted((r for r in sp.solve(sp.Eq(A**3 - B*A**2, M), A) if r.is_real and r > 0), key=float)
assert vert == [2, 4] and junc == [R(1, 2) + sp.sqrt(17)/2, 4]
assert sp.factor(A**3 - 5*A**2 + 16) == (A - 4)*(A**2 - A - 4)
one_pt = [r for r in vert if fpw(r, kA.subs(A, r))(4) == M]       # 한 점 확인: x=4에서 값 -16 → 둘 다 통과
cubchk = [r for r in vert + junc if r <= XMIN]                    # 삼차 조각 극소점 판정
vtxchk = [r for r in vert + junc if not (-kA.subs(A, r)/2 > r and (lambda kv: -kv**2/4)(kA.subs(A, r)) < M)]   # 꼭짓점이 a 오른쪽에서 -16 아래로 내려가지 않음
assert one_pt == [2, 4]
assert sorted(set(cubchk), key=float) == [2, R(1, 2) + sp.sqrt(17)/2]
assert sorted(set(vtxchk), key=float) == [2, 4]
assert set(cubchk) & set(vtxchk) == {2}
print('후보표: 연속+꼭짓점 값 -16 → a=2,4 | 연속+접합점 값 -16 → a=4,(1+√17)/2 | 한 점(x=4에서 -16) → 2,4 (버리지 못함)'
      ' | +삼차 극소 판정 → 2,(1+√17)/2 | +꼭짓점 자리 판정 → 2,4 | 둘 다 → 2')
for r in vert + junc[:1]:
    print(f'  a={r}: k={sp.simplify(kA.subs(A, r))}, x≥0 최솟값 {sp.nsimplify(true_min(r)) if r.is_rational else float(true_min(r))}')
# a=0 갈래(연속을 a로 나누지 않으면 k 자유): k=-8이면 최솟값 -16, 넓이 256/3 → '양수 a'가 버림
S0 = sp.integrate(-(x**2 - 8*x), (x, 0, 8)); assert S0 == R(256, 3)
# 첫 갈래 a=4 값
S4 = S_of(4); assert S4 == R(256, 3) and 3*S4 in CH and CH.index(3*S4) == 3
# 오답 ⑤: 삼차 부분을 x^3+5x^2로
Wabs = sp.integrate(x**3 + 5*x**2, (x, 0, 2)) + 72; assert Wabs == R(268, 3) and 3*Wabs == CH[4]
# 원문 습관값(접합점이 영점 오른쪽 → [0,5] 삼차곡선만)은 다른 값
H = sp.integrate(-cub, (x, 0, 5)); assert H == R(625, 12) and 3*H not in CH
print('갈래: a=4(첫 갈래, 삼차 극소가 버림) → ④ 256 / (1+√17)/2(꼭짓점 자리가 버림) / a=0(양수 a가 버림, 값 256) / a=2 정답 ③ / ⑤ 절댓값 실수 / ①② 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 범위 0<a<=10/3의 첫 정수 a=1은 실패
assert true_min(1) == R(-25, 4) != M
# ② 범위 논법: 0<a<=10/3에서 3S의 범위 안에 선지 둘 이상
Sa = sp.expand(sp.integrate(-cub, (x, 0, A)) + sp.integrate(-(x**2 + kA*x), (x, A, -kA)))
assert sp.degree(Sa, A) == 6 and sp.expand(Sa.subs(A, 2) - S) == 0 and sp.expand(Sa.subs(A, 4) - S4) == 0
vals = [3*Sa.subs(A, R(i, 300)) for i in range(1, 1001)]
left = [c for c in CH if min(vals) <= c <= max(vals)]
assert len(left) >= 2 and ansv in left, left
print('  범위 논법: 0<a≤10/3에서 3S', float(min(vals)), '~', float(max(vals)), '남는 선지', left)
# ③ 구간 끝 일치: a=10/3에서의 값은 선지에 없음, 꼭짓점=접합점인 a=4는 오답 ④
assert 3*Sa.subs(A, XMIN) not in CH and 3*Sa.subs(A, 4) == CH[3]
# ④ 선지 소거: 꼭짓점 방정식의 두 후보 값이 모두 선지에 있음
assert all(3*S_of(r) in CH for r in vert)
# ⑤ 선지 역대입: 선지마다 a의 6차방정식, 0<a<=10/3의 실근 중 최솟값 -16을 만족하는 것은 244의 a=2뿐
for c in CH:
    P_ = sp.Poly(sp.expand(3*Sa - c), A)
    assert P_.degree() == 6
    rs = [r for r in P_.nroots(n=30) if abs(sp.im(r)) < 1e-12 and 0 < sp.re(r) <= float(XMIN) + 1e-9]
    ok = [r for r in rs if abs(float(true_min(sp.nsimplify(sp.re(r), rational=True))) - M) < 1e-6]
    assert (len(ok) == 1 and abs(ok[0] - 2) < 1e-9) if c == ansv else not ok, (c, rs, ok)
# ⑥ 첫 갈래: a=4는 오답
assert 3*S4 != ansv
print('우회로: 정수 짐작 a=1 실패 / 범위 논법 선지 둘 이상 / 구간 끝 a=10/3 값 선지 없음 / 선지 소거 없음 / 역대입 6차방정식 / 첫 갈래 a=4 오답')

# ---------- 조건 빼 보기 ----------
# '양수 a' 빼기: a=0이면 연속이 k와 무관 → k=-8로 최솟값 -16, 값 256/3
f0 = lambda t: (cub.subs(x, t) if t < 0 else t**2 - 8*t)
assert min(f0(R(i, 100)) for i in range(0, 1001)) == M and 3*S0 != ansv
print('ABLATION 18 양수 a: 필요(빼면 a=0, k=-8도 되어 3S=256)')
assert len({3*Sa.subs(A, v) for v in (R(1, 2), 1, R(3, 2))}) == 3
print('ABLATION 18 최솟값 -16: 필요(빼면 a가 정해지지 않음)')
assert all(cub.subs(x, -t) < -10**4 for t in (30, 50))
print('ABLATION 18 x≥0: 필요(빼면 x→-∞에서 f→-∞라 최솟값이 없음)')
kk = sp.Symbol('kk', real=True)
alt = [(1, -8), (R(3, 2), -8)]                                   # 연속을 빼면 k=-8이고 a≤10/3이면 최솟값 -16 (a=1, 3/2 등)
for av_, kv_ in alt:
    assert true_min(av_, kv_) == M
assert len({sp.integrate(-cub, (x, 0, av_)) + sp.integrate(-(x**2 + kv_*x), (x, av_, 8)) for av_, kv_ in alt}) == 2
print('ABLATION 18 연속: 필요(빼면 a가 묶이지 않아 넓이가 하나로 정해지지 않음)')
print('ALL OK')
