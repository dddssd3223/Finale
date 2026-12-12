# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 I1) 검증 · author='claude'
import sympy as sp, os, sys, re
x, c, C = sp.symbols('x c C')
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---------- 원문 I1 직접 풀이: f(2)=8 (④)
bo, cho, ao, _ = F.I['I1']
assert ao == '④' and cho[3] == '8' and "6x^2-2f(1)x" in bo
fo = sp.integrate(6 * x**2 - 2 * c * x, x) + 4
co = sp.solve(sp.Eq(fo.subs(x, 1), c), c); assert co == [3]
assert fo.subs(c, 3).subs(x, 2) == 8
print('I1 원문 직접 풀이: f(1)=3, f(2)=8 (④) 확인')

# ---------- 본문
bd = S1['body']
assert r"f'(x)=3x^2-6x+f(2),\quad f(0)=13" in bd
f = sp.integrate(3 * x**2 - 6 * x + c, x) + C
sC = sp.solve(sp.Eq(f.subs(x, 0), 13), C); assert sC == [13]
f = f.subs(C, 13)
sc = sp.solve(sp.Eq(f.subs(x, 2), c), c); assert sc == [-9]          # 일차방정식, 해 하나
ans1 = sc[0]
f1 = f.subs(c, ans1)
assert sp.expand(f1) == x**3 - 3 * x**2 - 9 * x + 13 and f1.subs(x, 2) == ans1 and f1.subs(x, 0) == 13
print('S1 (1) OK: f(2)=-9 (유일)')

fp = sp.diff(f1, x)
assert sp.expand(fp - 3 * (x - 3) * (x + 1)) == 0
assert fp.subs(x, -2) > 0 and fp.subs(x, 0) < 0 and fp.subs(x, 4) > 0
mins = [r for r in sp.solve(fp, x) if fp.subs(x, r - sp.Rational(1, 2)) < 0 and fp.subs(x, r + sp.Rational(1, 2)) > 0]
assert mins == [3]
ans2 = f1.subs(x, 3); assert ans2 == -14
print('S1 (2) OK: 극소 x=3, 극솟값 -14 (극소점 하나)')


def nums_of(s_): return [sp.Integer(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [ans1] and nums_of(S1['ans'][1]) == [ans2]
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt)))
assert nums == {'2', '3', '6', '0', '13'}, nums
assert str(abs(ans1)) not in nums and str(abs(ans2)) not in nums and ans1 != ans2

# 오답 값
assert sp.solve(sp.Eq((f - 13).subs(x, 2), c), c) == [4]                      # 적분상수 누락
assert sp.solve(sp.Eq((x**3 - 6 * x**2 + c * x + 13).subs(x, 2), c), c) == [3]  # -6x → -6x^2
assert f1.subs(x, -1) == 18                                                       # 극댓값과 혼동
assert (x**3 - 3 * x**2 + 9 * x + 13).subs(x, 3) == 40                            # 부호 실수
assert sp.discriminant(3 * x**2 - 6 * x + 4, x) < 0                               # c=4면 극값 없음
for w in ['c=4', 'c=3', '18', '40']: assert w in S1['wrong'].replace('\\(', '').replace('\\)', ''), w
print('오답 OK: 4, 3, 18, 40')


def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# f(0)=13을 빼면 c가 적분상수에 따라 달라짐
assert len({sp.solve(sp.Eq((x**3 - 3 * x**2 + c * x + K).subs(x, 2), c), c)[0] for K in (0, 13, 20)}) == 3
abl('f(0)=13', '필요(없으면 f(2)가 정해지지 않음)')
# 자기참조 f(2)를 상수(예: 원문 습관의 고정값 -9가 아닌 임의 상수)로 바꾸면 (2)의 답이 상수에 따라 달라짐
assert len({(x**3 - 3 * x**2 + K * x + 13).subs(x, 2) for K in (-9, -6, 0)}) == 3
abl("f'의 f(2)(자기참조)", '필요(상수로 두면 f(2)가 정해지지 않음)')
# 대입 점을 원문처럼 x=1로 읽으면 c=8-... 다른 값
assert sp.solve(sp.Eq(f.subs(x, 1), c), c) == []
abl('대입 점 x=2', f"필요(f(1)이었다면 c=1-3+c+13 → 모순, 답 없음: {sp.solve(sp.Eq(f.subs(x, 1), c), c)})")

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 I1)' and S1['key'] == 'I1' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '넓이', '실근', '만나', '교점', '절댓값', '증가', '감소', '접선', '부정적분', '주기']:
    assert bad_w not in txt, bad_w
assert not re.search(r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt) and not re.search(r"\((?:x-[a-z]|x\+[a-z])\)\^", txt)
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|f'|극솟|f\(2\)", l_) for l_ in head), head
# 인쇄 N제·이전 회차와 다름
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '3x^2-6x+f(2)' not in t_, fn
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '27회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert '-6x+f(2)' not in open(os.path.join(pd, fn)).read(), (r_, fn)
print('ALL OK')
