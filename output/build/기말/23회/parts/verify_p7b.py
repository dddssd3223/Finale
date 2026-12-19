# -*- coding: utf-8 -*-
# 23회 서답형2 (I71, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re
x, c = sp.symbols('x c', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
bd = S2['body']; qs = [q for q, _ in S2['subs']]
assert r"최고차항의 계수가 \(1\)" in bd and r"\(f(0)=0\), \(f(1)=0\)" in bd
assert r"g(t)=\int_t^{t+1}|f(x)|\,dx-\int_0^1f(x)\,dx" in bd
assert r"\(f(2)=-4\)일 때" in qs[0] and r"\(g(1)\)의 값" in qs[0]
assert r"\(g(0)=\dfrac52\)일 때" in qs[1] and r"\(g(-1)\)의 값" in qs[1]
assert r"\(g(0)=0\)이고 \(g(1)=4\)일 때" in qs[2] and r"\(f(3)\)의 값" in qs[2]
assert [p for _, p in S2['subs']] == ['3점, 답만 적으시오.', '3점, 답만 적으시오.', '4점, 답만 적으시오.']
assert '오직' not in bd + ''.join(qs) and '합' not in ''.join(qs)


def fx(cv, lead=1): return sp.expand(lead * x * (x - 1) * (x - cv))


def int_abs(f, lo, hi):
    """정확한 ∫|f|: 구간 안 실근에서 나눔"""
    rts = sorted({r for r in sp.real_roots(sp.Poly(f, x)) if lo < r < hi})
    pts = [lo] + rts + [hi]
    return sp.nsimplify(sum(sp.Abs(sp.integrate(f, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1)))


def g(cv, tv, lead=1):
    f = fx(cv, lead)
    return sp.nsimplify(int_abs(f, tv, tv + 1) - sp.integrate(f, (x, 0, 1)))


def g_orig(cv, tv):
    """원문 정의식 ∫_t^{t+1} f - ∫_0^1 |f|"""
    f = fx(cv)
    return sp.nsimplify(sp.integrate(f, (x, tv, tv + 1)) - int_abs(f, 0, 1))


# ---- 원문 I71 직접 풀기: ㄱㄴㄷ 모두 참 (⑤)
grid = sorted(set([R(i, 4) for i in range(-60, 61)] + [R(i, 40) for i in range(1, 40)] + [R(40 + i, 40) for i in range(1, 40)]))
assert all(g_orig(cv, -1) < 0 for cv in grid if g_orig(cv, 0) == 0)                 # ㄱ
assert all(cv < -1 for cv in grid if g_orig(cv, -1) > 0)                            # ㄴ (근 k=c<-1)
assert all(g_orig(cv, 0) < -1 for cv in grid if g_orig(cv, -1) > 1)                 # ㄷ
assert F.I['I71'][2] == '⑤' and F.I['I71'][1][4] == 'T:ㄱ, ㄴ, ㄷ'
print('I71 원문 OK: ㄱ, ㄴ, ㄷ (⑤)')

# ---- 일반식
fc = fx(c)
I0 = sp.integrate(fc, (x, 0, 1)); IA = sp.integrate(fc, (x, -1, 0)); IB = sp.integrate(fc, (x, 1, 2))
assert sp.expand(I0 - (2 * c - 1) / 12) == 0 and sp.expand(IA + (10 * c + 7) / 12) == 0 and sp.expand(IB - (17 - 10 * c) / 12) == 0
for cv in grid:
    if cv >= 1: assert g(cv, 0) == 0
    if cv < 1: assert g(cv, 0) > 0
    if cv <= 0: assert g(cv, 0) == (1 - 2 * cv) / 6
    if cv >= 2: assert g(cv, 1) == 2 * (cv - 2) / 3
    if cv <= 1: assert g(cv, 1) == (3 - 2 * cv) / 2
    if cv <= -1: assert g(cv, -1) == -(2 * cv + 1) / 2
    if cv >= 0: assert g(cv, -1) == 2 * (cv + 1) / 3

# ---- (1) f(2)=-4 → c=4 하나, [1,2]에서 f≤0
cs1 = sp.solve(sp.Eq(fc.subs(x, 2), -4), c); assert cs1 == [4]
f1 = fx(4)
assert all(f1.subs(x, 1 + R(i, 20)) <= 0 for i in range(21))
assert sp.integrate(f1, (x, 1, 2)) == R(-23, 12) and sp.integrate(f1, (x, 0, 1)) == R(7, 12)
A1 = g(4, 1); assert A1 == R(4, 3)
print('(1) c=4, g(1) =', A1)

# ---- (2) g(0)=5/2 ⇔ c=-7 (전수), [-1,0]에서 f≥0
ok2 = [cv for cv in grid if g(cv, 0) == R(5, 2)]; assert ok2 == [-7], ok2
assert max(g(cv, 0) for cv in grid if 0 < cv < 1) < R(1, 2)            # sol의 한계 1/2
# 0<c<1 기호식: g(0)=2∫_c^1(-f) (c와 1 사이에서 f≤0) — 최댓값이 5/2보다 작음
gm = sp.expand(-2 * sp.integrate(fc, (x, c, 1)))
assert all(sp.simplify(gm.subs(c, cv) - g(cv, 0)) == 0 for cv in [R(1, 10), R(1, 2), R(9, 10)])
assert sp.maximum(gm, c, sp.Interval(0, 1)) < R(5, 2)
assert sp.solve(sp.Eq((1 - 2 * c) / 6, R(5, 2)), c) == [-7]
f2 = fx(-7)
assert sp.expand(f2 - (x**3 + 6 * x**2 - 7 * x)) == 0
assert all(f2.subs(x, -1 + R(i, 20)) >= 0 for i in range(21))
assert sp.integrate(f2, (x, -1, 0)) == R(21, 4) and sp.integrate(f2, (x, 0, 1)) == R(-5, 4)
A2 = g(-7, -1); assert A2 == R(13, 2)
print('(2) c=-7, g(-1) =', A2)

# ---- (3) g(0)=0 ⇔ c≥1, g(1)=4 ⇔ c∈{-5/2, 8} → c=8, f(3)=-30
ok_g0 = [cv for cv in grid if g(cv, 0) == 0]; assert ok_g0 == [cv for cv in grid if cv >= 1]
grid3 = sorted(set(grid + [R(-5, 2), R(8)]))
ok_g1 = [cv for cv in grid3 if g(cv, 1) == 4]; assert ok_g1 == [R(-5, 2), 8], ok_g1
both = [cv for cv in grid3 if g(cv, 0) == 0 and g(cv, 1) == 4]; assert both == [8]
# 1<c<2: g(1) 기호식 = ∫_1^c(-f)+∫_c^2 f - I0 < 2 (sol의 한계)
gm3 = sp.expand(-sp.integrate(fc, (x, 1, c)) + sp.integrate(fc, (x, c, 2)) - I0)
assert all(sp.simplify(gm3.subs(c, cv) - g(cv, 1)) == 0 for cv in [R(11, 10), R(3, 2), R(19, 10)])
assert sp.maximum(gm3, c, sp.Interval(1, 2)) < 2
assert sp.solve(sp.Eq(2 * (c - 2) / 3, 4), c) == [8]
A3 = fx(8).subs(x, 3); assert A3 == -30
print('(3) c=8, f(3) =', A3)

# ---- 답 문자열
assert S2['ans'] == [r'(1) \(\dfrac43\)', r'(2) \(\dfrac{13}2\)', r'(3) \(-30\)']
assert len({A1, A2, A3}) == 3
# 답이 본문·소문항에 나온 수와 다름
txt = re.sub(r'\\int_t\^\{t\+1\}|\\int_0\^1', '', bd + ''.join(qs)).replace(r'\dfrac52', ' 5/2 ')
nums = {sp.Rational(n) for n in re.findall(r'-?\d+/\d+|-?\d+', txt)}
assert not ({A1, A2, A3} & nums), nums
# 배점 합 10
assert sum(int(re.match(r'(\d)점', p).group(1)) for _, p in S2['subs']) == 10
for i, k in enumerate([r'\dfrac43', r'\dfrac{13}2', r'-30']):
    assert k in S2['rubric'][i] and k in S2['sol'][i]

# ---- 오답 경로(wrong에 적은 값이 실제로 나오는지)
w1a = sp.integrate(f1, (x, 1, 2)) - sp.integrate(f1, (x, 0, 1)); assert w1a == R(-5, 2) and g_orig(4, 1) == R(-5, 2)
w1b = -sp.integrate(f1, (x, 1, 2)); assert w1b == R(23, 12)
w2a = -sp.integrate(f2, (x, -1, 0)) - sp.integrate(f2, (x, 0, 1)); assert w2a == -4
w3c = sp.solve(sp.Eq((3 - 2 * c) / 2, 4), c)[0]; assert w3c == R(-5, 2)
w3a = fx(w3c).subs(x, 3); assert w3a == 33
for s_ in [r'-\dfrac52', r'\dfrac{23}{12}', r'\(-\int_{-1}^0f-\int_0^1f=-4\)', r'f(3)=33', r'\(-7\)', r'\(8\)']:
    assert s_ in S2['wrong'], s_
assert len({A1, w1a, w1b}) == 3 and len({A2, w2a, -7}) == 3 and len({A3, w3a, 8}) == 3

# ---- 우회로 여섯 가지
# ① 정수 짐작: (3)에서 g(0)=0만으로 얻는 범위 c≥1의 첫 정수 c=1, 다음 정수 c=2 모두 답이 아님
assert fx(1).subs(x, 3) != A3 and fx(2).subs(x, 3) != A3
print('우회로① 정수 짐작: (3) c≥1의 첫 정수 1·2로는 f(3)=', fx(1).subs(x, 3), fx(2).subs(x, 3), '→ 오답')
# ② 범위 논법: g(0)=0(c≥1)만으로는 f(3)=6(3-c)≤12까지만 정해져 값에 닿지 않음
assert sp.expand(fc.subs(x, 3) - 6 * (3 - c)) == 0
print('우회로② 범위 논법: g(0)=0만으로 f(3)≤12, 값은 정해지지 않음')
# ③ 구간 끝 일치: 묻는 점 x=3은 적분 구간 [0,1], [1,2], [-1,0]의 끝이 아님
assert 3 not in {-1, 0, 1, 2}
print('우회로③ 구간 끝 일치: 해당 없음(x=3)')
# ④ 선지 소거 ⑤ 선지 역대입: 답만 쓰는 서답형이라 선지 없음
print('우회로④⑤ 선지 소거·역대입: 선지 없음')
# ⑥ 첫 갈래 정답 금지: 가장 먼저 잡는 |f|=f 갈래는 (1) -5/2, (3) 33으로 모두 오답. (2)는 'x<0에서 음수' 습관이 -4
assert w1a != A1 and w3a != A3 and w2a != A2
print('우회로⑥ 첫 갈래: (1)', w1a, '(2)', w2a, '(3)', w3a, '→ 모두 오답')

# ---- 조건 빼 보기
# 최고차항의 계수 1 → 2이면 (2)·(3)의 답이 달라짐((1)은 g(1)=-f(2)/3이라 그대로)
c_l2 = sp.solve(sp.Eq(2 * (1 - 2 * c) / 6, R(5, 2)), c)[0]
assert g(c_l2, 0, 2) == R(5, 2) and g(c_l2, -1, 2) != A2
c_l3 = sp.solve(sp.Eq(2 * 2 * (c - 2) / 3, 4), c)[0]
assert g(c_l3, 1, 2) == 4 and g(c_l3, 0, 2) == 0 and fx(c_l3, 2).subs(x, 3) != A3
print('ABLATION S2 최고차항의 계수 1: 필요(2이면 (2)가', g(c_l2, -1, 2), ', (3)이', fx(c_l3, 2).subs(x, 3), ')')
# f(1)=0을 빼면 f=x(x^2+px+q)라 (1)의 조건 하나로 정해지지 않음
p_, q_ = sp.symbols('p q', real=True)
assert len(sp.solve(sp.Eq((x * (x**2 + p_ * x + q_)).subs(x, 2), -4), [p_, q_], dict=True)[0]) == 1
print('ABLATION S2 f(1)=0: 필요(없으면 미지수 둘, 정해지지 않음)')
print('ABLATION S2 f(0)=0: 필요(없으면 미지수 둘, 정해지지 않음)')
# 절댓값 자리(원문 정의식이면) 세 답이 달라짐
assert g_orig(4, 1) != A1
print('ABLATION S2 절댓값의 자리: 필요(원문 정의식이면 (1)이', g_orig(4, 1), ')')
# (1) f(2)=-4, (2) g(0)=5/2: 빼면 c가 정해지지 않음
print('ABLATION S2 (1) f(2)=-4: 필요(없으면 c 미정)')
print('ABLATION S2 (2) g(0)=5/2: 필요(없으면 c 미정)')
# (3) g(0)=0을 빼면 c=-5/2도 가능 → f(3)=33, -30 둘
assert sorted(fx(cv).subs(x, 3) for cv in ok_g1) == [-30, 33]
print('ABLATION S2 (3) g(0)=0: 필요(없으면 f(3)=33도 가능)')
# (3) g(1)=4를 빼면 c≥1인 모든 c
assert len(ok_g0) > 1
print('ABLATION S2 (3) g(1)=4: 필요(없으면 c≥1 전체)')
print('ALL OK')
