# -*- coding: utf-8 -*-
# 서답형1 (자체, D19 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, k, X = sp.symbols('x k X')
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

def extrema(f):
    d = sp.diff(f, x); mx, mn = [], []
    for r in sorted(set(sp.real_roots(sp.Poly(d, x)))):
        l, rr = d.subs(x, r - sp.Rational(1, 1000)), d.subs(x, r + sp.Rational(1, 1000))
        if l > 0 > rr: mx.append(r)
        if l < 0 < rr: mn.append(r)
    return mx, mn

# --- 원문 D19: x^3-3x^2-9x+k가 x축에 접하는 k의 합 22
fo = x**3 - 3 * x**2 - 9 * x
mx, mn = extrema(fo)
ks = sorted([-fo.subs(x, r) for r in mx + mn]); assert ks == [-5, 27] and sum(ks) == 22
assert F.I['D19'][2] == '②' and F.I['D19'][1][1] == '22'
print('D19 원문 OK: 22')

# --- S1 본문
bd = S1['body']
assert r'f(x)=2x^3+15x^2+24x+k' in bd
f = 2 * x**3 + 15 * x**2 + 24 * x + k
assert sp.expand(sp.diff(f, x) - 6 * (x + 4) * (x + 1)) == 0
mx, mn = extrema(f.subs(k, 0))
assert mx == [-4] and mn == [-1]                                       # alpha=-4, beta=-1 (k와 무관)
al, be = mx[0], mn[0]
A, B = (al, f.subs(x, al)), (be, f.subs(x, be))
assert sp.expand(A[1] - (k + 16)) == 0 and sp.expand(B[1] - (k - 11)) == 0
slope = sp.simplify((B[1] - A[1]) / (B[0] - A[0]))
assert slope == -9 and not slope.has(k)                                # (1) k와 관계없이 -9
line = sp.expand(slope * (X - B[0]) + B[1])
assert sp.expand(line - (-9 * X + k - 20)) == 0
assert sp.expand(line.subs(X, A[0]) - A[1]) == 0
sk = sp.solve(line.subs(X, 0), k); assert sk == [20], sk               # (2) 유일
# 다른 방법(OA, OB 기울기 같음)으로도 같은 k
assert sp.solve(sp.Eq((k + 16) * (-1), (k - 11) * (-4)), k) == [20]
print('S1 (1) OK: -9 / (2) OK: k=20')
assert S1['ans'] == [r'(1) \(-9\)', r'(2) \(k=20\)']

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'2', '3', '15', '24'}, nums
for v in ['9', '20']: assert v not in nums, v
assert -9 != 20

# 오답 값
assert sp.solve(sp.expand(9 * (0 + 1) + k - 11), k) == [2]                     # 기울기 9로 잘못
assert sp.solve(A[1] + B[1], k) == [sp.Rational(-5, 2)]                         # 극값 합 0으로 잘못
assert sp.solve(-9 * (0 - 4) + k + 16, k) == [-52]                              # A 좌표 부호 실수
assert B[1] - A[1] == -27
for w in [r'\(27\)', r'\(9\)', r'\(k=2\)', r'k=-\dfrac52', r'\(k=-52\)']: assert w in S1['wrong'], w
print('오답 OK: 27, 9, 2, -5/2, -52')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert len(sp.solve(sp.Eq(line.subs(X, 0), line.subs(X, 0)), k)) != 1
abl('원점을 지남', '필요(빼면 직선 AB가 k마다 달라 k가 정해지지 않음)')
# 극대·극소의 짝을 바꾸어도 기울기는 같음(점 이름은 답에 무관), 대신 k의 조건은 원점이 직선 위에 있는지로만 정해짐
g = f.subs(k, 20); assert g.subs(x, -4) == 36 and g.subs(x, -1) == 9
assert sp.expand(g - (-9 * x)).subs(x, -4) == 0 and sp.expand(g - (-9 * x)).subs(x, -1) == 0
abl('극대·극소 지정', '필요(A, B를 정하는 조건, 빼면 직선이 정해지지 않음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D19)' and S1['key'] == 'D19' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직 하나']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and '\n' not in bd
# 서답형2(I67, 적분함수)·4번(I56, 정적분)·17번(닫힌구간 최대·최소)·3·7·9번(교점·실근 개수) 소재와 겹치지 않음
for kw in ['넓이', '정적분', r'\int', '그림', '닫힌구간', '최댓값', '최솟값', '접', '실근', '개수', '만나']: assert kw not in txt, kw
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
# 인쇄 N제: 같은 함수 없음, 극대점·극소점 직선이 원점을 지나는 문항 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '2x^3+15x^2+24x' not in t_, fn
        assert not re.search(r'극대.{0,80}극소.{0,80}원점을 지', t_), fn
# 다른 parts 파일이 있으면 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', []))
            assert '2x^3+15x^2+24x' not in b_, (fn, k_)
            assert not ('극대' in b_ and '극소' in b_ and '원점' in b_), (fn, k_)
            if '극대' in b_ and '극소' in b_: print(f'참고: {fn} {k_}번에도 극대·극소가 있음(장치 확인)')
print('ALL OK')
