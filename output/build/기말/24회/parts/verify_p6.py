# -*- coding: utf-8 -*-
# A18 2판 (24회 18번 후보, 원문 J42, db_ref 'J42 킬러 설계B') 검증
# 원문 값 · (가)(나) 정확 판정과 격자 전수 · 조건마다 따로 적용한 후보표 · 정답 유일 · 선지 등차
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
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 1
assert "판='J42-2'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note'] and '후보표' in it['note']
assert 'A18_1판' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
for w_ in ('4번', '6번', '7번', '8번', '10번', '12번', '13번', '14번', '15번', '16번', 'S1', 'S2', '17번', '12회'):
    assert w_ in it['note'], w_
full = it['body'] + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '역함수', '대칭', '이등분', '보기', '경우', 'dy', '이러한', '이와 같은', '최솟값'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0]
for w_ in ('3/2', 'a=1', '13/2', '55', '50', '5/4', '꼭짓점', '셋째 근'):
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
g = x**3 - 4*x**2 + 8*x
C = R(3, 2); M = R(169, 24); K0 = R(13, 2); AN = R(3, 2); AW = 1; BND = R(5, 4)
assert r'x^3-4x^2+8x & (x&lt;a)' in it['body'] and r'-\dfrac32x^2+kx & (x\ge a)' in it['body']
assert r'f(x)\le x^3-4x^2+8x' in it['cond'][0][1] and r'\dfrac{169}{24}' in it['cond'][1][1]
kA = sp.expand((g.subs(x, A) + C*A**2)/A)                         # a>0: -3/2 a^2 + k a = g(a)
assert sp.expand(kA - (A**2 - R(5, 2)*A + 8)) == 0
h = lambda kv: -C*x**2 + kv*x
# g 증가, 꼭짓점 k/3 이 항상 a 오른쪽, k>0
assert sp.expand(sp.diff(g, x) - (3*(x - R(4, 3))**2 + R(8, 3))) == 0
assert sp.expand(kA/3 - A - ((A - R(11, 4))**2 + R(7, 16))/3) == 0
assert sp.expand(kA - ((A - R(5, 4))**2 + R(103, 16))) == 0
# (가)의 인수분해: g - h = x(x-a)(x-5/2+a)
assert sp.expand(g - h(kA) - x*(x - A)*(x - R(5, 2) + A)) == 0

def cond_ga(av, kv=None):
    """(가) 정확 판정: x>=a에서 g-h>=0. 연속이면 셋째 근 5/2-a <= a, 아니면 근 사이 부호를 직접 판정."""
    if kv is None:
        return R(5, 2) - av <= av
    P = sp.Poly(sp.expand(g - h(kv)), x)
    rts = sorted(r for r in P.real_roots() if r > av)
    pts_ = [av] + rts + [(max(rts) if rts else av) + 1]
    mids = [(pts_[i] + pts_[i + 1])/2 for i in range(len(pts_) - 1)]
    return all((g - h(kv)).subs(x, m) >= 0 for m in mids) and (g - h(kv)).subs(x, av) >= 0

def fmax(av, kv=None):
    """f의 최댓값(정확): g 증가이므로 x<a 부분의 상한은 g(a). 꼭짓점이 a 오른쪽이면 꼭짓점 값."""
    if kv is None: kv = kA.subs(A, av)
    cands = [g.subs(x, av), h(kv).subs(x, av)]
    v = kv/(2*C)
    if v > av: cands.append(h(kv).subs(x, v))
    return max(cands)

def num_check(av, kv=None, N=3000):
    if kv is None: kv = kA.subs(A, av)
    av_ = float(av); kv_ = float(kv)
    xs = [av_ + 12*i/N for i in range(N + 1)]
    ga = min((t**3 - 4*t**2 + 8*t) - (-1.5*t*t + kv_*t) for t in xs) >= -1e-9
    xl = [av_ - 8 + 8*i/N for i in range(N)]
    mx = max(max(t**3 - 4*t**2 + 8*t for t in xl), max(-1.5*t*t + kv_*t for t in xs))
    return ga, mx

for av in (R(1, 2), 1, R(5, 4), R(3, 2), 2, 3, R(7, 2), 4, 6):
    ga, mx = num_check(av)
    assert ga == cond_ga(av), av
    assert abs(mx - float(fmax(av))) < 1e-3, av

# 전수(양수 a 격자 + 정확 판정): (가)(나)를 모두 만족시키는 a는 3/2뿐
grid = [R(i, 240) for i in range(1, 240*12 + 1)]
sols = [av for av in grid if cond_ga(av) and fmax(av) == M]
assert sols == [AN], sols
# (나)만: k^2/6=169/24 ⇔ k=13/2 ⇔ a∈{1,3/2} (k>0, 꼭짓점 항상 오른쪽이므로 연속 a 전체에서 정확)
nsol = sorted(r for r in sp.solve(sp.Eq(kA**2/6, M), A) if r.is_real and r > 0)
assert nsol == [AW, AN] and sp.factor(2*(kA - K0)) == (A - 1)*(2*A - 3)
assert [av for av in grid if fmax(av) == M] == [AW, AN]
av = AN; kv = kA.subs(A, av); assert kv == K0
assert sp.solve(h(kv), x) == [0, R(13, 3)] and R(13, 3) > av + 1
S = sp.integrate(h(kv), (x, av, av + 1)); assert S == R(55, 8)
ansv = 8*S
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] == 5
assert CH[it['ans'] - 1] == ansv == 55
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in {4, 8, 169, 24} and ansv != R(15, 2)
print('정답 유일: a=3/2, k=13/2, S=55/8 → 8S=55 → 선지', it['ans'])

# ---------- 갈래 · 조건마다 따로 적용한 후보표 ----------
def S8(av):
    kv = kA.subs(A, av)
    assert kv/C >= av + 1
    return 8*sp.integrate(h(kv), (x, av, av + 1))
assert S8(AW) == 50 and CH.index(50) == 1 and '50' in it['wrongs']
cand_n = nsol                                                     # 연속 + (나)
ga_only = [av for av in grid if cond_ga(av)]                      # 연속 + (가)만: a>=5/4 구간
assert ga_only[0] == BND and len(ga_only) > 100
pts = [None, 2, 3, 4, 5, 6, 7, 8, 9, 10]                          # None: x=a(등호)
def one_pt(av):
    kv = kA.subs(A, av)
    return all((g - h(kv)).subs(x, av if p is None else p) >= 0 for p in pts if p is None or p >= av)
pt_pass = [r for r in cand_n if one_pt(r)]
full_pass = [r for r in cand_n if cond_ga(r)]
assert pt_pass == [AW, AN]                                        # 한 점 확인으로는 버리지 못함
assert full_pass == [AN]
# a=1이 깨지는 곳은 (1, 3/2) 안뿐: 정수점에서는 성립
assert all((g - h(K0)).subs(x, 1 + R(i, 20)) < 0 for i in range(1, 10))
assert all((g - h(K0)).subs(x, t) >= 0 for t in range(2, 30))
# k=-13/2 갈래: 실수 a 없음
assert [r for r in sp.solve(sp.Eq(kA, -K0), A) if r.is_real] == []
print('후보표: 연속+(나) → a=1,3/2 | 연속+(가)만 → a≥5/4(구간) | (가) 한 점(x=a, 2..10) → 1,3/2 (버리지 못함) | +(가) 구간 부호 → 3/2')
print('갈래: a=1(첫 갈래, (가) 구간 판정이 버림) → ② 50 / k=-13/2(실근 없음) / a=3/2 정답 ③ / ①④⑤ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 정수 a 중 (나)를 만족시키는 것은 1뿐이고 오답
ints = [n for n in range(1, 40) if fmax(sp.Integer(n)) == M]
assert ints == [1] and not cond_ga(sp.Integer(1))
# ② 범위 논법: (가)만의 범위 a>=5/4에서 8S(연속만 쓴 a의 증가 삼차식)는 419/8 이상 → ①② 지워지고 ③④⑤ 셋이 남음
Sa = sp.expand(8*sp.integrate(h(kA), (x, A, A + 1)))
assert Sa == 8*A**3 - 28*A**2 + 42*A + 28 and Sa.subs(A, AN) == ansv and Sa.subs(A, AW) == 50
assert sp.discriminant(sp.diff(Sa, A), A) < 0 and sp.Poly(Sa, A).LC() > 0                       # 증가
vals = [Sa.subs(A, BND + R(i, 100)) for i in range(0, 600)]
left = [c for c in CH if min(vals) <= c <= max(vals)]
assert left == [55, 60, 65], left
# ③ 구간 끝 일치: a=5/4의 값은 선지에 없음
assert Sa.subs(A, BND) == R(419, 8) and Sa.subs(A, BND) not in CH
# ④ 선지 소거: (나)의 두 후보 값이 모두 선지에 있음
assert all(Sa.subs(A, r) in CH for r in cand_n)
# ⑤ 선지 역대입: 연속만 쓰면 선지마다 삼차방정식, 그 실근 중 (가)(나)를 만족시키는 것은 55의 3/2뿐
for c in CH:
    P_ = sp.Poly(Sa - c, A); assert P_.degree() == 3
    rs = [r for r in P_.real_roots() if r > 0]
    ok = [r for r in rs if cond_ga(r) and fmax(r) == M]
    assert (ok == [AN]) if c == ansv else not ok, (c, rs, ok)
# (나)까지 쓴 뒤의 넓이 식: -12a^2+40a+22, ④⑤는 실근 없음(note 약점)
Sk = sp.expand(8*sp.integrate(h(K0), (x, A, A + 1))); assert Sk == -12*A**2 + 40*A + 22
assert [c for c in CH if not [r for r in sp.solve(sp.Eq(Sk, c), A) if r.is_real]] == [60, 65]
# ⑥ 첫 갈래: a=1은 오답
assert S8(AW) != ansv
print('우회로: 정수 짐작 a=1 오답 / 범위 논법 선지 셋 남음 / 구간 끝 a=5/4 값 선지 없음 / 선지 소거 없음 / 역대입 삼차방정식 / 첫 갈래 a=1 오답')

# ---------- 조건 빼 보기 ----------
assert {S8(r) for r in cand_n} == {50, 55}
print('ABLATION 18 (가): 필요(빼면 a=1, 3/2 둘, 8S=50, 55)')
assert len({Sa.subs(A, v) for v in (BND, 3, 4)}) == 3 and all(cond_ga(v) for v in (BND, 3, 4))
print('ABLATION 18 (나): 필요(빼면 a≥5/4 전체, 값이 정해지지 않음)')
alt = [(AN, K0), (R(8, 5), K0)]                                   # 연속 없이 (가)(나)를 만족시키는 쌍 둘
for av_, kv_ in alt:
    assert cond_ga(av_, kv_) and fmax(av_, kv_) == M, (av_, kv_)
    ga_, mx_ = num_check(av_, kv_); assert ga_ and abs(mx_ - float(M)) < 1e-3
assert len({8*sp.integrate(h(kv_), (x, av_, av_ + 1)) for av_, kv_ in alt}) == 2
print('ABLATION 18 연속: 필요(빼면 k=13/2에서 a=3/2, 8/5 등이 되어 값이 하나로 정해지지 않음)')
print('ALL OK')
