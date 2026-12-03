# -*- coding: utf-8 -*-
# A18 (17회 18번 후보, 원문 J47, db_ref 'J47 킬러 설계B') 검증
# 원문 풀이 · 넓이 식의 해 전수(부호 배치 네 가지) · (가)의 범위로 가리기 · 조건을 모두 만족시키는 함수의 예(구간별 다항식)
# · 정답 유일 · 선지 등차 · 오답 경로 재현 · 조건 빼 보기 · 원문 설정 줄 시험 · 문장 길이 · 원문·N제 골격
import os, re, sys, html, itertools
import sympy as sp
from sympy import Rational as R
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/template/db/parts')
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
sys.path.insert(0, os.path.join(HERE, '..', '..', '지침'))
import items_final as F
x, k = sp.symbols('x k', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'J47' and it['ans'] == 5 and it['db_ref'] == 'J47 킬러 설계B'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['effect'] == '어려워짐' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}      # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나', '다'] and 'bogi' not in it  # 2판: 두 정적분·넓이를 (다)로(1판 검토 지시)
assert it['body'].rstrip().endswith('값은?')                            # 상자가 물음 뒤에 한 번에 옴
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for s_ in (r"실수 전체의 집합에서 미분가능한 함수 \(f(x)\)", r"상수 \(k\)", r"\int_{-7}^{1}f(x)\,dx=20", r"\int_{1}^{5}f(x)\,dx=-8",
           r"직선 \(y=-x+k\)로 둘러싸인 부분의 넓이는 \(24\)", r"\(k\)의 값은?", r"\(f'(x)\le0\)",
           r"만나는 서로 다른 점의 개수는 \(3\)", r"\(x\)좌표는 \(-7\), \(1\), \(5\)"):
    assert s_ in full, s_
for w_ in ('오직', '이러한', '이와 같은', '최댓값', '최솟값', '<img', '<br', '<div', '가능한 모든', '합은', '역함수', 'f^{-1}', '정수', '자연수', '\\sum'):
    assert w_ not in full, w_
assert not any(ln.startswith((' ', '\t')) for ln in full.split('\n'))   # 들여쓴 줄 없음
for kk in ('sol', 'fast', 'wrong', 'note', 'var', 'body'):
    assert not re.search(r'\\\([^)]*?[<>]', it[kk]), kk
for kk in ('setting', 'principle', 'new'):
    assert not re.search(r'\\\([^)]*?[<>]', it['core'][kk]), kk
for _, c in it['cond']:
    assert not re.search(r'\\\([^)]*?[<>]', c)
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS = {')[0].split('\n', 1)[1]      # 첫 줄(coding 표시) 제외
for bad in ('k=2', 'k=-2', '접', '아래쪽', '위쪽'):                 # core·머리 주석에 정답·풀이 요지 없음
    assert bad not in it['core']['new'] and bad not in head, bad
CH = [sp.Integer(v) for v in it['choices']]
XS = (-7, 1, 5); P1, P2, S0 = 20, -8, 24                               # 본문 수치

# ---------- 원문 J47 ----------
# 기함수·감소·교점 3개, f(3)=-3 → 교점 0, ±3. [0,3]에서 f+x의 부호 일정, ∫_0^3 f = -2
tri = sp.integrate(-x, (x, -3, 0)); assert tri == R(9, 2)
one = abs(2 - tri); assert one == R(5, 2)                                # 한 구간에서 곡선과 직선 사이
assert 2*one == 5 and 4*one == 10                                         # 직선과: 5, 역함수까지: 10
assert F.I['J47'][2] == '②' and F.I['J47'][1][1] == '10'
print('원문 J47: 한 구간 9/2-2=5/2, 직선과 5, 역함수까지 10 (②) OK')

# ---------- 변형: 넓이 식의 해 전수 ----------
line = -x + k
a1 = sp.expand(P1 - sp.integrate(line, (x, XS[0], XS[1])))               # ∫_{-7}^{1} g
a2 = sp.expand(P2 - sp.integrate(line, (x, XS[1], XS[2])))               # ∫_{1}^{5} g
assert a1 == -4 - 8*k and a2 == 4 - 4*k
cand = {}
for s1, s2 in itertools.product((1, -1), repeat=2):                      # 네 배치: 부호 (s1, s2)를 가정한 일차방정식
    kv = sp.solve(sp.Eq(s1*a1 + s2*a2, S0), k)
    assert len(kv) == 1
    A1, A2 = s1*a1.subs(k, kv[0]), s2*a2.subs(k, kv[0])
    cand[(s1, s2)] = (kv[0], A1 > 0 and A2 > 0)                           # 가정한 부호와 실제 부호가 맞는지
assert cand[(1, 1)] == (-2, True) and cand[(-1, -1)] == (2, True)
assert cand[(-1, 1)] == (4, False) and cand[(1, -1)] == (-8, False)
sols = sorted(v for v, okk in cand.values() if okk)
assert sols == [-2, 2]
direct = sorted(sp.solveset(sp.Abs(a1) + sp.Abs(a2) - S0, k, domain=sp.S.Reals))
assert direct == [-2, 2], direct
print(f'넓이 식 |-4-8k|+|4-4k|=24의 해: {sols} (배치별 후보 {[(s, str(v[0]), v[1]) for s, v in cand.items()]}) OK')

# ---------- (가): 감소 → 구간마다 적분값의 범위 ----------
W1, W2 = XS[1] - XS[0], XS[2] - XS[1]
def bounds(kv, strict=True):
    """f 감소 ⇒ [p,q]에서 f(q) ≤ f ≤ f(p). 끝값이 다르고 f가 연속이므로 실제로는 등호 없이 성립. (왼쪽 구간 통과, 오른쪽 구간 통과)"""
    fv = {t: -t + kv for t in XS}
    r1 = (W1*fv[XS[1]], W1*fv[XS[0]]); r2 = (W2*fv[XS[2]], W2*fv[XS[1]])
    if strict: return (r1[0] < P1 < r1[1], r2[0] < P2 < r2[1])
    return (r1[0] <= P1 <= r1[1], r2[0] <= P2 <= r2[1])
assert bounds(-2, strict=False) == (True, False) and bounds(2) == (True, True)   # k=-2는 오른쪽 구간에서 탈락(등호를 넣어도), 왼쪽 범위는 통과
assert 4*(-1 + (-2)) == -12 < P2                                          # k=-2: ∫_1^5 f ≤ 4 f(1) = -12 < -8
rngL = sp.solve([8*(k - 1) < P1, P1 < 8*(k + 7)], k); rngR = sp.solve([4*(k - 5) < P2, P2 < 4*(k - 1)], k)
assert rngL.as_set() == sp.Interval.open(-R(9, 2), R(7, 2)) and rngR.as_set() == sp.Interval.open(-1, 3), (rngL, rngR)
K0 = [v for v in sols if all(bounds(v))]; assert K0 == [2]
K0 = K0[0]; ans = K0
assert CH[it['ans'] - 1] == ans
print(f'(가): 왼쪽 구간 -9/2<k<7/2, 오른쪽 구간 -1<k<3 → k={K0} OK')

# ---------- 함수의 예(구간별 다항식) ----------
def build(kv, pieces):
    """pieces: [(왼쪽 끝, 오른쪽 끝, g식)] — g=f+x-k. f=g-x+k."""
    return [(sp.sympify(a), sp.sympify(b), sp.expand(gx - x + kv), sp.expand(gx)) for a, b, gx in pieces]
def check_fn(PCS, kv):
    for (a, b, f1, g1), (a_, b_, f2, g2) in zip(PCS, PCS[1:]):            # 이음점에서 값·미분계수 일치(미분가능)
        assert b == a_ and f1.subs(x, b) == f2.subs(x, b) and sp.diff(f1, x).subs(x, b) == sp.diff(f2, x).subs(x, b), b
    decr = True
    for a, b, fx, gx in PCS:                                              # f'≤0 (조각마다 f'의 최댓값)
        d = sp.diff(fx, x)
        if not (a.is_finite and b.is_finite): assert sp.degree(d, x) <= 0
        crit = [c for c in sp.real_roots(sp.Poly(sp.diff(d, x), x)) if (a < c) and (c < b)] if sp.degree(d, x) > 1 else []
        pts = crit + [e for e in (a, b) if e.is_finite]
        if any(d.subs(x, p_) > 0 for p_ in pts): decr = False
    zeros = set()                                                         # g=0의 실근이 정확히 교점 셋
    for a, b, fx, gx in PCS:
        assert gx != 0
        for r_ in sp.real_roots(sp.Poly(gx, x)):
            if (a <= r_) and (r_ <= b): zeros.add(sp.nsimplify(r_))
    assert zeros == set(XS), zeros
    def integ(idx, lo, hi):
        return sum(sp.integrate(pc[idx], (x, sp.Max(pc[0], lo), sp.Min(pc[1], hi))) for pc in PCS if pc[0] < hi and pc[1] > lo)
    I1, I2 = integ(2, XS[0], XS[1]), integ(2, XS[1], XS[2])
    G1, G2 = integ(3, XS[0], XS[1]), integ(3, XS[1], XS[2])               # 구간 안에 근이 없으므로 |적분|=넓이
    for t in XS: assert all(fx.subs(x, t) == -t + kv for a, b, fx, gx in PCS if (a <= t) and (t <= b))
    return decr, I1, I2, G1, G2
lam = R(60, 77)
gA = -lam*(14*(x + 7) - R(15, 2)*(x + 7)**2)                              # [-7,-6]
gB = -lam*((1 - x) - R(1, 2))                                             # [-6,0] (기울기 λ<1)
gC = -lam*(1 - x)**2/2                                                    # [0,1] (x=1에서 접함)
mm = R(144, 73)
gD = -mm*(10*(x - 1)**2 - 7*(x - 1)**3)/3                                 # [1,2] (x=1에서 접함)
gE = -mm*(5 - x)/3                                                        # [2,5] (기울기 m/3<1)
gLL = sp.diff(gA, x).subs(x, -7)*(x + 7); gRR = sp.diff(gE, x).subs(x, 5)*(x - 5)
PCS = build(K0, [(-sp.oo, -7, gLL), (-7, -6, gA), (-6, 0, gB), (0, 1, gC), (1, 2, gD), (2, 5, gE), (5, sp.oo, gRR)])
decr, I1, I2, G1, G2 = check_fn(PCS, K0)
assert decr and (I1, I2) == (P1, P2) and (G1, G2) == (-20, -4) and abs(G1) + abs(G2) == S0
assert sp.diff(PCS[3][2], x).subs(x, 1) == -1                             # x=1에서 직선에 접함
print('k=2인 예: 구간별 다항식 f(미분가능, f\'≤0, 교점 -7·1·5뿐, ∫=20·-8, 넓이 24, 두 부분 20·4 — 곡선이 아래) 존재 OK')

# ---------- 선지 · 오답 ----------
assert len(set(CH)) == 5 and {CH[i + 1] - CH[i] for i in range(4)} == {1} and it['ans'] == 5        # 오름차순, 공차 1, 정답 ⑤
inrange = lambda kv: all(bounds(kv))
w_naive = cand[(1, 1)][0]                                                 # -2: (가)로 거르지 않음 / 한 번에 적분
naive = sp.solve(sp.Eq((P1 + P2) - sp.integrate(line, (x, XS[0], XS[2])), S0), k)
assert naive == [-2] == [w_naive]
a2tri = sp.expand(P2 - (abs(sp.integrate(-x, (x, XS[1], XS[2]))) + W2*k))  # 0: 오른쪽 구간의 직선 아래를 '넓이' 12로 넣음
st = sorted(sp.solveset(sp.Abs(a1) + sp.Abs(a2tri) - S0, k, domain=sp.S.Reals)); assert st == [-2, 0]
w_tri = [v for v in st if inrange(v)]; assert w_tri == [0]
eq_ = [v for v in sp.solve(sp.Eq(a1, -a2), k) + sp.solve(sp.Eq(a1, a2), k) if inrange(v)]; assert eq_ == [0]   # 두 넓이가 같다고 둠
hf = [v for v in sp.solve(sp.Eq(a1, R(S0, 2)), k) + sp.solve(sp.Eq(a1, -R(S0, 2)), k)]; assert sorted(hf) == [-2, 1]
w_half = [v for v in hf if inrange(v)]; assert w_half == [1] and a2.subs(k, 1) == 0
w_end = sp.Integer(-1)                                                    # -1: 범위 -1≤k≤3의 끝값
assert [w_naive, w_tri[0], w_half[0], w_end] == [-2, 0, 1, -1] == [int(v) for v in it['wrongs']]
for w in it['wrongs']: assert sp.Integer(w) in CH and sp.Integer(w) != ans
assert set(CH) == {ans, -2, 0, 1, -1}
assert cand[(-1, 1)][0] not in CH and cand[(1, -1)][0] not in CH          # 엇갈린 두 배치의 후보 4, -8은 선지 밖
nums = {int(n) for n in re.findall(r'-?\d+', re.sub(r"\\[a-zA-Z]+|&[a-z]+;|<[^>]+>|\^\d", ' ', full))}
assert nums == {-7, 1, 5, 20, -8, 24, 3, 0}, nums
assert ans not in nums and ans != 10
print('정답이 본문의 수·원문 답과 같지 않음 OK')
print('정답 = ⑤, 선지 등차(공차 1, 오름차순), 오답 -2(한 번에 적분·(가) 미확인)·0(직선 아래를 넓이로/두 넓이 같음)·1(넓이 반씩)·-1(범위 끝값) 선지 안 OK')
left = [c for c in CH if inrange(c)]
print(f'(가)의 범위만 쓰면 남는 선지 {left} (셋 이상)')
assert left == [0, 1, 2]
assert [c for c in CH if abs(a1.subs(k, c)) + abs(a2.subs(k, c)) == S0] == [-2, 2]   # 넓이 식만 쓰면 둘

# ---------- 조건 빼 보기 ----------
gL2 = R(9, 256)*(x + 7)*(x - 1)**2; gR2 = R(9, 16)*(x - 1)**2*(5 - x)    # k=-2, 두 구간 모두 위(넓이 12, 12)
PC2 = build(-2, [(-sp.oo, -7, sp.diff(gL2, x).subs(x, -7)*(x + 7)), (-7, 1, gL2), (1, 5, gR2), (5, sp.oo, sp.diff(gR2, x).subs(x, 5)*(x - 5))])
decr2, J1, J2, H1, H2 = check_fn(PC2, -2)
assert (J1, J2) == (P1, P2) and (H1, H2) == (12, 12) and not decr2
print('ABLATION 18 (가): 필요(빼면 k=-2인 미분가능한 함수도 조건을 만족시켜 k가 -2, 2 둘 — 그 예는 감소하지 않음)')
ineq = sp.solveset(sp.Abs(a1) + sp.Abs(a2) <= S0, k, domain=sp.S.Reals)
assert ineq == sp.Interval(-2, 2)
both = ineq.intersect(sp.Interval.open(-1, 3)); assert both == sp.Interval.Lopen(-1, 2)
print(f'ABLATION 18 (나) 교점 3개: 필요(빼면 넓이 조건이 |4+8k|+|4-4k|≤24가 되어 (가)와 함께도 k의 범위 {both}만 남고 값이 정해지지 않음)')
print('ABLATION 18 (나) x좌표 -7, 1, 5: 필요(빼면 교점의 위치를 알 수 없어 넓이를 정적분으로 나타낼 수 없음)')
def answers(p1, p2, s0):
    b1 = p1 - (24 + 8*k); b2 = p2 - (-12 + 4*k); out = []
    for kv in sp.solveset(sp.Abs(b1) + sp.Abs(b2) - s0, k, domain=sp.S.Reals):
        if 8*(kv - 1) < p1 < 8*(kv + 7) and 4*(kv - 5) < p2 < 4*(kv - 1) and b1.subs(k, kv) != 0 and b2.subs(k, kv) != 0: out.append(kv)
    return out
assert answers(P1, P2, S0) == [2]
for nm, alt in (('∫_{-7}^{1} f=20', (26, P2, S0)), ('∫_{1}^{5} f=-8', (P1, -2, S0)), ('넓이 24', (P1, P2, 18))):
    r_ = answers(*alt); assert r_ != [2], (nm, r_)
    print(f'ABLATION 18 (다) {nm}: 필요(값을 {alt}로 바꾸면 k={[str(v) for v in r_]})')
assert abs(a1.subs(k, 0)) + abs(a2.subs(k, 0)) != S0
print('ABLATION 18 직선의 k(문자): 필요(원문처럼 y=-x로 두면 |−4|+|4|=8≠24라 조건을 만족시키는 함수가 없음)')

# ---------- 원문 설정 줄 시험(②형: 불통이어야 함) ----------
assert sp.solve(a1, k) == [-R(1, 2)] and sp.solve(a2, k) == [1]           # 두 차의 부호가 바뀌는 k가 서로 다름
assert abs(a1.subs(k, K0)) != abs(a2.subs(k, K0)) and len(sols) == 2
print('원문 설정 줄(대칭 + 적분값과 삼각형 넓이의 수 비교): 부호가 k에 따라 달라 불통 · 원리 줄만으로는 k=-2, 2 둘이 남음 OK')

# ---------- 문장 길이 ----------
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
Lo = len(plain(F.I['J47'][0])); Lm = len(plain(full))
print(f'문장 길이: 원문 {Lo}자, 변형 {Lm}자')
assert Lm >= 0.9*Lo, (Lo, Lm)

# ---------- 원문 · 인쇄 N제 골격 ----------
import dupcheck as DC
sk = lambda s_: set(DC.shingles(DC.skel(DC.norm(s_))))
A_ = sk(full); B2 = sk(F.I['J47'][0])
jd = len(A_ & B2) / len(A_ | B2)
print(f'원문 골격 유사도 {jd:.2f} (관문 0.60 미만)')
assert jd < 0.60
md = open('/home/user/Finale/output/N제/미적분1_기말_N제_07_정적분의활용.md').read()
sec = md.split('## J47 (부교재', 1)[1].split('\n## ', 1)[0]
nje = re.findall(r'\*\*(2\d\d)\.\*\*(.*?)(?=\n\n\*\*2\d\d\.\*\*|\Z)', sec, re.S)
assert [n for n, _ in nje] == [str(v) for v in range(275, 280)], [n for n, _ in nje]
for n, body in nje:
    C_ = sk(body); j2 = len(A_ & C_) / len(A_ | C_)
    print(f'  N제 {n}: 골격 {j2:.2f}')
    assert j2 < 0.60
    assert '-x+k' not in body and '상수 \\(k\\)' not in body             # 직선을 문자로 움직인 문항 없음
print('인쇄 N제 J47(275–279): 모두 기함수·점대칭 유지, 직선을 문자 k로 움직인 문항 없음 OK')
print('ALL OK')
