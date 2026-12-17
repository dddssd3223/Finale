# -*- coding: utf-8 -*-
# 33회 서답형1 검증 · author='claude'
# 두 답 · 유일성(일반 홀함수 다항식으로 기호 계산) · 원문 I29 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 33회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re
x = sp.Symbol('x', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"\(f(-x)=-f(x)\)를 만족시키고 \(\displaystyle\int_0^3 xf(x)\,dx=4\)일 때" in bd
assert r"\int_{-3}^3 (x+1)f(x)\,dx" in subs[0] and r"\int_{-3}^3 (2x+1)^2f(x)\,dx" in subs[1]

def solve_item(L, val, weights, deg=9):
    """홀함수 다항식 f=Σ a_k x^(2k+1) 전체에서 ∫_0^L x f = val 일 때 ∫_{-L}^{L} w f 가 계수와 무관하게 정해지는지"""
    a = sp.symbols('a0:%d' % ((deg + 1) // 2))
    f = sum(a[k] * x**(2 * k + 1) for k in range(len(a)))
    assert sp.expand(f.subs(x, -x) + f) == 0
    c = sp.integrate(x * f, (x, 0, L)) - val
    a0 = sp.solve(c, a[0])[0]
    out = []
    for w in weights:
        v = sp.simplify(sp.integrate(sp.expand(w * f), (x, -L, L)).subs(a[0], a0))
        assert not v.free_symbols, (w, v)          # 남은 계수와 무관 → 값이 하나
        out.append(v)
    return out
A1, A2 = solve_item(3, 4, [x + 1, (2 * x + 1)**2])
assert (A1, A2) == (8, 32)
assert r'\(8\)' in S1['ans'][0] and r'\(32\)' in S1['ans'][1] and A1 != A2          # A9
print('S1 OK: 홀함수 다항식(9차까지 일반 계수) 전체에서 (1) 8, (2) 32 — 계수와 무관하게 하나')
# 구체 예 둘
for f_ in (R(4, 9) * x, R(20, 243) * x**3):
    assert sp.integrate(x * f_, (x, 0, 3)) == 4
    assert sp.integrate((x + 1) * f_, (x, -3, 3)) == 8 and sp.integrate((2 * x + 1)**2 * f_, (x, -3, 3)) == 32

# ---- 원문 I29 직접 풀이: 24 (④)
bo, cho, anso, _ = F.I['I29']
assert anso == '④' and cho[3] == '24' and r'\int_0^1 xf(x)\,dx=3' in bo and '(x+2)^2f(x)' in bo
assert solve_item(1, 3, [(x + 2)**2]) == [24]
print('I29 원문 OK: 24 (④)')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {0, 1, 2, 3, 4}, BODY
assert not ({A1, A2} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
g1, g2 = x, x + 1                    # f(-x)=-f(x) 없이: ∫_0^3 x f = 4 로 맞춘 두 함수
vals = []
for g_ in (g1, g2):
    k_ = 4 / sp.integrate(x * g_, (x, 0, 3)); vals.append((sp.integrate((x + 1) * k_ * g_, (x, -3, 3)), sp.integrate((2 * x + 1)**2 * k_ * g_, (x, -3, 3))))
assert vals[0] == (8, 32) and vals[1] != (8, 32)
abl("'f(-x)=-f(x)'", f'필요(없으면 값이 함수마다 다름: 예 f가 x+1의 상수배이면 {vals[1]})')
a_ = sp.Symbol('a'); assert sp.integrate((x + 1) * a_ * x, (x, -3, 3)).free_symbols == {a_}
abl("'∫_0^3 xf(x)dx=4'", '필요(없으면 값이 정해지지 않음)')
assert solve_item(3, 5, [x + 1, (2 * x + 1)**2]) == [10, 40]
abl("값 4", '필요(5이면 10, 40)')

# ---- 오답 경로
W = S1['wrong']
assert 4 * 4 == 16 and 2 * 8 == 16
for w in [r'않고 \(4\)', r'보아 \(0\)', r'그대로 \(8\)', r'\(4\times4=16\)', r'\(2\times8=16\)']:
    assert w in W, w
assert A1 not in (4, 0) and A2 not in (8, 16)
print('오답 OK: (1) 4, 0 · (2) 8, 16')

# ---- 형식·배점
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2
for i_ in (0, 1):
    pts = [int(v_) for v_ in re.findall(r'\[(\d)점\]', S1['rubric'][i_])]; assert sum(pts) == 5, pts
assert S1['db_ref'] == '자체 (가장 가까운 I29)' and S1['key'] == 'I29' and S1['bunseok'] is False and S1['level'] == '중'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '실근', '접선', '만나', '교점', '넓이', '개수', '수직선', '부등식', '절댓값', '|', 'begin{cases}', '<br', '<img', '그림']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for mm in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in mm and '>' not in mm, mm
assert '<div' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|우함수|기함수", l_) for l_ in head), head

# ---- 인쇄 N제·다른 회차 대조
KEYS = ['(2x+1)^2f(x)', r'\int_0^3 xf(x)\,dx=4', r'\int_0^3xf(x)\,dx=4']
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert not any(k_ in t_ for k_ in KEYS), fn
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '33회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert not any(k_ in open(os.path.join(pd, fn)).read() for k_ in KEYS), (r_, fn)
print('인쇄 N제·다른 회차 대조 OK: 같은 조건·같은 곱하는 식 없음')

# ---- 회차 안 다른 parts와 대조(본문 글자)
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ' '.join(str(c_[1]) for c_ in (it.get('cond') or [])) + str(it.get('after') or '') + ''.join(str(q_[0]) for q_ in (it.get('subs') or []))
            if 'f(-x)=-f(x)' in b_: print(f'주의: {fn} {k_} 본문에 f(-x)=-f(x)')
            if k_ == 'S2':
                s2 = {sp.Integer(mm) for a_ in it['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
                assert not (s2 & {A1, A2}), s2
print('ALL OK')
