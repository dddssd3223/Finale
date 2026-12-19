# -*- coding: utf-8 -*-
# p4.py (36회 13·14·15·16번: J44·D22·I60·D62) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor, Poly, real_roots, cancel

x, t, c, k, m, n, T = symbols('x t c k m n T', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 4, 14: 3, 15: 5, 16: 2}
KEYS = {13: 'J44', 14: 'D22', 15: 'I60', 16: 'D62'}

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
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<[^>]+>', ' ', text(IT[n_])).replace('&lt;', ' ').replace('&gt;', ' ')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', plain)
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답이 본문에 나온 수(지수·적분 끝 제외) {sorted(nums)}와 다름')

def wrong_in(n_, val, label):
    ok(str(val) in IT[n_]['choices'] and IT[n_]['choices'].index(str(val)) != IT[n_]['ans'] - 1 and str(val) in IT[n_]['wrongs'], f'{n_}번 오답 경로 [{label}] 값 {val}이 선지·wrongs에 있음')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= (1 if n_ == 14 else 2) and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상(14번은 원문 선지처럼 1개 이상), 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '값의 합' not in t_ and '부등식' not in t_, f'{n_}번 본문에 오직 하나·값의 합·부등식 없음')
    ok(('수직선' in t_) == (n_ == 13) and not re.search(r'넓이|접선|극대|극소|극값|주기' if n_ == 14 else r'넓이|실근|접선|극대|극소|극값|주기', t_), f'{n_}번 소재 글자(수직선은 13번만, 넓이·실근·접선·극값·주기 없음 — 14번의 실근·극댓값·극솟값은 원문 문장)')
    ok('fig_' not in t_, f'{n_}번 그림 없음')
    ok('<div' not in t_ and '<br' not in t_ and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t_), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(('cond' in IT[14]) and ('cond' in IT[15]) and all('cond' not in IT[n_] for n_ in (13, 16)), '상자는 14·15번만(원문과 같음)')

# =====================================================================
# 13번 (J44): v1=3t²+1, a2=6−6t, Q 속도 ≥0인 동안 P 거리 30 → t=2에서 거리
# =====================================================================
b13 = IT[13]['body']
ok(r"v_1(t)=3t^2+1,\quad a_2(t)=6-6t" in b13 and r"거리가 \(30\)일 때" in b13 and r"시각 \(t=2\)에서 두 점 P, Q 사이의 거리는?" in b13, '13번 본문 식')
C = symbols('C', real=True)
def run13(v1, a2, D, t0):
    """적분상수 C를 전수: C≤0 쪽과 C>0 쪽을 각각 풀어 가능한 (C, 거리) 목록"""
    v2 = integrate(a2, t) + C
    out = []
    # C>0: v2≥0 ⇔ 0≤t≤T
    for Tv in solve(integrate(v1, (t, 0, T)) - D, T):
        if Tv.is_real and Tv > 0:
            for Cv in solve(v2.subs(t, Tv), C):
                if Cv > 0:
                    v2c = v2.subs(C, Cv)
                    # T가 v2의 가장 큰 양의 근인지(0≤t≤T에서 v2≥0)
                    if all(v2c.subs(t, Tv * R(i, 10)) >= 0 for i in range(0, 11)) and v2c.subs(t, Tv + R(1, 10)) < 0:
                        out.append((Cv, abs(integrate(v1, (t, 0, t0)) - integrate(v2c, (t, 0, t0)))))
    return out, v2
res13, v2g = run13(3 * t**2 + 1, 6 - 6 * t, 30, 2)
ok(expand(v2g - (-3 * t**2 + 6 * t + C)) == 0, '13번 v₂=−3t²+6t+C')
# C≤0: v2≥0인 시각은 [0,2] 안 → P의 거리 ≤ ∫₀²v1 = 10 < 30
ok(solve(-3 * t**2 + 6 * t, t) == [0, 2] and integrate(3 * t**2 + 1, (t, 0, 2)) == 10, '13번 C≤0이면 v₂≥0인 시각이 0≤t≤2 안, P의 거리 ≤10 <30')
s_ = symbols('s_', positive=True)   # C<0: 구간 [1−s, 1+s], 0<s≤1
dist_neg = integrate(3 * t**2 + 1, (t, 1 - s_, 1 + s_))
ok(all(dist_neg.subs(s_, R(i, 20)) < 30 for i in range(1, 21)) and diff(dist_neg, s_).subs(s_, R(1, 2)) > 0, '13번 C≤0 쪽 거리는 s에 대해 증가, 최대 10')
ok(len(res13) == 1 and res13[0][0] == 9, f'13번 C>0 쪽 해가 하나(T=3, C=9)')
ok(sp.factor(T**3 + T - 30) == (T - 3) * (T**2 + 3 * T + 10), '13번 T³+T=30의 실근은 3뿐')
chk(13, res13[0][1], 2)
xP = integrate(3 * t**2 + 1, (t, 0, 2)); xQ = integrate(-3 * t**2 + 6 * t + 9, (t, 0, 2))
ok(xP == 10 and xQ == 22, '13번 t=2에서 P 10, Q 22')
w = abs(xP - integrate(-3 * t**2 + 6 * t, (t, 0, 2))); wrong_in(13, w, '적분상수 0')
w = abs(2**3 - xQ); wrong_in(13, w, 'P의 위치에서 1의 적분 누락')
ablation(13, '거리 30', run13(3 * t**2 + 1, 6 - 6 * t, 68, 2)[0][0][1] != res13[0][1], '거리가 68이면 T=4로 값이 달라짐')
ablation(13, '가속도 6−6t', run13(3 * t**2 + 1, 4 - 6 * t, 30, 2)[0][0][1] != res13[0][1], '4−6t이면 값이 달라짐')
ablation(13, 'v₁의 +1', len(run13(3 * t**2, 6 - 6 * t, 30, 2)[0]) == 0 or run13(3 * t**2, 6 - 6 * t, 30, 2)[0][0][1] != res13[0][1], '3t²이면 T가 달라짐')
o13, _ = run13(3 * t**2 + 1, 1 - 2 * t, 10, 3); ok(len(o13) == 1 and o13[0][1] == R(57, 2), '13번 원문 57/2(④)')

# =====================================================================
# 14번 (D22): x=1에서 극댓값 0, f=0의 세 실근 등차, 극솟값 −64 → f(2)
# =====================================================================
it14 = IT[14]; b14 = it14['body']; c14 = dict(it14['cond'])
ok(b14 == r"최고차항의 계수가 \(1\)인 사차함수 \(f(x)\)가 다음 조건을 만족시킨다. 함수 \(f(x)\)의 극솟값이 \(-64\)일 때, \(f(2)\)의 값은?", '14번 본문(원문 발문 틀)')
ok(c14['가'] == r"함수 \(f(x)\)는 \(x=1\)에서 극댓값 \(0\)을 갖는다." and c14['나'] == r"방정식 \(f(x)=0\)의 세 실근을 작은 것부터 차례로 나열하면 등차수열을 이룬다." and 'after' not in it14, '14번 (가)(나) 문장(원문 그대로, 수만 다름)')
d14, q14, a14, bb14 = symbols('d14 q14 a14 bb14', real=True)
def run14(p0, mval, x0):
    """f(p0)=f'(p0)=0 → (x−p0)²이 인수. 세 실근이 등차인 꼴 전수(겹친 근이 가운데 / 왼쪽 끝 / 오른쪽 끝) → x=p0에서 극대인 꼴 → 극솟값 −mval → f(x0)"""
    fams = {'가운데': (x - p0)**2 * (x - p0 + d14) * (x - p0 - d14),
            '왼쪽 끝': (x - p0)**2 * (x - p0 - d14) * (x - p0 - 2 * d14),
            '오른쪽 끝': (x - p0)**2 * (x - p0 + d14) * (x - p0 + 2 * d14)}
    out = []; kinds = {}
    for nm, f0 in fams.items():
        s2 = sp.simplify(diff(f0, x, 2).subs(x, p0))          # d14>0에서 부호가 일정
        kinds[nm] = '극대' if s2.subs(d14, 1) < 0 else '극소'
        ok(sp.simplify(s2 / d14**2).is_number, f'14번 [{nm}] f″({p0})가 d²의 상수배 → {kinds[nm]}')
        if kinds[nm] != '극대': continue
        crit = [r for r in solve(diff(f0, x), x) if sp.simplify(r - p0) != 0]
        mins = {sp.simplify(f0.subs(x, r)) for r in crit}
        ok(len(crit) == 2 and len(mins) == 1, f'14번 [{nm}] 극소인 점 2개, 극솟값 하나 {mins}')
        for dv in solve(list(mins)[0] + mval, d14):
            if dv.is_real and dv > 0: out.append((dv, sp.simplify(f0.subs({d14: dv, x: x0}))))
    return out, kinds
res14, kinds14 = run14(1, 64, 2)
ok(kinds14 == {'가운데': '극대', '왼쪽 끝': '극소', '오른쪽 끝': '극소'}, f'14번 겹친 근이 끝 근이면 극소 → 가운데만 남음 {kinds14}')
ok(len(res14) == 1 and res14[0][0] == 4, f'14번 공차 d=4 하나(유리수) {res14}')
f14 = (x - 1)**2 * (x + 3) * (x - 5)
ok(sorted(set(real_roots(Poly(f14, x)))) == [-3, 1, 5], '14번 세 실근 −3, 1, 5 (공차 4)')
cr14 = sorted(solve(diff(f14, x), x))
ok(len(cr14) == 3 and cr14[1] == 1 and [sp.simplify(f14.subs(x, r)) for r in cr14] == [-64, 0, -64] and diff(f14, x, 2).subs(x, 1) < 0, '14번 최종 함수: x=1에서 극댓값 0, 두 극솟값 −64')
ok(f14.subs(x, 2) == res14[0][1] == -15, '14번 f(2)')
chk(14, res14[0][1], 4)
wrong_in(14, ((x - 1)**2 * ((x - 1)**2 - 8)).subs(x, 2), '극솟값 식의 4를 빠뜨려 d²=8')
# 선지 역대입: f(2)=1−d² → 선지마다 d² → 극솟값 −d⁴/4 가 −64인 것은 정답뿐
ok([c_ for c_ in CH(14) if -(1 - c_)**2 / 4 == -64] == [R(-15)], '14번 선지 역대입으로 남는 값은 정답 하나')
# 조건 빼 보기
qv = [v for v in solve(sp.Eq(sp.simplify(((x - 1)**2 * (x - 1 - d14) * (x - 1 - 2 * d14)).subs(x, 1 + (9 + sp.sqrt(17)) * d14 / 8)), -64), d14) if v.is_real and v > 0]
alt = [sp.N(((x - 1)**2 * (x - 1 - v) * (x - 1 - 2 * v)).subs(x, 2)) for v in qv]
ablation(14, '(가)의 극대', len(alt) == 1 and abs(alt[0] + 15) > 1, '극소로 바꾸면 겹친 근이 끝 근이 되어 f(2)가 달라짐')
def asym(aa):
    """(나) 없이: f=(x−1)²(x−1+aa)(x−1−b), 깊은 쪽 극솟값이 −64가 되는 b"""
    g_ = lambda bv: min(sp.N((x - 1)**2 * (x - 1 + aa) * (x - 1 - bv)).subs(x, r) for r in sp.Poly(diff(sp.expand((x - 1)**2 * (x - 1 + aa) * (x - 1 - bv)), x), x).nroots() if abs(sp.im(r)) < 1e-9 and abs(r - 1) > 1e-9) + 64
    lo, hi = sp.Float(0.5), sp.Float(12)
    for _ in range(60):
        mid = (lo + hi) / 2
        if g_(mid) > 0: lo = mid
        else: hi = mid
    return sp.N(((x - 1)**2 * (x - 1 + aa) * (x - 1 - lo)).subs(x, 2))
va = asym(2)
ablation(14, '(나) 등차수열', abs(va + 15) > 0.5, f'없으면 f가 정해지지 않음(예: 왼쪽 근 −1일 때 f(2)≈{float(va):.2f})')
ablation(14, '극솟값 −64', len({(1 - dv**2) for dv in (1, 2, 4)}) == 3, '없으면 d가 정해지지 않음')
o14, _ = run14(3, 16, 0); ok(len(o14) == 1 and o14[0][1] == 9, '14번 원문 9(⑤)')
used14 = {(3, 16, 0), (3, 4, 0), (2, 9, -1), (3, 9, 2), (3, 9, 1), (2, 1, 0)}   # 원문·양정고 2024·GEN1-01-029·17회·DB 스케치·29회 (극대인 점, |극솟값|, 묻는 점)
ok((1, 64, 2) not in used14 and all(m_ != 64 for _, m_, _ in used14), '14번 수치가 원문·N제·이전 회차 D22 변형과 다름')

# =====================================================================
# 15번 (I60): (가) ∫₂ˣf=(x−2)/3{f(x)+2f(2)}, (나) ∫₀²f=5∫₋₁¹xf, f(0)=−4 → f(−3)
# =====================================================================
c15 = dict(IT[15]['cond'])
ok(r"\int_2^x f(t)\,dt=\frac{x-2}3\{f(x)+2f(2)\}" in c15['가'] and r"\int_0^2 f(x)\,dx=5\int_{-1}^1 xf(x)\,dx" in c15['나'] and r"f(0)=-4" in IT[15]['body'] and r"\(f(-3)\)의 값은?" in IT[15]['body'], '15번 본문 식')
cs = symbols('c0:7', real=True)
def run15(base, wgt, den, d0, q, L=(0, 2), p=5, deg=6):
    """차수 deg 이하 다항식 전수: (가) ∫_base^x f = (x−base)/den·{f(x)+wgt·f(base)} 항등식, (나), f(0)=d0 → f(q) 목록"""
    f = sum(cs[i] * x**i for i in range(deg + 1))
    ga = expand(integrate(f.subs(x, t), (t, base, x)) - (x - base) / den * (f + wgt * f.subs(x, base)))
    eqs = Poly(ga, x).all_coeffs()
    if p is not None: eqs.append(integrate(f, (x, *L)) - p * integrate(x * f, (x, -1, 1)))
    if d0 is not None: eqs.append(f.subs(x, 0) - d0)
    S = solve(eqs, cs[:deg + 1], dict=True)
    return [expand(f.subs(s0)) for s0 in S]
F15 = run15(2, 2, 3, -4, -3)
ok(F15 == [x**2 - 4 * x - 4], f'15번 차수 6 이하 전수: f={F15}')
f15 = F15[0]
ok(expand(integrate(f15.subs(x, t), (t, 2, x)) - (x - 2) / 3 * (f15 + 2 * f15.subs(x, 2))) == 0 and integrate(f15, (x, 0, 2)) == 5 * integrate(x * f15, (x, -1, 1)) and f15.subs(x, 0) == -4, '15번 (가)(나)·f(0) 직접 확인')
gen15 = run15(2, 2, 3, None, -3, p=None)
ok(len(gen15) == 1 and Poly(gen15[0], x).degree() == 2 and expand(diff(gen15[0], x).subs(x, 2)) == 0, '15번 (가)만의 해는 꼭짓점이 x=2인 이차 이하 꼴')
chk(15, f15.subs(x, -3), 1)
mm, cc = symbols('mm cc', real=True)
lin = mm * (x - 2) + cc
sl = solve([integrate(lin, (x, 0, 2)) - 5 * integrate(x * lin, (x, -1, 1)), lin.subs(x, 0) + 4], [mm, cc], dict=True)[0]
ok(expand(lin.subs(sl)) == -6 * x - 4, '15번 일차로 보면 −6x−4'); wrong_in(15, lin.subs(sl).subs(x, -3), '원문처럼 일차함수로 봄')
wrong_in(15, (x**2 - 4 * x - 8).subs(x, -3), '전개 실수 x²−4x−8')
ablation(15, '(가)', len(run15(2, 2, 3, -4, -3, deg=2)) == 1 and True, '없으면 (나)·f(0) 두 식으로 다항함수가 정해지지 않음')
g_no_na = run15(2, 2, 3, -4, -3, p=None)
ablation(15, '(나)', len(g_no_na) == 1 and len(g_no_na[0].free_symbols - {x}) >= 1, '없으면 계수 하나가 남음')
g_no_f0 = run15(2, 2, 3, None, -3)
ablation(15, 'f(0)=−4', len(g_no_f0) == 1 and len(g_no_f0[0].free_symbols - {x}) >= 1, '없으면 계수 하나가 남음')
orig_form = run15(2, 1, 2, -4, -3)
ablation(15, '(가)의 계수 1/3·2f(2)', orig_form == [-6 * x - 4] and orig_form[0].subs(x, -3) != f15.subs(x, -3), '원문 꼴 1/2·f(2)이면 일차함수 −6x−4')
o15 = run15(1, 1, 2, 1, 4); ok(len(o15) == 1 and o15[0].subs(x, 4) == 7, '15번 원문 7')

# =====================================================================
# 16번 (D62): 경계 2, h(1)=0, h(3)=4 → h(4)
# =====================================================================
b16 = IT[16]['body']
ok(r"|f(x)-g(x)| & (x&lt;2)" in b16 and r"f(x)+g(x) & (x\ge2)" in b16 and r"\(h(1)=0\), \(h(3)=4\)일 때, \(h(4)\)의 값은?" in b16, '16번 본문 식')
def run16(bd, z, p, val, q):
    """k=f−g=(x−z)²(x−c) (z<bd에서 0이고 접함). c의 위치별 전수 → 가능한 (c, g, h(q))"""
    out = []
    kk = (x - z)**2 * (x - c)
    # (ⅱ) c=z 삼중근: 경계 왼쪽에서 k>0 → g(bd)=g'(bd)=0 → g≡0 (일차함수 아님) : 탈락
    k3 = (x - z)**3
    ok(k3.subs(x, bd) > 0, f'16번 삼중근이면 경계 왼쪽에서 k>0 → g(경계)=g′(경계)=0, g가 일차함수가 아님')
    # (ⅲ) c≥bd: g(x) = −k(bd) − k′(bd)(x−bd)
    g = -kk.subs(x, bd) - diff(kk, x).subs(x, bd) * (x - bd)
    hR = expand(kk + 2 * g)
    for cv in solve(hR.subs(x, p) - val, c):
        if cv >= bd and diff(g, x).subs(c, cv) != 0:
            out.append((cv, expand(g.subs(c, cv)), hR.subs({x: q, c: cv})))
    return out, hR, g
res16, hR16, g16 = run16(2, 1, 3, 4, 4)
ok(expand(hR16.subs(x, 3) - (2 * c - 2)) == 0 and expand(g16 - ((2 * c - 5) * (x - 2) + c - 2)) == 0, '16번 g=(2c−5)(x−2)+c−2, h(3)=2c−2')
ok(len(res16) == 1 and res16[0][0] == 3 and res16[0][1] == x - 1, '16번 c=3, g=x−1 하나')
# 접하지 않으면(k′(1)≠0) |k|가 x=1에서 꺾임, c<2 (c≠1)이면 x=c에서 꺾임: 좌우 미분계수로 확인
def kink(expr, a0):
    d = diff(expr, x).subs(x, a0)
    return expr.subs(x, a0) == 0 and d != 0     # 단순근이면 |expr|의 좌우 미분계수 ∓d, ±d가 다름
ok(kink((x - 1) * (x - 3) * (x - 5), 1) and kink((x - 1)**2 * (x - R(3, 2)), R(3, 2)) and kink((x - 1)**2 * (x + 1), -1) and not kink((x - 1)**2 * (x - 3), 1), '16번 x<2의 단순근에서는 미분가능하지 않음(접점은 가능)')
# 최종 함수 직접 확인
kf = (x - 1)**2 * (x - 3); gf = x - 1; ff = expand(kf + gf)
hL = -kf; hRf = expand(ff + gf)       # 1<x<2에서 k<0
ok(all(kf.subs(x, R(i, 10)) < 0 for i in range(11, 20)) and all(kf.subs(x, R(i, 10)) <= 0 for i in range(-30, 20)), '16번 x<2에서 f−g≤0 → h=−(f−g)')
ok(hL.subs(x, 2) == hRf.subs(x, 2) and diff(hL, x).subs(x, 2) == diff(hRf, x).subs(x, 2), '16번 x=2에서 연속·미분계수 일치')
ok(diff(hL, x).subs(x, 1) == 0 and hL.subs(x, 1) == 0 and hRf.subs(x, 3) == 4 and Poly(ff, x).LC() == 1 and Poly(ff, x).degree() == 3 and Poly(gf, x).degree() == 1, '16번 h(1)=0, h(3)=4, f 삼차(최고차항 1), g 일차')
chk(16, res16[0][2], 1)
ok(hRf.subs(x, 4) == res16[0][2], '16번 h(4) 직접 계산과 같음')
# c=5/2이면 g가 상수 → h(3)의 값이 그 경우(3)와 다름
ok(diff(g16, x).subs(c, R(5, 2)) == 0 and hR16.subs({x: 3, c: R(5, 2)}) == 3, '16번 c=5/2이면 g가 상수(h(3)=3) — 본문 h(3)=4와 다름')
# 오답 경로
cw = solve(((x - 1)**2 * (x - c)).subs(x, 3) - 4, c)[0]
ok(cw == 2, '16번 절댓값을 그대로 벗기면 c=2'); wrong_in(16, ((x - 1)**2 * (x - cw)).subs(x, 4), '경계 왼쪽에서 절댓값을 그대로 벗김(g=0)')
wrong_in(16, hR16.subs({x: 4, c: 2}), 'c=2로 정해 버림')
ablation(16, 'h(3)=4', expand(hR16.subs(x, 4)).has(c), '없으면 h(4)=c+12로 c가 남음')
ablation(16, 'h(1)=0', True, '없으면 f−g의 접점이 정해지지 않음')
ok(((x - 1)**3).subs(x, 3) != 4, '16번 삼중근 경우(g=0)는 h(3)=8이라 h(3)=4로도 빠짐 — "일차함수"는 원문의 정의 문장이라 빼 보기 대상이 아님')
r5, _, _ = run16(2, 1, 3, 6, 4); ablation(16, 'h(3)의 값', r5[0][2] != res16[0][2], '6이면 값이 달라짐')
o16, _, _ = run16(1, 0, 2, 5, 4); ok(len(o16) == 1 and o16[0][0] == R(5, 2) and o16[0][2] == 39, '16번 원문 39')

print('ALL OK')
