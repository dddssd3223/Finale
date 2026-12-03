# -*- coding: utf-8 -*-
# 17번 후보 A17 (J45 2판: |f(4-x)|=|f(x)|, ∫_k^7 f=8, ∫_-3^2 f=1, f(0)f(6)>0, 실근 -3,k,5,7뿐, y≤0인 부분의 넓이) 검증
import sympy as sp, os, itertools
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
M, N, AX = 8, 1, 2               # ∫_k^7 f, ∫_-3^2 f, 대칭축 x=2
p, q = sp.symbols('p q', real=True)   # p=∫_2^5 f, q=∫_5^7 f

# k: 근의 집합 {-3,k,5,7}이 x→4-x에 대하여 닫혀야 한다(서로 다른 네 근)
Ks = [c for c in range(-30, 31) if {-3, c, 5, 7} == {4 - t for t in {-3, c, 5, 7}}]
assert Ks == [-1]; K = Ks[0]; print('k =', K, ', 2는 근이 아님:', AX not in {-3, K, 5, 7})

def case(e1, e2, m=M, n=N):
    """e1: 가운데 (-1,5), e2: 바깥 (5,7)에서 f(4-x)=e·f(x).
    구간 정적분: (-3,-1)=e2·q, (-1,2)=e1·p, (2,5)=p, (5,7)=q"""
    s = sp.solve([(1 + e1)*p + q - m, e2*q + e1*p - n], [p, q], dict=True)
    return (s[0][p], s[0][q]) if s and len(s[0]) == 2 else None
def below(P, Q, e1, e2):
    return sum(-v for v in (e2*Q, e1*P, P, Q) if v < 0)
def ok(P, Q, e1, e2, root2_allowed=False, signcond=True):
    if P == 0 or Q == 0: return False                    # 근 사이에서 부호 일정 → 정적분 ≠ 0
    if e1 == -1 and not root2_allowed: return False      # 가운데가 점 대칭이면 f(2)=0 → (다)의 실근에 어긋남
    if signcond and not (e1*P)*Q > 0: return False       # f(0)은 (-1,2)의 부호 e1·p, f(6)은 q의 부호
    return True
name = {(1, 1): '선·선', (1, -1): '선·점', (-1, 1): '점·선', (-1, -1): '점·점'}
vals, good = {}, []
for e in itertools.product((1, -1), repeat=2):
    P, Q = case(*e); vals[e] = below(P, Q, *e)
    g = ok(P, Q, *e); good += [e] if g else []
    print(f'{name[e]}: p={P}, q={Q}, f(0)f(6) 부호={sp.sign(e[0]*P*Q)}, y≤0 넓이={vals[e]}, {"만족" if g else "탈락"}')
assert good == [(1, -1)]
ANS = vals[(1, -1)]; assert ANS == 2 and case(1, -1) == (3, 2)
ch = [sp.Integer(c) for c in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 1
assert len(set(ch)) == 5 and len({ch[i+1] - ch[i] for i in range(4)}) == 1 and ch[1] > ch[0]
assert all(w in IT['choices'] for w in IT['wrongs'])
assert all(sp.Integer(v) in ch for v in vals.values())
assert vals[(-1, -1)] == 17 and vals[(1, 1)] == 12 and vals[(-1, 1)] == 7
# 탈락 이유가 서로 다름: 점·점은 부호 조건 통과(실근에서만 탈락), 선·선은 실근 통과(부호에서만 탈락)
assert ok(*case(-1, -1), -1, -1, root2_allowed=True) and ok(*case(1, 1), 1, 1, signcond=False)
assert not ok(*case(1, 1), 1, 1) and not ok(*case(-1, 1), -1, 1, root2_allowed=True)

# 부호 접근(검토자 방식): 세 구간의 부호 s1,s2,s3과 넓이 A(바깥 한쪽), B(가운데 절반)>0
Aa, Bb = sp.symbols('A B', real=True); feas = []
for s1, s2, s3 in itertools.product((1, -1), repeat=3):
    s = sp.solve([2*s2*Bb + s3*Aa - M, s1*Aa + s2*Bb - N], [Aa, Bb], dict=True)
    if s and len(s[0]) == 2 and s[0][Aa] > 0 and s[0][Bb] > 0 and s2*s3 > 0:
        feas.append(((s1, s2, s3), s[0][Aa], s[0][Bb]))
assert feas == [((-1, 1, 1), 2, 3)]; print('부호 접근: 유일', feas)

# 실제 함수로 확인
x = sp.symbols('x', real=True)
def bump(l, r, area): return 6*area*(x - l)*(r - x)/(r - l)**3
def build(P, Q, e1, e2):
    pieces = [(x + 3, x < -3), (bump(-3, -1, e2*Q), x < -1)]
    pieces += [(bump(-1, 5, 2*P), x < 5)] if e1 == 1 else [(bump(-1, 2, -P), x < 2), (bump(2, 5, P), x < 5)]
    pieces += [(bump(5, 7, Q), x < 7), (x - 7, True)]
    return sp.Piecewise(*pieces)
f = build(3, 2, 1, -1)
assert sp.integrate(f, (x, K, 7)) == M and sp.integrate(f, (x, -3, AX)) == N
for t in [R(j, 4) for j in range(-40, 57)]:
    assert abs(f.subs(x, 4 - t)) == abs(f.subs(x, t))
    assert (f.subs(x, t) == 0) == (t in (-3, -1, 5, 7))
assert f.subs(x, 0)*f.subs(x, 6) > 0
neg = -sp.integrate(sp.Min(f, 0), (x, -3, 7)); assert neg == ANS
print('예시 함수 확인: y≤0 넓이 =', neg, ', 전체 넓이 =', sp.integrate(sp.Abs(f), (x, -3, 7)))

# 원문 J45: 기함수, ∫_-5^7 f=3, ∫_-7^0 f=5 → 22
Po, Qo = case(-1, -1, 3, 5); assert (Po, Qo) == (-8, 3) and 2*(abs(Po) + abs(Qo)) == 22
print('원문 답 22 확인')
# 인쇄 N제 264(점 (1,0) 대칭, ∫_-4^8=3, ∫_-6^1=5, 근 6·8, 답 22)와 수치·조건 꼴이 다름
assert (AX, M, N) != (1, 3, 5) and ANS != 22

# 지름길 점검: (나) 첫째 식 + 가운데 선대칭 + 부호 같음만으로는 값이 정해지지 않음
assert below(R(7, 2), 1, 1, -1) != below(R(5, 2), 3, 1, -1)

print('ABLATION 17 (가): 필요(왼쪽 구간이 오른쪽과 묶이지 않아 p, q가 정해지지 않음)')
assert len(sp.solve([2*p + q - M], [p, q], dict=True)[0]) == 1
print('ABLATION 17 (나) 둘째 식: 필요(2p+q=8만 남아 정해지지 않음)')
assert len(sp.solve([p - q - N], [p, q], dict=True)[0]) == 1
print('ABLATION 17 (나) 첫째 식: 필요(p∓q=1만 남아 정해지지 않음)')
g2 = [e for e in vals if ok(*case(*e), *e, root2_allowed=True)]
assert sorted(vals[e] for e in g2) == [2, 17]
print('ABLATION 17 (다) 실근 목록 → 2보다 큰 근만: 필요(2가 근일 수 있어 값 17인 경우도 남음)')
g3 = [e for e in vals if ok(*case(*e), *e, signcond=False)]
assert sorted(vals[e] for e in g3) == [2, 12]
print('ABLATION 17 (다) f(0)f(6)>0: 필요(값 12인 경우도 남음)')
for e in [(-1, -1), (1, 1), (-1, 1)]:
    P, Q = case(*e); h = build(P, Q, *e)
    assert sp.integrate(h, (x, K, 7)) == M and sp.integrate(h, (x, -3, AX)) == N
    assert -sp.integrate(sp.Min(h, 0), (x, -3, 7)) == vals[e]
    assert (h.subs(x, 2) == 0) == (e[0] == -1)
    assert (h.subs(x, 0)*h.subs(x, 6) > 0) == ((e[0]*P)*Q > 0)
print('오답 경로 7·12·17 확인(등식은 모두 성립, 탈락 이유는 실근·부호뿐)')
print('ALL OK')
