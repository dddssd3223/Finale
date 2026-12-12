# -*- coding: utf-8 -*-
# 29회 17번 후보 K3 (I65 변형) 검증 · author='claude'
# 정답 · 갈래 전수(기호 + 격자) · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 가까운 원문 · N제 식 대조 · 원문 I65 재현
import os, sys, re
from fractions import Fraction as Fr
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K3.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, C, a, al, be = sp.symbols('x C a alpha beta', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


XM, XN, MIN, K, V, X0 = 5, 7, 70, 2, 24, 1      # 본문: 극대 자리, 극소 자리, 극솟값, g'(3)=9, 묻는 점

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K3' and IT['key'] == 'I65' and IT['level'] == '최상' and IT['ans'] == 5, 'cand K3 · key I65 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'갈래|대칭|a=|p=|접', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '교점', r'\int', '|', '넓이', '접선', '최솟값', '최댓값', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '처음으로', '닫힌구간', '열린구간'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\[\(\[][^\)\]]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check('f(x-p)+q' in full and r'x=5' in full and r'x=7' in full and r'극솟값 \(70\)' in full and "g'(2)=24" in full and r'g(1)' in full, '본문 수치 대조')


# ---------- 모형: f'=3(x-A)(x-B) (A<B), 이음점 a, 이동 p, q는 연속에서
def fprime(z, A, B):
    return 3 * (z - A) * (z - B)


def build(A, B, a_, p_=None, Cv=0):
    f = sp.integrate(3 * (x - A) * (x - B), x) + Cv
    p = 2 * a_ - A - B if p_ is None else p_
    q = f.subs(x, a_) - f.subs(x, a_ - p)
    return f, p, q, f.subs(x, x - p) + q


def extrema(A, B, a_, p_=None):
    """g가 극값을 갖는 (x, 종류): 조각마다 도함수의 근을 직접 구해 범위와 부호 변화를 본다."""
    f, p, q, gr = build(A, B, a_, p_)
    res = []
    for piece, inside in ((f, lambda z: z < a_), (gr, lambda z: z > a_)):
        d = sp.diff(piece, x)
        for r in sp.solve(d, x):
            if r.is_real and inside(r):
                s2 = sp.diff(d, x).subs(x, r)
                if s2 != 0: res.append((r, 'max' if s2 < 0 else 'min'))
    dl, dr = sp.diff(f, x).subs(x, a_), sp.diff(gr, x).subs(x, a_)
    if dl == dr == 0:                      # 이음점에서 미분계수 0: 좌우 부호 비교
        e = R(1, 1000)
        sl, sr = sp.diff(f, x).subs(x, a_ - e), sp.diff(gr, x).subs(x, a_ + e)
        if sl * sr < 0: res.append((a_, 'max' if sl > 0 else 'min'))
    return sorted(res, key=lambda t: t[0])


def gval(A, B, a_, x0, p_=None, q_=None, minval=MIN):
    f, p, q, gr = build(A, B, a_, p_, C)
    if q_ is not None: gr = f.subs(x, x - p) + q_
    Cv = sp.solve(sp.Eq(gr.subs(x, XN), minval), C)[0]
    return (f if x0 < a_ else gr).subs({x: x0, C: Cv})


# ---------- 이음 조건: f'(a)=f'(a-p) ⇔ p=0 또는 p=2a-A-B, 그리고 접힘 g'(x)=f'(2a-x)
pp = sp.symbols('pp', real=True)
solp = sp.solve(sp.Eq(fprime(a, al, be), fprime(a - pp, al, be)), pp)
check(set(sp.simplify(s) for s in solp) == {0, sp.simplify(2 * a - al - be)}, f'이음 조건의 해 p={solp}')
check(sp.expand(fprime(x - (2 * a - al - be), al, be) - fprime(2 * a - x, al, be)) == 0, "x≥a에서 g'(x)=f'(x-p)=f'(2a-x) (접힘)")

# ---------- 정답 함수
A0, B0, a0 = -2, 0, R(5, 2)
f0, p0, q0, gr0 = build(A0, B0, a0, Cv=C)
check(p0 == 7 and q0 == R(259, 4), f'p={p0}, q={q0}')
check(extrema(A0, B0, a0) == [(-2, 'max'), (0, 'min'), (5, 'max'), (7, 'min')], f'g의 극점 {extrema(A0, B0, a0)}')
C0 = sp.solve(sp.Eq(gr0.subs(x, XN), MIN), C)[0]
check(C0 == R(21, 4), f'f(0)=C={C0}')
check(sp.diff(f0, x).subs(x, K) == V and K < a0, "g'(2)=f'(2)=24 (2<a)")
check(sp.diff(f0, x).subs(x, a0) == sp.diff(gr0, x).subs(x, a0) and f0.subs(x, a0) == gr0.subs(x, a0), 'x=a에서 연속 · 미분가능')
ans = gval(A0, B0, a0, X0)
check(ans == R(37, 4) and X0 < a0, f'g(1)=f(1)={ans}')
check(gr0.subs({x: XM, C: C0}) == 74 and gr0.subs({x: XN, C: C0}) == 70, '극댓값 g(5)=74, 극솟값 g(7)=70')

# ---------- 갈래 전수(기호): (가)의 출처 네 갈래 + p=0
# 극점: 왼쪽 A(극대, A<a), B(극소, B<a) · 오른쪽 2a-B(극대, B<a), 2a-A(극소, A<a)
found = []
# p=0: g=f
check(fprime(K, XM, XN) == 45 != V, 'p=0(g=f): 극점 5, 7 → g\'(2)=45≠24')
# (i) A=5, B=7, a>7
check(fprime(K, 5, 7) == 45, '갈래 1 (f의 극점 5 · 7, a>7): g\'(2)=45≠24 → (나)가 버림')
# (ii) A=5 (a>5), 2a-A=7 → a=6
b2 = sp.solve(sp.Eq(fprime(K, 5, be), V), be)
check(b2 == [R(14, 3)] and b2[0] < 5, f'갈래 2 (A=5, a=6): β={b2} < α → 버림')
# (iii) B=7 (a>7), 2a-B=5 → a=6
check(sp.solve(sp.Eq(2 * a - 7, 5), a) == [6] and not 6 > 7, '갈래 3 (B=7, a>7, 2a-B=5): a=6이라 모순')
# (iv) 2a-B=5, 2a-A=7, B<a ⇔ a<5
Aiv, Biv = 2 * a - 7, 2 * a - 5
check(sp.simplify(fprime(2 * a - K, Aiv, Biv)) == 45, "갈래 4, a≤2: g'(2)=f'(2a-2)=45≠24")
s4 = sorted(sp.solve(sp.Eq(fprime(K, Aiv, Biv), V), a))
check(s4 == [R(5, 2), R(11, 2)], f"갈래 4, a>2: g'(2)=f'(2)=24 → a={s4}")
good4 = [s for s in s4 if K < s < 5]
check(good4 == [R(5, 2)], '조각 범위(β<a ⇔ a<5) → a=5/2만 남음')
check(extrema(4, 6, R(11, 2)) == [(4, 'max'), (7, 'min')], f'a=11/2이면 g의 극점은 {extrema(4, 6, R(11, 2))} — x=5에서 극대가 아님')

# ---------- 갈래 전수(격자): A<B, a를 1/4 간격으로, p는 이음 조건의 두 해
vals = [Fr(n, 4) for n in range(-48, 73)]
hits = []
for A in vals:
    for B in vals:
        if B <= A: continue
        for a_ in vals:
            mx, mn = [], []
            if A < a_: mx.append(A); mn.append(2 * a_ - A)
            if B < a_: mn.append(B); mx.append(2 * a_ - B)
            if XM in mx and XN in mn:
                gp = fprime(K, A, B) if K < a_ else fprime(2 * a_ - K, A, B)
                if gp == V: hits.append((A, B, a_))
check(hits == [(Fr(-2), Fr(0), Fr(5, 2))], f'격자 {len(vals)}^3: (가)(나)에 맞는 (α, β, a)는 {hits} 하나')
import random
random.seed(7)
okf = True
for _ in range(60):                         # 극점 공식 검산: 무작위 (A, B, a)에서 직접 구한 극점과 대조
    A, B, a_ = sorted(random.sample(range(-12, 20), 2)) + [R(random.randint(-30, 50), 2)]
    if 2 * a_ - A - B == 0: continue
    mine = []
    if A < a_: mine += [(sp.Integer(A), 'max'), (2 * a_ - A, 'min')]
    if B < a_: mine += [(sp.Integer(B), 'min'), (2 * a_ - B, 'max')]
    okf &= sorted(mine, key=lambda t: t[0]) == extrema(A, B, a_)
check(okf, '극점 공식(왼쪽 α · β, 오른쪽 2a-β · 2a-α)을 무작위 60개에서 직접 계산과 대조')


# ---------- 선지
def val(c):
    c = re.sub(r'\s', '', c)
    mt = re.fullmatch(r'(-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(mt[2]), int(mt[3])) * (-1 if mt[1] else 1) if mt else R(c)


ch = [val(c) for c in IT['choices']]
check(ch == [R(109, 4), R(91, 4), R(73, 4), R(55, 4), R(37, 4)] and {ch[i] - ch[i + 1] for i in range(4)} == {R(9, 2)}, f'선지 내림차순 공차 9/2 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ⑤ = 37/4')
check(ans not in (5, 7, 70, 2, 24, 1), '정답 ≠ 본문 수')
check(ans == min(ch), '정답은 가장 큰 선지가 아님(가장 작은 선지, 후보 둘 중 작은 쪽)')
check(all(s in IT['sol'] for s in ('(2a-5)(2a-11)=0', r'\dfrac{259}4', r'\dfrac{21}4', r'\dfrac{37}4', "f'(2a-x)", r'\dfrac{14}3')), 'sol의 식 대조')

# ---------- 오답 경로 · 짐작 값 ≠ 정답 (같으면 실패)
guess = {}
guess['작은 근 p=1 (a=11/2, 정수 짐작)'] = gval(4, 6, R(11, 2), X0)
fh = sp.integrate(fprime(x, 5, 7), x)
guess['첫 갈래(극점이 f의 것, (나)를 버림)'] = fh.subs(x, X0) - fh.subs(x, XN) + MIN
guess['대칭 짐작 a=6 (β=14/3으로 밀고 감)'] = gval(R(14, 3), 5, 6, X0)
guess['경계 일치 a=2'] = gval(-3, -1, 2, X0)
guess['경계 일치 a=5'] = gval(3, 5, 5, X0)
guess['q를 빠뜨림'] = gval(A0, B0, a0, X0, q_=0)
guess['점대칭 중심값 누락 q=2f0(a)'] = gval(A0, B0, a0, X0, q_=2 * (f0.subs(x, a0) - C))
guess['원문 함수 대입 x^3-3x^2+C (p=5로 밀고 감)'] = gval(0, 2, R(7, 2), X0)
guess['정수 극점 대입 (4, 6)'] = gval(4, 6, R(11, 2), X0)
guess['q 부호 반대'] = gval(A0, B0, a0, X0, q_=-q0)
guess['f(0)을 답함'] = C0
guess['g(2)를 옮긴 조각으로 계산'] = (gr0.subs({x: X0, C: C0}))
for nm, g in guess.items():
    g = sp.nsimplify(g)
    check(sp.simplify(g - ans) != 0, f'짐작 [{nm}] 값 {g} ≠ 정답 {ans}')
    inch = any(sp.simplify(g - c) == 0 for c in ch)
    far = abs(g - ans) > R(1, 2)
    check(inch or far, f'    그 값은 {"선지에 있음" if inch else "선지 밖 · 정답과 " + str(abs(g - ans)) + " 떨어짐(공차의 절반 초과)"}')
wr = [val(w) for w in IT['wrongs']]
check(wr == [R(91, 4)] and all(w in ch for w in wr) and guess['작은 근 p=1 (a=11/2, 정수 짐작)'] == R(91, 4) == guess['정수 극점 대입 (4, 6)'], '실제 경로 오답 ② 91/4(p=1, 정수 극점 4 · 6)가 선지에 있음')
check(fprime(K, 0, 2) == 0 != V and guess['원문 함수 대입 x^3-3x^2+C (p=5로 밀고 감)'] not in ch, "원문 함수 x^3-3x^2+C: f'(2)=0≠24라 (나)에 맞지 않음, 밀고 간 값은 선지 밖")
ints = [(A, A + 2) for A in range(-12, 13) if fprime(K, A, A + 2) == V]
check(ints == [(-2, 0), (4, 6)], f"정수 극점(간격 2) 가운데 f'(2)=24인 것 {ints} — (4, 6)은 ②, (-2, 0)은 p=7을 알아야 닿음")

# ---------- 조건 빼 보기 (ABLATION 17)
print('ABLATION 17')
fam = [gval(2 * av - 7, 2 * av - 5, av, X0) for av in (R(5, 2), 3, 4)]
check(len(set(fam)) == 3, f'(나)를 뺌: 갈래 4에서 a=5/2, 3, 4 모두 (가)에 맞고 g(1)={fam} → 정해지지 않음')
a15 = sp.solve(sp.Eq(fprime(K, al, 7), V), al)
fa = sp.integrate(fprime(x, a15[0], 7), x)
alt = fa.subs(x, X0) - fa.subs(x, XN) + MIN
check(a15 == [R(18, 5)] and extrema(a15[0], 7, 8, 0) == [(R(18, 5), 'max'), (7, 'min')] and alt != ans, f"'x=5에서 극대'를 뺌: α=18/5, β=7, p=0도 맞고 g(1)={alt} → 값이 달라짐")
check(gval(A0, B0, a0, X0, minval=0) != ans, "'극솟값 70'을 뺌: 상수가 정해지지 않음")
# 연속만: p=1, a=4 (3<a<5)도 맞음
f1, p1, q1, g1 = build(4, 6, 4, p_=1, Cv=C)  # 2<a=4<5
ex1 = extrema(4, 6, 4, 1)
check((5, 'max') in ex1 and (7, 'min') in ex1 and sp.diff(f1, x).subs(x, K) == V and sp.diff(f1, x).subs(x, 4) != sp.diff(g1, x).subs(x, 4), f"'미분가능'을 '연속'으로: p=1, a=4도 (가)(나)에 맞음(극점 {ex1}) → 값이 둘")
check('p\\ne0' not in full, '본문에 p≠0 없음(p=0은 (나)가 버림 — 군더더기 아님)')

# ---------- 우회로 여섯
print('우회로')
check(guess['작은 근 p=1 (a=11/2, 정수 짐작)'] in ch and a0.q != 1 and q0.q != 1, '① 정수 짐작: p=1 → 91/4 (오답 ②), 정답 쪽 a · q는 정수가 아님')
check(all(0 < c < MIN for c in ch), '② 범위 논법: 다섯 모두 0과 70 사이라 지워지지 않음')
check(guess['대칭 짐작 a=6 (β=14/3으로 밀고 감)'] not in ch and guess['경계 일치 a=2'] not in ch and guess['경계 일치 a=5'] not in ch, '③ 구간 끝 · 대칭 짐작: 모두 선지 밖')
check(len({c.q for c in ch}) == 1, '④ 선지 소거: 다섯 모두 분모 4인 양수')
check(len(set(fam)) == 3, '⑤ 역대입: g(1) 값 하나로는 a가 정해지지 않고(갈래 4에서 a마다 다름) 함수를 세워야 함')
check(guess['첫 갈래(극점이 f의 것, (나)를 버림)'] not in ch and abs(guess['첫 갈래(극점이 f의 것, (나)를 버림)'] - ans) > 1, '⑥ 첫 갈래: (나)에 막힘, 밀고 가면 -38(선지 밖). 옮긴 조각 + 작은 근은 ②')

# ---------- 가까운 원문 · N제의 핵심 식이 그대로 나오지 않음
fp0 = lambda z: fprime(z, A0, B0)
check(fp0(p0) != 0 and fp0(p0) != fp0(0), "원문 I65 ㄴ · N제 468: f'(p)=f'(0)=0이 성립하지 않음(p=7)")
check(p0 != B0 - A0, 'N제 464: p=k(극점 사이 거리)가 아님')
pq = sp.symbols('pq')
check(sp.expand(3 * (pq - 3) * (pq - 5) - 24 - 3 * (pq - 1) * (pq - 7)) == 0 and sp.expand(9 * pq**2 - 3 * pq - 6).subs(pq, 7) != ans, 'N제 471: 방정식은 3(p-3)(p-5)=24(근 1, 7)이고 9p²-3p-6의 최솟값 꼴이 아님')
nj = open('/home/user/Finale/output/N제/미적분1_기말_N제_06_부정적분과정적분.md', encoding='utf-8').read()
sec = nj[nj.index('## I65'):]
sec = sec[:sec.index('\n## ', 5)] if '\n## ' in sec[5:] else sec
check('f(x-p)+q' not in sec and r'x&lt;a' not in sec and '(x<a)' not in sec, 'N제 I65 절에 이음점 문자 a · f(x-p)+q 꼴 없음')

# ---------- 원문 I65 재현
src = F.I['I65']
fo = x**3 - 3 * x**2
pv = sp.symbols('pv', positive=True)
check(sp.diff(fo, x).subs(x, 2) == 0 and sp.solve(sp.Eq(sp.diff(fo, x).subs(x, pv), 0), pv) == [2] and src[2] == '⑤', '원문 I65 재현: ㄱ 참, ㄴ p=2 하나')
integ = sp.integrate(fo, (x, -1, 0)) + sp.integrate(fo.subs(x, x + pv) - fo.subs(x, pv), (x, 0, 1))
check(sp.factor(integ) == (pv - 2) * (3 * pv + 2) / 2, '원문 ㄷ: 정적분 (p-2)(3p+2)/2')
plain = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자 (90% 이상)')
dstep, dstrict, dmerge = (1 + 0.5 + 0.5 + 1 + 1 + 2) / 7, (0.5 + 0.5 + 0.5 + 1 + 1 + 2) / 7, (0.5 + 0.5 + 0.5 + 1 + 1 + 1) / 6
check(dstrict >= 0.78 and '6/7' in IT['note'] and '5.5/7' in IT['note'] and '4.5/6' in IT['note'], f'd_step (N1 뺌) {dstep:.2f}, [1]을 변형으로 {dstrict:.2f}, 출처 · 근 가름을 묶으면 {dmerge:.2f}(note에 적음)')
print('ALL OK' if ok else 'FAILED')
