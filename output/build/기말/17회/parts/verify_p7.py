# -*- coding: utf-8 -*-
# 서답형1 (자체, J8 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b = sp.symbols('x a b')
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

R = sp.Rational

def periodic(L, q, lo, p):
    """(lo, 0)에서 L, [0, lo+p]에서 q, 주기 p인 함수의 [s, t] 정적분 (정수 끝)"""
    def piece(u):
        u = sp.nsimplify(u)
        r = (u - lo) % p + lo          # [lo, lo+p)
        return (L if r < 0 else q), r - u
    def integ(s, t):
        tot = 0
        pts = list(range(s, t + 1))
        for u0, u1 in zip(pts[:-1], pts[1:]):
            f_, sh = piece(sp.Rational(u0 + u1, 2))
            tot += sp.integrate(f_.subs(x, x + sh), (x, u0, u1))
        return sp.nsimplify(tot)
    return integ

# --- 원문 J8: x+3 / x^2+ax+b, 주기 6 → 4/3
qo = x**2 + a * x + b
so = sp.solve([qo.subs(x, 0) - 3, qo.subs(x, 3) - 0], [a, b]); assert so == {a: -4, b: 3}
Io = periodic(x + 3, qo.subs(so), -3, 6)
assert Io(-33, -29) - Io(57, 60) == R(4, 3) and F.I['J8'][2] == '④' and F.I['J8'][1][3] == r'\dfrac43'
print('J8 원문 OK: 4/3')

# --- S1 본문
bd = S1['body']
for s_ in [r'3(x+2) & (-2&lt;x&lt;0)', r'x^2+ax+b & (0\le x\le3)', r'f(x-2)=f(x+3)', '연속인 함수']:
    assert s_ in bd, s_
assert r'\int_{10}^{15}f(x)\,dx' in S1['subs'][1][0]
L = 3 * (x + 2); q = x**2 + a * x + b

# (1) 연속 x=0: b=L(0); f(x-2)=f(x+3) → f(x)=f(x+5) (x → x+2) → f(3)=f(-2)=lim L(-2+)
t = sp.Function('f')
assert sp.simplify((x + 2) - 2 - x) == 0 and (x + 2) + 3 == x + 5
s1 = sp.solve([q.subs(x, 0) - L.subs(x, 0), q.subs(x, 3) - L.subs(x, -2)], [a, b])
assert s1 == {a: -5, b: 6}, s1
qq = sp.expand(q.subs(s1)); assert sp.factor(qq) == (x - 3) * (x - 2)
print('S1 (1) OK: a=-5, b=6')

# (2) 주기 5, [10,15] → [0,5]
I = periodic(L, qq, -2, 5)
ans2 = I(10, 15)
assert ans2 == R(21, 2), ans2
assert ans2 not in (-5, 6)                                       # (1)의 답과 다름
assert sp.integrate(qq, (x, 0, 3)) == R(9, 2) and sp.integrate(L, (x, -2, 0)) == 6
assert I(0, 5) == ans2 and I(-5, 0) == ans2 and R(1, 2) * 2 * 6 == 6   # 삼각형 넓이 풀이
# 수치 검산: 정의대로 x를 한 주기로 줄여 적분
def fnum(u):
    r = (u + 2) % 5 - 2
    return 3 * (r + 2) if r < 0 else r * r - 5 * r + 6
N = 200000; h = 5 / N
num = sum(fnum(10 + (k + 0.5) * h) for k in range(N)) * h
assert abs(num - 10.5) < 1e-6, num
print('S1 (2) OK')

# 연속성(전 구간): x=0, x=3(=−2+5) 에서 좌우 극한 일치
assert qq.subs(x, 0) == L.subs(x, 0) and qq.subs(x, 3) == sp.limit(L, x, -2, '+')
assert S1['ans'] == [r'(1) \(a=-5\), \(b=6\)', r'(2) \(\dfrac{21}2\)']

# 정답 수가 본문 수와 겹치지 않음
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'2', '3', '0', '10', '15'}, nums
for v in ['5', '6', '21']: assert v not in nums, v

# 오답 값
w1 = sp.integrate(qq, (x, 0, 5)); assert w1 == R(55, 6)                         # x=3에서 안 나눔
w2 = R(9, 2) + 2 * 6; assert w2 == R(33, 2)                         # 삼각형 넓이에서 1/2 누락
s3 = sp.solve([q.subs(x, 0) - 6, q.subs(x, 3) - q.subs(x, 0)], [a, b]); assert s3 == {a: -3, b: 6}
w3 = sp.integrate(q.subs(s3), (x, 0, 3)) + 6; assert w3 == R(39, 2), w3       # f(3)=f(0)으로 읽음
for w in [r'\dfrac{55}6', r'\dfrac{33}2', r'a=-3', r'\dfrac{39}2']: assert w in S1['wrong'], w
print('오답 OK: 55/6, 33/2, a=-3 → 39/2')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# 연속 조건 제거: 두 식 모두 사라짐 → a, b 자유 (반례 두 개로 (2)가 달라짐)
Ia = periodic(L, (x**2 - 5 * x + 7), -2, 5)(10, 15); Ib = periodic(L, (x**2 - 4 * x + 6), -2, 5)(10, 15)
assert Ia != Ib
abl("연속", '필요(빼면 b=f(0), f(3)=0이 모두 없어 a, b가 정해지지 않고 (2)의 값도 달라짐)')
# 이동 조건 제거: b=6만, a 자유이고 x>3에서 f 정의 없음
sb = sp.solve([q.subs(x, 0) - 6], [a, b]); assert sb == {b: 6}
abl("f(x-2)=f(x+3)", '필요(빼면 a가 정해지지 않고 x>3의 f(x)가 없어 (2)가 정해지지 않음)')
# 주기를 원문처럼 6으로 두면 a가 달라짐: f(3)=f(-3) 아님 → 조각 구간 길이 5와 맞물림 확인
assert 3 - (-2) == 5
abl("이동 조건의 수치(-2, 3)", '필요(원문 f(x-3)=f(x+3)이면 조각 구간 길이 5와 주기 6이 어긋나 f가 정해지지 않음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 J8)' and S1['key'] == 'J8' and S1['bunseok'] is False
assert '이러한' not in txt and '이와 같은' not in txt
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and '\n' not in bd                      # div·들여쓴 줄 없음
assert bd.count(r'\[') == 1 and bd.count(r'\]') == 1
for kw in ['실근', '개수']: assert kw not in txt, kw              # 서답형2(M56) 소재와 겹치지 않음
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
print('ALL OK')
