# -*- coding: utf-8 -*-
# 36회 서답형1 검증 · author='claude'
# 두 답 · 유일성 · 원문 I1 직접 풀이 · 원문 형태 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 36회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re, glob
x, c, C = sp.symbols('x c C', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"\[f'(x)=12x^2-6f(1)x,\quad f(0)=8\]" in bd and bd.startswith(r"다항함수 \(f(x)\)가")
assert subs == [r"\(f(1)\)의 값을 구하시오.", r"\(f(2)\)의 값을 구하시오."]
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2 and 'cond' not in S1

def solve_self(A, B, f0, at=1, use_f0=True):
    """f'(x)=A x^2 - B f(at) x, f(0)=f0 을 만족시키는 다항함수 전부: (c 해 목록, f 일반식)"""
    f = sp.integrate(A * x**2 - B * c * x, x) + (f0 if use_f0 else C)
    return sp.solve(sp.Eq(f.subs(x, at), c), c), f
cs, fg = solve_self(12, 6, 8)
assert cs == [3]
f = sp.expand(fg.subs(c, 3)); assert f == 4 * x**3 - 9 * x**2 + 8
assert sp.expand(sp.diff(f, x) - (12 * x**2 - 6 * f.subs(x, 1) * x)) == 0 and f.subs(x, 0) == 8
A1 = f.subs(x, 1); A2 = f.subs(x, 2)
assert (A1, A2) == (3, 4) and A1 != A2
assert r'\(3\)' in S1['ans'][0] and r'\(4\)' in S1['ans'][1]
print("S1 OK: c=12-3c에서 c=3 하나, f=4x^3-9x^2+8, (1) f(1)=3, (2) f(2)=4")

# ---- 원문 I1 직접 풀이: f(1)=3, f(2)=8 (④)
bo, cho, anso, _ = F.I['I1']
assert r"f'(x)=6x^2-2f(1)x,\quad f(0)=4" in bo and cho == ['5', '6', '7', '8', '9'] and anso == '④'
co, fo_ = solve_self(6, 2, 4); assert co == [3]
fo = sp.expand(fo_.subs(c, 3)); assert fo == 2 * x**3 - 3 * x**2 + 4 and fo.subs(x, 2) == 8 == int(cho[3])
print('I1 원문 OK: f=2x^3-3x^2+4, f(2)=8')
norm = lambda s: re.sub(r'\s+', '', s)
mine = norm(bd).replace('12x^2', '6x^2').replace('6f(1)x', '2f(1)x').replace('f(0)=8', 'f(0)=4').replace('을만족시킨다.다음물음에답하시오.', '')
orig = norm(bo).replace(r'를만족시킬때,\(f(2)\)의값은?', '')
assert mine == orig, (mine, orig)
print('원문 형태 OK: 발문·가운데 줄 식 꼴 그대로, 6 → 12, 2 → 6, f(0)=4 → 8')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {0, 1, 2, 6, 8, 12}, BODY
assert not ({A1, A2} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
s_, g_ = solve_self(12, 6, 8, use_f0=False)
gg = sp.expand(g_.subs(c, s_[0])); assert C in gg.free_symbols and gg.subs(x, 1).has(C)
abl("'f(0)=8'", '필요(없으면 적분상수가 남아 f(1), f(2)가 정해지지 않음)')
s_, g_ = solve_self(6, 6, 8); v = sp.expand(g_.subs(c, s_[0]))
assert (v.subs(x, 1), v.subs(x, 2)) != (A1, A2)
abl("계수 '12'", f'필요(원문의 6으로 두면 f(1)={v.subs(x, 1)}, f(2)={v.subs(x, 2)})')
s_, g_ = solve_self(12, 2, 8); v = sp.expand(g_.subs(c, s_[0]))
assert (v.subs(x, 1), v.subs(x, 2)) != (A1, A2)
abl("계수 '6'", f'필요(원문의 2로 두면 f(1)={v.subs(x, 1)}, f(2)={v.subs(x, 2)})')
s_, g_ = solve_self(12, 6, 8, at=2); v = sp.expand(g_.subs(c, s_[0]))
assert (v.subs(x, 1), v.subs(x, 2)) != (A1, A2)
abl("'f(1)'", f'필요(f(2)로 바꾸면 f(1)={v.subs(x, 1)}, f(2)={v.subs(x, 2)})')

# ---- 오답 경로
W = S1['wrong']
w1 = sp.solve(sp.Eq(4 - 3 * c, c), c); assert w1 == [1] and r'\(1\)' in W
w2 = sp.solve(sp.Eq(12 - 3 * c + 8, c), c); assert w2 == [5] and r'\(5\)' in W
w3 = sp.solve(sp.Eq(4 - 6 * c + 8, c), c); assert w3 == [R(12, 7)] and r'\dfrac{12}{7}' in W
assert (4 * x**3 - 3 * x**2 + 8).subs(x, 2) == 28 and r'\(28\)' in W
assert (4 * x**3 - 15 * x**2 + 8).subs(x, 2) == -20 and r'\(-20\)' in W
assert sp.diff(f, x).subs(x, 2) == 12 and r'\(12\)' in W
assert (f - 8).subs(x, 2) == -4 and r'\(-4\)' in W
assert not ({1, 5, R(12, 7)} & {A1}) and not ({28, -20, 12, -4} & {A2})
print('오답 경로 OK: (1) 1, 5, 12/7 · (2) 28, -20, 12, -4')

# ---- 형식
for k_ in ('body', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k_ in S1, k_
assert S1['key'] == 'I1' and S1['bunseok'] is False
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '접선', '만나', '교점', '주기', '수직선', '극', '부등식', '오직', '합', '실근', '증가', '감소', '모든'):
    assert wd not in txt, wd
allt = ' '.join([S1['fast'], S1['wrong'], S1['note']] + S1['sol'] + S1['rubric'])
assert '중근' not in allt and '이러한' not in allt and '이와 같은' not in allt
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m_ in re.finditer(r'^## I1\b.*?(?=^## |\Z)', s, re.S | re.M): nz += m_.group(0)
assert nz and '6x^2-2f(1)x' in nz
assert '12x^2' not in nz and 'f(0)=8' not in nz and '6f(1)' not in nz and '4x^3-9x^2' not in nz
print('N제 I1 절 대조 OK: 12x^2, 6f(1), f(0)=8 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..')) + os.sep) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if '12x^2-6f(1)x' in s or '4x^3-9x^2+8' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7.py' or bn.startswith('verify'): continue
    s = open(fn).read()
    print(f"겹침 대조 {bn}: 도함수 식 안의 함숫값 꼴(f(1)x 등) {'있음' if re.search(r'f\(\d\)x', s) else '없음'}, 4x^3-9x^2 {'있음' if '4x^3-9x^2' in s else '없음'}")
print('ALL OK')
