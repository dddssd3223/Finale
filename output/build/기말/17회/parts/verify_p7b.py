# -*- coding: utf-8 -*-
# 17회 서답형2 (M56 학교식_예상 2, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re
x, k = sp.symbols('x k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def roots(f, inner, rhs, k0):
    """f+|f+inner| = rhs+k0 의 서로 다른 실근: 절댓값 안의 부호 두 경우를 각각 풀고 부호 조건을 직접 확인(x의 부호 사실을 쓰지 않음)"""
    g = f + inner; out = set()
    for sgn in (1, -1):
        e = sp.expand(f + sgn * g - rhs - k0)
        if e == 0: raise ValueError('항등식')
        if not e.has(x): continue
        for r in set(sp.real_roots(sp.Poly(e, x))):
            gv = g.subs(x, r)
            gv = sp.nsimplify(gv) if gv.is_rational else gv.evalf(40)
            if (sgn == 1 and gv >= 0) or (sgn == -1 and gv < 0): out.add(r)
    return sorted(out, key=lambda r: float(r))


def N(f, inner, rhs, k0): return len(roots(f, inner, rhs, k0))


def profile(f, inner, rhs, lo=-40, hi=40, den=4):
    """격자(1/den 간격) 전수: 개수별 k 목록"""
    d = {}
    for i in range(lo * den, hi * den + 1):
        d.setdefault(N(f, inner, rhs, R(i, den)), []).append(R(i, den))
    return d


def parse(sv):
    m = re.search(r'\\\((.*?)\\\)', sv).group(1)
    m2 = re.fullmatch(r'(-?)\\d?frac\{(\d+)\}\{(\d+)\}', m)
    return (-1 if m2[1] else 1) * R(int(m2[2]), int(m2[3])) if m2 else sp.Integer(m)


f = x ** 3 - R(15, 2) * x ** 2 + 14 * x
inner = x; rhs = 5 * x
assert r"x^3-\dfrac{15}{2}x^2+14x\)" in S2['body'] and r"f(x)+|f(x)+x|=5x+k" in S2['body']
q = sp.cancel((f + inner) / x); assert sp.expand(q) == x ** 2 - R(15, 2) * x + 15 and sp.discriminant(q, x) < 0
assert sp.expand(q - ((x - R(15, 4)) ** 2 + R(15, 16))) == 0
gL = sp.expand(f - (f + inner) - rhs); gR = sp.expand(f + (f + inner) - rhs)
assert gL == -6 * x and gR == 2 * x ** 3 - 15 * x ** 2 + 24 * x
assert sp.expand(sp.diff(gR, x) - 6 * (x - 1) * (x - 4)) == 0
assert (gR.subs(x, 0), gR.subs(x, 1), gR.subs(x, 4)) == (0, 11, -16)
assert sp.expand(gR + 16 - (x - 4) ** 2 * (2 * x + 1)) == 0 and sp.expand(gR - 11 - (x - 1) ** 2 * (2 * x - 11)) == 0
# ---- (1)
r1 = roots(f, inner, rhs, 6); neg = [r for r in r1 if r < 0]
assert neg == [-1] and len(r1) == 4
A1 = neg[0]
# ---- 개수 전수(격자 1/4 간격, -40..40) + 표본: 개수는 k=-16, 0, 11에서만 바뀜
P = profile(f, inner, rhs)
assert set(P) == {0, 1, 2, 3, 4}
assert P[3] == [0, 11] and P[1] == [-16]
assert all(0 < c < 11 for c in P[4]) and min(P[4]) == R(1, 4) and max(P[4]) == R(43, 4)
assert all(c < -16 for c in P[0]) and all((-16 < c < 0) or c > 11 for c in P[2])
assert N(f, inner, rhs, -10 ** 4) == 0 and N(f, inner, rhs, -R(161, 10)) == 0 and N(f, inner, rhs, -R(159, 10)) == 2
assert N(f, inner, rhs, 10 ** 4) == 2 and N(f, inner, rhs, R(111, 10)) == 2 and N(f, inner, rhs, R(109, 10)) == 4
assert N(f, inner, rhs, -R(1, 10)) == 2 and N(f, inner, rhs, R(1, 10)) == 4
A2 = min(P[3]); A3 = P[1][0]
r0 = roots(f, inner, rhs, 0); assert r0[0] == 0 and len(r0) == 3 and all(r > 0 for r in r0[1:])
assert roots(f, inner, rhs, 11) == [-R(11, 6), 1, R(11, 2)] and roots(f, inner, rhs, -16) == [4]
got = [parse(s) for s in S2['ans']]
assert got == [A1, A2, A3], (got, A1, A2, A3)
assert (A1, A2, A3) == (-1, 0, -16)
print('S2 답', A1, A2, A3)
# 답이 본문·소문항에 나온 수(15/2, 14, 5, 6, 3, 1)와 다르고 서로 다름
assert len({A1, A2, A3}) == 3 and not ({A1, A2, A3} & {R(15, 2), 15, 2, 14, 5, 6, 3, 1})
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs'])
assert '최솟값' in S2['subs'][1][0] and '합' not in S2['subs'][1][0] and '오직' not in ''.join(s for s, _ in S2['subs'])
# 본문 점검
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(s for s, _ in S2['subs'])
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt
assert '<br>' not in txt and '<div' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', S2[fld]), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for s, _ in S2['subs']: assert not re.search(r'[<>]', s)


# ---- wrong에 적은 값: 세 경로가 (2)에서 모두 다른 답
def union_count(k0):
    """범위(x<0, x≥0)를 버리고 두 식의 근을 합쳐 센 개수"""
    return len(set(sp.real_roots(sp.Poly(gR - k0, x))) | set(sp.solve(gL - k0, x)))


def miss0_count(k0):
    """x=0을 버리고 센 개수"""
    return len([r for r in roots(f, inner, rhs, k0) if r != 0])


W = S2['wrong']
assert sp.solve(x - 5 * x - 6, x) == [-R(3, 2)]
GR = [R(i, 4) for i in range(-160, 161)]
u3 = [c for c in GR if union_count(c) == 3]; assert u3 == [-16, 0, 11] and min(u3) == -16
assert sorted(set(sp.real_roots(sp.Poly(gR + 16, x))) | set(sp.solve(gL + 16, x))) == [-R(1, 2), R(8, 3), 4]
assert all(union_count(c) == 2 for c in GR if c < -16)
m3 = [c for c in GR if miss0_count(c) == 3]; assert m3 == [11]
assert len({A2, min(u3), min(m3)}) == 3                      # 정석 · 범위 버림 · 이어 붙는 점 놓침
assert all(union_count(c) != 1 for c in GR)                  # 범위를 버리면 (3)에서 개수 1인 k가 없음
assert max(P[3]) == max(u3)                                  # 최댓값으로 물으면 범위를 버려도 맞힘 → 쓰지 않음
for wv in (r'\(-\dfrac32\)', r'\(-16\)', r'\(11\)', r'\(x=\dfrac83\)'):
    assert wv in W, wv
assert A1 != -R(3, 2) and A2 not in (-16, 11) and A3 != 11

# ---- 원문 M56 직접 풀이: 4개인 정수 k = 1..6, 합 21
fo = R(1, 2) * x ** 3 - R(9, 2) * x ** 2 + 10 * x
ko = [c for c in range(-40, 41) if N(fo, x, 6 * x, c) == 4]
assert ko == [1, 2, 3, 4, 5, 6] and sum(ko) == 21 and F.I['M56'][2] == '21'
Po = profile(fo, x, 6 * x); assert Po[3] == [0, 7]          # DB 학교식_예상 2 스케치(합 7)
print('원문 M56 답 21 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# 우변 5x
P2 = profile(f, inner, 6 * x)
assert roots(f, inner, 6 * x, 6)[0] == -R(6, 7) and P2.get(1) != [-16]
abl('우변의 5x', f'필요(6x이면 (1) -6/7, (3)의 k(격자) {P2.get(1)}. (2)는 이어 붙는 높이라 그대로)')
# 일차항 14
P3 = profile(f + x, inner - x, rhs)   # 일차항 15, 절댓값 안은 그대로 x로 묶이게 |f(x)|
assert P3.get(1) != [-16]
abl('f의 일차항 14', f'필요(15이면 (3)의 k(격자) {P3.get(1)})')
# 절댓값 안의 +x
P4 = profile(f, sp.Integer(0) * x, rhs, den=2)
assert (P4.get(3), P4.get(1)) != ([0, 11], [-16])
abl('절댓값 안의 +x', f'필요(빼면 절댓값 안이 f(x)라 개수 분포가 바뀜: 3개인 k(격자) {P4.get(3)}, 1개인 k {P4.get(1)})')
# 개수 3·최솟값, 개수 1
assert len(P[4]) > 2 and len(P[2]) > 2 and max(P[3]) == 11
abl('(2)의 개수 3', '필요(4이면 0<k<11이라 최솟값이 없고, 2이면 -16<k<0이라 최솟값이 없음)')
abl('(2)의 최솟값', '필요(최댓값이면 11)')
abl('(3)의 개수 1', '필요(0·2·4이면 값이 하나로 정해지지 않고, 3이면 두 값)')
# (1)의 k=6, '음수'
assert [r for r in roots(f, inner, rhs, 12) if r < 0] == [-2]
abl('(1)의 k=6', '필요(12이면 -2)')
abl("(1)의 '음수'", '필요(k=6일 때 실근은 4개이고 음수인 것은 하나)')
print('ALL OK')
