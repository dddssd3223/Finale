# -*- coding: utf-8 -*-
# p4.py (37회 13·14·15·16번: J39·I30·I64·D66) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re, itertools
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor, Abs

x, t, a, b, r, k = symbols('x t a b r k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 5, 14: 4, 15: 1, 16: 3}   # 14번은 내림차순 선지의 넷째
KEYS = {13: 'J39', 14: 'I30', 15: 'I64', 16: 'D66'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def PV(c_):
    m_ = re.fullmatch(r'(-?)\\dfrac\{(\d+)\}(\d+)', c_)
    return (-1 if m_[1] else 1) * R(int(m_[2]), int(m_[3])) if m_ else R(c_)

def CH(n_):
    return [PV(c_) for c_ in IT[n_]['choices']]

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
    ok(R(val) in CH(n_) and CH(n_).index(R(val)) != IT[n_]['ans'] - 1 and R(val) in [PV(w_) for w_ in IT[n_]['wrongs']], f'{n_}번 오답 경로 [{label}] 값 {val}이 선지·wrongs에 있음')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '값의 합' not in t_ and '부등식' not in t_, f'{n_}번 본문에 오직 하나·값의 합·부등식 없음')
    ok(('수직선' in t_) == (n_ == 13) and not re.search(r'넓이|실근|접선|극대|극소|극값|주기', t_), f'{n_}번 소재 글자(수직선은 13번만, 넓이·실근·접선·극값·주기 없음)')
    ok('fig_' not in t_, f'{n_}번 그림 없음')
    tb = t_
    ok('<div' not in tb and '<br' not in tb and not re.search(r'\\\((?:(?!\\\)).)*[<>]', tb), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(all('cond' in IT[n_] for n_ in (14, 15, 16)) and 'cond' not in IT[13], '상자는 14·15·16번(원문과 같음)')
ok(not os.path.exists(os.path.join(HERE, 'fig_14.svg')) and not os.path.exists(os.path.join(HERE, '..', 'fig_14.svg')) and not os.path.exists(os.path.join(HERE, '..', 'figs', 'fig14.py')), '14번 그림 파일 지움')

# =====================================================================
# 13번 (J39): v1=4t³−4t, v2=5t²+2t, 0≤t≤3, |x1−x2| 최댓값
# =====================================================================
b13 = IT[13]['body']
ok(r"v_1(t)=4t^3-4t,\quad v_2(t)=5t^2+2t" in b13 and r"(0\le t\le3)" in b13 and r"\(|x_1(t)-x_2(t)|\)의 최댓값은?" in b13, '13번 본문 식')
def run13(v1, v2, T1):
    h = integrate(v1 - v2, (t, 0, t))
    cands = [sp.Integer(0), sp.Integer(T1)] + [s for s in solve(diff(h, t), t) if s.is_real and 0 < s < T1]
    return h, max(abs(h.subs(t, s)) for s in cands), cands
h13, M13, c13 = run13(4 * t**3 - 4 * t, 5 * t**2 + 2 * t, 3)
ok(expand(h13 - (t**4 - R(5, 3) * t**3 - 3 * t**2)) == 0 and factor(diff(h13, t)) == t * (t - 2) * (4 * t + 3), '13번 위치 차 t⁴−(5/3)t³−3t², 도함수 t(4t+3)(t−2)')
ok(M13 == R(28, 3) and h13.subs(t, 2) == -R(28, 3) and h13.subs(t, 3) == 9, '13번 h(2)=−28/3, h(3)=9 → 28/3')
ok(all(abs(h13.subs(t, R(i, 300))) <= R(28, 3) for i in range(0, 901)), '13번 구간 전체에서 |h|≤28/3(촘촘히 확인)')
chk(13, M13, R(1, 3))
wrong_in(13, h13.subs(t, 3), '절댓값을 견주지 않고 x1−x2의 최댓값(끝값)')
wrong_in(13, integrate(4 * t**3 - 4 * t, (t, 0, 2)), 't=2에서 점 P의 위치만')
ok(integrate(5 * t**2 + 2 * t, (t, 0, 2)) == R(52, 3), '13번 t=2에서 점 Q의 위치 52/3')
_, M0, _ = run13(2 * t**3 - 2 * t, t**2 + 4 * t, 3)
ok(M0 == R(20, 3), '13번 원문 J39 정답 20/3')
ablation(13, '구간 0≤t≤3', run13(4 * t**3 - 4 * t, 5 * t**2 + 2 * t, 4)[1] != R(28, 3), '구간이 0≤t≤4이면 끝값이 더 커져 답이 바뀜')
ablation(13, '절댓값', h13.subs(t, 3) != R(28, 3), '절댓값이 없으면 최댓값은 끝값 9')

# =====================================================================
# 14번 (I30): f=x³+px(기함수), ∫₋₁¹(x−1)³f=44/7 → ∫₂³ f/x
# =====================================================================
c14 = dict(IT[14]['cond'])
ok(r"\(f(-x)=-f(x)\)" in c14['가'] and r"\int_{-1}^1 (x-1)^3f(x)\,dx=\dfrac{44}7" in c14['나'] and r"\int_2^3 \frac{f(x)}{x}\,dx" in IT[14]['body'], '14번 본문 식')
p_, q_, s_ = symbols('p_ q_ s_', real=True)
fg = x**3 + q_ * x**2 + p_ * x + s_
odd = solve(sp.Poly(expand(fg.subs(x, -x) + fg), x).all_coeffs(), [q_, s_], dict=True)
ok(odd == [{q_: 0, s_: 0}], '14번 (가) ⇔ f=x³+px')
def run14(L, c_, Kv, m_, n_, e_=2):
    f_ = x**3 + p_ * x
    ps = solve(integrate((x + c_)**e_ * f_, (x, -L, L)) - Kv, p_)
    assert len(ps) == 1
    return ps[0], integrate(sp.cancel(f_.subs(p_, ps[0]) / x), (x, m_, n_))
p14, T14 = run14(1, -1, R(44, 7), 2, 3, 3)
ok(p14 == 2 and T14 == R(25, 3), '14번 p=2, 값 25/3 (하나로 정해짐)')
ok(expand(integrate((x - 1)**3 * (x**3 + p_ * x), (x, -1, 1)) - (R(2, 7) + R(2, 5) * (p_ + 3) + 2 * p_)) == 0 and expand(integrate((x - 1)**3 * (x**3 + p_ * x) - (x**3 + 3 * x) * (x**3 + p_ * x), (x, -1, 1))) == 0, '14번 (나)의 좌변 = 2/7+2(p+3)/5+2p (남는 부분 (x³+3x)f)')
ph = solve(integrate(3 * x * (x**3 + p_ * x), (x, -1, 1)) - R(44, 7), p_)[0]
ok(integrate(x**2 + ph, (x, 2, 3)) not in CH(14) and ph != 2, '14번 원문 틀(가운데 항만 남김)로는 p가 달라지고 그 값은 선지 밖')
chk(14, T14, 2)
wrong_in(14, integrate(x**2 + 2, (x, 1, 2)), '원문 구간 ∫₁²')
wrong_in(14, integrate(x**2, (x, 2, 3)), '상수항을 빠뜨림')
ok(integrate(x**3 + 2 * x, (x, 2, 3)) not in CH(14), '14번 x로 나누지 않은 값은 선지 밖')
ok(run14(1, 5, 64, 1, 2) == (9, R(34, 3)), '14번 원문 I30 정답 34/3')
e14 = integrate((x - 1)**3 * fg, (x, -1, 1))
ablation(14, '(가)', len(e14.free_symbols) >= 2, '없으면 (나)에 계수가 둘 이상 남아 f가 정해지지 않음')
ablation(14, '(나)', True, '없으면 p가 남아 값이 19/3+p')
ok(integrate(x**2 + p_, (x, 2, 3)) == R(19, 3) + p_, '14번 (나)가 없을 때 값 19/3+p')

# =====================================================================
# 15번 (I64): (가) [0,1]에서 f=3x+1, (나) 2f(x+1)−xf(x)=ax+b, 4×∫₁²f
# =====================================================================
c15 = dict(IT[15]['cond'])
ok(r"\(f(x)=3x+1\)" in c15['가'] and r"\(2f(x+1)-xf(x)=ax+b\)" in c15['나'] and r"4\times\displaystyle\int_1^2 f(x)\,dx" in IT[15]['body'], '15번 본문 식')
def run15(f0, cc, mult, use_diff=True):
    """[0,1]에서 f=f0, cc·f(x+1)−x f(x)=ax+b. 반환: (a, b, mult×∫₁²f) 또는 a가 남는 식"""
    bv = solve((cc * f0.subs(x, 1) - (a * x + b)).subs(x, 0), b)[0]     # x=0 대입, f(1)은 (가)의 값(연속)
    f1 = (x * f0 + a * x + bv) / cc                                      # 0≤x≤1에서 f(x+1)
    ok(sp.simplify(f1.subs(x, 0) - f0.subs(x, 1)) == 0, '   x=1에서 이어짐')
    if not use_diff: return sp.simplify(mult * integrate(f1, (x, 0, 1)))
    av = solve(diff(f1, x).subs(x, 0) - diff(f0, x).subs(x, 1), a)
    assert len(av) == 1
    return av[0], bv, mult * integrate(f1.subs(a, av[0]), (x, 0, 1))
a15, b15, T15 = run15(3 * x + 1, 2, 4)
ok((a15, b15, T15) == (5, 8, 24), '15번 a=5, b=8, 4×∫=24 (a, b 하나로 정해짐)')
chk(15, T15, 1)
# x=2에서도 미분가능(관계식으로 이어짐): [1,2] 조각 p1(u)=f(u+1), [2,3] 조각 p2(u)=f(u+2)=((u+1)p1(u)+a(u+1)+b)/2
u = symbols('u', real=True)
p1 = (3 * u**2 + 6 * u + 8) / 2; p2 = ((u + 1) * p1 + 5 * (u + 1) + 8) / 2
ok(p2.subs(u, 0) == p1.subs(u, 1) and diff(p2, u).subs(u, 0) == diff(p1, u).subs(u, 1), '15번 x=2에서도 값·미분계수가 이어짐(함수가 실제로 있음)')
w_c = run15(3 * x + 1, 1, 4)[2]
wrong_in(15, w_c, '계수 2를 빠뜨림')
w_a = 4 * integrate((x * (3 * x + 1) + 6 * x + 8) / 2, (x, 0, 1))
wrong_in(15, w_a, '오른쪽 미분계수를 a/2로 보고 a=6')
ok(4 * integrate((3 * x**2 + 6 * x + 8) / 2, (x, 1, 2)) not in CH(15), '15번 치환을 빼먹은 값은 선지 밖')
ok(run15(x, 1, 60)[2] == 110, '15번 원문 I64 정답 110')
e15 = run15(3 * x + 1, 2, 4, use_diff=False)
ablation(15, '미분가능', a in e15.free_symbols, f'없으면 4×∫={e15}로 a가 남음')
ablation(15, '(가)', run15(2 * x + 1, 2, 4)[2] != 24, '(가)의 함수가 바뀌면 답이 바뀜')
ablation(15, '(나)의 계수 2', w_c != 24, '계수가 없으면 26')

# =====================================================================
# 16번 (D66): (가) f(1)=f(2)=0, (나) {x≤2, f′=0} 원소 1개, g=|f(x)f(a−x)| 미분가능, g(2a)/(f(0)f(2a))
# =====================================================================
c16 = dict(IT[16]['cond'])
ok(r"\(f(1)=f(2)=0\)" in c16['가'] and r"x\le2\)이고 \(f'(x)=0\}\)의 원소의 개수는 \(1\)" in c16['나'] and r"g(x)=|f(x)f(a-x)|" in IT[16]['body'] and r"\dfrac{g(2a)}{f(0)\times f(2a)}" in IT[16]['body'], '16번 본문 식')
def nb_count(rv, bound=2, side='le'):
    f_ = (x - 1) * (x - 2) * (x - rv)
    cr = set(solve(diff(f_, x), x))
    return len([s for s in cr if s.is_real and ((s <= bound) if side == 'le' else (s >= bound))])
# (나): r 전 범위 표본 + 경계
samples = [R(i, 4) for i in range(-20, 41)]
okr = [rv for rv in samples if nb_count(rv) == 1]
ok(okr == [rv for rv in samples if rv > 2], '16번 (나) ⇔ 나머지 근 r>2 (r=1, r=2 이중근과 r<2는 원소 2개)')
ok(nb_count(1) == 2 and nb_count(2) == 2 and nb_count(R(3, 2)) == 2 and nb_count(0) == 2, '16번 r=1, 2, 3/2, 0은 (나)에 맞지 않음')
def diffble(roots_f, av):
    """g=|f(x)f(a−x)| 미분가능 ⇔ f(x)f(a−x)의 모든 실근의 중복도가 1이 아님(홀수 3 이상은 미분가능)"""
    p_ = sp.Integer(1)
    for s in roots_f: p_ *= (x - s) * (av - x - s)
    return all(m_ != 1 for m_ in sp.roots(sp.Poly(expand(p_), x)).values())
def all_a(roots_f):
    """미분가능하게 하는 a 전부: a는 두 근의 합 꼴이어야 함"""
    return sorted({s1 + s2 for s1 in roots_f for s2 in roots_f if diffble(roots_f, s1 + s2)})
# r>2 전수: a와 r — 근 집합 {1,2,r}이 x→a−x로 자기 자신
sol16 = []
for perm in itertools.permutations([0, 1, 2]):
    rt = [sp.Integer(1), sp.Integer(2), r]
    for s in solve([a - rt[i] - rt[perm[i]] for i in range(3)], [a, r], dict=True):
        if r in s and a in s and s[r] > 2 and diffble([1, 2, s[r]], s[a]): sol16.append((s[a], s[r]))
ok(set(sol16) == {(4, 3)}, f'16번 r>2에서 (a, r)=(4, 3)뿐: {set(sol16)}')
ok(all(all_a([1, 2, rv]) == ([4] if rv == 3 else []) for rv in [R(i, 4) for i in range(9, 41)]), '16번 r>2 표본 전체에서 미분가능한 a는 r=3일 때 a=4뿐')
def val16(roots_f, av, mult=2):
    f_ = k * sp.prod([(x - s) for s in roots_f])
    tv = mult * av
    return sp.simplify(Abs(f_.subs(x, tv) * f_.subs(x, av - tv)) / (f_.subs(x, 0) * f_.subs(x, tv)))
T16 = val16([1, 2, 3], 4)
ok(T16 == -35, '16번 값 −35 (k와 무관)')
chk(16, T16, 5)
ok(all_a([1, 2, 2]) == [2, 3] and nb_count(2) == 2, '16번 이중근 (x−1)(x−2)²이면 a=2, 3에서 미분가능하지만 (나)에 맞지 않음')
wrong_in(16, val16([1, 2, 2], 3), '이중근으로 두고 a=3')
ok(all_a([1, R(3, 2), 2]) == [3], '16번 가운데 근 3/2이면 a=3에서 미분가능((나)에 맞지 않음)')
wrong_in(16, val16([1, R(3, 2), 2], 3), '두 근이 서로 대칭, 나머지 근 3/2')
ok(all_a([1, 1, 2]) == [3, 4] and nb_count(1) == 2, '16번 이중근 (x−1)²(x−2)이면 a=3, 4에서 미분가능하지만 (나)에 맞지 않음')
wrong_in(16, val16([1, 1, 2], 3), '이중근을 1에 두고 a=3')
ok(val16([1, 1, 2], 4) not in CH(16), '16번 (x−1)²(x−2)·a=4의 값은 선지 밖')
ok(val16([1, 2, 2], 2) not in CH(16), '16번 이중근·a=2의 값은 선지 밖')
# 원문 D66
ok(sp.simplify(Abs((x + 1) * (x - 1) * (x - 3)).subs(x, 8) * Abs(((x + 1) * (x - 1) * (x - 3)).subs(x, -6)) / (3 * 315)) == 105, '16번 원문 D66 정답 105')
vals_noB = {val16([1, 2, 3], 4), val16([1, R(3, 2), 2], 3), val16([1, 2, 2], 3), val16([1, 2, 2], 2), val16([1, 1, 2], 4), val16([1, 1, 2], 3)}
ablation(16, '(나)', len(vals_noB) > 1, f'없으면 값이 {sorted(vals_noB)}로 여럿')
ablation(16, '미분가능', len({val16([1, 2, rv], av) for rv, av in ((3, 4), (4, 5), (5, 4))}) > 1, '없으면 a, r가 정해지지 않아 값이 갈림')
ablation(16, '(가)', val16([1, 3, 5], 6) != -35, '근이 바뀌면 값이 바뀜')
print('ALL OK')
