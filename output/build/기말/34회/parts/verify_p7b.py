# -*- coding: utf-8 -*-
# 34회 서답형2 검증 · author='claude'
# 세 답 · 유일성(계수 부호·다른 근 전수) · (나) 직접 계산 · 원문 I37 직접 풀이 · 조건 빼 보기 · 오답 경로 · 오개념 경로 · 형식 · N제·다른 회차 대조
# 실행: 34회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re, glob
x, a, r = sp.symbols('x a r', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; cd = dict(S2['cond']); subs = [q_ for q_, _ in S2['subs']]
txt = bd + ''.join(cd.values()) + S2['after'] + ''.join(subs)
assert r"\(f(0)=0\)이고 최고차항의 계수의 절댓값이 \(4\)인 이차함수 \(f(x)\)와 \(a&gt;3\)인 실수 \(a\)" in bd
assert r"\int_0^3|f(x)|\,dx=-\int_0^3 f(x)\,dx" in cd['가'] and r"\int_3^a|f(x)|\,dx=\int_3^a f(x)\,dx" in cd['가']
assert r"\left|\int_0^a f(x)\,dx\right|\le\int_{3-a}^3 f(x)\,dx" in cd['나']
assert [p for _, p in S2['subs']] == ['3점, 답만 적으시오.', '4점, 답만 적으시오.', '3점, 답만 적으시오.']

def absint(f, lo, hi):
    """∫_lo^hi |f| : 근에서 끊어 정확히 계산(lo<hi, 수치 끝점)"""
    pts = sorted({lo, hi} | {p for p in sp.real_roots(sp.Poly(f, x)) if lo < p < hi})
    return sum(abs(sp.integrate(f, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))

def gaOK(f, c, av, s1, s2):
    """(가): ∫_0^c|f| = s1∫_0^c f, ∫_c^a|f| = s2∫_c^a f"""
    return (sp.simplify(absint(f, 0, c) - s1 * sp.integrate(f, (x, 0, c))) == 0 and
            sp.simplify(absint(f, c, av) - s2 * sp.integrate(f, (x, c, av))) == 0)

# ---- (가): f(0)=0, |계수|=k → f = ±k x(x-r). r을 유리수 격자로 전수(-6..10, 간격 1/4), a는 표본 셋
def candidates(k, c, s1, s2, avals):
    ok = set()
    for sg in (1, -1):
        for n in range(-24, 41):
            rv = R(n, 4)
            f = sg * k * x * (x - rv)
            if all(gaOK(f, c, av, s1, s2) for av in avals): ok.add((sg, rv))
    return ok
C = candidates(4, 3, -1, 1, [R(7, 2), 5, 8])
assert C == {(1, sp.Integer(3))}, C
f = 4 * x * (x - 3)
print('(가) OK: f=±4x(x-r) 격자 전수(부호 둘 × r 65개) → f=4x(x-3) 하나')
assert f.subs(x, 3) == 0 and f.subs(x, 1) < 0 and f.subs(x, 4) > 0
A1 = f.subs(x, 1); assert A1 == -8

# ---- (나): 양변을 직접 계산
Aa = sp.integrate(f, (x, 0, a)); Ba = sp.integrate(f, (x, 3 - a, 3))
assert sp.expand(Aa - Ba) == 0                                  # 축 x=3/2 대칭
assert sp.expand(Aa - R(2, 3) * a**2 * (2 * a - 9)) == 0
ap = sp.Symbol('a', positive=True)
sol = sp.solve_univariate_inequality(sp.Abs(Aa.subs(a, ap)) <= Ba.subs(a, ap), ap, relational=False)
sol = sol.intersect(sp.Interval.open(3, sp.oo))
assert sol == sp.Interval(R(9, 2), sp.oo), sol
A2 = sol.inf; assert A2 == R(9, 2)
fa = f.subs(x, a); assert sp.solve(sp.diff(fa, a), a) == [R(3, 2)] and sp.diff(fa, a).subs(a, R(9, 2)) > 0   # a≥9/2에서 증가
A3 = fa.subs(a, A2); assert A3 == 27
assert r'\(-8\)' in S2['ans'][0] and r'\dfrac92' in S2['ans'][1] and r'\(27\)' in S2['ans'][2]
assert len({A1, A2, A3}) == 3
print('S2 OK: (1) f(1)=-8, (2) a≥9/2 → 9/2, (3) f(9/2)=27')

# ---- 원문 I37 직접 풀이: -3 (②)
bo, cho, anso, _ = F.I['I37']
assert anso == '②' and cho[1] == '-3' and r'\int_{1-a}^1 f(x)\,dx' in bo and r'절댓값이 \(4\)' in bo
Co = candidates(4, 1, 1, -1, [R(5, 4), 2, 5]); assert Co == {(-1, sp.Integer(1))}, Co
fo = -4 * x * (x - 1)
Ao = sp.integrate(fo, (x, 0, ap)); Bo = sp.integrate(fo, (x, 1 - ap, 1))
so = sp.solve_univariate_inequality(sp.Abs(Ao) <= Bo, ap, relational=False).intersect(sp.Interval.open(1, sp.oo))
assert so == sp.Interval.Lopen(1, R(3, 2)) and fo.subs(x, R(3, 2)) == -3
print('I37 원문 OK: f=-4x(x-1), 1<a≤3/2, f(3/2)=-3 (②)')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(지수 제외):', sorted(BODY))
assert BODY == {0, 1, 3, 4}, BODY
assert not ({A1, A2, A3} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
g_ = 4 * (x - 3) * (x + 1); assert gaOK(g_, 3, 5, -1, 1) and g_.subs(x, 1) != A1
abl("'f(0)=0'", f'필요(없으면 f=4(x-3)(x+1)도 (가)를 만족: f(1)={g_.subs(x, 1)})')
g_ = x * (x - 3); assert gaOK(g_, 3, 5, -1, 1) and g_.subs(x, 1) == -2
abl("'계수의 절댓값 4'", '필요(없으면 f=x(x-3)도 가능: f(1)=-2, f(a)의 최솟값 27/4)')
g_ = 4 * x * (x - 2); assert sp.simplify(absint(g_, 3, 5) - sp.integrate(g_, (x, 3, 5))) == 0 and not gaOK(g_, 3, 5, -1, 1)
abl("(가) 첫 식", f'필요(없으면 f=4x(x-2)도 가능: f(1)={g_.subs(x, 1)})')
g_ = 4 * x * (x - 4); assert sp.simplify(absint(g_, 0, 3) + sp.integrate(g_, (x, 0, 3))) == 0 and not gaOK(g_, 3, 5, -1, 1)
abl("(가) 둘째 식", f'필요(없으면 f=4x(x-4)도 가능: f(1)={g_.subs(x, 1)})')
assert sp.limit(fa, a, 3, '+') == 0 and fa.subs(a, R(7, 2)) < A3
abl("(나)", '필요(없으면 a>3 전체라 a의 최솟값·f(a)의 최솟값이 없음)')

# ---- 오답 경로
W = S2['wrong']
assert (-f).subs(x, 1) == 8 and r'\(8\)' in W
assert (x * (x - 3)).subs(x, 1) == -2 and r'\(-2\)' in W
assert r'끝 \(3\)' in W
w = sp.solve(R(4, 3) * a**3 - 12 * a**2, a); assert 9 in w and r'\(9\)' in W
assert f.subs(x, 3) == 0 and r'\(0\)' in W
assert R(9, 2) * R(3, 2) == R(27, 4) and r'\dfrac{27}{4}' in W
assert (-f).subs(x, R(9, 2)) == -27 and r'\(-27\)' in W
print('오답 경로 OK: (1) 8, -2 · (2) 3, 9 · (3) 0, 27/4, -27')

# ---- 오개념 경로가 정답으로 가지 않는지
fm = -f
Am = sp.integrate(fm, (x, 0, ap)); Bm = sp.integrate(fm, (x, 3 - ap, 3))
sm = sp.solve_univariate_inequality(sp.Abs(Am) <= Bm, ap, relational=False).intersect(sp.Interval.open(3, sp.oo))
assert sm == sp.Interval.Lopen(3, R(9, 2)) and fm.subs(x, 1) != A1
print('오개념 ① (가) 부호 반대: (1) 8, a의 범위 3<a≤9/2 → (2) 최솟값 없음(스스로 걸림)')
s_ = sp.solve_univariate_inequality(Aa.subs(a, ap) <= Ba.subs(a, ap), ap, relational=False)
assert sp.Interval.open(3, sp.oo).is_subset(s_)
print('오개념 ② (나)의 절댓값을 뺌: 항상 성립 → 범위가 나오지 않음')
assert sp.expand(sp.integrate(sp.expand(f), (x, 3 - a, 3)) - (R(4, 3) * a**3 - 6 * a**2)) == 0
print('다른 풀이 OK: 우변 직접 적분 = 4a^3/3 - 6a^2')

# ---- 형식
for k in ('body', 'cond', 'after', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'cand', 'core', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k in S2, k
assert S2['key'] == 'I37' and S2['bunseok'] is False and S2['db_ref'] == 'I37 후보_순위 1' and S2['cand'] == 'AS2'
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt
for wd in ('넓이', '접선', '실근', '만나', '교점', '주기', '수직선', '극', '부등식', '오직', '합'):
    assert wd not in txt, wd
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m in re.finditer(r'^## I37.*?(?=^## )', s, re.S | re.M): nz += m.group(0)
assert nz
assert r'\int_{3-a}' not in nz and 'a>3' not in nz and r'\int_0^3|f(x)|' not in nz and '4x(x-3)' not in nz
print('N제 I37 절 대조 OK: 경계 3·∫_{3-a}^3·4x(x-3) 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..'))) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if r'\int_{3-a}' in s or r'\int_0^3|f(x)|\,dx=-' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7b.py' or bn.startswith('verify'): continue
    s = open(fn).read()
    print(f'겹침 대조 {bn}: |f(x)| 정적분 {"있음" if re.search(r"int[^$]{0,20}\|f\(x\)\|", s) else "없음"}, 절댓값 낱말 {"있음" if "절댓값" in s else "없음"}')
print('ALL OK')
