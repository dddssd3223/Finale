# -*- coding: utf-8 -*-
# 서답형1 (자체, J68 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
t, s = sp.symbols('t s', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# --- 원문 J68: v1=2-t, v2=3t → 귀환 t=4, Q 거리 24 (⑤)
x1o = sp.integrate(2 - s, (s, 0, t))
ro = [r for r in sp.solve(x1o, t) if r > 0]; assert ro == [4]
assert sp.integrate(sp.Abs(3 * t), (t, 0, 4)) == 24
assert F.I['J68'][1][4] == '24' and F.I['J68'][2] == '⑤'
print('J68 원문 OK: 24')

# --- S1 본문 식
assert r'v_1(t)=4t-t^2' in S1['body'] and r'v_2(t)=t+3' in S1['body']
v1 = 4 * t - t**2; v2 = t + 3

# (1) 귀환 시각: x1(t)=0 의 양의 해가 하나뿐
x1 = sp.integrate(v1.subs(t, s), (s, 0, t))
assert sp.expand(x1 - (2 * t**2 - t**3 / 3)) == 0
assert sp.expand(x1 - t**2 * (6 - t) / 3) == 0
pos = [r for r in sp.solve(x1, t) if r.is_real and r > 0]
assert pos == [6], pos
T = pos[0]
# t in (0,6) 에서 x1>0 (중간에 원점을 지나지 않음 → '다시 돌아오는' 첫 시각이 6)
assert all(x1.subs(t, sp.Rational(k, 10)) > 0 for k in range(1, 60))
print('S1 (1) OK: t=6')

# (2) Q의 거리: t>=0 에서 v2>0, 거리 = ∫|v2|
assert sp.solve(sp.Eq(v2, 0), t) == [-3]          # 근이 t<0 → [0,6]에서 부호 불변
assert all(v2.subs(t, sp.Rational(k, 10)) > 0 for k in range(0, 61))
dist = sp.integrate(sp.Abs(v2), (t, 0, T))
assert dist == sp.integrate(v2, (t, 0, T)) == 36
assert 6 * v2.subs(t, 3) == 36                     # 빠른 풀이
print('S1 (2) OK: 36')

assert S1['ans'] == [r'(1) \(t=6\)', r'(2) \(36\)']
txt = S1['body'] + ''.join(q[0] for q in S1['subs'])
nums = set(re.findall(r'\d+', txt))
assert '6' not in nums and '36' not in nums, nums   # 정답이 본문 수와 겹치지 않음

# 오답 값
assert sp.solve(sp.Eq(v1, 0), t) == [0, 4]                                        # 전환 시각 4
assert sp.integrate(v2, (t, 0, 4)) == 20                                          # 4까지 적분
assert sp.integrate(v1, (t, 0, 4)) - sp.integrate(v1, (t, 4, 6)) == sp.Rational(64, 3)                # P의 거리
assert [r for r in sp.solve(2 * t**2 - t**3, t) if r > 0] == [2] and sp.integrate(v2, (t, 0, 2)) == 8
for w in (r't=4', '20', r'\dfrac{64}3', '8'): assert w in S1['wrong'], w
print('오답 OK: 4→20, 64/3, 2→8')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
roots_all = sp.solve(x1, t); assert 0 in roots_all and len([r for r in roots_all if r >= 0]) == 2
abl("'출발한 후'(t>0)", '필요(빼면 t=0도 x1=0인 시각이라 (1)이 하나로 정해지지 않음)')
assert sp.integrate(t, (t, 0, 6)) == 18 != 36
abl('v2의 상수항 3', '필요(빼면 (2)가 18)')
assert [r for r in sp.solve(sp.integrate(2 - s, (s, 0, t)), t) if r > 0] == [4] and sp.integrate(v2, (t, 0, 4)) == 20
abl('v1=4t-t^2 (이차식)', '필요(원문 v1=2-t로 두면 귀환 시각 4, (2)가 20)')
# 원문 습관 '귀환 시각 = 전환 시각 × 2'가 통하지 않음
assert T != 2 * 4

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q[1] for q in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(u) for u in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 J68)' and S1['key'] == 'J68' and S1['bunseok'] is False
assert '이러한' not in txt and '이와 같은' not in txt
flds = [S1['body']] + [q[0] for q in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld and '<div' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert not re.search(r'\n[ \t]+\S', S1['body'])     # 들여쓴 줄 없음
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
print('ALL OK')
