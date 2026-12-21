# -*- coding: utf-8 -*-
# 32회 서답형1 검증 · author='claude'
# 두 답 · 유일성(가운데 곡선을 바꿔도 답이 같음) · 원문 D28 직접 풀이 · 조건 빼 보기 · 오답 경로 · 형식 · 그림 · 회차 안 소재 대조
# 실행: 32회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re
x = sp.Symbol('x', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; subs = [q_ for q_, _ in S1['subs']]; txt = bd + ''.join(subs)
assert r"\(x\le-2\)일 때 \(f'(x)=-x-2\)이고, \(x\ge3\)일 때 \(f'(x)=2x-8\)이다." in bd and "y=f'(x)\\)의 그래프가 그림과 같다" in bd
assert 'fig_S1.svg' in bd and os.path.exists(os.path.join(HERE, 'fig_S1.svg')) and os.path.exists(os.path.join(HERE, '..', 'figs', 'figS1.py'))
assert '극댓값을 갖는' in subs[0] and '극솟값을 갖는' in subs[0] and r"극솟값이 \(5\)일 때, \(f(7)\)" in subs[1]

def model(L, Rr, mid, a, c):
    """f' = L (x<=a), mid (a<x<c), Rr (x>=c). 연속인지 확인하고 돌려줌"""
    assert sp.simplify(L.subs(x, a) - mid.subs(x, a)) == 0 and sp.simplify(Rr.subs(x, c) - mid.subs(x, c)) == 0
    return [(L, -sp.oo, a), (mid, a, c), (Rr, c, sp.oo)]
def sign_at(pcs, v):
    for e_, lo, hi in pcs:
        if lo <= v <= hi: return sp.sign(e_.subs(x, v))
def zeros(pcs):
    zs = set()
    for e_, lo, hi in pcs:
        for r_ in sp.solve(e_, x):
            if r_.is_real and lo <= r_ <= hi: zs.add(r_)
    return sorted(zs)
def extrema(pcs):
    out = {'max': [], 'min': [], 'none': []}
    zs = zeros(pcs)
    for i_, z in enumerate(zs):
        l_ = (zs[i_ - 1] + z) / 2 if i_ else z - 1
        r_ = (z + zs[i_ + 1]) / 2 if i_ + 1 < len(zs) else z + 1
        sl, sr = sign_at(pcs, l_), sign_at(pcs, r_)
        out['max' if (sl, sr) == (1, -1) else 'min' if (sl, sr) == (-1, 1) else 'none'].append(z)
    return out

L, Rr = -x - 2, 2 * x - 8
# 그림의 가운데 곡선(figs/figS1.py와 같은 식) + 모양이 같은 다른 곡선 둘: 답이 곡선의 세부에 기대지 않음을 확인
mids = [(x + 2) * (x - 1) * (7 * x - 31) / 50,
        sp.interpolate([(-2, 0), (1, 0), (3, -2)], x),            # 포물선
        (x + 2) * (x - 1) * (x - 5) / 10 * R(1, 1) + (x + 2) * (x - 1) * (x - 3) * 0]
src = open(os.path.join(HERE, '..', 'figs', 'figS1.py')).read()
assert '(x + 2) * (x - 1) * (7 * x - 31) / 50' in src and "'4'" not in src      # 그림에 눈금 4 없음
for mid in mids:
    pcs = model(L, Rr, mid, -2, 3)
    # 가운데 구간 모양: (-2,1) 양, (1,3] 음
    for v in [R(i, 8) for i in range(-15, 8)]: assert mid.subs(x, v) > 0, (mid, v)
    for v in [R(i, 8) for i in range(9, 25)]: assert mid.subs(x, v) < 0, (mid, v)
    e = extrema(pcs); assert e == {'max': [1], 'min': [4], 'none': [-2]}, e
print('S1 (1) OK: f\'=0 인 x는 -2, 1, 4 — 극대 x=1, 극소 x=4, x=-2는 극값 아님(가운데 곡선 셋 모두 같은 결과)')
assert r'\(1\)' in S1['ans'][0] and r'\(4\)' in S1['ans'][0]

# ---- (2) f(4)=5, x>=3 에서 f'=2x-8
A2 = 5 + sp.integrate(Rr, (x, 4, 7)); assert A2 == 14
C = sp.Symbol('C'); fx = x**2 - 8 * x + C; c0 = sp.solve(fx.subs(x, 4) - 5, C)[0]; assert c0 == 21 and fx.subs({x: 7, C: c0}) == 14
assert 4 >= 3 and 7 >= 3            # 두 점 모두 식이 주어진 구간
assert r'\(14\)' in S1['ans'][1]
print('S1 (2) OK: f(7)=5+∫_4^7(2x-8)dx=14 (부정적분 x^2-8x+21 로도 14)')

# ---- 원문 D28 직접 풀이: ⑤ (ㄱ, ㄴ, ㄷ)
bo, cho, anso, _ = F.I['D28']
assert anso == '⑤' and cho[4] == 'T:ㄱ, ㄴ, ㄷ' and "f'(x)=-x-1" in bo and "f'(x)=x-3" in bo
mo = sp.interpolate([(-1, 0), (1, 0), (2, -1)], x)
po = model(-x - 1, x - 3, mo, -1, 2); eo = extrema(po)
assert eo == {'max': [1], 'min': [3], 'none': [-1]}        # ㄴ 참
# ㄱ: f'이 모든 실수에서 정의됨 → 참. ㄷ: 극솟값 f(3)>0 이면 x>=1 에서 f>0, x<1 에서 증가하고 x→-∞ 에서 f→-∞ → 한 점
assert sp.limit(sp.integrate(-x - 1, x), x, -sp.oo) == -sp.oo
print('D28 원문 OK: ㄱ 참, ㄴ 참(x=1 극대), ㄷ 참 → ⑤')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {2, 3, 5, 7, 8}, BODY
assert not ({4, 14} & BODY) and len({1, 4, 14}) == 3
assert S1['ans'][0] != S1['ans'][1] and A2 not in (1, 4)            # A9

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
alt = [extrema(model(L, r2, sp.interpolate([(-2, 0), (1, 0), (3, r2.subs(x, 3))], x), -2, 3))['min'] for r2 in (x - 5, 2 * x - 8, 2 * x - 10)]
assert alt == [[5], [4], [5]]
assert 5 + sp.integrate(x - 5, (x, 5, 7)) == 7 != 14
abl("오른쪽 식 'x>=3일 때 f'(x)=2x-8'", '필요(그림에 근의 눈금이 없어 극솟값을 갖는 x와 f(7)이 정해지지 않음, 다른 식이면 5, 7 등)')
L2 = (x + 2) * (x + 5) / 3      # x<=-2 에서 그림 밖(x<-5)에서 부호가 달라지는 식
e2 = extrema([(L2, -sp.oo, -2), (mids[0], -2, 3), (Rr, 3, sp.oo)]); assert e2['max'] == [-5, 1] or -5 in e2['max'] + e2['min']
abl("왼쪽 식 'x<=-2일 때 f'(x)=-x-2'", '필요(그림 밖 x<-2 전체의 부호 근거, 다른 식이면 극값이 더 생김)')
abl("'극솟값이 5'", '필요(빼면 f(7)=f(4)+9 에서 미정)')
assert 5 + sp.integrate(Rr, (x, 4, 6)) == 9
abl("'f(7)'의 7", '필요(6이면 9)')
abl('그림', '필요(가운데 구간 -2<x<3 의 부호가 정해지지 않음)')

# ---- 오답 경로
W = S1['wrong']
assert 5 + sp.integrate(Rr, (x, 3, 7)) == 13 and sp.integrate(Rr, (x, 4, 7)) == 9 and 5 + Rr.subs(x, 7) == 11 and 49 - 56 == -7
for w in [r'=13\)', r'않고 \(9\)', r'=11\)', r'=-7\)', r'\(x=-2\)를 극솟값', r'\(x=3\)을 극솟값', r'극대 \(4\), 극소 \(1\)']:
    assert w in W, w
assert not ({13, 9, 11, -7} & {1, 4, 14})
print('오답 OK: (2) 13, 9, 11, -7')

# ---- 형식·배점
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2
for i_ in (0, 1):
    pts = [int(v_) for v_ in re.findall(r'\[(\d)점\]', S1['rubric'][i_])]; assert sum(pts) == 5, pts
assert S1['db_ref'] == '자체 (가장 가까운 D28)' and S1['key'] == 'D28' and S1['bunseok'] is False and S1['level'] == '중'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '실근', '접선', '접할', '만나', '교점', '넓이', '개수', '적분', r'\int', '수직선', '부등식', '절댓값', '|', '미분가능', 'begin{cases}', '<br']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for mm in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in mm and '>' not in mm, mm
assert bd.count('<div') == 1 and '<div class="fig"><img src="fig_S1.svg" style="width:140pt"></div>' in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|극대|극소|극솟값", l_) for l_ in head), head
# 인쇄 N제·다른 회차에 같은 단서 없음
KEYS = ["f'(x)=2x-8", "f'(x)=-x-2"]
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert not any(k_ in t_ for k_ in KEYS), fn
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '32회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if re.fullmatch(r'p\d+b?\.py', fn):
            assert not any(k_ in open(os.path.join(pd, fn)).read() for k_ in KEYS), (r_, fn)

# ---- 회차 안 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'극대·극소·극값': [], '그림': [], "도함수 그래프(y=f'(x))": [], '넓이': [], '실근': [], '수직선': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + ''.join(str(v_) for _, v_ in (it.get('bogi') or [])) + str(it.get('after') or '')
            assert not any(k2 in b_ for k2 in KEYS), (fn, k_)
            if it.get('key') == 'D28': print(f'참고: {fn} {k_}번도 D28')
            if re.search('극대|극소|극값|극댓값|극솟값', b_): cnt['극대·극소·극값'].append(str(k_))
            if '<img' in b_: cnt['그림'].append(str(k_))
            if "y=f'(x)" in b_: cnt["도함수 그래프(y=f'(x))"].append(str(k_))
            for w_ in ('넓이', '실근', '수직선'):
                if w_ in b_: cnt[w_].append(str(k_))
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
