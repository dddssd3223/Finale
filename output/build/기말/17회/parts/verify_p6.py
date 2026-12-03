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
assert [c[0] for c in it['cond']] == ['가', '나'] and 'bogi' not in it  # 분담표: 상자 원문대로((가)(나))
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for s_ in (r"실수 전체의 집합에서 미분가능한 함수 \(f(x)\)", r"상수 \(k\)", r"\int_{-3}^{-1}f(x)\,dx=11", r"\int_{-1}^{7}f(x)\,dx=-1",
           r"직선 \(y=-x+k\)로 둘러싸인 부분의 넓이가 \(10\)", r"\(f(-1)\)의 값은?", r"\(f'(x)\le0\)",
           r"만나는 서로 다른 점의 개수는 \(3\)", r"\(x\)좌표는 \(-3\), \(-1\), \(7\)"):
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
for bad in ('k=4', 'k=2', '접', '아래쪽', '위쪽', '=5'):                 # core·머리 주석에 정답·풀이 요지 없음
    assert bad not in it['core']['new'] and bad not in head, bad
CH = [sp.Integer(v) for v in it['choices']]
XS = (-3, -1, 7); P1, P2, S0 = 11, -1, 10                               # 본문 수치

# ---------- 원문 J47 ----------
# 기함수·감소·교점 3개, f(3)=-3 → 교점 0, ±3. [0,3]에서 f+x의 부호 일정, ∫_0^3 f = -2
tri = sp.integrate(-x, (x, -3, 0)); assert tri == R(9, 2)
one = abs(2 - tri); assert one == R(5, 2)                                # 한 구간에서 곡선과 직선 사이
assert 2*one == 5 and 4*one == 10                                         # 직선과: 5, 역함수까지: 10
assert F.I['J47'][2] == '②' and F.I['J47'][1][1] == '10'
print('원문 J47: 한 구간 9/2-2=5/2, 직선과 5, 역함수까지 10 (②) OK')

# ---------- 변형: 넓이 식의 해 전수 ----------
line = -x + k
a1 = sp.expand(P1 - sp.integrate(line, (x, XS[0], XS[1])))               # ∫_{-3}^{-1} g
a2 = sp.expand(P2 - sp.integrate(line, (x, XS[1], XS[2])))               # ∫_{-1}^{7} g
assert a1 == 7 - 2*k and a2 == 23 - 8*k
cand = {}
for s1, s2 in itertools.product((1, -1), repeat=2):                      # 네 배치: 부호 (s1, s2)를 가정한 일차방정식
    kv = sp.solve(sp.Eq(s1*a1 + s2*a2, S0), k)
    assert len(kv) == 1
    A1, A2 = s1*a1.subs(k, kv[0]), s2*a2.subs(k, kv[0])
    cand[(s1, s2)] = (kv[0], A1 > 0 and A2 > 0)                           # 가정한 부호와 실제 부호가 맞는지
assert cand[(1, 1)] == (2, True) and cand[(-1, -1)] == (4, True)
assert cand[(1, -1)] == (R(13, 3), False) and cand[(-1, 1)] == (1, False)
sols = sorted(v for v, okk in cand.values() if okk)
assert sols == [2, 4]
# 절댓값 식을 직접 풀어 교차 확인
direct = sorted(sp.solveset(sp.Abs(a1) + sp.Abs(a2) - S0, k, domain=sp.S.Reals))
assert direct == [2, 4], direct
print(f'넓이 식 |7-2k|+|23-8k|=10의 해: {sols} (배치별 후보 {[(s, str(v[0]), v[1]) for s, v in cand.items()]}) OK')

# ---------- (가): 감소 → 적분값의 범위 ----------
def bounds_ok(kv, strict=True):
    """f 감소 ⇒ 구간 [p,q]에서 f(q) ≤ f ≤ f(p). 끝값이 다르고 f가 연속이므로 실제로는 양쪽 모두 등호 없이 성립."""
    fv = {t: -t + kv for t in XS}
    r1 = (2*fv[-1], 2*fv[-3]); r2 = (8*fv[7], 8*fv[-1])
    if strict: return r1[0] < P1 < r1[1] and r2[0] < P2 < r2[1]
    return r1[0] <= P1 <= r1[1] and r2[0] <= P2 <= r2[1]
assert not bounds_ok(2, strict=False) and bounds_ok(4)                   # k=2는 등호를 넣어도 탈락(경계에 걸리지 않음)
assert 2*(-(-3) + 2) == 10 < P1                                           # k=2: ∫_{-3}^{-1} f ≤ 2 f(-3) = 10 < 11
rng = sp.solve([2*(k + 1) < P1, P1 < 2*(k + 3), 8*(k - 7) < P2, P2 < 8*(k + 1)], k)
assert rng == sp.And(R(5, 2) < k, k < R(9, 2)), rng
K0 = [v for v in sols if bounds_ok(v)]; assert K0 == [4]
K0 = K0[0]; ans = -(-1) + K0
assert ans == 5 and CH[it['ans'] - 1] == ans
print(f'(가)에서 5/2<k<9/2 → k={K0}, f(-1)={ans} OK')

# ---------- k=4인 함수의 예(구간별 다항식, 미분가능·감소·교점 3개·정적분·넓이) ----------
def build(kv, pieces):
    """pieces: [(왼쪽 끝, 오른쪽 끝, g식)] — g=f+x-k. f=g-x+k."""
    return [(sp.sympify(a), sp.sympify(b), sp.expand(gx - x + kv), gx) for a, b, gx in pieces]
gL = -R(3, 4)*(x + 3)*(x + 1)**2                                          # [-3,-1]
gR = -R(45, 7168)*(x + 1)**2*(7 - x)*(8 - x)                              # [-1,7]
gLL = sp.diff(gL, x).subs(x, -3)*(x + 3)                                  # x<-3: 접선으로 잇기
gRR = sp.diff(gR, x).subs(x, 7)*(x - 7)                                   # x>7
PCS = build(K0, [(-sp.oo, -3, gLL), (-3, -1, gL), (-1, 7, gR), (7, sp.oo, gRR)])
def check_fn(PCS, kv, need_decr=True):
    # 이음점에서 값·미분계수 일치(미분가능)
    for (a, b, f1, g1), (a2_, b2_, f2, g2) in zip(PCS, PCS[1:]):
        assert f1.subs(x, b) == f2.subs(x, b) and sp.diff(f1, x).subs(x, b) == sp.diff(f2, x).subs(x, b)
    decr = True
    for a, b, fx, gx in PCS:                                              # f'≤0 (구간별 최댓값)
        d = sp.diff(fx, x); crit = [c for c in sp.real_roots(sp.diff(d, x)) if (a < c) and (c < b)] if sp.degree(d, x) > 0 else []
        pts = [c for c in crit] + [e for e in (a, b) if e.is_finite]
        vals = [d.subs(x, p_) for p_ in pts] if pts else [d]
        if sp.degree(d, x) > 0 and not all(e.is_finite for e in (a, b)): raise AssertionError('바깥 조각은 일차식이어야 함')
        if any(sp.simplify(v) > 0 for v in vals): decr = False
    # g=0의 실근이 정확히 -3, -1, 7
    zeros = set()
    for a, b, fx, gx in PCS:
        if gx == 0: raise AssertionError
        for r_ in sp.real_roots(gx):
            if (a <= r_) and (r_ <= b): zeros.add(sp.nsimplify(r_))
    assert zeros == {-3, -1, 7}, zeros
    I1 = sp.integrate(PCS[1][2], (x, -3, -1)); I2 = sp.integrate(PCS[2][2], (x, -1, 7))
    area = abs(sp.integrate(PCS[1][3], (x, -3, -1))) + abs(sp.integrate(PCS[2][3], (x, -1, 7)))   # 구간 안에 근이 없으므로 |적분|=넓이
    for t in XS:
        vv = [fx.subs(x, t) for a, b, fx, gx in PCS if (a <= t) and (t <= b)]
        assert all(v == -t + kv for v in vv)
    return decr, I1, I2, area
decr, I1, I2, area = check_fn(PCS, K0)
assert decr and (I1, I2, area) == (P1, P2, S0)
assert sp.integrate(PCS[1][3], (x, -3, -1)) == -1 and sp.integrate(PCS[2][3], (x, -1, 7)) == -9      # 두 부분의 넓이 1, 9 (곡선이 아래)
assert sp.diff(PCS[1][2], x).subs(x, -1) == -1                            # x=-1에서 직선에 접함
print('k=4인 예: 구간별 다항식 f(미분가능, f\'≤0, 교점 -3·-1·7뿐, ∫=11·-1, 넓이 10, 두 부분 1·9) 존재 OK')

# ---------- 선지 · 오답 ----------
assert len(set(CH)) == 5 and {CH[i + 1] - CH[i] for i in range(4)} == {1} and it['ans'] == 5        # 오름차순, 공차 1, 정답 ⑤
fm1 = lambda kv: -(-1) + kv
w3 = fm1(cand[(1, 1)][0])                                                 # 3: k=2를 (가)로 거르지 않음
naive = sp.solve(sp.Eq(sp.integrate(0*x, (x, 0, 1)) + (P1 + P2) - sp.integrate(line, (x, XS[0], XS[2])), S0), k)   # x=-1 무시, 한 번에 적분
assert naive == [2] and fm1(naive[0]) == w3
w2 = fm1(cand[(-1, 1)][0])                                                # 2: 왼쪽 아래·오른쪽 위(원문 배치) 가정 → k=1
assert a1.subs(k, 1) > 0                                                  # k=1이면 왼쪽 구간에서 실제로는 곡선이 위(가정과 어긋남)
w4 = K0                                                                   # 4: k를 답함
w1 = cand[(-1, 1)][0]                                                     # 1: 습관 배치의 k를 답함
assert [w3, w2, w4, w1] == [3, 2, 4, 1] == [int(v) for v in it['wrongs']]
for w in it['wrongs']: assert sp.Integer(w) in CH and sp.Integer(w) != ans
assert set(CH) == {ans, w1, w2, w3, w4}
assert fm1(cand[(1, -1)][0]) == R(16, 3)                                  # 왼쪽 위·오른쪽 아래 배치의 값은 정수가 아님(선지 밖, 범위에서 탈락)
nums = {int(n) for n in re.findall(r'-?\d+', re.sub(r"\\[a-zA-Z]+|&[a-z]+;|<[^>]+>|\^\d", ' ', full))}
assert nums == {-3, -1, 7, 11, 10, 3, 0}, nums
assert ans not in nums and ans != 10
print('정답이 본문의 수·원문 답과 같지 않음 OK')
print('정답 = ⑤ 5, 선지 등차(공차 1, 오름차순), 오답 3(k=2, (가) 미확인·한 번에 적분)·2(원문 배치 가정)·4(k를 답함)·1(습관 배치의 k) 선지 안 OK')
# (가)의 범위만으로 남는 선지(검토 참고): f(-1)=k+1, 5/2<k<9/2
left = [c for c in CH if R(5, 2) < c - 1 < R(9, 2)]
print(f'참고: (가)의 범위만 쓰면 남는 선지 {left} — 넓이 식 대입으로 가려야 함')
assert left == [4, 5] and abs(a1.subs(k, 3)) + abs(a2.subs(k, 3)) != S0

# ---------- 조건 빼 보기 ----------
# (가)를 뺌: k=2(두 구간 모두 곡선이 위)인 미분가능한 함수가 있음 → f(-1)이 3, 5 둘
gL2 = R(9, 4)*(x + 3)*(x + 1)**2; gR2 = R(21, 1024)*(x + 1)**2*(7 - x)
PC2 = build(2, [(-sp.oo, -3, sp.diff(gL2, x).subs(x, -3)*(x + 3)), (-3, -1, gL2), (-1, 7, gR2), (7, sp.oo, sp.diff(gR2, x).subs(x, 7)*(x - 7))])
decr2, J1, J2, ar2 = check_fn(PC2, 2)
assert (J1, J2, ar2) == (P1, P2, S0) and not decr2
print('ABLATION 18 (가): 필요(빼면 k=2인 미분가능한 함수도 조건을 만족시켜 f(-1)이 3, 5 둘 — 그 예는 감소하지 않음)')
# (나)의 '개수 3'을 뺌: 구간 안에서 부호가 바뀔 수 있어 |∫g| ≤ ∫|g| — 넓이 식이 부등식이 됨
ineq = sp.solveset(sp.Abs(a1) + sp.Abs(a2) <= S0, k, domain=sp.S.Reals)
assert ineq == sp.Interval(2, 4)
both = ineq.intersect(sp.Interval.open(R(5, 2), R(9, 2)))
assert both == sp.Interval.Lopen(R(5, 2), 4)
print(f'ABLATION 18 (나) 교점 3개: 필요(빼면 넓이 조건이 |7-2k|+|23-8k|≤10이 되어 (가)와 함께도 k의 범위 {both}만 남고 값이 정해지지 않음)')
# 세 교점의 x좌표를 뺌: 적분 구간과 교점이 맞지 않아 넓이 식을 세울 수 없음
print('ABLATION 18 (나) x좌표 -3, -1, 7: 필요(빼면 교점의 위치를 알 수 없어 넓이를 정적분으로 나타낼 수 없음)')
def answers(p1, p2, s0):
    b1 = p1 - (4 + 2*k); b2 = p2 - (-24 + 8*k)
    out = []
    for kv in sp.solveset(sp.Abs(b1) + sp.Abs(b2) - s0, k, domain=sp.S.Reals):
        if 2*(kv + 1) < p1 < 2*(kv + 3) and 8*(kv - 7) < p2 < 8*(kv + 1) and abs(b1.subs(k, kv)) > 0 and abs(b2.subs(k, kv)) > 0: out.append(kv + 1)
    return out
assert answers(P1, P2, S0) == [5]
for nm, alt in (('∫_{-3}^{-1} f=11', (12, P2, S0)), ('∫_{-1}^{7} f=-1', (P1, 7, S0)), ('넓이 10', (P1, P2, 12))):
    r_ = answers(*alt); assert r_ != [5], (nm, r_)
    print(f'ABLATION 18 {nm}: 필요(값을 {alt}로 바꾸면 f(-1)={[str(v) for v in r_]})')
# 직선의 k를 원문처럼 0으로 두면(직선 y=-x) 조건을 만족시키는 함수가 없음
assert abs(a1.subs(k, 0)) + abs(a2.subs(k, 0)) != S0
print('ABLATION 18 직선의 k(문자): 필요(원문처럼 y=-x로 두면 |7|+|23|=30≠10이라 조건을 만족시키는 함수가 없음)')

# ---------- 원문 설정 줄 시험(②형: 불통이어야 함) ----------
# 원문 줄: 대칭이라 한 구간만 보고, 적분값을 삼각형의 넓이(수)와 비교해 위아래를 정한다.
# 변형: 두 구간의 차 7-2k, 23-8k의 부호가 k에 따라 달라 수 비교로 정해지지 않고(부호가 바뀌는 k가 서로 다름), 두 구간의 넓이도 같지 않다
assert sp.solve(a1, k) == [R(7, 2)] and sp.solve(a2, k) == [R(23, 8)]
assert abs(a1.subs(k, K0)) != abs(a2.subs(k, K0))
# 원리 줄(구간마다 부호 일정)만으로는 해가 둘
assert len(sols) == 2
print('원문 설정 줄(대칭 + 적분값과 삼각형 넓이의 수 비교): 부호가 k에 따라 달라 불통 · 원리 줄만으로는 k=2, 4 둘이 남음 OK')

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
