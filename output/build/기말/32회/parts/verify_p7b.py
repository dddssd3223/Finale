# -*- coding: utf-8 -*-
# 32회 서답형2 후보 AS2 검증 · author='claude'
# 세 답 · 유일성(두 갈래 전수 + 방정식을 수치로 직접 풀어 k 범위 확인) · 원문 M54 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식
# 실행: 32회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re
x, t = sp.symbols('x t', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + ''.join(subs)
assert r"f(x)=x^3-3x^2+5x-k\)의 역함수를 \(g(x)\)라 하자" in bd and r"4f'(x)+12x-15=(f'\circ g)(x)" in bd and r"닫힌구간 \([0,\,1]\)에서 실근을 갖기 위한" in bd
assert r"\(m\)의 값" in subs[0] and r"\(M\)의 값" in subs[1] and r"\(f(-2)=0\)일 때, \((f'\circ g)(0)\)" in subs[2]

def solve_item(h, lhs_extra, a, b, sgn=1):
    """f=h+sgn*k, 방정식 4f'(x)+lhs_extra = f'(g(x)), 닫힌구간 [a,b]. 갈래 전수와 갈래별 k 범위를 돌려줌"""
    fp = sp.diff(h, x)
    assert sp.solve(fp, x) == [] or all(not r_.is_real for r_ in sp.solve(fp, x))      # f' > 0 : 역함수 존재
    G = sp.Symbol('G', real=True)
    br = sp.solve(sp.Eq(sp.expand(4 * fp + lhs_extra), fp.subs(x, G)), G)                 # g(x)의 후보 전부
    out = []
    for gx in br:
        assert sp.Poly(gx, x).degree() == 1, gx
        kx = sp.expand(sgn * (x - h.subs(x, gx)))            # f(g(x))=x ⇔ sgn*k = x - h(g(x))
        crit = [r_ for r_ in sp.solve(sp.diff(kx, x), x) if r_.is_real and a < r_ < b]
        vals = [kx.subs(x, v) for v in [a, b] + crit]
        out.append((gx, min(vals), max(vals), crit))
    return out
def union_minmax(brs):
    brs = sorted(brs, key=lambda u: u[1]); lo, hi = brs[0][1], brs[0][2]
    for _, l_, h_, _ in brs[1:]:
        assert l_ <= hi, '범위가 떨어짐'; hi = max(hi, h_)
    return lo, hi

h = x**3 - 3 * x**2 + 5 * x                                   # f = h - k
assert sp.expand(4 * sp.diff(h, x) + 12 * x - 15 - sp.diff(h, x).subs(x, 2 * x)) == 0      # 좌변 = f'(2x) (원문과 같은 꼴)
brs = solve_item(h, 12 * x - 15, 0, 1, sgn=-1)
assert sorted([(str(b_[0]), b_[1], b_[2], b_[3]) for b_ in brs]) == sorted([('2*x', 0, 5, []), ('2 - 2*x', -1, 6, [])]), brs
m_, M_ = union_minmax(brs); assert (m_, M_) == (-1, 6)
print('S2 (1)(2) OK: g=2x → k∈[0,5], g=2-2x → k∈[-1,6], 합 [-1,6] — m=-1, M=6')

# 정의대로 수치 확인: k마다 g(x)를 수치로 구해 [0,1]에서 방정식의 근이 있는지
import numpy as np
hn = lambda u: u**3 - 3 * u**2 + 5 * u
fpn = lambda u: 3 * u**2 - 6 * u + 5
def ginv(y, k):
    lo, hi = -50.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if hn(mid) - k < y: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def has_root(k, a=0.0, b=1.0, n=4001):
    xs = np.linspace(a, b, n)
    v = np.array([4 * fpn(u) + 12 * u - 15 - fpn(ginv(u, k)) for u in xs])
    return bool((np.abs(v) < 1e-7).any() or (np.sign(v[:-1]) * np.sign(v[1:]) < 0).any())
for k_, exp in [(-3, False), (-1.3, False), (-1.02, False), (-0.98, True), (-0.5, True), (0.3, True), (2, True), (4.7, True), (5.5, True), (5.98, True), (6.02, False), (7, False), (10, False)]:
    assert has_root(k_) == exp, (k_, has_root(k_))
assert has_root(-1.0) and has_root(6.0)
print('S2 수치 확인 OK: 방정식을 직접 풀어도 근이 있는 k는 [-1, 6]')

# ---- (3)
k3 = h.subs(x, -2); assert k3 == -30                          # f(-2)=0 ⇔ k=h(-2)
ts = [r_ for r_ in sp.solve(h - k3, x) if r_.is_real]; assert ts == [-2]      # f 는 증가 → g(0)=-2 하나
A3 = sp.diff(h, x).subs(x, -2); assert A3 == 29
got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [m_, M_, A3] == [-1, 6, 29], got
print("S2 (3) OK: f(-2)=0 이면 g(0)=-2, f'(-2)=29")

# ---- 원문 M54 직접 풀이: 65
bo, cho, anso, _ = F.I['M54']
assert anso == '65' and 'x^3-3x^2+6x+k' in bo and '12x-18' in bo
bo_ = solve_item(x**3 - 3 * x**2 + 6 * x, 12 * x - 18, 0, 1)
assert sorted([(str(b_[0]), b_[1], b_[2]) for b_ in bo_]) == sorted([('2*x', -7, 0), ('2 - 2*x', -8, 1)]), bo_
mo, Mo = union_minmax(bo_); assert mo**2 + Mo**2 == 65
print('M54 원문 OK: [-7,0]∪[-8,1], m=-8, M=1, 65')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름 (A2: 정답 ≠ 본문 수. -1 과 본문의 1 은 다른 수)
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {0, 1, 2, 3, 4, 5, 12, 15}, BODY
assert len(set(got)) == 3 and not (set(got) & BODY) and not ({M_, A3} & {-v for v in BODY})
# +k 였다면 M=1 로 본문 수와 같아짐(상수항을 -k 로 둔 까닭)
bp = solve_item(h, 12 * x - 15, 0, 1, sgn=1); assert union_minmax(bp) == (-6, 1) and 1 in BODY
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
b12 = solve_item(h, 12 * x - 15, 1, 2, sgn=-1); e12 = (min(b_[1] for b_ in b12), max(b_[2] for b_ in b12)); assert e12 != (m_, M_)
abl('닫힌구간 [0, 1]', f'필요([1, 2]이면 최솟값·최댓값 {e12})')
G = sp.Symbol('G', real=True)
bad = sp.solve(sp.Eq(sp.expand(4 * sp.diff(h, x) + 12 * x - 14), sp.diff(h, x).subs(x, G)), G)
assert all(sp.Poly(b_, x).degree() != 1 if b_.is_polynomial(x) else True for b_ in bad) and not all(b_.is_polynomial(x) for b_ in bad)
abl('상수 -15', '필요(-14이면 g(x)가 일차식 두 갈래로 풀리지 않음)')
abl("'역함수'", '필요(없으면 g가 정해지지 않음)')
assert sp.diff(h, x).subs(x, [r_ for r_ in sp.solve(h - 3, x) if r_.is_real][0]) != 29
abl('(3)의 f(-2)=0', '필요(없으면 k가 정해지지 않아 g(0)이 달라짐: 예 k=3)')
one = [b_ for b_ in brs if str(b_[0]) == '2*x'][0]; assert (one[1], one[2]) == (0, 5) and one[1] != m_ and one[2] != M_
abl('둘째 갈래 g=2-2x', '필요(빼면 0, 5 — (1)(2) 모두 달라짐)')

# ---- 오답 경로 값
W = S2['wrong']
rv = [(sp.expand(h - e_)) for e_ in (2 * x, 2 - 2 * x)]              # 역함수 관계를 거꾸로: f(x)=2x, 2-2x → k=h(x)-(…)
rng = []
for kx in rv:
    assert not [r_ for r_ in sp.solve(sp.diff(kx, x), x) if r_.is_real and 0 < r_ < 1]
    rng.append(sorted([kx.subs(x, 0), kx.subs(x, 1)]))
assert rng == [[0, 1], [-2, 3]]
nox = [h.subs(x, g_).subs(x, v) for g_ in (2 * x, 2 - 2 * x) for v in (0, 1)]; assert (min(nox), max(nox)) == (0, 6)     # x 항 빠뜨림: (1) 0 틀림, (2) 6 맞음
assert sp.diff(h, x).subs(x, 0) == 5 and 12 - 12 + 5 == 5 and (h - k3).subs(x, 0) == 30 and sp.diff(h, x).subs(x, 30) == 2525
for w in [r'만 생각해 \(0\)', r'이 풀이로도 \(6\)', r'풀어 \(-2\)', r'만 생각해 \(5\)', r'\(3\)(한 갈래만이면 \(1\))', r"f'(0)=5", r'\(-2\)를 답함', r'\(12-12+5=5\)', r"f'(30)=2525"]:
    assert w in W, w
assert m_ not in (0, -2) and M_ not in (5, 3, 1) and A3 not in (5, -2, 2525)
# 틀린 풀이가 정답에 닿는 길 — 사실대로 기록
assert min(nox) != m_ and max(nox) == M_
box = [h.subs(x, w_) - v for v in (0, 1) for w_ in (0, 2)]; assert (min(box), max(box)) == (m_, M_)      # x, g 를 따로 움직임
endv = [sp.expand(h.subs(x, b_[0]) - x).subs(x, v) for b_ in brs for v in (0, 1)]; assert (min(endv), max(endv)) == (m_, M_)
print('오답 OK: (1) 0, -2 · (2) 5, 3, 1 · (3) 5, -2, 2525')
print('기록: x 항을 빠뜨리면 (2)는 6으로 맞고 (1)은 0 · x와 g를 따로 움직이는 풀이는 -1, 6 · 두 갈래를 안 뒤 끝만 대입해도 -1, 6(단조성 확인 생략)')

# ---- 우회로
ends = {h.subs(x, v) for v in (0, 1)} | {-h.subs(x, v) for v in (0, 1)} | {h.subs(x, v) - v for v in (0, 1)} | {v - h.subs(x, v) for v in (0, 1)}
assert M_ not in ends and A3 not in ends
print('우회로: 갈래를 모르고 구간 끝 0, 1을 f에 그대로 넣은 값', sorted(ends), '— M=6은 나오지 않음')

# ---- 형식·배점
assert len(S2['subs']) == 3 and len(S2['ans']) == 3 and len(S2['sol']) == 3 and not S2.get('cond')
assert [q_[1] for q_ in S2['subs']] == ['4점, 답만 적으시오.', '3점, 답만 적으시오.', '3점, 답만 적으시오.']
pts = [int(v_) for line_ in S2['rubric'] for v_ in re.findall(r'\[(\d)점\]', line_)]
assert pts == [4, 3, 3] and sum(pts) == 10, pts
assert S2['level'] == '중상' and S2['db_ref'] == 'M54 후보_순위 4' and S2['key'] == 'M54' and S2['bunseok'] is False and S2['cand'] == 'AS2'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '|', '절댓값', '접선', '넓이', '개수', '만나', '교점', '수직선', '부등식', r'\int', '적분', 'begin{cases}', '<img', '^2+M^2']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S2['rubric'] + S2['sol'] + [S2['fast'], S2['wrong'], S2['note'], S2['var']] + S2['ans'] + list(S2['core'].values())
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for mm in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in mm and '>' not in mm, mm
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|갈래|대칭", l_) for l_ in head), head
# 인쇄 N제·다른 회차에 같은 함수·방정식 없음
KEYS = ['x^3-3x^2+5x', '12x-15']
# 인쇄 N제 M54 절 대조: 같은 함수·같은 방정식·같은 (m, M)·같은 묻는 꼴이 없어야 함(숫자만 다른 재사용 방지)
def kset(c, extra_const, sgn):                               # x^3-3x^2+cx (+/-) k, 4f'+12x+extra_const, [0,1]
    return union_minmax(solve_item(x**3 - 3 * x**2 + c * x, 12 * x + extra_const, 0, 1, sgn=sgn))
h352 = x**3 - 3 * x**2 + 3 * x                                # 352번(a=3): f'=3(x-1)^2 (근이 있어 solve_item 의 f'>0 확인을 거치지 않고 끝값으로 직접)
assert sp.expand(4 * sp.diff(h352, x) + 12 * x - 9 - sp.diff(h352, x).subs(x, 2 * x)) == 0
v352 = [sp.expand(x - h352.subs(x, g_)).subs(x, v) for g_ in (2 * x, 2 - 2 * x) for v in (0, 1)]
assert kset(6, -18, 1) == (-8, 1) and (min(v352), max(v352)) == (-2, 1)          # N제 원문 계열·352번의 범위
assert (m_, M_) not in [(-8, 1), (-2, 1)] and (m_**2 + M_**2) not in (65, 5)
nje_m54 = ''
for fn in sorted(os.listdir('/home/user/Finale/output/N제')):
    if re.fullmatch(r'미적분1_기말_N제_0.*\.md', fn):
        sec = False
        for ln in open(os.path.join('/home/user/Finale/output/N제', fn)).read().splitlines():
            if ln.startswith('## '): sec = ln.startswith('## M54')
            elif sec: nje_m54 += ln + '\n'
assert len(nje_m54) > 500 and 'x^3-3x^2+6x+k' in nje_m54
for bad_k in ['+5x', '5x-k', '12x-15', '-k\\)의 역함수', 'f(-2)=0', r'\(m\)의 값을 구하시오', r'\(M\)의 값을 구하시오']:
    assert bad_k not in nje_m54, bad_k
print('인쇄 N제 M54 절 대조 OK: 함수(5x, -k)·방정식(12x-15)·범위([-1,6])·묻는 꼴(m, M 따로)이 모두 다름. 가장 가까운 것은 352번(a=3, 12x-9, 범위 [-2,1])')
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
            t2_ = open(os.path.join(pd, fn)).read(); assert "4f'(x)+12x-15" not in t2_ and 'x^3-3x^2+5x-k' not in t2_, (r_, fn)
# ---- 같은 회차 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'실근': [], '역함수': [], '합성(∘)': [], '부등식': [], '닫힌구간': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7b.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + ''.join(str(v_) for _, v_ in (it.get('bogi') or [])) + str(it.get('after') or '')
            assert not any(k2 in b_ for k2 in KEYS), (fn, k_)
            if it.get('key') == 'M54': print(f'참고: {fn} {k_}번도 M54')
            for w_, pat in [('실근', '실근'), ('역함수', '역함수'), ('합성(∘)', r'\\circ'), ('부등식', '부등식'), ('닫힌구간', '닫힌구간')]:
                if re.search(pat, b_): cnt[w_].append(str(k_))
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
