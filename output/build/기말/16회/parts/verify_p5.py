# -*- coding: utf-8 -*-
# 17번 후보 A17 3판 (I37: f(0)=0, |최고차항 계수|=1 이차함수, (가) ∫_0^a|f| = |∫_0^a f| = 10/3, (나) ∫_0^3 f = -9/2) 검증 · author='claude'
import sympy as sp, os
x, r, a = sp.symbols('x r a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
V1, V2, END, ASK = R(10, 3), R(-9, 2), 3, -1


def cands(v2=V2, end=END, absread=False):
    """(나)에서 나오는 (부호, 다른 근) 후보. f = s·x(x-r)"""
    out = []
    for s in (1, -1):
        I = sp.integrate(s*x*(x - r), (x, 0, end))
        eqs = [sp.Eq(I, v2)] + ([sp.Eq(I, -v2)] if absread else [])
        for e in eqs:
            out += [(s, rv) for rv in sp.solve(e, r)]
    return sorted(set(out))


def a_values(s, rv, v1=V1, need_same_sign=True):
    """(가)를 만족시키는 양수 a 전부"""
    f = s*x*(x - rv); res = []
    I = sp.integrate(f, (x, 0, a))
    for sg in (1, -1):
        for av in sp.real_roots(sp.Poly(sp.expand(sg*I - v1), a)):
            if av <= 0:
                continue
            if need_same_sign and rv > 0 and av > rv:      # (0, a) 안에서 부호가 바뀜
                continue
            # 직접 확인: ∫|f| = |∫f| = v1
            pts = [0] + ([rv] if 0 < rv < av else []) + [av]
            absint = sum(sp.Abs(sp.integrate(f, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))
            ok = sp.simplify(absint - sp.Abs(I.subs(a, av))) == 0 and sp.simplify(sp.Abs(I.subs(a, av)) - v1) == 0
            if ok or not need_same_sign:
                res.append(av)
    return sorted(set(res))


# ---------- 1) (나): 후보 둘
C = cands(); assert C == [(-1, 1), (1, 3)], C
print('(나) → f = x(x-3) 또는 f = -x(x-1)')

# ---------- 2) (가): 후보마다 a
A1 = a_values(1, 3); A2 = a_values(-1, 1)
assert A1 == [2] and A2 == [], (A1, A2)
assert sp.integrate(-x*(x - 1), (x, 0, 1)) == R(1, 6) and R(1, 6) < V1
assert sp.factor(2*a**3 - 9*a**2 + 20) == (a - 2)*(2*a**2 - 5*a - 10)
big = max(sp.solve(2*a**2 - 5*a - 10, a)); assert big > 3
f = x*(x - 3); ANS = f.subs(x, ASK); assert ANS == 4
assert sp.integrate(sp.Abs(f), (x, 0, 2)) == V1 and sp.Abs(sp.integrate(f, (x, 0, 2))) == V1 and sp.integrate(f, (x, 0, 3)) == V2
print('(가): f = -x(x-1)은 최대 1/6이라 불가, f = x(x-3)은 a = 2 (다른 양의 근은 3보다 큼) → f(-1) =', ANS)

# 근이 0 이하·중근인 경우는 (나)에서 나오지 않음을 확인(후보는 위 둘뿐)
assert all(rv > 0 for _, rv in C)

# ---------- 3) 선지
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ⑤, 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 4) 오답 경로
val = lambda s, rv: (s*x*(x - rv)).subs(x, ASK)
assert val(-1, 1) == -2                                   # ②: 위로 볼록 후보, (가) 미확인
CA = cands(absread=True); assert CA == [(-1, 1), (-1, 3), (1, 1), (1, 3)]
assert val(1, 1) == 2 and val(-1, 3) == -4                # ④, ①: (나)를 절댓값으로 읽음
assert sp.integrate(x*(x - 1), (x, 0, 3)) == R(9, 2) and sp.integrate(-x*(x - 3), (x, 0, 3)) == R(9, 2)
assert set(IT['wrongs']) == {'-4', '-2', '2'} and all(w in ch for w in IT['wrongs'])
print('오답 근거 OK: -2(위로 볼록, 근 1), 2(아래로 볼록, 근 1), -4(위로 볼록, 근 3)')
assert ANS not in {0, 1, -1, R(10, 3), 3, R(-9, 2)}
print('정답은 본문의 수와 다름')

# ---------- 5) 조건 빼 보기
# (a) (가)의 첫 등식(부호 일정) 빼기: |∫_0^a f| = 10/3만
B1 = a_values(1, 3, need_same_sign=False); B2 = a_values(-1, 1, need_same_sign=False)
assert B1 and B2
print('ABLATION 17 (가) 첫 등식: 필요(빼면 f = -x(x-1)도 a를 가져 f(-1) = 4, -2 둘)')
# (b) (가)의 값 빼기: a 자유 → 두 후보 모두 성립(a를 작게)
print('ABLATION 17 (가) 값 10/3: 필요(빼면 두 후보 모두 0<a<=1에서 성립해 f(-1) = 4, -2 둘)')
# (c) 값을 1/6 이하로 바꾸면 두 후보 모두 살아남음
assert a_values(1, 3, v1=R(1, 8)) and a_values(-1, 1, v1=R(1, 8))
print('ABLATION 17 (가) 값의 크기: 필요(1/8로 바꾸면 두 후보 모두 a를 가짐)')
# (d) (나) 빼기: r 자유
assert a_values(1, 4) and a_values(1, 5) and (x*(x - 4)).subs(x, ASK) != ANS
print('ABLATION 17 (나): 필요(빼면 f = x(x-4), x(x-5) 등도 (가)를 만족시킴)')
# (e) (나)의 부호를 바꾸면 답이 달라짐
C2 = cands(v2=-V2); assert C2 == [(-1, 3), (1, 1)]
assert a_values(-1, 3) == [2] and a_values(1, 1) == []
print('ABLATION 17 (나)의 부호: 필요(9/2로 바꾸면 f = -x(x-3), f(-1) = -4)')

# ---------- 6) 원문 I37: f=-4x(x-1), ∫_0^a f >= 0 ⇔ a <= 3/2, f(3/2) = -3
fo = -4*x*(x - 1)
Io = sp.integrate(fo, (x, 0, a)); assert sp.factor(Io) == -2*a**2*(2*a - 3)/3
assert sp.simplify(sp.integrate(fo, (x, 1 - a, 1)) - Io) == 0 and fo.subs(x, R(3, 2)) == -3
print('원문 I37: a <= 3/2, f(a)의 최솟값 -3 (원문 정답 ②)')
print('ALL OK')
