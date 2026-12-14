# 32회 17번 K4 설계 확인 (원문 D47). 실행: python3 K4_설계_check.py
from fractions import Fraction as Fr
import sympy as sp

x, U = sp.symbols('x u', real=True)

def fp(xv, u):            # f'(x)=3(x+1)(x-2u-1), 꼭짓점 x=u, x=-1에서 극소 <=> u<-1
    return 3*(xv+1)*(xv-2*u-1)
def f(xv, u):             # f(-1)=2
    return xv**3 - 3*u*xv**2 - 3*(2*u+1)*xv - 3*u
def g(t, u):              # [t-1,t+1]에서 f'의 최솟값
    a, b = t-1, t+1
    if a <= u <= b: return fp(u, u)
    return fp(b, u) if u > b else fp(a, u)
def k(u): return fp(u, u)

# 0. 매개화 확인
assert sp.expand(sp.diff(f(x, U), x) - fp(x, U)) == 0 and sp.simplify(f(-1, U) - 2) == 0

P, Q, T0, LAM = Fr(-5, 2), Fr(-2), Fr(-3), Fr(3, 4)
L, R = Q-1, P+1                       # (가) <=> u in [L,R] = [-3,-3/2]
def condA(u, n=40):
    ts = [P + (Q-P)*Fr(i, n) for i in range(n+1)]
    return all(g(t, u) == k(u) for t in ts)
def condB(u): return g(T0, u) == LAM*k(u)

# 1. (가) <=> 꼭짓점이 모든 창의 공통부분 [-3,-3/2]
grid = [Fr(i, 24) for i in range(-24*12, -24)]          # u<-1
assert all(condA(u) == (L <= u <= R) for u in grid)

# 2. (나)의 모든 해: 세 자리(창 안/오른쪽 끝/왼쪽 끝) 방정식의 근을 모두 모아 실제 g로 거른다
cands = set()
for e in (T0-1, T0+1):
    cands |= set(sp.solve(sp.Eq(fp(e, U), LAM*fp(U, U)), U))
cands |= set(sp.solve(sp.Eq(fp(U, U), LAM*fp(U, U)), U))   # 창 안: k=3k/4 -> u=-1
cands = {Fr(int(sp.numer(c)), int(sp.denom(c))) for c in cands}
assert cands == {Fr(-5, 3), Fr(-3), Fr(-7), Fr(-1)}, cands
validB = sorted(u for u in cands if u < -1 and condB(u))
assert validB == [Fr(-7), Fr(-5, 3)]          # (나)만으로는 둘 -> '끝 조건 먼저 읽기'로 못 정함
assert len({f(1, u) for u in validB}) == 2    # 묻는 값도 둘(82, 18)
assert all(condB(u) == (u in validB) for u in grid)   # 격자에서도 다른 해 없음
# (가)만으로도 못 정함
assert len({f(1, u) for u in grid if condA(u)}) > 1

# 3. 정답·유일성
sol = [u for u in validB if L <= u <= R]
assert sol == [Fr(-5, 3)]
u0 = sol[0]; ans = f(1, u0)
assert ans == 18 and k(u0) == Fr(-4, 3) and g(T0, u0) == -1
assert sp.expand(f(x, u0) - (x**3 + 5*x**2 + 7*x + 5)) == 0
# 실제 조건 재확인: 극소, (가), (나)
assert sp.diff(f(x, u0), x, 2).subs(x, -1) > 0 and condA(u0, 400) and condB(u0)

# 4. J2가 일하는가: 창 [-4,-2]는 (가)의 범위 [-3,-3/2]에 걸친다. u<=-2이면 g(-3)=k라 (나)와 모순
assert T0-1 < L < T0+1 < R
assert all(g(T0, u) == k(u) and not condB(u) for u in grid if L <= u <= T0+1)
# 오른쪽 끝 방정식의 두 근 -5/3, -3 가운데 -3은 (가)의 범위 안이지만 창 안이라 (나)를 못 채움
assert L <= Fr(-3) <= R and not condB(Fr(-3))

# 5. 짐작·습관 -> 값 (모두 정답 아님, (가)(나)를 함께 채우지 못함)
choices = [16, 18, 22, 34, 82]
guess = {
 '원문 함수 대입 / 창 끝=꼭짓점 (u=-2)':            (Fr(-2), 22),
 '오른쪽 끝 방정식의 무연근, 범위 아래 끝 (u=-3)':   (Fr(-3), 34),
 '범위 위 끝·경계 등호 (u=-3/2)':                   (Fr(-3, 2), 16),
 '(가) 생략, 창 왼쪽 끝 갈래 (u=-7)':               (Fr(-7), 82),
 '창의 가운데 값 f\'(-3)=3k/4 (u=-7/3)':            (Fr(-7, 3), 26),
 '가운데 값 식의 다른 근 (u=-5)':                   (Fr(-5), 58),
 '범위의 가운데·일정 구간 중점 규칙 (u=-9/4)':       (Fr(-9, 4), 25),
 '정수 이웃 (u=-1: 극소 아님)':                     (Fr(-1), 10),
 '꼭짓점 최솟값으로 읽음 g(-3)=k=3k/4 -> k=0':       (Fr(-1), 10),
}
for name, (u, v) in guess.items():
    assert f(1, u) == v, (name, f(1, u))
    assert v != ans
    assert not (u < -1 and condA(u) and condB(u)), name
# 꼴 맞추기: 다른 극점이 정수(a=2u+1 정수, u<-1)인 f는 어느 것도 조건을 못 채움
assert not any(condA(Fr(a-1, 2)) and condB(Fr(a-1, 2)) for a in range(-40, -1))
# 선지 역대입: f(1)=v -> u=-(v+2)/12. 정답 말고는 모두 탈락하되, 넷 중 셋((가)는 통과: 16,22,34)은 (나)의 창 판단을 해야 버려진다
back = {v: Fr(-(v+2), 12) for v in choices}
ok = [v for v, u in back.items() if u < -1 and condA(u) and condB(u)]
assert ok == [18]
assert sorted(v for v, u in back.items() if condA(u)) == [16, 18, 22, 34]
assert condB(back[82]) and not condA(back[82])
# 선지: 오름차순, 정답 ②, 실제 경로 오답(34, 82)과 짐작(16, 22)이 선지에
assert choices == sorted(choices) and choices.index(ans) == 1
# 가장 가까운 원문·변형의 핵심 방정식과 다름: 원문(u=-2, 한 점), 예상밖1(범위 끝 u=-3), 조작_보강2(u=-3)
assert not condB(Fr(-2)) and not condB(Fr(-3))
print('ALL OK  u =', u0, ' f(1) =', ans, ' k =', k(u0), ' (나)만의 해:', validB)
