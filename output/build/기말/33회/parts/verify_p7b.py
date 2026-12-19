# -*- coding: utf-8 -*-
# 33회 서답형2 후보 AS2 검증 · author='claude'
# 세 답 · 유일성(구간별 부호 전수) · 원문 I70 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식 · N제·다른 회차 대조
# 실행: 33회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re
from itertools import product
x, t = sp.symbols('x t', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; cd = S2['cond'][0][1]; af = S2['after']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + cd + af + ''.join(subs)
assert r"\(n-1\le x&lt;n\)일 때, \(|f(x)|=|12(x-n+1)(x-n)|\)이다. (단, \(n\)은 자연수이다.)" == cd
assert r"열린구간 \((1,\,4)\)에서 정의된 함수 \[g(x)=\int_1^x f(t)\,dt-\int_x^4 f(t)\,dt\] 가 \(x=3\)에서 최솟값 \(-2\)를 가질 때" in af
assert r"g'\!\left(\dfrac52\right)" in subs[0] and r"\int_1^4 f(x)\,dx" in subs[1] and r"\int_{\frac32}^3 f(x)\,dx" in subs[2]

class Model:
    """구간 (a, b), 정수 사이 구간마다 f = s*|k(x-n+1)(x-n)| (연속이고 구간 안에서 0이 아니므로 부호 일정). g = ∫_a^x f - ∫_x^b f"""
    def __init__(self, k, a, b, signs):
        self.k, self.a, self.b, self.s = k, a, b, signs; assert len(signs) == b - a
    def piece(self, n):                     # n-1 <= x < n 에서의 f (n = a+1, ..., b)
        return self.s[n - self.a - 1] * (-self.k) * (x - n + 1) * (x - n)      # -(x-n+1)(x-n) >= 0
    def Fint(self, lo, hi):                 # ∫_lo^hi f
        tot = 0
        for n in range(self.a + 1, self.b + 1):
            l_, h_ = max(lo, n - 1), min(hi, n)
            if l_ < h_: tot += sp.integrate(self.piece(n), (x, l_, h_))
        return tot
    def g(self, v): return self.Fint(self.a, v) - self.Fint(v, self.b)
    def f(self, v):
        n = int(sp.floor(v)) + 1; return self.piece(n).subs(x, v)
    def min_at(self, p):
        """열린구간 (a,b)에서 x=p 가 최솟값을 주는가: 구간마다 g'=2f 가 0이 아니라 단조 → 정수점(끝은 극한)만 비교. 표본으로도 확인"""
        gp = self.g(p)
        ok = all(self.g(q) >= gp for q in range(self.a, self.b + 1))
        samp = all(self.g(self.a + R(i, 24)) >= gp for i in range(1, 24 * (self.b - self.a)))
        assert ok == samp, (self.s, p)
        return ok
def cands(k, a, b, p, val=None, need_min=True):
    out = []
    for s in product((1, -1), repeat=b - a):
        m = Model(k, a, b, s)
        if need_min and not m.min_at(p): continue
        if val is not None and m.g(p) != val: continue
        out.append(m)
    return out

# 연속이면 구간 안에서 부호 일정: |f|>0 (열린 구간 안) 확인
assert sp.solve(12 * (x - 1) * (x - 2), x) == [1, 2] and sp.integrate(12 * x * (1 - x), (x, 0, 1)) == 2
C = cands(12, 1, 4, 3, -2); assert len(C) == 1 and C[0].s == (1, -1, 1), [m.s for m in C]
M = C[0]
# g'(x)=2f(x) (정의에서 직접 미분)
for n in (2, 3, 4):
    Fx = sum(sp.integrate(M.piece(q), (x, q - 1, q)) for q in range(2, n)) + sp.integrate(M.piece(n).subs(x, t), (t, n - 1, x))
    gx = sp.expand(2 * Fx - M.Fint(1, 4)); assert sp.expand(sp.diff(gx, x) - 2 * M.piece(n)) == 0
    assert gx.subs(x, n) == M.g(n)
A = [2 * M.f(R(5, 2)), M.Fint(1, 4), M.Fint(R(3, 2), 3)]
assert A == [-6, 2, -1], A
assert [M.g(q) for q in (1, 2, 3, 4)] == [-2, 2, -2, 2]            # x→1+ 에서 -2 로 다가가지만 값이 닿지 않음(열린구간)
assert all(M.g(1 + R(i, 50)) > -2 for i in range(1, 50))
got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == A
print("S2 OK: 부호 배열 8가지 가운데 (1,2)+, (2,3)-, (3,4)+ 하나 — (1) g'(5/2)=-6 (2) 2 (3) -1")

# ---- 원문 I70 직접 풀이: -1/2 (②)
bo, cho, anso, _ = F.I['I70']
assert anso == '②' and cho[1] == r'-\dfrac12' and '6(x-n+1)(x-n)' in bo and r'x=2\)에서 최솟값 \(0\)' in bo
Co = cands(6, 0, 4, 2, 0); assert len(Co) == 1 and Co[0].s == (1, -1, 1, -1) and Co[0].Fint(R(1, 2), 4) == R(-1, 2)
print('I70 원문 OK: (+,-,+,-), -1/2 (②)')

# ---- 설계 근거: 구간 수 3–6, 최소인 점·값 하나로 배열이 하나인 경우 가운데 두 조건이 모두 일하는 것
good = []
for Ln in (3, 4, 5, 6):
    for p in range(1, Ln):
        vs = {}
        for s in product((1, -1), repeat=Ln):
            Fk = [0]
            for a_ in s: Fk.append(Fk[-1] + a_)
            gk = [2 * v - Fk[-1] for v in Fk]
            if gk[p] == min(gk): vs.setdefault(gk[p], []).append(s)
        for v_, lst in vs.items():
            if len(lst) == 1:
                n_val = sum(1 for s in product((1, -1), repeat=Ln) if 2 * sum(s[:p]) - sum(s) == v_)
                if n_val > 1: good.append((Ln, p, v_, lst[0]))
assert good == [(3, 1, -1, (-1, 1, -1)), (3, 2, -1, (1, -1, 1)), (4, 2, 0, (1, -1, 1, -1))], good
print('설계 근거 OK: 두 조건이 모두 일하며 배열이 하나인 경우는 구간 셋(이 문항과 거울상)과 원문뿐')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d|\\dfrac\d\d|\\frac\d\d', '', txt))}
print('본문 수(지수·분수 제외, 부호 뗌):', sorted(BODY))
assert BODY == {1, 2, 3, 4, 12}, BODY
assert len(set(got)) == 3 and -6 not in BODY and 6 not in BODY
assert '-2' in af and r'\(2\)' not in txt.replace(r'\(-2\)', '')        # (2)의 답 2 는 본문에 -2 로만 있음
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
c1 = cands(12, 1, 4, 3); assert sorted(m.s for m in c1) == [(-1, -1, 1), (1, -1, 1)] and {m.Fint(1, 4) for m in c1} == {2, -2}
abl("최솟값의 값 '-2'", '필요(빼면 배열 둘, (2)가 2 또는 -2)')
c2 = cands(12, 1, 4, 3, -2, need_min=False); assert sorted(m.s for m in c2) == [(-1, -1, -1), (-1, 1, 1), (1, -1, 1)]
assert len({(2 * m.f(R(5, 2)), m.Fint(1, 4)) for m in c2}) == 3
abl("'x=3에서 최솟값'(g(3)=-2만 남김)", '필요(배열 셋, (1)·(2)가 정해지지 않음)')
assert cands(6, 1, 4, 3, -2) == [] and [m.s for m in cands(24, 1, 4, 3, -4)] == [(1, -1, 1)] and cands(24, 1, 4, 3, -2) == []
abl('계수 12', '필요(6 또는 24이면 조건을 만족시키는 함수가 없음)')
c4 = cands(12, 1, 4, 2, -2); assert [m.s for m in c4] != [(1, -1, 1)]
abl("최소인 점 'x=3'", f'필요(x=2이면 배열 {[m.s for m in c4]})')
# 연속을 빼면: 구간 안 x=3/2, 7/2 에서 부호를 바꾼 함수도 조건을 만족시키고 (2)가 -2, (3)이 -3
pc = [(1, R(3, 2), 1, 2), (R(3, 2), 2, -1, 2), (2, 3, -1, 3), (3, R(7, 2), 1, 4), (R(7, 2), 4, -1, 4)]
fn_ = lambda n: -12 * (x - n + 1) * (x - n)
def Fd(lo, hi): return sum(s_ * sp.integrate(fn_(n), (x, max(lo, l_), min(hi, h_))) for l_, h_, s_, n in pc if max(lo, l_) < min(hi, h_))
gd = lambda v: Fd(1, v) - Fd(v, 4)
assert gd(3) == -2 and all(gd(1 + R(i, 40)) >= -2 for i in range(1, 120)) and Fd(1, 4) == -2 != A[1] and Fd(R(3, 2), 3) == -3 != A[2]
abl("'연속'", '필요(없으면 구간 안에서 부호가 바뀌는 함수도 조건을 만족시켜 (2)가 -2, (3)이 -3 등으로 달라짐)')

# ---- 오답 경로 값
W = S2['wrong']
assert M.f(R(5, 2)) == -3 and -2 * M.f(R(5, 2)) == 6
Mn = Model(12, 1, 4, (-1, -1, 1)); assert Mn.Fint(R(3, 2), 3) == -3
Mp = Model(12, 1, 4, (1, 1, 1)); assert Mp.Fint(R(3, 2), 3) == 3 and Mp.Fint(1, 4) == 6 and Mn.Fint(1, 4) == -2 and 0 + M.Fint(2, 4) == 0 and M.Fint(1, 2) == 2
for w in [r'보아 \(-3\)', r'읽어 \(6\)', r'보아 \(0\)', r'더해 \(6\)', r'음으로 보아 \(-2\)', r'두고 \(0\)', r'음으로 보아 \(-3\)', r'더해 \(3\)', r'계산해 \(0\)']:
    assert w in W, w
assert A[0] not in (-3, 6, 0) and A[1] not in (6, -2, 0) and A[2] not in (-3, 3, 0)
print('오답 OK: (1) -3, 6, 0 · (2) 6, -2, 0 · (3) -3, 3, 0')
print("기록: g'=f 로 보면 (1)만 틀림(-3) · (2)는 절댓값 그대로면 6, 첫 구간의 정적분 2 에서 멈춘 답은 값이 같아 맞음")

# ---- 우회로: 한 조건만으로는 정해지지 않음(위 빼 보기) · 원문 답 -1/2 와 다름 · 원문 배열을 그대로 쓰면
assert R(-1, 2) not in A
Mo = Model(12, 1, 4, (-1, 1, -1)); assert Mo.Fint(1, 4) == -2 and not Mo.min_at(3)
print('우회로: 원문의 (2,3)+, (3,4)- 배열을 옮겨 쓰면 x=3에서 최소가 아님 · 조건 하나만으로는 배열이 둘·셋')

# ---- 형식·배점
assert len(S2['subs']) == 3 and len(S2['ans']) == 3 and len(S2['sol']) == 3 and len(S2['cond']) == 1 and S2['cond'][0][0] == ''
assert [q_[1] for q_ in S2['subs']] == ['3점, 답만 적으시오.', '4점, 답만 적으시오.', '3점, 답만 적으시오.']
pts = [int(v_) for line_ in S2['rubric'] for v_ in re.findall(r'\[(\d)점\]', line_)]
assert pts == [3, 4, 3] and sum(pts) == 10, pts
assert S2['level'] == '중상' and S2['db_ref'] == 'I70 후보_순위 1' and S2['key'] == 'I70' and S2['bunseok'] is False and S2['cand'] == 'AS2'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '접선', '넓이', '개수', '만나', '교점', '수직선', '부등식', '실근', '극값', '극소', 'begin{cases}', '<img', 'f(x+', 'f(x-']:
    assert bad_w not in txt, bad_w
flds = [bd, cd, af] + subs + S2['rubric'] + S2['sol'] + [S2['fast'], S2['wrong'], S2['note'], S2['var']] + S2['ans'] + list(S2['core'].values())
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', fld, re.S): assert '<' not in mm and '>' not in mm, mm
assert '<div' not in bd + af and 'style=' not in bd + af and '\n' not in bd + af
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|부호|배열", l_) for l_ in head), head

# ---- 인쇄 N제 I70 절·다른 회차 대조
nje = ''
for fn in sorted(os.listdir('/home/user/Finale/output/N제')):
    if re.fullmatch(r'미적분1_기말_N제_0.*\.md', fn):
        sec = False
        for ln in open(os.path.join('/home/user/Finale/output/N제', fn)).read().splitlines():
            if ln.startswith('## '): sec = ln.startswith('## I70')
            elif sec: nje += ln + '\n'
assert len(nje) > 500 and '6(x-n+1)(x-n)' in nje
for bad_k in ['12(x-n+1)', r'\int_1^x f(t)', r'(1,\,4)', r'최솟값 \(-2\)', r"g'\!", r'\int_{\frac32}^3']:
    assert bad_k not in nje, bad_k
print('인쇄 N제 I70 절 대조 OK: 계수(12)·구간((1,4), 아래끝 1)·최솟값(x=3, -2)·묻는 값이 모두 다름')
KEYS = [r'\int_1^x f(t)\,dt-\int_x^4 f(t)\,dt', r'x=3\)에서 최솟값 \(-2\)']
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '33회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert not any(k_ in open(os.path.join(pd, fn)).read() for k_ in KEYS), (r_, fn)
print('다른 회차 대조 OK: 같은 g 정의·같은 최솟값 조건 없음(계수 12는 1회 16번과 같으나 구간 (0,6)·조건이 다름)')
print('ALL OK')
