# -*- coding: utf-8 -*-
# 28회 서답형2 (M55 후보_순위 3, 답만 3단계) 검증 · author='claude'
# 정답 · 경우 전수(두 직선의 갈래 4가지) · 원문 M55 직접 풀이 · 오답 경로 · 우회로 · 조건 빼 보기 · 형식
import sympy as sp, os, sys, re
x, p, q, r, t, m = sp.symbols('x p q r t m', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]
txt = bd + ''.join(subs)
assert r"최고차항의 계수가 음수인 삼차함수 \(f(x)\)" in bd
assert r"방정식 \(f(x)-8x=0\)의 서로 다른 실근의 개수와 방정식 \(f(x)+x=0\)의 서로 다른 실근의 개수가 모두 \(2\)" in bd
assert r"\(f(0)=0\), \(f'(2)=11\)" in bd
assert r"\(f(2)\)" in subs[0] and r"\(f(x)=mx\)" in subs[1] and '정수 \\(m\\)의 최댓값' in subs[1] and r"\(f(x)=f'(t)x\)" in subs[2] and '최댓값' in subs[2]


def nroots(poly):
    """서로 다른 실근의 개수(정확)"""
    P = sp.Poly(sp.expand(poly), x)
    if all(cf.is_rational for cf in P.all_coeffs()):
        return len(set(sp.real_roots(P)))
    Q = sp.Poly(sp.simplify(sp.quo(P, sp.gcd(P, P.diff(x)))), x)      # 무리수 계수: 제곱 인수 제거 후 수치
    return sum(1 for z in Q.nroots(n=40) if abs(sp.im(z)) < 1e-25)


def solve_family(k1, k2, cond3, sign=None):
    """f=x(px^2+qx+r), f-k1x, f-k2x 실근 각 2개, cond3. 갈래 4가지 전수. sign: 'neg'/'pos'/None"""
    f = x * (p * x**2 + q * x + r)
    out = []
    for c1 in 'od':
        for c2 in 'od':
            eqs = [(r - k) if c == 'o' else (q**2 - 4 * p * (r - k)) for k, c in ((k1, c1), (k2, c2))] + [cond3(f)]
            for s in sp.solve(eqs, [p, q, r], dict=True):
                if len(s) < 3: continue
                pv, qv, rv = s[p], s[q], s[r]
                if not all(v.is_real for v in (pv, qv, rv)) or pv == 0: continue
                if sign == 'neg' and not pv < 0: continue
                if sign == 'pos' and not pv > 0: continue
                fv = f.subs({p: pv, q: qv, r: rv})
                if nroots(fv - k1 * x) == 2 and nroots(fv - k2 * x) == 2:
                    out.append(sp.expand(fv))
    return list({sp.srepr(v): v for v in out}.values())


c3 = lambda f: sp.diff(f, x).subs(x, 2) - 11
sols = solve_family(8, -1, c3, 'neg')
assert len(sols) == 1, sols
f = sols[0]
assert f == -x**3 + 6 * x**2 - x
assert sp.factor(f - 8 * x) == -x * (x - 3)**2 and sp.factor(f + x) == -x**2 * (x - 6)
A1 = f.subs(x, 2); assert A1 == 14
print('S2 (1) OK: 갈래 4가지 전수에서 음수 f 하나, f=-x^3+6x^2-x, f(2)=14')

# (2) f(x)=mx 실근 3개인 정수 m: m<8, m!=-1  (넓은 범위 전수)
M3 = [mv for mv in range(-60, 61) if nroots(f - mv * x) == 3]
assert M3 == [mv for mv in range(-60, 8) if mv != -1], M3
A2 = max(M3); assert A2 == 7
# 실근 2개인 실수 m은 8, -1뿐 (판별식으로 정확히)
disc = sp.discriminant(sp.expand((f - m * x) / x), x)
assert sp.solve(disc, m) == [8] and nroots(f - 8 * x) == 2 and nroots(f + x) == 2
print('S2 (2) OK: 실근 3개 ⇔ m<8, m≠-1, 정수 최댓값 7')

# (3) f'(t) in {8, -1}
fp = sp.diff(f, x)
T = sorted(set(sp.solve(fp.subs(x, t) - 8, t) + sp.solve(fp.subs(x, t) + 1, t)))
assert T == [0, 1, 3, 4]
for tv in T: assert nroots(f - fp.subs(x, tv) * x) == 2
for tv in [R(i, 8) for i in range(-80, 120)]:   # 격자 전수: 2개인 t는 T뿐
    assert (nroots(f - fp.subs(x, tv) * x) == 2) == (tv in T), tv
A3 = max(T); assert A3 == 4
print('S2 (3) OK: t=0,1,3,4 → 최댓값 4 (격자 전수)')

got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [14, 7, 4], got

# ---- 원문 M55 직접 풀이: 51
bo = F.I['M55'][0]; assert F.I['M55'][2] == '51' and 'f(x)-x=0' in bo and 'f(x)+x=0' in bo
so = solve_family(1, -1, lambda f_: sp.diff(f_, x).subs(x, 1) - 1, 'pos')
assert len(so) == 1 and so[0].subs(x, 3) == 51
print('M55 원문 OK: f(3)=51')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
assert BODY == {8, 2, 0, 11, 3}, BODY       # 3은 (2)의 '3개'
assert len(set(got)) == 3 and not ({abs(v) for v in got} & BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 오답 경로 값
W = S2['wrong']
pos = solve_family(8, -1, c3, 'pos')                       # 원문 습관(양수 쪽) → 무리수 두 함수
assert len(pos) == 2 and all(sp.Poly(v, x).LC().is_irrational for v in pos)
assert sp.discriminant(sp.expand((3 - 3 * p)**2 + 32 * p), p) < 0
assert nroots(f - 8 * x) == 2                              # m=8은 실근 2개 → 오답 8
w3a = max(sp.solve(fp.subs(x, t) - 8, t)); assert w3a == 3
w3b = sorted(sp.solve(sp.Eq(f.subs(x, t), t * fp.subs(x, t)), t)); assert w3b == [0, 3]
for wv in (r'\(8\)', r'큰 근 \(3\)', r'\(t=0,\ 3\)', r'\dfrac94\pm\sqrt5'): assert wv in W, wv
assert A2 != 8 and A3 != 3
print('실수 경로 값: (2) 8, (3) 3 — 정답과 다름; 양수 습관은 무리수 계수로 막힘')

# ---- 우회로 (답만 3단계)
# ① 원문 답 51·원문 대칭 f'(1)=f'(0) 습관: 이 함수에서 f'(1)=8 != f'(0)
assert fp.subs(x, 1) != fp.subs(x, 0) and A1 != 51
# ② (1) f(3)=8*3 을 짐작하려면 접점 3을 알아야 함 — 본문에 3·접점 없음
# ③ (3) f'(t)=f'(0)만 보면 t=4(정답)이지만 f'(t)=8의 근 3·1과 비교해야 최댓값 확정 — 두 갈래 모두 확인
assert max(sp.solve(fp.subs(x, t) + 1, t)) == 4 and max(sp.solve(fp.subs(x, t) - 8, t)) == 3
# ④ (2) m=-1 제외는 최댓값에 영향 없음 — 경계 8 포함 여부가 판단
# ⑤ f(3)은 r=-1과 f'(2)=11만으로 24가 되어 (가)가 일하지 않음 → (1)은 f(2)로 물음
pp_ = sp.Symbol('pp_', real=True)
assert sp.expand((27 * pp_ + 9 * (3 - 3 * pp_) - 3)) == 24 and sp.expand(8 * pp_ + 4 * (3 - 3 * pp_) - 2).has(pp_)
print('우회로 확인')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
allf = solve_family(8, -1, c3, None)
assert len(allf) == 3
abl("'최고차항의 계수가 음수'", f'필요(빼면 함수 {len(allf)}개, f(2) 값 {len({v.subs(x, 2) for v in allf})}가지)')
# f(0)=0 빼기: f(x)=f0(x)+c 꼴로 c를 바꿔도 다른 조건을 만족시키는 예가 생기는지 — f=-x^3+6x^2-x+c는 개수 조건이 깨지므로 일반 꼴로 확인
# f(0)=0 없이: f-8x=P(x-s1)^2(x-u1), f+x=P(x-s2)^2(x-u2), f'(2)=11 을 P=-2에서 수치로 푼 예
P_, s1_, u1_, s2_, u2_ = sp.symbols('P_ s1_ u1_ s2_ u2_')
Fx = -2 * (x - s1_)**2 * (x - u1_) + 8 * x; Gx = -2 * (x - s2_)**2 * (x - u2_) - x
eqs_ = [sp.expand(Fx - Gx).coeff(x, k) for k in range(3)] + [sp.diff(Fx, x).subs(x, 2) - 11]
sv = sp.nsolve(eqs_, [s1_, u1_, s2_, u2_], [2.42, 0.02, 0.16, 4.55], tol=1e-30, prec=40)
ex = sp.expand(Fx.subs({s1_: sv[0], u1_: sv[1]}))
assert abs(sv[0] - sv[1]) > 1 and abs(sv[2] - sv[3]) > 1                       # 접점과 다른 교점이 따로 → 실근 각 2개
assert all(abs(cf) < 1e-25 for cf in sp.Poly(sp.expand(ex - Gx.subs({s2_: sv[2], u2_: sv[3]})), x).all_coeffs())
assert abs(sp.diff(ex, x).subs(x, 2) - 11) < 1e-25 and abs(ex.subs(x, 0)) > 0.1 and abs(ex.subs(x, 2) - 14) > 1
abl("'f(0)=0'", f'필요(빼면 최고차항 -2인 f(f(0)≈{float(ex.subs(x, 0)):.4f})도 만족, f(2)≈{float(ex.subs(x, 2)):.4f})')
fam = {v: solve_family(8, -1, lambda f_, v=v: sp.diff(f_, x).subs(x, 2) - v, 'neg') for v in (10, 11, 12)}
assert len(fam[11]) == 1 and len(fam[10]) == 2 and len(fam[12]) == 0
abl("'f'(2)=11'", '필요(빼면 p 미정 — 값이 10이면 함수 둘, 12이면 없음: 11은 f\'의 최댓값이라 완전제곱으로 하나)')
# 개수 조건 하나 빼기: (가)만 / (나)만
def one_cond(k):
    f_ = x * (p * x**2 + q * x + r); out = set()
    for pv in (-1, -2, -R(1, 2)):
        for c_ in 'od':
            eqs = [(r - k) if c_ == 'o' else (q**2 - 4 * p * (r - k)), sp.diff(f_, x).subs(x, 2) - 11]
            for s in sp.solve([e.subs(p, pv) for e in eqs], [q, r], dict=True):
                fv = f_.subs(p, pv).subs(s)
                if fv.free_symbols - {x}: continue
                if nroots(fv - k * x) == 2: out.add(fv.subs(x, 2))
    return out
assert len(one_cond(8)) > 1 and len(one_cond(-1)) > 1
abl("'f(x)-8x=0 실근 2개'", '필요(빼면 f 미정)')
abl("'f(x)+x=0 실근 2개'", '필요(빼면 f 미정)')

# ---- 형식
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert pts == [4, 3, 3] and sum(pts) == 10 and all('답만' in w for _, w in S2['subs'])
for qq in subs: assert '합' not in qq and '모든' not in qq and '개수는' not in qq
for bad_w in ('이러한', '이와 같은', '오직', '넓이', '절댓값', '접선', '접하', '주기', '속한다', '생각하자', '마다', '중근', '역함수'):
    assert bad_w not in txt, bad_w
assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt)    # 이동 꼴 없음
assert "f'(0)" not in txt                                             # 4회·18회 (1)과 다른 물음
assert '<br' not in txt and '<div' not in txt and 'fig' not in txt
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w) and '<br' not in w, fld
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'24|접|원점|판별|=\s*-?\d', l_) for l_ in head), head
for k_ in ('vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops', 'key', 'src', 'level', 'var', 'note', 'sol', 'rubric', 'fast', 'wrong', 'cand'):
    assert k_ in S2, k_
assert S2['db_ref'] == 'M55 후보_순위 3' and S2['bunseok'] is False and S2['level'] == '중상' and S2['cand'] == 'AS2'
assert '학교식_예외' in S2['note'] and '18회' in S2['note'] and '4회' in S2['note']
# 인쇄 N제·이전 회차와 같은 설정 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert 'f(x)-8x=0' not in t_ and "f'(2)=11" not in t_, fn
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '28회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert not ('f(x)-8x=0' in t_ and "f'(2)=11" in t_), (r_, fn)
# 같은 회차: 실근·교점 소재는 13번과 S2 둘까지
cnt = []
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn):
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            if re.search('실근|만나|교점', b_): cnt.append(str(k_))
print('실근·교점 낱말 문항:', cnt)
assert 'S2' in cnt and len(cnt) <= 2, cnt
print('ALL OK')
