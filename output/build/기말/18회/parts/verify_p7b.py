# -*- coding: utf-8 -*-
# 18회 서답형2 (M55 학교식_예상 2, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re, itertools
x, a, b, c = sp.symbols('x a b c', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def nroots(e):
    """다항식 e=0의 서로 다른 실근의 개수(정확 계산)"""
    return len(set(sp.real_roots(sp.Poly(sp.expand(e), x))))


def solve_all(h, slopes, extra, positive=True):
    """f(0)=h인 삼차 f=ax^3+bx^2+cx+h, 두 방정식 f=mx+h (m in slopes)의 서로 다른 실근이 각각 2개, extra(f)=0.
    방정식마다 두 경우(㉠ 상수항 0, ㉡ 판별식 0)를 모두 놓고 전수로 푼 뒤, 실근 개수를 직접 세어 거른다."""
    f = a * x ** 3 + b * x ** 2 + c * x + h; out = []
    for pick in itertools.product((0, 1), repeat=len(slopes)):
        eqs = [extra(f)]
        for m, t in zip(slopes, pick):
            eqs.append(c - m if t == 0 else b ** 2 - 4 * a * (c - m))
        for s in sp.solve(eqs, [a, b, c], dict=True):
            if any(v.free_symbols for v in s.values()) or len(s) < 3: raise ValueError(('정해지지 않음', pick, s))
            if s[a] == 0 or (positive and s[a] < 0): continue
            g = f.subs(s)
            if all(nroots(g - m * x - h) == 2 for m in slopes) and g not in out: out.append(g)
    return out


def family(h, slopes, extra):
    """조건 하나를 뺀 경우: 해가 한 가지로 정해지지 않음을 보이려고 매개변수가 남는지 확인"""
    f = a * x ** 3 + b * x ** 2 + c * x + h
    free = False
    for pick in itertools.product((0, 1), repeat=len(slopes)):
        eqs = ([extra(f)] if extra else [])
        for m, t in zip(slopes, pick):
            eqs.append(c - m if t == 0 else b ** 2 - 4 * a * (c - m))
        for s in sp.solve(eqs, [a, b, c], dict=True):
            if any(v.free_symbols for v in s.values()) or len(s) < 3: free = True
    return free


def parse(sv):
    m = re.search(r'\\\((.*?)\\\)', sv).group(1)
    m2 = re.fullmatch(r'(-?)\\d?frac\{(\d+)\}\{(\d+)\}', m)
    return (-1 if m2[1] else 1) * R(int(m2[2]), int(m2[3])) if m2 else sp.Integer(m)


# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(s for s, _ in S2['subs'])
assert r"\(f(0)=5\), \(f(2)=3\)" in S2['body'] and '최고차항의 계수가 양수인 삼차함수' in S2['body']
assert r"\(f(x)=x+5\)" in S2['cond'][0][1] and r"\(f(x)=-x+5\)" in S2['cond'][1][1]
assert all('서로 다른 실근의 개수는 \\(2\\)' in w for _, w in S2['cond'])
assert r"f'(0)" in S2['subs'][0][0] and r"\(f(x)=x+5\)" in S2['subs'][1][0] and r"\(0\)이 아닌" in S2['subs'][1][0] and r"f(6)" in S2['subs'][2][0]

# ---- 정석: 전수 풀이 → 함수가 하나로 정해짐
sols = solve_all(5, (1, -1), lambda f: f.subs(x, 2) - 3)
assert len(sols) == 1, sols
f0 = sols[0]
assert sp.expand(f0 - (R(1, 2) * x ** 3 - 2 * x ** 2 + x + 5)) == 0
assert sp.factor(f0 - x - 5) == x ** 2 * (x - 4) / 2 and sp.factor(f0 + x - 5) == x * (x - 2) ** 2 / 2
assert nroots(f0 - x - 5) == 2 and nroots(f0 + x - 5) == 2 and f0.subs(x, 0) == 5 and f0.subs(x, 2) == 3
A1 = sp.diff(f0, x).subs(x, 0)
nz = [r for r in set(sp.real_roots(sp.Poly(f0 - x - 5, x))) if r != 0]; assert len(nz) == 1
A2 = nz[0]; A3 = f0.subs(x, 6)
got = [parse(s) for s in S2['ans']]
assert got == [A1, A2, A3], (got, A1, A2, A3)
print('S2 답 확인(파일의 ans와 계산값 일치), 함수 하나로 정해짐')
# 풀이 중간식
assert sp.solve([b ** 2 - 8 * a, 8 * a + 4 * b + 2 + 5 - 3], [a, b], dict=True) == [{a: R(1, 2), b: -2}]
assert sp.expand((2 * a + 1) ** 2 - 8 * a - (2 * a - 1) ** 2) == 0
assert 108 - 72 + 6 + 5 == A3 and 6 + 5 + R(1, 2) * 36 * 2 == A3
# 답이 서로 다르고 본문·소문항에 나온 수(5, 3, 2, 0, 6)와 다름
assert len({A1, A2, A3}) == 3 and not ({A1, A2, A3} & {5, 3, 2, 0, 6})
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for s, _ in S2['subs']: assert '합' not in s and '개수' not in s and '모든' not in s
# 본문 점검
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt
assert '<br>' not in txt and '<div' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근', '접선'): assert w not in txt, w
for fld in ('body', 'after', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', S2[fld]), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for s, _ in list(S2['subs']) + list(S2['cond']): assert not re.search(r'[<>]', s)

# ---- wrong에 적은 값: 실수 경로가 정답과 다른 값
allsol = solve_all(5, (1, -1), lambda f: f.subs(x, 2) - 3, positive=False)
assert len(allsol) == 2
fn = [g for g in allsol if g != f0][0]
assert sp.expand(fn - (-2 * x ** 3 + 4 * x ** 2 - x + 5)) == 0
assert sp.factor(fn - x - 5) == -2 * x * (x - 1) ** 2
W1 = sp.diff(fn, x).subs(x, 0); W2 = [r for r in set(sp.real_roots(sp.Poly(fn - x - 5, x))) if r != 0][0]; W3 = fn.subs(x, 6)
assert (W1, W2, W3) == (-1, 1, -289)
assert (f0 - x - 5).subs(x, 6) == 36
W = S2['wrong']
for wv in (r'\(-1\)', r'\(2\)', r'\(1\)', r'\(f(6)=-289\)', r'\(36\)'): assert wv in W, wv
assert A1 != W1 and A2 not in (W2, 2) and A3 not in (W3, 36)
# 기울기 차를 1로 잡는 원문 DB 오답 경로(b^2=4a)는 이 변형에서 실수인 계수가 없어 스스로 걸러짐
assert sp.solve([b ** 2 - 4 * a, 2 * a + b + 1], [a, b], dict=True) == []

# ---- 원문 M55 직접 풀이: f(3)=51
so = solve_all(0, (1, -1), lambda f: sp.diff(f, x).subs(x, 1) - 1)
assert len(so) == 1 and so[0].subs(x, 3) == 51 and F.I['M55'][2] == '51'
print('원문 M55 답 51 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
abl('최고차항의 계수가 양수', f'필요(빼면 {sp.expand(fn)}도 조건을 만족시켜 답이 {W1}, {W2}, {W3}로도 나옴)')
assert family(5, (1, -1), None)
abl('f(2)=3', '필요(빼면 b^2=8a만 남아 (2)·(3)이 정해지지 않음. (1)은 그대로)')
assert family(5, (1,), lambda f: f.subs(x, 2) - 3)
abl('(나)', '필요(빼면 계수가 정해지지 않음)')
assert family(5, (-1,), lambda f: f.subs(x, 2) - 3)
abl('(가)', '필요(빼면 계수가 정해지지 않음)')
# f(0)=5: 빼면 두 직선이 곡선 위의 한 점에서 만난다는 보장이 없어 다른 함수도 가능
g = 6 * (x - 1) ** 2 * (x - R(8, 3)) + x + 5
assert sp.expand(g + x - 5 - 6 * (x - 2) ** 2 * (x - R(2, 3))) == 0
assert nroots(g - x - 5) == 2 and nroots(g + x - 5) == 2 and g.subs(x, 2) == 3 and g.subs(x, 0) == -11 and g.subs(x, 6) == 511
abl('f(0)=5', '필요(빼면 6(x-1)^2(x-8/3)+x+5도 (가)·(나)·f(2)=3을 만족시켜 f(6)=511)')
s2 = solve_all(5, (1, -1), lambda f: f.subs(x, 2) - 7)   # f(2)=7: (2, 7)이 직선 y=x+5 위
assert not s2 or s2[0] != f0
abl('f(2)의 값 3', f'필요(7이면 해 {[sp.expand(t) for t in s2]})')
abl("(2)의 '0이 아닌'", '필요(실근이 0과 다른 하나, 두 개)')
print('ALL OK')
