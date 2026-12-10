# -*- coding: utf-8 -*-
# A18 재출제 1판 (24회 18번 후보, 원문 J42, db_ref 'J42 킬러 설계B') 검증
# 원문 값 · 둘러싸인 넓이의 정확 계산(영점 사이 구간 전수)과 모양별 식 대조 · 격자 전수 · 조건마다 따로 적용한 후보표
# · 정답 유일 · 선지 등차 · 오답 실재 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A = sp.Symbol('a', positive=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 기록 ----------
assert it['cand'] == 'A18' and it['key'] == 'J42' and it['db_ref'] == 'J42 킬러 설계B' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'cond' not in it and len(it['wrongs']) >= 2 and all(w in it['choices'] for w in it['wrongs'])
for w_ in ('예상 체감', '겹침 점검', 'd_step', '후보표', '정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래', '빼 보기', '17번', '12회', 'parts_opus'):
    assert w_ in it['note'], w_
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '역함수', '이등분', '보기', '경우', 'dy', '최댓값', '최솟값', '모든', '개수'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert full.rstrip().endswith('넓이는?')
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0]
for w_ in ('a=3', 'a=1', '35', '5/4', '부호', '두 부분', '1125'):
    assert w_ not in head, w_                                    # 머리 주석에 풀이 없음
plain = lambda s: re.sub(r'\\\(|\\\)|\\\[|\\\]|\s', '', s)
assert len(plain(full)) >= 0.9*len(plain(F.I['J42'][0])), (len(plain(full)), len(plain(F.I['J42'][0])))
print('형식 · 기록 OK, 본문 길이', len(plain(full)), '/ 원문', len(plain(F.I['J42'][0])))

# ---------- 원문 J42 ----------
ko = A**3 - R(5, 2)*A**2
S2o = sp.integrate(2*x**2 - x**3, (x, 0, 2)); assert S2o == R(4, 3)
S1o = sp.expand(sp.integrate(x**2/2, (x, A, A + 1)) + ko)
ro = [r for r in sp.solve(sp.Eq(S1o, 8*S2o), A) if r.is_real]
assert ro == [3] and ko.subs(A, 3) == R(9, 2) and 3 + ko.subs(A, 3) == R(15, 2)
assert F.I['J42'][2] == '⑤' and F.I['J42'][1][4] == r'\dfrac{15}2'
print('원문 J42: a=3, k=9/2, a+k=15/2 OK')

# ---------- 변형 ----------
assert r'kx^2 & (x&lt;a)' in it['body'] and r'2x^3-\dfrac{21}2x^2+10x & (x\ge a)' in it['body']
assert r'\dfrac{35}2' in it['body'] and r'x=a+2' in it['body']
g = 2*x**3 - R(21, 2)*x**2 + 10*x
G = sp.integrate(g, x)
N = R(35, 2); P, Q = R(5, 4), sp.Integer(4)
assert sp.expand(g - x*(4*x - 5)*(x - 4)/2) == 0 and sp.expand(G - x**2*(x - 2)*(x - 5)/2) == 0
assert G.subs(x, 4) == -16 and G.subs(x, P) == R(1125, 512) and G.subs(x, 3) == -9 and G.subs(x, 5) == 0 and G.subs(x, 1) == 2
kof = lambda av: g.subs(x, av)/av**2                               # 연속: k a^2 = g(a), a != 0

def pieces(av, kv):
    """f의 조각 [(식, 왼끝, 오른끝)]"""
    return [(kv*x**2, -sp.oo, av), (g, av, sp.oo)]

def enclosed(av, kv=None):
    """곡선 y=f(x)와 x축으로 둘러싸인 부분의 넓이(정확). 이웃한 영점 사이의 유계 구간마다 |정적분|을 더한다.
    f가 0인 구간(k=0)은 넓이 0. 영점: 포물선 조각의 x=0(k≠0, 0<a일 때), 삼차 조각의 영점 가운데 a 이상인 것."""
    if kv is None: kv = kof(av)
    zs = set()
    if kv != 0 and av > 0: zs.add(sp.Integer(0))
    if kv == 0: zs.add(sp.Rational(av))                           # x<a에서 f=0: 경계 a부터 본다
    for z in (sp.Integer(0), P, Q):
        if z >= av: zs.add(z)
    if sp.simplify(kv*av**2 - g.subs(x, av)) != 0: return None    # 불연속이면 여기서는 다루지 않음
    zs = sorted(zs); tot = 0
    for u, v in zip(zs, zs[1:]):
        I = 0
        for e, lo, hi in pieces(av, kv):
            l, h = sp.Max(u, lo), sp.Min(v, hi)
            if l < h: I += sp.integrate(e, (x, l, h))
        tot += abs(I)
    return sp.Rational(tot)

def absint(av, lo, hi, kv=None):
    """lo..hi에서 |f|의 정적분(정확): 영점 0, 5/4, 4와 접합점에서 나눠 더한다."""
    if kv is None: kv = kof(av)
    pts = sorted({lo, hi} | {z for z in (sp.Integer(0), P, Q, sp.Rational(av)) if lo < z < hi}); tot = 0
    for u, v in zip(pts, pts[1:]):
        e = kv*x**2 if v <= av else g
        tot += abs(sp.integrate(e, (x, u, v)))
    return tot

# 모양별 식
T1 = sp.expand(2*G.subs(x, P) - G.subs(x, Q) + (A*g.subs(x, A)/3 - G.subs(x, A)))     # 0<a<5/4: 위 + 아래
T2 = sp.expand(-G.subs(x, Q) - (A*g.subs(x, A)/3 - G.subs(x, A)))                      # 5/4<a<4: 아래 한 부분
assert sp.expand(T2 - (16 + (10*A**2 - A**4)/6)) == 0
assert sp.expand(T1 - (R(1125, 256) + 16 + (A**4 - 10*A**2)/6)) == 0
def Tform(av):
    if av < P: return T1.subs(A, av)
    if av == P: return G.subs(x, P) - G.subs(x, Q)
    if av < Q: return T2.subs(A, av)
    return sp.Integer(0)
grid = [R(i, 40) for i in range(1, 241)]
for av in grid:
    assert sp.simplify(enclosed(av) - Tform(av)) == 0, av
print('둘러싸인 넓이: 영점 구간 전수 = 모양별 식, 격자', len(grid), '개 OK')

# 해 전수
sol2 = [r for r in sp.solve(sp.Eq(T2, N), A) if r.is_real and r > 0]
assert sorted(sol2) == [1, 3] and [r for r in sol2 if P < r < Q] == [3]
sol1 = [r for r in sp.solve(sp.Eq(T1, N), A) if r.is_real and r > 0]
assert len(sol1) == 2 and all(r > P for r in sol1) and all(sp.simplify(r**2 - 5 - s*sp.sqrt(R(977, 128))) == 0 for r, s in zip(sorted(sol1), (-1, 1)))
assert sp.diff(T1, A).subs(A, R(1, 2)) < 0 and all(sp.diff(T1, A).subs(A, av) < 0 for av in grid if av < P)   # 0<a<5/4에서 감소
LOW = G.subs(x, P) - G.subs(x, Q); assert LOW == R(9317, 512) and LOW > N and R(1125, 512) > R(3, 2)
assert Tform(P) == LOW and LOW != N
assert [av for av in grid if enclosed(av) == N] == [3]
AN = sp.Integer(3); KN = kof(AN); assert KN == R(-7, 6)
assert enclosed(1) == R(4837, 256) and enclosed(2) == 20 and kof(1) == R(3, 2)
print('넓이 35/2: a=3 하나 (k=-7/6). a=1의 실제 넓이', enclosed(1), '· 두 부분 모양 최소', LOW)

# 정답
ANS = absint(AN, AN, AN + 2)
assert ANS == 23 == -sp.integrate(g, (x, 3, 4)) + sp.integrate(g, (x, 4, 5))
ch = [sp.Rational(c) for c in it['choices']]
assert ch[it['ans'] - 1] == ANS and it['ans'] == 5
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 4
assert ANS not in (2, R(21, 2), 10, N) and ANS != R(15, 2)
print('정답', ANS, '= 선지', it['ans'], '· 선지 등차(공차 4, 오름차순) OK')

# 오답 실재
W11 = abs(sp.integrate(g, (x, 1, 3))); assert W11 == 11 and str(W11) in it['wrongs']
assert abs(sp.integrate(kof(1)*x**2, (x, 0, 1)) + sp.integrate(g, (x, 1, 4))) == N        # a=1은 |정적분|으로는 35/2
W7 = N - abs(sp.integrate(KN*x**2, (x, 0, 3))); assert W7 == 7 == -sp.integrate(g, (x, 3, 4)) and str(W7) in it['wrongs']
assert abs(sp.integrate(g, (x, 3, 5))) == 9 and '9' not in it['choices']
print('오답: 11(a=1 경로), 7(x=4까지만) 선지에 있음 · 부호 안 나눈 9는 선지에 없음')

# ---------- 조건마다 따로 적용한 후보표 ----------
signed = sp.expand(A*g.subs(x, A)/3 + G.subs(x, Q) - G.subs(x, A))                         # ∫_0^4 f (모양 무관)
c_signed = sorted(r for r in sp.solve(sp.Eq(signed**2, N**2), A) if r.is_real and r > 0)
assert c_signed[:2] == [1, 3] and len(c_signed) == 3 and sp.simplify(c_signed[2]**2 - 5 - sp.sqrt(226)) == 0 and c_signed[2] > Q   # 셋째는 a>4(둘러싸인 부분 없음), 무리수
print('후보표: |∫_0^4 f|=35/2만 →', [1, 3, sp.N(c_signed[2], 4)], '· 한 부분 식만 →', sorted(sol2), '· 두 부분 식만 →', [sp.N(r, 4) for r in sorted(sol1)], '· 모양 판정까지 → [3]')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: a=1, 2는 넓이가 35/2가 아님. 먼저 넣는 1은 오답 경로(선지 ②)
assert enclosed(1) != N and enclosed(2) != N and enclosed(3) == N
# ② 범위 논법: 5/4<a<4에서 묻는 넓이가 한 값으로 좁혀지지 않고 선지 여러 개를 지난다
vals = {av: absint(av, av, av + 2) for av in (sp.Integer(2), R(5, 2), sp.Integer(3), R(7, 2))}
assert vals[2] == 16 and vals[R(5, 2)] == R(247, 16) and vals[3] == 23 and vals[R(7, 2)] == R(715, 16)
rng = [absint(av, av, av + 2) for av in grid if P < av < Q]
inrng = [c for c in ch if min(rng) <= c <= max(rng)]
assert len(inrng) >= 2, inrng
print('범위 논법: 5/4<a<4에서 묻는 넓이', sp.N(min(rng), 4), '–', sp.N(max(rng), 4), '· 드는 선지', inrng)
# ③ 구간 끝 일치: 묻는 구간 끝 3, 5는 조건의 점 0, 5/4, 4가 아님
assert not ({AN, AN + 2} & {0, P, Q})
# ④ 선지 소거: 넓이식이 남기는 후보 1, 3의 값이 모두 선지에 있음
assert W11 in ch and ANS in ch
# ⑤ 선지 역대입: 묻는 넓이 = 선지값인 a가 선지마다 범위 안에 있어 값만으로 걸러지지 않음(5/4<a<4, 구간이 4를 넘는 2<a<4)
aa = sp.Symbol('aa', real=True)
strip = sp.expand(-(G.subs(x, 4) - G.subs(x, aa)) + (G.subs(x, aa + 2) - G.subs(x, 4)))
alive = [c for c in ch if any(r.is_real and 2 < r < 4 for r in sp.Poly(strip - c, aa).real_roots())]
assert len(alive) >= 3 and ANS in alive, alive                    # 15, 19, 23은 2<a<4인 a가 있어 값만으로 못 거름(사차방정식을 선지마다 풀어야 함)
# ⑥ 첫 갈래: k>0 그림(0<a<5/4)에서 정적분으로 처리하면 a=1 → 11(오답)
assert kof(1) > 0 and 1 < P and W11 != ANS
print('우회로 여섯 OK (역대입으로 살아남는 선지', len(alive), '개)')

# ---------- 조건 빼 보기 ----------
# 연속 빼기: k가 a와 묶이지 않음. a=2, 5/2, 3에서 넓이 35/2를 만드는 k<0이 각각 있고 묻는 넓이가 다르다
kk = sp.Symbol('kk', negative=True); outs = set()
for av in (sp.Integer(2), R(5, 2), sp.Integer(3)):
    ks = sp.solve(sp.Eq(-kk*av**3/3 - (G.subs(x, 4) - G.subs(x, av)), N), kk)
    assert len(ks) == 1 and ks[0] < 0
    outs.add(absint(av, av, av + 2, kv=ks[0]))
assert len(outs) == 3
print('ABLATION 18 연속: 필요(k가 정해지지 않아 묻는 넓이', sorted(outs), ')')
assert len(set(vals.values())) == 4
print('ABLATION 18 넓이 35/2: 필요(a가 정해지지 않음, 묻는 넓이', [vals[k_] for k_ in sorted(vals)], ')')
# 양수 a(원문 단서): a<0이면 k<0, 둘러싸인 부분은 [0,5/4], [5/4,4]로 고정 → 해 없음. a=0이면 k가 정해지지 않음
neg = 2*G.subs(x, P) - G.subs(x, Q); assert neg == R(1125, 256) + 16 and neg != N
for av in (R(-1, 2), sp.Integer(-2)):
    assert kof(av) < 0 and enclosed(av) == neg
print('ABLATION 18 양수 a: 원문 단서 유지(a<0이면 넓이', neg, '로 고정이라 해 없음, a=0이면 k 미정)')

# ---------- 17번(p5) 대조: 있으면 본문 식 겹침 확인 ----------
p5 = os.path.join(HERE, 'p5.py')
if os.path.exists(p5):
    n5 = {}; exec(open(p5).read(), n5); b5 = n5['ITEMS'][17]['body']
    assert 'kx^2' not in b5 and '21' not in b5 and '둘러싸인' not in b5, '17번과 식 · 소재 겹침'
    print('17번 본문과 식 · 넓이 소재 겹침 없음')
else:
    print('17번 parts 없음(대조는 분담표 기준)')
print("ALL OK")
