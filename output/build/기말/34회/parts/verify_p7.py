# -*- coding: utf-8 -*-
# 34회 서답형1 검증 · author='claude'
# 두 답 · 유일성(차수 일반) · 원문 I3 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 34회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re, glob
x = sp.Symbol('x', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"다항함수 \(f(x)\)의 한 부정적분 \(F(x)\)가 모든 실수 \(x\)에 대하여" in bd and r"\[F(x)=f(x)+3x^3-10x^2\]" in bd
assert r"함수 \(f(x)\)를 구하시오" in subs[0] and r"\(f(x)=5x^2\)을 만족시키는 양수 \(x\)의 값" in subs[1]
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2

def solve_f(P, deg=6):
    """F=f+P, F'=f 를 만족시키는 다항함수 f(차수 deg까지 일반 계수) 전부"""
    c = sp.symbols('c0:%d' % (deg + 1))
    f = sum(c[k] * x**k for k in range(deg + 1))
    eq = sp.Poly(sp.expand(f - sp.diff(f, x) - sp.diff(P, x)), x).all_coeffs()
    sol = sp.solve(eq, c, dict=True)
    assert len(sol) == 1 and len(sol[0]) == deg + 1          # 모든 계수가 정해짐
    return sp.expand(f.subs(sol[0]))
f = solve_f(3 * x**3 - 10 * x**2)
assert f == 9 * x**2 - 2 * x - 2
Fx = f + 3 * x**3 - 10 * x**2; assert sp.expand(sp.diff(Fx, x) - f) == 0
rts = sp.solve(sp.Eq(f, 5 * x**2), x); assert set(rts) == {1, R(-1, 2)}
pos = [v for v in rts if v > 0]; assert pos == [1]
assert r'9x^2-2x-2' in S1['ans'][0] and r'\(1\)' in S1['ans'][1]
print('S1 OK: 6차까지 일반 계수에서 f=9x^2-2x-2 하나, f=5x^2의 해 -1/2, 1 → 양수 1')

# ---- 원문 I3 직접 풀이: 2 (①)
bo, cho, anso, _ = F.I['I3']
assert anso == '①' and cho[0] == '2' and r'F(x)=f(x)+2x^3-7x^2' in bo and r'f(x)=5x^2' in bo
fo = solve_f(2 * x**3 - 7 * x**2); assert fo == 6 * x**2 - 2 * x - 2
ro = sp.solve(sp.Eq(fo, 5 * x**2), x); assert len(ro) == 2 and sp.simplify(sum(ro)) == 2
print('I3 원문 OK: f=6x^2-2x-2, 근의 합 2 (①)')
norm = lambda s: re.sub(r'\s+', '', s)
assert norm(bd).replace('3x^3-10x^2', '2x^3-7x^2').replace('다음물음에답하시오.', '') == norm(bo).replace(r'방정식\(f(x)=5x^2\)의모든실근의합은?', '')
print('원문 형태 OK: 발문·식 꼴 그대로, 계수만 2x^3-7x^2 → 3x^3-10x^2')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {3, 5, 10}, BODY
assert 1 not in BODY

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
g_ = solve_f(-10 * x**2); assert g_ == -20 * x - 20
abl("'3x^3'", f'필요(없으면 f={g_}로 달라짐)')
g_ = solve_f(3 * x**3); assert g_ == 9 * x**2 + 18 * x + 18 and not [v for v in sp.solve(sp.Eq(g_, 5 * x**2), x) if v > 0]
abl("'-10x^2'", f'필요(없으면 f={g_}, (2)의 양수인 값이 없음)')
assert len(rts) == 2
abl("'양수'", '필요(없으면 값이 -1/2, 1 둘)')

# ---- 오답 경로
W = S1['wrong']
assert r'9x^2-20x\)' in W and r'9x^2-20x-20' in W
assert sorted(sp.solve(sp.Eq(9 * x**2 - 20 * x, 5 * x**2), x)) == [0, 5] and r'\(5\)' in W
assert max(sp.solve(f, x)) == (1 + sp.sqrt(19)) / 9 and r'\dfrac{1+\sqrt{19}}{9}' in W
print('오답 경로 OK')

# ---- 형식
for k in ('body', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k in S1, k
assert S1['key'] == 'I3' and S1['bunseok'] is False
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt
for wd in ('넓이', '접선', '실근', '만나', '교점', '절댓값', '주기', '수직선', '극', '부등식', '오직', '합'):
    assert wd not in txt, wd
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m in re.finditer(r'^## I3[ \n].*?(?=^## )', s, re.S | re.M): nz += m.group(0)
assert nz and '3x^3-10x^2' not in nz and '9x^2-2x-2' not in nz
print('N제 I3 절 대조 OK: 3x^3-10x^2, 9x^2-2x-2 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..'))) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if 'f(x)+3x^3-10x^2' in s or 'f(x)=9x^2-2x-2' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7.py' or bn.startswith('verify'): continue
    s = open(fn).read()
    print(f'겹침 대조 {bn}: 부정적분 낱말 {"있음" if "부정적분" in s else "없음"}, F(x)=f(x)+ 꼴 {"있음" if "F(x)=f(x)" in s else "없음"}')
print('ALL OK')
