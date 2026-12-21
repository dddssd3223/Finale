# -*- coding: utf-8 -*-
# 서답형1 (자체, D18 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b = sp.symbols('x a b')
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

def extrema(f):
    """f의 극대·극소 (x, 값) — f' 부호 변화로 판정"""
    d = sp.diff(f, x); mx, mn = [], []
    for r in sorted(set(sp.real_roots(sp.Poly(d, x)))):
        l, rr = d.subs(x, r - sp.Rational(1, 1000)), d.subs(x, r + sp.Rational(1, 1000))
        if l > 0 > rr: mx.append((r, f.subs(x, r)))
        if l < 0 < rr: mn.append((r, f.subs(x, r)))
    return mx, mn

# --- 원문 D18: x^4-2x^2+ax+b, x=0 극대, 극솟값 모두 3 → a+b=4
fo = x**4 - 2 * x**2 + a * x + b
ao = sp.solve(sp.diff(fo, x).subs(x, 0), a)[0]; assert ao == 0
mx, mn = extrema(fo.subs(a, 0).subs(b, 0)); assert [m[0] for m in mx] == [0] and [m[0] for m in mn] == [-1, 1]
bo = sp.solve(fo.subs({a: 0, x: 1}) - 3, b)[0]
assert ao + bo == 4 and F.I['D18'][2] == '④' and F.I['D18'][1][3] == '4'
print('D18 원문 OK: 4')

# --- S1 본문
bd = S1['body']
for s_ in [r'f(x)=3x^4-4x^3-12x^2+ax+b', r'\(x=0\)에서 극댓값', r'점 \((1,\,2)\)를 지난다']:
    assert s_ in bd, s_
f = 3 * x**4 - 4 * x**3 - 12 * x**2 + a * x + b
cond1 = sp.diff(f, x).subs(x, 0)          # x=0에서 극값
cond2 = f.subs(x, 1) - 2                  # (1, 2)를 지남
s1 = sp.solve([cond1, cond2], [a, b]); assert s1 == {a: 0, b: 15}, s1
ff = f.subs(s1)
mx, mn = extrema(ff)
assert [m[0] for m in mx] == [0], mx                                  # x=0이 실제로 극대
assert sp.factor(sp.diff(ff, x)) == 12 * x * (x + 1) * (x - 2)
assert mn == [(-1, 10), (2, -17)], mn
print('S1 (1) OK: a=0, b=15 / (2) OK: 극소 x=-1, 2')
assert S1['ans'] == [r'(1) \(a=0\), \(b=15\)', r'(2) \(10\), \(-17\)']

# 정답 수가 본문 수와 겹치지 않음, (2)의 답이 (1)의 답과 다름
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'0', '1', '2', '3', '4', '12'}, nums
for v in ['10', '17', '15']: assert v not in nums, v
assert not ({10, -17} & {0, 15})
assert mn[0][1] != mn[1][1]                                           # 두 극솟값이 다름(원문의 대칭 습관이 틀림)

# 오답 값
assert ff.subs(x, 2) == -17 and ff.subs(x, -1) == 10                  # 하나만 답함
w2 = [ff.subs(x, r) for r in (-2, 1)]; assert w2 == [47, 2], w2       # 12x(x+2)(x-1)로 잘못 인수분해
bw = sp.solve(3 + 4 - 12 + b - 2, b)[0]; assert bw == 7               # f(1) 부호 실수
fw = f.subs({a: 0, b: bw}); assert [fw.subs(x, r) for r in (-1, 2)] == [2, -25]
for w in [r'\(47\)', r'\(2\)', r'\(b=7\)', r'\(-25\)', '=-17', '=10']: assert w in S1['wrong'], w
print('오답 OK: 하나만, 47·2, b=7 → 2·-25')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert len(sp.solve([cond2], [a, b], dict=True)) == 1 and sp.diff(cond2, a) != 0   # 점 조건 하나로는 a, b 둘이 정해지지 않음
v1 = extrema(f.subs({a: 0, b: 15}))[1]; v2 = extrema(f.subs({a: 1, b: 14}))[1]
assert [m[1] for m in v1] != [m[1] for m in v2]
abl('x=0에서 극댓값', '필요(빼면 a가 정해지지 않고 a=1, b=14에서 극솟값이 달라짐)')
v3 = extrema(f.subs({a: 0, b: 0}))[1]; assert [m[1] for m in v3] != [10, -17]
abl('점 (1, 2)를 지남', '필요(빼면 b가 정해지지 않아 극솟값이 정해지지 않음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D18)' and S1['key'] == 'D18' and S1['bunseok'] is False
assert '이러한' not in txt and '이와 같은' not in txt
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and '\n' not in bd
for kw in ['실근', '개수', '최댓값', '최솟값', '닫힌구간']: assert kw not in txt, kw   # 서답형2(M55)·4번(M4) 소재와 겹치지 않음
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
# 다른 parts 파일이 있으면 소재 겹침 확인
for fn in ('p1.py', 'p7b.py'):
    pth = os.path.join(HERE, fn)
    if os.path.exists(pth):
        o = {}; exec(open(pth).read(), o)
        for it in list(o.get('ITEMS', {}).values()) + list(o.get('SITEMS', {}).values()):
            assert '3x^4-4x^3-12x^2' not in it['body'], fn
print('ALL OK')
