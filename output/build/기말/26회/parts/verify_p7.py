# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 D18) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b = sp.symbols('x a b', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---------- 원문 D18 직접 풀이: 답 4 (④)
body_o, ch_o, ans_o, _ = F.I['D18']
assert ans_o == '④' and 'x^4-2x^2+ax+b' in body_o and ch_o[3] == '4'
fo = x**4 - 2 * x**2 + a * x + b
so_a = sp.solve(sp.diff(fo, x).subs(x, 0), a); assert so_a == [0]
fo0 = fo.subs(a, 0)
assert sorted(sp.solve(sp.diff(fo0, x), x)) == [-1, 0, 1] and sp.diff(fo0, x, 2).subs(x, 0) < 0
assert fo0.subs(x, 1) == fo0.subs(x, -1)
so_b = sp.solve(sp.Eq(fo0.subs(x, 1), 3), b); assert so_b == [4] and 0 + so_b[0] == 4
print('D18 원문 직접 풀이: a=0, b=4, a+b=4 (④) 확인')

# ---------- 본문
bd = S1['body']
assert r'f(x)=-x^4+ax^3+8x^2+b' in bd and r'\(x=2\)에서 극댓값을 가진다' in bd
f = -x**4 + a * x**3 + 8 * x**2 + b
fp = sp.diff(f, x)

# (1) f'(2)=0 -> a 유일, 그때 x=2가 실제 극대
assert sp.expand(fp.subs(x, 2)) == 12 * a
sa = sp.solve(fp.subs(x, 2), a); assert sa == [0]
ans1 = sa[0]
f1 = f.subs(a, ans1); fp1 = sp.diff(f1, x)
assert sp.factor(fp1) == sp.factor(-4 * x * (x + 2) * (x - 2))
assert fp1.subs(x, 1) > 0 and fp1.subs(x, 3) < 0      # x=2: + -> -
assert sp.expand(f1.subs(x, -x) - f1) == 0              # 우함수
print('S1 (1) OK: a=0 (유일), x=2 극대 확인, f 우함수')

# (2) 최댓값 = 16+b = 10 -> b=-6
crit = sorted(sp.solve(fp1, x)); assert crit == [-2, 0, 2]
assert fp1.subs(x, -3) > 0 and fp1.subs(x, -1) < 0 and fp1.subs(x, 1) > 0 and fp1.subs(x, 3) < 0
vals = {c: sp.expand(f1.subs(x, c)) for c in crit}
assert vals[-2] == vals[2] == 16 + b and vals[0] == b
M = 16 + b   # 극댓값 둘이 같고 최고차 음수 -> 최댓값
sb = sp.solve(sp.Eq(M, 10), b); assert sb == [-6]
ans2 = sb[0]
g = f1.subs(b, ans2)
for t in [sp.Rational(k, 7) for k in range(-50, 51)]: assert g.subs(x, t) <= 10
assert g.subs(x, 2) == 10 and g.subs(x, -2) == 10
print('S1 (2) OK: 최댓값 16+b=10, b=-6 (격자로도 f<=10 확인)')


def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [ans1] and nums_of(S1['ans'][1]) == [ans2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt)))
assert nums == {'2', '3', '4', '8', '10'}, nums
assert str(ans1) not in nums and str(abs(ans2)) not in nums and ans1 != ans2

# 오답 값
assert sp.solve(sp.Eq(f1.subs(x, 0), 10), b) == [10]                 # f(0)=b를 최댓값으로
assert sp.solve(sp.Eq(16 + 32 + b, 10), b) == [-38]                  # -2^4 부호 놓침
assert sp.diff(-x**4 + a * x**3 + 8 * x**2 + b, x).subs(x, 0) == 0   # x=0으로 읽으면 a 미정
for w in ['b=10', '-38']: assert w in S1['wrong'].replace('\\(', '').replace('\\)', ''), w
print('오답 OK: 10, -38')


def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# 'x=2에서 극댓값'을 빼면 a 미정, a에 따라 (2)의 b가 달라짐
def b_for(av):
    h = f.subs(a, av).subs(b, 0)
    rs = [r for r in sp.Poly(sp.diff(h, x), x).nroots() if abs(sp.im(r)) < 1e-12]
    return 10 - max(h.subs(x, sp.re(r)) for r in rs)
bs = [b_for(av) for av in [0, 1, -1, 2]]
assert abs(bs[0] + 6) < 1e-9 and abs(bs[1] + 16.7283) < 1e-3 and len({round(float(v), 6) for v in bs}) == 3   # a=±1 대칭이라 같은 값
abl('x=2에서 극댓값', '필요(없으면 a 미정, a=1이면 b≈-16.73)')
# '최댓값 10'을 빼면 b 미정
assert len({sp.solve(sp.Eq(M, m), b)[0] for m in [5, 10, 20]}) == 3
abl('(2) 최댓값 10', '필요(없으면 b 미정)')
# 극값 종류: '극솟값'이었다면 f'(2)=0에서 a=0뿐인데 그때 x=2는 극대 -> 조건을 만족시키는 a가 없음
assert sa == [0] and not (fp1.subs(x, 1) < 0 and fp1.subs(x, 3) > 0)
abl('극댓값(종류)', '필요(극솟값이면 만족시키는 a가 없음, 극대 확인 단계에서 일함)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D18)' and S1['key'] == 'D18' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '넓이', '둘러싸인', '그림', '우함수', '대칭']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|f'|우함수|대칭|최댓값", l_) for l_ in head), head
# 인쇄 N제 D18(75–79)·이전 회차 D18 서1과 다름
nj = open('/home/user/Finale/output/N제/미적분1_기말_N제_04_도함수의활용(1).md').read()
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '-x^4+ax^3+8x^2' not in t_ and '-x^4+8x^2+b' not in t_, fn
assert '## D18' in nj
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '26회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert '-x^4+ax^3+8x^2' not in t_, (r_, fn)
# 같은 회차 다른 parts: 같은 함수·같은 장치(극대 조건 → 우함수 → 최댓값) 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert '-x^4+ax^3+8x^2' not in b_, (fn, k_)
            if it.get('key') == 'D18': print(f'참고: {fn} {k_}번도 D18')
print('ALL OK')
