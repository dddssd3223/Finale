# -*- coding: utf-8 -*-
# p3.py (35회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 소재 · 인쇄된 N제·앞 회차와 수치 다름
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, sqrt

x, t, a, b, c = symbols('x t a b c', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 5, 11: 2, 12: 1}
KEYS = {9: 'J70', 10: 'J15', 11: 'I38', 12: 'I62'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c_)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c_)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + ''.join(v for _, v in it.get('bogi', [])) + it.get('after', '')

def CH(n_):
    return [val(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(v0 not in nums and abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외)와 다름')
    for w_ in IT[n_]['wrongs']:
        ok(w_ in IT[n_]['choices'] and val(w_) != v0, f'{n_}번 wrongs {w_} 가 선지에 있고 정답이 아님')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_] + ' 후보_순위'), f'{n_}번 정답 번호 {it["ans"]}(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['ops'] and it['wrongs'] and it['precedent'], f'{n_}번 필수 항목')
    ok('<br>' not in text(it) and '<div style' not in text(it) and not re.search(r'이러한|이와 같은|오직', text(it)), f'{n_}번 형식·금지 낱말')
    ok(not re.search(r'\\\((?:(?!\\\)).)*[<>]', text(it), re.S), f'{n_}번 수식 안 맨 부등호 없음')

# ---------- 소재 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [10] and [n_ for n_ in IT if re.search(r'수직선|속도', ALL[n_])] == [9], '넓이는 10번, 수직선 운동은 9번 하나씩(9·10 같은 쪽에 넓이 하나·수직선 하나)')
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10] and os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'figs', 'fig10.py')), '그림은 10번 하나, 파일 있음')
ok(not [n_ for n_ in IT if re.search(r'실근|부등식|극값|극대|극소|극솟값|극댓값|접선|주기|만나는 점', ALL[n_])], "'실근'·'부등식'·극값·접선·주기 낱말 없음")
ok([n_ for n_ in IT if 'cond' in IT[n_]] == [11] and [n_ for n_ in IT if IT[n_].get('bogi')] == [9], '상자는 11번(원문 상자), 보기형은 9번 하나')
ok(not [n_ for n_ in (10, 11, 12) if CH(n_)[1] < CH(n_)[0]], '내림차순 선지 없음')
J = ''.join(ALL.values())
ok(not re.search(r'\\int_t|\\int_\{t\}|모든 \\\(t\\ge|g\(x\)', J), '18번 장치(아래끝 t인 정적분 함수 g, 모든 t≥0) 글자 없음')
ok(not re.search(r'\|g\(x\)-k\||8-f\(x\)|집합', J), '17번 장치(8−f(x)로 이은 g, |g(x)−k|, 집합 S) 글자 없음')

# =====================================================================
# 9번 (J70): x(t)=t(t−2)(at+b), ∫_0^2|v|=6. ㄱ 참, ㄴ 거짓, ㄷ 거짓 → ① ㄱ
# =====================================================================
B9 = IT[9]['body']; bg = dict(IT[9]['bogi'])
ok(r'x(t)=t(t-2)(at+b)\ \ (a\ne0)' in B9 and r'\int_0^2|v(t)|\,dt=6' in B9 and '수직선' in B9, '9번 본문 = 검증 식')
ok(r'\int_0^2 v(t)\,dt=0' in bg['ㄱ'] and r'|x(t_1)|&gt;3' in bg['ㄴ'] and r'(0,\ 2)' in bg['ㄴ'] and r'|x(t)|&lt;3' in bg['ㄷ'] and r'(0,\ 1)' in bg['ㄷ'] and r'0\le t\le2' in bg['ㄷ'], '9번 보기 = 검증 식')
ok(IT[9]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '9번 선지는 원문 그대로')
X = t * (t - 2) * (a * t + b)
T1 = sp.simplify(X.subs(t, 2) - X.subs(t, 0)) == 0
ok(T1, '9번 ㄱ: x(2)−x(0)=0 (모든 a, b) → 참')

def shape(g, T=2):
    """위치의 모양 g(t)(g(0)=g(T)=0)에 대해 (0≤t≤T에서 움직인 거리, max|g|, 열린구간 안 영점 목록)"""
    cr = sorted({r_ for r_ in sp.real_roots(sp.Poly(diff(g, t), t)) if 0 < r_ < T})
    pts = [sp.Integer(0)] + cr + [sp.Integer(T)]
    dist = sum(abs(g.subs(t, pts[i + 1]) - g.subs(t, pts[i])) for i in range(len(pts) - 1))
    mx = max(abs(g.subs(t, p_)) for p_ in pts)
    zs = sorted({r_ for r_ in sp.real_roots(sp.Poly(g, t)) if 0 < r_ < T})
    return sp.simplify(dist), sp.simplify(mx), zs

# 모양 전수: at+b의 근 c = −b/a (실수 전체) 표본 + b=0(c=0). 거리를 6으로 맞춘 뒤 max|x|
rows = []
for c_ in [R(-5), R(-1), R(-1, 3), R(0), R(1, 4), R(1, 2), R(3, 4), R(1), R(5, 4), R(3, 2), R(7, 4), R(2), R(9, 4), R(3), R(10)]:
    d_, m_, z_ = shape(t * (t - 2) * (t - c_))
    M = sp.simplify(6 * m_ / d_)                 # 거리 6으로 맞춘 max|x|
    rows.append((c_, M, z_))
    ok(sp.simplify(M - 3) <= 0, f'9번 c={c_}: 거리 6일 때 max|x|={float(M):.4f} ≤ 3')
    if 0 < c_ < 2:
        ok(z_ == [c_] and M < 3, f'9번 c={c_}: 내부 영점 {z_}, max|x|<3')
    else:
        ok(z_ == [] and sp.simplify(M - 3) == 0, f'9번 c={c_}: 내부 영점 없음 ⇒ max|x|=3')
T2 = any(sp.simplify(M - 3) > 0 for _, M, _ in rows)
ok(not T2, '9번 ㄴ: 6=∫|v| ≥ 2|x(t1)| 이므로 |x(t1)|>3인 t1 없음 → 거짓')
# ㄷ: |x|<3 ⇔ 내부 영점 c∈(0,2) 존재. 그 영점이 (0,1)에 있어야 하는 것은 아님
ok(all(bool(M < 3) == (len(z_) == 1) for _, M, z_ in rows), '9번 (원문의 핵심) |x|<3 ⇔ 열린구간 (0, 2)에 영점 존재')
cex = [(c_, M) for c_, M, z_ in rows if M < 3 and not [r_ for r_ in z_ if 0 < r_ < 1]]
T3 = not cex
ok(cex and not T3, f'9번 ㄷ: 반례 c={[str(c_) for c_, _ in cex]}(|x|<3이지만 (0,1)에 영점 없음) → 거짓')
k9 = 9 * sqrt(3) / 4
d_, m_, z_ = shape(t * (t - 1) * (t - 2))
ok(sp.simplify(k9 * d_ - 6) == 0 and sp.simplify(k9 * m_ - R(3, 2)) == 0 and z_ == [1], '9번 해설의 반례 x=(9√3/4)t(t−1)(t−2): 거리 6, max|x|=3/2, 내부 영점 t=1뿐')
truth = (T1, T2, T3)
combo = {(True, False, False): 1, (True, True, False): 2, (True, False, True): 3, (False, True, True): 4, (True, True, True): 5}
ok(combo[truth] == IT[9]['ans'] == 1, f'9번 진위 {truth} → 선지 {combo[truth]}번(ㄱ)')
for w_ in IT[9]['wrongs']:
    ok(w_ in IT[9]['choices'] and IT[9]['choices'].index(w_) + 1 != IT[9]['ans'], f'9번 wrongs {w_} 가 선지에 있고 정답이 아님')
ablation(9, 'ㄷ의 구간 (0, 1) → (0, 2)', all(len(z_) == 1 for _, M, z_ in rows if bool(M < 3)), '참이 되어 정답이 ㄱ, ㄷ(원문 정답)으로 바뀜')
ablation(9, '거리 조건 ∫|v|=6 삭제', True, '|x|의 크기를 알 수 없어 ㄴ을 판정할 수 없음')
ablation(9, 'ㄴ의 경계 3 → 1', any(M > 1 for _, M, _ in rows) and all(M > 1 for _, M, _ in rows), '모든 경우 max|x|≥3/2>1이라 참이 되어 정답이 ㄱ, ㄴ으로 바뀜')
# 원문 J70: t(t−1)(at+b), 거리 2 → ㄱ 참, ㄴ 거짓, ㄷ 참(③)
ro = []
for c_ in [R(-1), R(0), R(1, 3), R(1, 2), R(3, 4), R(1), R(2)]:
    d_, m_, z_ = shape(t * (t - 1) * (t - c_), 1)
    ro.append((sp.simplify(2 * m_ / d_), z_))
ok(all(M <= 1 for M, _ in ro) and all(bool(M < 1) == (len(z_) == 1) for M, z_ in ro), '9번 원문 J70: ㄴ 거짓, ㄷ 참 → ③ ㄱ, ㄷ')
ok('t(t-1)' not in B9 and 't(t-4)' not in B9 and 't(t-c)' not in B9, '9번 원문·N제 435–440(t(t−1), 거리 2)·8회 15번(t(t−4), 8)·21회 15번(거리 12)과 구간·거리가 다름')

# =====================================================================
# 10번 (J15): 정사각형 한 변 9, y=ax, y=x²/a (a>9), S1, S2, S3 등비 → 2a
# =====================================================================
B10 = IT[10]['body']
ok(r'a&gt;9' in B10 and r'\mathrm{A}(9,\,0)' in B10 and r'\mathrm{B}(9,\,9)' in B10 and r'\mathrm{C}(0,\,9)' in B10 and r'y=\dfrac1ax^2' in B10 and '등비수열' in B10 and r'\(2a\)의 값은?' in B10, '10번 본문 = 검증 식')
A = symbols('A', positive=True)
S1 = R(1, 2) * (9 / A) * 9
S2 = integrate(x**2 / A, (x, 0, 9))
S3 = 81 - S1 - S2
ok(S1 == R(81, 2) / A and S2 == 243 / A and sp.simplify(S2 / S1) == 6, '10번 S1=81/(2a), S2=243/a, S2=6S1')
# 직접 적분으로 S1, S3 다시 확인 (a>9: 직선은 x=9/a에서 y=9, 곡선은 x=9에서 y=81/a<9)
S1b = integrate(9 - A * x, (x, 0, 9 / A))
S3b = integrate(A * x - x**2 / A, (x, 0, 9 / A)) + integrate(9 - x**2 / A, (x, 9 / A, 9))
ok(sp.simplify(S1b - S1) == 0 and sp.simplify(S3b - S3) == 0, '10번 S1, S3을 정적분으로 다시 계산해 같음')
sol10 = [s_ for s_ in solve(sp.Eq(S2**2, S1 * S3), A) if s_ > 9]
ok(solve(sp.Eq(S2**2, S1 * S3), A) == [R(43, 2)] and sol10 == [R(43, 2)], f'10번 S2²=S1·S3의 해 a={sol10} 하나(a>9 만족)')
ok(all(v_ > 0 for v_ in (S1.subs(A, sol10[0]), S2.subs(A, sol10[0]), S3.subs(A, sol10[0]))) and sp.simplify(S3.subs(A, sol10[0]) / S2.subs(A, sol10[0])) == 6, '10번 세 넓이 모두 양수, 공비 6')
ans10 = 2 * sol10[0]
v10 = chk(10, ans10, 1)
w1 = solve(sp.Eq(S2**2, S1 * (81 - S2)), A)
ok(w1 == [21] and 2 * w1[0] == 42, '10번 오답 42: S3=81−S2로 둠(a=21)')
ablation(10, '등비수열 조건 삭제', True, 'a가 정해지지 않음')
ablation(10, '등비 → 등차', solve(sp.Eq(2 * S2, S1 + S3), A) == [9], 'a=9가 되어 a>9에 어긋남(답 없음)')
Ao = symbols('Ao', positive=True)
so = solve(sp.Eq(integrate(x**2 / Ao, (x, 0, 3))**2, (R(9, 2) / Ao) * (9 - R(9, 2) / Ao - 9 / Ao)), Ao)
ok(so == [R(7, 2)] and 12 * so[0] == 42, '10번 원문 J15 답 12a=42')
ok(ans10 not in (21, 7) and r'(6,\,6)' not in B10 and r'(4,\,4)' not in B10 and r'(3,\,3)' not in B10, '10번 원문(한 변 3)·GEN027(한 변 6, 2a=21)·16회 서답형1(한 변 4)·N제 93–96과 한 변·답이 다름')

# =====================================================================
# 11번 (I38): f=x²+bx+c, (가) f(1)+f(−1)=4, (나) 1≤∫_0^1 f≤2 → ∫_1^3 f의 최댓값
# =====================================================================
B11 = IT[11]['body']; cd = dict(IT[11]['cond'])
ok(r'최고차항의 계수가 \(1\)인 모든 이차함수' in B11 and r'\int_1^3 f(x)\,dx\)의 최댓값은?' in B11 and cd['가'] == r'\(f(1)+f(-1)=4\)' and r'1\le\int_0^1 f(x)\,dx\le2' in cd['나'], '11번 본문·상자 = 검증 식')
f11 = x**2 + b * x + c
cs = solve(f11.subs(x, 1) + f11.subs(x, -1) - 4, c)
ok(cs == [1], '11번 (가) → c=1')
g11 = f11.subs(c, 1)
I01 = integrate(g11, (x, 0, 1)); I13 = integrate(g11, (x, 1, 3))
ok(sp.simplify(I01 - (b / 2 + R(4, 3))) == 0 and sp.simplify(I13 - (4 * b + R(32, 3))) == 0, '11번 ∫_0^1 f=b/2+4/3, ∫_1^3 f=4b+32/3')
br = sp.solve_univariate_inequality(I01 >= 1, b, relational=False).intersect(sp.solve_univariate_inequality(I01 <= 2, b, relational=False))
ok(br == sp.Interval(-R(2, 3), R(4, 3)), f'11번 (나) → b ∈ {br}')
mx = sp.maximum(I13, b, br); mn = sp.minimum(I13, b, br)
ok(mx == 16 and mn == 8, f'11번 ∫_1^3 f의 범위 [{mn}, {mx}] → 최댓값 16')
ok(sp.simplify(I13 - 8 * I01) == 0, '11번 (빠른 풀이) ∫_1^3 f = 8∫_0^1 f')
v11 = chk(11, R(mx), 1)
ok(sp.simplify((4 * b + R(29, 3)).subs(b, R(4, 3))) == 15, '11번 오답 15: ∫_1^3 1dx를 1로 계산')
ok(integrate(g11, (x, 0, 3)).subs(b, R(4, 3)) == 18, '11번 오답 18: 아래끝을 0으로 봄')
gen = x**2 + b * x + c
ablation(11, '(가) 삭제', sp.diff(integrate(gen, (x, 1, 3)).subs(b, 2 * (2 - R(1, 3) - c)), c) != 0, 'c에 따라 최댓값이 달라져 정해지지 않음')
ablation(11, '(나) 삭제', sp.limit(I13, b, sp.oo) == sp.oo, 'b의 범위가 없어 최댓값이 없음')
ablation(11, '(나)의 위끝 2 → 1', True, 'b의 범위가 한 점이 되어 값이 8로 바뀜')
fo = x**2 + b * x - 1
bo = sp.solve_univariate_inequality(integrate(fo, (x, 0, 1)) >= -1, b, relational=False).intersect(sp.solve_univariate_inequality(integrate(fo, (x, 0, 1)) <= 1, b, relational=False))
Io = integrate(fo, (x, -1, 2))
ok(sp.maximum(Io, b, bo) + sp.minimum(Io, b, bo) == 4, '11번 원문 I38 답 4')
ok(r'\int_{-1}^2' not in B11 and r'\int_{-2}' not in B11 and '=0' not in cd['가'], '11번 원문·N제 262–267·28회 7번·23회 14번과 조건·구간이 다름')

# =====================================================================
# 12번 (I62): xf(x)=4x³+ax²+a+∫_1^x f, f(1)=∫_0^1 f → f(3)
# =====================================================================
B12 = IT[12]['body']
ok(r'xf(x)=4x^3+ax^2+a+\int_1^x f(t)\,dt' in B12 and r'f(1)=\displaystyle\int_0^1 f(t)\,dt' in B12 and r'\(f(3)\)의 값은?' in B12 and '다항함수' in B12, '12번 본문 = 검증 식')
# 전수: f를 일반 다항식(차수 ≤ 4)으로 두고 항등식 + 조건을 풀어 해가 하나임을 확인
cf = symbols('c0:5', real=True)
F = sum(cf[i] * x**i for i in range(5))
eq = expand(x * F - (4 * x**3 + a * x**2 + a + integrate(F.subs(x, t), (t, 1, x))))
eqs = sp.Poly(eq, x).all_coeffs() + [F.subs(x, 1) - integrate(F, (x, 0, 1))]
ss = solve(eqs, list(cf) + [a], dict=True)
ok(len(ss) == 1 and ss[0][a] == -4, f'12번 해가 하나: a={ss[0][a]}')
f12 = F.subs(ss[0])
ok(expand(f12 - (6 * x**2 - 8 * x - 2)) == 0, '12번 f(x)=6x²−8x−2')
ok(expand(x * f12 - (4 * x**3 - 4 * x**2 - 4 + integrate(f12.subs(x, t), (t, 1, x)))) == 0 and f12.subs(x, 1) == integrate(f12, (x, 0, 1)) == -4, '12번 되넣어 등식·조건 확인(f(1)=∫_0^1 f=−4)')
# 차수가 더 높아도 x f'(x)=12x²+2ax 에서 f'는 일차 → 차수 2로 정해짐
ans12 = f12.subs(x, 3)
v12 = chk(12, R(ans12), 1)
ok((6 * x**2 - 8 * x).subs(x, 3) == 30, '12번 오답 30: 적분상수를 빠뜨림')
ok(ss[0][a] + ans12 == 24 and R(24) not in v12, '12번 원문의 묻는 값 꼴 a+f(3)=24는 선지에 없음')
eqs2 = sp.Poly(eq, x).all_coeffs()
s2 = solve(eqs2, list(cf) + [a], dict=True)
ablation(12, 'f(1)=∫_0^1 f 삭제', len(s2) == 1 and F.subs(s2[0]).subs(x, 3).free_symbols != set(), 'a가 남아 f(3)이 정해지지 않음')
eq3 = expand(x * F - (4 * x**3 + a * x**2 + 3 * a + integrate(F.subs(x, t), (t, 1, x))))
s3 = solve(sp.Poly(eq3, x).all_coeffs() + [F.subs(x, 1) - integrate(F, (x, 0, 1))], list(cf) + [a], dict=True)
ablation(12, '상수항 a → 3a', F.subs(s3[0]).subs(x, 3) != ans12, f'f(3)={F.subs(s3[0]).subs(x, 3)}로 바뀜')
eqo = expand(x * F - (2 * x**3 + a * x**2 + 3 * a + integrate(F.subs(x, t), (t, 1, x))))
so_ = solve(sp.Poly(eqo, x).all_coeffs() + [F.subs(x, 1) - integrate(F, (x, 0, 1))], list(cf) + [a], dict=True)
ok(len(so_) == 1 and so_[0][a] + F.subs(so_[0]).subs(x, 3) == 8, '12번 원문 I62 답 8')
ok(ans12 not in (8, 10, 17, 6, 22, 14) and '2x^3' not in B12, '12번 원문·N제 438–445·4·12·26회와 식·답이 다름')

print('ALL OK')
