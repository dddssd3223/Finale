# -*- coding: utf-8 -*-
# 31회 서답형2 후보 AS2 검증 · author='claude'
# 세 답 · 유일성(일반 다항식 계수 비교) · (가) 성립 확인 · 원문 I67 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식
# 실행: 31회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re
x, t = sp.symbols('x t', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; cond = dict(S2['cond'])
txt = bd + ''.join(cond.values()) + S2['after'] + ''.join(subs)
assert '두 다항함수' in bd and '모든 실수' in bd
assert r"\int_2^x tf(t)\,dt+\int_{-1}^x tg(t)\,dt=3x^4+4x^3-3x^2-44" in cond['가'] and r"f(x)=xg'(x)" in cond['나']
assert r"\(g(2)\)" in subs[0] and r"\int_0^3 g(x)\,dx" in subs[1] and r"\int_{-1}^2 xf(x)\,dx" in subs[2]

def solve_all(RHS, lo_f, lo_g, N=6, nb=None):
    """(가)(나)를 만족시키는 N차 이하 다항함수 g 전수(일반 계수 비교). nb: (나)를 바꾼 f=nb(g)"""
    cs = sp.symbols(f'c0:{N + 1}')
    g = sum(cs[i] * x**i for i in range(N + 1))
    f = x * sp.diff(g, x) if nb is None else nb(g)
    E = sp.expand(sp.integrate((t * f.subs(x, t)), (t, lo_f, x)) + sp.integrate(t * g.subs(x, t), (t, lo_g, x)) - RHS)
    sol = sp.solve(sp.Poly(E, x).all_coeffs(), cs, dict=True)
    return [(sp.expand(g.subs(s_)), sp.expand(f.subs(s_))) for s_ in sol]

RHS = 3 * x**4 + 4 * x**3 - 3 * x**2 - 44
for N in (2, 4, 6):
    got = solve_all(RHS, 2, -1, N); assert got == [(4 * x**2 + 6 * x - 6, 8 * x**2 + 6 * x)], got
g, f = solve_all(RHS, 2, -1, 4)[0]
print('S2 유일성 OK: (가)(나) ⇔ g=4x^2+6x-6, f=8x^2+6x (6차 이하 일반 다항식 계수 비교)')
# 차수 일반: (xg)' = 12x^2+12x-6 이면 xg = 4x^3+6x^2-6x+C, x=0에서 C=0 → g 유일
assert sp.expand(sp.diff(RHS, x) / x) == 12 * x**2 + 12 * x - 6 == sp.expand(f + g) == sp.expand(sp.diff(x * g, x))
# (가)가 실제로 항등식인지
L = sp.integrate(t * f.subs(x, t), (t, 2, x)) + sp.integrate(t * g.subs(x, t), (t, -1, x))
assert sp.expand(L - RHS) == 0

A1 = g.subs(x, 2); A2 = sp.integrate(g, (x, 0, 3)); A3 = sp.integrate(x * f, (x, -1, 2))
assert (A1, A2, A3) == (22, 45, 48)
# (3) 대입 길: x=-1 → ∫_2^{-1} t f = RHS(-1)
assert -RHS.subs(x, -1) == A3 == 48
# 같은 구간에서 ∫xf 와 ∫xg 가 다른 값(g를 f로 잘못 읽은 x=2 대입이 정답이 되지 않음)
XG = sp.integrate(x * g, (x, -1, 2)); assert XG == RHS.subs(x, 2) == 24 and XG != A3
assert sp.integrate(x * f, (x, -2, 2)) == sp.integrate(x * g, (x, -2, 2))   # 대칭 구간이면 같아짐 — 그래서 대칭을 깸
got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [A1, A2, A3], got
print('S2 답 OK: (1) 22 (2) 45 (3) 48 — (3)은 x=-1 대입만으로도 48, 같은 구간의 ∫xg=24 와 다름')

# ---- 원문 I67 직접 풀이: 72 (①)
bo, cho, anso, _ = F.I['I67']
assert anso == '①' and cho[0] == '72' and '3x^4+8x^3-3x^2' in bo
go = solve_all(3 * x**4 + 8 * x**3 - 3 * x**2, 1, -1, 4); assert go == [(4 * x**2 + 12 * x - 6, 8 * x**2 + 12 * x)]
assert sp.integrate(go[0][0], (x, 0, 3)) == 72
print('I67 원문 OK: g=4x^2+12x-6, 72 (①)')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {0, 1, 2, 3, 4, 44}, BODY
assert len(set(got)) == 3 and not (set(got) & BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
# (나) 없음: f+g만 정해짐 → g 미정 (g=4x^2+6x-6, g=0 둘 다 f=12x^2+12x-6-g 로 (가)의 미분식을 만족)
abl('(나)', '필요(빼면 f+g=12x^2+12x-6만 남아 g 미정)')
for kc in (0, -36, 44):
    assert solve_all(RHS + 44 + kc, 2, -1, 4) == []
abl('상수항 -44', '필요(다른 값이면 (가)를 만족시키는 다항함수가 없음, (3)의 값도 달라짐)')
assert solve_all(RHS, 1, -1, 4) == [] and solve_all(RHS, 2, -2, 4) == []
abl('아래끝 2, -1', '필요(1, -1 이나 2, -2 로 바꾸면 (가)가 성립하지 않음)')
RHS1 = 3 * x**4 + 4 * x**3 - 3 * x**2
g1, f1 = solve_all(RHS1, 1, -1, 4)[0]; assert g1 == g and sp.integrate(x * f1, (x, -1, 1)) == 4
abl('아래끝을 대칭(1, -1 또는 2, -2)으로 둔 꼴', '버림(∫xf=∫xg 가 되어 잘못 읽은 대입이 정답이 됨, 1, -1 이면 답이 x^3의 계수 4)')
abl("'다항함수'", '필요(x로 나누는 것과 x=0 대입으로 적분상수를 정하는 근거)')
abl("'모든 실수 x'", '필요(항등식이 아니면 미분 불가)')

# ---- 오답 경로 값
W = S2['wrong']
c0, c1, c2 = sp.symbols('c0 c1 c2'); gg = c2 * x**2 + c1 * x + c0
s_ = sp.solve(sp.Poly(sp.expand(gg + sp.diff(gg, x) - (12 * x**2 + 12 * x - 6)), x).all_coeffs(), [c0, c1, c2])
gw = gg.subs(s_); assert sp.expand(gw - (12 * x**2 - 12 * x + 6)) == 0 and gw.subs(x, 2) == 30
assert (4 * x**3 + 6 * x**2 - 6 * x).subs(x, 2) == 44 and (12 * x**2 + 12 * x - 6).subs(x, 2) == 66
assert sp.cancel(RHS1 / x).subs(x, 2) == 34
assert sp.integrate(f, (x, 0, 3)) == 99 and sp.integrate(4 * x**3 + 6 * x**2 - 6 * x, (x, 0, 3)) == 108
assert RHS.subs(x, -1) == -48 and RHS.subs(x, 2) == 24 and RHS1.subs(x, -1) == -4
for w in [r'\(30\)', r'\(44\)', r'\(66\)', r'\(34\)', r'\(99\)', r'\(108\)', r'\(-48\)', r'\(24\)', r'\(-4\)']:
    assert w in W, w
assert not (set(got) & {30, 44, 66, 34, 99, 108, -48, 24, -4})
print('오답 OK: (1) 30, 44, 66, 34 · (2) 99, 108 · (3) -48, 24, -4')

# ---- 우회로
assert RHS.subs(x, 2) == 24 == sp.integrate(x * g, (x, -1, 2)) != A3   # x=2 대입은 ∫xg 만 줌(정답 48과 다름)
assert A1 not in {RHS.subs(x, v) for v in (-1, 0, 2, 3)} and A2 not in {RHS.subs(x, v) for v in (-1, 0, 2, 3)}
print('우회로 OK: (1)(2)는 대입 값으로 나오지 않음, 세 답 모두 본문 수와 다름')

# ---- 형식·배점
assert len(S2['subs']) == 3 and len(S2['ans']) == 3 and len(S2['sol']) == 3 and [k_ for k_, _ in S2['cond']] == ['가', '나']
assert [q_[1] for q_ in S2['subs']] == ['4점, 답만 적으시오.', '3점, 답만 적으시오.', '3점, 답만 적으시오.']
pts = [int(v_) for line_ in S2['rubric'] for v_ in re.findall(r'\[(\d)점\]', line_)]
assert pts == [4, 3, 3], pts
assert S2['level'] == '중상' and S2['db_ref'] == 'I67 후보_순위 4' and S2['key'] == 'I67' and S2['bunseok'] is False and S2['cand'] == 'AS2'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '|', '절댓값', '실근', '접선', '넓이', '개수', '만나', '교점', '수직선', '부등식', 'begin{cases}', '<img']:
    assert bad_w not in txt, bad_w
flds = [bd, S2['after']] + list(cond.values()) + subs + S2['rubric'] + S2['sol'] + [S2['fast'], S2['wrong'], S2['note'], S2['var']] + S2['ans'] + list(S2['core'].values())
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m_ in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m_ and '>' not in m_, m_
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|곱의 미분|대입", l_) for l_ in head), head
# 인쇄 N제·다른 회차에 같은 (가) 없음
KEYS = ['3x^4+4x^3-3x^2-44', r'\int_2^x tf(t)\,dt+\int_{-1}^x tg(t)']
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert not any(k_ in t_ for k_ in KEYS), fn
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '31회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert not any(k_ in open(os.path.join(pd, fn)).read() for k_ in KEYS), (r_, fn)
# ---- 같은 회차 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'위끝 x 적분': [], '대칭 구간 적분': [], '부정적분': [], '넓이': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7b.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + str(it.get('after') or '')
            assert not any(k2 in b_ for k2 in KEYS) and "xg'(x)" not in b_, (fn, k_)
            if it.get('key') == 'I67': print(f'참고: {fn} {k_}번도 I67')
            if re.search(r'\\int_[^ ]*\^\{?x', b_): cnt['위끝 x 적분'].append(str(k_))
            if re.search(r'\\int_\{?-(\\?\w+)\}?\^\{?\1', b_): cnt['대칭 구간 적분'].append(str(k_))
            if '부정적분' in b_: cnt['부정적분'].append(str(k_))
            if '넓이' in b_: cnt['넓이'].append(str(k_))
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
