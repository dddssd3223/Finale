# -*- coding: utf-8 -*-
# 29회 서답형1 (자체, 가장 가까운 원문 D30) 2판 검증 · author='claude'
import sympy as sp, os, sys, re
x, k, al = sp.symbols('x k alpha', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---------- 원문 D30 직접 풀이: k=4/3 (②)
bo, cho, anso, _ = F.I['D30']
assert anso == '②' and cho[1] == r'\dfrac43' and '|f(x)+kx|' in bo
fo = (x - al)**3 - k * x                       # (가): f+kx=(x-α)^3, (나): α=1
so = sp.solve([sp.Eq(al, 1), sp.Eq((fo + sp.diff(fo, x)).subs(x, 2), 0)], [al, k], dict=True)
assert so == [{al: 1, k: R(4, 3)}]
print('D30 원문 직접 풀이: k=4/3 (②) 확인')

# ---------- 본문
bd = S1['body']
assert r'f(x)=3x^4+8x^3+k' in bd and r'상수 \(k\)' in bd
f = 3 * x**4 + 8 * x**3 + k
fp = sp.diff(f, x)

# (1) 극값을 갖는 x: f'=0 인 값 가운데 부호가 바뀌는 곳
assert sp.expand(fp - 12 * x**2 * (x + 2)) == 0
crit = sorted(sp.solve(fp, x)); assert crit == [-2, 0]
sg = lambda t: sp.sign(fp.subs(x, t))
ext = [c_ for c_ in crit if sg(c_ - R(1, 10)) != sg(c_ + R(1, 10))]
assert ext == [-2] and sg(-3) == -1 and sg(-1) == 1 and sg(1) == 1
ans1 = ext[0]
assert sp.factor(f - k) == x**3 * (3 * x + 8)                 # x=0 에서 세제곱 인수(D30 장치)
assert '극값을 갖는' in S1['subs'][0][0]
print("S1 (1) OK: f'=12x^2(x+2), 극값은 x=-2 에서만(x=0 은 부호 불변)")

# (2) 최솟값 -10 -> k. 최소는 x=-2 (격자 확인)
fm = f.subs(x, -2); assert sp.expand(fm - (k - 16)) == 0
grid = [R(i, 20) for i in range(-200, 201)]
assert all((f - fm).subs(x, t).subs(k, 0) >= 0 for t in grid)
sk = sp.solve(sp.Eq(fm, -10), k); assert sk == [6]
ans2 = sk[0]
assert r'최솟값이 \(-10\)' in S1['subs'][1][0]
print('S1 (2) OK: 최솟값 f(-2)=k-16=-10, k=6')

def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [ans1] and nums_of(S1['ans'][1]) == [ans2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt)))
assert nums == {'3', '4', '8', '10'}, nums
assert str(abs(ans1)) not in nums and str(abs(ans2)) not in nums and ans1 != ans2

# 오답 값
assert sp.solve(sp.Eq(f.subs(x, 0), -10), k) == [-10]
assert sp.solve(sp.Eq(48 + 64 + k, -10), k) == [-122]
assert sp.solve(sp.Eq(k - 16, 10), k) == [26]
for w in [r'\(-2\), \(0\)', r'잘못 묶어 \(2\)', r'최솟값으로 보아 \(-10\)', r'\(-122\)', r'\(26\)']: assert w in S1['wrong'], w
print('오답 OK: (1) -2·0 둘 다, 2 · (2) -10, -122, 26')

def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert len({sp.solve(sp.Eq(fm, v_), k)[0] for v_ in (-10, 0, 5)}) == 3
abl('최솟값이 -10', '필요(없으면 k 미정)')
f2 = 3 * x**4 + k; c2 = sp.solve(sp.diff(f2, x), x); assert c2 == [0]
abl('삼차항 8x^3', '필요(빼면 극값을 갖는 x가 0으로 바뀜)')
f3 = 3 * x**4 + 8 * x**3 - 6 * x**2 + k       # 이차항이 있으면 x=0 도 극값
c3 = sorted(sp.solve(sp.diff(f3, x), x)); assert len(c3) == 3
abl('함수 꼴(이차항 없음)', '필요(이차항이 있으면 극값을 갖는 x가 셋)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D30)' and S1['key'] == 'D30' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '넓이', '그림', '|', '절댓값', '실근', '만나', '교점', '접선', '미분가능', '적분', '판별식', '증가', '갖지 않']:
    assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|f'|판별식|최솟값|극솟값|부호", l_) for l_ in head), head
# 인쇄 N제·이전 회차와 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '3x^4+8x^3+k' not in t_, fn
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '29회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert '3x^4+8x^3+k' not in t_, (r_, fn)
# 같은 회차 다른 parts: 같은 장치(극값 없음·판별식)·같은 원문 확인(본문)
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it.get('body', '') + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert '3x^4+8x^3+k' not in b_, (fn, k_)
            if it.get('key') == 'D30': print(f'참고: {fn} {k_}번도 D30')
            if '극값을 갖는 \\(x\\)' in b_ or 'x^2(x' in b_: print(f'참고: {fn} {k_}번도 극값 위치·제곱 인수 — 장치 확인')
            if it.get('body') and re.search(r'x\^4', b_) and '극' in b_: print(f'참고: {fn} {k_}번도 사차함수 극값({it.get("key")}) — 꼴 확인')
p7b = os.path.join(HERE, 'p7b.py')
if os.path.exists(p7b):
    _p = {}; exec(open(p7b).read(), _p)
    s2 = {sp.Rational(m) for a_ in _p['SITEMS']['S2']['ans'] for m in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not ({ans1, ans2} & s2), s2
print('ALL OK')
