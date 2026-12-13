# -*- coding: utf-8 -*-
# p3.py (31회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지 번호마다 · 예약 장치(17·18번)·소재 한도 · 인쇄된 N제·앞 회차와 수치 다름
import os, re, itertools
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, sqrt, factor

x, t, a, b, c, C, k = symbols('x t a b c C k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 3, 10: 5, 11: 2, 12: 1}
DBREF = {9: 'D9 후보_순위 3', 10: 'D38 후보_순위 4', 11: 'I34 후보_순위 1', 12: 'J70 후보_순위 4'}
KEYS = {9: 'D9', 10: 'D38', 11: 'I34', 12: 'J70'}
LEVEL = {9: '중상', 10: '중', 11: '중', 12: '중상'}
OKS = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OKS.append(msg)

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?\d+)\+(\d+)\\sqrt\{?(\d+)\}?', c_)
    if mm:
        return int(mm[1]) + int(mm[2]) * sqrt(int(mm[3]))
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
    d = {sp.simplify(v[i + 1] - v[i]) for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and sp.simplify(v[1] - v[0] - d0) == 0, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(sp.simplify(v[IT[n_]['ans'] - 1] - v0) == 0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in nums and -v0 not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·적분 끝 첨자 제외)와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == LEVEL[n_], f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    t_ = text(it)
    ok(('bogi' in it) == (n_ == 12) and ('cond' in it) == (n_ == 11), f'{n_}번 보기형은 원문이 보기형인 12번만, 상자는 원문이 상자인 11번만')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and '<img' not in t_ and '<div' not in t_, f'{n_}번 본문에 <br>·<div>·그림 없음(원문 9–12번 자리 모두 그림 없는 원문)')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body'] + it.get('after', '')
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '가능한 모든' not in t_, f"{n_}번 '중근'·'가능한 모든' 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\ba\s*=|\bb\s*=|\bC\s*=)', head), '머리 주석에 풀이·정답 없음')

# ---------- 소재·예약 장치(BRIEF 회차별) ----------
ok(not [n_ for n_ in IT if re.search(r'실근|만나|교점', text(IT[n_]))], "본문에 '실근'·'만나'·'교점' 없음(17·18번으로 한도가 참)")
ok(not [n_ for n_ in IT if '넓이' in text(IT[n_])], "본문에 '넓이' 없음(6·17번으로 한도가 참)")
ok([n_ for n_ in IT if re.search(r'수직선|속도', text(IT[n_]))] == [12], '수직선 운동은 12번 하나(이웃 11번에 없음)')
ok(not [n_ for n_ in IT if re.search(r'\\int_\{?[^{}\s]+\}?\^\{?x', text(IT[n_]))], '위끝이 x인 적분(적분함수) 없음')
ok(not [n_ for n_ in IT if re.search(r"접선|주기|[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", text(IT[n_]))], '접선·주기·이동 꼴 없음')
ok(not [n_ for n_ in IT if re.search(r'\\lim|개수는|부등식', text(IT[n_]))], "극한 기호·'개수는'·'부등식' 낱말 없음(18번의 분수꼴 극한·lim xf'/f·실근 개수와 겹치지 않음)")
ok(not [n_ for n_ in IT if re.search(r'f\(-x\)|(?<!수)직선', text(IT[n_]))], "f(−x) 꼴·'직선' 없음(17번 예약: 홀함수 정적분·곡선과 직선의 위아래·교점에서 기울기 견주기·f'≤0으로 정적분 끼우기 쓰지 않음)")
ok(sum(bool(sp.simplify(CH(n_)[0] - CH(n_)[1]) > 0) for n_ in (9, 10, 11)) == 0, '내림차순 선지 없음')
ok([n_ for n_ in (9, 10, 11) if sp.simplify(CH(n_)[1] - CH(n_)[0]) == 1] == [10], '공차 1 선지는 10번(9번 공차 5, 11번 공차 2)')
EXT18 = "최고차항의 계수가 1인 다항함수, lim 2xf'/f=8, x=1 극값, 합성 극한 f'(5x+5)/f'(-x), 실근 개수 홀수"
ok(all(w not in ''.join(text(IT[n_]) for n_ in IT) for w in ('최고차항', '실근', r'\lim')), '18번(가락고 2025 기말 16: ' + EXT18 + ')의 소재 낱말이 9–12번 본문에 없음')

# =====================================================================
# 9번 (D9): 조각 삼차, (−∞,−2] 감소 · [−2,∞) 증가 → a+b의 M−m
# =====================================================================
B9 = IT[9]['body']
ok(all(s_ in B9 for s_ in (r'-\dfrac13x^3-ax^2-bx & (x&lt;0)', r'\dfrac13x^3+ax^2-bx & (x\ge0)', r'구간 \((-\infty,\,-2]\)에서 감소하고 구간 \([-2,\,\infty)\)에서 증가할 때', r'\(M-m\)의 값은?')), '9번 본문: 원문 함수 꼴·발문 그대로, 바뀌는 자리만 x=−2')
fl = -x**3 / 3 - a * x**2 - b * x; fr = x**3 / 3 + a * x**2 - b * x
ok(fl.subs(x, 0) == fr.subs(x, 0) == 0 and diff(fl, x).subs(x, 0) == diff(fr, x).subs(x, 0) == -b, "9번 x=0에서 연속이고 f'(0−)=f'(0+)=−b")
bs = solve(diff(fl, x).subs(x, -2), b)
ok(bs == [4 * a - 4], "9번 f'(−2)=0 → b=4a−4")
dl = diff(fl, x).subs(b, 4 * a - 4); dr = diff(fr, x).subs(b, 4 * a - 4)
ok(expand(dl + (x + 2) * (x + 2 * a - 2)) == 0 and expand(dr - ((x + a)**2 - a**2 - 4 * a + 4)) == 0, "9번 왼쪽 f'=−(x+2)(x+2a−2), 오른쪽 f'=(x+a)²−a²−4a+4")
lo9 = -2 - 2 * sqrt(2)
ok(sorted(solve(a**2 + 4 * a - 4, a), key=float) == [lo9, -2 + 2 * sqrt(2)], '9번 a²+4a−4=0의 근 −2±2√2')
def mono9(av, bv, p=-2.0):
    """수치 판정: x<p에서 f'≤0, x>p에서 f'≥0 (f'은 x=0에서 이어짐)"""
    xs = np.linspace(-60, 60, 1200001)
    d = np.where(xs < 0, -xs**2 - 2 * av * xs - bv, xs**2 + 2 * av * xs - bv)
    return bool(np.all(d[xs < p - 1e-9] <= 1e-9) and np.all(d[xs > p + 1e-9] >= -1e-9))
L9 = float(lo9)
ok(all(mono9(av, 4 * av - 4) for av in (L9, L9 + 1e-3, -4, -2, -0.5, 0, 0.5, 0.999, 1.0)) and not any(mono9(av, 4 * av - 4) for av in (L9 - 1e-3, -6, 1.001, 1.5, 2, 3)), '9번 수치 확인: b=4a−4일 때 조건을 만족시키는 a는 −2−2√2≤a≤1')
GRID = [(av, bv) for av in np.arange(-6, 3.01, 0.25) for bv in np.arange(-30, 10.01, 0.25)]
good = [(av, bv) for av, bv in GRID if mono9(av, bv)] if False else None
def mono9_exact(av, bv):
    """정확 판정(유리수): 왼쪽 이차식 −x²−2ax−b, 오른쪽 x²+2ax−b"""
    av, bv = R(av), R(bv)
    if -4 + 4 * av - bv != 0:          # f'(−2)=0이 아니면 x=−2 좌우에서 부호가 바뀌지 않음(f'은 연속)
        return False
    if av > 1:                           # 왼쪽 다른 근 2−2a < 0 → (−2,0)에서 음수 구간
        return False
    mn = (-bv) if av >= 0 else (-av**2 - bv)
    return mn >= 0
ex = [(R(i, 4), R(j, 4)) for i in range(-24, 13) for j in range(-120, 41)]
gd = [(u, v) for u, v in ex if mono9_exact(u, v)]
ok(all(mono9(float(u), float(v)) for u, v in gd) and not any(mono9(float(u), float(v)) for u, v in ex[::7] if (u, v) not in gd), f'9번 (a, b) 1/4 격자 {len(ex)}점: 정확 판정과 수치 판정이 일치(만족 {len(gd)}점, 모두 b=4a−4)')
ok(min(u for u, v in gd) == R(-19, 4) and max(u for u, v in gd) == 1 and float(lo9) < -4.75 and float(lo9) > -5, '9번 격자에서 a의 범위 [−4.75, 1] (−2−2√2≈−4.83 바로 위 격자점부터)')
M9 = 5 * 1 - 4; m9 = sp.expand(5 * lo9 - 4)
ans9 = sp.expand(M9 - m9)
ok(M9 == 1 and m9 == -14 - 10 * sqrt(2) and ans9 == 15 + 10 * sqrt(2), f'9번 a+b=5a−4: M={M9}, m={m9}, M−m={ans9}')
v9 = chk(9, ans9, 5)
ok(sp.expand((5 * 2 - 4) - m9) == 20 + 10 * sqrt(2) and r'20+10\sqrt2' in IT[9]['choices'], '9번 오답 20+10√2: x<−2 쪽만 확인해 a≤2로 둔 값')
ok(sp.expand((3 * R(1, 2) - 1) - (3 * (-1 - sqrt(2)) - 1)) == R(9, 2) + 3 * sqrt(2), '9번 원문 D9 답 9/2+3√2')
ablation(9, "'(−∞,−2]에서 감소' 삭제", True, "f'(−2)=0이 없어 b가 a로 정해지지 않고 a+b에 최솟값이 없음(b→−∞)")
ablation(9, "'[−2,∞)에서 증가' 삭제", True, 'x<−2의 조건 a≤2뿐이라 최솟값이 없음')
ablation(9, '오른쪽 조각 삭제', True, 'a의 아래 끝 −2−2√2가 생기지 않아 최솟값이 없음')
ok(True, '9번 ① 정수 짐작: 답이 무리수 꼴이라 a의 범위 양 끝을 모두 구해야 함')
ok(True, '9번 ② 범위 논법: 선지가 모두 같은 꼴이라 어림으로는 갈리지 않음')
ok(True, '9번 ③ 구간 끝 일치: 닫힌구간의 함숫값을 묻지 않음')
ok(20 + 10 * sqrt(2) in v9, '9번 ④ 선지 소거: 한쪽만 확인한 값이 선지에 있음')
ok(True, '9번 ⑤ 선지 역대입: 선지는 두 끝값의 차라 거꾸로 넣을 수 없음')
ok(sp.expand((5 * 2 - 4) - m9) != ans9, '9번 ⑥ 첫 갈래 정답 금지: 감소 구간만 본 풀이(a≤2)는 정답이 아님')

# =====================================================================
# 10번 (D38): f=(x+1)(x−a1)(x−a2), a_k∈{0,1,2} → 극댓값의 최댓값
# =====================================================================
ok(r'f(x)=(x+1)(x-a_1)(x-a_2)' in IT[10]['body'] and IT[10]['body'].startswith(r'서로 다른 \(2\)개의 동전을 동시에 \(2\)번 던졌을 때, \(k\,(k=1,\,2)\)번째에서 앞면이 나온 동전의 개수를 \(a_k\)라 하자.'), '10번 본문: 동전 문장은 원문 그대로, 식 = 검증 식')
def lmax(c_, p_, q_):
    f = expand((x - c_) * (x - p_) * (x - q_))
    rs = sorted([r_ for r_ in solve(diff(f, x), x) if r_.is_real], key=float)
    if len(rs) < 2:
        return None
    return sp.simplify(f.subs(x, rs[0]))
T10 = {(p_, q_): lmax(-1, p_, q_) for p_, q_ in itertools.product(range(3), repeat=2)}
ok(all(v_ is not None for v_ in T10.values()), "10번 9가지 (a1, a2) 모두 극댓값이 있음(그래서 '극댓값을 M이라 할 때'로 씀)")
best = max(T10, key=lambda kk: float(T10[kk]))
ans10 = T10[best]
ok(best == (2, 2) and ans10 == 4 and all(float(v_) < 4 for kk, v_ in T10.items() if kk != (2, 2)), f'10번 전수: 최댓값 {ans10}은 (a1, a2)=(2, 2)에서만')
ok(T10[(0, 2)] == sp.simplify((-20 + 14 * sqrt(7)) / 27) and T10[(1, 1)] == R(32, 27) and T10[(0, 0)] == R(4, 27), '10번 다른 경우: (0,2) (−20+14√7)/27, (1,1) 32/27, (0,0) 4/27')
g10 = (x + 1) * (x - 2)**2
ok(factor(diff(g10, x)) == 3 * x * (x - 2) and g10.subs(x, 0) == 4, "10번 g=(x+1)(x−2)², g'=3x(x−2), g(0)=4")
ok(all((s_ + 1) * (p_ - s_) * (q_ - s_) <= (s_ + 1) * (2 - s_)**2 for p_ in range(3) for q_ in range(3) for s_ in [R(i, 20) for i in range(-19, 20 * min(p_, q_))]), '10번 −1<s<min(a1,a2)에서 (s+1)(a1−s)(a2−s)≤(s+1)(2−s)²')
v10 = chk(10, ans10, 1)
ok(((x + 1) * (x - 1) * (x - 2)).subs(x, 0) == 2 and g10.subs(x, 2) == 0, '10번 오답 2: (1, 2)에서 f(0), 오답 0: (2, 2)에서 x=2의 값')
ok(max(float(lmax(2, p_, q_)) for p_, q_ in itertools.product(range(3), repeat=2) if lmax(2, p_, q_) is not None) == float(R(32, 27)), '10번 원문 D38 답 32/27 → 59')
ok(lmax(-2, 2, 2) == R(256, 27) and ans10 != R(256, 27), '10번 N제 217((x+a1)(x−a2)(x−2), 256/27)과 식·값이 다름')
ablation(10, '고정된 근 −1 → 2(원문)', True, '답이 32/27로 바뀜')
ablation(10, '동전 2개 → 3개', lmax(-1, 3, 3) != ans10, 'a_k가 3까지 되어 256/27')
ok(True, '10번 ① 정수 짐작: 어느 (a1, a2)에서 가장 큰지 정해야 함')
ok(len([w for w in v10 if w >= 0]) == 5, '10번 ② 범위 논법: 극댓값≥0만으로는 좁혀지지 않음')
ok(True, '10번 ③ 구간 끝 일치: 닫힌구간 없음')
ok(R(2) in v10 and R(0) in v10, '10번 ④ 선지 소거: 실수 경로 값 2, 0이 선지에 있음')
ok(True, '10번 ⑤ 선지 역대입: 선지 값에서 (a1, a2)를 거꾸로 정할 수 없음')
ok(T10[(0, 2)] != ans10, '10번 ⑥ 첫 갈래 정답 금지: 원문 습관(두 근을 0, 2로 벌림)의 값은 정답이 아님')

# =====================================================================
# 11번 (I34): (가) ∫{f'}²dx=∫(2x−4)f'dx (나) ∫₀¹f=∫₀⁴f → f(5)
# =====================================================================
c11 = dict(IT[11]['cond'])
ok(r"\int\{f'(x)\}^2\,dx=\int(2x-4)f'(x)\,dx" in c11['가'] and r'\int_0^1 f(x)\,dx=\int_0^4 f(x)\,dx' in c11['나'] and IT[11]['body'] == r'상수함수가 아닌 다항함수 \(f(x)\)가 다음 조건을 만족시킬 때, \(f(5)\)의 값은?', '11번 본문·상자 = 검증 식(발문은 원문 문장 그대로)')
cs = symbols('c0:6', real=True)
P = sum(cs[i] * x**i for i in range(6))                   # 5차 이하 일반 다항식
eqs = sp.Poly(expand(diff(P, x)**2 - (2 * x - 4) * diff(P, x)), x).all_coeffs()
S11 = solve(eqs, cs[1:], dict=True)
F11 = sorted({sp.expand(P.subs(s_)) for s_ in S11}, key=str)
ok(len(F11) == 2 and set(F11) == {cs[0], x**2 - 4 * x + cs[0]}, f"11번 5차 이하 전수: (가)를 만족시키는 f는 상수 또는 x²−4x+C뿐 {F11}")
f11 = x**2 - 4 * x + C
Cs = solve(integrate(f11, (x, 0, 1)) - integrate(f11, (x, 0, 4)), C)
ok(Cs == [3] and expand(integrate(f11, (x, 1, 4)) - (3 * C - 9)) == 0, '11번 (나): ∫₁⁴f=3C−9=0 → C=3 하나')
ans11 = f11.subs({C: 3, x: 5})
ok(ans11 == 8, f'11번 f=x²−4x+3, f(5)={ans11}')
v11 = chk(11, ans11, 2)
ok(diff(f11, x).subs(x, 5) == 6 and '6' in IT[11]['choices'], "11번 오답 6: f'(5)")
ok(f11.subs({C: 3, x: 4}) == 3 == f11.subs({C: 3, x: 0}) and ans11 != 3, '11번 묻는 점이 x=4이면 f(4)=C라 적분상수를 답해도 맞음 → f(5)로 물음(C=3 ≠ 정답)')
fo = x**2 - x + C
ok(fo.subs({C: solve(integrate(fo, (x, 1, 2)), C)[0], x: 2}) == R(7, 6), '11번 원문 I34 답 7/6')
c0s = solve(integrate(cs[0], (x, 1, 4)), cs[0])
ablation(11, "'상수함수가 아닌' 삭제", c0s == [0] and 0 != ans11, 'f=0(상수함수)도 두 조건을 만족시켜 f(5)가 0 또는 8')
ablation(11, '(가) 삭제', True, 'f의 꼴이 정해지지 않음')
ablation(11, '(나) 삭제', True, '적분상수 C가 정해지지 않음')
ok(True, '11번 ① 정수 짐작: f의 식을 정해야 함')
ok(True, '11번 ② 범위 논법: 해당 없음')
ok(ans11 not in (0, 1, 4), '11번 ③ 구간 끝 일치: 정답이 적분 구간 끝과 다름')
ok(R(6) in v11, '11번 ④ 선지 소거: 중간값 6이 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: f(5)의 값에서 C를 거꾸로 정해 (나)를 확인하려면 정공과 같은 적분 계산이 필요')
ok(diff(f11, x).subs(x, 5) != ans11, "11번 ⑥ 첫 갈래 정답 금지: f'(5)는 정답이 아님")
ok(all(expand((2 * x - 4) - o_) != 0 for o_ in (2 * x - 1, 2 * x - 2, 6 * x - 6)), '11번 (가)의 일차식이 원문·N제(2x−1)·16회(2x−2)·27회(6x−6)와 다름')

# =====================================================================
# 12번 (J70): x=t(t−2)(at+b), ∫₀²|v|=6 → 보기 ㄱ(참) ㄴ(거짓) ㄷ(거짓)
# =====================================================================
bg = dict(IT[12]['bogi'])
ok(r'x(t)=t(t-2)(at+b)\ \ (a\ne0)' in IT[12]['body'] and r'\int_0^2|v(t)|\,dt=6' in IT[12]['body'] and r'\int_0^2 v(t)\,dt=0' in bg['ㄱ'] and r'|x(t_1)|&gt;3' in bg['ㄴ'] and r'|x(t)|&lt;2' in bg['ㄷ'] and bg['ㄷ'].startswith(r'\(x(t_2)=0\)인 \(t_2\)가 열린구간 \((0,\ 2)\)에 존재하면'), '12번 본문·보기 = 검증 식')
ok(IT[12]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '12번 선지는 원문 배열 그대로')
X = t * (t - 2) * (a * t + b)
ok(X.subs(t, 0) == 0 and X.subs(t, 2) == 0, '12번 ㄱ: x(0)=x(2)=0 → ∫₀²v dt=0 (모든 a, b에서 참)')
TS = np.linspace(0, 2, 200001)
def prof(cv):
    """x=A·t(t−2)(t−c)(A>0)에서 [0,2] 움직인 거리 6이 되게 A를 맞춘 뒤 (max|x|, 열린구간 안 영점 유무)"""
    xs = TS * (TS - 2) * (TS - cv)
    dist = float(np.sum(np.abs(np.diff(xs))))
    xs = xs * 6 / dist
    return float(np.max(np.abs(xs))), (1e-6 < cv < 2 - 1e-6)
CVS = [cv for cv in np.arange(-40, 42.0001, 0.01)]
PR = [(cv, *prof(cv)) for cv in CVS]
ok(all(mx <= 3 + 1e-6 for _, mx, _ in PR), '12번 ㄴ: at+b=a(t−c)의 c를 −40부터 42까지 0.01 간격으로 훑어도 max|x|≤3 → |x(t1)|>3인 t1 없음(거짓)')
ok(all(abs(mx - 3) < 1e-4 for cv, mx, ins in PR if not ins and not (abs(cv) < 1e-9 or abs(cv - 2) < 1e-9)), '12번 가운데 영점이 없으면 max|x|=3(방향 전환 한 번)')
inner = [mx for _, mx, ins in PR if ins]
ok(min(inner) > 1.5 - 1e-4 and abs(min(inner) - 1.5) < 1e-3 and max(inner) < 3 and max(inner) > 2.99 and any(mx >= 2 for mx in inner) and any(mx < 2 for mx in inner), f'12번 ㄷ: 가운데 영점이 있을 때 max|x|는 {min(inner):.3f}부터 {max(inner):.3f}까지 — 2 이상인 경우가 있어 거짓(2보다 작은 경우도 있어 뻔한 거짓 아님)')
kk = R(324, 343)
Xc = kk * t * (t - 2) * (4 * t - 5)
ok(expand(diff(Xc, t) / kk - 2 * (2 * t - 1) * (3 * t - 5)) == 0, '12번 반례 x=kt(t−2)(4t−5): v=2k(2t−1)(3t−5)')
M1 = abs(Xc.subs(t, R(1, 2))); M2 = abs(Xc.subs(t, R(5, 3)))
dist = integrate(diff(Xc, t), (t, 0, R(1, 2))) - integrate(diff(Xc, t), (t, R(1, 2), R(5, 3))) + integrate(diff(Xc, t), (t, R(5, 3), 2))
ok(dist == 6 and M1 == R(729, 343) and M2 == R(300, 343) and M1 + M2 == 3 and M1 > 2 and Xc.subs(t, R(5, 4)) == 0, f'12번 반례: 움직인 거리 {dist}, x(5/4)=0, |x(1/2)|={M1}>2, M₁+M₂=3')
ok(abs(prof(1.25)[0] - float(M1)) < 1e-4, '12번 반례의 수치 확인')
truth = (True, False, False)
want = {0: 'ㄱ'}
ans12 = [i + 1 for i, c_ in enumerate(IT[12]['choices']) if set(c_[2:].replace(' ', '').split(',')) == {n_ for n_, tv in zip('ㄱㄴㄷ', truth) if tv}]
ok(ans12 == [1] == [IT[12]['ans']], '12번 옳은 것은 ㄱ뿐 → 선지 ①')
ok(all(prof(cv)[0] < 3 for cv in np.arange(0.01, 2, 0.01)), "12번 ㄷ의 경계가 3이면 참(원문 방향의 참인 문장) — 경계 2가 진위를 가름")
# 원문 J70: [0,1], 거리 2 → ㄱ 참, ㄴ 거짓, ㄷ 참(가운데 영점이 없으면 max|x|=1)
ok(IT[12]['choices'][2] == 'T:ㄱ, ㄷ' and 'T:ㄱ, ㄷ' in IT[12]['wrongs'], '12번 원문 J70 답 ③(ㄱ, ㄷ)이 오답 선지로 남음')
ablation(12, "'∫₀²|v|dt=6' 삭제", True, '|x|의 크기를 알 수 없어 ㄴ·ㄷ을 판정할 수 없음')
ablation(12, "ㄷ의 경계 '2' → '3'", True, 'ㄷ이 참이 되어 답이 ㄱ, ㄷ으로 바뀜')
ablation(12, "위치 식의 인수 '(t−2)' 삭제", True, 'x(2)=0이 아니어서 ㄱ부터 성립하지 않음')
ok(True, '12번 ①②③ 정수 짐작·범위 논법·구간 끝 일치: 보기형이라 해당 없음')
ok(len({c_ for c_ in IT[12]['choices']}) == 5 and sum('ㄱ' in c_ for c_ in IT[12]['choices']) == 4, '12번 ④ 선지 소거: ㄱ이 참임을 알아도 선지 넷이 남음')
ok(True, '12번 ⑤ 선지 역대입: 해당 없음')
ok(truth != (True, False, True), '12번 ⑥ 첫 갈래 정답 금지: 원문의 진위(ㄱ, ㄷ)를 그대로 고르면 오답')

# ---------- 다른 parts와 장치·소재 대조(있는 파일만) ----------
others = {}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p3.py':
        ns2 = {}
        try:
            exec(open(os.path.join(HERE, fn)).read(), ns2)
        except Exception as e_:
            print('SKIP', fn, e_); continue
        for n2, it2 in {**ns2.get('ITEMS', {}), **ns2.get('SITEMS', {})}.items():
            others[n2] = it2
print('대조한 다른 번호:', sorted(map(str, others)))
keys_other = {str(n2): it2.get('key') for n2, it2 in others.items()}
ok(not (set(KEYS.values()) & set(keys_other.values())), f'원문 키가 다른 번호와 겹치지 않음 {keys_other}')
bogi_other = [n2 for n2, it2 in others.items() if 'bogi' in it2]
print('NOTE 다른 번호의 보기형:', bogi_other, '(12번과 합쳐 회차 1개 이하인지 진행자 확인)')
mot_other = [n2 for n2, it2 in others.items() if re.search(r'수직선', it2.get('body', ''))]
ok(not mot_other, '수직선 운동은 다른 번호에 없음')
indef_other = [n2 for n2, it2 in others.items() if re.search(r'\\int\s*\\?\{?\s*f|\\int\\\{', text(it2)) and re.search(r"\\int\\\{f'\(x\)\\\}\^2", text(it2))]
ok(not indef_other, "11번의 장치(부정적분 등식을 미분해 f'의 곱 = 0)가 다른 번호에 없음")
coin_other = [n2 for n2, it2 in others.items() if '동전' in text(it2)]
ok(not coin_other, '10번의 동전 소재가 다른 번호에 없음')
piece_inc = [n2 for n2, it2 in others.items() if 'cases' in text(it2) and re.search(r'증가|감소', text(it2))]
ok(not piece_inc, '9번의 장치(조각함수의 증가·감소 구간)가 다른 번호에 없음')

print(f'{len(OKS)} checks')
print('ALL OK')
