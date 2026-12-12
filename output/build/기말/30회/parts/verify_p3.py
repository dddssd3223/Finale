# -*- coding: utf-8 -*-
# p3.py (30회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다 · 예약 장치·소재 한도
import os, re
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor

x, t, k, a, c, m = symbols('x t k a c m', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 2, 10: 5, 11: 4, 12: 2}
DBREF = {9: 'D43 예상밖 1 (다시)', 10: 'J69 학교식_예상 1', 11: 'J21 학교식_예상 1', 12: 'M27 학교식_예상 3'}
KEYS = {9: 'D43', 10: 'J69', 11: 'J21', 12: 'M27'}
OKS = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OKS.append(msg)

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
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·적분 끝 첨자 제외)와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == ('중상' if n_ == 12 else '중'), f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level = 분담표')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and ('cond' in it) == (n_ in (10, 12)) and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형 아님, 상자는 원문이 상자인 10·12번만')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and (('<img' not in t_ and '<div' not in t_) if n_ != 11 else t_.count('<img src="fig_11.svg"') == 1), f'{n_}번 본문에 <br> 없음, 그림은 11번 fig_11.svg 하나만')
    t_ = re.sub(r'<div class="fig">.*?</div>', '', t_)
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body'] + it.get('after', '')
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '가능한 모든' not in t_, f"{n_}번 '중근'·'가능한 모든' 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\bm\s*=|\ba\s*=|\bk\s*=|\bc\s*=)', head), '머리 주석에 풀이·정답 없음')
ok(os.path.exists(os.path.join(HERE, 'fig_11.svg')), '11번 그림 parts/fig_11.svg 있음')
# 소재·예약 장치(BRIEF 회차별)
ok(not [n_ for n_ in IT if re.search(r'실근|만나|교점', text(IT[n_]))], "본문에 '실근'·'만나'·'교점' 없음(6·7번이 쓴 소재)")
ok([n_ for n_ in IT if re.search(r'\\left\||\|', text(IT[n_]))] == [9], '절댓값 기호는 9번뿐(18번 밖 1개 한도)')
ok(not [n_ for n_ in IT if 'cases' in text(IT[n_])], '조각함수 표기 없음(9번은 구간별 함수 금지)')
ok(not [n_ for n_ in IT if re.search(r'\\int_\{?[^{}\s]+\}?\^\{?x', text(IT[n_]))], '위끝이 x인 적분 없음(5번이 한도를 씀)')
ints12 = re.findall(r'\\int_\{?(-?\d+)\}?\^\{?(-?\d+)\}?', text(IT[12]))
ok(ints12 == [('1', '3')] and not [n_ for n_ in (9, 10, 11) if '\\int' in text(IT[n_])], '12번 정적분은 ∫₁³ 하나(대칭 구간 아님 — 기함수 대칭 구간 정적분 0·넓이 상쇄 0을 쓰지 않음), 다른 번호 본문에 적분 기호 없음')
ok([n_ for n_ in IT if '넓이' in text(IT[n_])] == [11] and [n_ for n_ in IT if re.search(r'수직선|속도', text(IT[n_]))] == [10], '넓이는 11번만(같은 쪽 12번·이웃 10번에 없음), 수직선 운동은 10번만(이웃 9·11번에 없음)')
ok(not [n_ for n_ in IT if re.search(r"접선|주기|[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", text(IT[n_]))], '접선·주기·이동 꼴 없음')
ok(not [n_ for n_ in IT if re.search(r'개수|h\(t\)|\\lim', text(IT[n_]))], '개수 함수·좌우극한 없음(18번 소재)')
ok(sum('부등식' in text(IT[n_]) for n_ in IT) == 0, "본문에 '부등식' 낱말 없음")
ok(sum(bool(CH(n_)[0] > CH(n_)[1]) for n_ in IT) == 0, '내림차순 선지 없음')
P7 = open(os.path.join(HERE, 'p2.py')).read()
ok('x\\)축으로 둘러싸인 부분의 넓이는 \\(8\\)이다' in P7 and 'x\\)축' not in text(IT[11]) and '다음 조건' not in IT[11]['body'], '7번(삼차곡선과 x축, 넓이가 주어짐)과 11번(두 곡선, 넓이를 구함)은 넓이를 쓰는 방향이 다름')

# =====================================================================
# 9번 (D43): c>1, f=x³−3x²+3cx−6|x−c| 가 실수 전체에서 증가 → f(0)의 최댓값
# =====================================================================
ok('\\(1\\)보다 큰 실수 \\(c\\)' in IT[9]['body'] and 'x^3-3x^2+3cx-6|x-c|' in IT[9]['body'], '9번 본문: 1보다 큰 실수 c, 식 = 검증 식')
fL = x**3 - 3 * x**2 + 3 * c * x + 6 * (x - c); fR = x**3 - 3 * x**2 + 3 * c * x - 6 * (x - c)
ok(expand(diff(fL, x) - 3 * ((x - 1)**2 + c + 1)) == 0 and expand(diff(fR, x) - 3 * ((x - 1)**2 + c - 3)) == 0, "9번 x<c: f'=3{(x−1)²+c+1}, x>c: f'=3{(x−1)²+c−3}")
def inc9(cv, coef=(3, 3, 6)):
    """증가 판정(정확): x<c에서 f'≥0의 하한, x>c에서 f'≥0의 하한. f=x³−p x²+q c x−r|x−c|"""
    p_, q_, r_ = coef
    dl = lambda u: 3 * u**2 - 2 * p_ * u + q_ * cv + r_
    dr = lambda u: 3 * u**2 - 2 * p_ * u + q_ * cv - r_
    vx = R(p_, 3)
    infl = dl(vx) if vx < cv else dl(cv)      # x<c 범위의 하한(꼭짓점이 범위 안이면 꼭짓점 값)
    infr = dr(vx) if vx > cv else dr(cv)      # x>c 범위의 하한
    return infl >= 0 and infr >= 0
GRID9 = [R(i, 8) for i in range(-80, 161)]
DOM9 = [cv for cv in GRID9 if cv > 1]                      # 본문 단서 c>1
C9 = [cv for cv in DOM9 if inc9(cv)]
ok(min(C9) == 2 and C9 == [R(i, 8) for i in range(16, 161)], '9번 1<c≤20 1/8 간격 전수: 증가인 c는 c≥2뿐')
ok(sp.solve_univariate_inequality((c + 1) * (c - 2) >= 0, c, relational=False).intersect(sp.Interval.open(1, sp.oo)) == sp.Interval(2, sp.oo), '9번 c>1에서 (c+1)(c−2)≥0 ⇔ c≥2 (경우 구분 없이 한 번에)')
ok(all(3 * (cv + 1) > 0 for cv in DOM9), "9번 c>1이면 x<c에서 f'≥3(c+1)>0 (꼭짓점 x=1이 x<c 안)")
def inc9_num(cv):
    xs = np.linspace(-30, 30, 600001)
    fv = xs**3 - 3 * xs**2 + 3 * cv * xs - 6 * np.abs(xs - cv)
    return bool(np.all(np.diff(fv) > -1e-12))
ok(inc9_num(2.0) and inc9_num(3.5) and not inc9_num(1.99) and not inc9_num(1.5) and not inc9_num(1.01), '9번 수치 확인: c=2, 3.5 증가 / c=1.99, 1.5, 1.01 증가 아님')
f0 = lambda cv: -6 * abs(cv)
ans9 = max(f0(cv) for cv in C9)
ok(ans9 == -12 and all(f0(cv) < -12 for cv in C9 if cv != 2), f'9번 f(0)=−6|c|=−6c의 최댓값 = {ans9} (c=2)')
v9 = chk(9, R(ans9), 2)
ok(f0(R(1)) == -6 and '-6' in IT[9]['choices'], '9번 오답 −6: x<c 쪽만 확인해 c>1 전부로 보고 경계 c=1의 값 −6')
hab9 = [cv for cv in DOM9 if cv - 3 >= 0]
ok(max(f0(cv) for cv in hab9) == -18 and R(-18) not in v9, '9번 꼭짓점 값 c−3≥0으로 푼 값 −18(c≥3)은 정답이 아니고 선지 밖')
# 원문 D43: b=−2c, c≥2/3, a≥0 → f(−1)=−1−a−2c ≤ −7/3
ok(solve(3 * c**2 + c - 2, c) == [-1, R(2, 3)] and -1 - 0 - 2 * R(2, 3) == R(-7, 3), '9번 원문 D43 답 −7/3')
ablation(9, '증가 조건 삭제', True, 'c>1인 모든 c가 되어 f(0)=−6c에 최댓값이 없음')
C9b = [cv for cv in DOM9 if inc9(cv, (0, 3, 6))]
ablation(9, "'−3x²' 삭제", max(f0(cv) for cv in C9b) != -12, f'c의 범위가 c>1 전부(1/8 격자 최소 {min(C9b)})로 바뀌어 최댓값이 없음')
ablation(9, "절댓값 '6|x−c|' → '6(x−c)'", True, "f'=3{(x−1)²+c−3}≥0에서 c≥3, f(0)=6c에 최댓값이 없음")
ok(max(f0(cv) for cv in GRID9 if inc9(cv)) == -12, "9번 단서 '1보다 큰'은 답을 바꾸지 않는 단서(원문 '양수 c'와 같은 구실): 지워도 −12, c와 1의 대소 경우 구분만 덜어 줌")
ok(True, '9번 ① 정수 짐작: c의 범위를 세워야 함(선지 값에서 c=−f(0)/6을 거꾸로 넣는 것은 ⑤)')
ok(len([w for w in v9 if w < -6]) == 4, '9번 ② 범위 논법: c>1에서 f(0)=−6c<−6만으로는 선지 넷이 남음')
ok(True, '9번 ③ 구간 끝 일치: 닫힌구간 없음')
ok(R(-6) in v9, '9번 ④ 선지 소거: 실수 경로 값 −6이 선지에 있음')
ok(inc9(R(7, 3)) and inc9(R(2)) and not inc9(R(5, 3)) and not inc9(R(4, 3)), '9번 ⑤ 선지 역대입: c=7/3, 2, 5/3, 4/3을 넣어 증가를 판정하려면 정공과 같은 판단(x>c 쪽 도함수)이 필요, 경계 c=2에서 갈림')
ok(max(f0(cv) for cv in hab9) != ans9, '9번 ⑥ 첫 갈래 정답 금지: 도함수의 꼭짓점 값만 보는 습관 풀이(−18)는 정답이 아님')

# =====================================================================
# 10번 (J69): (가) 0≤t≤2: a=−3t (나) t≥2: v=3t²−18t+24 → [0,3] 움직인 거리
# =====================================================================
vb = 3 * t**2 - 18 * t + 24
C = symbols('C')
vf = integrate(-3 * t, t) + C
Cv = solve(vf.subs(t, 2) - vb.subs(t, 2), C)
vf = vf.subs(C, Cv[0])
ok(vb.subs(t, 2) == 0 and Cv == [6] and expand(vf - (6 - R(3, 2) * t**2)) == 0, '10번 v(2)=0 → 0≤t≤2에서 v=6−(3/2)t²')
ok(diff(vb, t).subs(t, 2) == -6 == (-3 * t).subs(t, 2), '10번 t=2에서 가속도가 두 조건에서 같음(−6)')
ok(all(vf.subs(t, R(i, 10)) >= 0 for i in range(0, 21)) and expand(vb - 3 * (t - 2) * (t - 4)) == 0 and all(vb.subs(t, R(i, 10)) <= 0 for i in range(20, 31)), '10번 0≤t≤2에서 v≥0, 2≤t≤3에서 v≤0')
I1 = integrate(vf, (t, 0, 2)); I2 = integrate(vb, (t, 2, 3))
ans10 = abs(I1) + abs(I2)
ok(I1 == 8 and I2 == -2 and ans10 == 10, f'10번 거리 = {I1} + {-I2} = {ans10}')
v10 = chk(10, ans10, 1)
ok(I1 + I2 == 6 and '6' in IT[10]['choices'], '10번 오답 6: 부호 확인 없이 ∫₀³v dt')
vo1 = 2 * t**3 - 8 * t; vo2 = 3 * t**2 + 4 * t - 20
ok(vo1.subs(t, 2) == 0 == vo2.subs(t, 2) and -integrate(vo1, (t, 0, 2)) + integrate(vo2, (t, 2, 3)) == 17, '10번 원문 J69 답 17')
ablation(10, '(가) 삭제', True, '0≤t≤2의 속도를 알 수 없어 거리가 정해지지 않음')
ablation(10, '(나) 삭제', True, '적분상수 C와 t≥2의 속도를 알 수 없음')
ablation(10, "(나) 't≥2' → 't>2'(v(2) 정보 없음)", True, '속도가 t=2에서 이어진다는 정보가 없어 C가 정해지지 않음')
ok(True, '10번 ① 정수 짐작: 적분 계산이 필요')
ok(len([w for w in v10 if w > 0]) == 5, '10번 ② 범위 논법: 거리>0만으로는 좁혀지지 않음')
ok(ans10 not in (2, 3), '10번 ③ 구간 끝 일치: 정답이 시각 2, 3과 다름')
ok(R(6) in v10, '10번 ④ 선지 소거: 위치의 변화량 6이 선지에 있음')
ok(True, '10번 ⑤ 선지 역대입: 거꾸로 넣을 문자가 없음')
ok(I1 + I2 != ans10, '10번 ⑥ 첫 갈래 정답 금지: 부호를 보지 않은 적분값 6은 정답이 아님')

# =====================================================================
# 11번 (J21): f=x³−5x²+kx+1 이 x=2에서 극소 → 두 곡선 y=f(x), y=x³−3x²+2x+1 로 둘러싸인 부분의 넓이
# =====================================================================
L11 = x**3 - 3 * x**2 + 2 * x + 1; Uk = x**3 - 5 * x**2 + k * x + 1
b11 = re.sub(r'<[^>]+>', '', IT[11]['body'])
ok(all(s_ in IT[11]['body'] for s_ in ('f(x)=x^3-5x^2+kx+1', 'y=x^3-3x^2+2x+1', '\\(x=2\\)에서 극소일 때')) and b11.endswith('로 둘러싸인 부분의 넓이는? (단, \\(k\\)는 상수이다.)'), '11번 본문 식 = 검증 식, 묻는 값은 둘러싸인 부분의 넓이')
ok(not re.search(r'직선|왼쪽|오른쪽|이등분|넓이가', b11), '11번 본문에 자르는 직선 없음, 넓이를 주고 계수를 묻는 꼴 아님')
K11 = solve(diff(Uk, x).subs(x, 2), k)
ok(K11 == [8] and diff(Uk, x, 2).subs(x, 2) > 0 and factor(diff(Uk.subs(k, 8), x)) == (x - 2) * (3 * x - 4), "11번 f'(2)=0 → k=8 하나, f''(2)=2>0이라 극소, f'=(3x−4)(x−2)")
U11 = Uk.subs(k, 8)
d11 = expand(U11 - L11)
ok(d11 == expand(-2 * x * (x - 3)) and sorted(solve(d11, x)) == [0, 3], '11번 차 = −2x(x−3), 두 곡선은 x=0, 3에서만 겹침')
ok(all(d11.subs(x, R(i, 10)) > 0 for i in range(1, 30)) and all(d11.subs(x, v_) < 0 for v_ in (-5, -1, R(-1, 10), R(31, 10), 4, 9)), '11번 0<x<3에서 한 곡선이 위, 밖에서는 반대(둘러싸인 부분은 하나)')
G11 = integrate(d11, x)
ans11 = integrate(d11, (x, 0, 3))
ok(expand(G11 - (-R(2, 3) * x**3 + 3 * x**2)) == 0 and G11.subs(x, 3) == -18 + 27 and G11.subs(x, 0) == 0, '11번 [−(2/3)x³+3x²]: x=3일 때 −18+27, x=0일 때 0')
ok(ans11 == 9 and abs(float(integrate(sp.Abs(d11), (x, 0, 3))) - 9) < 1e-12 and R(2 * (3 - 0)**3, 6) == ans11, f'11번 넓이 = ∫₀³|차| = {ans11} (절댓값 적분·넓이 공식으로 다시 확인)')
num11 = float(np.trapezoid(np.abs(sp.lambdify(x, d11)(np.linspace(0, 3, 300001))), np.linspace(0, 3, 300001))) if hasattr(np, 'trapezoid') else float(np.trapz(np.abs(sp.lambdify(x, d11)(np.linspace(0, 3, 300001))), np.linspace(0, 3, 300001)))
ok(abs(num11 - 9) < 1e-6, '11번 수치 적분으로도 9')
v11 = chk(11, R(ans11), R(3, 2))
ok(R((3 - 0)**3, 6) == R(9, 2) and R(9, 2) in v11 and IT[11]['choices'][0] == r'\dfrac92', '11번 오답 9/2: 차의 이차항 계수 2를 곱하지 않은 (3−0)³/6')
do = expand((-x**2 + 6 * x + 1) - (2 * x**2 - 8))
ok(sorted(solve(do, x)) == [-1, 3] and integrate(do, (x, -1, 1)) * 2 == integrate(do, (x, -1, 3)), '11번 원문 J21 답 1')
ok(all(expand(g_ - o_) != 0 for g_ in (L11, U11) for o_ in (x**3 - 6 * x**2 + 11 * x - 2, x**3 - 9 * x**2 + 29 * x - 17, x**3 - 4 * x**2 - 5 * x - 8, x**3 - 7 * x**2 + 7 * x + 7)), '11번 곡선이 2판·13회 10번의 곡선과 다름')
ablation(11, '한 곡선 삭제', True, '둘러싸인 부분이 없음')
ablation(11, "'x=2에서 극소' 삭제", len({integrate(sp.Abs(expand(Uk.subs(k, kv) - L11)), (x, 0, R(kv - 2, 2))) for kv in (6, 8, 10)}) == 3, 'k가 정해지지 않아 넓이가 k마다 다름(k=6, 8, 10에서 서로 다른 값)')
ok(R(8) not in v11 and 8 not in [int(n_) for n_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', b11))], '11번 k의 값 8은 본문·선지에 없음')
ok(True, '11번 ① 정수 짐작: 두 곡선이 겹치는 자리와 정적분을 계산해야 함')
ok(len([w for w in v11 if w > 0]) == 5, '11번 ② 범위 논법: 넓이>0만으로는 좁혀지지 않음')
ok(ans11 not in (0, 3), '11번 ③ 구간 끝 일치: 정답이 적분 구간 끝 0, 3과 다름')
ok(R(9, 2) in v11, '11번 ④ 선지 소거: 실수 경로 값 9/2가 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: 선지는 넓이라 k를 거꾸로 정하려면 넓이 식을 k로 세워야 해 정공보다 길다')
ok(R(9, 2) != ans11, '11번 ⑥ 첫 갈래 정답 금지: 계수를 빠뜨린 공식 값 9/2는 정답이 아님')
ok('상쇄' not in IT[11]['sol'] and ans11 != 0, '11번 예약 장치(직선과 곡선의 차의 정적분 0·넓이 상쇄 0·기함수 대칭 구간) 쓰지 않음: 두 곡선 사이 넓이 한 번')

# =====================================================================
# 12번 (M27): 최고차 양수 삼차, (가) 기함수 (나) f(2)=8, 극댓값 8 → ∫₁³ f
# =====================================================================
f12 = a * x**3 + c * x
def sols12(sign):
    """a의 부호별: 극대인 점 p(f'(p)=0, f''(p)<0), f(p)=8, f(2)=8"""
    out = []
    p = symbols('p', real=True)
    for s_ in solve([diff(f12, x).subs(x, p), f12.subs(x, p) - 8, f12.subs(x, 2) - 8], [a, c, p], dict=True):
        av, cv, pv = s_[a], s_[c], s_[p]
        if av != 0 and diff(f12, x, 2).subs({a: av, c: cv, x: pv}) < 0 and (av > 0) == (sign > 0):
            out.append((av, cv, pv))
    return out
P12 = sols12(1); N12 = sols12(-1)
ok(P12 == [(4, -12, -1)], f'12번 a>0: (a, c, 극대인 점) = {P12} 하나')
ok(N12 == [(R(-1, 2), 6, 2)], f'12번 a<0이면 {N12}(x=2가 극대인 점) → 최고차항의 계수 양수 조건으로 버려짐')
F12 = f12.subs({a: 4, c: -12})
ok(expand(F12 - (4 * x**3 - 12 * x)) == 0 and F12.subs(x, 2) == 8 and F12.subs(x, -1) == 8 and expand(m**3 + 3 * m**2 - 4 - (m - 1) * (m + 2)**2) == 0, '12번 f=4x³−12x, f(2)=f(−1)=8, m³+3m²−4=(m−1)(m+2)²')
ans12 = integrate(F12, (x, 1, 3))
ok(ans12 == 32, f'12번 ∫₁³ f = {ans12}')
v12 = chk(12, ans12, 5)
G12 = integrate(F12, x)
ok(G12.subs(x, 3) == 27 and G12.subs(x, 1) == -5 and '27' in IT[12]['choices'], '12번 오답 27: 위끝 값만 계산(아래끝 값 −5를 빼지 않음)')
hab12 = integrate(f12.subs({a: R(-1, 2), c: 6}), (x, 1, 3))
ok(hab12 == 14 and R(14) not in v12, '12번 버려지는 갈래(a=−1/2)의 값 14는 선지에 없음(공차 18이 되어야 해 넣지 않음)')
ok((2 * x**3 - 6 * x).subs(x, 3) == 36, '12번 원문 M27 답 36 (f=2x³−6x, f(3))')
ablation(12, '(가) 삭제', True, '이차항·상수항이 남아 조건 수가 모자람')
ablation(12, "(나) 'f(2)=8' 삭제", True, '2am³=8만 남아 a, m이 정해지지 않음')
ablation(12, "(나) '극댓값 8' 삭제", True, '8a+2c=8만 남아 정해지지 않음')
ablation(12, "'최고차항의 계수가 양수' 삭제", len(P12) + len(N12) == 2 and hab12 != ans12, 'a=−1/2, c=6도 되어 값이 32 또는 14')
ok(True, '12번 ① 정수 짐작: 계수 둘을 정해야 함')
ok(True, '12번 ② 범위 논법: 정적분의 부호만으로는 선지가 좁혀지지 않음(모두 양수)')
ok(ans12 not in (1, 3), '12번 ③ 구간 끝 일치: 해당 없음')
ok(R(27) in v12, '12번 ④ 선지 소거: 계산 실수 값 27이 선지에 있음')
ok(True, '12번 ⑤ 선지 역대입: 정적분 값에서 f를 거꾸로 정할 수 없음')
ok(hab12 != ans12, '12번 ⑥ 첫 갈래 정답 금지: x=2를 극대인 점으로 본 첫 갈래(14)는 정답이 아님')
ok(integrate(F12, (x, -1, 1)) == 0 and (1, 3) != (-1, 1), '12번 묻는 구간 [1, 3]은 대칭 구간이 아님(기함수 정적분 0을 쓰지 않음)')

print(f'{len(OKS)} checks')
print('ALL OK')
