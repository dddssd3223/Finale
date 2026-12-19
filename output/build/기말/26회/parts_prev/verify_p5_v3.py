# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'J33-3' 검증 · author='claude'
# 정답 · 유일성(정확 + 수치 전수) · sol 수치 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J33 확인
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_v3.py'), encoding='utf-8').read()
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
check(not re.search(r'a\s*=\s*2|b\s*=\s*-?4|62|x\s*=\s*[24]|영점|주기|가짜', head), '머리 주석에 풀이(매개변수 · 영점 · 답) 없음')
body = IT['body']
check(body.count('?') == 1 and '보기' not in body and '오직' not in body and r'\sum' not in body and '합' not in body.replace('집합', '') and 'cond' not in IT,
      '묻는 값 하나 · 보기 없음 · 오직 없음 · Σ/합 없음')
check('<br>' not in body and '<div' not in body and r'\[' not in body, '본문에 들여쓴 줄 · <br> · 줄 바꾼 식 없음')
check(r'f(x+2)-f(x)=4' in body and r'-x^2+ax+b' in body and r'\int_{5}^{7}' in body and r'\frac{46}{3}' in body and 'x=-2' in body and 'x=4' in body,
      '본문 조건: f(x+2)−f(x)=4, −x²+ax+b, ∫₅⁷f=46/3, 경계 x=−2, x=4')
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




def area_cells(av, bv, p, q, drift=4):
    """칸 경계와 칸 안 영점에서 모두 나눈 넓이(연속이 아닌 오답 함수에도 씀)"""
    s = 0
    for n in range(-6, 7):
        lo, hi = max(sp.sympify(p), 2*n - 1), min(sp.sympify(q), 2*n + 1)
        if lo >= hi:
            continue
        e = cellexpr(av, bv, n, drift)
        zs = sorted([r for r in sp.solve(e, x) if r.is_real and lo < r < hi], key=float)
        pts = [lo] + zs + [hi]
        s += sum(abs(sp.integrate(e, (x, u, v))) for u, v in zip(pts, pts[1:]))
    return sp.simplify(s)


# ---------- 정확 해석: 연속 → a, 적분 조건 → b (일반 a, b로 연립)
contL = cellexpr(a, b, 0).subs(x, 1)             # x→1− (칸 0)
contR = cellexpr(a, b, 1).subs(x, 1)             # f(1) (칸 1, = f(−1)+4)
eq1 = sp.Eq(contL, contR)
check(sp.simplify(contR - (cellexpr(a, b, 0).subs(x, -1) + 4)) == 0, 'f(1) = f(−1)+4 (이동 조건)')
check(all(sp.simplify((cellexpr(a, b, n).subs(x, 2*n + 1) - cellexpr(a, b, n + 1).subs(x, 2*n + 1)) - (contL - contR)) == 0 for n in range(-4, 5)),
      '모든 홀수 점의 연속 조건이 같은 식 하나')
I57 = sp.integrate(cellexpr(a, b, 3), (x, 5, 7))
eq2 = sp.Eq(I57, R(46, 3))
SOL = sp.solve([eq1, eq2], [a, b], dict=True)
check(len(SOL) == 1 and SOL[0] == {a: 2, b: -4}, f'(a, b) 연립의 해가 하나: {SOL}')
A0, B0 = 2, -4
check(sp.simplify(I57 - (24 - R(2, 3) + 2*b)) == 0, '∫₅⁷f = 24 − 2/3 + 2b (a와 무관)')
check(sp.diff(I57, a) == 0, '적분 조건은 a를 정하지 않음(연속이 a를 정함)')

g0 = cellexpr(A0, B0, 0) - 2*x
check(all(sp.expand((cellexpr(A0, B0, n) - 2*x) - g0.subs(x, x - 2*n)) == 0 for n in range(-4, 5)), 'f(x) − 2x 는 주기 2 (g = −t² − 4)')
check(sp.integrate(g0, (x, -1, 1)) == -R(26, 3), '한 주기 ∫g = −26/3')

# 영점 · 증가 · 가짜 근
Z = zeros(A0, B0)
check(Z == [2], f'영점 x = {Z} (하나)')
check(all(sp.diff(cellexpr(A0, B0, n), x).subs(x, xv) >= 0 for n in range(-4, 5) for xv in [2*n - 1 + R(i, 10) for i in range(20)]), 'f′ ≥ 0 (각 칸) → f 증가')
check(cellexpr(A0, B0, 0).subs(x, 0) == -4 and cellexpr(A0, B0, 1).subs(x, 2) == 0, 'f(0) = −4, f(2) = 0')
c1 = sp.expand(cellexpr(A0, B0, 1))
check(sp.expand(c1 + (x - 2)*(x - 4)) == 0 and sp.solve(c1, x) == [2, 4], '칸 [1,3)의 식 −(x−2)(x−4): 근 2, 4')
check(cellexpr(A0, B0, 2).subs(x, 4) == 4 and cellexpr(A0, B0, 2).subs(x, 3) == 1 and 4 not in Z, '가짜 근: x=4는 칸 [3,5)에 있고 f(4)=4, f(3)=1 (영점 아님)')
check(sp.expand(cellexpr(A0, B0, 2) - (-x**2 + 10*x - 20)) == 0, '칸 [3,5)의 식 −x²+10x−20')

ANS = area(A0, B0, -2, 4)
check(ANS == R(62, 3) and area_cells(A0, B0, -2, 4) == ANS, f'넓이 = {ANS}')
XX = np.linspace(-2, 4, 2_400_001)
nn = np.floor((XX + 1)/2)
TT = XX - 2*nn
FX = -TT**2 + 2*TT - 4 + 4*nn
num_area = np.trapezoid(np.abs(FX), XX) if hasattr(np, 'trapezoid') else np.trapz(np.abs(FX), XX)
check(abs(num_area - 62/3) < 1e-6, f'수치 넓이 {num_area:.8f}')
XS = np.linspace(-6, 6, 1201)
fN = lambda v: -(v - 2*np.floor((v + 1)/2))**2 + 2*(v - 2*np.floor((v + 1)/2)) - 4 + 4*np.floor((v + 1)/2)
check(np.max(np.abs(fN(XS + 2) - fN(XS) - 4)) < 1e-9, '수치: f(x+2) − f(x) = 4')
check(all(abs(fN(o - 1e-9) - fN(o)) < 1e-6 for o in range(-5, 6, 2)), '수치: 홀수 점에서 연속')

grid = [(av, bv) for av in [R(i, 4) for i in range(-24, 25)] for bv in [R(j, 4) for j in range(-40, 41)]
        if contL.subs({a: av, b: bv}) == contR.subs({a: av, b: bv}) and I57.subs({a: av, b: bv}) == R(46, 3)]
check(grid == [(2, -4)], f'격자 전수(a, b ∈ 1/4 간격): {grid}')

# ---------- sol 문자열 대조
S = IT['sol']
facts = [
    (sp.solve(eq1, a) == [2], r'a=2', '연속 → a=2'),
    (sp.solve(sp.Eq(24 - R(2, 3) + 2*b, R(46, 3)), b) == [-4], r'b=-4', '적분 조건 → b=−4'),
    (sp.integrate(2*x, (x, 5, 7)) == 24, r'24-\frac23+2b', '∫₅⁷2x = 24'),
    (F_int(A0, B0, -2, 2) == -R(52, 3), r'-\frac{52}3', '∫₋₂²f = −52/3'),
    (F_int(A0, B0, 2, 4) == R(10, 3) and sp.integrate(2*x, (x, 2, 4)) == 12, r'12-\frac{26}3=\frac{10}3', '∫₂⁴f = 12 − 26/3 = 10/3'),
    (cellexpr(A0, B0, 2).subs(x, 4) == 4, r'f(4)=f(2)+4=4', 'f(4) = 4'),
]
for cond, token, msg in facts:
    check(cond and token in S, f'sol 대조: {msg} ("{token}")')
check(r'\dfrac{62}3' in S and 'f(2)=f(0)+4=0' in S, 'sol: f(2)=f(0)+4=0, 답 62/3')

# ---------- 선지
def cnum(c):
    m = re.fullmatch(r'\\dfrac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(m[1]), int(m[2])) if m else sp.Integer(int(c))


ch = [cnum(c) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {2}, f'선지 {ch} 오름차순 공차 2')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]}")
check(IT['ans'] == 3, '정답 ③ (분담표 목표)')
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')
cdig = set(re.findall(r'\d+', ' '.join(IT['choices'])))
check('46' not in cdig and R(46, 3) not in ch, f'조건값 46/3이 선지 숫자 {sorted(cdig, key=int)}와 겹치지 않음')

# ---------- 오답 경로
pieces = {(-2, -1): F_int(A0, B0, -2, -1), (-1, 1): F_int(A0, B0, -1, 1), (1, 2): F_int(A0, B0, 1, 2), (2, 3): F_int(A0, B0, 2, 3), (3, 4): F_int(A0, B0, 3, 4)}
check(pieces == {(-2, -1): -R(22, 3), (-1, 1): -R(26, 3), (1, 2): -R(4, 3), (2, 3): R(2, 3), (3, 4): R(8, 3)}, f'조각 정적분 {pieces}')
check(sum(abs(v) for v in pieces.values()) == ANS and r'\frac{22}3+\frac{26}3+\frac43+\frac23+\frac83=\frac{62}3' in S, 'sol 다른 풀이: 다섯 조각')
for n_, e_ in ((-1, -x**2 - 2*x - 8), (0, -x**2 + 2*x - 4), (1, -x**2 + 6*x - 8), (2, -x**2 + 10*x - 20)):
    check(sp.expand(cellexpr(A0, B0, n_) - e_) == 0, f'칸 {n_}의 식 {e_}')
check(all(t_ in S for t_ in ('-x^2-2x-8', '-x^2+2x-4', '-x^2+6x-8=-(x-2)(x-4)', '-x^2+10x-20', '다른 풀이')), 'sol에 칸별 식을 직접 쓰는 풀이')
base = lambda: sum(abs(v) for v in pieces.values())
w_fake = base() - pieces[(3, 4)] + sp.integrate(c1, (x, 3, 4))                                  # 칸 [1,3) 식을 x=4까지 이어 씀
w_half = base() - pieces[(3, 4)] + sp.integrate(cellexpr(A0, B0, 0) + 8, (x, 0, 1))             # [3,4]를 [0,1]에 대응
w_left0 = base() - abs(pieces[(-2, -1)]) + abs(sp.integrate(cellexpr(A0, B0, 0), (x, 0, 1)))    # [−2,−1]을 [0,1]로 옮기며 −4 빠뜨림
w_r4 = base() - pieces[(3, 4)] + sp.integrate(cellexpr(A0, B0, 0) + 4, (x, -1, 0))              # [3,4]에 +4만
w_r12 = base() - pieces[(3, 4)] + sp.integrate(cellexpr(A0, B0, 0) + 12, (x, -1, 0))            # [3,4]에 +12
a_flip = sp.solve(sp.Eq(cellexpr(a, b, 0).subs(x, -1), contL + 4), a)[0]
b_flip = sp.solve(sp.Eq(I57.subs(a, a_flip), R(46, 3)), b)[0]
w_aflip = area_cells(a_flip, b_flip, -2, 4)
check(sp.integrate(c1, (x, 3, 4)) == R(2, 3) and w_fake == R(56, 3), f'오답 ②: 가짜 근(칸 식 이어 씀) {w_fake}')
check(sp.integrate(cellexpr(A0, B0, 0) + 8, (x, 0, 1)) == R(14, 3) and w_half == R(68, 3), f'오답 ④: 반쪽 대응 착각 {w_half}')
check(w_left0 == R(50, 3) and w_r4 == R(50, 3), f'오답 ①: 왼쪽 조각 −4 누락 {w_left0}, 오른쪽 조각 +4만 {w_r4}')
check((a_flip, b_flip) == (-2, -4) and w_aflip == R(74, 3) and w_r12 == R(74, 3), f'오답 ⑤: 연속 +4 반대쪽 (a, b)=({a_flip}, {b_flip}) {w_aflip}, +12 {w_r12}')
check([ch.index(v) + 1 for v in (w_left0, w_fake, w_half, w_aflip)] == [1, 2, 4, 5], '오답 네 값이 선지 ①②④⑤')
check(sorted(cnum(w) for w in IT['wrongs']) == sorted([w_left0, w_fake, w_half, w_aflip]) and all(w in IT['choices'] for w in IT['wrongs']),
      f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
# 선지 밖 경로(기록)
w_signed = abs(F_int(A0, B0, -2, 4))
w_zero0 = abs(F_int(A0, B0, -2, 0)) + abs(F_int(A0, B0, 0, 4))
w_stop2 = abs(F_int(A0, B0, -2, 2))
w_old3 = area(A0, B0, -2, 3)
b_slip = sp.solve(sp.Eq(I57.subs(a, 2) - 12, R(46, 3)), b)[0]
w_slip = area(2, b_slip, -2, 4)
check((w_signed, w_zero0, w_stop2, w_old3) == (14, 14, R(52, 3), 18) and all(v not in ch for v in (w_signed, w_stop2, w_old3)),
      f'선지 밖: 부호 안 나눔 {w_signed}, 영점 x=0 {w_zero0}, x=2에서 멈춤 {w_stop2}, 원문 경계 x=3 {w_old3}')
check(b_slip == 2 and not w_slip.is_rational, f'선지 밖: 길이 2를 곱하지 않으면 b={b_slip}, 넓이 무리수')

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


vals_noC = {av: area_cells(av, -4, -2, 4) for av in (2, 4)}
check(len(set(vals_noC.values())) == 2, f'연속 삭제: a=2 → {vals_noC[2]}, a=4 → {vals_noC[4]}')
ablation('연속 삭제', 'undef', f'a가 정해지지 않음(a=2: {vals_noC[2]}, a=4: {vals_noC[4]})')
vals_noI = {bv: area(2, bv, -2, 4) for bv in (-4, 0, -8)}
check(len(set(vals_noI.values())) == 3, f'적분 조건 삭제: b별 넓이 {vals_noI}')
ablation('∫₅⁷f=46/3 삭제', 'undef', f'b가 정해지지 않음 {vals_noI}')
ablation('f(x+2)−f(x)=4 삭제', 'undef', '[−1,1) 밖의 f가 정해지지 않음')
sol0 = sp.solve([sp.Eq(cellexpr(a, b, 0, 0).subs(x, 1), cellexpr(a, b, 1, 0).subs(x, 1)),
                 sp.Eq(sp.integrate(cellexpr(a, b, 3, 0), (x, 5, 7)), R(46, 3))], [a, b], dict=True)
ablation('이동량 4 → 0', f"a={sol0[0][a]}, b={sol0[0][b]}" if sol0 else 'undef', '주기함수가 되어 함수가 달라짐')
ablation('경계 x=−2 → x=0', area(A0, B0, 0, 4), '왼쪽 경계가 일함')
ablation('경계 x=4 → x=3 (2판)', area(A0, B0, -2, 3), '오른쪽 칸 가운데 조각이 일함')
check(area(A0, B0, -2, 3) != ANS and area(A0, B0, -2, 5) != ANS, '경계 x=4가 일함(3, 5와 다름)')

# ---------- 우회로 여섯
ints = [c for c in ch if c.is_integer]
check(ints == [] and w_signed not in ch, f'우회 ① 정수 짐작: 정수 선지 없음, 습관 값 {w_signed}(정수) 선지 밖')
left = [c for c in ch if c > w_signed]
check(len(left) == 5, f'우회 ② 범위 논법: 넓이 > {w_signed} 로 지워지는 선지 없음')
tot = sp.simplify(sum(F_int(2, b, p_, q_) for p_, q_ in ((-2, -1), (-1, 1), (1, 3), (3, 4))))
check(sp.diff(tot, b) != 0 and not ({5, 7} & {-2, 4}), f'우회 ③ 구간 끝 일치: 조건 [5,7] · 넓이 [−2,4] 끝 공유 없음, ∫₋₂⁴f = {tot}')
check(len(SOL) == 1, '우회 ④ 선지 소거: 갈래 후보 없음((a, b) 하나), 조건을 빼면 값이 갈림(ABLATION)')
Ab = {bv: area(2, bv, -2, 4) for bv in (-4, -3, -5, -8)}
check(Ab[-4] == ANS and len(set(Ab.values())) == len(Ab), f'우회 ⑤ 선지 역대입: 넓이는 b의 함수 {Ab}')
w_orig = area(2, 0, -2, 4)
check(w_orig != ANS and w_zero0 != ANS and w_fake != ANS, f'우회 ⑥ 첫 갈래: 원문 함수 {w_orig}, 원문 영점 {w_zero0}, 가짜 근 {w_fake} — 정답 아님')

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
