# -*- coding: utf-8 -*-
# 36회 서답형2 검증 · author='claude'
# 세 답 · 후보 전수(정확 계산)와 조건별 후보표 · 원문 D40 직접 풀이 · 원문 형태 · 조건 빼 보기 · 오답·오개념 경로 · 형식 · N제·다른 회차 대조
# 실행: 36회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re, glob
x, a, b, c0 = sp.symbols('x a b c0', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; cd = dict(S2['cond']); subs = [q_ for q_, _ in S2['subs']]
txt = bd + ''.join(cd.values()) + S2['after'] + ''.join(subs)
assert bd == r"최고차항의 계수가 \(1\)인 삼차함수 \(f(x)\)가 다음 조건을 만족시킨다."
assert cd['가'] == r"곡선 \(y=f(x)\)와 직선 \(y=-21x\)가 만나는 점의 개수는 \(2\)이다."
assert cd['나'] == r"함수 \(f(x)\)는 \(x=2\)에서 극대이고, \(f(0)=0\)이다."
assert r"\(f(4)\)의 값" in subs[0] and r"\(x\)좌표가 \(0\)이 아닌 점의 \(x\)좌표" in subs[1] and "극솟값" in subs[2]
assert [p for _, p in S2['subs']] == ['3점, 답만 적으시오.', '4점, 답만 적으시오.', '3점, 답만 적으시오.']

def nroots(p):
    return len(set(sp.real_roots(sp.Poly(p, x))))
def kind(f, p):
    """x=p에서 극대/극소/없음 (도함수 부호 변화로 판정)"""
    d = sp.diff(f, x)
    if d.subs(x, p) != 0: return '없음'
    rs = sorted(set(sp.real_roots(sp.Poly(d, x)))) ; i = rs.index(sp.nsimplify(p))
    lo = (rs[i - 1] + p) / 2 if i > 0 else p - 1
    hi = (rs[i + 1] + p) / 2 if i < len(rs) - 1 else p + 1
    sl, sr = sp.sign(d.subs(x, lo)), sp.sign(d.subs(x, hi))
    return '극대' if (sl, sr) == (1, -1) else '극소' if (sl, sr) == (-1, 1) else '없음'
def candidates(m, p, lead=1):
    """lead·x^3+ax^2+bx (f(0)=0), f'(p)=0, 직선 y=mx와 만나는 점 2개인 f 전부(극대·극소 판정 전)"""
    f = lead * x**3 + a * x**2 + b * x
    bs = sp.solve(sp.diff(f, x).subs(x, p), b)[0]
    g = sp.expand((f - m * x).subs(b, bs))
    out = []
    for av in sorted(set(sp.solve(sp.discriminant(g, x), a))):   # 서로 다른 실근 2개 ⇒ 판별식 0
        if not av.is_real: continue
        fv = sp.expand(f.subs(b, bs).subs(a, av))
        if nroots(fv - m * x) == 2: out.append((av, bs.subs(a, av), fv))
    return out
def others(f, m):
    return sorted(r_ for r_ in set(sp.real_roots(sp.Poly(f - m * x, x))) if r_ != 0)

M_, P_ = -21, 2
cand = candidates(M_, P_)
tab = [(av, bv, kind(fv, P_)) for av, bv, fv in cand]
print('조건별 후보표 (가)+f(0)=0+f\'(2)=0:', tab)
assert tab == [(-18, 60, '극대'), (2, -20, '극소'), (R(9, 4), -21, '극소')], tab
# 판별식이 0이 아닌 a에서는 서로 다른 실근이 1개 또는 3개임을 표본으로 확인
fa = x**3 + a * x**2 + (-12 - 4 * a) * x + 21 * x
for n in range(-240, 121):
    av = R(n, 8)
    if av in (-18, 2, R(9, 4)): continue
    assert nroots(fa.subs(a, av)) in (1, 3), av
ok = [(av, bv, fv) for av, bv, fv in cand if kind(fv, P_) == '극대']
assert len(ok) == 1
f = ok[0][2]; assert f == x**3 - 18 * x**2 + 60 * x
assert sp.expand(f + 21 * x - x * (x - 9)**2) == 0 and sp.expand(sp.diff(f, x) - 3 * (x - 10) * (x - 2)) == 0
A1 = f.subs(x, 4); A2 = others(f, M_); assert len(A2) == 1; A2 = A2[0]
assert kind(f, 10) == '극소'; A3 = f.subs(x, 10)
assert (A1, A2, A3) == (16, 9, -200)
# (1)은 (나)만으로 정해짐: 4a+b=-12 이면 f(4)=16
assert sp.expand((x**3 + a * x**2 + (-12 - 4 * a) * x).subs(x, 4)) == 16
assert r'\(16\)' in S2['ans'][0] and r'\(9\)' in S2['ans'][1] and r'\(-200\)' in S2['ans'][2]
print('S2 OK: f=x^3-18x^2+60x 하나, f+21x=x(x-9)^2, (1) 16, (2) 9, (3) f(10)=-200')
# 빠른 풀이의 식
r = sp.Symbol('r'); assert sp.expand((R(9, 4) * (r + 2)**2 - 4 * (6 * r + 21)) * R(4, 3) - (r - 10) * (3 * r + 10)) == 0

# ---- 원문 D40 직접 풀이: 50
bo, cho, anso, _ = F.I['D40']
assert anso == '50' and cho is None and 'y=9x' in bo and 'x=3' in bo
co = candidates(9, 3); to = [(av, bv, kind(fv, 3)) for av, bv, fv in co]
assert to == [(-12, 45, '극대'), (-6, 9, '극소')], to
fo = co[0][2]; assert sp.expand(fo - 9 * x - x * (x - 6)**2) == 0 and kind(fo, 5) == '극소' and fo.subs(x, 5) == 50
print('D40 원문 OK: 후보 둘(판별식 갈래 하나, 0을 근으로 갖는 갈래 하나), f-9x=x(x-6)^2, 극솟값 50')
norm = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = norm(bd + '(가)' + cd['가'] + '(나)' + cd['나']).replace('y=-21x', 'y=9x').replace('x=2', 'x=3')
orig = norm(bo).replace(r'만족시킬때,함수\(f(x)\)의극솟값을구하시오.', '만족시킨다.')
assert mine == orig, (mine, orig)
assert subs[2] == r"함수 \(f(x)\)의 극솟값을 구하시오."
print('원문 형태 OK: 발문·(가)·(나) 꼴 그대로, 9x → -21x, x=3 → x=2, 묻는 값(극솟값)은 (3)에')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'-?\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수:', sorted(BODY))
assert BODY == {-21, 0, 1, 2, 4}, BODY
assert not ({A1, A2, A3} & (BODY | {21}))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
g2_ = 2 * x**3 + a * x**2 + b * x; b2 = sp.solve(sp.diff(g2_, x).subs(x, 2), b)[0]
v2 = sp.expand(g2_.subs(b, b2).subs(x, 4)); assert v2 == 32 != A1
abl("'최고차항의 계수가 1'", f'필요(계수 2이면 (1)이 {v2}로 달라짐)')
fam = [x**3 + av * x**2 + (-12 - 4 * av) * x for av in (-18, -12, -9)]
assert all(kind(g_, 2) == '극대' for g_ in fam) and len({g_.subs(x, 10) for g_ in fam}) == 3
abl('(가)', '필요(없으면 a가 남아 (2)·(3)이 정해지지 않음. (1)은 그대로 16)')
assert sorted(k_ for _, _, k_ in tab) == ['극대', '극소', '극소']
abl("(나)의 '극대'", '필요(극값으로 바꾸면 f가 셋, 극소로 바꾸면 둘)')
# f(0)=0 없이: f=x^3+ax^2+bx+c0, (2)의 x좌표가 c0에 따라 달라짐
g2 = sp.expand((x - 4) * (x - 5)**2 - 21 * x)
assert sp.Poly(g2, x).LC() == 1 and nroots(g2 + 21 * x) == 2 and kind(g2, 2) == '극대' and g2.subs(x, 0) != 0 and g2.subs(x, 4) != 16
abl("'f(0)=0'", f'필요(없으면 다른 f도 있음: 예 f(4)={g2.subs(x, 4)})')
c9 = [(av, kind(fv, P_)) for av, bv, fv in candidates(9, P_)]
assert not [1 for av, k_ in c9 if k_ == '극대' and av == -18]
abl("직선의 기울기 '-21'", f'필요(원문의 9로 두면 후보가 {c9}로 달라짐)')
assert len(set(sp.real_roots(sp.Poly(f + 21 * x, x)))) == 2
abl("(2)의 '0이 아닌'", '필요(없으면 만나는 점이 둘이라 값이 하나로 정해지지 않음)')

# ---- 오답·오개념 경로
W = S2['wrong']
f2 = cand[1][2]; f3 = cand[2][2]
assert f2 == x**3 + 2 * x**2 - 20 * x and f3 == x**3 + R(9, 4) * x**2 - 21 * x
assert 64 + 4 * 12 == 112 and r'\(112\)' in W
assert others(f2, M_) == [-1] and r'\(-1\)' in W
assert others(f3, M_) == [R(-9, 4)] and r'-\dfrac94' in W
assert r'\(18\)' in W and r'\(10\)' in W
assert f2.subs(x, 2) == -24 and r'f(2)=-24' in W
assert f.subs(x, 2) == 56 and r'f(2)=56' in W
assert f3.subs(x, 2) == -25 and r'f(2)=-25' in W
assert f.subs(x, 9) == -189 and r'f(9)=-189' in W
assert A2 not in (-1, R(-9, 4), 18, 10) and A3 not in (-24, 56, -25, -189)
print('오답 경로 OK: (1) 112 · (2) -1, -9/4, 18, 10 · (3) -24, 56, -25, -189')
print('오개념: 극대 판정 없이 고르면 (2) -1 또는 -9/4, (3) -24 또는 -25 → 정답과 다름')

# ---- 형식
for k_ in ('body', 'cond', 'after', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'cand', 'core', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k_ in S2, k_
assert S2['key'] == 'D40' and S2['bunseok'] is False and S2['cand'] == 'AS2'
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '접선', '교점', '주기', '수직선', '부등식', '오직', '합', '실근', '모든', '원점'):
    assert wd not in txt, wd
allt = ' '.join([S2['fast'], S2['wrong'], S2['note']] + S2['sol'] + S2['rubric'])
assert '중근' not in allt and '이러한' not in allt and '이와 같은' not in allt
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m_ in re.finditer(r'^## D40\b.*?(?=^## |\Z)', s, re.S | re.M): nz += m_.group(0)
assert nz and 'y=9x' in nz
assert '21x' not in nz and 'x=2' not in nz and '-200' not in nz and '18x^2' not in nz
print('N제 D40 절 대조 OK: -21x, x=2, x^3-18x^2+60x 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..')) + os.sep) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if 'y=-21x' in s or 'x^3-18x^2+60x' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7b.py' or bn.startswith('verify'): continue
    ns2 = {}
    try: exec(open(fn).read(), ns2)
    except Exception as e: print(f'겹침 대조 {bn}: 읽기 실패({type(e).__name__})'); continue
    for nm in ('ITEMS', 'SITEMS'):
        for n_, it in ns2.get(nm, {}).items():
            t_ = it.get('body', '') + ''.join(v_ for _, v_ in it.get('cond', [])) + it.get('after', '')
            flags = [w_ for w_ in ('만나는 점의 개수', '직선 \\(y=', '극대', '극소', '극솟값', '극댓값', '삼차함수', '판별식') if w_ in t_]
            print(f'겹침 대조 {bn} {n_}번({it.get("key")}): {flags if flags else "닿는 낱말 없음"}')
print('ALL OK')
