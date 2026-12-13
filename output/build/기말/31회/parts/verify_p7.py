# -*- coding: utf-8 -*-
# 31회 서답형1 검증 · author='claude'
# 두 답 · 유일성(정의대로 전수) · 원문 D29 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · 회차 안 소재 대조
# 실행: 31회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re
x = sp.Symbol('x', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"f(x)=x^3-12x+3\)과 실수 \(a\)" in bd and '양의' not in bd and r"y=|f(x)-f(a)|" in bd and r"\(x=a\)에서만 미분가능하지 않다" in bd
assert '극댓값과 극솟값' in subs[0] and r"\(f(a)\)의 값이 함수 \(f(x)\)의 극댓값과 같을 때" in subs[1] and r"\(a\)의 값" in subs[1]

def kinks(fx, av):
    """y=|fx - fx(a)| 가 미분가능하지 않은 x: 홀수 중복도이면서 그 점에서 도함수가 0이 아닌 실근(단순근)"""
    h = sp.expand(fx - fx.subs(x, av))
    return sorted(r_ for r_, m_ in sp.roots(sp.Poly(h, x)).items() if r_.is_real and m_ == 1)
def ok(fx, av): return kinks(fx, av) == [av]
# 삼중근은 미분가능(|(x-c)^3|), 중근은 미분가능 — 삼차에서 실근 중복도는 1, 2, 3뿐이므로 '중복도 1'이 정확한 판정
def extremes(fx):
    fp = sp.diff(fx, x); out = {}
    for r_ in sorted(sp.solve(fp, x)):
        l_, r2 = fp.subs(x, r_ - R(1, 1000)), fp.subs(x, r_ + R(1, 1000))
        if l_ > 0 > r2: out['max'] = (r_, fx.subs(x, r_))
        if l_ < 0 < r2: out['min'] = (r_, fx.subs(x, r_))
    return out

f = x**3 - 12 * x + 3
# ---- (1)
e = extremes(f); assert e == {'max': (-2, 19), 'min': (2, -13)}, e
assert r'극댓값 \(19\)' in S1['ans'][0] and r'극솟값 \(-13\)' in S1['ans'][0]
print('S1 (1) OK: 극댓값 f(-2)=19, 극솟값 f(2)=-13')

# ---- (2) f(a)=극댓값 인 실수 a 전수 → 조건(x=a에서만 미분가능하지 않음)에 맞는 것
grid = [R(i, 16) for i in range(1, 161)]
cand = sorted(sp.solve(sp.Eq(f, 19), x)); assert cand == [-2, 4], cand
assert sp.factor(f - 19) == (x - 4) * (x + 2)**2
assert kinks(f, sp.Integer(-2)) == [4] and kinks(f, sp.Integer(4)) == [4]
good = [c_ for c_ in cand if ok(f, c_)]; assert good == [4], good
# 정의대로: h=(x+2)^2|x-4| 의 좌우 미분계수
h = (x + 2)**2 * sp.Abs(x - 4)
dl = lambda c_, sg: sp.limit((h.subs(x, c_ + x) - h.subs(x, c_)) / x, x, 0, sg)
assert dl(-2, '+') == dl(-2, '-') == 0 and dl(4, '+') == 36 and dl(4, '-') == -36
A2 = good[0]; assert A2 == 4
assert r'\(4\)' in S1['ans'][1]
print('S1 (2) OK: f(a)=19 ⇔ a=-2, 4, 조건에 맞는 것은 a=4 뿐(좌우 미분계수 확인)')

# ---- 원문 D29 직접 풀이: 11
bo, cho, anso, _ = F.I['D29']
assert anso == '11' and 'x^3-3x^2+8' in bo
fo = x**3 - 3 * x**2 + 8
go = [av for av in grid if ok(fo, av)]; assert go == [av for av in grid if av >= 3]
assert 3 + fo.subs(x, 3) == 11
print('D29 원문 OK: m=3, m+f(m)=11')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {3, 12}, BODY
ANS = {19, -13, 4}; assert not (ANS & BODY) and len(ANS) == 3
assert S1['ans'][0] != S1['ans'][1]            # A9

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert cand == [-2, 4]
abl("'x=a에서만 미분가능하지 않다'", '필요(빼면 a=-2, 4 두 값)')
assert [c_ for c_ in cand if c_ > 0] == [4]
abl("'양의 실수'(원문 단서)", "뺌(두면 -2가 계산 없이 지워져 'x=a에서만' 조건이 군더더기가 됨)")
abl("'극댓값과 같을 때'", '필요(빼면 a>=4 또는 a<=-4 인 모든 a)')
lo = sorted(sp.solve(sp.Eq(f, -13), x)); assert lo == [-4, 2] and [c_ for c_ in lo if ok(f, c_)] == [-4]
abl("'극댓값'을 '극솟값'으로", '답이 -4로 바뀜(오답 경로)')
f0 = x**3 - 12 * x; assert extremes(f0)['max'][1] == 16
abl('상수항 3', '필요(빼면 (1) 16, -16)')

# ---- 오답 경로
W = S1['wrong']
assert -8 - 24 + 3 == -29
for w in [r'=-29\)', r'써서 \(-2\)', r'풀어 \(-4\)', r'극댓값 \(-13\)']:
    assert w in W, w
assert not ({-29, -2, -4} & ANS)
print('오답 OK')

# ---- 형식·배점
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2
for i_ in (0, 1):
    pts = [int(v_) for v_ in re.findall(r'\[(\d)점\]', S1['rubric'][i_])]; assert sum(pts) == 5, pts
assert S1['db_ref'] == '자체 (가장 가까운 D29)' and S1['key'] == 'D29' and S1['bunseok'] is False and S1['level'] == '중'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '실근', '접선', '접할', '만나', '교점', '넓이', '개수', '적분', r'\int', '수직선', '부등식', 'begin{cases}', '<img']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for mm in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in mm and '>' not in mm, mm
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|극댓값|최솟값", l_) for l_ in head), head
# 인쇄 N제에 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'): assert 'x^3-12x+3' not in open(os.path.join('/home/user/Finale/output/N제', fn)).read(), fn

# ---- 회차 안 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'절댓값(|)': [], '미분가능': [], '극댓값': [], '극솟값': [], '실근': [], '넓이': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + str(it.get('after') or '')
            assert 'x^3-12x' not in b_ and '|f(x)-f(a)|' not in b_, (fn, k_)
            for w_ in cnt:
                if (w_ == '절댓값(|)' and ('|' in b_ or '절댓값' in b_)) or w_ in b_: cnt[w_].append(str(k_))
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
