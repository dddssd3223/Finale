# -*- coding: utf-8 -*-
# A18 2판 (22회 18번 후보, 원문 M31, db_ref 'M31 킬러 설계A') 검증
# 원문 풀이 · a 정확 후보 + 격자 전수 · 정답 유일 · 선지 등차 · 갈래별 값과 버리는 판정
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
assert it['cand'] == 'A18' and it['key'] == 'M31' and it['ans'] == 1 and it['db_ref'] == 'M31 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', r'\sum', 'Σ', '최솟값', '최댓값', '|f', 'f(x)|', '미분가능', '수직선', '속도'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert len(re.findall(r'\\\[', it['cond'][1][1])) == 1 and r'\[' not in it['cond'][0][1]   # 조건 식은 \[ \] 한 줄
assert it['body'].rstrip().endswith('값은?') and r'f(x)=2x^3-3(a+1)x^2+6ax' in it['body'] and r'f(|x|)=t' in it['body'] and r'\(f(k-1)\)' in it['body']
assert r'k=\dfrac{5a}{2}-6' in it['body'] and r'p=f(k)' in it['cond'][1][1] and r'\lim_{t\to p+}g(t)-\lim_{t\to p-}g(t)=4' in it['cond'][1][1]

# ---------- 공통: 방정식 f(|x|)=t의 서로 다른 실근의 개수 (정확 계산) ----------
def make(fx):
    fv = lambda u: sp.expand(fx.subs(x, u))
    cps = sorted(set(sp.Poly(sp.diff(fx, x), x).real_roots()), key=float)
    def g(t):
        rr = set(sp.Poly(sp.expand(fx - t), x).real_roots())
        return 2*len([r for r in rr if r > 0]) + (1 if fv(0) == t else 0)
    def levels():   # g가 바뀔 수 있는 높이: 가운데 값과 양의 임계점에서의 값
        return sorted({fv(0)} | {fv(c) for c in cps if c > 0}, key=float)
    def lim(t, side):   # 한쪽 극한: 이웃한 높이 사이의 한 점에서 센다(그 사이에서 g는 일정)
        L = levels(); eps = R(1, 4) * min([abs(u - v) for u in L for v in L if u != v] + [abs(t - u) for u in L if u != t] + [1])
        return g(t + side*eps)
    return fv, g, lim, cps, levels

# ---------- 원문 M31 ----------
fo = x**3 - 3*x**2 - 9*x + 10
def go(t):
    if t < 0: return 0
    rr = set(sp.Poly(fo - t, x).real_roots()) | set(sp.Poly(fo + t, x).real_roots())
    return len(rr)
assert sp.solve(sp.diff(fo, x), x) == [-1, 3] and fo.subs(x, -1) == 15 and fo.subs(x, 3) == -17
ho = lambda t: go(t) - go(t - 2)
cand = sorted({0, 15, 17, 2, 17, 19})
disc = [c for c in cand if not (ho(c - R(1, 7)) == ho(c) == ho(c + R(1, 7)))]
assert disc == [0, 2, 15, 19] and sum(disc) == 36
assert all(ho(R(i, 4)) == ho(R(i, 4) + R(1, 8)) for i in range(-8, 100) if all(abs(R(i, 4) - c) > R(1, 4) for c in cand))
assert F.I['M31'][2] == '⑤' and F.I['M31'][1][4] == '36'
print('원문 M31: h(t)=g(t)-g(t-2)의 불연속점 0, 2, 15, 19 (t=17에서 지워짐), 합 36 (⑤) OK')

# ---------- 변형 ----------
fa = 2*x**3 - 3*(A + 1)*x**2 + 6*A*x
assert sp.expand(sp.diff(fa, x) - 6*(x - 1)*(x - A)) == 0
K = 5*A/2 - 6
def setup(av, kfun=lambda a_: 5*a_/2 - 6, jump=4):
    fx = fa.subs(A, av); fv, g, lim, cps, levels = make(fx)
    def condG():
        L = levels(); pts = list(L) + [(L[i] + L[i + 1])/2 for i in range(len(L) - 1)] + [L[0] - 1, L[-1] + 1]
        return any(g(t) == 1 for t in pts)
    def condN():   # (나) p=f(k)에서 오른쪽 극한 - 왼쪽 극한 = jump
        p = fv(kfun(av)); return lim(p, 1) - lim(p, -1) == jump
    return fv, g, condG, condN
Qx = sp.expand(fa.subs(x, K - 1))   # 묻는 값 f(k-1): a의 삼차식
assert sp.expand(4*Qx - (5*A - 14)*(10*A**2 - 101*A + 238)) == 0 and sp.degree(Qx, A) == 3
# (나)의 근거: 개수가 4 늘어나는 높이는 극솟값뿐(격자에서 모든 높이를 확인)
for av in [R(i, 12) for i in range(1, 60) if i != 12]:
    fv, g, lim, cps, levels = make(fa.subs(A, av))
    mval = fv(max(cps)) if True else None   # x>0의 극소점은 큰 임계점
    ups = [t for t in levels() if lim(t, 1) - lim(t, -1) == 4]
    assert ups == [mval] or (mval == 0 and ups == []), (av, ups)
# 정확 후보: f(k)=f(1) 또는 f(k)=f(a)
def exact_cands(kexpr=K):
    out = set()
    for e in (fa.subs(x, kexpr) - fa.subs(x, 1), fa.subs(x, kexpr) - fa.subs(x, A)):
        for r in sp.Poly(sp.expand(e), A).real_roots():
            out.add(sp.nsimplify(r))
    return sorted(out, key=float)
assert sp.expand(fa - fa.subs(x, A) - 2*(x - A)**2*(x - (3 - A)/2)) == 0 and sp.expand(fa - fa.subs(x, 1) - 2*(x - 1)**2*(x - (3*A - 1)/2)) == 0
CA = exact_cands()
assert set(CA) == {R(14, 5), 4, R(11, 2), R(5, 2)}, CA
sols = [av for av in CA if av > 0 and setup(av)[2]() and setup(av)[3]()]
assert sols == [R(5, 2)]
grid = [R(i, 36) for i in range(1, 36*7) if i != 36]
for av in grid:
    _, _, cG, cN = setup(av)
    if cG() and cN(): assert av == R(5, 2), av
aA = sols[0]; fvA, gA, _, _ = setup(aA)
kA = 5*aA/2 - 6; ansv = fvA(kA - 1)
assert aA.q != 1 and kA == R(1, 4) and ansv == Qx.subs(A, aA)
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
inter = {2, 3, 1, 6, 5, 4, aA, kA, kA - 1, fvA(aA), fvA(1), fvA(0)}
assert ansv not in inter and -ansv not in inter
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert not set(it['choices']) & set(v_['choices']), k_
print('정답 유일: a =', aA, '(비정수), k =', kA, '→ 선지', it['ans'])

# ---------- 갈래별 판정 · 값 ----------
br = {av: Qx.subs(A, av) for av in CA}
assert br[R(14, 5)] == 0 and br[4] == -9 and br[R(11, 2)] == R(-405, 8) and br[R(11, 2)] not in CH
# a=14/5: k=1 (임계점 1을 극소점으로 둔 갈래). (가) 통과, (나) 실패: a>1이라 x=1은 극대점, 개수가 줄어듦
fv, g, cG, cN = setup(R(14, 5)); assert 5*R(14, 5)/2 - 6 == 1 and cG() and not cN() and fv(1) > fv(R(14, 5)) > 0
# a=4: k=a (극소점 a). (나) 통과, (가) 실패: 극솟값 f(4)=-16<0, g(0)=5
fv, g, cG, cN = setup(sp.Integer(4)); assert 5*4/2 - 6 == 4 and cN() and not cG() and fv(4) == -16 and g(0) == 5
# a=11/2: a<1 가정의 다른 교점 (3a-1)/2 — a<1과 모순(그리고 (나)도 실패)
fv, g, cG, cN = setup(R(11, 2)); assert 5*R(11, 2)/2 - 6 == (3*R(11, 2) - 1)/2 and not cN()
# 정답: k=(3-a)/2 (극솟값 수평선의 다른 교점)
assert kA == (3 - aA)/2 and fvA(kA) == fvA(aA) == R(25, 8) and gA(0) == 1
inG = lambda av: R(1, 3) < av < 3 and av != 1
assert [av for av in (R(14, 5), sp.Integer(4)) if not inG(av)] == [4]   # 두 탈락 갈래를 서로 다른 판정이 버림
assert all(setup(av)[2]() == inG(av) for av in [R(i, 12) for i in range(1, 48)] if av != 1)
assert CH.index(br[4]) == 1 and CH.index(br[R(14, 5)]) == 2
# 첫 갈래 함정: k를 임계점(1 또는 a)으로 두는 두 갈래가 먼저 잡히고 둘 다 오답, 정답은 셋째 교점 갈래
first = sorted([sp.solve(sp.Eq(K, 1), A)[0], sp.solve(sp.Eq(K, A), A)[0]])
assert first == [R(14, 5), 4] and aA not in first
# (나)를 거꾸로(줄어듦) 읽으면 a=14/5 → ③
rev = [av for av in CA + grid if setup(av, jump=-4)[2]() and setup(av, jump=-4)[3]()]
assert rev == [R(14, 5)], rev   # 극댓값 높이: f(k)=f(1)(a>1) 또는 f(a)(a<1)의 후보 중 a=14/5만 남음(격자에도 다른 해 없음)
print('갈래: a=14/5(k=1, 먼저 잡힘, x=1이 극대점이라 버림) → ③ / a=4(k=a, 골짜기<가운데라 (가)가 버림) → ② / a=11/2(모순, 선지 밖) / a=5/2(셋째 교점) 정답 ① · ④⑤ 채움')

# ---------- 우회로 여섯 ----------
Q = lambda av: Qx.subs(A, av)
# ① 정수 짐작: (가) 범위 안 정수 a=2
fv, g, cG, cN = setup(sp.Integer(2)); assert not cN() and Q(2) == -76 and Q(2) not in CH
# ② 범위 논법: (가) 범위에서 Q는 증가, 선지 9, 18만 지워짐
dQ = sp.diff(Qx, A); assert all(r > 3 for r in sp.Poly(dQ, A).real_roots()) and dQ.subs(A, 1) > 0
inr = [c for c in CH if Q(R(1, 3)) < c < Q(3)]; assert inr == [-18, -9, 0], inr
# ③ 구간 끝 일치
assert Q(R(1, 3)) == R(-68413, 108) and Q(3) == R(25, 4) and Q(1) == R(-1323, 4) and not {Q(R(1, 3)), Q(3), Q(1)} & set(CH)
# ④ 선지 소거: (가) 없이 다섯 값 모두 어떤 양수 a에서 나옴
roots = {c: [r for r in sp.Poly(sp.expand(4*(Qx - c)), A).real_roots()] for c in CH}
assert all(any(r > 0 for r in rs) for rs in roots.values())
# ⑤ 선지 역대입: 선지마다 삼차방정식. 범위 안 근과 판정
inside = {c: [r for r in rs if inG(r)] for c, rs in roots.items()}
assert inside[-18] == [R(5, 2)] and inside[0] == [R(14, 5)] and inside[9] == [] and inside[18] == []
r9 = inside[-9]; assert len(r9) == 1 and sp.simplify(r9[0] - (445 - sp.sqrt(33225))/100) == 0
assert all(sp.Poly(sp.expand(4*(Qx - c)), A).is_irreducible for c in (9, 18))   # 유리근 없음
# -9의 범위 안 근(무리수)에서 (나) 실패: k는 a도 (3-a)/2도 아님(셋째 교점까지 따져야 지워짐)
r = r9[0]; kr = 5*r/2 - 6
assert sp.simplify(kr - r) != 0 and sp.simplify(kr - (3 - r)/2) != 0 and float(kr) > 0
fr = sp.lambdify(x, fa.subs(A, r)); assert abs(fr(float(kr)) - fr(float(r))) > 0.1
assert sp.Poly(sp.expand(4*(Qx + 18)), A).as_expr() == 50*A**3 - 645*A**2 + 2604*A - 3260
# ⑥ 첫 갈래: 위에서 확인(a=14/5, 4 둘 다 오답)
print('우회로: 정수 a=2 → -76 선지 없음 / 범위 논법은 9·18만 지움(셋 남음) / 구간 끝 값 선지 없음 / 선지 소거 없음 / 역대입은 선지마다 삼차방정식, -9는 무리근 2.63에서 셋째 교점 판정 필요 / 첫 갈래 둘 다 오답')

# ---------- 조건 빼 보기 ----------
onlyN = [av for av in CA if setup(av)[3]()]
assert onlyN == [R(5, 2), 4], onlyN
print('ABLATION 18 (가): 필요(빼면 a=4, 5/2 둘 → -9, -18)')
s_ = [R(2, 5), R(1, 2), R(2, 1)]
assert len({Q(v) for v in s_ if setup(v)[2]()}) == 3
print('ABLATION 18 (나): 필요(빼면 1/3<a<3의 a마다 값이 다름)')
print('ABLATION 18 (나)의 방향: 필요(거꾸로 쓰면 a=14/5)')
# 개수가 2 늘어나는 높이는 가운데 값 0(U)뿐 → f(k)=0 = (5a-12)(10a^2-87a+180)/4
assert sp.expand(4*fa.subs(x, K) - (5*A - 12)*(10*A**2 - 87*A + 180)) == 0
assert all(not inG(r) for r in sp.Poly(10*A**2 - 87*A + 180, A).real_roots())
assert setup(R(12, 5), jump=2)[2]() and setup(R(12, 5), jump=2)[3]()
two = [av for av in grid if setup(av, jump=2)[2]() and setup(av, jump=2)[3]()]
assert two == []
print('ABLATION 18 (나)의 4: 필요(2로 바꾸면 해가 a=12/5(k=0)로 바뀜, 값', Q(R(12, 5)), ')')
print('ALL OK')
