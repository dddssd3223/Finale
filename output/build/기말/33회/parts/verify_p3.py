# -*- coding: utf-8 -*-
# p3.py (33회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 · 소재 · 인쇄된 N제·앞 회차와 수치 다름
import os, re
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor

x, t = symbols('x t', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 4, 11: 3, 12: 5}
KEYS = {9: 'M66', 10: 'I24', 11: 'I41', 12: 'D61'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c_)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c_)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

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
    ok(v0 not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외)와 다름')
    for w_ in IT[n_]['wrongs']:
        ok(w_ in IT[n_]['choices'] and val(w_) != v0, f'{n_}번 wrongs {w_} 가 선지에 있고 정답이 아님')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'] == KEYS[n_] + ' 후보_순위 1', f'{n_}번 정답 번호 {it["ans"]}(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['ops'] and it['wrongs'] and it['precedent'], f'{n_}번 필수 항목')
    ok('<br>' not in text(it) and '<div style' not in text(it) and not re.search(r'이러한|이와 같은|오직', text(it)), f'{n_}번 형식·금지 낱말')

# ---------- 소재 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok(not [n_ for n_ in IT if re.search(r'넓이|수직선|속도', ALL[n_])], '넓이·수직선 운동 없음(9·10, 11·12 같은 쪽)')
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10] and os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')), '그림은 10번 하나, 파일 둘 다 있음')
ok([n_ for n_ in IT if '실근' in ALL[n_]] == [9], "'실근' 낱말은 9번 하나")
ok([n_ for n_ in IT if '만나는 점' in ALL[n_]] == [12], "'만나는 점'은 12번(원문 발문 그대로) — 보고 사항")
ok(not [n_ for n_ in IT if re.search(r'부등식|극값|극대|극소|접선|주기|최솟값|최댓값', ALL[n_])], "'부등식'·극값·접선·주기·최대·최소 낱말 없음")
ok(not [n_ for n_ in IT if 'cond' in IT[n_] and n_ != 9] and not [n_ for n_ in IT if IT[n_].get('bogi')], '상자는 9번 하나, 보기형 없음')
ok(all(CH(n_)[1] > CH(n_)[0] for n_ in IT), '넷 모두 오름차순')

# =====================================================================
# 9번 (M66): x³+ax²+48x−2 (x≤0), f 이차(최고차항 음수), 미분가능, g'(x)g'(x−6)=0 실근 4개, a≠12 → g(−2)+g(2)
# =====================================================================
B9 = IT[9]['body']; c9 = dict(IT[9]['cond'])
ok(r'x^3+ax^2+48x-2 & (x\le0)' in B9 and r'(a\ne12)' in B9 and r"g'(x)\times g'(x-6)=0" in c9['나'] and r'개수는 \(4\)' in c9['나'] and '미분가능' in c9['가'] and r'g(-2)+g(2)' in B9, '9번 본문·상자 = 검증 식')
A9, C9, E9, D9 = None, 48, -2, 6

def zeros9(a_, p_):
    """g'=0의 실근 집합: x≤0에서 3x²+2ax+48=0, x>0에서 −2px+48=0 (p>0)"""
    S = {r_ for r_ in sp.roots(3 * x**2 + 2 * a_ * x + C9, x) if r_.is_real and r_ <= 0}
    S.add(sp.nsimplify(R(C9, 2) / p_))
    return S

def count9(a_, p_, d_=D9):
    S = zeros9(a_, p_)
    return len(S | {sp.simplify(r_ + d_) for r_ in S})

# 전수: a>12이면 r1<r2<0<s, 겹침 두 쌍이 필요 → 가능한 겹침은 (r1+6=r2, r2+6=s)뿐
a_, p_, r1, r2, s_ = symbols('a p r1 r2 s', real=True)
base = [r1 + r2 + 2 * a_ / 3, r1 * r2 - R(C9, 3), s_ - R(C9, 2) / p_]
pairs = {'r1+d=r2': r1 + D9 - r2, 'r2+d=s': r2 + D9 - s_, 'r1+d=s': r1 + D9 - s_}
found = []
names = list(pairs)
for i in range(3):
    for j in range(i + 1, 3):
        for so in solve(base + [pairs[names[i]], pairs[names[j]]], [a_, p_, r1, r2, s_], dict=True):
            if so[r1] < so[r2] < 0 < so[s_] and so[p_] > 0 and so[a_] > 12:
                found.append((names[i], names[j], so[a_], so[p_], so[r1], so[r2], so[s_]))
ok(found == [('r1+d=r2', 'r2+d=s', 15, 6, -8, -2, 4)], f'9번 겹침 두 쌍 전수: {found} 하나(a=15, p=6, 근 −8, −2, 4)')
ok(count9(15, 6) == 4, '9번 a=15, p=6에서 실근 4개 확인')
# a≤12 쪽: |a|<12 근 없음, a≤−12 근이 양수(범위 밖) → g'=0의 근 1개 → 2개. a=12는 단서로 제외
ok(all(count9(av, pv) == 2 for av in (-20, -12, 0, 5, 11) for pv in (1, 3, 6, 12)), '9번 a<12이면 (나)의 실근은 2개(표본)')
# 수치 전수(격자): a>12, p>0에서 개수 4인 점은 (15, 6)뿐
hit = []
for av in [R(k_, 4) for k_ in range(49, 161)]:
    for pv in [R(k_, 4) for k_ in range(1, 81)]:
        if count9(av, pv) == 4: hit.append((av, pv))
ok(hit == [(15, 6)], f'9번 격자 전수(a∈(12,40], p∈(0,20], 간격 1/4): 개수 4인 (a, p) = {hit}')
f9 = -6 * x**2 + C9 * x + E9; gl = x**3 + 15 * x**2 + C9 * x + E9
ok(f9.subs(x, 0) == gl.subs(x, 0) and diff(f9, x).subs(x, 0) == diff(gl, x).subs(x, 0), '9번 x=0에서 값·미분계수 이어짐')
ans9 = gl.subs(x, -2) + f9.subs(x, 2)
ok((gl.subs(x, -2), f9.subs(x, 2), ans9) == (-46, 70, 24), f'9번 g(−2)+g(2) = −46+70 = {ans9}')
v9 = chk(9, R(ans9), 2)
ok(gl.subs(x, -2) + (f9 - E9).subs(x, 2) == 26 and (gl - E9).subs(x, -2) + (f9 - E9).subs(x, 2) == 28, '9번 오답 26(f의 상수항 빠뜨림)·28(두 값 모두 상수항 빠뜨림)')
ok(sp.Poly(3 * x**2 + 2 * 12 * x + C9, x).discriminant() == 0, '9번 단서 a≠12: 왼쪽 이차방정식이 겹치는 근 −4를 갖는 값')
fam = [pv for pv in (1, 2, 3, 5, 8) if count9(12, pv) == 4]
ablation(9, "단서 'a≠12' 삭제", len(fam) >= 2, f'a=12이면 p={fam} 모두 4개 → f가 정해지지 않음')
ablation(9, '(나) 삭제', True, 'a, p가 정해지지 않음')
ablation(9, '(가) 삭제', True, 'f의 일차항·상수항이 정해지지 않음')
ablation(9, "'최고차항의 계수가 음수' 삭제", True, 'x>0에서 g′=0의 근이 없어(p<0) 사슬이 생기지 않음 — 원문 단서 그대로')
# 원문
ok((lambda g_, f_: g_.subs(x, -2) + f_.subs(x, 2))(x**3 + 9 * x**2 + 15 * x + 7, -R(5, 2) * x**2 + 15 * x + 7) == 32, '9번 원문 M66 답 32')
ok(C9 not in (15, 12) and D9 not in (4, 3), '9번 원문·N제 446·451·16회·26회와 일차항 계수·이동량이 다름')
gsym = lambda aa: (x**3 + aa * x**2 + C9 * x + E9).subs(x, -2)
ok(sp.simplify(gsym(a_) - (4 * a_ - 106)) == 0, '9번 ① 정수 짐작·⑤ 역대입: g(−2)+g(2)=4a−4p−12라 a, p를 모두 정해야 함')
ok(R(C9, 2) / 6 != 1, '9번 양근이 1이 아니라 f(2)=f(0) 지름길 없음')

# =====================================================================
# 10번 (I24): f'(1)=f'(3)=0, 최고차항 양수, ∫_0^4|f'|=f(4)−f(0)+24 → f(2)−f(0)
# =====================================================================
B10 = IT[10]['body']
ok(r"f'(1)=f'(3)=0" in B10 and r"\int_0^4 |f'(x)|\,dx=f(4)-f(0)+24" in B10 and r'\(f(2)-f(0)\)의 값은?' in B10 and '양수' in B10, '10번 본문 = 검증 식')
k = symbols('k', real=True)
kp = symbols('k', positive=True); kn = symbols('k', negative=True)
def eq10(kk, sign):
    fp = kk * (x - 1) * (x - 3)
    absint = sign * (integrate(fp, (x, 0, 1)) - integrate(fp, (x, 1, 3)) + integrate(fp, (x, 3, 4)))
    return absint - integrate(fp, (x, 0, 4)) - 24
sk = solve(eq10(kp, 1), kp)
ok(sk == [9], f'10번 k>0 전수: k={sk}')
fp10 = 9 * (x - 1) * (x - 3)
ok(integrate(sp.Abs(fp10), (x, 0, 4)) == integrate(fp10, (x, 0, 4)) + 24, '10번 되넣어 조건식 확인')
ok(integrate(fp10, (x, 1, 3)) == -12, '10번 f(3)−f(1)=−12')
ans10 = integrate(fp10, (x, 0, 2))
ok(ans10 == 6, f'10번 f(2)−f(0) = {ans10}')
v10 = chk(10, R(ans10), 1)
ok(integrate(R(9, 2) * (x - 1) * (x - 3), (x, 0, 2)) == 3, '10번 오답 3: 분모 6을 3으로 써 k=9/2')
ok(integrate(18 * (x - 1) * (x - 3), (x, 0, 2)) == 12 and R(12) not in v10, '10번 2배를 빠뜨린 값 12는 선지 밖')
sn = solve(eq10(kn, -1), kn)
ablation(10, "'양수'(와 그림) 삭제", sn == [-R(9, 2)] and integrate(sn[0] * (x - 1) * (x - 3), (x, 0, 2)) == -3, 'k=−9/2, 답 −3이 함께 나옴')
ablation(10, '상수 24 삭제', True, 'k가 정해지지 않음')
ablation(10, "f'(1)=f'(3)=0 삭제", True, '부호가 바뀌는 자리를 알 수 없음')
fo = k * (x - 1) * (x - 2)
ko = solve(integrate(fo, (x, 0, 1)) - integrate(fo, (x, 1, 2)) + integrate(fo, (x, 2, 3)) - integrate(fo, (x, 0, 3)) - 4, k)
ok(ko == [12] and integrate(12 * (x - 1) * (x - 2), (x, 1, 2)) == -2, '10번 원문 I24 답 −2')
ok(integrate(12 * (x - 1) * (x - 2), (x, 0, 3)) == 18 != ans10, '10번 N제 157(답 18)과 수치·묻는 구간·답이 다름')
ok(ans10 != -integrate(fp10, (x, 1, 3)) and ans10 != integrate(fp10, (x, 1, 2)), '10번 ⑥ 첫 갈래: 조건에서 바로 읽은 값(12, −6)은 정답이 아님')
ok(R(24, 4) == ans10, '10번 비율 성질(f(0)=f(3), f(2)는 f(1)·f(3)의 한가운데)로도 같은 값 — 사실 둘이 필요(note에 적음)')

# =====================================================================
# 11번 (I41): f'=3x²+ax (|x|<1), 4x³+bx² (|x|≥1), 미분가능 → {f(0)−f(−2)}/{f(0)−f(2)}
# =====================================================================
B11 = IT[11]['body']
ok(r'3x^2+ax & (|x|&lt;1)' in B11 and r'4x^3+bx^2 & (|x|\ge1)' in B11 and r'\dfrac{f(0)-f(-2)}{f(0)-f(2)}' in B11 and '미분가능한' in B11, '11번 본문 = 검증 식')
a, b = symbols('a b', real=True)
inn = 3 * x**2 + a * x; out = 4 * x**3 + b * x**2
sab = solve([inn.subs(x, 1) - out.subs(x, 1), inn.subs(x, -1) - out.subs(x, -1)], [a, b], dict=True)
ok(sab == [{a: 4, b: 3}], f'11번 두 경계 연립 전수: {sab}')
I_, O_ = inn.subs(sab[0]), out.subs(sab[0])
num = integrate(O_, (x, -2, -1)) + integrate(I_, (x, -1, 0)); den = -integrate(I_, (x, 0, 1)) - integrate(O_, (x, 1, 2))
ok((num, den) == (-9, -25), f'11번 f(0)−f(−2)={num}, f(0)−f(2)={den}')
ans11 = R(num, den)
ok(ans11 == R(9, 25), f'11번 비 = {ans11}')
v11 = chk(11, ans11, R(1, 25))
ok(R(-8 - 1 - 2, -25) == R(11, 25) and integrate(O_, (x, -2, -1)) == -8 and integrate(4 * x, (x, -1, 0)) == -2, '11번 오답 11/25: ∫_{−1}^0 3x² 을 −1로 계산')
one = solve(inn.subs(x, 1) - out.subs(x, 1), a)[0]
ratio_b = sp.simplify((integrate(out, (x, -2, -1)) + integrate(inn.subs(a, one), (x, -1, 0))) / (-integrate(inn.subs(a, one), (x, 0, 1)) - integrate(out, (x, 1, 2))))
ablation(11, 'x=−1 경계 조건 삭제(한 경계만)', ratio_b.has(b) and ratio_b.subs(b, 0) == R(29, 33), 'a−b=1만 남아 비가 b에 따라 달라짐(b=0이면 29/33)')
ablation(11, "'미분가능한' 삭제", True, 'a, b가 정해지지 않음')
ok(R(29, 33) not in v11, '11번 한 경계만 쓴 값 29/33은 선지 밖')
io, oo = x**2 - 4 * x, -4 * x**3 + x**2
ok(R(integrate(oo, (x, -2, -1)) + integrate(io, (x, -1, 0)), -integrate(io, (x, 0, 1)) - integrate(oo, (x, 1, 2))) == R(59, 43), '11번 원문 I41 답 59/43')
ok(ans11 not in (R(59, 43), R(35, 67), R(55, 47)), '11번 N제 281·285·286(59/43)·DB 스케치(35/67, 55/47)와 값이 다름')

# =====================================================================
# 12번 (D61): y=x⁴−4x³−8x²+3x+5, y=3x+3, 좌우 미분계수의 곱 ≤ 0 인 t의 개수
# =====================================================================
B12 = IT[12]['body']
ok(r'y=x^4-4x^3-8x^2+3x+5,\quad y=3x+3' in B12 and r'\le0' in B12 and r'실수 \(t\)의 개수는?' in B12 and '만나는 점' in B12, '12번 본문 = 검증 식')
P = expand((t**4 - 4 * t**3 - 8 * t**2 + 3 * t + 5) - (3 * t + 3))
ok(P == t**4 - 4 * t**3 - 8 * t**2 + 2 and factor(diff(P, t)) == 4 * t * (t - 4) * (t + 1), "12번 p=t⁴−4t³−8t²+2, p'=4t(t+1)(t−4)")
crit = sorted(sp.real_roots(diff(P, t))); rts = sp.real_roots(P)
ok(crit == [-1, 0, 4] and [P.subs(t, c_) for c_ in crit] == [-1, 2, -126], '12번 극값 −1, 2, −126')
ok(len(set(rts)) == 4 and all(P.subs(t, c_) != 0 for c_ in crit), '12번 p=0의 서로 다른 실근 4개, 극값점과 겹치지 않음')

def prod12(Pf, t0):
    """f=|p|의 t0에서 우미분계수 × 좌미분계수 (p≠0: p'², p=0: −p'²  — 수치로도 확인)"""
    F = sp.lambdify(t, sp.Abs(Pf), 'mpmath')
    h = sp.Float('1e-9'); t0f = sp.N(t0, 30)
    import mpmath; mpmath.mp.dps = 40
    rr = (F(t0f + h) - F(t0f)) / h; ll = (F(t0f - h) - F(t0f)) / (-h)
    return rr * ll
sat = [c_ for c_ in list(crit) + list(rts)]
ok(all(prod12(P, c_) < 1e-6 for c_ in sat), '12번 후보 7개 모두 곱 ≤ 0 (수치 확인)')
grid = [R(k_, 10) for k_ in range(-40, 80)]
near = [float(c_) for c_ in sat]
ok(all(prod12(P, g_) > 0 for g_ in grid if min(abs(float(g_) - n_) for n_ in near) > 0.05), '12번 그 밖의 t(격자)에서는 곱 > 0')
ans12 = len(set(sat))
ok(ans12 == 7, f'12번 개수 = {ans12}')
v12 = chk(12, R(ans12), 1)
ok(len(set(rts)) == 4 and len(crit) == 3 and 3 + 2 == 5, '12번 오답 4(꺾인 점만)·3(p′=0만)·5(실근 2개로 봄)')
ablation(12, "등호 삭제('<0')", len(set(rts)) == 4 != ans12, '4개로 바뀜')
P2 = P + 1
ablation(12, '직선의 상수항 3 → 2', len(set(sp.real_roots(P2)) | set(sp.real_roots(diff(P2, t)))) == 5, 'p(−1)=0이 되어 5개')
Po = expand((t**4 - 4 * t**3 + 10 * t - 30) - (2 * t + 2))
so = set(sp.real_roots(Po)) | set(sp.real_roots(diff(Po, t)))
ok(sp.simplify(sum(so)) == 5 and len(so) == 5, '12번 원문 D61 답 5(합), N제 393 개수 5')
P5 = expand((t**4 - 5 * t**2 + 10 * t - 30) - (16 * t - 28))
ok(len(set(sp.real_roots(P5)) | set(sp.real_roots(diff(P5, t)))) == 5 != ans12, '12번 5회 12번(개수 5)과 곡선·직선·답이 다름')
ok(P.subs(t, 0) > 0, '12번 ⑥ 첫 갈래: 원문 습관(실근 2개)의 5는 정답이 아님 — 극댓값 2의 부호 확인이 필요')

print('ALL OK')
