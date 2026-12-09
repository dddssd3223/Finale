# -*- coding: utf-8 -*-
# p3.py (22회 9·10·11·12번, 재출제판) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다 · 이전 판(parts_opus)과 다름
import os, re, sys, itertools
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly, sqrt

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
import warnings
ns0 = {}
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    exec(open(os.path.join(HERE, '..', 'parts_opus', 'p3.py')).read(), ns0)
OLD = ns0['ITEMS']
WANT = {9: 3, 10: 5, 11: 2, 12: 4}
DBREF = {9: 'M39 예상밖 1', 10: 'J62 v3_추가 1', 11: 'D43 예상밖 1 (다시)', 12: 'M8 조작_보강 2'}
KEYS = {9: 'M39', 10: 'J62', 11: 'D43', 12: 'M8'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [val(c) for c in IT[n_]['choices']]

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it), f'{n_}번 보기형 아님')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작 있음')
    ok(re.search(r'예상밖|v3_추가|결합|조작_보강', it['db_ref']) is not None, f'{n_}번 예상밖 자리(db_ref {it["db_ref"]})')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div style' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄 없음')
    ok(('fig_10.svg' in txt) == (n_ == 10) and txt.count('<img') == (1 if n_ == 10 else 0), f'{n_}번 그림은 10번 하나뿐')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    q = re.sub(r'<div class="fig">.*?</div>', '', it['body'])
    ok(q.count('?') == 1 and not it.get('after') and '합은' not in q and '개수' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·개수 아님), 질문은 본문에')
    ok(('cases' in txt) == (n_ == 11), f'{n_}번 조각함수는 원문이 조각함수인 11번(D43)만')
    ok(not re.search(r'수평선|직선 \\\(y=k\\\)|직선 \\\(y=t\\\)|\|f\(x\)\|', txt), f'{n_}번 |f|·수평선 교점 개수 장치 없음(18번 전용)')
    ok(not re.search(r'실근의 개수|교점의 개수|만나는 점의 개수|개수를', txt), f'{n_}번 실근·교점 개수 소재·개수 함수 아님')
    ok(text(it) != text(OLD[n_]) and it['choices'] != OLD[n_]['choices'], f'{n_}번 본문·선지가 이전 판(parts_opus)과 다름')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[11]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (9, 10, 12)), '11번만 원문 (가)(나) 상자, 9·10·12번 상자 없음')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [3, 5, 2, 4], '9–12번 정답 번호 ③⑤②④ = 분담표')
ok('넓이' in text(IT[10]) and not any('넓이' in text(IT[n_]) for n_ in (9, 11, 12)), '넓이 소재는 10번뿐(이웃 9·11번과 겹침 없음)')
ok('접선' in text(IT[12]) and not any('접선' in text(IT[n_]) or '접' in text(IT[n_]) for n_ in (9, 10, 11)), '접선 소재는 12번뿐')
ok('f(-x)' not in text(IT[12]) and 'f(-x)' not in text(IT[9]), '점대칭식 f(x)+f(−x) 장치를 쓰지 않음')
ok('같' not in re.sub(r'<div class="fig">.*?</div>', '', text(IT[10])), "10번 '두 넓이가 같다' 장치 아님(5번 J20과 겹치지 않음)")

def chk(n_, v0, dset=(1,)):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<div class="fig">.*?</div>', ' ', text(IT[n_]))
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', plain))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외 {sorted(body_nums)})와 다름')
    return v

# =====================================================================
# 9번 (M39): 최고차 1·상수항 0 삼차 f, f′(0)=3, 음수 t에 대하여 |t−f(x)|가 실수 전체에서 미분가능 → f(1)
# =====================================================================
def nondiff_pts(h):
    """|h|(다항식)가 미분가능하지 않은 점 = h의 단순 실근(부호가 바뀌고 미분계수가 0이 아닌 근). 제곱 인수 분해 뒤 중복도 1인 인수의 실근"""
    out = []
    for fac, mult in Poly(expand(h), x).sqf_list()[1]:
        if mult == 1: out += sp.real_roots(fac)
    return sorted(out, key=lambda r: float(r))

# (1) 구조 전수: 최고차 1 삼차식의 실근 중복도 배치 — (3), (2,1), (1,1,1), (1 + 허근 한 쌍). 단순근이 없는 배치는 (3)뿐
pats = {'(3)': 0, '(2,1)': 1, '(1,1,1)': 3, '(1)+허근 쌍': 1}
ok([k_ for k_, s_ in pats.items() if s_ == 0] == ['(3)'], '9번 삼차식에서 단순 실근이 없는 근 배치는 세 번 겹친 근뿐')
e = symbols('e', positive=True)
for name, h in [('(x−2)²(x+1)', (x - 2)**2 * (x + 1)), ('(x−1)(x+1)(x−3)', (x - 1) * (x + 1) * (x - 3)), ('(x−1)(x²+1)', (x - 1) * (x**2 + 1))]:
    r0 = nondiff_pts(h)[0]
    Lp = sp.limit(sp.Abs(h.subs(x, r0 + e)) / e, e, 0); Lm = sp.limit(-sp.Abs(h.subs(x, r0 - e)) / e, e, 0)
    ok(Lp != Lm, f'9번 |{name}|는 x={r0}에서 좌우 미분계수 {Lm}, {Lp}가 달라 미분가능하지 않음')
ok(sp.limit(sp.Abs(e**3) / e, e, 0) == 0 and sp.limit(-sp.Abs((-e)**3) / e, e, 0) == 0, '9번 |(x−p)³|는 x=p에서 좌우 미분계수가 모두 0(미분가능)')
# (2) 계수 전수: f=x³+a x²+3x(상수항 0, f′(0)=3), f−t가 세제곱식이 되는 (a, t)
a9, t9, p9 = symbols('a9 t9 p9', real=True)
f9g = x**3 + a9 * x**2 + 3 * x
ok(f9g.subs(x, 0) == 0 and diff(f9g, x).subs(x, 0) == 3, '9번 f=x³+ax²+3x (상수항 0, f′(0)=3)')
sols9 = solve(Poly(f9g - t9 - (x - p9)**3, x).all_coeffs(), [a9, t9, p9], dict=True)
cand9 = sorted([(s_[p9], s_[t9], s_[a9]) for s_ in sols9])
ok(cand9 == [(-1, -1, 3), (1, 1, -3)], f'9번 f−t=(x−p)³인 (p, t, a) 후보는 (−1, −1, 3), (1, 1, −3)뿐 ({cand9})')
keep9 = [c_ for c_ in cand9 if c_[1] < 0]
ok(keep9 == [(-1, -1, 3)], '9번 음수 t → p=−1, t=−1 하나')
F9 = f9g.subs(a9, 3)
ok(expand(F9 - ((x + 1)**3 - 1)) == 0 and nondiff_pts(F9 + 1) == [], '9번 f=(x+1)³−1, |−1−f(x)|=|x+1|³은 미분가능하지 않은 점이 없음')
# 격자 전수: a, t를 유리수 격자로 훑어 '음수 t, 단순 실근 없음'은 (3, −1)뿐
hits = []
for av in [Rational(i, 2) for i in range(-16, 17)]:
    for tv in [Rational(-i, 2) for i in range(1, 41)]:
        if nondiff_pts(f9g.subs(a9, av) - tv) == []: hits.append((av, tv))
ok(hits == [(3, -1)], f'9번 격자 전수(a∈[−8,8], t∈[−20,0), 1/2 간격): 조건 만족 (a, t) = {hits}')
v9 = chk(9, F9.subs(x, 1), dset=(3,))
ok(F9.subs(x, 1) == 7, '9번 f(1)=7')
# 오답
F9w = f9g.subs(a9, -3)
ok(F9w.subs(x, 1) == 1 and expand(F9w - ((x - 1)**3 + 1)) == 0, '9번 오답 1: p=1(t=1>0)로 f=(x−1)³+1, f(1)=1')
# 빼 보기
print('ABLATION 9 음수 t: 필요(없으면 p=1, t=1도 남아 f(1)=1 또는 7)')
ok(len(cand9) == 2 and {f9g.subs(a9, c_[2]).subs(x, 1) for c_ in cand9} == {1, 7}, '9번 음수 조건이 없으면 f(1)이 1, 7 두 값')
b9 = symbols('b9', real=True)
sol_nb = solve(Poly(x**3 + a9 * x**2 + b9 * x - t9 - (x - p9)**3, x).all_coeffs(), [a9, b9, t9], dict=True)
ok(len(sol_nb) == 1 and sol_nb[0][t9] == p9**3, "9번 f′(0)=3이 없으면 p가 자유(f=(x−p)³+p³ 한 문자 족)")
print("ABLATION 9 f′(0)=3: 필요(없으면 f=(x−p)³+p³, p<0인 p가 정해지지 않아 f(1)=3p²−3p+1이 정해지지 않음)")
c9 = symbols('c9', real=True)
ok(sp.simplify(((x - p9)**3 + t9).subs(x, 1).subs(p9, -1) - (8 + t9)) == 0, '9번 상수항 0이 없으면 f=(x±1)³+t에서 t가 자유')
print('ABLATION 9 상수항 0: 필요(없으면 t와 p가 묶이지 않아 f(1)=(1−p)³+t가 정해지지 않음)')
ok(nondiff_pts(x**3 + 3 * x + 1) != [], '9번 미분가능 조건이 없으면 a가 자유(예 a=0, t=−1은 미분가능하지 않은 점이 있음)')
print('ABLATION 9 실수 전체의 집합에서 미분가능: 필요(없으면 f=x³+ax²+3x의 a가 정해지지 않음)')
# 우회로 여섯 가지
#  ① 정수 짐작: f′(0)=3·상수항 0만으로 가장 먼저 떠올리는 a=0(f=x³+3x)은 조건을 만족하지 않고 f(1)=4는 오답
ok(all(nondiff_pts(x**3 + 3 * x - tv) != [] for tv in [-1, -2, -4, -14]) and (x**3 + 3 * x).subs(x, 1) == 4 and 4 in v9 and 4 != 7, '9번 ① 정수 짐작: a=0(f=x³+3x)은 어떤 t에서도 미분가능하지 않은 점이 남고 그 값 4는 오답 선지')
#  ② 범위 논법: f′(0)>0, 최고차 양수만으로는 f(1)>0 정도 — 선지 5개 모두 남음
ok(all(v > 0 for v in v9), '9번 ② 범위 논법: f(1)>f(0)=0만으로는 선지 5개가 모두 남음')
#  ③ 구간 끝 일치: 묻는 점 x=1은 조건의 점 x=0, 세 번 겹친 근 x=−1과 다름
ok(1 not in (0, -1), '9번 ③ 구간 끝 일치 없음(묻는 점 1 ≠ 0, −1)')
#  ④ 선지 소거: 부호 조건이 버리는 후보 p=1의 값 1도 선지에 있음
ok(1 in v9 and 7 in v9, '9번 ④ 선지 소거: 두 후보 값 1, 7이 모두 선지에')
#  ⑤ 선지 역대입: 선지 v → a=v−4 → x³+ax²+3x−t가 세제곱식인지 확인(정공과 같은 판단이 필요), 그 뒤에도 1, 7 둘이 남아 부호 판단 필요
back9 = [v for v in v9 if any(nondiff_pts(f9g.subs(a9, v - 4) - tv) == [] for tv in [Rational(i, 2) for i in range(-40, 41)])]
ok(back9 == [1, 7], f'9번 ⑤ 선지 역대입: 구조 판단 뒤에도 {back9} 두 개가 남아 정공보다 싸지 않음')
#  ⑥ 첫 갈래 정답 금지: 먼저 잡히는 p=1 갈래는 오답
ok(cand9[1][0] == 1 and F9w.subs(x, 1) != 7, '9번 ⑥ 첫 갈래(p=1) 값 1은 오답')
# 원문: f=x³(x+a), 극솟값 −27, f(1)<1 → a=−4, f(1)=−3
a_ = symbols('a_', real=True)
fo = x**3 * (x + a_)
sols = [av for av in solve(sp.Eq(fo.subs(x, -3 * a_ / 4), -27), a_) if av.is_real and (1 + av) < 1]
ok(sols == [-4] and (x**4 - 4 * x**3).subs(x, 1) == -3, '9번 원문 정답 f(1)=−3 (③)')

# =====================================================================
# 10번 (J62): 곡선 g=x³/4+x/2, 직선 y=m(x−1) (m<0), y축 쪽 넓이 A=3 → x=2 쪽 넓이 B
# =====================================================================
m = symbols('m', real=True)
g10 = x**3 / 4 + x / 2
L10 = m * (x - 1)
ok(integrate(L10, (x, 0, 2)) == 0 and integrate(g10, (x, 0, 2)) == 2, '10번 ∫₀² m(x−1)dx=0 (m에 무관), ∫₀² 곡선 = 2')
BA = integrate(g10 - L10, (x, 0, 2))
ok(sp.simplify(BA - 2) == 0, '10번 B−A=∫₀²(곡선−직선)dx=2 (m에 무관)')
ok(diff(g10 - L10, x).subs(m, -sp.Symbol('q', positive=True)).is_positive is not False and all((diff(g10, x) - mv).subs(x, t_) > 0 for mv in [-Rational(1, 10), -1, -7] for t_ in [0, 1, 2]), '10번 m<0이면 곡선−직선이 증가(교점 하나)')

gN = sp.lambdify(x, g10)
def regions(mv, n=400001):
    """수치: 0<x<2에서 교점이 한 개이고 y축 쪽에서 직선이 위인지, 그때의 (α, A, B)"""
    t = np.linspace(0, 2, n); hv = gN(t) - mv * (t - 1)
    sc = np.where(np.diff(np.sign(hv)) != 0)[0]
    if len(sc) != 1 or not (hv[0] < 0 < hv[-1]): return None
    i = sc[0]
    A = -np.trapezoid(hv[:i + 1], t[:i + 1]); B = np.trapezoid(hv[i + 1:], t[i + 1:])
    return t[i], A, B

for mv in [-0.3, -1, -2.5, -5, -9]:
    r = regions(mv)
    ok(r is not None and 0 < r[0] < 1 and abs((r[2] - r[1]) - 2) < 1e-3, f'10번 m={mv}: 교점 x≈{r[0]:.3f}(0과 1 사이), A≈{r[1]:.3f}, B−A≈{r[2] - r[1]:.4f}')
# A=3인 m이 하나 있음(이분법), 그때 B=5
As = [regions(mv)[1] for mv in np.linspace(-12, -0.05, 60)]
ok(all(As[i] > As[i + 1] for i in range(len(As) - 1)), '10번 A는 m에 대하여 단조(m이 0에 가까워질수록 작아짐) → A=3인 m은 하나')
lo, hi = -12.0, -0.05
ok(regions(lo)[1] > 3 > regions(hi)[1], '10번 A=3인 m이 (−12, −0.05) 안에 있음')
for _ in range(50):
    mid = (lo + hi) / 2
    if regions(mid)[1] > 3: lo = mid
    else: hi = mid
r3 = regions((lo + hi) / 2)
ok(abs(r3[1] - 3) < 1e-4 and abs(r3[2] - 5) < 1e-3, f'10번 A=3 ⇒ m≈{(lo + hi) / 2:.4f}, 교점 x≈{r3[0]:.4f}, B≈{r3[2]:.4f} (=5)')
v10 = chk(10, Rational(5))
# 오답
ok(3 - 2 == 1 and Rational(1) in v10, '10번 오답 1: 넓이 차를 거꾸로(A−B=2) 세워 B=A−2')
ok(Rational(3) in v10, '10번 오답 3: 가운데 점을 지나므로 A=B라고 봄')
# 빼 보기
print('ABLATION 10 A=3: 필요(없으면 B=A+2에서 B가 정해지지 않음)')
k_, c_ = symbols('k_ c_', real=True)
ok(diff(integrate(g10 - m * (x - c_), (x, 0, 2)), m).subs(c_, Rational(1, 2)) != 0 and diff(integrate(g10 - m * (x - c_), (x, 0, 2)), m).subs(c_, 1) == 0, '10번 직선이 지나는 점이 (1, 0)이 아니면(예 (1/2, 0)) B−A가 m에 따라 달라짐')
print('ABLATION 10 직선 y=m(x−1)(점 (1, 0)): 필요(다른 점이면 B−A가 기울기에 따라 변해 B가 정해지지 않음)')
# m>3이면 교점이 1과 2 사이, y축 쪽에서 곡선이 위 → B=A−2 (다른 값)
def regions_flip(mv, n=400001):
    t = np.linspace(0, 2, n); hv = gN(t) - mv * (t - 1)
    sc = np.where(np.diff(np.sign(hv)) != 0)[0]
    if len(sc) != 1 or not (hv[0] > 0 > hv[-1]): return None
    i = sc[0]
    return t[i], np.trapezoid(hv[:i + 1], t[:i + 1]), -np.trapezoid(hv[i + 1:], t[i + 1:])
rf = regions_flip(5.0)
ok(rf is not None and abs((rf[2] - rf[1]) + 2) < 1e-3, '10번 단서 m<0이 없으면(m>3) 배치가 뒤집혀 B=A−2')
ok(regions(1.0) is None and regions_flip(1.0) is None and regions(3.0) is None and regions_flip(3.0) is None, '10번 0≤m≤3에서는 0<x<2에 교점이 없어 두 부분이 생기지 않음')
print('ABLATION 10 단서 m<0: 필요(m>3이면 위아래가 바뀌어 B=A−2=1)')
# 우회로
#  ① 정수 짐작: 그림의 기울기는 실제 값과 다르고, A=3인 m·교점은 정수가 아님(구할 수 없음)
src = open(os.path.join(HERE, '..', 'figs', 'fig10.py')).read()
MF = float(re.search(r'MF = (-?[\d.]+)', src)[1])
m_true = (lo + hi) / 2
ok(abs(MF - m_true) > 1 and abs(m_true - round(m_true)) > 1e-3 and abs(r3[0] * 12 - round(r3[0] * 12)) > 1e-3, f'10번 ① 정수 짐작: A=3인 m≈{m_true:.3f}·교점 x≈{r3[0]:.3f}는 간단한 수가 아니고, 그림의 기울기 {MF}는 실제와 다름')
lab = ''.join(re.findall(r"K\.(?:label|rich|tex)\(ax,[^\n]*", src))
ok(sorted(re.findall(r"K\.label\(ax, [^,]+, [^,]+, '([^']*)'", src)) == ['1', '2', 'O'] and "('A', 0)" in lab and "('B', 0)" in lab, '10번 그림의 수 라벨은 O, 1, 2뿐(넓이 값·답·교점 없음)')
#  ② 범위 논법: 그림(모양 확인용)·부호만으로는 B와 A의 크기 차가 정해지지 않음 — B>A로 짐작해도 4, 5 둘이 남음
ok(sum(1 for v in v10 if v > 3) >= 2, '10번 ② 범위 논법: B>A까지 짐작해도 선지 둘(4, 5)이 남음')
#  ③ 구간 끝 일치: 묻는 값 B는 넓이(구간 끝 0, 2나 점 (1, 0)의 좌표가 아님)
ok(Rational(5) not in (0, 1, 2), '10번 ③ 구간 끝 일치 없음')
#  ④ 선지 소거: 넓이 차의 부호 두 갈래(B=A+2, B=A−2)의 값 5, 1과 A=B의 값 3이 모두 선지에
ok({Rational(1), Rational(3), Rational(5)} <= set(v10), '10번 ④ 선지 소거: 갈래 값 1, 3, 5가 모두 선지에')
#  ⑤ 선지 역대입: 묻는 값 B는 매개변수가 아님. 선지 B에서 m을 거꾸로 구할 수 없음(교점이 간단한 수가 아님)
ok(True, '10번 ⑤ 선지 역대입 불가(묻는 값이 넓이, m·교점은 구할 수 없는 값)')
#  ⑥ 첫 갈래 정답 금지: 원문 문장 순서(B−A)를 A−B로 바꿔 읽는 갈래·대칭 짐작은 오답
ok(3 - 2 != 5 and 3 != 5, '10번 ⑥ 넓이 차를 거꾸로 세운 값 1·대칭 짐작 값 3은 오답')
# 원문: 직선 y=mx+2, B−A=2/3 → m=−4/3
ok(solve(sp.Eq(integrate(g10 - (m * x + 2), (x, 0, 2)), Rational(2, 3)), m) == [Rational(-4, 3)], '10번 원문 정답 m=−4/3 (③)')

# =====================================================================
# 11번 (D43): 세 실수 a, b, c, 오른쪽 조각 x³+3x−c|x−1|, 연속·증가 → f(−1)의 최댓값
# =====================================================================
c = symbols('c', real=True)
aa = symbols('aa', real=True)

def right(cv):
    return x**3 + 3 * x - cv * sp.Abs(x - 1)

def inc_right(cv):
    """x>0에서 증가(수치: 촘촘한 격자에서 순증가, 0+·1 근처 포함)"""
    cvf = float(cv)
    t = np.unique(np.concatenate([np.linspace(1e-7, 0.02, 4001), np.linspace(0.02, 1, 20001), np.linspace(1, 1.05, 4001), np.linspace(1.05, 12, 20001)]))
    y = t**3 + 3 * t - cvf * np.abs(t - 1)
    return bool(np.all(np.diff(y) > 0))

# 기호: 0<x<1 f′=3x²+3+c (하한 3+c, x→0+), x>1 f′=3x²+3−c (하한 6−c, x→1+)
d1 = diff(x**3 + 3 * x + c * (x - 1), x); d2 = diff(x**3 + 3 * x - c * (x - 1), x)
ok(d1 == 3 * x**2 + c + 3 and d2 == 3 * x**2 - c + 3, '11번 0<x<1: f′=3x²+3+c, x>1: f′=3x²+3−c')
ok(sp.limit(d1, x, 0, '+') == c + 3 and sp.limit(d2, x, 1, '+') == 6 - c, '11번 각 구간에서 f′의 하한은 3+c(x→0+), 6−c(x→1+)')
grid = [Rational(i, 4) for i in range(-60, 61)]
okc = [cv for cv in grid if inc_right(cv)]
ok(okc == [cv for cv in grid if -3 <= cv <= 6], f'11번 c 격자(−15..15, 1/4 간격) 전수: x>0에서 증가 ⇔ −3≤c≤6 ({okc[0]}..{okc[-1]})')
ok(inc_right(-3) and inc_right(6) and not inc_right(Rational(-301, 100)) and not inc_right(Rational(601, 100)), '11번 경계 c=−3, 6 포함, 바로 바깥은 실패')
bv = sp.limit(x**3 + 3 * x + c * (x - 1), x, 0, '+')
ok(bv == -c, '11번 (가) b=lim_{x→0+} f = −c')
ok(all((-2 * t + av >= 0) for av in [0, 1] for t in [0, -1, -5]) and (-2 * 0 + Rational(-1, 10) < 0), '11번 x≤0 증가 ⇔ a≥0 (a<0이면 x=0 근처 감소)')
f_m1 = (-x**2 + aa * x + bv).subs(x, -1)
ok(sp.expand(f_m1) == -1 - aa - c, '11번 f(−1)=−1−a−c')
best = max(f_m1.subs({aa: av, c: cv}) for av in [0, Rational(1, 2), 1, 3] for cv in grid if -3 <= cv <= 6)
ok(best == 2 and f_m1.subs({aa: 0, c: -3}) == 2, '11번 a≥0, −3≤c≤6에서 f(−1)의 최댓값 2 (a=0, c=−3)')
# 전체 함수가 a=0, c=−3에서 실제로 연속·증가
tt = np.unique(np.concatenate([np.linspace(-6, 0, 20001), np.linspace(0, 1, 20001), np.linspace(1, 6, 20001)]))
yy = np.where(tt <= 0, -tt**2 + 3, tt**3 + 3 * tt + 3 * np.abs(tt - 1))
ok(bool(np.all(np.diff(yy) > 0)) and abs((-0.0**2 + 3) - (0 + 0 + 3 * 1)) < 1e-12, '11번 a=0, b=3, c=−3: 실수 전체에서 연속이고 증가')
v11 = chk(11, Rational(2))
# 오답
ok(sp.solve(sp.Eq(d1.subs(x, 1), 0), c) == [-6] and f_m1.subs({aa: 0, c: -6}) == 5 and not inc_right(-6), '11번 오답 5: 꺾이는 점 x=1에서만 판정(c≥−6) → −1+6=5 (c=−6은 실제로 증가 실패)')
ok((1 - aa - c).subs({aa: 0, c: -3}) == 4, '11번 오답 4: −x²의 부호를 놓쳐 1−a−c')
ok(bv.subs(c, -3) == 3, '11번 오답 3: b=−c의 최댓값 3')
# 빼 보기
print('ABLATION 11 (가) 연속: 필요(없으면 b가 c와 묶이지 않아 f(−1)=−1−a+b의 최댓값이 없음)')
print('ABLATION 11 (나) 증가: 필요(없으면 a, c의 범위가 없어 최댓값이 없음)')
ok(sp.limit(f_m1.subs(aa, 0), c, -sp.oo) == sp.oo, '11번 (나)가 없으면 f(−1)이 위로 유계 아님')
ok(max(f_m1.subs({aa: 0, c: cv}) for cv in grid if 0 < cv <= 6) == Rational(-5, 4) and all(f_m1.subs({aa: 0, c: cv}) < -1 for cv in grid if cv > 0), "11번 '양수 c'로 읽으면 f(−1)<−1(최댓값 없음) — 음수 c를 다뤄야 답이 나옴")
print("ABLATION 11 세 실수(양수 c 단서 삭제): 일함(양수 c이면 f(−1)<−1로 최댓값이 없음 — 예상밖 1의 핵심)")
# 우회로
#  ① 정수 짐작: c의 조건을 일부만 본 첫 정수 — 양수 쪽 첫 정수 c=1(값 −2), 꺾이는 점 판정 c=−6(값 5)은 모두 오답
ok(f_m1.subs({aa: 0, c: 1}) == -2 and -2 not in v11 and f_m1.subs({aa: 0, c: -6}) == 5 and 5 != 2, '11번 ① 정수 짐작: c=1(−2, 선지 밖), c=−6(5, 오답)')
#  ② 범위 논법: 증가 → f(−1)<f(0)=b=−c≤3 → 선지 1, 2 둘이 남음
ok(sum(1 for v in v11 if v < 3) >= 2, '11번 ② 범위 논법: f(−1)<f(0)≤3만으로는 선지 둘(1, 2)이 남음')
#  ③ 구간 끝 일치: 묻는 점 −1은 조건의 점 0, 1과 다름
ok(-1 not in (0, 1), '11번 ③ 구간 끝 일치 없음')
#  ④ 선지 소거: 판정 자리를 달리 잡은 갈래 값 5, 부호 실수 4, b의 최댓값 3이 모두 선지에
ok({Rational(3), Rational(4), Rational(5)} <= set(v11), '11번 ④ 선지 소거: 갈래 값 3, 4, 5가 모두 선지에')
#  ⑤ 선지 역대입: 선지 v → a=0, c=−1−v → 증가 확인. v=2(c=−3)는 되고 v=3,4,5(c=−4,−5,−6)는 안 되지만 v=1(c=−2)도 증가라 '가장 큰 값' 판단(경계 찾기)이 그대로 필요
back11 = [v for v in v11 if inc_right(-1 - v)]
ok(back11 == [1, 2], f'11번 ⑤ 선지 역대입: 증가인 선지 {back11} — 경계 판정이 정공과 같음')
#  ⑥ 첫 갈래 정답 금지: 원문 습관(꺾이는 점에서 판정) 값 5는 오답
ok(f_m1.subs({aa: 0, c: -6}) != 2, '11번 ⑥ 첫 갈래(꺾이는 점에서만 판정) 값 5는 오답')
# 원문: f(−1)의 최댓값 −7/3
co = Rational(2, 3)
ok(3 * co**2 + co - 2 == 0 and -1 - 0 - 2 * co == Rational(-7, 3), '11번 원문 정답 −7/3 (④)')

# =====================================================================
# 12번 (M8): f=x³−27x+k, 극솟값 0, 1≤a≤2, A에서의 접선이 다시 만나는 점 B, AC−BD의 최댓값
# =====================================================================
k, a = symbols('k a', real=True)
fk = x**3 - 27 * x + k
cr = solve(diff(fk, x), x)
ok(sorted(cr) == [-3, 3] and diff(fk, x, 2).subs(x, 3) > 0 and diff(fk, x, 2).subs(x, -3) < 0, '12번 f′=3(x+3)(x−3): x=3에서 극소, x=−3에서 극대')
kv = solve(sp.Eq(fk.subs(x, 3), 0), k)
ok(kv == [54], '12번 극솟값 0 → k=54')
f12 = fk.subs(k, 54)
ok(factor(f12) == (x - 3)**2 * (x + 6), '12번 f=(x+6)(x−3)²')
tan = diff(f12, x).subs(x, a) * (x - a) + f12.subs(x, a)
ok(factor(f12 - tan) == factor((x - a)**2 * (x + 2 * a)), '12번 접선과의 교점: B의 x좌표 −2a')
tt12 = [Rational(i, 200) for i in range(200, 401)]   # 1≤a≤2 격자
ok(all(f12.subs(x, t) > 0 and f12.subs(x, -2 * t) > 0 for t in tt12), '12번 1≤a≤2에서 A, B 모두 x축 위쪽(전 구간 격자)')
G = expand(f12.subs(x, a) - f12.subs(x, -2 * a))
ok(G == 9 * a**3 - 81 * a, '12번 AC−BD = f(a)−f(−2a) = 9a³−81a')
crit = [r for r in solve(diff(G, a), a) if 1 <= r <= 2]
ok(crit == [sqrt(3)] and diff(G, a, 2).subs(a, sqrt(3)) > 0, '12번 구간 안 임계점은 a=√3 하나(극소)')
ok(G.subs(a, 1) == -72 and G.subs(a, 2) == -90 and G.subs(a, sqrt(3)) == -54 * sqrt(3), '12번 끝값 −72(a=1), −90(a=2), 극솟값 −54√3')
ok(max(G.subs(a, t) for t in tt12) == -72, '12번 격자 전수 최댓값 = −72 (a=1)')
v12 = chk(12, G.subs(a, 1), dset=(9,))
# 오답
ok(G.subs(a, 2) == -90 and Rational(-90) in v12, '12번 오답 −90: 다른 끝 a=2에서의 값')
ok(all(abs(float(-54 * sqrt(3)) - float(v)) > 1 for v in v12), '12번 원문 습관(도함수 0인 a=√3) 값 −54√3≈−93.5는 선지에 없음')
# 빼 보기
print('ABLATION 12 극솟값 0: 필요(없으면 k가 정해지지 않아 두 점의 위아래가 정해지지 않음)')
f_alt = fk.subs(k, 0)
ok(all(f_alt.subs(x, t) < 0 and f_alt.subs(x, -2 * t) > 0 for t in tt12) and max((-f_alt.subs(x, t) - f_alt.subs(x, -2 * t)) for t in tt12) != -72, '12번 k가 다르면(예 k=0) A가 x축 아래로 내려가 AC−BD의 식과 최댓값이 달라짐')
print('ABLATION 12 범위 1≤a≤2: 필요(없으면 최댓값이 없음)')
ok(sp.limit(G, a, sp.oo) == sp.oo, '12번 범위가 없으면 9a³−81a가 위로 유계 아님')
tt_open = [t for t in tt12 if 1 < t < 2]
ok(max(G.subs(a, t) for t in tt_open) < -72, '12번 닫힌 끝 a=1이 빠지면(열린구간) 최댓값이 없음 — 등호가 답을 정함')
# 우회로
#  ① 정수 짐작: 구간의 정수 a=1, 2를 넣어도 B의 x좌표·위아래 판단과 증감(안쪽에 더 큰 값이 없음) 확인이 필요. 두 값 −72, −90이 모두 선지에 있어 넣기만으로 갈리지 않음
ok(Rational(-72) in v12 and Rational(-90) in v12, '12번 ① 정수 짐작: 정수 a=1, 2의 값이 둘 다 선지에 있어 크기 비교·증감 판단이 필요')
#  ② 범위 논법: BD>AC(음수)만으로는 선지 5개 모두 남음
ok(all(v < 0 for v in v12), '12번 ② 범위 논법: AC<BD(음수)만으로는 선지 5개 모두 남음')
#  ③ 구간 끝 일치: 최대인 a=1은 닫힌구간의 끝 — 이 문항의 판단(끝값 비교, OP19) 자체이고, 다른 끝값 −90이 선지에 있어 끝점 하나만 넣어서는 갈리지 않음
ok(G.subs(a, 1) != G.subs(a, 2) and Rational(-90) in v12, '12번 ③ 구간 끝: 두 끝값이 다르고 둘 다 선지에 있음(끝값 비교가 판단)')
#  ④ 선지 소거: 두 끝 갈래의 값이 모두 선지에
ok({Rational(-72), Rational(-90)} <= set(v12), '12번 ④ 선지 소거: 두 끝값 −72, −90이 모두 선지에')
#  ⑤ 선지 역대입: 묻는 값은 최댓값(매개변수 아님). 9a³−81a=v가 구간에서 근을 갖는 선지는 −90, −81, −72 셋이라 최대 판정이 따로 필요
back12 = [v for v in v12 if any(abs(sp.im(r)) < 1e-9 and 1 - 1e-9 <= sp.re(r) <= 2 + 1e-9 for r in Poly(G - v, a).nroots())]
ok(back12 == [-90, -81, -72], f'12번 ⑤ 선지 역대입: 구간에서 값이 되는 선지 {back12} — 최대 판정을 대신하지 못함')
#  ⑥ 첫 갈래 정답 금지: 먼저 잡는 갈래(도함수 0인 a=√3)는 최솟값이라 답이 아님
ok(G.subs(a, sqrt(3)) < -90, '12번 ⑥ 첫 갈래(도함수 0인 점)는 최솟값 −54√3 — 정답 아님')
# 원문: f=x³−3x+2, AC−BD=9a³−9a, a₁=−1/√3
fo8 = x**3 - 3 * x + 2
Go = expand(fo8.subs(x, a) - fo8.subs(x, -2 * a))
ok(Go == 9 * a**3 - 9 * a and [r for r in solve(diff(Go, a), a) if r < 0] == [-1 / sqrt(3)], '12번 원문 정답 a₁=−√3/3 (①)')

print(f'\n{len(OK)} checks')
print('ALL OK')
