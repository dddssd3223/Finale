# -*- coding: utf-8 -*-
# 34회 서답형1 검증 · author='claude'
# 두 답 · 유일성 · 원문 I26 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 34회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re, glob
x, a, b = sp.symbols('x a b', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"\(f(x)=x^2+ax+b\)" in bd and r"\int_{-3}^3 xf(x)\,dx=\int_{-3}^3 f(x)\,dx=72" in bd
assert r"\(a\)의 값" in subs[0] and r"\(f(2)\)의 값" in subs[1]
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2

def solve_item(L, V, pt):
    f = x**2 + a * x + b
    e1 = sp.integrate(sp.expand(x * f), (x, -L, L)) - V
    e2 = sp.integrate(f, (x, -L, L)) - V
    sol = sp.solve([e1, e2], [a, b], dict=True)
    assert len(sol) == 1                       # 일차 연립이라 해가 하나
    return sol[0][a], sol[0][b], f.subs(sol[0]).subs(x, pt), e1, e2
A, B, V2, e1, e2 = solve_item(3, 72, 2)
assert (A, B, V2) == (4, 9, 21)
assert sp.expand(e1 - (18 * a - 72)) == 0 and sp.expand(e2 - (18 + 6 * b - 72)) == 0
assert r'\(4\)' in S1['ans'][0] and r'\(21\)' in S1['ans'][1] and A != V2          # A9
print('S1 OK: a=4, b=9, (1) 4, (2) f(2)=21 — 해가 하나')

# ---- 원문 I26 직접 풀이: 11
bo, cho, anso, _ = F.I['I26']
assert anso == '11' and cho is None and r'\int_{-3}^3 xf(x)\,dx=\int_{-3}^3 f(x)\,dx=36' in bo and r'\(f(2)\)' in bo
assert solve_item(3, 36, 2)[:3] == (2, 3, 11)
print('I26 원문 OK: a=2, b=3, f(2)=11')
# 원문 형태 유지: 값 36 → 72 한 곳만 다름
norm = lambda s: re.sub(r'\s+', '', s)
assert norm(bd).replace('=72', '=36').replace('다음물음에답하시오.', r'\(f(2)\)의값을구하시오.') == norm(bo)
print('원문 형태 OK: 발문·식·단서 그대로, 값 36 → 72')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {2, 3, 72}, BODY
assert not ({A, V2} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
s_ = sp.solve(e2, [a, b], dict=True); assert s_ == [{b: 9}]
abl("'∫xf=72'", '필요(없으면 a가 정해지지 않아 (1)·(2) 모두 미정)')
s_ = sp.solve(e1, [a, b], dict=True); assert s_ == [{a: 4}]
abl("'∫f=72'", '필요(없으면 b가 정해지지 않아 f(2)=12+b 미정)')

# ---- 오답 경로
W = S1['wrong']
w1 = sp.solve(9 * a - 72, a)[0]; assert w1 == 8 and r'\(8\)' in W
w1b = sp.solve(6 * a - 72, a)[0]; assert w1b == 12 and r'\(12\)' in W
assert r'\(9\)' in W                                                   # b에서 멈춤
bb = sp.solve(6 * b - 72, b)[0]; assert bb == 12 and 4 + 8 + bb == 24 and r'f(2)=24' in W
bb = sp.solve(9 + 3 * b - 72, b)[0]; assert bb == 21 and 4 + 8 + bb == 33 and r'f(2)=33' in W
assert r'\(11\)' in W
assert len({4, 21, 8, 12, 9, 24, 33, 11}) == 8
print('오답 경로 OK: (1) 8, 12 · (2) 9, 24, 33, 11')

# ---- 형식
for k in ('body', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k in S1, k
assert S1['key'] == 'I26' and S1['bunseok'] is False and S1['db_ref'] == 'I26 후보_순위 1'
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt
for wd in ('넓이', '접선', '실근', '만나', '교점', '절댓값', '주기', '수직선', '극', '부등식', '오직'):
    assert wd not in txt, wd
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조: 값 72, a=4, b=9 계열이 없는지
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m in re.finditer(r'^## I26.*?(?=^## )', s, re.S | re.M): nz += m.group(0)
n72 = [m for m in re.findall(r'xf\(x\)\\,dx=\\int_\{-3\}\^3 f\(x\)\\,dx=(\d+)', nz)]
assert n72 and set(n72) == {'36'}, n72
print('N제 I26 절 대조 OK: 같은 꼴 조건의 값은', sorted(set(n72)), '뿐')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..'))) or 'verify' in fn: continue
    s = open(fn).read()
    for m in re.finditer(r'xf\(x\)\\,dx=\\int_\{-3\}\^\{?3\}? f\(x\)\\,dx=(\d+)', s): hits.append((os.path.relpath(fn, HERE), m.group(1)))
print('다른 회차의 같은 꼴 조건:', sorted(set(hits)))
assert all(v != '72' for _, v in hits)

# ---- 같은 회차 다른 parts와 겹침(있는 파일만): 대칭 구간에서 xf(x)·f(x) 정적분으로 계수 정하기
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn in ('p7.py',) or bn.startswith('verify'): continue
    s = open(fn).read()
    print(f'겹침 대조 {bn}: xf(x) 적분 {"있음" if "xf(x)" in s else "없음"}, 대칭 구간 {"있음" if re.search(r"int_\{-(\w+)\}\^\{?\1", s) else "없음"}')
print('ALL OK')
