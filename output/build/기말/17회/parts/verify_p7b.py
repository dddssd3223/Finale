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


f = x ** 3 - R(15, 2) * x ** 2 + 14 * x + 3
inner = x - 3; rhs = 5 * x
# 본문 식과 같은지
assert r"x^3-\dfrac{15}{2}x^2+14x+3" in S2['body'] and r"f(x)+|f(x)+x-3|=5x+k" in S2['body']
# 절댓값 안 = x(x^2-15/2 x+15), 이차식은 항상 양수
q = sp.cancel((f + inner) / x); assert sp.expand(q) == x ** 2 - R(15, 2) * x + 15 and sp.discriminant(q, x) < 0
assert sp.expand(q - ((x - R(15, 4)) ** 2 + R(15, 16))) == 0
# 조각: x<0 → -6x+3, x≥0 → 2x^3-15x^2+24x+3
gL = sp.expand(f - (f + inner) - rhs); gR = sp.expand(f + (f + inner) - rhs)
assert gL == -6 * x + 3 and gR == 2 * x ** 3 - 15 * x ** 2 + 24 * x + 3
assert sp.expand(sp.diff(gR, x) - 6 * (x - 1) * (x - 4)) == 0
assert (gR.subs(x, 0), gR.subs(x, 1), gR.subs(x, 4)) == (3, 14, -13)
assert sp.expand(gR + 13 - (x - 4) ** 2 * (2 * x + 1)) == 0 and sp.expand(gR - 14 - (x - 1) ** 2 * (2 * x - 11)) == 0
# ---- (1)
r1 = roots(f, inner, rhs, 9); neg = [r for r in r1 if r < 0]
assert neg == [-1] and len(r1) == 4
A1 = neg[0]
# ---- 개수 전수(격자 1/4 간격, -40..40) + 구간 논리: 개수는 k=-13, 3, 14에서만 바뀜
P = profile(f, inner, rhs)
assert set(P) == {0, 1, 2, 3, 4}
assert P[3] == [3, 14] and P[1] == [-13]
assert P[4] == [c for c in P[4] if 3 < c < 14] and min(P[4]) == R(13, 4) and max(P[4]) == R(55, 4)
assert all(c < -13 for c in P[0]) and all((-13 < c < 3) or c > 14 for c in P[2])
for c in (-10 ** 4, -R(131, 10)):  # 격자 밖 표본
    assert N(f, inner, rhs, c) == (0 if c < -13 else 2)
assert N(f, inner, rhs, 10 ** 4) == 2 and N(f, inner, rhs, R(141, 10)) == 2 and N(f, inner, rhs, R(139, 10)) == 4
assert N(f, inner, rhs, R(29, 10)) == 2 and N(f, inner, rhs, R(31, 10)) == 4
A2 = len(P[3]); A3 = P[1][0]
assert roots(f, inner, rhs, 3)[0] == 0 and roots(f, inner, rhs, 14) == [-R(11, 6), 1, R(11, 2)] and roots(f, inner, rhs, -13) == [4]
got = [parse(s) for s in S2['ans']]
assert got == [A1, A2, A3], (got, A1, A2, A3)
assert (A1, A2, A3) == (-1, 2, -13)
print('S2 답', A1, A2, A3)
# 답이 본문·소문항에 나온 수와 다르고 서로 다름
assert len({A1, A2, A3}) == 3 and not ({A1, A2, A3} & {3, 14, 5, 9, R(15, 2)})
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs'])
# 본문 점검
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(s for s, _ in S2['subs'])
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt
assert '<br>' not in txt and '<div' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', S2[fld]), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for s, _ in S2['subs']: assert not re.search(r'[<>]', s)

# ---- wrong에 적은 값
W = S2['wrong']
assert sp.solve(-x - 5 * x - 9, x) == [-R(3, 2)] and sp.solve(-x - 3 - 5 * x - 9, x) == [-2]
assert len([c for c in P[3] if c != 3]) == 1 and len(P[3] + P[1]) == 3   # 경계 높이 놓침 1, 극소 접함 포함 3
f0 = f - 3; P0 = profile(f0, x, rhs); assert P0[3] == [0, 11] and sum(P0[3]) == 11   # 상수 3이 없으면 이어 붙는 높이 0
for wv in (r'\(-\dfrac32\)', r'\(-2\)', r'\(14\)', r'\(1\)', r'\(3\)'):
    assert wv in W, wv
assert A1 not in (-R(3, 2), -2) and A2 not in (1, 3) and A3 not in (14, 3)

# ---- 원문 M56 직접 풀이: 4개인 정수 k = 1..6, 합 21
fo = R(1, 2) * x ** 3 - R(9, 2) * x ** 2 + 10 * x
ko = [c for c in range(-40, 41) if N(fo, x, 6 * x, c) == 4]
assert ko == [1, 2, 3, 4, 5, 6] and sum(ko) == 21 and F.I['M56'][2] == '21'
Po = profile(fo, x, 6 * x); assert Po[3] == [0, 7]          # DB 학교식_예상 2 스케치(합 7)
print('원문 M56 답 21 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
abl('f의 상수항 3과 절댓값 안의 -3(한 세트)', '필요((1): 둘 다 빼면 -3/2, (3) -16. (2)의 개수는 그대로이고 세 실근을 갖는 k가 0, 11로 바뀜)')
assert roots(f0, x, rhs, 9)[0] == -R(3, 2) and P0[1] == [-16]
# 절댓값 안의 -3만 빼면 부호 경계가 x=0이 아님
f1r = roots(f, x, rhs, 9)
P1 = profile(f, x, rhs, den=2)
assert P1.get(1) != [-13] and P1.get(3) != [3, 14]
abl('절댓값 안의 -3만', f'필요(빼면 절댓값 안이 x로 묶이지 않아 개수 분포가 바뀜: 3개인 k(격자) {P1.get(3)}, 1개인 k {P1.get(1)})')
# 우변 5x
P2 = profile(f, inner, 6 * x)
assert P2[3] != [3, 14]
abl('우변의 5x', f'필요(6x이면 3개인 k(격자) {P2.get(3)})')
# 일차항 14
P3 = profile(f + x, inner - x, rhs)   # 일차항 15, 절댓값 안은 그대로 묶이게
assert P3.get(3) != [3, 14]
abl('f의 일차항 14', f'필요(15이면 3개인 k(격자) {P3.get(3)})')
# 개수 3, 개수 1
assert len(P[4]) > 2 and len(P[2]) > 2
abl('(2)의 개수 3', '필요(4이면 3<k<14로 값이 끝없이 많고, 2도 마찬가지)')
abl('(3)의 개수 1', '필요(0·2·4이면 값이 하나로 정해지지 않고, 3이면 두 값)')
# (1)의 k=9, '음의'
assert [r for r in roots(f, inner, rhs, 15) if r < 0] == [-2] and len(r1) == 4
abl('(1)의 k=9', '필요(15이면 -2)')
abl("(1)의 '음수'", '필요(k=9일 때 실근은 4개이고 음수인 것은 하나)')
print('ALL OK')
