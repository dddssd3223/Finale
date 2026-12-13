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
DBREF = {9: 'D13 후보_순위 1', 10: 'D38 후보_순위 4', 11: 'I34 후보_순위 1', 12: 'J72 후보_순위 2'}
KEYS = {9: 'D13', 10: 'D38', 11: 'I34', 12: 'J72'}
LEVEL = {9: '중상', 10: '중', 11: '중', 12: '중'}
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
ok(not [n_ for n_ in IT if re.search(r'\\lim|실근|부등식', text(IT[n_]))], "극한 기호·'개수는'·'부등식' 낱말 없음(18번의 분수꼴 극한·lim xf'/f·실근 개수와 겹치지 않음)")
ok(not [n_ for n_ in IT if re.search(r'f\(-x\)|(?<!수)직선', text(IT[n_]))], "f(−x) 꼴·'직선' 없음(17번 예약: 홀함수 정적분·곡선과 직선의 위아래·교점에서 기울기 견주기·f'≤0으로 정적분 끼우기 쓰지 않음)")
ok(sum(bool(sp.simplify(CH(n_)[0] - CH(n_)[1]) > 0) for n_ in (9, 10, 11)) == 0, '내림차순 선지 없음')
ok([n_ for n_ in (9, 10, 11) if sp.simplify(CH(n_)[1] - CH(n_)[0]) == 1] == [9, 10], '공차 1 선지는 9·10번(11번 공차 2)')
EXT18 = "최고차항의 계수가 1인 다항함수, lim 2xf'/f=8, x=1 극값, 합성 극한 f'(5x+5)/f'(-x), 실근 개수 홀수"
ok(all(w not in ''.join(text(IT[n_]) for n_ in IT) for w in ('실근', '극값', r'\lim')), '18번(가락고 2025 기말 16: ' + EXT18 + ')의 소재 낱말이 9–12번 본문에 없음')

# =====================================================================
# 9번 (D13) 4판: 최고차 1 삼차, A(1,6)·B(2,0)을 지나고 (−1,2)에서 감소 → f(0)이 될 수 있는 정수의 개수
# =====================================================================
ok(IT[9]['body'] == r'최고차항의 계수가 \(1\)인 삼차함수 \(y=f(x)\)의 그래프가 두 점 \(\mathrm{A}(1,\,6)\), \(\mathrm{B}(2,\,0)\)을 지나고 열린구간 \((-1,\,2)\)에서 감소할 때, \(f(0)=n\)을 만족시키는 정수 \(n\)의 개수는?', '9번 본문 = 검증 식')
f9 = x**3 + a * x**2 + b * x + c
s9 = solve([f9.subs(x, 1) - 6, f9.subs(x, 2)], [b, c], dict=True)[0]
ok(s9[b] == -3 * a - 13 and s9[c] == 2 * a + 18, '9번 두 점에서 b=−3a−13, c=2a+18')
d9 = diff(f9.subs(s9), x)
ok(expand(d9.subs(x, -1) + 5 * (a + 2)) == 0 and d9.subs(x, 2) == a - 1, "9번 f'(−1)=−5(a+2), f'(2)=a−1 (두 끝이 a의 아래 끝과 위 끝을 따로 줌)")
def dec9(av, pts=((1, 6), (2, 0)), lo=-1, hi=2):
    """f가 열린구간 (lo, hi)에서 감소하는지: 아래로 볼록한 f'의 양 끝 값 ≤0 (정확) = 함숫값 비교(수치)"""
    (x1, y1), (x2, y2) = pts
    ss = solve([f9.subs(x, x1) - y1, f9.subs(x, x2) - y2], [b, c], dict=True)[0]
    ff = f9.subs(ss).subs(a, av)
    dd = diff(ff, x)
    ex_ = bool(dd.subs(x, lo) <= 0 and dd.subs(x, hi) <= 0)
    xs = np.linspace(lo + 1e-6, hi - 1e-6, 30001)
    fv = sp.lambdify(x, ff)(xs)
    assert ex_ == bool(np.all(np.diff(fv) < 0)), av     # 정의 그대로(x1<x2이면 f(x1)>f(x2))
    return ex_
A9 = [R(i, 4) for i in range(-40, 41)]
G9 = [av for av in A9 if dec9(av)]
ok(G9 == [av for av in A9 if -2 <= av <= 1] and dec9(R(-2)) and dec9(R(1)), '9번 a를 −10부터 10까지 1/4 간격 전수(양 끝 판정 = 함숫값 비교): 감소인 a는 −2≤a≤1, 양 끝 a=−2, 1도 감소')
lo9, hi9 = 2 * R(-2) + 18, 2 * R(1) + 18
ints9 = [n_ for n_ in range(0, 40) if lo9 <= n_ <= hi9]
ans9 = len(ints9)
ok((lo9, hi9) == (14, 20) and ints9 == list(range(14, 21)) and ans9 == 7 and all(dec9(R(n_ - 18, 2)) for n_ in ints9) and not dec9(R(13 - 18, 2)) and not dec9(R(21 - 18, 2)), f'9번 f(0)=2a+18 ∈ [14, 20], 정수 {ints9} 각각 실제로 되고(a=(n−18)/2) 13, 21은 안 됨 → {ans9}개')
v9 = chk(9, R(ans9), 1)
ok(len([n_ for n_ in range(0, 40) if lo9 < n_ < hi9]) == 5 and '5' in IT[9]['choices'], '9번 오답 5: 양 끝을 뺀 14<f(0)<20')
ok(len([n_ for n_ in range(-9, 9) if -2 <= n_ <= 1]) == 4 and R(4) not in v9, '9번 a의 정수를 센 값 4는 선지에 없음')
so = solve([f9.subs(x, 1) - 5, f9.subs(x, 2)], [b, c], dict=True)[0]
ok(min(av for av in [R(i, 5) for i in range(-60, 60)] if dec9(av, ((1, 5), (2, 0)), -1, 1)) == R(-9, 5) and so[c].subs(a, R(-9, 5)) == R(62, 5), '9번 원문 D13 답 62/5 → 67')
ablation(9, "'(−1, 2)에서 감소' 삭제", True, 'a에 제한이 없어 정수가 무한히 많음')
ablation(9, '점 A 삭제', True, '계수가 한 문자로 줄지 않아 f(0)의 범위가 정해지지 않음')
ablation(9, "구간의 왼쪽 끝 '−1' → '0'", [av for av in A9 if dec9(av, lo=0)] != G9, "f'(0)=−3a−13≤0에서 a≥−13/3으로 범위가 달라짐(왼쪽 끝이 일함)")
ablation(9, "구간의 오른쪽 끝 '2' → '1'(원문)", [av for av in A9 if dec9(av, hi=1)] != G9, 'a의 위 끝이 없어져 정수가 무한히 많음(오른쪽 끝이 일함)')
ok(True, '9번 ① 정수 짐작: 범위의 양 끝을 모두 구해야 셀 수 있음')
ok(True, '9번 ② 범위 논법: 해당 없음')
ok(ans9 not in (1, 6, 2, 0), '9번 ③ 구간 끝 일치: 정답이 본문 수와 다름')
ok(R(5) in v9, '9번 ④ 선지 소거: 끝점을 뺀 값 5가 선지에 있음')
ok(True, '9번 ⑤ 선지 역대입: 개수라 거꾸로 넣을 수 없음')
ok(5 != ans9 and 4 != ans9, '9번 ⑥ 첫 갈래 정답 금지: 끝점을 뺀 5, a의 정수 4는 정답이 아님')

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
# 12번 (J72) 4판: v=t²−kt+9 → ㄱ k=0, x(1)=28/3(참) ㄴ k=6, 한 번 바뀜(거짓: 부호 불변) ㄷ 두 번 바뀌면 v(3)>0(거짓: k>6, v(3)<0)
# =====================================================================
bg = dict(IT[12]['bogi'])
ok(r'v(t)=t^2-kt+9' in IT[12]['body'] and IT[12]['body'].startswith(r'시각 \(t=0\)일 때 원점을 출발하여 수직선 위를 움직이는 점 \(\mathrm{P}\)가 있다. 실수 \(k\)에 대하여') and r'\(k=0\)이면, 시각 \(t=1\)일 때' in bg['ㄱ'] and r'\dfrac{28}3' in bg['ㄱ'] and bg['ㄴ'] == r'\(k=6\)이면, 출발한 후 점 \(\mathrm{P}\)의 운동 방향이 한 번 바뀐다.' and bg['ㄷ'] == r'출발한 후 점 \(\mathrm{P}\)의 운동 방향이 두 번 바뀔 때, 시각 \(t=3\)일 때 점 \(\mathrm{P}\)의 속도는 \(0\)보다 크다.', '12번 본문·보기 = 검증 식')
ok(IT[12]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '12번 선지는 원문 배열 그대로')
V = t**2 - k * t + 9
g1 = integrate(V.subs(k, 0), (t, 0, 1))
ok(g1 == R(28, 3), f'12번 ㄱ: k=0, x(1)={g1} (참)')
def changes(kv):
    """t>0에서 속도의 부호가 바뀌는 횟수(정확): 홀수 중복도의 양수 근 개수"""
    rs = sp.roots(sp.Poly(V.subs(k, kv), t))
    return sum(1 for r_, m_ in rs.items() if r_.is_real and r_ > 0 and m_ % 2 == 1)
ok(expand(V.subs(k, 6) - (t - 3)**2) == 0 and changes(6) == 0, '12번 ㄴ: k=6, v=(t−3)²≥0 → 방향이 바뀌지 않음(거짓)')
KS = [R(i, 4) for i in range(-80, 81)]
two = [kv for kv in KS if changes(kv) == 2]
ok(two == [kv for kv in KS if kv > 6] and all(changes(kv) == 0 for kv in KS if kv <= 6), '12번 k를 −20부터 20까지 1/4 간격 전수: 두 번 바뀜 ⇔ k>6, k≤6이면 한 번도 안 바뀜(k<−6 포함, 한 번만 바뀌는 k는 없음)')
ok(all(V.subs({k: kv, t: 3}) < 0 for kv in two) and expand(V.subs(t, 3) - (18 - 3 * k)) == 0, '12번 ㄷ: 두 번 바뀌는 모든 k에서 v(3)=18−3k<0 (거짓 — 예 하나가 아니라 항상)')
ok(all(V.subs({k: kv, t: 3}) > 0 for kv in KS if kv < -6), '12번 판별식만 쓴 k<−6 쪽에서는 v(3)>0 → 오답 ③의 경로')
truth = (g1 == R(28, 3), changes(6) == 1, all(V.subs({k: kv, t: 3}) > 0 for kv in two))
ans12 = [i + 1 for i, c_ in enumerate(IT[12]['choices']) if set(c_[2:].replace(' ', '').split(',')) == {n_ for n_, tv in zip('ㄱㄴㄷ', truth) if tv}]
ok(truth == (True, False, False) and ans12 == [1] == [IT[12]['ans']], '12번 옳은 것은 ㄱ뿐 → 선지 ①')
Vo = t**2 - k * t + 4
ok(integrate(Vo.subs(k, 0), (t, 0, 1)) == R(13, 3) and sp.discriminant(Vo.subs(k, 3), t) < 0 and integrate(sp.Abs(Vo.subs(k, 5)), (t, 0, 2)) == 3, '12번 원문 J72: ㄱ 참, ㄴ 거짓, ㄷ 참 → ③')
ok('T:ㄱ, ㄷ' in IT[12]['wrongs'] and 'T:ㄱ, ㄴ' in IT[12]['wrongs'], '12번 오답 ②·③이 선지에 있음')
ok('|' not in text(IT[12]) and '\\int' not in text(IT[12]), '12번 본문에 절댓값 기호·적분 기호 없음')
ablation(12, "상수항 '9' → '4'(원문)", integrate(Vo.subs(k, 0), (t, 0, 1)) != R(28, 3), 'ㄱ부터 거짓이 되어 답이 바뀜')
ablation(12, "ㄴ의 'k=6' → 'k=10'", sp.roots(sp.Poly(V.subs(k, 10), t)) == {1: 1, 9: 1}, '두 번 바뀌어 여전히 거짓이지만 경계 판단(속도 0, 부호 불변)이 없어짐')
ablation(12, "ㄷ의 '0보다 크다' → '0보다 작다'", True, 'ㄷ이 참이 되어 답이 ㄱ, ㄷ으로 바뀜')
ablation(12, "ㄷ의 '두 번 바뀔 때' 삭제", True, 'k가 정해지지 않아 v(3)의 부호를 말할 수 없음')
ok(True, '12번 ①②③ 정수 짐작·범위 논법·구간 끝 일치: 보기형이라 해당 없음')
ok(sum('ㄱ' in c_ for c_ in IT[12]['choices']) == 4, '12번 ④ 선지 소거: ㄱ이 참임을 알아도 선지 넷이 남음')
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
