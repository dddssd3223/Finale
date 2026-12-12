# -*- coding: utf-8 -*-
# A18 3판 (22회 18번 후보, 원문 M31, db_ref 'M31 킬러 설계A') 검증
# 원문 풀이 · 점프 크기 표 · a 정확 후보 + 격자 전수 · 정답 유일 · 선지 등차 · 갈래별 값과 버리는 판정
# · 우회로 여섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입 · 첫 갈래) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A = sp.Symbol('a', real=True); U = sp.Symbol('u', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M31' and it['ans'] == 1 and it['db_ref'] == 'M31 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
assert "판='M31-3'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', '모든', r'\sum', 'Σ', '최솟값', '최댓값', '|f', 'f(x)|', '미분가능', '수직선', '속도', '접선', '접하'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?') and r'y=x^3-3x^2-9x+10' in it['body'] and r'f(|x|)=t' in it['body'] and r'\(f(-1)\)의 값은?' in it['body']
assert r'\lim_{t\to 2+}g(t)-\lim_{t\to 2-}g(t)=2' in it['cond'][0][1] and r'g(t)=4' in it['cond'][1][1]

# ---------- 공통: 방정식 f(|x|)=t의 서로 다른 실근의 개수 (정확 계산) ----------
def make(fx):
    fv = lambda u: sp.expand(fx.subs(x, u))
    cps = sorted(set(sp.Poly(sp.diff(fx, x), x).real_roots()), key=float)
    def g(t):
        rr = set(sp.Poly(sp.expand(fx - t), x).real_roots())
        return 2*len([r for r in rr if r > 0]) + (1 if fv(0) == t else 0)
    def levels():   # g가 바뀔 수 있는 높이: 가운데 값과 양의 임계점에서의 값
        return sorted({fv(0)} | {fv(c) for c in cps if c > 0}, key=float)
    def lim(t, side):   # 한쪽 극한: 이웃한 높이 사이의 한 점에서 센다
        L = levels(); eps = R(1, 4) * min([abs(u - v) for u in L for v in L if u != v] + [abs(t - u) for u in L if u != t] + [1])
        return g(t + side*eps)
    def gmax():
        L = levels(); pts = list(L) + [(L[i] + L[i + 1])/2 for i in range(len(L) - 1)] + [L[0] - 1, L[-1] + 1]
        return max(g(t) for t in pts)
    return fv, g, lim, cps, levels, gmax

# ---------- 원문 M31 ----------
fo = x**3 - 3*x**2 - 9*x + 10
def go(t):
    if t < 0: return 0
    rr = set(sp.Poly(fo - t, x).real_roots()) | set(sp.Poly(fo + t, x).real_roots())
    return len(rr)
assert sp.solve(sp.diff(fo, x), x) == [-1, 3] and fo.subs(x, -1) == 15 and fo.subs(x, 3) == -17
ho = lambda t: go(t) - go(t - 2)
cand = sorted({0, 15, 17, 2, 19})
disc = [c for c in cand if not (ho(c - R(1, 7)) == ho(c) == ho(c + R(1, 7)))]
assert disc == [0, 2, 15, 19] and sum(disc) == 36
assert F.I['M31'][2] == '⑤' and F.I['M31'][1][4] == '36'
print('원문 M31: h(t)=g(t)-g(t-2)의 불연속점 0, 2, 15, 19 (t=17에서 지워짐), 합 36 (⑤) OK')

# ---------- 변형 ----------
fa = sp.expand(fo.subs(x, x - A) - 3*A)        # 원문 곡선을 (a, -3a)만큼 평행이동
assert sp.expand(sp.diff(fa, x) - 3*(x - A + 1)*(x - A - 3)) == 0
f0 = sp.expand(fa.subs(x, 0)); assert sp.expand(f0 - 2 + (A - 2)*(A + 1)*(A + 4)) == 0
fp0 = sp.expand(sp.diff(fa, x).subs(x, 0)); assert sp.expand(fp0 - 3*(A - 1)*(A + 3)) == 0
def setup(av, v=2, jump=2):
    fv, g, lim, cps, levels, gmax = make(fa.subs(A, av))
    cG = lambda: lim(v, 1) - lim(v, -1) == jump
    cN = lambda: any(g(t) == 4 for t in [(levels()[i] + levels()[i+1])/2 for i in range(len(levels()) - 1)] + levels() + [levels()[0] - 1, levels()[-1] + 1])
    return fv, g, cG, cN, gmax
Qx = sp.expand(fa.subs(x, -1))                  # 묻는 값 f(-1): a의 삼차식
assert sp.degree(Qx, A) == 3 and sp.expand(Qx - (U**3 - 3*U**2 - 6*U + 13).subs(U, -1 - A)) == 0
# 점프 크기 표 확인(격자): f(0) 높이에서 차는 f'(0)>0이면 +2, <0이면 -2 (극값과 겹치지 않을 때), x>0 극솟값 +4, 극댓값 -4
for av in [R(i, 6) for i in range(-48, 49)]:
    fv, g, lim, cps, levels, gmax = make(fa.subs(A, av))
    pos = [c for c in cps if c > 0]; ext = {fv(c) for c in pos}
    if fv(0) not in ext and fp0.subs(A, av) != 0:
        assert lim(fv(0), 1) - lim(fv(0), -1) == (2 if fp0.subs(A, av) > 0 else -2), av
    for c in pos:
        if fv(c) != fv(0):
            assert lim(fv(c), 1) - lim(fv(c), -1) == (4 if sp.diff(fa, x, 2).subs({A: av, x: c}) > 0 else -4), av
    lv = levels(); has4 = any(g(t) == 4 for t in [(lv[i] + lv[i+1])/2 for i in range(len(lv) - 1)] + lv + [lv[0] - 1, lv[-1] + 1])
    assert has4 == (av + 3 > 0), av      # (나) ⇔ 극소점이 y축 오른쪽
# 정확 후보: (가)의 높이 2가 f(0) · 극댓값 · 극솟값 중 하나
EX = set()
for e in (f0 - 2, fa.subs(x, A - 1) - 2, fa.subs(x, A + 3) - 2):
    for r in sp.Poly(sp.expand(e), A).real_roots(): EX.add(sp.nsimplify(r))
EX |= {sp.Integer(1), sp.Integer(-3)}             # f'(0)=0 경계
EX = sorted(EX, key=float)
assert {2, -1, -4} <= set(EX)
cG_only = [av for av in EX if setup(av)[2]()]
assert cG_only == [-4, 2], cG_only
sols = [av for av in EX if setup(av)[2]() and setup(av)[3]()]
assert sols == [2], sols
grid = [R(i, 12) for i in range(-120, 121)]
for av in grid:
    _, _, cG, cN, _ = setup(av)
    if cG(): assert av in (2, -4), av
    if cG() and cN(): assert av == 2, av
aA = sols[0]; fvA, gA, _, _, _ = setup(aA)
ansv = fvA(-1)
assert ansv == Qx.subs(A, aA)
assert fvA(0) == 2 and fvA(1) == 9 and fvA(5) == -23 and gA(5) == 6 and gA(2) == 5 and gA(9) == 4
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert ansv not in {3, 9, 10, 2, 6} and -ansv not in {3, 9, 10, 2, 6}
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17): assert not set(it['choices']) & set(v_['choices']), k_
print('정답 유일: a =', aA, '→ 선지', it['ans'])

# ---------- 갈래별 판정 · 값 ----------
br = {av: Qx.subs(A, av) for av in (2, -1, -4)}
assert br[-1] == 13 and br[-4] == -5 and CH.index(br[-1]) == 4 and CH.index(br[-4]) == 2
# a=-1: f(0)=2이지만 f'(0)<0(봉우리) → (가)의 차 -2
fv, g, cG, cN, gm = setup(sp.Integer(-1)); assert fv(0) == 2 and fp0.subs(A, -1) < 0 and not cG() and setup(sp.Integer(-1), jump=-2)[2]()
# a=-4: (가) 통과, 극점 -5, -1 모두 왼쪽 → g<=2, g=4 불가, (나) 실패
fv, g, cG, cN, gm = setup(sp.Integer(-4)); assert cG() and not cN() and gm() == 2
# 두 탈락 갈래를 서로 다른 판정이 버림, 첫 갈래(가장 작은 절댓값 정수근 -1)는 오답
assert min((2, -1, -4), key=abs) == -1 and -1 != aA
print('갈래: a=-1(먼저 잡힘, 봉우리라 (가)가 버림) → ⑤ / a=-4(극점이 모두 왼쪽이라 (나)가 버림) → ③ / a=2 정답 ① · ②④ 채움')

# ---------- 우회로 여섯 ----------
Q = lambda av: Qx.subs(A, av)
# ① 정수 짐작: 작은 정수 a 중 조건을 만족하는 것은 2뿐(0, 1, 3 등은 (가) 실패)
assert [av for av in range(-6, 7) if setup(sp.Integer(av))[2]() and setup(sp.Integer(av))[3]()] == [2]
# ② 범위 논법: (나)만으로는 a>-3, 이 범위에서 Q의 최댓값이 13보다 커서 지워지는 선지 없음 (a>1로 좁히려면 (가)의 판정까지 필요)
dQ = sp.diff(Qx, A); assert all(dQ.subs(A, R(i, 4)) < 0 for i in range(5, 200))
assert sp.solve(sp.Poly(dQ, A).as_expr() , A) and all(r <= 1 for r in sp.Poly(dQ, A).real_roots())
assert Q(-3) == -3
qm = Q(-2 + sp.sqrt(3)); assert qm > 13 and all(c <= qm for c in CH)
# ③ 구간 끝 일치
assert Q(-3) not in CH and Q(-2) == 5 and Q(-2) not in CH   # 범위 끝 a=-3, 첫 정수 a=-2
# ④ 선지 소거: 다섯 값 모두 어떤 실수 a에서 나옴
roots = {c: sp.Poly(sp.expand(Qx - c), A).real_roots() for c in CH}
assert all(len(rs) >= 1 for rs in roots.values())
# ⑤ 선지 역대입: 선지마다 삼차방정식, -14와 4는 유리근 없음, 근에서 f(0)=2 확인 필요
assert all(sp.Poly(sp.expand(Qx - c), A).is_irreducible for c in (-14, 4))
for c, rs in roots.items():
    ok = [r for r in rs if sp.simplify(f0.subs(A, r) - 2) == 0]
    assert ok == ([2] if c == -23 else [-1] if c == 13 else [-4] if c == -5 else []), (c, ok)
# ⑥ 첫 갈래: 위에서 확인
print('우회로: 정수 짐작은 (가) 번역 필요·a=2만 / 범위 논법(a>-3)은 지우는 선지 없음 / 구간 끝 -3·첫 정수 값 5 선지 없음 / 선지 소거 없음 / 역대입은 선지마다 삼차방정식 / 첫 갈래 a=-1 오답')

# ---------- 조건 빼 보기 ----------
onlyG = [av for av in EX if setup(av)[2]()]
assert onlyG == [-4, 2]
print('ABLATION 18 (나): 필요(빼면 a=-4, 2 둘 → -5, -23)')
s_ = [R(3, 2), sp.Integer(3), sp.Integer(4)]
assert all(setup(v)[3]() for v in s_) and len({Q(v) for v in s_}) == 3
print('ABLATION 18 (가): 필요(빼면 a>-3의 a마다 값이 다름)')
rev = [av for av in EX + grid if setup(av, jump=-2)[2]() and setup(av, jump=-2)[3]()]
revG = sorted({av for av in EX + grid if setup(av, jump=-2)[2]()}, key=float)
assert revG == [-1] and set(rev) == {-1}
print('ABLATION 18 (가)의 부호: 필요(차를 -2로 쓰면 a=-1이 되어 답이 13으로 바뀜)')
print('ALL OK')
