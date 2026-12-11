# -*- coding: utf-8 -*-
# 28회 서답형1 (자체, 가장 가까운 원문 D15) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b = sp.symbols('x a b', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---------- 원문 D15 직접 풀이: 최댓값 -1 (②)
bo, cho, anso, _ = F.I['D15']
assert anso == '②' and cho[1] == '-1' and 'x^3+x^2+|x-a|+2' in bo
def inc_orig(av):   # x<a: f'=3x^2+2x-1, x>a: 3x^2+2x+1 ; 격자로 f'>=0 확인
    pts = [R(i, 20) for i in range(-200, 201)] + [av - R(1, 1000)]
    return all((3 * t**2 + 2 * t - 1 if t < av else 3 * t**2 + 2 * t + 1) >= 0 for t in pts)
okO = [R(i, 20) for i in range(-100, 101) if inc_orig(R(i, 20))]
assert max(okO) == -1
print('D15 원문 직접 풀이: a의 최댓값 -1 (②) 확인')

# ---------- 본문
bd = S1['body']
assert r'x^3-6x^2+9x & (x&lt;a)' in bd and r'3x+b & (x\ge a)' in bd and '연속인 함수' in bd
g = x**3 - 6 * x**2 + 9 * x
h = 3 * x + b

# (1) a=4: 연속 -> b
sb = sp.solve(sp.Eq(g.subs(x, 4), h.subs(x, 4)), b); assert sb == [-8]
ans1 = sb[0]
print('S1 (1) OK: b=-8')

# (2) 역함수 존재 <=> 일대일(연속이므로 증가). 격자 전수로 a의 최댓값
def bfor(av): return g.subs(x, av) - 3 * av
def f_num(av, t): return g.subs(x, t) if t < av else 3 * t + bfor(av)
def injective(av):
    pts = sorted(set([R(i, 16) for i in range(-96, 129)] + [av, av - R(1, 1000)]))
    vals = [f_num(av, t) for t in pts]
    return all(vals[i] < vals[i + 1] for i in range(len(vals) - 1))
gp = sp.diff(g, x); assert sp.expand(gp - 3 * (x - 1) * (x - 3)) == 0
cands = [R(i, 16) for i in range(-64, 97)]
ok = [av for av in cands if injective(av)]
assert max(ok) == 1 and all(av <= 1 for av in ok) and all(av in ok for av in cands if av <= 1)
ans2 = max(ok)
# a 가 1보다 조금 커도 실패
assert not injective(R(17, 16)) and not injective(R(5, 2)) and not injective(4)
print('S1 (2) OK: 역함수 존재 ⇔ a<=1 (격자 전수), 최댓값 1')

def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [ans1] and nums_of(S1['ans'][1]) == [ans2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt)))
assert nums == {'2', '3', '6', '9', '4'}, nums   # 2는 지수 x^2
assert str(abs(ans1)) not in nums and str(ans2) not in nums and ans1 != ans2

# 오답 값
assert sp.solve(sp.Eq(64 - 48 + 36, 12 + b), b) == [40]
assert sp.solve(sp.Eq(12, 12 + b), b) == [0]
assert max(sp.solve(gp, x)) == 3
for w in ['b=40', 'b=0', r'\(3\)']: assert w in S1['wrong'].replace('\\(b=', 'b=').replace('\\)', '') or w in S1['wrong'], w
print('오답 OK: 40, 0, 3')

def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# '연속'을 빼면 b 미정 -> (1) 답 미정
abl('연속인', '필요(없으면 (1)의 b 미정)')
# 연속 없이 a=0, b=-1이면 일대일 아님
vals = [(g.subs(x, -R(1, 10))), (3 * 0 - 1)]
assert vals[0] > vals[1]
# 'a=4'를 빼면 b는 a에 따라 다름
assert len({bfor(av) for av in (0, 2, 4)}) == 3
abl('a=4', '필요(없으면 b 미정)')
# 오른쪽 조각 기울기를 음수로 바꾸면 역함수 없음 -> 오른쪽 조사도 일함
def inj_neg(av):
    pts = sorted(set([R(i, 16) for i in range(-96, 129)] + [av]))
    vals = [g.subs(x, t) if t < av else -3 * t + (g.subs(x, av) + 3 * av) for t in pts]
    return all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)) or all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
assert not any(inj_neg(av) for av in [R(i, 4) for i in range(-16, 17)])
abl('오른쪽 조각 3x+b(기울기 양수)', '필요(기울기가 음수면 어떤 a에서도 역함수 없음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D15)' and S1['key'] == 'D15' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '넓이', '그림', '|', '절댓값', '판별식', '실근', '만나', '교점']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|f'|증가|감소|최댓값|연속", l_) for l_ in head), head
# 인쇄 N제·이전 회차와 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '3x+b & (x\\ge a)' not in t_, fn
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '28회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert not ('x^3-6x^2+9x & (x&lt;a)' in t_ and '3x+b' in t_), (r_, fn)
# 같은 회차 다른 parts: 절댓값·역함수 판별식 장치와 겹침 확인(본문)
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert 'x^3-6x^2+9x & (x&lt;a)' not in b_, (fn, k_)
            if it.get('key') == 'D15': print(f'참고: {fn} {k_}번도 D15')
            if '역함수' in b_: print(f'참고: {fn} {k_}번도 역함수 — 장치 확인(이 문항은 판별식 아닌 좌우 구간 부호)')
p7b = os.path.join(HERE, 'p7b.py')
if os.path.exists(p7b):
    _p = {}; exec(open(p7b).read(), _p)
    s2 = {sp.Integer(m) for a_ in _p['SITEMS']['S2']['ans'] for m in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not ({ans1, ans2} & s2), s2
print('ALL OK')
