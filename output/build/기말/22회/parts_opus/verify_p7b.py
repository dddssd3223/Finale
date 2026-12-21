# -*- coding: utf-8 -*-
# 22회 서답형2 (I69 학교식_예상 1, 답만 3단계) 검증 1판 · author='claude'
import sympy as sp, os, sys, re
x, t, k = sp.symbols('x t k', real=True)
A, B = sp.symbols('a b', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + S2.get('after', '') + ''.join(q for q, _ in S2['subs'])
assert r"f(x)=x^3+x^2+ax+b" in S2['body'] and r"x=-2\)에서 극값 \(0\)" in S2['body']
assert r"g(x)=f(x)+(x-k)f'(x)" in S2['body']
assert r"\(k=1\)일 때" in S2['subs'][0][0] and r"\int_{-3}^{2} g(x)" in S2['subs'][0][0]
assert r"\(k=0\)일 때" in S2['subs'][1][0] and r"\int_0^t g(x)" in S2['subs'][1][0] and '최솟값' in S2['subs'][1][0]
assert '서로 다른 실근의 개수가 \\(2\\)' in S2['subs'][2][0] and r"\int_0^1 g(x)" in S2['subs'][2][0]


def make_f(xr=-2):
    f0 = x ** 3 + x ** 2 + A * x + B
    sol = sp.solve([sp.diff(f0, x).subs(x, xr), f0.subs(x, xr)], [A, B], dict=True)
    assert len(sol) == 1
    return sp.expand(f0.subs(sol[0])), sol[0]


f, sab = make_f()
assert sab == {A: -8, B: -12} and sp.expand(f - (x + 2) ** 2 * (x - 3)) == 0
fp = sp.diff(f, x)
# x=-2에서 실제로 극값(부호 변화)
assert fp.subs(x, -2 - R(1, 100)) > 0 and fp.subs(x, -2 + R(1, 100)) < 0
g = sp.expand(f + (x - k) * fp); h = sp.expand((x - k) * f)
assert sp.expand(sp.diff(h, x) - g) == 0                         # 곱의 미분

# (1)
A1 = sp.integrate(g.subs(k, 1), (x, -3, 2))
assert A1 == -40 and A1 == h.subs(k, 1).subs(x, 2) - h.subs(k, 1).subs(x, -3)
assert f.subs(x, 2) == -16 and f.subs(x, -3) == -6

# (2) 최솟값: int_0^t g = h(t)-h(0) with k=0, 사차 최고차 양수
G2 = sp.expand(sp.integrate(g.subs(k, 0), (x, 0, t)))
assert sp.expand(G2 - t * f.subs(x, t)) == 0
crit = sorted(sp.solve(sp.diff(G2, t), t))
assert crit == [-2, R(-3, 4), 2]
assert sp.factor(sp.diff(G2, t)) == sp.factor((t + 2) * (t - 2) * (4 * t + 3))
vals = {c: G2.subs(t, c) for c in crit}
A2 = min(vals.values()); assert A2 == -32 and vals[-2] == 0 and vals[2] == -32
assert sp.Poly(G2, t).LC() > 0                                   # 전역 최솟값 존재
# 수치로 전역 최솟값 재확인
assert min(G2.subs(t, R(i, 100)) for i in range(-500, 501)) >= A2

# (3) 서로 다른 실근 개수 2인 k: 전수(기호)
Q = sp.cancel(g / (x + 2)); Q = sp.expand(Q)
assert sp.expand(g - (x + 2) * Q) == 0
assert sp.expand(Q - (4 * x ** 2 - (3 * k + 5) * x + 4 * k - 6)) == 0
D = sp.expand(sp.discriminant(Q, x)); assert D == 9 * k ** 2 - 34 * k + 121
assert sp.discriminant(D, k) < 0                                 # D > 0 항상
kk = sp.solve(Q.subs(x, -2), k); assert kk == [-2]
# 수치 전수: k 격자에서 서로 다른 실근 개수
def nroots(kv):
    return len(set(sp.real_roots(sp.Poly(g.subs(k, kv), x))))
grid = sorted(set([R(i, 4) for i in range(-60, 61)] + [R(i, 3) for i in range(-30, 31)] + [R(17, 9)]))
two = [kv for kv in grid if nroots(kv) == 2]
assert two == [-2], two
assert all(nroots(kv) in (2, 3) for kv in grid)
assert sp.factor(g.subs(k, -2)) == sp.factor(4 * (x + 2) ** 2 * (x - R(7, 4)))
A3 = sp.integrate(g.subs(k, -2), (x, 0, 1)); assert A3 == -30
assert sp.expand(h.subs(k, -2) - (x + 2) ** 3 * (x - 3)) == 0


def parse(s_):
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [-40, -32, -30], got
print('S2 답 확인(파일의 ans와 계산값 일치), (3)의 k는 -2 하나(판별식 9k^2-34k+121>0)')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1(p7.py)이 있으면 그 답과도 다름
BODY = {int(v) for v in re.findall(r'-?\d+', txt)} | {0}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
# 16·18번(p4.py·p6.py)이 있으면 장치 대조용 본문 출력
for fn, n in (('p4.py', 16), ('p6.py', 18)):
    pp = os.path.join(HERE, fn)
    if os.path.exists(pp):
        _p = {}; exec(open(pp).read(), _p)
        if n in _p.get('ITEMS', {}): print(f'{n}번 본문(장치 대조):', _p['ITEMS'][n]['body'][:200])
    else:
        print(f'{fn} 없음: {n}번 장치 대조는 나중에')
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq
# 본문 점검
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and not re.search(r'\n[ \t]', txt)
assert '|' not in txt                                            # |f| 장치 없음
for w in ('속한다', '생각하자', '마다', '중근', '접선'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
w1 = [f.subs(x, 2) - 4 * f.subs(x, -3),                          # 부호 실수 8
      f.subs(x, 2) - f.subs(x, -3),                              # (x-1) 인수 누락 -10
      h.subs(k, 1).subs(x, 2),                                   # 아래끝 누락 -16
      sp.integrate(f, (x, -3, 2))]                               # f 적분 -535/12
assert w1 == [8, -10, -16, R(-535, 12)]
w2 = [vals[-2], f.subs(x, 2)]                                    # 0, -16
assert w2 == [0, -16]
w3 = [sp.integrate(g.subs(k, 3), (x, 0, 1)),                    # 완전제곱 습관 k=3 → 0
      3 * f.subs(x, 1) + 2 * f.subs(x, 0),                        # h(0) 부호 실수 -78
      f.subs(x, 1) - f.subs(x, 0)]                               # (x+2) 인수 누락 -6
assert w3 == [0, -78, -6], w3
assert nroots(3) == 3                                            # k=3은 실근 3개로 탈락
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'=8\)', r'=-10\)', r'=-16\)', r'-\dfrac{535}{12}', r'\(0\)', r'\(-78\)', r'=-6\)'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 관련은 해당 없음, 정수 짐작·첫 갈래만)
# 첫 갈래: (2)에서 이미 아는 극값 위치 t=-2 → 0 (오답), (3)에서 완전제곱 k=3 → 0 (오답)
assert vals[-2] != A2 and w3[0] != A3
# (3)에서 k=-2를 바로 짐작해도 정적분 계산이 남음 (k 자체는 묻지 않음)
assert -2 not in ANS
print('우회로: 첫 갈래(t=-2, k=3)가 모두 오답, k 짐작만으로 답에 닿지 않음')

# ---- 원문 I69 직접 풀이: ㄱ ㄴ ㄷ 모두 참 → ⑤
fo, _ = make_f(-1)
assert sp.expand(fo - (x + 1) ** 2 * (x - 1)) == 0
go = fo + (x - 1) * sp.diff(fo, x)
assert sp.integrate(go, (x, 0, 1)) == -1
aa = sp.symbols('aa'); fg = x ** 3 + x ** 2 + aa * x                       # f(0)=0
hg = (x - 1) * fg; assert hg.subs(x, 0) == 0 and hg.subs(x, 1) == 0       # 롤
assert F.I['I69'][2] == '⑤'
print('원문 I69 답 ⑤ 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# 극값 위치 -2 → -1(원문): 세 답 모두 바뀜
f1, _ = make_f(-1); g1 = sp.expand(f1 + (x - k) * sp.diff(f1, x))
r1 = sp.integrate(g1.subs(k, 1), (x, -3, 2))
assert r1 != A1
abl('x=-2', f'필요(-1이면 (1)이 {r1})')
# 극값 0 → 극값 조건만(f(-2) 미정): b가 남음
f0 = x ** 3 + x ** 2 - 8 * x + B
gb = f0 + (x - 1) * sp.diff(f0, x)
r2 = sp.integrate(gb, (x, -3, 2)); assert r2.has(B)
abl('극값 0', f'필요(빼면 (1)이 {r2}로 b가 남음)')
# (3)의 개수 2 → 3: 거의 모든 k라 정해지지 않음
assert len([kv for kv in grid if nroots(kv) == 3]) > 10
abl('(3)의 개수 2', '필요(3이면 k가 정해지지 않음)')
# (1)의 k=1, (2)의 k=0 빼면 k의 식
e1 = sp.integrate(g, (x, -3, 2)); assert e1.has(k)
abl('(1)의 k=1', f'필요(빼면 {sp.expand(e1)})')
e2 = sp.integrate(g, (x, 0, t)); assert e2.has(k)
abl('(2)의 k=0', '필요(빼면 최솟값이 k의 함수)')
print('ALL OK')
