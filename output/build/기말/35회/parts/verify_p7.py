# -*- coding: utf-8 -*-
# 35회 서답형1 검증 · author='claude'
# 두 답 · 유일성(사차 일반 계수) · 원문 I28 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 35회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re, glob
x, h = sp.symbols('x h', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; cd = dict(S1['cond']); subs = [q_ for q_, _ in S1['subs']]
txt = bd + ''.join(cd.values()) + S1['after'] + ''.join(subs)
assert r"최고차항의 계수가 \(1\)인 사차함수 \(f(x)\)가 다음 조건을 만족시킨다." == bd
assert cd['가'] == r"모든 실수 \(x\)에 대하여 \(f(-x)=f(x)\)이다."
assert r"\(f(0)=7\)" in cd['나'] and r"\lim_{h\to0}\frac1h\int_1^{1+h} f'(t)\,dt=-6" in cd['나']
assert r"\(f(2)\)의 값을 구하시오" in subs[0] and r"\lim_{h\to0}\frac1h\int_2^{2+h} f'(t)\,dt" in subs[1]
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2

c3, c2, c1, c0, c4 = sp.symbols('c3 c2 c1 c0 c4')
def lim_at(f, p):
    """lim (1/h)∫_p^{p+h} f'(t)dt 를 정의대로 계산"""
    t = sp.Symbol('t')
    return sp.limit(sp.integrate(sp.diff(f, x).subs(x, t), (t, p, p + h)) / h, h, 0)
def solve_all(f0, L, lead=1, even=True, use_f0=True, use_lim=True):
    """조건을 만족시키는 사차함수(일반 계수) 전부: 해(dict) 목록과 일반식"""
    f = lead * x**4 + c3 * x**3 + c2 * x**2 + c1 * x + c0
    eqs = []
    if even: eqs += sp.Poly(sp.expand(f.subs(x, -x) - f), x).all_coeffs()
    if use_f0: eqs.append(f.subs(x, 0) - f0)
    if use_lim: eqs.append(lim_at(f, 1) - L)
    unk = [c3, c2, c1, c0] + ([lead] if isinstance(lead, sp.Symbol) else [])
    sol = sp.solve([e for e in eqs if e != 0], unk, dict=True)
    return f, sol
f_, sol = solve_all(7, -6)
assert len(sol) == 1 and len(sol[0]) == 4
f = sp.expand(f_.subs(sol[0])); assert f == x**4 - 5 * x**2 + 7
assert lim_at(f, 1) == sp.diff(f, x).subs(x, 1) == -6 and f.subs(x, 0) == 7
A1 = f.subs(x, 2); A2 = lim_at(f, 2)
assert A1 == 3 and A2 == sp.diff(f, x).subs(x, 2) == 12 and A1 != A2
assert r'\(3\)' in S1['ans'][0] and r'\(12\)' in S1['ans'][1]
print('S1 OK: 사차 일반 계수에서 f=x^4-5x^2+7 하나, (1) f(2)=3, (2) f\'(2)=12')

# ---- 원문 I28 직접 풀이: 9
bo, cho, anso, _ = F.I['I28']
assert anso == '9' and cho is None and r'f(0)=1' in bo and r"\int_1^{1+h} f'(t)\,dt=0" in bo
fo_, so = solve_all(1, 0); assert len(so) == 1
fo = sp.expand(fo_.subs(so[0])); assert fo == x**4 - 2 * x**2 + 1 and fo.subs(x, 2) == 9
assert fo.subs(x, 1) == 0 == sp.diff(fo, x).subs(x, 1)      # 원문은 f(1)=f'(1)=0
assert f.subs(x, 1) == 3 and sp.diff(f, x).subs(x, 1) == -6  # 이 문항은 갈라짐
print('I28 원문 OK: f=x^4-2x^2+1, f(2)=9')
norm = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = norm(bd + '(가)' + cd['가'] + '(나)' + cd['나'])
orig = norm(bo).replace(r'만족시킬때,\(f(2)\)의값을구하시오.', '만족시킨다.')
assert mine.replace('f(0)=7', 'f(0)=1').replace('dt=-6', 'dt=0') == orig, (mine, orig)
print('원문 형태 OK: 발문·(가)·(나) 꼴 그대로, f(0)=1 → 7, 극한값 0 → -6')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'-?\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d|\\frac1h|h\\to0|f\(-x\)', '', txt))}
print('본문 수(지수·극한 기호 제외):', sorted(BODY))
assert BODY == {-6, 0, 1, 2, 7}, BODY
assert not ({A1, A2} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
g_, s_ = solve_all(7, -6, lead=c4)
gg = sp.expand(g_.subs(s_[0])); assert gg.free_symbols - {x}
v1 = [gg.subs(list(gg.free_symbols - {x})[0], v).subs(x, 2) for v in (1, 2)]; assert v1[0] != v1[1]
abl("'최고차항의 계수가 1'", f'필요(없으면 f(2)가 정해지지 않음: 예 {v1[0]}, {v1[1]})')
g_, s_ = solve_all(7, -6, even=False)
gg = sp.expand(g_.subs(s_[0])); fs = sorted(gg.free_symbols - {x}, key=str); assert len(fs) == 2
abl('(가)', f'필요(없으면 계수 {len(fs)}개가 남아 f(2)가 정해지지 않음)')
g_, s_ = solve_all(7, -6, use_f0=False)
gg = sp.expand(g_.subs(s_[0])); assert gg.free_symbols - {x} == {c0} and sp.diff(gg, x).subs(x, 2) == 12
abl("'f(0)=7'", '필요(없으면 (1)의 f(2)가 정해지지 않음. (2)는 그대로 12)')
g_, s_ = solve_all(7, -6, use_lim=False)
gg = sp.expand(g_.subs(s_[0])); assert gg.free_symbols - {x} == {c2}
abl('(나)의 극한', '필요(없으면 이차항의 계수가 남아 (1)·(2) 모두 정해지지 않음)')

# ---- 오답 경로
W = S1['wrong']
a = sp.Symbol('a'); g = x**4 + a * x**2 + 7
def w_(eq): return g.subs(a, sp.solve(eq, a)[0])
w = w_(g.subs(x, 1) + 6); assert w.subs(x, 2) == -33 and sp.diff(w, x).subs(x, 2) == -24 and r'\(-33\)' in W and r'\(-24\)' in W
w = w_(2 * sp.diff(g, x).subs(x, 1) + 6); assert w.subs(x, 2) == 9 and r'\(9\)' in W and r'-\dfrac72' in W
w = w_(4 + a + 6); assert w.subs(x, 2) == -17 and r'\(-17\)' in W
assert (f - 7).subs(x, 2) == -4 and r'\(-4\)' in W
assert A1 == 3 and r'\(f(2)\)로 읽어 \(3\)' in W
assert (4 * x**3).subs(x, 2) == 32 and r'\(32\)' in W and 32 - 10 == 22 and r'\(22\)' in W
print('오답 경로 OK: (1) -33, 9, -17, -4 · (2) 3, 32, 22, -24')

# ---- 형식
for k in ('body', 'cond', 'after', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k in S1, k
assert S1['key'] == 'I28' and S1['bunseok'] is False
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '접선', '실근', '만나', '교점', '절댓값', '주기', '수직선', '극값', '극대', '극소', '부등식', '부정적분', '증가', '감소', '오직', '합'):
    assert wd not in txt, wd
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m in re.finditer(r'^## I28[ \n].*?(?=^## |\Z)', s, re.S | re.M): nz += m.group(0)
assert nz and 'dt=-6' not in nz and 'x^4-5x^2+7' not in nz and r'\int_2^{2+h}f\'(t)' not in nz and r"\int_2^{2+h} f'(t)" not in nz
print('N제 I28 절 대조 OK: 극한값 -6, x^4-5x^2+7, ∫_2^{2+h} f\' 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..'))) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if re.search(r"f\(0\)=7\\\), \\\(\\displaystyle\\lim_\{h\\to0\}\\frac1h\\int_1\^\{1\+h\} f'\(t\)\\,dt=-6", s) or 'x^4-5x^2+7' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7.py' or bn.startswith('verify'): continue
    s = open(fn).read()
    assert 'x^4-5x^2' not in s and '4x^3-10x' not in s, bn      # 같은 회차 다른 번호와 같은 함수 금지(3번 I50 대조)
    print(f'겹침 대조 {bn}: f(-x)=f(x) {"있음" if "f(-x)=f(x)" in s else "없음"}, (1/h)∫ 극한 {"있음" if re.search(r"frac1h.{0,12}int", s) else "없음"}, 사차함수 낱말 {"있음" if "사차함수" in s else "없음"}')
print('ALL OK')
