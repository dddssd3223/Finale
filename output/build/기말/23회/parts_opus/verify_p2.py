# -*- coding: utf-8 -*-
# p2.py (23회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re, itertools
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, s, a, b, k, m, al, be = symbols('x t s a b k m alpha beta', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 2, 7: 1, 8: 3}                                       # 분담표 정답 목표
REF = {5: 'J11 후보_순위 5', 6: 'J26 학교식_예상 2', 7: 'D38 결합 2', 8: 'D30 v3_추가 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['J11', 'J26', 'D38', 'D30']
for n_, it in IT.items():
    assert it['db_ref'] == REF[n_] and it['bunseok'] is False and it['effect'] == '같음'
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n_                                     # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n' not in full
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '동전', '보기', '\\sqrt'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
assert [n_ for n_ in IT if 'cond' in IT[n_]] == [8]                    # 상자는 원문이 상자인 8번만
# 소재: 넓이 5번 하나, 수직선 운동 6번 하나, |g| 미분가능 8번 하나
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [5]
assert [n_ for n_ in IT if '수직선' in IT[n_]['body']] == [6]
assert [n_ for n_ in IT if '미분가능' in IT[n_]['body'] + ''.join(v for _, v in IT[n_].get('cond', []))] == [8]

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    body = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', body)}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
# J11: 접선 y=4x, 곡선−접선=−x(x−1)², 넓이 1/12
cJ = -x**3 + 2*x**2 + 3*x
tJ = diff(cJ, x).subs(x, 1)*(x - 1) + 4
assert expand(tJ - 4*x) == 0 and sp.factor(cJ - tJ) == -x*(x - 1)**2
assert integrate(tJ - cJ, (x, 0, 1)) == R(1, 12)
# J26: ∫₀⁵(t⁴−50t+a)=15 → a=3
assert solve(integrate(t**4 - 50*t + a, (t, 0, 5)) - 15, a) == [3]
# D38: (a1,a2)∈{0,1,2}², 극댓값 최대 32/27 → 59
best = 0
for a1, a2 in itertools.product(range(3), repeat=2):
    F = (x - a1)*(x - a2)*(x - 2); cr = sp.real_roots(Poly(diff(F, x), x))
    for c in set(cr):
        if diff(F, x, 2).subs(x, c) < 0: best = max(best, F.subs(x, c))
assert best == R(32, 27) and 27 + 32 == 59
# D30: f=(x−1)³−kx, f(2)+f′(2)=0 → k=4/3
fD = (x - 1)**3 - k*x
assert solve(fD.subs(x, 2) + diff(fD, x).subs(x, 2), k) == [R(4, 3)]

# ===== 5번 =====
y5 = 3*x**2 + a; l5 = 12*x
a5 = solve(sp.discriminant(y5 - l5, x), a); assert a5 == [12]
D5 = sp.factor((y5 - l5).subs(a, 12)); assert D5 == 3*(x - 2)**2
# 한 점에서만 만나는 a는 12뿐(그 밖은 두 점 또는 만나지 않음)
for av in (11, 13): assert len(set(sp.real_roots(Poly((y5 - l5).subs(a, av), x)))) != 1
ans5 = integrate(D5, (x, 0, 2)); assert ans5 == 8
w5 = R(3*2**3, 6); assert w5 == 4                                      # 1/6 공식 오용
chk(5, ans5, [w5])
print('ABLATION 5 한 점에서만 만남: 필요(빼면 a가 정해지지 않음, a=9이면 교점', sp.real_roots(Poly((y5 - l5).subs(a, 9), x)), '두 개)')
print('ABLATION 5 y축: 필요(빼면 곡선과 직선만으로는 닫힌 영역이 없음 — 곡선−직선 =', D5, '≥ 0, 교점 하나)')

# ===== 6번 =====
v6 = 3*t**2 - a*t
x6 = integrate(v6.subs(t, s), (s, 0, t))
a6 = solve(x6.subs(t, 3), a); assert a6 == [6]
V = v6.subs(a, 6); X = x6.subs(a, 6)
assert sp.factor(V) == 3*t*(t - 2)
dist = lambda T: integrate(-V, (t, 0, min(T, 2))) + (integrate(V, (t, 2, T)) if T > 2 else 0)
ans6 = dist(4); assert ans6 == 24
assert sp.N(sp.Integral(sp.Abs(V), (t, 0, 4))) - 24 < 1e-9
w6 = abs(X.subs(t, 2)) + abs(X.subs(t, 4)); assert w6 == 20               # 위치의 절댓값 합
assert X.subs(t, 4) == 16 and str(16) not in IT[6]['choices']               # 위치 변화량은 선지 밖
chk(6, ans6, [w6])
print('ABLATION 6 t=3에서 위치 0: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 6 구간 끝 4: 필요(t=3까지면 거리', dist(3), ')'); assert dist(3) != 24

# ===== 7번 =====
f7 = x*(x - al)*(x - be)
def locmax(A, B):
    F = f7.subs({al: A, be: B}); vals = []
    for c in set(sp.real_roots(Poly(diff(F, x), x))):
        if diff(F, x, 2).subs(x, c) < 0: vals.append(F.subs(x, c))
    return vals
# 기준 함수 x(3−x)²의 [0,3] 최댓값 4 (x=1)
g7 = x*(3 - x)**2; assert expand(diff(g7, x) - 3*(x - 3)*(x - 1)) == 0 and g7.subs(x, 1) == 4
# 전수: 격자 1/10 간격 (α, β)에서 극댓값 4는 (3,3)뿐, 나머지는 4 미만
hit = []; mx = 0
grid = [R(i, 10) for i in range(0, 31)]
for A in grid:
    for B in grid:
        if A > B: continue
        for vv in locmax(A, B):
            mx = max(mx, vv)
            if vv == 4: hit.append((A, B))
print('  7번 극댓값 4인 (α, β):', hit, ' 격자 최댓값', mx)
assert hit == [(3, 3)] and mx == 4
# 부등식 증명 확인: 0<s<α≤β≤3이면 s(α−s)(β−s) ≤ s(3−s)², 등호 α=β=3
assert sp.simplify(s*(3 - s)**2 - s*(al - s)*(be - s) - s*((3 - al)*(3 - s) + (al - s)*(3 - be))) == 0
F7 = f7.subs({al: 3, be: 3}); ans7 = F7.subs(x, -1); assert ans7 == -16
W7 = f7.subs({al: 0, be: 3}); w7 = W7.subs(x, -1); assert w7 == -4 and locmax(0, 3) == [0]   # 원문 습관 x²(x−3), 극댓값 0
chk(7, ans7, [w7])
# 빼 보기
def Mnum(A, B):
    F = sp.lambdify(x, diff(f7.subs({al: A, be: B}), x)); G = sp.lambdify(x, f7.subs({al: A, be: B}))
    cs = [complex(c).real for c in Poly(diff(f7.subs({al: A, be: B}), x), x).nroots() if abs(complex(c).imag) < 1e-12]
    return max([G(c) for c in cs if diff(f7.subs({al: A, be: B}), x, 2).subs(x, c) < 0] or [None])
def bisect(A, lo, hi):
    for _ in range(60):
        mid = (lo + hi)/2
        if Mnum(A, mid) < 4: lo = mid
        else: hi = mid
    return (lo + hi)/2
Bq = bisect(2.5, 2.5, 4.0); fq = (-1)*(-1 - 2.5)*(-1 - Bq)
print(f'ABLATION 7 상한 3: 필요(상한 4이면 α=2.5, β={Bq:.4f}에서도 극댓값 4, f(-1)={fq:.3f})'); assert abs(Mnum(2.5, Bq) - 4) < 1e-6 and abs(fq + 16) > 0.1
Bn = bisect(-2.0, 0.0, 3.0); fn = (-1)*(-1 + 2.0)*(-1 - Bn)
print(f'ABLATION 7 하한 0: 필요(α=-2가 되면 β={Bn:.4f}에서도 극댓값 4, f(-1)={fn:.3f})'); assert abs(Mnum(-2.0, Bn) - 4) < 1e-6 and abs(fn + 16) > 0.1

# ===== 8번 =====
fa = (x - al)**3 - k*x
S8 = expand(fa.subs(x, 3 + x) + fa.subs(x, 3 - x))
cf = Poly(S8, x).all_coeffs()                                          # 상수가 되려면 x² 계수 0
sol8 = solve([cf[0], cf[-1] + 12], [al, k], dict=True); assert sol8 == [{al: 3, k: 2}]
F8 = fa.subs(sol8[0]); ans8 = diff(F8, x).subs(x, 3); assert ans8 == -2
# (가) 확인: |f+kx| = |x−3|³ 미분가능 / 다른 꼴(이중근·단순근)은 실패
g8 = F8 + 2*x; assert sp.factor(g8) == (x - 3)**3
for G in ((x - 1)**2*(x - 3), (x - 1)*(x**2 + 1)):                     # 부호 바뀌는 단순근에서 g′≠0
    r_ = [c for c in sp.real_roots(Poly(G, x)) if diff(G, x).subs(x, c) != 0]
    assert r_, G
assert all(expand(F8.subs(x, 3 + xx) + F8.subs(x, 3 - xx)) == -12 for xx in range(-5, 6))
w8a = diff(g8, x).subs(x, 3); assert w8a == 0                          # f′(3)=0으로 봄
k_bad = solve(fa.subs({al: 3, x: 3}) + 12, k); assert k_bad == [4]     # 2f(3) 대신 f(3)=−12
w8b = diff(fa.subs({al: 3, k: 4}), x).subs(x, 3); assert w8b == -4
chk(8, ans8, [w8a, w8b])
# 빼 보기
fm = (x - 3)**3 + m*(x - 3) - 6                                        # (나)만: 점 (3,−6) 대칭 삼차함수
assert all(expand(fm.subs(x, 3 + xx) + fm.subs(x, 3 - xx)) == -12 for xx in range(-3, 4))
print('ABLATION 8 (가): 필요(빼면 f=(x−3)³+m(x−3)−6, f′(3)=m 정해지지 않음)')
print('ABLATION 8 (나): 필요(빼면 f=(x−α)³−kx에서 α, k가 정해지지 않음, f′(3)=3(3−α)²−k)')

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [5, 2, 1, 3]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
