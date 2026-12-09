# -*- coding: utf-8 -*-
# 22회 서답형2 (I69 학교식_예상 1, 답만 3단계 · 재출제판) 검증 · author='claude'
import sympy as sp, os, sys, re
x, t = sp.symbols('x t', real=True)
A, B = sp.symbols('a b', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
q1, q2, q3 = (q for q, _ in S2['subs'])
txt = S2['body'] + S2.get('after', '') + q1 + q2 + q3
assert r"f(x)=x^3-3x^2+ax+b" in S2['body'] and r"g(x)=f(x)+(x+1)f'(x)" in S2['body']
assert r"x=3\)에서 극값 \(0\)" in q1 and r"\int_{-2}^{2} g(x)" in q1
assert r"x=3\)에서 극값 \(0\)" in q2 and r"\int_{-1}^{x} g(t)\,dt\le0" in q2 and '정수' in q2
assert r"\int_{-1}^{2} g(x)\,dx=0" in q3 and r"\int_{-1}^{x} g(t)\,dt\ge0" in q3 and r"f(5)" in q3

f0 = x**3 - 3 * x**2 + A * x + B
g0 = sp.expand(f0 + (x + 1) * sp.diff(f0, x)); h0 = sp.expand((x + 1) * f0)
assert sp.expand(sp.diff(h0, x) - g0) == 0                        # 곱의 미분
assert h0.subs(x, -1) == 0
assert sp.expand(sp.integrate(g0.subs(x, t), (t, -1, x)) - h0) == 0   # ∫_{-1}^x g = (x+1)f(x)

# ---- (1)(2): x=3에서 극값 0
s1 = sp.solve([sp.diff(f0, x).subs(x, 3), f0.subs(x, 3)], [A, B], dict=True)
assert s1 == [{A: -9, B: 27}]
f = f0.subs(s1[0]); g = g0.subs(s1[0]); h = h0.subs(s1[0])
assert sp.expand(f - (x - 3)**2 * (x + 3)) == 0
fp = sp.diff(f, x)
assert fp.subs(x, 3 - R(1, 100)) < 0 and fp.subs(x, 3 + R(1, 100)) > 0    # 실제 극값(극소)
A1 = sp.integrate(g, (x, -2, 2))
assert A1 == 40 == h.subs(x, 2) - h.subs(x, -2) == 3 * f.subs(x, 2) + f.subs(x, -2)
assert f.subs(x, 2) == 5 and f.subs(x, -2) == 25
# (2) 부등식 h(x)<=0 의 정수해 전수
H = sp.integrate(g.subs(x, t), (t, -1, x)); assert sp.expand(H - (x + 1) * (x + 3) * (x - 3)**2) == 0
sol2 = sp.solve_univariate_inequality(H <= 0, x, relational=False)
assert sol2 == sp.Union(sp.Interval(-3, -1), sp.FiniteSet(3)), sol2
ints = [i for i in range(-200, 201) if H.subs(x, i) <= 0]
assert ints == [-3, -2, -1, 3]
A2 = len(ints); assert A2 == 4
assert H.subs(x, 201) > 0 and H.subs(x, -201) > 0 and sp.Poly(H, x).LC() > 0

# ---- (3) ∫_{-1}^2 g = 0, 모든 x에서 ∫_{-1}^x g >= 0 → (a, b) 전수
c1 = sp.integrate(g0, (x, -1, 2)); assert sp.expand(c1 - 3 * f0.subs(x, 2)) == 0
bsol = sp.solve(c1, B)[0]; assert sp.expand(bsol - (4 - 2 * A)) == 0
hA = sp.expand(h0.subs(B, bsol))                                  # a만 남은 사차식
assert sp.expand(hA - (x + 1) * (x - 2) * (x**2 - x + A - 2)) == 0


def nonneg(av):
    """사차식 hA(a=av)가 모든 실수에서 0 이상인지: 실수 임계점에서의 최솟값"""
    p = hA.subs(A, av)
    cr = sp.real_roots(sp.Poly(sp.diff(p, x), x))
    return min(sp.N(p.subs(x, c), 30) for c in cr) >= -sp.Float('1e-20')


# 기호 논증: h>=0 이면 x=-1 좌우에서 (x+1)의 부호가 바뀌므로 f(-1)=0 → a=0
aneed = sp.solve(f0.subs(B, bsol).subs(x, -1), A); assert aneed == [0]
grid = sorted(set([R(i, 4) for i in range(-80, 81)] + [R(i, 100) for i in range(-30, 31)]))
okA = [av for av in grid if nonneg(av)]
assert okA == [0], okA
# 다른 길: h>=0, h(2)=0 이면 x=2에서 최소 → g(2)=0
s3b = sp.solve([f0.subs(x, 2), g0.subs(x, 2)], [A, B], dict=True); assert s3b == [{A: 0, B: 4}]
f3 = f0.subs({A: 0, B: 4}); assert sp.expand(f3 - (x + 1) * (x - 2)**2) == 0
assert sp.expand((x + 1) * f3 - (x + 1)**2 * (x - 2)**2) == 0
A3 = f3.subs(x, 5); assert A3 == 54


def parse(s_):
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [40, 4, 54], got
print('S2 답 확인(파일의 ans와 계산값 일치): (1) 정적분, (2) 정수해 전수, (3) (a, b) 전수(a 격자 + 기호)')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1 답과도 다름
BODY = {int(v) for v in re.findall(r'-?\d+', txt)} | {0}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    b1 = _p7['SITEMS']['S1']['body'] + ''.join(q[0] for q in _p7['SITEMS']['S1']['subs'])
    assert r'\int' not in b1 and '극값' not in b1 and '부등식' not in b1
    print('서답형1과 답·장치 겹치지 않음', sorted(S1nums))
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq in (q1, q2, q3): assert '의 합' not in qq and '곱을' not in qq
# 본문 점검
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and not re.search(r'\n[ \t]', txt)
assert '|' not in txt and '실근' not in txt and '넓이' not in txt
for w in ('속한다', '생각하자', '마다', '중근', '접선'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for qq in (q1, q2, q3): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', qq)
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w
assert '판별식' not in ''.join(S2['sol']) + S2['fast']               # 서답형1 장치와 겹치지 않음

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
w1 = [3 * f.subs(x, 2) - f.subs(x, -2), f.subs(x, 2) - f.subs(x, -2), h.subs(x, 2), sp.integrate(f, (x, -2, 2))]
assert w1 == [-10, -20, 15, 92], w1
w2 = [len([i for i in range(-3, 0)]), len(range(-3, 4)), len([i for i in range(-200, 201) if H.subs(x, i) < 0])]
assert w2 == [3, 7, 1], w2
fw = sp.expand((x + 1)**2 * (x - 5)); assert sp.Poly(fw, x).all_coeffs()[1] == -3
w3 = [f.subs(x, 5), fw.subs(x, 5)]
assert w3 == [32, 0]
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'=-10\)', r'=-20\)', r'=15\)', r'\(92\)', r'\(3\)', r'\(7\)', r'\(1\)', r'f(5)=32', r'f(5)=0'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 관련은 해당 없음)
# 첫 갈래: (2) 구간만 세면 3(오답), (3) (1)의 f를 그대로 쓰면 32(오답)
assert w2[0] != A2 and w3[0] != A3
# 정수 짐작: (3)에서 a, b를 정수 격자로 훑어도 조건을 만족시키는 쌍은 하나
cnt = [(i, j) for i in range(-12, 13) for j in range(-30, 31)
       if 3 * f0.subs({A: i, B: j, x: 2}) == 0 and nonneg(i)]
assert cnt == [(0, 4)], cnt
# 구간 끝 일치: (1)의 구간 끝 -2, 2는 f·h의 근이 아님
assert all(h.subs(x, e) != 0 for e in (-2, 2))
print('우회로: 첫 갈래 오답, 정수 격자에서도 (a, b)=(0, 4) 하나, (1) 구간 끝은 근이 아님')

# ---- 원문 I69 직접 풀이: ㄱ ㄴ ㄷ 모두 참 → ⑤
fo0 = x**3 + x**2 + A * x + B
so = sp.solve([sp.diff(fo0, x).subs(x, -1), fo0.subs(x, -1)], [A, B], dict=True)[0]
fo = fo0.subs(so); assert sp.expand(fo - (x + 1)**2 * (x - 1)) == 0
go = fo + (x - 1) * sp.diff(fo, x)
assert sp.integrate(go, (x, 0, 1)) == -1
fg = x**3 + x**2 + A * x; hg = (x - 1) * fg; assert hg.subs(x, 0) == 0 and hg.subs(x, 1) == 0     # 롤
assert F.I['I69'][2] == '⑤'
print('원문 I69 답 ⑤ 확인')

# ---- 이전 판·9회 서답형2와 다름
for pth, k_ in ((os.path.join(HERE, '..', 'parts_opus', 'p7b.py'), 'S2'), (os.path.join(HERE, '..', '..', '9회', 'parts', 'p7.py'), 'S2')):
    o = {}; exec(open(pth).read(), o); it = o['SITEMS'][k_]
    bo = it['body'] + ''.join(q[0] for q in it['subs'])
    assert 'x^3-3x^2' not in bo and '(x+1)f' not in bo and '부등식' not in bo and '정수' not in bo
    assert set(it['ans']) & set(S2['ans']) == set()
nz = open('/home/user/Finale/output/N제/미적분1_기말_N제_06_부정적분과정적분.md').read()
assert "x^3-3x^2+ax+b" not in nz[nz.index('## I69'):nz.index('## I69') + 9000]
print('이전 판(22회 Opus판)·9회 서답형2·인쇄 N제 I69와 함수·묻는 값 다름')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# (1)(2) 극값 위치 3 → -1 (같은 a=-9의 다른 극값 자리): 답 바뀜
sA = sp.solve([sp.diff(f0, x).subs(x, -1), f0.subs(x, -1)], [A, B], dict=True)[0]
r1 = sp.integrate(g0.subs(sA), (x, -2, 2)); assert r1 != A1
abl('(1)의 x=3', f'필요(x=-1이면 (1)이 {r1})')
# 극값 0 → 극값만: b가 남음
r2 = sp.integrate(g0.subs(A, -9), (x, -2, 2)); assert r2.has(B)
abl('(1)의 극값 0', f'필요(빼면 (1)이 {sp.expand(r2)}로 b가 남음)')
# (2) 등호를 빼면 1개
abl('(2)의 등호', f'필요(빼면 {w2[2]}개)')
# (2) 아래끝 -1 → 0 이면 부등식이 달라짐
H0 = sp.integrate(g.subs(x, t), (t, 0, x)); n0 = len([i for i in range(-200, 201) if H0.subs(x, i) <= 0])
assert n0 != A2
abl('(2)의 아래끝 -1', f'필요(0이면 {n0}개)')
# (3) 부등식을 빼면 a가 남음
assert sp.expand(f0.subs(B, bsol).subs(x, 5)).has(A)
abl('(3)의 부등식', f'필요(빼면 f(5)={sp.expand(f0.subs(B, bsol).subs(x, 5))}로 a가 남음)')
# (3) 정적분 조건을 빼면: f(-1)=0, x^2+... >=0 인 모임
fam = sp.expand(f0.subs(B, sp.solve(f0.subs(x, -1), B)[0]))        # f(-1)=0
qd = sp.cancel(fam / (x + 1)); vals5 = set()
for av in [R(i, 2) for i in range(-10, 21)]:
    if sp.discriminant(sp.expand(qd.subs(A, av)), x) <= 0: vals5.add(fam.subs({A: av, x: 5}))
assert len(vals5) > 3
abl('(3)의 정적분 조건', f'필요(빼면 f(5)가 여러 값: {sorted(vals5)[:4]} 등)')
print('ALL OK')
