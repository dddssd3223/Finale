# -*- coding: utf-8 -*-
# A18 2판 (21회 18번 후보, 원문 M35, db_ref 'M35 킬러 설계A') 검증
# 원문 풀이 · a 전수 조사(정확 계산 + 촘촘한 격자) · 정답 유일 · 선지 등차 · 갈래별 값
# · 우회로 다섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M35' and it['ans'] == 2 and it['db_ref'] == 'M35 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '개수', '실근', r'\sum', 'Σ', '최솟값', '|f', '수직선', '속도'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?') and r'f(x)=4x^3-4x^2-55x+28' in it['body'] and r'\(g(-a)\)' in it['body']
assert r't+\dfrac12' in it['body'] and it['cond'][0][1] == r"\(g(a)=0\)"
assert r'g\left(a-\dfrac52\right)=f\left(a-\dfrac52\right)' in it['cond'][1][1]

# ---------- 공통: 길이 L인 구간의 최댓값 (정확 계산) ----------
def make(fx, L):
    cps = sp.real_roots(sp.Poly(sp.diff(fx, x), x)); fv = lambda t: fx.subs(x, t)
    def g(u):
        vals = [fv(u), fv(u + L)] + [fv(c) for c in cps if u <= c <= u + L]
        return max(vals)
    def kind(u):   # 최댓값을 주는 자리: 'L'(왼쪽 끝) 'R'(오른쪽 끝) 'P'(안쪽 극대점)
        vals = {'L': fv(u), 'R': fv(u + L)}
        for c in cps:
            if u < c < u + L: vals['P'] = fv(c)
        m = max(vals.values()); return ''.join(k for k, v in vals.items() if v == m)
    return fv, g, kind, cps

# ---------- 원문 M35 ----------
fo = x**3/7 - x**2
fvo, go, _, cpo = make(fo, 3)
assert cpo == [0, R(14, 3)]
ts = [R(i, 60) for i in range(0, 301)]
vals = [go(t) for t in ts]
Mo, mo = max(vals), min(vals)
assert Mo == go(5) == R(64, 7) and mo == go(3) == R(-36, 7) and Mo + mo == 4
assert sp.solve(sp.Eq(fo.subs(x, x), fo.subs(x, x + 3)), x) and fvo(3) == fvo(6)
assert F.I['M35'][2] == '④' and F.I['M35'][1][3] == '4'
print('원문 M35: 최대 g(5)=64/7, 최소 g(3)=-36/7, 합 4 (④) OK')

# ---------- 변형 ----------
L = R(1, 2); D = R(5, 2)
fx = 4*x**3 - 4*x**2 - 55*x + 28
fv, g, kind, cps = make(fx, L)
assert sp.expand(fx - (2*x + 7)*(2*x - 1)*(x - 4)) == 0
assert sp.expand(sp.diff(fx, x) - (6*x + 11)*(2*x - 5)) == 0 and cps == [R(-11, 6), R(5, 2)]
P, Mx = R(-11, 6), fv(R(-11, 6)); assert Mx == R(2450, 27)

def solve_ga(fx_, L_, v=0):
    """g(a)=v의 해 전부(정확): 최댓값 후보(왼쪽 끝 · 오른쪽 끝 · 극대점)마다 방정식을 풀고 다시 대입"""
    fv_, g_, _, cps_ = make(fx_, L_); a = sp.Symbol('a', real=True); out = set()
    for e in (fx_.subs(x, a) - v, fx_.subs(x, a + L_) - v):
        for r in sp.Poly(sp.expand(e), a).real_roots():
            if g_(r) == v: out.add(r)
    for c in cps_:
        if fv_(c) == v:   # 극대점이 구간 안이고 끝값이 넘지 않으면 구간 전체가 해가 됨 → 여기서는 생기지 않음을 확인
            raise AssertionError('극값이 v와 같음')
    return sorted(out, key=lambda z: float(z))
GA = solve_ga(fx, L)
assert GA == [-4, R(1, 2), R(7, 2)], GA
grid = [R(i, 240) for i in range(-240*9, 240*9)]
assert [t for t in grid if g(t) == 0] == GA                                # 격자로도 셋뿐
NA = [a for a in GA if g(a - D) == fv(a - D)]
assert NA == [R(7, 2)]
aA = NA[0]; ansv = g(-aA)
assert kind(-aA) == 'R' and ansv == fv(-3) == 49
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0   # 오름차순 등차
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
inter = {4, 55, 28, R(1, 2), 0, R(5, 2), Mx, 90, 88, -27, -50, -650, -882, P}
for a in GA:
    inter |= {fv(a - D), fv(a - D + L), fv(a), fv(a + L)}
assert ansv not in inter
ns5 = {}; exec(open(os.path.join(HERE, 'p5.py')).read(), ns5)
assert not set(it['choices']) & set(ns5['ITEMS'][17]['choices'])
print('정답 유일: a =', aA, '→ g(-a) =', ansv, '(선지', it['ans'], ')')

# ---------- 갈래별 판정 · 값 ----------
assert kind(R(-4) - D) == 'R'                                               # a=-4: 오르막, 오른쪽 끝이 최대
assert kind(R(1, 2) - D) == 'P' and fv(-2) == 90 and fv(R(-3, 2)) == 88 and fv(-2) > fv(R(-3, 2)) and Mx > 90   # 끝값만 보면 통과처럼 보임
assert kind(R(7, 2) - D) == 'L'
br = {a: g(-a) for a in GA}
assert br == {-4: 64, R(1, 2): 54, R(7, 2): 49}
assert CH.index(br[-4]) == 4 and CH.index(br[R(1, 2)]) == 2 and CH.index(br[R(7, 2)]) == 1
assert [r for r in (R(-7, 2), R(1, 2), 4) if g(r) == fv(r) == 0] == [R(1, 2)]   # g(a)=f(a)로 읽으면 a=1/2만 남음(먼저 잡히는 갈래)
print('갈래: a=1/2(먼저 잡힘, 극대점 포함이 버림) → ③ / a=-4(오르막이 버림) → ⑤ / a=7/2 정답 ② · ①④ 채움')

# ---------- 우회로 다섯 ----------
u = sp.Symbol('u', real=True)
cr = [c for c in sp.solve(sp.expand(fx.subs(x, u) - fx.subs(x, u + L)), u)]
ust = max(cr, key=lambda c: float(c)); assert sp.simplify(ust - (R(1, 12) + sp.sqrt(673)/12)) == 0
lo, hi = P + D, ust + D                                                    # (나)만: lo <= a <= hi
NAset = [t for t in grid if g(t - D) == fv(t - D)]
assert min(NAset) == lo and float(max(NAset)) <= float(hi) < float(max(NAset)) + 1/240
# ① 정수 짐작
ints = [n for n in range(-10, 11) if lo <= n <= hi]; assert ints == [1, 2, 3, 4]
assert [g(-sp.Integer(n)) for n in ints] == [75, Mx, 78, 0] and not set(g(-sp.Integer(n)) for n in ints) & set(CH)
# ② 범위 논법
gv = [g(-t) for t in NAset]; lo_v, hi_v = min(gv), max(gv)
inr = [c for c in CH if lo_v <= c <= hi_v]; assert len(inr) == 5
# ③ 구간 끝 일치
assert g(-lo) == R(1666, 27) and g(-lo) not in CH
endv = max(fv(-hi), fv(-hi + L)); assert not sp.nsimplify(sp.N(endv, 50)).is_Integer
# ④ 선지 소거: 다섯 값 모두 (나)의 범위 안 어떤 a에서 나온다(중간값 정리, 격자에서 양쪽 값 확인)
for c in CH:
    assert any(gv[i] <= c <= gv[i + 1] or gv[i] >= c >= gv[i + 1] for i in range(len(gv) - 1)), c
# ⑤ 선지 역대입: g(-a)=v는 경우 나눔 + 삼차방정식 f(x)=v. 채움 값은 유리근이 없다
for c in (44, 59):
    assert not [r for r in sp.Poly(fx - c, x).real_roots() if r.is_Rational], c
for c, r0 in ((49, -3), (54, R(-1, 2)), (64, R(9, 2))):
    assert fv(r0) == c
assert sorted(g(-a) for a in GA) == [49, 54, 64]                            # (가)만이면 셋
print('우회로: 정수 짐작 1..4 → 선지 없음 / 범위 논법 선지 다섯 / 구간 끝 1666/27·무리수 / 선지 소거 불가 / 역대입은 삼차방정식(채움 값 유리근 없음) / (가)만이면 셋')

# ---------- 조건 빼 보기 ----------
print('ABLATION 18 (가): 필요(빼면 2/3<=a<=4.745의 a마다 값이 다름, 예: a=1 →', g(-1), ', a=3 →', g(-3), ')')
print('ABLATION 18 (나): 필요(빼면 값이 셋', sorted(br.values()), ')')
assert [a for a in GA if g(a - 2) == fv(a - 2)] == [R(1, 2), R(7, 2)]
print('ABLATION 18 (나)의 5/2: 필요(2로 바꾸면 a=1/2, 7/2 둘 다 통과)')
for c0 in (27, 29, 20):
    fx2 = fx - 28 + c0
    assert not [r for r in sp.Poly(fx2, x).real_roots() if r.is_Rational]
print('ABLATION 18 상수항 28: 필요(27, 29, 20으로 바꾸면 f의 유리근이 없어 (가)의 구간이 유리수로 정해지지 않음)')
print('ALL OK')
