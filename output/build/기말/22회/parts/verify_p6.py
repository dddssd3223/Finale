# -*- coding: utf-8 -*-
# A18 (22회 18번 후보, 원문 M31, db_ref 'M31 킬러 설계A') 검증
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
assert it['body'].rstrip().endswith('값은?') and r'f(x)=2x^3-3(a+1)x^2+6ax' in it['body'] and r'f(|x|)=t' in it['body'] and r'\(f(8)\)' in it['body']
assert r'4a-\dfrac12' in it['cond'][1][1]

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
P = 4*A - R(1, 2)
def setup(av, mu=R(-1, 2), drop=4):
    fx = fa.subs(A, av); fv, g, lim, cps, levels = make(fx)
    def condG():   # (가) g(t)=1인 t가 존재: g는 levels와 그 사이 · 바깥의 대표점만 보면 된다
        L = levels(); pts = list(L) + [(L[i] + L[i + 1])/2 for i in range(len(L) - 1)] + [L[0] - 1, L[-1] + 1]
        return any(g(t) == 1 for t in pts)
    def condN():   # (나) p=f(4a+mu)에서 왼쪽 극한 - 오른쪽 극한 = drop
        p = fv(4*av + mu); return lim(p, -1) - lim(p, 1) == drop
    return fv, g, condG, condN
# 정확 후보: (나)가 성립하면 p는 극댓값(양의 임계점에서의 값) → f(4a-1/2)=f(1) 또는 f(4a-1/2)=f(a)
def exact_cands(mu=R(-1, 2)):
    Pm = 4*A + mu; out = set()
    for e in (fa.subs(x, Pm) - fa.subs(x, 1), fa.subs(x, Pm) - fa.subs(x, A)):
        for r in sp.Poly(sp.expand(e), A).real_roots():
            out.add(sp.nsimplify(r))
    return sorted(out, key=float)
CA = exact_cands()
assert sp.expand(fa - fa.subs(x, A) - 2*(x - A)**2*(x - (3 - A)/2)) == 0 and sp.expand(fa - fa.subs(x, 1) - 2*(x - 1)**2*(x - (3*A - 1)/2)) == 0
assert set(CA) == {0, R(1, 6), R(3, 8), R(4, 9)}, CA
sols = []
for av in CA:
    if av <= 0: continue
    _, _, cG, cN = setup(av)
    if cG() and cN(): sols.append(av)
assert sols == [R(4, 9)]
# 격자 전수(양수 a): 정답 말고는 (가) · (나)를 함께 만족시키는 a가 없음
grid = [R(i, 36) for i in range(1, 36*4)]
for av in grid:
    if av in (1,): continue
    _, _, cG, cN = setup(av)
    if cG() and cN(): assert av == R(4, 9), av
aA = sols[0]; fvA, gA, _, _ = setup(aA)
ansv = fvA(8)
assert ansv == 768 and sp.expand(fa.subs(x, 8)) == 832 - 144*A
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0   # 오름차순 등차
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
inter = {2, 3, 6, 1, 4, R(1, 2), 8, R(23, 18), R(1, 3), 832, 144, fvA(1), fvA(aA), fvA(0), 1024}
assert ansv not in inter
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert not set(it['choices']) & set(v_['choices']), k_
print('정답 유일: a =', aA, '→ f(8) =', ansv, '(선지', it['ans'], ')')

# ---------- 갈래별 판정 · 값 ----------
br = {}
for av in CA:
    fv, g, cG, cN = setup(av) if av > 0 else (lambda u: fa.subs({A: av, x: u}), None, None, None)
    br[av] = fv(8)
assert br == {0: 832, R(1, 6): 808, R(3, 8): 778, R(4, 9): 768}
# a=3/8: 4a-1/2=1 (임계점 1로 둔 갈래). (가)는 통과, (나) 실패: a<1이라 x=1은 극소점, f(1)에서 개수는 늘어남
fv, g, cG, cN = setup(R(3, 8)); assert 4*R(3, 8) - R(1, 2) == 1 and cG() and not cN()
L = sorted([fv(0), fv(1), fv(R(3, 8))], key=float); assert fv(1) == min(L[1:]) and fv(R(3, 8)) > fv(1) > 0
# a=1/6: 4a-1/2=a (임계점 a로 둔 갈래). (나)는 통과, (가) 실패: 극솟값 f(1)=-1/2 < 0 = f(0), g(0)=5
fv, g, cG, cN = setup(R(1, 6)); assert 4*R(1, 6) - R(1, 2) == R(1, 6) and cN() and not cG() and fv(1) == R(-1, 2) and g(0) == 5
# a=4/9: 4a-1/2=(3-a)/2 (극댓값 수평선의 다른 교점), 극솟값 f(1)=1/3>0
assert 4*aA - R(1, 2) == (3 - aA)/2 == R(23, 18) and fvA(1) == R(1, 3) and gA(0) == 1
# (가)의 부등식 1/3<a<3은 탈락 갈래 중 a=1/6 하나만 버림(a=3/8은 통과) — 한 부등식이 두 갈래를 버리지 않음
inG = lambda av: R(1, 3) < av < 3 and av != 1
assert [av for av in (R(1, 6), R(3, 8)) if not inG(av)] == [R(1, 6)]
assert all(setup(av)[2]() == inG(av) for av in [R(i, 12) for i in range(1, 48)] if av != 1)
assert CH.index(br[R(3, 8)]) == 1 and CH.index(br[R(1, 6)]) == 4 and br[0] not in CH
print('갈래: a=3/8(임계점 1로 둠, 먼저 잡힘, 극소점이라 버림) → ② / a=1/6(임계점 a로 둠, 골짜기<가운데라 (가)가 버림) → ⑤ / a=0(양수 아님) / a=4/9 정답 ① · ③④ 채움')

# ---------- 우회로 여섯 ----------
Q = lambda av: 832 - 144*av
# ① 정수 짐작: (가) 범위 안 정수 a=1, 2
for n in (1, 2):
    fv, g, cG, cN = setup(sp.Integer(n)); assert not (cG() and cN()) and Q(n) not in CH
assert [Q(1), Q(2)] == [688, 544]
# ② 범위 논법: (가)만이면 400 < f(8) < 784 → 선지 768, 778 둘이 남음
inr = [c for c in CH if Q(3) < c < Q(R(1, 3))]; assert inr == [768, 778]
# ③ 구간 끝 일치
assert Q(R(1, 3)) == 784 and Q(3) == 400 and Q(R(1, 3)) not in CH and Q(3) not in CH and Q(1) not in CH
# ④ 선지 소거: (가)의 범위 없이는 다섯 값 모두 어떤 양수 a에서 나옴(f(8)=832-144a, a>0)
assert all(0 < (832 - c)/144 for c in CH)
# ⑤ 선지 역대입: 다섯 값의 a와 각각의 (가) · (나) 판정 — 판정마다 극솟값 부호와 극댓값 판정을 다시 해야 함
back = {c: R(832 - c, 144) for c in CH}
assert back == {768: R(4, 9), 778: R(3, 8), 788: R(11, 36), 798: R(17, 72), 808: R(1, 6)}
tab = {c: (setup(a_)[2](), setup(a_)[3]()) for c, a_ in back.items()}
assert tab == {768: (True, True), 778: (True, False), 788: (False, False), 798: (False, False), 808: (False, True)}
# ⑥ 첫 갈래: x=4a-1/2를 임계점(1 또는 a)으로 두는 두 갈래가 먼저 잡히고 둘 다 오답
first = sorted([sp.solve(sp.Eq(P, 1), A)[0], sp.solve(sp.Eq(P, A), A)[0]])
assert first == [R(1, 6), R(3, 8)] and aA not in first
print('우회로: 정수 짐작 1,2 → 688·544 선지 없음 / 범위 논법 768·778 둘 남음 / 구간 끝 784·400 / 선지 소거 없음 / 역대입은 다섯 a마다 (가)·(나) 재판정 / 첫 갈래 a=3/8·1/6 둘 다 오답')

# ---------- 조건 빼 보기 ----------
onlyN = [av for av in CA if av > 0 and setup(av)[3]()]
assert onlyN == [R(1, 6), R(4, 9)]
print('ABLATION 18 (가): 필요(빼면 a=1/6, 4/9 둘 → f(8)=808, 768)')
s_ = [R(2, 5), R(1, 2), R(2, 1)]
assert len({Q(v) for v in s_ if setup(v)[2]()}) == 3
print('ABLATION 18 (나): 필요(빼면 1/3<a<3의 a마다 값이 다름, 예: a=2/5 →', Q(R(2, 5)), ', a=1/2 →', Q(R(1, 2)), ')')
C0 = exact_cands(0)
assert [av for av in C0 if av > 0 and setup(av, 0)[2]() and setup(av, 0)[3]()] == []
print('ABLATION 18 (나)의 -1/2: 필요(0으로 바꾸면 후보', C0, '중 조건을 만족시키는 양수 a가 없음)')
assert [av for av in grid[::4] if av != 1 and setup(av, R(-1, 2), 2)[3]()] == []
print('ABLATION 18 (나)의 4: 필요(2로 바꾸면 양수 a에서 개수가 2 줄어드는 높이가 없어 해가 없음)')
print('ALL OK')
