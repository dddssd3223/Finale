# -*- coding: utf-8 -*-
# 17번 후보 A17 (J45 1판: |f(-x)|=|f(x)|, ∫_a^7 f=8, ∫_-7^0 f=1, 실근 -7,a,5,7뿐, 본문 f(6)>0, y≤0인 부분의 넓이) 검증
import sympy as sp, os, itertools
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
M, N = 8, 1                      # ∫_a^7 f, ∫_-7^0 f
p, q = sp.symbols('p q', real=True)   # p=∫_0^5 f, q=∫_5^7 f

# a: 근의 집합 {-7,a,5,7}이 x→-x에 대하여 닫혀야 한다
As = [c for c in range(-20, 21) if {-7, c, 5, 7} == {-t for t in {-7, c, 5, 7}}]
assert As == [-5]; print('a =', As[0])

def case(e1, e2, m=M, n=N):
    """e1: 가운데 (-5,5), e2: 바깥 (5,7)에서 f(-x)=e·f(x). 반환 (p,q) 또는 None(정해지지 않음/모순)"""
    s = sp.solve([(1 + e1)*p + q - m, e1*p + e2*q - n], [p, q], dict=True)
    return (s[0][p], s[0][q]) if s and len(s[0]) == 2 else None
def below(P, Q, e1, e2):   # 네 구간 (-7,-5),(-5,0),(0,5),(5,7)의 정적분 가운데 음수인 것의 절댓값의 합
    return sum(-v for v in (e2*Q, e1*P, P, Q) if v < 0)
def ok(P, Q, e1, e2, zero_root_allowed=False, sign6=True):
    if P == 0 or Q == 0: return False                 # 근 사이에서 부호 일정 → 정적분 ≠ 0
    if e1 == -1 and not zero_root_allowed: return False   # 가운데가 원점 대칭이면 f(0)=0 → (다)의 근에 어긋남
    if sign6 and not Q > 0: return False              # f(6)>0
    return True
name = {(1, 1): 'y축·y축', (1, -1): 'y축·원점', (-1, 1): '원점·y축', (-1, -1): '원점·원점'}
vals, good = {}, []
for e in itertools.product((1, -1), repeat=2):
    P, Q = case(*e); vals[e] = below(P, Q, *e)
    g = ok(P, Q, *e); good += [e] if g else []
    print(f'{name[e]}: p={P}, q={Q}, 아래쪽 넓이={vals[e]}, 전체 넓이={2*(abs(P)+abs(Q))}, {"만족" if g else "탈락"}')
assert good == [(1, -1)]
ANS = vals[(1, -1)]; assert ANS == 2 and case(1, -1) == (3, 2)
ch = [sp.Integer(c) for c in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 1
assert len(set(ch)) == 5 and len({ch[i+1] - ch[i] for i in range(4)}) == 1 and ch[1] > ch[0]
assert all(w in IT['choices'] for w in IT['wrongs'])
assert sorted(vals.values()) == [2, 7, 12, 17] and all(sp.Integer(v) in ch for v in vals.values())
assert vals[(-1, -1)] == 17 and vals[(1, 1)] == 12 and vals[(-1, 1)] == 7
assert ANS not in (-7, 5, 7, 8, 1, 0, 6, 22)

# 실제 함수로 확인: 구간마다 봉우리 하나인 연속함수(근에서 0)
x = sp.symbols('x', real=True)
def bump(l, r, area):          # (l,r)에서 부호 일정, 정적분 area
    return 6*area*(x - l)*(r - x)/(r - l)**3
def build(P, Q, e1, e2, tail=1):
    pieces = [(tail*(x + 7), x < -7), (bump(-7, -5, e2*Q), x < -5)]
    if e1 == 1:   # 가운데 y축 대칭, f(0)≠0
        pieces += [(bump(-5, 5, 2*P), x < 5)]
    else:         # 가운데 원점 대칭
        pieces += [(bump(-5, 0, -P), x < 0), (bump(0, 5, P), x < 5)]
    pieces += [(bump(5, 7, Q), x < 7), (e2*tail*(-x + 7)*(-1), True)]
    return sp.Piecewise(*pieces)
P0, Q0 = case(1, -1); f = build(P0, Q0, 1, -1)
assert sp.integrate(f, (x, -5, 7)) == M and sp.integrate(f, (x, -7, 0)) == N
for t in [R(k, 4) for k in range(-40, 41)]:
    assert abs(f.subs(x, t)) == abs(f.subs(x, -t))
    assert (f.subs(x, t) == 0) == (t in (-7, -5, 5, 7))
assert f.subs(x, 6) > 0 and f.subs(x, 0) > 0
neg = -sp.integrate(sp.Min(f, 0), (x, -7, 7)); assert neg == ANS
print('예시 함수 확인: 아래쪽 넓이 =', neg, ', 전체 넓이 =', sp.integrate(sp.Abs(f), (x, -7, 7)))

# 원문 J45 직접 풀이: 기함수, ∫_-5^7 f=3, ∫_-7^0 f=5
Po, Qo = case(-1, -1, 3, 5); assert (Po, Qo) == (-8, 3) and 2*(abs(Po) + abs(Qo)) == 22
print('원문 답 22 확인')

# 지름길 점검: (나) 첫째 식과 q>0, 가운데 y축 대칭만으로 아래쪽 넓이가 정해지지 않음(두 바깥 경우 값이 다르고, p의 부호도 열려 있음)
tt = sp.symbols('tt', positive=True)
assert below(R(8 - 1, 2), 1, 1, -1) != below(R(8 - 3, 2), 3, 1, -1)

# 조건 빼 보기
print('ABLATION 17 (가): 필요(왼쪽 구간의 정적분이 오른쪽과 묶이지 않아 p, q가 정해지지 않음)')
s1 = sp.solve([2*p + q - M], [p, q], dict=True); assert len(s1[0]) == 1
print('ABLATION 17 (나) 둘째 식: 필요(2p+q=8만 남아 정해지지 않음)')
s2 = sp.solve([p - q - N], [p, q], dict=True); assert len(s2[0]) == 1
print('ABLATION 17 (나) 첫째 식: 필요(p∓q=1만 남아 정해지지 않음)')
g2 = [e for e in vals if ok(*case(*e), *e, zero_root_allowed=True)]
assert sorted(vals[e] for e in g2) == [2, 7, 17]
print('ABLATION 17 (다) 근 목록 → 양수인 근만: 필요(0이 근일 수 있어 값 7·17인 경우도 남음)')
g3 = [e for e in vals if ok(*case(*e), *e, sign6=False)]
assert sorted(vals[e] for e in g3) == [2, 12]
print('ABLATION 17 본문 f(6)>0: 필요(값 12인 경우도 남음)')
# 값 7·12·17인 경우의 실제 함수도 등식은 모두 만족(탈락 이유는 근·부호뿐)
for e in [(-1, -1), (1, 1), (-1, 1)]:
    P, Q = case(*e); h = build(P, Q, *e)
    assert sp.integrate(h, (x, -5, 7)) == M and sp.integrate(h, (x, -7, 0)) == N
    assert -sp.integrate(sp.Min(h, 0), (x, -7, 7)) == vals[e]
    assert (h.subs(x, 0) == 0) == (e[0] == -1) and (h.subs(x, 6) > 0) == (Q > 0)
print('오답 경로 7·12·17 확인')
print('ALL OK')
