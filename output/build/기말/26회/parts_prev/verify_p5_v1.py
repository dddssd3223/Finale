# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'J33-2' 검증 · author='claude'
# 정답 · 유일성(정확 + 수치 전수) · sol 수치 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J33 확인
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_v1.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
x, a, b, k = sp.symbols('x a b k', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 학교식(25회부터) 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'J33' and IT['db_ref'] == 'J33 후보_순위 4' and IT['bunseok'] is False, "cand='A17', key J33, db_ref 'J33 후보_순위 4'")
check('core' not in IT and '설계' not in IT['db_ref'], '학교식: core · 설계A/B 없음')
check(any(o in IT['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51')), f"계수 조작(●) ops {IT['ops']}")
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'a\s*=\s*2|b\s*=\s*-?4|18|x\s*=\s*2|영점|주기', head), '머리 주석에 풀이(매개변수 · 영점 · 답) 없음')
body = IT['body']
check(body.count('?') == 1 and '보기' not in body and '오직' not in body and r'\sum' not in body and '합' not in body.replace('집합', '') and 'cond' not in IT,
      '묻는 값 하나 · 보기 없음 · 오직 없음 · Σ/합 없음')
check('<br>' not in body and '<div' not in body and r'\[' not in body, '본문에 들여쓴 줄 · <br> · 줄 바꾼 식 없음')
check(r'f(x+2)-f(x)=4' in body and r'-x^2+ax+b' in body and r'\int_{3}^{5}' in body and r'\frac{22}{3}' in body and 'x=-2' in body and 'x=3' in body,
      '본문 조건: f(x+2)−f(x)=4, −x²+ax+b, ∫₃⁵f=22/3, 경계 x=−2, x=3')
txt = re.sub(r'\^\{?\d+\}?|<[^>]*>|&[lg]t;', ' ', body)
bnums = set(int(s + d) for s, d in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


# ---------- 함수 만들기: 칸 n = [2n−1, 2n+1), f = 기본식(t) + 4n (t = x − 2n)
def cellexpr(av, bv, n, drift=4):
    t = x - 2*n
    return -t**2 + av*t + bv + drift*n


def F_int(av, bv, p, q, drift=4):
    """∫_p^q f 정확(칸마다)"""
    s = 0
    lo = sp.sympify(p)
    q = sp.sympify(q)
    while lo < q:
        n = sp.floor((lo + 1)/2)
        hi = q if q <= 2*n + 1 else sp.Integer(2*n + 1)
        s += sp.integrate(cellexpr(av, bv, n, drift), (x, lo, hi))
        lo = hi
    return sp.simplify(s)


def zeros(av, bv, lo=-10, hi=10, drift=4):
    Z = []
    for n in range(-8, 9):
        for r in sp.solve(sp.Eq(cellexpr(av, bv, n, drift), 0), x):
            if r.is_real and 2*n - 1 <= r < 2*n + 1 and lo <= r <= hi:
                Z.append(sp.simplify(r))
    return sorted(set(Z), key=float)


def area(av, bv, p, q, drift=4):
    Z = [z for z in zeros(av, bv, drift=drift) if p < z < q]
    pts = [sp.sympify(p)] + Z + [sp.sympify(q)]
    return sp.simplify(sum(abs(F_int(av, bv, u, v, drift)) for u, v in zip(pts, pts[1:])))


# ---------- 정확 해석: 연속 → a, 적분 조건 → b (일반 a, b로 연립)
contL = cellexpr(a, b, 0).subs(x, 1)             # x→1− (칸 0)
contR = cellexpr(a, b, 1).subs(x, 1)             # f(1) (칸 1, = f(−1)+4)
eq1 = sp.Eq(contL, contR)
check(sp.simplify(contR - (cellexpr(a, b, 0).subs(x, -1) + 4)) == 0, 'f(1) = f(−1)+4 (이동 조건)')
# 다른 홀수 점의 연속도 같은 식
check(all(sp.simplify((cellexpr(a, b, n).subs(x, 2*n + 1) - cellexpr(a, b, n + 1).subs(x, 2*n + 1)) - (contL - contR)) == 0 for n in range(-4, 5)),
      '모든 홀수 점의 연속 조건이 같은 식 하나')
I35 = sp.integrate(cellexpr(a, b, 2), (x, 3, 5))
eq2 = sp.Eq(I35, R(22, 3))
SOL = sp.solve([eq1, eq2], [a, b], dict=True)
check(len(SOL) == 1 and SOL[0] == {a: 2, b: -4}, f'(a, b) 연립의 해가 하나: {SOL}')
A0, B0 = 2, -4
check(sp.simplify(I35 - (16 - R(2, 3) + 2*b)) == 0, '∫₃⁵f = 16 − 2/3 + 2b (a와 무관)')
# 연속이 아니면 a가 정해지지 않음 → 적분 조건만으로는 a가 자유
check(sp.diff(I35, a) == 0, '적분 조건은 a를 정하지 않음(연속이 a를 정함)')

# f − 2x 주기
g0 = cellexpr(A0, B0, 0) - 2*x
check(all(sp.expand((cellexpr(A0, B0, n) - 2*x) - g0.subs(x, x - 2*n)) == 0 for n in range(-4, 5)), 'f(x) − 2x 는 주기 2 (g = −t² − 4)')
check(sp.integrate(g0, (x, -1, 1)) == -R(26, 3), '한 주기 ∫g = −26/3')

# 영점 · 증가
Z = zeros(A0, B0)
check(Z == [2], f'영점 x = {Z} (하나)')
check(all(sp.diff(cellexpr(A0, B0, n), x).subs(x, xv) >= 0 for n in range(-4, 5) for xv in [2*n - 1 + R(i, 10) for i in range(20)]), 'f′ ≥ 0 (각 칸) → f 증가')
check(cellexpr(A0, B0, 0).subs(x, 0) == -4 and cellexpr(A0, B0, 1).subs(x, 2) == 0, 'f(0) = −4, f(2) = 0')

ANS = area(A0, B0, -2, 3)
check(ANS == 18, f'넓이 = {ANS}')
# 수치 전수 대조
XX = np.linspace(-2, 3, 2_000_001)
nn = np.floor((XX + 1)/2)
TT = XX - 2*nn
FX = -TT**2 + 2*TT - 4 + 4*nn
num_area = np.trapezoid(np.abs(FX), XX) if hasattr(np, 'trapezoid') else np.trapz(np.abs(FX), XX)
check(abs(num_area - 18) < 1e-6, f'수치 넓이 {num_area:.8f}')
# 연속 · 이동 조건 수치 확인
XS = np.linspace(-6, 6, 1201)
fN = lambda v: -(v - 2*np.floor((v + 1)/2))**2 + 2*(v - 2*np.floor((v + 1)/2)) - 4 + 4*np.floor((v + 1)/2)
check(np.max(np.abs(fN(XS + 2) - fN(XS) - 4)) < 1e-9, '수치: f(x+2) − f(x) = 4')
check(all(abs(fN(o - 1e-9) - fN(o)) < 1e-6 for o in range(-5, 6, 2)), '수치: 홀수 점에서 연속')

# 유일성 전수: (a, b) 격자 위에서 두 조건을 함께 만족하는 것은 (2, −4)뿐
grid = [(av, bv) for av in [R(i, 4) for i in range(-24, 25)] for bv in [R(j, 4) for j in range(-40, 41)]
        if contL.subs({a: av, b: bv}) == contR.subs({a: av, b: bv}) and I35.subs({a: av, b: bv}) == R(22, 3)]
check(grid == [(2, -4)], f'격자 전수(a, b ∈ 1/4 간격): {grid}')

# ---------- sol 문자열 대조
S = IT['sol']
facts = [
    (sp.solve(eq1, a) == [2], r'a=2', '연속 → a=2'),
    (sp.solve(sp.Eq(16 - R(2, 3) + 2*b, R(22, 3)), b) == [-4], r'b=-4', '적분 조건 → b=−4'),
    (F_int(A0, B0, -2, 2) == -R(52, 3), r'-\frac{52}3', '∫₋₂²f = −52/3'),
    (F_int(A0, B0, 2, 3) == R(2, 3), r'\frac23', '∫₂³f = 2/3'),
    (sp.integrate(-x**2 - 4, (x, 0, 1)) == -R(13, 3) and sp.integrate(2*x, (x, 2, 3)) == 5, r'5-\frac{13}3', '∫₂³2x = 5, ∫₀¹(−x²−4) = −13/3'),
    (sp.integrate(2*x, (x, 3, 5)) == 16, r'16-\frac23+2b', '∫₃⁵2x = 16'),
]
for cond, token, msg in facts:
    check(cond and token in S, f'sol 대조: {msg} ("{token}")')
check('18' in S and 'f(2)=f(0)+4=0' in S, 'sol: f(2)=f(0)+4=0, 답 18')

# ---------- 선지
def cnum(c):
    m = re.fullmatch(r'\\dfrac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(m[1]), int(m[2])) if m else sp.Integer(int(c))


ch = [cnum(c) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {R(2, 3)}, f'선지 {ch} 오름차순 공차 2/3')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]} = {ANS}")
check(IT['ans'] == 4, '정답 ④ (분담표 목표 ③에서 바꿈 — note에 까닭, 보고)')
check(ANS not in bnums, f'정답 {ANS}이 본문의 수 {sorted(bnums)}와 다름')
cdig = set(re.findall(r'\d+', ' '.join(IT['choices'])))
check('22' not in cdig and R(22, 3) not in ch, f'조건값 22/3이 선지 숫자 {sorted(cdig, key=int)}와 겹치지 않음')

# ---------- 오답 경로
pieces = {(-2, -1): F_int(A0, B0, -2, -1), (-1, 1): F_int(A0, B0, -1, 1), (1, 2): F_int(A0, B0, 1, 2), (2, 3): F_int(A0, B0, 2, 3)}
check(pieces == {(-2, -1): -R(22, 3), (-1, 1): -R(26, 3), (1, 2): -R(4, 3), (2, 3): R(2, 3)}, f'조각 정적분 {pieces}')
check(sum(abs(v) for v in pieces.values()) == ANS and '\\frac{22}3+\\frac{26}3+\\frac43+\\frac23=18' in S, 'sol 다른 풀이: 네 조각 22/3 + 26/3 + 4/3 + 2/3')
# 다른 풀이의 칸별 식
for n_, e_ in ((-1, -x**2 - 2*x - 8), (0, -x**2 + 2*x - 4), (1, -x**2 + 6*x - 8)):
    check(sp.expand(cellexpr(A0, B0, n_) - e_) == 0, f'칸 {n_}의 식 {e_}')
check(all(t_ in S for t_ in ('-x^2-2x-8', '-x^2+2x-4', '-x^2+6x-8=-(x-2)(x-4)', '다른 풀이')), 'sol에 칸별 식을 직접 쓰는 풀이')
check(sp.expand(-(x + 1)**2 - 7 - (-x**2 - 2*x - 8)) == 0 and sp.expand(-(x - 1)**2 - 3 - (-x**2 + 2*x - 4)) == 0, '꼭짓점 꼴 −(x+1)²−7, −(x−1)²−3 (두 칸에서 음)')
# 선지 안 경로
w_signed = abs(F_int(A0, B0, -2, 3))                                   # 부호를 나누지 않음
w_zero0 = abs(F_int(A0, B0, -2, 0)) + abs(F_int(A0, B0, 0, 3))         # 영점을 원문처럼 x=0에 둠
w_stop2 = abs(F_int(A0, B0, -2, 2))                                    # 영점 x=2에서 멈춤
w_map12 = abs(pieces[(-2, -1)]) + abs(pieces[(-1, 1)]) + abs(sp.integrate(cellexpr(A0, B0, 0), (x, 0, 1)) + 4) + pieces[(2, 3)]    # [1,2]를 [0,1]에 대응
a_flip = sp.solve(sp.Eq(cellexpr(a, b, 0).subs(x, -1), contL + 4), a)[0]   # 연속에서 +4를 반대쪽에
b_flip = sp.solve(sp.Eq(I35.subs(a, a_flip), R(22, 3)), b)[0]
w_aflip = area(a_flip, b_flip, -2, 3)
w_map23 = abs(pieces[(-2, -1)]) + abs(pieces[(-1, 1)]) + abs(pieces[(1, 2)]) + abs(sp.integrate(cellexpr(A0, B0, 0), (x, -1, 0)) + 4)   # [2,3]을 [−1,0]에 대응
w_left = abs(F_int(A0, B0, -2, 1))                                     # 오른쪽 칸 [1,3]을 빠뜨림
check(w_signed == R(50, 3) and w_zero0 == R(50, 3), f'오답 ②: 부호 안 나눔 {w_signed}, 영점을 x=0에 둠 {w_zero0}')
check(w_stop2 == R(52, 3) and w_map12 == R(52, 3), f'오답 ③: x=2에서 멈춤 {w_stop2}, [1,2] 대응 착각 {w_map12}')
check((a_flip, b_flip) == (-2, -4) and zeros(a_flip, b_flip) == [2] and w_aflip == R(56, 3) and w_map23 == R(56, 3),
      f'오답 ⑤: 연속 +4 반대쪽 (a, b)=({a_flip}, {b_flip}) 넓이 {w_aflip}, [2,3] 대응 착각 {w_map23}')
check(w_left == 16, f'오답 ①(약한 경로): x=1까지만 {w_left}')
check([ch.index(v) + 1 for v in (w_left, w_signed, w_stop2, w_aflip)] == [1, 2, 3, 5], '오답 네 값이 선지 ①②③⑤')
check(sorted(cnum(w) for w in IT['wrongs']) == [w_signed, w_stop2, w_aflip] and all(w in IT['choices'] for w in IT['wrongs']),
      f"wrongs {IT['wrongs']} = 실제 경로 값(50/3, 52/3, 56/3), 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']) and '① \\(16\\)' in W, 'wrong 근거에 선지 번호와 값')
# 선지 밖 경로(기록)
b_slip = sp.solve(sp.Eq(I35.subs(a, 2) - 8, R(22, 3)), b)[0]          # 길이 2를 곱하지 않음: +16 대신 +8
w_orig = area(2, b_slip, -2, 3)
w14 = abs(sp.integrate(cellexpr(A0, B0, 0), (x, 0, 1))) + abs(pieces[(-1, 1)]) + abs(pieces[(1, 2)]) + pieces[(2, 3)]   # [−2,−1]을 [0,1]로 옮기며 −4 빠뜨림
w22 = abs(pieces[(-2, -1)]) + abs(pieces[(-1, 1)]) + abs(sp.integrate(cellexpr(A0, B0, 0), (x, -1, 0))) + pieces[(2, 3)]   # [1,2]를 [−1,0]으로 옮기며 +4 빠뜨림
check(b_slip == 0 and w_orig == R(38, 3), f'선지 밖: 적분 조건에서 길이를 곱하지 않으면 b={b_slip}(원문 함수), 넓이 {w_orig} = 원문 답')
check((w14, w22) == (14, 22) and all(v not in ch for v in (w_orig, w14, w22)), f'선지 밖: 원문 답 {w_orig}, ±4 누락 {w14} · {w22}')

# ---------- 조건 빼 보기
def ablation(name, res, why):
    global ok
    if res == 'undef':
        msg = f'필요(정해지지 않음; {why})'
    elif res == ANS:
        msg = f'군더더기(답 그대로; {why})'
        ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {res}; {why})'
    print(f'ABLATION 17 {name}: {msg}')


# (1) 연속 삭제: a 자유, b는 적분 조건(a와 무관)으로 −4 → a마다 넓이가 다름
vals_noC = {av: area(av, -4, -2, 3) for av in (2, 4)}
check(len(set(vals_noC.values())) == 2, f'연속 삭제: a=2 → {vals_noC[2]}, a=4 → {vals_noC[4]}')
ablation('연속 삭제', 'undef', f'a가 정해지지 않음(a=2: {vals_noC[2]}, a=4: {vals_noC[4]})')
# (2) 적분 조건 삭제: b 자유
vals_noI = {bv: area(2, bv, -2, 3) for bv in (-4, 0, -8)}
check(len(set(vals_noI.values())) == 3, f'적분 조건 삭제: b별 넓이 {vals_noI}')
ablation('∫₃⁵f=22/3 삭제', 'undef', f'b가 정해지지 않음 {vals_noI}')
# (3) 이동 조건 삭제: x≥1의 f가 없음
ablation('f(x+2)−f(x)=4 삭제', 'undef', '[−1,1) 밖의 f가 정해지지 않음')
# (4) 이동량 4 → 0(주기함수): 연속이면 a=0, 적분 조건이 b를 다르게 정함
sol0 = sp.solve([sp.Eq(cellexpr(a, b, 0, 0).subs(x, 1), cellexpr(a, b, 1, 0).subs(x, 1)),
                 sp.Eq(sp.integrate(cellexpr(a, b, 2, 0), (x, 3, 5)), R(22, 3))], [a, b], dict=True)
ablation('이동량 4 → 0', f"a={sol0[0][a]}, b={sol0[0][b]}" if sol0 else 'undef', '주기함수가 되어 함수가 달라짐(넓이도 달라짐)')
# (5) 경계 x=−2 → x=0 (원문 영점 자리)
ablation('경계 x=−2 → x=0', area(A0, B0, 0, 3), '왼쪽 경계가 일함')
ablation('경계 x=3 → x=2', area(A0, B0, -2, 2), '오른쪽 경계가 일함(부호 바뀌는 조각이 사라짐)')

# ---------- 우회로 여섯
# ① 정수 짐작: 정수 선지가 둘(정답만 정수가 아님), |∫|=50/3 위의 첫 정수 17은 선지 밖
ints = [c for c in ch if c.is_integer]
first_int = sp.floor(w_signed) + 1
check(len(ints) == 2 and first_int == 17 and first_int not in ch, f'우회 ① 정수 짐작: 정수 선지 {ints} 둘, 넓이 > 50/3 의 첫 정수 {first_int}는 선지 밖')
# ② 범위 논법: 넓이 > |∫| 로 남는 선지
left = [c for c in ch if c > w_signed]
check(len(left) == 3 and ANS in left, f'우회 ② 범위 논법: 넓이 > 50/3 으로 남는 선지 {left} (셋)')
# 넓이 ≥ ∫ over 음수 구간 하한(원문 넓이 등) 같은 어림: [−1,1] 한 칸만 보고는 26/3, 선지 모두 남음
check(all(c > R(26, 3) for c in ch), '어림 하한 26/3 으로 지워지는 선지 없음')
# ③ 구간 끝 일치: 조건 [3,5]와 넓이 [−2,3]이 끝 3 공유 → ∫₋₂⁵f 도 b에 따라 달라짐
tot = sp.simplify(sp.integrate(cellexpr(2, b, -1), (x, -2, -1)) + sum(sp.integrate(cellexpr(2, b, n), (x, 2*n - 1, 2*n + 1)) for n in range(0, 3)))
check(sp.diff(tot, b) != 0, f'우회 ③ 구간 끝 일치: ∫₋₂⁵f = {tot} 이 b에 따라 달라져 끝 3 공유로 지름길 없음')
# ④ 선지 소거: 갈래 후보 없음 — (a, b)가 조건 하나씩으로 정해짐. 조건 하나만 쓰면 넓이가 선지 여럿/선지 밖으로 갈림
check(len(SOL) == 1, '우회 ④ 선지 소거: 갈래 후보 없음((a, b) 하나), 조건을 빼면 값이 갈림(ABLATION)')
# ⑤ 선지 역대입: 넓이 A(b)에서 선지 값의 b를 구해도 적분 조건으로 다시 확인해야 함
Ab = {bv: area(2, bv, -2, 3) for bv in (-4, -3, -5, 0, -8)}
check(Ab[-4] == 18 and len(set(Ab.values())) == len(Ab), f'우회 ⑤ 선지 역대입: 넓이는 b의 함수 {Ab} — 역대입도 b 계산과 적분 조건 확인이 필요')
# ⑥ 첫 갈래 정답 금지: 먼저 잡기 쉬운 원문 함수(b=0) · 원문 영점(x=0) 경로는 오답 값
check(w_orig != ANS and w_zero0 != ANS, f'우회 ⑥ 첫 갈래: 원문 함수 {w_orig}, 원문 영점 {w_zero0} — 정답 아님')

# ---------- 원문 J33 확인
o = F.I['J33']
oans = o[1]['①②③④⑤'.index(o[2])]
aJ = sp.solve(sp.Eq((-x**2 + a*x).subs(x, 1), (-x**2 + a*x).subs(x, -1) + 4), a)[0]
AJ = abs(F_int(aJ, 0, -2, 0))
BJ = F_int(aJ, 0, 0, 3)
check(aJ == 2 and AJ == R(14, 3) and BJ == 8 and AJ + BJ == R(38, 3),
      f'원문 J33: a=2, A=14/3, B=8, A+B=38/3 (원문 정답 {o[2]} {oans})')
check(oans == r'\dfrac{38}3', '원문 선지 정답 값 38/3')

print('ALL OK' if ok else 'SOME FAIL')
