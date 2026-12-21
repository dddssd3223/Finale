# -*- coding: utf-8 -*-
# 17번 재출제 후보 K3 (M36 변형) 검증 · author='claude'
# 정답 · 전수 유일성(기호 + 격자) · sol 대조 · 선지 · 조건 빼 보기 · 오답 경로(구조되지 않음) · 우회로 여섯 · 원문 M36 재현
import os, re
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K3.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, a, p, C = sp.symbols('x a p C', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


D5, KMAX = 1440, 1029
CH = [int(c) for c in IT['choices']]
ANS = CH[IT['ans'] - 1]

# ---------- 필드 · 형식 · 금지어
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K3' and IT['key'] == 'M36' and IT['level'] == '최상' and IT['ans'] == 2, 'cand K3 · key M36 · level 최상 · 정답 ②')
head = ''.join(l for l in SRC.splitlines(True)[:6] if l.startswith('#'))
check(not re.search(r'1024|1/2|frac12|111|극대 자리|a=', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '최댓값', '최솟값', '오직', '합', '개수', '접선', '보기', '주기', '역함수', '적분'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check(CH == sorted(CH) and len({CH[i + 1] - CH[i] for i in range(4)}) == 1, f'선지 오름차순 등차 {CH}')

# ---------- 꼴: (가)·(나) ⇒ f' = 4p x(x-4)(x-a), p>0
fa = p * (x**4 - R(4, 3) * (a + 4) * x**3 + 8 * a * x**2) + C
check(sp.expand(sp.diff(fa, x) - 4 * p * x * (x - 4) * (x - a)) == 0, "f'=4px(x-4)(x-a)의 원시함수")
Cs = sp.solve(fa.subs(x, 4), C)[0]
fa = fa.subs(C, Cs)
check(sp.simplify(Cs - R(128, 3) * p * (2 - a)) == 0, 'f(4)=0 ⇒ C=f(0)=128p(2-a)/3')
check(sp.expand(fa.subs(x, a) - p * (4 - a)**3 * (a + 4) / 3) == 0, 'f(a)=p(4-a)^3(a+4)/3')
check(sp.expand(sp.diff(fa, x).subs(x, 5) - 20 * p * (5 - a)) == 0, "f'(5)=20p(5-a)")
# 일반 사차함수에서 출발: f=c4x^4+...+c0, f'(0)=0, f(4)=0, f'(4)=0 → f' 인수에 x, x-4
c = sp.symbols('c0:5', real=True)
fg = sum(c[i] * x**i for i in range(5))
sub = sp.solve([sp.diff(fg, x).subs(x, 0), fg.subs(x, 4), sp.diff(fg, x).subs(x, 4)], [c[1], c[0], c[2]], dict=True)[0]
fpg = sp.factor(sp.diff(fg.subs(sub), x))
check(sp.simplify(fpg.subs(x, 0)) == 0 and sp.simplify(fpg.subs(x, 4)) == 0, f"일반 사차에서 f'에 x, x-4 인수: {fpg}")


def info(av, pv):
    """(a, p)의 함수: 극대 · 극소 자리와 값, (가) 성립 여부"""
    f = sp.expand(fa.subs({a: av, p: pv}))
    fp = sp.diff(f, x)
    crit = sorted(set(sp.real_roots(sp.Poly(fp, x))))
    mx, mn = [], []
    for r in crit:
        l, rr = fp.subs(x, r - R(1, 10**6)), fp.subs(x, r + R(1, 10**6))
        if l > 0 and rr < 0: mx.append(r)
        if l < 0 and rr > 0: mn.append(r)
    ga = pv > 0 and all(f.subs(x, r) >= 0 for r in crit) and f.subs(x, 4) == 0
    return f, mx, mn, ga


def satisfies(av, pv):
    f, mx, mn, ga = info(av, pv)
    return ga and sp.diff(f, x).subs(x, 0) == 0 and sp.diff(f, x).subs(x, 5) == D5 and len(mx) >= 1 and all(f.subs(x, m) == KMAX for m in mx)


# ---------- 정답
fstar = 16 * (x - 4)**2 * (x**2 + 2 * x + 4)
check(sp.expand(fstar - fa.subs({a: R(1, 2), p: 16})) == 0, 'a=1/2, p=16 ⇒ f=16(x-4)^2(x^2+2x+4)')
f_, mx, mn, ga = info(R(1, 2), 16)
check(ga and mx == [R(1, 2)] and set(mn) == {0, 4} and f_.subs(x, R(1, 2)) == KMAX, '정답 함수: (가) 성립, 극대 x=1/2(1029), 극소 x=0, 4')
check(sp.diff(fstar, x).subs(x, 5) == D5 and sp.diff(fstar, x).subs(x, 0) == 0, "(나) f'(0)=0, f'(5)=1440")
check(fstar.subs(x, 0) == ANS == 1024, f'f(0)={fstar.subs(x, 0)} = 선지 ②')

# ---------- 전수 유일성(기호): p=72/(5-a), 극대 자리별
P = 72 / (5 - a)
sols = []
# a<0: 극대 x=0
eA = sp.numer(sp.together(fa.subs(p, P).subs(x, 0) - KMAX))
rA = sp.solve(eA, a)
check(rA == [R(111, 227)] and rA[0] > 0, f'a<0 갈래: f(0)=1029 ⇒ a={rA} (a<0에 어긋남)')
# 0<a<4: 극대 x=a
eB = sp.numer(sp.together(fa.subs(p, P).subs(x, a) - KMAX))
check(sp.factor(eB) == sp.factor(-3 * (a + 3) * (2 * a - 1) * (4 * a**2 - 42 * a + 111)) or sp.simplify(sp.factor(eB) / ((a + 3) * (2 * a - 1) * (4 * a**2 - 42 * a + 111))).is_number, f'0<a<4 갈래 방정식 인수분해: {sp.factor(eB)}')
rB = [r for r in sp.real_roots(sp.Poly(eB, a))]
check(set(rB) == {-3, R(1, 2)}, f'실근 {rB}')
for r in rB:
    if 0 < r < 4:
        sols.append(r)
check(sols == [R(1, 2)], '0<a<4인 근은 1/2 하나')
# a=0, a=4, a>4 불가
check(info(0, P.subs(a, 0))[1] == [], 'a=0: 극대 없음')
check(not info(4, P.subs(a, 4))[3], 'a=4: (가) 불성립')
check(not info(6, P.subs(a, 6))[3], 'a=6: p<0 ⇒ (가) 불성립')
check(not info(R(9, 2), P.subs(a, R(9, 2)))[3], 'a=9/2: x=4에서 극대 ⇒ (가) 불성립')
# 모든 후보를 조건 전체로 다시 판정
allc = [(r, P.subs(a, r)) for r in rA + rB]
good = [(r, pv) for r, pv in allc if satisfies(r, pv)]
check(good == [(R(1, 2), 16)], f'후보 {allc} 중 조건 전체를 만족 {good}')
# 격자(수치): a ∈ [-12, 12]에서 극댓값과 1029의 차 부호 변화가 1/2 근처 한 번뿐인지
fn = sp.lambdify((x, a), fa.subs(p, P), 'math')
hits = []
import math
prev = None
for i in range(-1200, 1201):
    av = i / 100
    if abs(av - 5) < 1e-9 or abs(av) < 1e-9 or abs(av - 4) < 1e-9:
        prev = None; continue
    pv = 72 / (5 - av)
    if pv <= 0:
        prev = None; continue
    cr = sorted([0, 4, av]); mid = cr[1]
    if mid == 4:
        prev = None; continue
    if mid == 0 and av < -4:  # f(a)<f(4)
        prev = None; continue
    if mid == av and av > 2:  # f(0)<f(4)
        prev = None; continue
    v = fn(mid, av) - KMAX
    if prev is not None and (v == 0 or (v > 0) != (prev > 0)):
        hits.append(av)
    prev = v
check(len(hits) == 1 and abs(hits[0] - 0.5) < 0.02, f'격자 수치 탐색 해 {hits}')

# ---------- sol 대조
check('111}{227}' in IT['sol'] and '(a+3)(2a-1)(4a^2-42a+111)' in IT['sol'] and '1024' in IT['sol'], 'sol의 수(111/227, 인수분해, 1024)')
check(sp.Rational(6129, 128) / 3 == R(2043, 128) and 5 - 72 / R(2043, 128) == R(111, 227), 'sol (3): 3p=6129/128, p=2043/128, a=111/227')
check(42**2 - 16 * 111 == -12, '판별식 -12')

# ---------- 조건 빼 보기
fz = lambda av, pv: fa.subs({a: av, p: pv, x: 0})
# (다) 빼기: (가)(나)만 → 여러 f(0)
check(len({fz(R(1, 2), 16), fz(1, 18), fz(R(3, 2), R(144, 7))}) == 3 and all(info(av, pv)[3] for av, pv in [(R(1, 2), 16), (1, 18), (R(3, 2), R(144, 7))]), '(다) 빼면 f(0)이 여럿(1024, 768, …)')
# f'(5) 빼기: (다)만 맞추면 p가 a로 정해져 a마다 다른 f(0)
fam = []
for av in (R(1, 4), R(1, 2), 1):
    pv = sp.solve(fa.subs(x, a).subs(a, av) - KMAX, p)[0]
    fam.append(fz(av, pv))
check(len(set(fam)) == 3, f"f'(5) 빼면 f(0) 여럿 {fam}")
# (가) 빼기: f'(4)=0이 사라짐 → f'=4p x(x-b)(x-a) 두 매개변수 더
b = sp.symbols('b', real=True)
fq = sp.integrate(4 * p * x * (x - b) * (x - a), x)
check(len(fq.free_symbols) >= 3, '(가) 빼면 정류점 4가 정해지지 않음(미지수 a, b, p와 상수)')
# ---------- 오답 경로와 '구조되지 않음'
pA = R(2043, 128); aA = R(111, 227)
check(fz(aA, pA) == 1029 and 1029 in CH and 1029 != ANS, '습관 갈래(x=0 극대): f(0)=1029 = 선지 ③')
fA, mxA, mnA, gA = info(aA, pA)
check(mxA == [aA] and fA.subs(x, aA) != KMAX, f'습관 갈래의 함수는 실제로 x=a에서 극대이고 극댓값 {sp.nsimplify(fA.subs(x, aA))} ≠ 1029')
f1, mx1, mn1, g1 = info(-3, 9)
check(fz(-3, 9) == 1920 and mx1 == [0] and f1.subs(x, -3) == 1029 and 1920 not in CH, '근 -3 경로: f(0)=1920(선지 밖), x=-3은 극소(1029), 극대 x=0(1920)')
check(sp.factor(f1) == sp.factor(3 * (x - 4)**2 * (3 * x**2 + 20 * x + 40)), '근 -3의 함수 3(x-4)^2(3x^2+20x+40)')
check(fz(1, 18) == 768 and 768 not in CH and info(1, 18)[0].subs(x, 1) == 810, '정수 짐작 a=1: f(0)=768(선지 밖), 극댓값 810')
check(fz(2, 24) == 0 and 0 not in CH, 'a=2 끝: f(0)=0(선지 밖)')
# 선지 밖 값이 정답 쪽으로 반올림되지 않음: 선지 범위 밖
for v in (1920, 768, 0):
    check(v < CH[0] or v > CH[-1], f'경로 값 {v}은 선지 범위 [{CH[0]}, {CH[-1]}] 밖')
# 선지 값마다 (가)(나)와 맞는 (p, a)가 하나씩 → 정답 선지만 (다) 성립
for v in CH:
    pv = R(3072 - v, 128); av = 5 - 72 / pv
    check((v == ANS) == satisfies(av, pv), f'선지 {v}: p={pv}, a={av} → 조건 {"성립" if satisfies(av, pv) else "불성립"}')

# ---------- 우회로 여섯
# ① 정수 짐작
ints = [(k, info(k, P.subs(a, k))[0].subs(x, k)) for k in (1, 2, 3)]
check(all(v != KMAX for _, v in ints) and not R(1, 2).is_integer, f'① 정수 a=1,2,3의 극댓값 {ints} 모두 1029 아님, 정답 a=1/2 비정수')
check(all(not satisfies(k, P.subs(a, k)) for k in range(-4, 0)), '① 음의 정수 a(-4..-1)도 조건 불성립')
# ② 범위 논법: 0<a≤2 → f(0)=3072-128p, p∈(72/5, 24]
lo, hi = 3072 - 128 * 24, 3072 - 128 * R(72, 5)
inr = [v for v in CH if lo <= v < hi]
check(len(inr) >= 2, f'② f(0) 범위 [{lo}, {hi}) 안의 선지 {inr}')
inr2 = [v for v in inr if v < KMAX]
check(len(inr2) >= 2, f'② 극소<극대(f(0)<1029)를 더해도 {inr2} 남음')
# ③ 구간 끝 일치
ends = [fz(e, P.subs(a, e)) for e in (0, 2)]
check(all(v not in CH for v in ends) and info(0, P.subs(a, 0))[1] == [], f'③ a=0(극대 없음) · a=2(f(0)={ends[1]})는 선지 아님')
# ④ 선지 소거
check(len([v for v in CH if v < KMAX]) == 2, '④ f(0)<1029로 지워도 ① · ② 둘이 남음')
# ⑤ 선지 역대입: 위의 선지별 판정(정답만 성립). 비용: 선지마다 일차 연립 + f(a) 계산
check(all(R(3072 - v, 128).q > 1 for v in CH if v != ANS), '⑤ 정답 밖 선지는 p가 정수 아님(역대입이 ②에서 빨리 끝나는 약점, note 약점 ③)')
# ⑥ 첫 갈래
check(fz(aA, pA) in CH and fz(aA, pA) != ANS and fz(-3, 9) != ANS, '⑥ 첫 그림(x=0 극대) → ③, 먼저 보이는 근 a=-3 → 1920(오답)')

# ---------- 원문 M36 재현
A_, B_ = sp.symbols('A B', real=True)
g = x**4 + A_ * x**3 + B_ * x**2
s0 = sp.solve([sp.diff(g, x).subs(x, 2), sp.diff(g, x).subs(x, 3)], [A_, B_], dict=True)[0]
g0 = g.subs(s0)
check(s0 == {A_: R(-20, 3), B_: 12} and g0.subs(x, 3) == 9, f'원문: f=x^4-20x^3/3+12x^2, f(3)=9 ({s0})')
roots = set(sp.real_roots(sp.Poly(g0 - g0.subs(x, 3), x)))
check(len(roots) == 3 and 0 < g0.subs(x, 3) < g0.subs(x, 2), '원문 (가) 서로 다른 실근 3개(f(x)=f(3)과 f\'(2)=0 동시 성립은 x에 무관한 f\'(2)=0), (나) 0<f(3)<f(2)')
q = sp.factor(g0 - 9)
pp = (1 + sp.sqrt(10)) / 3
check(sp.simplify(g0.subs(x, pp) - 9) == 0 and sp.simplify((3 * pp - 1)**2 - 10) == 0, f'원문 답 (3p-1)^2=10 ({q})')
# 원문의 다른 후보(정류점 0 또는 2가 중근)는 (나)에 어긋남
for r in (0, 2):
    s1 = sp.solve([sp.diff(g, x).subs(x, 2), g.subs(x, r) - g.subs(x, 3)], [A_, B_], dict=True)
    bad = [s for s in s1 if 0 < g.subs(s).subs(x, 3) < g.subs(s).subs(x, 2)]
    check(bad == [], f'원문: 중근 {r} 후보는 (나)로 배제')

print('ALL OK' if ok else 'SOME FAIL')
