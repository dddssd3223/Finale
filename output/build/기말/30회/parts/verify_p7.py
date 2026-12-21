# -*- coding: utf-8 -*-
# 30회 서답형1 검증 · author='claude'
# 두 답 · 유일성 · 원문 D59 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · 회차 안 소재 대조
# 실행: 30회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re
x = sp.Symbol('x', real=True); a = sp.Symbol('a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"양수 \(a\)" in bd and r"f(x)=x^3+3ax^2-9a^2x\)" in bd and r"x=\alpha\)에서 극대" in bd and r"x=\beta\)에서 극소" in bd
assert r"기울기가 \(-32\)" in subs[1] and r"\(a\)로 나타내시오" in subs[0]

f = x**3 + 3 * a * x**2 - 9 * a**2 * x
fp = sp.diff(f, x)
assert sp.expand(fp - 3 * (x - a) * (x + 3 * a)) == 0

# ---- (1) 극대·극소 자리: 양수 a 전수(격자)로 정의대로 판정
def ext(av):
    g = fp.subs(a, av); rts = sorted(sp.solve(g, x)); out = {}
    for r_ in rts:
        l_, r2 = g.subs(x, r_ - R(1, 1000)), g.subs(x, r_ + R(1, 1000))
        if l_ > 0 > r2: out['max'] = r_
        if l_ < 0 < r2: out['min'] = r_
    return out
for av in [R(i, 4) for i in range(1, 41)]:
    e = ext(av); assert e == {'max': -3 * av, 'min': av}, (av, e)
print('S1 (1) OK: a>0 이면 극대 x=-3a, 극소 x=a (격자 전수)')
assert r'\alpha=-3a' in S1['ans'][0] and r'\beta=a' in S1['ans'][0]

# ---- (2) 기울기 -8a^2 = -32, a>0 → a=2 유일
fa, fb = sp.expand(f.subs(x, -3 * a)), sp.expand(f.subs(x, a))
assert fa == 27 * a**3 and fb == -5 * a**3
slope = sp.simplify((fb - fa) / (a - (-3 * a))); assert slope == -8 * a**2
ap = sp.Symbol('a', positive=True)
sol = sp.solve(sp.Eq(-8 * ap**2, -32), ap); assert sol == [2], sol
# 정의대로 전수: 격자 위 양수 a 가운데 기울기 -32 인 것
hit = []
for av in [R(i, 8) for i in range(1, 81)]:
    e = ext(av); fv = f.subs(a, av)
    s_ = (fv.subs(x, e['min']) - fv.subs(x, e['max'])) / (e['min'] - e['max'])
    if s_ == -32: hit.append(av)
assert hit == [2], hit
assert r'\(2\)' in S1['ans'][1]
print('S1 (2) OK: 기울기 -8a^2, a=2 유일(양수 격자 전수)')

# ---- 원문 D59 직접 풀이: 14 (④)
bo, cho, anso, _ = F.I['D59']
assert anso == '④' and cho[3] == '14' and 'y=5' in bo
fo = x**3 + 3 * a * x**2 - 9 * a**2 * x + 4
cands = []
for xr in (-3 * ap, ap):
    for s_ in sp.solve(sp.Eq(fo.subs({a: ap, x: xr}), 5), ap): cands.append(s_)
assert cands == [R(1, 3)], cands
assert fo.subs({a: R(1, 3), x: 2}) == 14
print('D59 원문 OK: a=1/3, f(2)=14 (④)')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
print('본문 수:', sorted(BODY))
assert BODY == {2, 3, 9, 32}, BODY     # 2는 지수 x^2·a^2의 2뿐(값으로 주어진 수는 3, 9, 32)
assert not re.search(r'(?<![\^\d])2(?!\d)', re.sub(r'\^2', '', txt)), '지수 밖의 2'
# A9: (2)의 답 ≠ (1)의 답
assert S1['ans'][0] != S1['ans'][1]

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
e_neg = ext(-1); assert e_neg == {'max': -1, 'min': 3}          # a<0 이면 극대 x=a, 극소 x=-3a
assert sorted(sp.solve(sp.Eq(-8 * a**2, -32), a)) == [-2, 2]
abl("'양수 a'", '필요(빼면 a<0에서 극대 x=a, 극소 x=-3a로 뒤바뀌고 (2)가 a=2, -2 두 값)')
assert len({(-8 * av**2) for av in (1, 2, 3)}) == 3
abl('기울기 -32', '필요(빼면 a 미정)')
f2 = x**3 + 3 * a * x**2 - 9 * a**2 * x + 4
assert sp.simplify((f2.subs(x, a) - f2.subs(x, -3 * a)) / (4 * a)) == -8 * a**2
abl('상수항(원문의 4)', '군더더기라 본문에서 뺌(넣어도 기울기 그대로)')
abl('(1)의 극대·극소 구분', '(2)의 기울기는 두 점을 바꿔도 같음 — 채점 기준에서 따로 채점(약점으로 보고)')

# ---- 오답 경로
W = S1['wrong']
assert sp.solve(sp.Eq(-16 * ap**2, -32), ap) == [sp.sqrt(2)]
assert sp.solve(sp.Eq(16 * ap**2, -32), ap) == []
assert sp.simplify((-5 * a**3 - (-27 * a**3)) / (4 * a)) == R(11, 2) * a**2
for w in [r'\(\alpha=a\), \(\beta=-3a\)', r'\(\sqrt2\)', r'\(a=\pm2\)', r'\dfrac{22a^3}{4a}']:
    assert w in W, w
print('오답 OK')

# ---- 형식·배점
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2
for i_ in (0, 1):
    pts = [int(v_) for v_ in re.findall(r'\[(\d)점\]', S1['rubric'][i_])]; assert sum(pts) == 5, pts
assert S1['db_ref'] == '자체 (가장 가까운 D59)' and S1['key'] == 'D59' and S1['bunseok'] is False and S1['level'] == '중'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '|', '절댓값', '실근', '접선', '접할', '만나', '넓이', '개수', '적분', r'\int', '수직선', 'begin{cases}', '<img']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|기울기|극대", l_) for l_ in head), head

# ---- 회차 안 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'기울기': [], '극대': [], '극소': [], '접': [], '구간별': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + str(it.get('after') or '')
            assert '3ax^2-9a^2x' not in b_, (fn, k_)
            for w_ in cnt:
                if w_ in b_ or (w_ == '구간별' and 'begin{cases}' in b_): cnt[w_].append(str(k_))
            assert not ('기울기' in b_ and '극대' in b_ and '극소' in b_ and '지나는 직선' in b_), (fn, k_)   # 같은 장치
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
