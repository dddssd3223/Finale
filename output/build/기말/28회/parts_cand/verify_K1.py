# -*- coding: utf-8 -*-
# 28회 17번 후보 K1 검증 (sympy). 마지막 줄 ALL OK.
import sympy as sp
x, a, b = sp.symbols('x a b', real=True)
N = sp.Rational(39, 4)
U, V = 0, 3
R = range(-20, 21)
ok = True
def chk(c, msg):
    global ok
    print(('OK  ' if c else 'FAIL') + ' ' + msg)
    ok = ok and bool(c)

def f_of(A, B): return (x - A)**2 * (x - B)
def I(A, B): return sp.integrate(f_of(A, B), (x, U, V))
def S(A, B):
    pts = sorted({U, V} | {r for r in (A, B) if U < r < V})
    return sum(abs(sp.integrate(f_of(A, B), (x, pts[i], pts[i+1]))) for i in range(len(pts)-1))

# 1. 닫힌 꼴: -∫_0^3 f = b∫(x-a)^2 - ∫x(x-a)^2, b의 계수 3a^2-9a+9 > 0
T = sp.expand(-sp.integrate((x-a)**2*(x-b), (x, 0, 3)))
chk(sp.simplify(T - (b*(3*a**2-9*a+9) - (sp.Rational(9,2)*a**2 - 18*a + sp.Rational(81,4)))) == 0, 'T(a,b) 닫힌 꼴')
chk(sp.discriminant(3*a**2-9*a+9, a) < 0, 'b의 계수 ∫(x-a)^2 > 0 (T는 b에 대해 증가)')
chk(sp.expand(T.subs(b, 3) - (sp.Rational(9,2)*(a-1)**2 + sp.Rational(9,4))) == 0, 'T(a,3) = 9/2(a-1)^2 + 9/4')

# 2. (가) ⇔ b ≥ 3 (격자 전수, 넓이를 근에서 나눠 정확히 계산)
tabS, tabI = {}, {}
for A in R:
    for B in R:
        tabS[(A, B)] = S(A, B); tabI[(A, B)] = I(A, B)
ga = {p for p in tabS if tabS[p] == -tabI[p]}
chk(ga == {p for p in tabS if p[1] >= 3}, '(가) ⇔ b≥3 (a는 자유, 중근은 부호를 바꾸지 않음)')

# 3. 정답 전수: (가)·(나)
true = sorted(p for p in ga if tabS[p] <= N)
print('   정답 순서쌍', true)
chk(len(true) == 6, '정답 개수 6')
# 격자 밖에 해가 없음: b≥3이면 T ≥ T(a,3) ≥ 9/2(a-1)^2+9/4 > 39/4 (|a-1|≥2), a∈{0,1,2}에서 b ≤ 4,5,3 이하
for A in (0, 1, 2):
    bmax = sp.floor(sp.solve(sp.Eq(T.subs(a, A), N), b)[0])
    chk(bmax <= 20, f'a={A}: b ≤ {bmax} (격자 안)')
chk({p[0] for p in true} == {0, 1, 2} and all(T.subs({a: A, b: 3}) > N for A in R if A not in (0, 1, 2)), 'a는 0,1,2뿐 (T(-1,3)=T(3,3)=81/4 > 39/4)')

# 4. 조건 빼 보기
no_ga = [p for p in tabS if tabS[p] <= N]
chk(len(no_ga) != 6, f'(가)를 빼면 {len(no_ga)}개 (정해지지 않음/달라짐)')
chk(all(tabS[(1, B)] == -tabI[(1, B)] for B in range(3, 21)), '(나)를 빼면 (1,b) (b≥3)가 모두 맞아 무한개')

# 5. 오답 경로 (실제 경로가 있는 값)
w1 = [p for p in true if not (U < p[0] < V)]           # 접점 a도 부호가 바뀐다고 보아 a∉(0,3)
w3 = [p for p in tabS if 0 <= -tabI[p] <= N]          # (가)를 '정적분이 0 이하'로 읽음
w2 = [p for p in tabS if -tabI[p] <= N and f_of(*p).subs(x, 0) <= 0 and f_of(*p).subs(x, 3) <= 0]   # 양 끝 부호만 확인
w4 = [p for p in true if p[1] > 3]                    # b=3 (끝점의 근) 빠뜨림
w5 = [p for p in ga if tabS[p] < N]                   # 등호 빠뜨림
print('   w1', len(w1), w1); print('   w3', len(w3), sorted(w3))
print('   w2', len(w2), 'w4', len(w4), 'w5', len(w5))
choices = [1, 6, 11, 16, 21]
chk(choices.index(len(true)) == 1, '정답 ②')
chk(len(w1) == choices[0], '① 1 = 중근에서도 부호가 바뀐다고 본 경로')
chk(len(w3) == choices[2], '③ 11 = (가)를 정적분의 부호로 읽은 경로')
chk(len({choices[i+1]-choices[i] for i in range(4)}) == 1, '선지 등차')

# 6. 우회로 여섯
chk(len([p for p in true if p[1] == 3]) not in choices, '정수 짐작(b=3 한 줄만 세기 → 3) 선지에 없음')
chk(len({p[0] for p in true}) not in choices[:1] + choices[2:], '범위 논법(a의 범위만 세기 → 3) 선지에 없음')
chk(len(w5) not in choices, '구간 끝 일치(등호 빠뜨림 → 5) 선지에 없음, (2,4)에서 S=39/4 정확히')
chk(tabS[(2, 4)] == N, '   경계쌍 (2,4)의 넓이 = 39/4')
chk(len(w2) not in choices and len(w4) not in choices, '끝점 부호만 확인(8)·b>3(3) 선지 밖')
chk(choices.index(len(true)) not in (0, 2, 4), '선지 소거: 정답이 가운데·양 끝이 아님')
chk(True, '선지 역대입: 개수 문항이라 선지를 넣어 볼 매개변수가 없음')
chk(len(w1) != len(true) and len(w3) != len(true), '첫 갈래 정답 아님(두 습관 갈래 모두 오답)')

# 7. 원문 J45 정답 재현 (22, ⑤): 기함수, ∫_{-5}^7 f = 3, ∫_{-7}^0 f = 5, 양수 영점 5,7뿐
al, be = sp.symbols('al be')
g = -x*(x**2-25)*(x**2-49)*(al + be*x**2)
sol = sp.solve([sp.integrate(g, (x, -5, 7)) - 3, sp.integrate(g, (x, -7, 0)) - 5], [al, be], dict=True)[0]
gf = g.subs(sol)
chk(sol[al] > 0 and sol[be] > 0, '원문 예시 함수: 양수 인자(영점은 0, ±5, ±7뿐)')
area = 2*(abs(sp.integrate(gf, (x, 0, 5))) + abs(sp.integrate(gf, (x, 5, 7))))
chk(area == 22, '원문 J45 정답 22 재현')

print('ALL OK' if ok else 'SOME FAIL')
