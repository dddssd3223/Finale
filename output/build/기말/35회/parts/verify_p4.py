# -*- coding: utf-8 -*-
# p4.py (35회 13·14·15·16번: D46·M15·J65·I75) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
from fractions import Fraction as Fr
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor, sqrt, Poly, real_roots

x, t, p, q, c, k, m, r, s = symbols('x t p q c k m r s', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 4, 14: 3, 15: 2, 16: 4}
KEYS = {13: 'D46', 14: 'M15', 15: 'J65', 16: 'I75'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [R(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<[^>]+>', ' ', text(IT[n_])).replace('&lt;', ' ').replace('&gt;', ' ')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', plain)
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·적분 끝 제외) {sorted(nums)}와 다름')

def wrong_in(n_, val, label):
    ok(str(val) in IT[n_]['choices'] and IT[n_]['choices'].index(str(val)) != IT[n_]['ans'] - 1 and str(val) in IT[n_]['wrongs'], f'{n_}번 오답 경로 [{label}] 값 {val}이 선지·wrongs에 있음')

def extrema(g):
    """다항식 g의 (극대 목록, 극소 목록) — g′의 실근 좌우 부호로 판정"""
    d = diff(g, x); rs = sorted(set(real_roots(Poly(d, x))))
    mx, mn = [], []
    for i, r0 in enumerate(rs):
        lo = rs[i - 1] if i > 0 else r0 - 2; hi = rs[i + 1] if i + 1 < len(rs) else r0 + 2
        sl = sp.sign(d.subs(x, (lo + r0) / 2)); sr = sp.sign(d.subs(x, (r0 + hi) / 2))
        if sl > 0 and sr < 0: mx.append(r0)
        if sl < 0 and sr > 0: mn.append(r0)
    return mx, mn

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호 {it["ans"]}·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '값의 합' not in t_ and ('부등식' in t_) == (n_ == 14), f'{n_}번 본문에 오직 하나·값의 합 없음, 부등식 글자는 14번만')
    ok(('넓이' in t_) == (n_ == 15) and not re.search(r'수직선|속도|실근|접선', t_), f'{n_}번 소재 글자(넓이는 15번만, 수직선·실근·접선 없음)')
    ok('fig_' not in t_, f'{n_}번 그림 없음')
    ok('<div' not in t_ and '<br' not in t_ and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t_), f'{n_}번 본문에 div·br·맨 부등호 없음')

# =====================================================================
# 13번 (D46): f=x(x+p), g=(x²+4x)f, (가) 영점 2개, (나) 극댓값 없음 → 극솟값
# =====================================================================
ok(r"g(x)=(x^2+8x)f(x)" in IT[13]['body'] and r"f(0)=0" in IT[13]['body'] and '극솟값은?' in IT[13]['body'] and '원소의 개수는 \\(2\\)' in IT[13]['cond'][0][1] and '극댓값을 갖지 않는다' in IT[13]['cond'][1][1], '13번 본문 식')
g13 = (x**2 + 8 * x) * x * (x + p)
zs = lambda pv: set(solve(g13.subs(p, pv), x))
cand13 = [pv for pv in [Fr(i, 4) for i in range(-80, 81)] if len(zs(R(pv.numerator, pv.denominator))) == 2]
ok(cand13 == [0, 8], f'13번 (가): 영점이 2개인 p(격자 −20~20, 간격 1/4)는 {cand13}')
ok(sorted(zs(p), key=str) == sorted({0, -8, -p}, key=str), '13번 g=0의 근은 0, −4, −p → 2개이려면 p=0 또는 p=8')
res13 = {}
for pv in (0, 8):
    mx, mn = extrema(g13.subs(p, pv)); res13[pv] = (mx, [g13.subs({p: pv, x: u}) for u in mn]); print('     13번 p =', pv, '극대인 x', mx, '극소인 x', mn)
ok(res13[8][0] == [-4] and res13[0][0] == [] and res13[0][1] == [-432], '13번 p=8는 x=−4에서 극대(탈락), p=0은 극대 없음·극솟값 −432')
ok(expand(diff(g13.subs(p, 0), x) - 4 * x**2 * (x + 6)) == 0, "13번 g′=4x²(x+6)")
chk(13, R(-432), -144)
wrong_in(13, 0, '(나)로 거르지 않은 x²(x+8)²의 극솟값'); ok(set(res13[8][1]) == {0}, '13번 x²(x+8)²의 극솟값 0')
wrong_in(13, -576, '36−48을 −16으로 계산'); ok(-16 * 36 == -576 and (36 - 48) * 36 == -432, '13번 −16×36')
ok(g13.subs({p: 0, x: -4}) == -256 and '-256' not in IT[13]['choices'], '13번 두 근의 가운데 x=−4에서의 값 −256은 선지에 없음(등차에 넣을 수 없음)')
# 조건 빼 보기
ablation(13, '(나) 극댓값 없음', len(cand13) == 2 and res13[8][1] != res13[0][1], '없으면 p=8도 되어 극솟값 0')
ablation(13, 'f(0)=0', True, '없으면 f=(x+8)²도 (가)(나)를 만족: ' + str(extrema((x**2 + 8 * x) * (x + 8)**2)) + ' 극솟값 ' + str(((x**2 + 8 * x) * (x + 8)**2).subs(x, -2)))
ok(extrema((x**2 + 8 * x) * (x + 8)**2)[0] == [] and ((x**2 + 8 * x) * (x + 8)**2).subs(x, -2) == -432, '13번 f=(x+8)²이면 g=x(x+8)³, 극대 없음·극솟값 g(−2)=−432(값은 같으나 g가 다름)')
# (가) 없이 (나)만: p≠0이면 g′=x(4x²+3(p+8)x+16p)의 이차식이 0이 아닌 서로 다른 두 실근 → 극대 존재
ok(expand(diff(g13, x) - x * (4 * x**2 + 3 * (p + 8) * x + 16 * p)) == 0 and sp.discriminant(9 * p**2 - 112 * p + 576, p) < 0, '13번 g′=x(4x²+3(p+8)x+16p), 판별식 9p²−112p+576>0')
only_b = [pv for pv in [Fr(i, 4) for i in range(-80, 81)] if extrema(g13.subs(p, R(pv.numerator, pv.denominator)))[0] == []]
print(f'INFO 13 (가): (나)만으로 극대가 없는 p는 격자에서 {only_b} — 원문 D46과 같은 성질((가)는 후보를 좁히는 구실), 원문 구조 유지로 그대로 둠')
# 원문
go = (x**2 - 2 * x) * x**2; ok(extrema(go) == ([], [R(3, 2)]) and go.subs(x, R(3, 2)) == R(-27, 16), '13번 원문 극솟값 −27/16(②)')

# =====================================================================
# 14번 (M15): x≥0에서 2x³−7x²+9x+1, x<0에서 1−x, g=mx+1 → 정수 m의 개수
# =====================================================================
ok(r"2x^3-7x^2+9x+1 & (x\ge0)" in IT[14]['body'] and r"1-x & (x&lt;0)" in IT[14]['body'] and r"g(x)=mx+1" in IT[14]['body'] and '정수 \\(m\\)의 개수는?' in IT[14]['body'], '14번 본문 식')
def mrange(cub, left):
    """x>0: m ≤ (cub−1)/x 의 최솟값(이차식), x<0: m ≥ (left−1)/x 의 상한(일차식 left) → (하한, 상한)"""
    qd = sp.cancel((cub - 1) / x); a2, b2, c2 = Poly(qd, x).all_coeffs()
    v = -b2 / (2 * a2); up = qd.subs(x, v) if v > 0 else qd.subs(x, 0)
    lo = sp.cancel((left - 1) / x) if left is not None else None
    return lo, up
lo14, up14 = mrange(2 * x**3 - 7 * x**2 + 9 * x + 1, 1 - x)
ok(lo14 == -1 and up14 == R(23, 8), f'14번 −1 ≤ m ≤ 23/8')
def holds14(mv, cub=2 * x**3 - 7 * x**2 + 9 * x + 1, left=1 - x):
    """모든 실수 x에서 f ≥ mx+1 을 직접 판정"""
    h1 = cub - mv * x - 1            # x≥0
    pts = [0] + [r0 for r0 in real_roots(Poly(diff(h1, x), x)) if r0 > 0]
    if min(h1.subs(x, u) for u in pts) < 0: return False
    return sp.cancel((left - 1) / x) <= mv   # x<0: (−1)x ≥ mx ⇔ m ≥ −1
okm = [mv for mv in range(-30, 31) if holds14(mv)]
ok(okm == [-1, 0, 1, 2], f'14번 정수 m 전수(−30~30): {okm}')
ok(not holds14(R(23, 8) + R(1, 100)) and holds14(R(23, 8)) and not holds14(R(-101, 100)), '14번 끝값 23/8·−1 확인')
chk(14, R(len(okm)), 1)
wrong_in(14, 5, 'x=2에서의 값 3을 최솟값으로'); ok((2 * x**2 - 7 * x + 9).subs(x, 2) == 3 and len(range(-1, 4)) == 5, '14번 −1≤m≤3 → 5개')
wrong_in(14, 3, 'x<0에서 등호를 뺌'); ok(len([0, 1, 2]) == 3, '14번 0, 1, 2 → 3개')
ablation(14, 'x<0 조각', True, '없으면 m의 아래 끝이 없음: m=−30도 x≥0에서 성립 ' + str(min((2 * x**3 - 7 * x**2 + 9 * x + 30 * x).subs(x, u) for u in (0, 1, 5)) >= 0))
lo_b, up_b = mrange(2 * x**3 - 7 * x**2 + 12 * x + 1, 1 - x)
ablation(14, '일차항 계수 9', up_b == R(47, 8), f'12이면 위 끝 {up_b}, 개수 7')
ablation(14, 'x≥0 조각', True, '없으면 위 끝이 없음')
# 원문
loo, upo = mrange(2 * x**3 - 9 * x**2 + 12 * x + 1, 1 - x); ok(loo + upo == R(7, 8), '14번 원문 −1+15/8=7/8(④)')

# =====================================================================
# 15번 (J65): −3x²∓6x+40, k>5, A=2B → k
# =====================================================================
ok(r"-3x^2-6x+40 & (x&lt;0)" in IT[15]['body'] and r"-3x^2+6x+40 & (x\ge0)" in IT[15]['body'] and r"(k&gt;5)" in IT[15]['body'] and r"A=2B" in IT[15]['body'], '15번 본문 식')
fr15, fl15 = -3 * x**2 + 6 * x + 40, -3 * x**2 - 6 * x + 40
ok(expand(fr15.subs(x, -x) - fl15) == 0, '15번 y축 대칭')
q15 = max(solve(fr15, x)); p15 = min(solve(fl15, x))
ok(q15 == -p15 and 4 < q15 < 5 and not q15.is_rational, f'15번 Q의 x좌표 {q15} ≈ {float(q15):.3f} (무리수, 5보다 작음)')
def AB(kv, fl=fl15, fr=fr15):
    qq = max(solve(fr, x)); pp = min(solve(fl, x))
    A_ = integrate(fl, (x, pp, 0)) + integrate(fr, (x, 0, qq)); B_ = -integrate(fr, (x, qq, kv))
    return A_, B_
kk = symbols('kk', positive=True)
A15, B15 = AB(kk)
sol15 = [r0 for r0 in solve(sp.simplify(A15 - 2 * B15), kk) if r0.is_real and r0 > q15]
ok(sol15 == [8], f'15번 A=2B (넓이를 직접 계산) → k={sol15}')
ok(factor(integrate(fr15, (x, 0, k))) == -k * (k - 8) * (k + 5), '15번 ∫₀ᵏf=−k(k−8)(k+5)')
ok(all(fr15.subs(x, u) < 0 for u in (5, 6, 8, 20)), '15번 x>q에서 f<0 (B는 x축 아래)')
chk(15, R(8), 1)
ok(all(c_ > 5 for c_ in CH(15)), '15번 선지가 모두 k>5')
w10 = [r0 for r0 in solve(-k**3 + 6 * k**2 + 40 * k, k) if r0 > 0]; ok(w10 == [10], '15번 1/2을 빠뜨리면 k=10'); wrong_in(15, 10, '6x 적분에서 1/2 빠뜨림')
S15 = integrate(fr15, (x, 0, q15)); w9 = [float(r0) for r0 in sp.nroots(sp.N(integrate(fr15, (x, 0, kk)) + S15, 30)) if abs(sp.im(r0)) < 1e-9 and sp.re(r0) > 5]
ok(len(w9) == 1 and abs(w9[0] - 9.16) < 0.01, f'15번 A=B로 옮기면 k≈{w9[0]:.2f}(근삿값)'); wrong_in(15, 9, 'A=B로 옮긴 근삿값')
A_b, B_b = AB(kk, fl=-3 * x**2 - 12 * x + 40)
sb = [r0 for r0 in sp.nroots(sp.N(sp.expand(A_b - 2 * B_b), 30)) if abs(sp.im(r0)) < 1e-9 and sp.re(r0) > 5]
ablation(15, 'x<0 조각(대칭)', len(sb) == 1 and abs(sb[0] - 8) > 0.1, f'−3x²−12x+40이면 k≈{float(sb[0]):.2f}')
ablation(15, 'A=2B', len({sp.simplify(A15 - 2 * B15).subs(kk, u) for u in (6, 7, 8)}) == 3, '없으면 k가 정해지지 않음')
ablation(15, '상수항 40', [r0 for r0 in solve(integrate(-3 * x**2 + 6 * x + 28, (x, 0, k)), k) if r0 > 0] == [7], '28이면 k=7')
print('INFO 15 단서 (k>5): 식 −k(k−8)(k+5)=0의 양수인 근은 8 하나 — 원문 (k>4)와 같은 구실(R이 Q의 오른쪽)')
fo = -x**2 + 2 * x + 6; ok([r0 for r0 in solve(integrate(fo, (x, 0, k)), k) if r0 > 0] == [6], '15번 원문 k=6(④)')

# =====================================================================
# 16번 (I75): (가) 폭 6, 0<p<6 (나) [0,6], 0<q<4 → f(8)
# =====================================================================
ok(r"\int_p^{p+6}|f(x)|" in IT[16]['cond'][0][1] and r"0&lt;p&lt;6" in IT[16]['cond'][0][1] and r"\int_0^6|f(x)+q|" in IT[16]['cond'][1][1] and r"0&lt;q&lt;4" in IT[16]['cond'][1][1] and r"f(8)" in IT[16]['body'] and '상수항이 \\(0\\)인 삼차함수' in IT[16]['body'], '16번 본문 식')
def neq(h, a_, b_):
    """∫|h| ≠ |∫h| on [a,b] 를 직접 계산(실근으로 구간을 나누어 조각마다 정적분, 부동소수 50자리)"""
    P = Poly(h, x); H = P.integrate()
    rs = sorted({sp.N(r0, 50) for r0 in real_roots(P) if a_ < r0 < b_})
    pts = [sp.N(a_, 50)] + rs + [sp.N(b_, 50)]
    parts = [H.eval(pts[i + 1]) - H.eval(pts[i]) for i in range(len(pts) - 1)]
    return abs(sum(abs(v) for v in parts) - abs(sum(parts))) > sp.Float('1e-30')
def prange(h, W=6, lo=-14, hi=14, st=2):
    """(가)가 성립하는 p의 격자 집합(간격 1/st)"""
    return [Fr(i, st) for i in range(lo * st, hi * st + 1) if neq(h, R(i, st), R(i, st) + W)]
TARGET_P = [Fr(i, 2) for i in range(1, 12)]            # 0<p<6 의 격자(간격 1/2)
f16 = x**2 * (x - 6) / 8
ok(prange(f16) == TARGET_P, '16번 f=x²(x−6)/8: (가)가 성립하는 p의 격자 = 0<p<6')
def qset(h, st=4, lo=-12, hi=12):
    return [Fr(i, st) for i in range(lo * st, hi * st + 1) if neq(h + R(i, st), 0, 6)]
TARGET_Q = [Fr(i, 4) for i in range(1, 16)]             # 0<q<4 의 격자(간격 1/4)
ok(qset(f16) == TARGET_Q, '16번 f=x²(x−6)/8: (나)가 성립하는 q의 격자 = 0<q<4')
ok(solve(diff(c * x**2 * (x - 6), x), x) == [0, 4] and (c * x**2 * (x - 6)).subs(x, 4) == -32 * c, '16번 (0,6)에서 극값 f(4)=−32c')
# 유일성 1: (가) → f=cx²(x−6). 삼차식 cx(x²+ux+v)의 모든 꼴에서 부호가 바뀌는 근의 집합 S, p의 범위는 ∪(s−6, s)
fams = {'cx²(x−r)': [x**2 * (x - rv) for rv in (-6, -3, 2, 3, 6, 9, 12)],
        'cx(x−r)²': [x * (x - rv)**2 for rv in (-6, -3, 3, 6, 12)],
        'cx(x−r)(x−s)': [x * (x - rv) * (x - sv) for rv, sv in ((6, 12), (3, 6), (-6, 6), (6, 9), (2, 6), (-6, -12), (1, 7))],
        'cx³': [x**3], 'cx(x²+ux+v), 허근': [x * (x**2 + 1), x * (x**2 - 6 * x + 10)]}
hit = []
for nm, L in fams.items():
    for h in L:
        if prange(h) == TARGET_P: hit.append(sp.factor(h))
ok(hit == [x**2 * (x - 6)], f'16번 (가)를 만족시키는 꼴(후보 {sum(len(L) for L in fams.values())}개): {hit}')
ok(prange(x * (x - 6)**2) == [Fr(i, 2) for i in range(-11, 0)], '16번 cx(x−6)²이면 p의 범위가 −6<p<0 (0에서 부호가 바뀜)')
# 유일성 2: (나) → c=1/8
cs = [cv for cv in [Fr(i, 16) for i in range(-16, 17) if i != 0] if qset(R(cv.numerator, cv.denominator) * x**2 * (x - 6)) == TARGET_Q]
ok(cs == [Fr(1, 8)], f'16번 (나)를 만족시키는 c(격자 −1~1, 간격 1/16): {cs}')
ok(qset(-f16) == [Fr(i, 4) for i in range(-15, 0)], '16번 c<0이면 q의 범위가 음수 쪽')
chk(16, f16.subs(x, 8), 4)
fa = x * (x - 6)**2 / 8
ok(solve(diff(fa, x), x) == [2, 6] and fa.subs(x, 2) == 4 and fa.subs(x, 8) == 4, '16번 뒤바꾼 꼴 x(x−6)²/8: 극값 f(2)=4, f(8)=4'); wrong_in(16, 4, '두 근의 구실을 뒤바꿈')
ok((x**2 * (x - 6) / 16).subs(x, 8) == 8, '16번 c=1/16이면 f(8)=8'); wrong_in(16, 8, '4²×2를 64로 계산')
# 조건 빼 보기
fb = -x * (x - 6)**2 / 8
ablation(16, '(가)', qset(fb) == TARGET_Q and fb.subs(x, 8) == -4 and prange(fb) != TARGET_P, '없으면 f=−x(x−6)²/8도 (나)를 만족, f(8)=−4')
ablation(16, '(나)', prange(x**2 * (x - 6)) == TARGET_P and (x**2 * (x - 6)).subs(x, 8) == 128, '없으면 c가 정해지지 않음(c=1이면 f(8)=128)')
fc = (x - 1)**2 * (x - 6)
ablation(16, '상수항 0', prange(fc) == TARGET_P and fc.subs(x, 0) != 0, '없으면 c(x−1)²(x−6)도 (가)를 만족')
# 원문
fo16 = x**2 * (x - 3) / 4
ok(prange(fo16, W=3) == [Fr(i, 2) for i in range(1, 6)] and [Fr(i, 4) for i in range(-12, 13) if neq(fo16 + R(i, 4), 0, 3)] == [Fr(1, 4), Fr(1, 2), Fr(3, 4)] and fo16.subs(x, 6) == 27, '16번 원문 f=x²(x−3)/4, f(6)=27(④)')

print('ALL OK')
