# -*- coding: utf-8 -*-
# 서답형1 (자체, D21 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, h = sp.symbols('x a h')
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
        if l > 0 > rr: mx.append((r, f.subs(x, r)))
        if l < 0 < rr: mn.append((r, f.subs(x, r)))
    return mx, mn

# --- 원문 D21: -x^4/4+x^3/3+2x^2+ax, x=2 극대 → 극솟값 -23/12
fo = -x**4 / 4 + x**3 / 3 + 2 * x**2 + a * x
ao = sp.solve(sp.diff(fo, x).subs(x, 2), a)[0]; assert ao == -4
mx, mn = extrema(fo.subs(a, ao)); assert 2 in [m[0] for m in mx] and [m[1] for m in mn] == [sp.Rational(-23, 12)]
assert F.I['D21'][2] == '③' and F.I['D21'][1][2] == r'-\dfrac{23}{12}'
print('D21 원문 OK: -23/12')

# --- S1 본문
bd = S1['body']
for s_ in [r'f(x)=x^4-4x^3-2x^2+ax', r'\lim_{h\to0}\frac{f(3+2h)-f(3-h)}{h}=0']:
    assert s_ in bd, s_
f = x**4 - 4 * x**3 - 2 * x**2 + a * x
L = sp.limit(sp.expand((f.subs(x, 3 + 2 * h) - f.subs(x, 3 - h)) / h), h, 0)
assert sp.simplify(L - 3 * sp.diff(f, x).subs(x, 3)) == 0
sa = sp.solve(L, a); assert sa == [12], sa                           # (1) 유일
ff = f.subs(a, 12)
assert sp.expand(sp.diff(ff, x) - 4 * (x - 3) * (x - 1) * (x + 1)) == 0
mx, mn = extrema(ff)
assert mx == [(1, 7)], mx                                             # (2) 극대는 x=1 하나
assert mn == [(-1, -9), (3, -9)], mn                                  # 조건의 점 x=3은 극소
print('S1 (1) OK: a=12 / (2) OK: 극대 x=1')
assert S1['ans'] == [r'(1) \(a=12\)', r'(2) \(7\)']

# 정답이 본문 수와 겹치지 않음, (2) ≠ (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'0', '2', '3', '4'}, nums
for v in ['12', '7']: assert v not in nums, v
assert 7 != 12

# 오답 값
assert ff.subs(x, 3) == -9 and ff.subs(x, -1) == -9
assert sp.expand((x - 3) * (x**2 - 1)) == x**3 - 3 * x**2 - x + 3
wf = (x - 3) * (x**2 + 1); assert len(sp.real_roots(sp.Poly(wf, x))) == 1   # 잘못 인수분해 → 극점 하나
for w in [r'=f(3)=-9\)', r'\(f(3)=-9\)', r'(x-3)(x^2+1)', r"2f'(3)-f'(3)=f'(3)"]: assert w in S1['wrong'], w
print('오답 OK: -9, 잘못 인수분해')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
v1 = extrema(f.subs(a, 12))[0]; v2 = extrema(f.subs(a, 10))[0]
assert [m[1] for m in v1] != [m[1] for m in v2]
abl('극한 조건', '필요(빼면 a가 정해지지 않고 a=10에서 극댓값이 달라짐)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D21)' and S1['key'] == 'D21' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직 하나']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and '\n' not in bd
for kw in ['넓이', '정적분', r'\int', '그림', '선분', '곡선']: assert kw not in txt, kw   # 서답형2(J58)·4번(I21) 소재와 겹치지 않음
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
# 인쇄 N제 D21과 함수가 다름
nj = open('/home/user/Finale/output/N제/미적분1_기말_N제_04_도함수의활용(1).md').read()
assert not [l_ for l_ in nj.splitlines() if 'x^4-4x^3-2x^2' in l_ and ('f(3+2h)' in l_ or '극댓값' in l_ or '극솟값' in l_)]   # 같은 식은 N제 392(거리 함수)·121(넓이)뿐, 묻는 것이 다름
# 다른 parts 파일이 있으면 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            assert 'x^4-4x^3-2x^2' not in it['body'], fn
            assert not ('f(3+2h)' in it['body'] and 'f(3-h)' in it['body']), (fn, k_)
            if re.search(r'\\lim_\{h\\to0\}', it['body']): print(f'참고: {fn} {k_}번에도 h→0 극한이 있음(장치 확인)')
print('ALL OK')
