# -*- coding: utf-8 -*-
# 17번 후보 A17 1판 (M28: f=x^3-6x^2-15x+a, A={t | f(k)f'(t)(k-t)+f(k)f(t)=0}) 검증 · author='claude'
import sympy as sp, os, sys, re
x, t, k, a = sp.symbols('x t k a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
K2 = 7                                    # 둘째 조건의 k

F = lambda v: v**3 - 6*v**2 - 15*v + a
FP = lambda v: 3*v**2 - 12*v - 15
H = sp.expand(F(t) + (k - t)*FP(t))       # f(k)≠0일 때 A는 H(t)=0의 실근의 집합


def count(av, kv):
    """집합 A의 원소의 개수. 실수 전체이면 'R'."""
    if F(kv).subs(a, av) == 0:
        return 'R'
    return len(sp.real_roots(sp.Poly(H.subs({a: av, k: kv}), t), multiple=False))


# ---------- 1) 식의 꼴
assert sp.expand(F(k)*FP(t)*(k - t) + F(k)*F(t) - F(k)*H) == 0
assert sp.expand(H - (-2*t**3 + 3*(k + 2)*t**2 - 12*k*t + a - 15*k)) == 0
assert sp.expand(sp.diff(H, t) + 6*(t - 2)*(t - k)) == 0
assert sp.expand(H.subs(t, 2) - (a + 8 - 27*k)) == 0 and sp.expand(H.subs(t, k) - F(k)) == 0
print('h(t) = -2t^3+3(k+2)t^2-12kt+a-15k, h\'(t) = -6(t-2)(t-k), 극값 h(2) = a+8-27k, h(k) = f(k)')

# ---------- 2) 첫 조건: A가 실수 전체 ⇔ f(k)=0, 그런 k가 2개 ⇔ f의 서로 다른 실근 2개
assert sp.expand(FP(x) - 3*(x - 5)*(x + 1)) == 0
assert F(-1) == a + 8 and F(5) == a - 100
cand_a = sorted(sp.solve(sp.discriminant(F(x), x), a)); assert cand_a == [-8, 100]
nroots = lambda av: len(sp.real_roots(sp.Poly(F(x).subs(a, av), x), multiple=False))
assert [nroots(v) for v in cand_a] == [2, 2]
for av in (-200, -9, R(-17, 2), 101, 500):
    assert nroots(av) == 1
for av in (R(-15, 2), 0, 46, 99, R(199, 2)):
    assert nroots(av) == 3
print('첫 조건: a = -8 또는 a = 100 (그 밖의 a는 실근 1개 또는 3개)')

# ---------- 3) 둘째 조건: k=7에서 원소 3개
c7 = {av: count(av, K2) for av in cand_a}; assert c7 == {-8: 1, 100: 3}, c7
assert F(K2) == a - 56 and H.subs({t: 2, k: K2}) == a - 181
AV = 100
assert sp.expand(F(x).subs(a, AV) - (x + 4)*(x - 5)**2) == 0
print('둘째 조건: a = -8이면 1개, a = 100이면 3개 → a = 100, f(x) = (x+4)(x-5)^2')

# ---------- 4) 원소가 2개인 k 전수: 실근이 겹치는 k는 t에 대한 판별식의 근뿐
def two_set(av):
    disc = sp.factor(sp.discriminant(H.subs(a, av), t))
    cands = sorted(set(sp.solve(disc, k)))
    return cands, [kv for kv in cands if count(av, kv) == 2]
cands, twos = two_set(AV)
assert cands == [-4, 4, 5], cands
assert [count(AV, kv) for kv in cands] == ['R', 2, 'R'] and count(AV, 2) == 1
assert twos == [4]
grid = [R(j, 4) for j in range(-60, 61)]
assert [kv for kv in grid if count(AV, kv) == 2] == [4]
assert [kv for kv in grid if count(AV, kv) == 'R'] == [-4, 5]
ANS = twos[0]; assert ANS == 4
assert sp.expand(H.subs({a: AV, k: ANS}) + 2*(t - 5)*(t - 2)**2) == 0 and F(ANS).subs(a, AV) == 8
print('원소가 2개인 k는 k = 4뿐 (A = {2, 5}). 극값이 0인 다른 후보 -4, 5는 실수 전체, k = 2는 1개')

# ---------- 5) 선지
ch = IT['choices']; vs = [int(c) for c in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 3
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ③, 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 6) 오답 경로
cq, tq = two_set(-8)
assert tq == [0]                                                   # a=-8 갈래에서 원소 2개인 k
assert sp.solve(sp.Eq(54 + 27*(k - 2), 0), k) == [0]               # h(2)의 부호를 틀린 값
assert sp.expand(sp.diff(H, t).subs(k, 2) + 6*(t - 2)**2) == 0 and count(AV, 2) == 1     # k=2: 원소 1개
assert sp.expand(F(x).subs(a, -8) - (x - 8)*(x + 1)**2) == 0 and count(-8, 8) == 'R' and FP(8) != 0
assert 2 + R(AV + 8, 27) == 6
assert set(IT['wrongs']) == {'0', '2', '8'} and all(w in ch for w in IT['wrongs'])
print('오답 근거 OK: 0(a=-8 갈래), 2(k=2 또는 A의 원소), 8(a=-8 갈래에서 f의 근)')
assert ANS not in {6, 15, 2, 7, 3}
print('정답은 본문의 수와 다름')

# ---------- 7) 원문 M28: 13/2
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as Fm
o = Fm.I['M28']; assert o[2] == '②' and o[1][1] == r'\dfrac{13}{2}'
fo = x**3 - 6*x**2 + 9*x + 16
assert [r0 for r0, _ in sp.real_roots(sp.Poly(fo, x), multiple=False)] == [-1]
ts = set(sp.solve(sp.diff(fo, x), x)) | set(sp.solve((fo - (x + 1)*sp.diff(fo, x)), x))
assert ts == {1, 3, -1, R(7, 2)} and sum(ts) == R(13, 2)
print('원문 M28 OK: t = -1, 1, 3, 7/2, 합 13/2')
assert sp.degree(H, t) == 3
print('원문 원리 줄 불통: 남는 인수는 t에 대한 삼차식(일차식이 아님), f(k)는 t와 무관한 수')

# ---------- 8) 문장 길이(원문의 90% 이상)
pl = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s.replace('&lt;', '<').replace('&gt;', '>')))
new_len, org_len = len(pl(IT['body'])), len(pl(o[0]))
print('문장 길이', new_len, '/ 원문', org_len)
assert new_len >= 0.9 * org_len
assert '<br' not in IT['body'] and '<div' not in IT['body'] and '접선' not in IT['body']

# ===== 조건 빼 보기 (ABLATION) =====
print('--- 조건 빼 보기 ---')
def ablation(cname, res):
    print(f'ABLATION 17 {cname}: 필요({res})'); assert res != ANS

# 첫 조건을 빼면: k=7에서 3개 ⇔ (a-56)(a-181)<0, 원소 2개인 k=(a+8)/27이 정해지지 않음
vals = set()
for av in (60, 100, 127, 154):
    assert count(av, K2) == 3
    kv = R(av + 8, 27); assert count(av, kv) == 2; vals.add(kv)
assert len(vals) >= 3
assert count(55, K2) == 1 and count(182, K2) == 1
ablation('첫 조건(실수 전체가 되는 k가 2개)', f'값이 정해지지 않음: 예 {sorted(vals)}')
ablation('둘째 조건(k=7일 때 3개)', f'k = {tq[0]} 또는 {ANS}로 둘')
ablation('둘째 조건의 k=7(→ k=1)', f'a=-8, 100에서 원소 {count(-8, 1)}개, {count(100, 1)}개라 조건을 만족시키는 a가 없음')
ablation('첫 조건의 개수 2(→ 1 또는 3)', 'a가 범위로만 남아 k가 정해지지 않음')
ablation('식의 인수 f(k)', '집합이 실수 전체가 되는 k가 없어 첫 조건이 성립하지 않음')
assert sp.degree(H, t) == 3
print('ALL OK')
