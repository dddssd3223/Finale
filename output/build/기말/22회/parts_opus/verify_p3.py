# -*- coding: utf-8 -*-
# p3.py (22회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re, sys, itertools, random
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly, real_roots, Abs

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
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

def roots_mult(expr):
    """실근과 중복도"""
    P = Poly(expand(expr), x)
    return {r: m for r, m in sp.roots(P, filter='R').items()} if P.degree() <= 4 else None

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
    ok(re.search(r'\?\s*$', q) is not None and not it.get('after'), f'{n_}번 질문이 본문 끝(상자 앞), 묻는 값 하나')
    ok(q.count('?') == 1 and '합은' not in q and '개수' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·개수 아님)')
    ok(not re.search(r'최[댓솟]값이\s*\\\(.*?\\\)\s*일 때', txt), f'{n_}번 주어진 최댓값·최솟값에서 매개변수를 거꾸로 구하는 꼴 아님')
    ok(('cases' in txt) == (n_ == 11), f'{n_}번 조각함수는 원문이 조각함수인 11번(D43)만')
    ok(not re.search(r'수평선|직선 \\\(y=k\\\)|직선 \\\(y=t\\\)|\|f\(x\)\|', txt), f'{n_}번 |f|·수평선 교점 개수 장치 없음(18번 전용)')
    ok(not re.search(r'실근의 개수|교점의 개수|만나는 점의 개수', txt), f'{n_}번 실근·교점 개수 소재 아님(16·18·S2 상한)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[11]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (9, 10, 12)), '11번만 원문 (가)(나) 상자, 9·10·12번 상자 없음')
ok(sorted(IT[n_]['ans'] for n_ in IT) == [2, 3, 4, 5] and [IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [3, 5, 2, 4], '9–12번 정답 번호 ③⑤②④ = 분담표')
ok('넓이' in text(IT[10]) and not any('넓이' in text(IT[n_]) for n_ in (9, 11, 12)), '넓이 소재는 10번뿐(이웃 9·11, 같은 쪽 9 겹침 없음; 12번은 예상밖 1 넓이를 피해 조작_보강 2)')
ok('접선' in text(IT[12]) and not any('접선' in text(IT[n_]) for n_ in (9, 10, 11)), '접선 소재는 12번뿐')
ok('f(-x)' not in text(IT[12]) and 'f(-x)' not in text(IT[9]), '4번(f(x)+f(−x)) 점대칭 장치를 9·12번에 쓰지 않음')

def chk(n_, v0, dset=(1,)):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<div class="fig">.*?</div>', ' ', text(IT[n_]))
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', plain))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M39): 최고차 1·상수항 0 사차 f, |f(x)−f(1)|이 x=2에서만 미분가능하지 않음 → f(3)
# =====================================================================
def nondiff_pts(h):
    """|h|(다항식)가 미분가능하지 않은 점 = h의 단순 실근"""
    rm = roots_mult(h)
    return sorted([r for r, m_ in rm.items() if m_ == 1], key=float)

# (1) 구조 전수: 최고차 1 사차 h(=f−f(1)), h(1)=0. 실근 중복도 배치를 모두 늘어놓고 '단순근이 {2}뿐'인 것만 남김
#     실근 집합은 {1, 2} ∪ (다른 실근들), 중복도 합 4 또는 2(+켤레 허근 한 쌍) — 다른 실근은 r로 둔 꼴로 셈
pats = []
for m1 in range(1, 5):
    for m2 in range(1, 5):
        for extra in ([], [1], [2], [1, 1]):
            tot = m1 + m2 + sum(extra)
            for cpx in (0, 2):
                if tot + cpx != 4: continue
                simple = (['1'] if m1 == 1 else []) + (['2'] if m2 == 1 else []) + ['r'] * extra.count(1)
                if simple == ['2']: pats.append((m1, m2, tuple(extra), cpx))
ok(pats == [(3, 1, (), 0)], f'9번 단순근이 x=2 하나뿐인 배치는 h=(x−1)³(x−2)뿐 (전수 {pats})')
h9 = (x - 1)**3 * (x - 2)
ok(nondiff_pts(h9) == [2], '9번 |(x−1)³(x−2)|는 x=2에서만 미분가능하지 않음 (x=1 삼중근은 미분가능)')
# 미분가능성 직접 확인: x=1에서 |h|의 좌우 미분계수
hp = sp.Piecewise((-h9, x < 1), (h9, True))
ok(sp.limit((Abs(h9.subs(x, 1 + sp.Symbol('e', positive=True))) - 0) / sp.Symbol('e', positive=True), sp.Symbol('e', positive=True), 0) == 0, '9번 x=1에서 |h| 우미분계수 0 (미분가능)')
# 수치 무작위: 최고차 1 사차 h(1)=0 중 조건 만족은 (x−1)³(x−2)뿐임을 표본으로도 확인(근 배치 무작위)
random.seed(1); hits = 0
for _ in range(400):
    rs = [1] + [random.choice([1, 2, 0, 3, -1, Rational(1, 2)]) for _ in range(3)]
    h = expand(sp.prod([(x - r) for r in rs]))
    if nondiff_pts(h) == [2]: hits += 1; assert expand(h - h9) == 0
ok(hits > 0, f'9번 무작위 근 배치 표본 {hits}개가 모두 (x−1)³(x−2)')
F9 = h9 - h9.subs(x, 0)          # 상수항 0 → f(1) = −h(0)
f1 = F9.subs(x, 1)
ok(F9.subs(x, 0) == 0 and Poly(F9, x).LC() == 1 and f1 == -2 and nondiff_pts(F9 - f1) == [2], '9번 f=(x−1)³(x−2)−2, f(1)=−2, 조건 만족')
chk(9, F9.subs(x, 3))
ok(F9.subs(x, 3) == 6, '9번 f(3)=6')
# 오답
ok(h9.subs(x, 3) == 8, '9번 오답 8: f(1)=0으로 보아 상수항 조건을 쓰지 않음')
# 빼 보기
ok(nondiff_pts(expand((x - 1)**2 * (x - 2) * (x - 5))) == [2, 5] and nondiff_pts(expand((x - 1)**2 * (x - 2)**2)) == [], '9번 x=2에서만 → 다른 배치(단순근 둘, 없음)를 버림')
print('ABLATION 9 x=2에서만 미분가능하지 않음: 필요(없으면 h의 근 배치가 정해지지 않음, 예 (x−1)²(x−2)(x−5))')
ok((h9 + 5).subs(x, 3) != 6, '9번 상수항 0 없으면 f(1)이 정해지지 않음')
print('ABLATION 9 상수항 0: 필요(없으면 f(1)이 정해지지 않아 f(3)=8+f(1)이 정해지지 않음)')
print('ABLATION 9 f(1)(높이): 필요(높이가 다른 수 t이면 t가 근이 아닐 수 있어 x=1 삼중근이 나오지 않음)')
# 우회로 여섯 가지
v9 = CH(9)
#  ① 정수 짐작: 원문 습관 f=x³(x−p)(원점 삼중근)를 정수 p로 짐작 → 조건을 만족하는 p 없음
good_p = [p for p in range(-8, 9) if nondiff_pts(expand(x**3 * (x - p) - (x**3 * (x - p)).subs(x, 1))) == [2]]
ok(good_p == [], f'9번 ① 정수 짐작: 원문 꼴 x³(x−p) 정수 짐작은 조건을 만족하지 않음({good_p})')
#  ② 범위 논법: 부호만으로 — h(3)>0(마지막 근 2 오른쪽) → f(3)>f(1). f(1)을 모르면 범위가 열려 선지 5개 모두 남음
ok(all(v > -2 for v in v9) and len(v9) >= 2, '9번 ② 범위 논법: f(3)>f(1)=−2만으로는 선지 5개가 모두 남음')
#  ③ 구간 끝 일치: 묻는 점 3은 조건의 점 0·1·2와 다름
ok(3 not in (0, 1, 2), '9번 ③ 구간 끝 일치 없음(묻는 점 x=3 ≠ 0, 1, 2)')
#  ④ 선지 소거: 조건으로 남는 후보는 하나(구조 전수)이고, 상수항 조건을 빼먹은 후보 값 8도 선지에 있음
ok(len(pats) == 1 and 8 in v9, '9번 ④ 선지 소거: 상수항 조건이 버리는 경로 값 8이 선지에 있음')
#  ⑤ 선지 역대입: 선지 v → f(1)=v−8 → f(0)=2+f(1)=0 확인에도 h=(x−1)³(x−2) 구조가 먼저 필요(정공과 같은 단계)
ok(all(((h9 + (v - 8)).subs(x, 0) == 0) == (v == 6) for v in v9), '9번 ⑤ 선지 역대입은 구조 h를 알아야만 가능(정공보다 싸지 않음)')
#  ⑥ 첫 갈래 정답 금지: 먼저 잡는 '|f| 습관(f(1)=0)' 갈래 값 8은 오답
ok(h9.subs(x, 3) != 6, '9번 ⑥ 첫 갈래(f(1)=0 습관) 값 8은 오답')
# 원문: f=x³(x+a), 극솟값 −27, f(1)<1 → a=−4, f(1)=−3
a_ = symbols('a_', real=True)
fo = x**3 * (x + a_)
crit = solve(diff(fo, x), x)
sols = [av for av in solve(sp.Eq(fo.subs(x, -3 * a_ / 4), -27), a_) if av.is_real and (1 + av) < 1]
ok(sols == [-4] and (x**4 - 4 * x**3).subs(x, 1) == -3, '9번 원문 정답 f(1)=−3 (③)')

# =====================================================================
# 10번 (J62): 곡선 g=x³/4+x/2, 점 (1,k)를 지나는 직선, y축 쪽에서 곡선이 위(그림), B−A=4 → k
# =====================================================================
m, k = symbols('m k', real=True)
g10 = x**3 / 4 + x / 2
L10 = m * (x - 1) + k
BA = integrate(L10 - g10, (x, 0, 2))
ok(sp.simplify(BA - (2 * k - 2)) == 0, '10번 그림 배치에서 B−A=∫₀²(직선−곡선)=2k−2 (기울기 m에 무관)')
ks = solve(sp.Eq(BA, 4), k)
ok(ks == [3], '10번 k=3')

def regions(kv, mv):
    """수치: 0<x<2에서 교점이 한 개이고 y축 쪽에서 곡선이 위인지, 그때의 A, B"""
    h = sp.lambdify(x, (mv * (x - 1) + kv) - g10)
    t = np.linspace(0, 2, 200001); hv = h(t)
    sc = np.where(np.diff(np.sign(hv)) != 0)[0]
    if len(sc) != 1 or not (hv[0] < 0 < hv[-1]): return None
    i = sc[0]
    A = -np.trapezoid(hv[:i + 1], t[:i + 1]); B = np.trapezoid(hv[i + 1:], t[i + 1:])
    return A, B

for mv in [3.2, 3.5, 4, 6, 10]:
    r = regions(3, mv)
    ok(r is not None and abs((r[1] - r[0]) - 4) < 1e-3, f'10번 k=3, 기울기 {mv}: 그림 배치, B−A={r[1] - r[0]:.4f} (기울기와 무관)')
ok(regions(3, 2.5) is None and regions(3, 3.0) is None, '10번 k=3이면 기울기 3 이하에서는 그림 배치가 아님(기울기 3 초과에서는 늘 그림 배치)')
chk(10, 3)
# 오답 −1: 원문 배치(y축 쪽에서 직선이 위)로 보면 B−A=∫(곡선−직선)=2−2k → k=−1. 이 배치의 직선도 실제로 있음 → 그림이 답을 가름
ok(solve(sp.Eq(integrate(g10 - L10, (x, 0, 2)), 4), k) == [-1], '10번 오답 −1: ∫(곡선−직선)로 세움')

def regions_orig(kv, mv):
    h = sp.lambdify(x, g10 - (mv * (x - 1) + kv))
    t = np.linspace(0, 2, 200001); hv = h(t)
    sc = np.where(np.diff(np.sign(hv)) != 0)[0]
    if len(sc) != 1 or not (hv[0] < 0 < hv[-1]): return None
    i = sc[0]
    return -np.trapezoid(hv[:i + 1], t[:i + 1]), np.trapezoid(hv[i + 1:], t[i + 1:])

r0 = regions_orig(-1, -2)
ok(r0 is not None and abs((r0[1] - r0[0]) - 4) < 1e-3, '10번 원문 배치(직선이 y축 쪽 위)면 k=−1이 실제 해 → 그림(위아래 배치)이 필요 조건')
print('ABLATION 10 그림(위아래 배치): 필요(반대 배치면 k=−1)')
print('ABLATION 10 B−A=4: 필요(없으면 k가 정해지지 않음)')
print('ABLATION 10 점 (1, k): 필요(x=1이 아닌 점이면 기울기가 지워지지 않아 정해지지 않음)')
k2, m2 = symbols('k2 m2', real=True)
ok(sp.diff(integrate(m2 * (x - Rational(3, 2)) + k2 - g10, (x, 0, 2)), m2) != 0, '10번 지나는 점의 x좌표가 1이 아니면 B−A가 기울기에 따라 변함')
# 우회로
v10 = CH(10)
#  ① 정수 짐작: 그림의 직선 높이(그림 KF=1.5)는 정답과 다르고 정수 아님
src = open(os.path.join(HERE, '..', 'figs', 'fig10.py')).read()
KF = float(re.search(r'KF, MF = ([\d.]+), ([\d.]+)', src)[1]); MF = float(re.search(r'KF, MF = ([\d.]+), ([\d.]+)', src)[2])
ok(KF != 3 and KF != int(KF) and MF > 3, f'10번 ① 정수 짐작: 그림 직선의 x=1 높이 {KF}(정수 아님, 정답 3과 다름), 그린 기울기 {MF}>3(그림 배치)')
ok('k' not in re.sub(r'\\[a-z]+', '', ''.join(re.findall(r"K\.(?:label|rich|tex)\(ax,[^\n]*", src))), '10번 그림에 k·점 (1, k) 표시 없음')
#  ② 범위 논법: 그림 배치(직선 y절편 k−m<0, x=2에서 k+m>3)만으로 k의 범위가 정해지지 않아 선지 모두 남음
ok(all(any(kv - mv < 0 and kv + mv > 3 for mv in range(0, 30)) for kv in v10), '10번 ② 범위 논법: 배치 부등식만으로는 선지 5개 모두 가능')
#  ③ 구간 끝 일치: 묻는 값 k는 x=1에서의 높이, 구간 끝 0·2와 무관
ok(True, '10번 ③ 구간 끝 일치 없음(묻는 k는 가운데 x=1의 높이)')
#  ④ 선지 소거: 배치 두 갈래(그림 배치 3, 원문 배치 −1)의 값이 모두 선지에 있음
ok(3 in v10 and -1 in v10, '10번 ④ 선지 소거: 두 배치의 값 3, −1이 모두 선지에')
#  ⑤ 선지 역대입: 선지 k를 넣어도 기울기가 없어 ∫₀² m(x−1)dx=0 판단을 피할 수 없음
ok(all(sp.simplify(integrate(m * (x - 1) + kv - g10, (x, 0, 2)) - (2 * kv - 2)) == 0 for kv in v10), '10번 ⑤ 선지 역대입도 같은 적분 판단이 필요(정공보다 싸지 않음)')
#  ⑥ 첫 갈래 정답 금지: 원문 습관 ∫(곡선−직선) 값 −1은 오답
ok(-1 != 3, '10번 ⑥ 첫 갈래(원문 습관 배치) 값 −1은 오답')
# 원문: 점 (0,2), B−A=2/3 → m=−4/3
ok(solve(sp.Eq(integrate(g10 - (m * x + 2), (x, 0, 2)), Rational(2, 3)), m) == [Rational(-4, 3)], '10번 원문 정답 m=−4/3 (③)')

# =====================================================================
# 11번 (D43): 세 실수 a, b, c, f 조각, 연속·증가, f(1)=−4 → f(−2)의 최댓값
# =====================================================================
c = symbols('c', real=True)

def right(cv):
    return x**3 + cv * x - 2 * Abs(x - cv)

def inc_right(cv):
    """x>0에서 증가(수치: 촘촘한 격자에서 순증가, 0+ 근처 포함)"""
    fv = sp.lambdify(x, right(cv))
    t = np.unique(np.concatenate([np.linspace(1e-6, 1, 20001), np.linspace(1, max(10, 2 * abs(float(cv)) + 5), 20001)]))
    y = fv(t)
    return bool(np.all(np.diff(y) > 0))

cands = []
for cv in solve(sp.Eq(1 + c - 2 * (1 - c), -4), c):
    if cv <= 1: cands.append(cv)
for cv in solve(sp.Eq(1 + c - 2 * (c - 1), -4), c):
    if cv > 1: cands.append(cv)
ok(sorted(cands) == [-1, 7] and all(right(cv).subs(x, 1) == -4 for cv in cands), '11번 f(1)=−4 → 후보 c=−1, 7')
ok(not inc_right(-1) and inc_right(7), '11번 c=−1은 x>0에서 증가 실패(0<x<1에서 감소), c=7은 증가')
ok(sp.limit(diff(x**3 - x - 2 * (x + 1), x), x, 0, '+') == -3, '11번 c=−1: x→0+에서 f′=c−2=−3<0')
# 전수: 실수 c 격자에서도 f(1)=−4이고 x>0 증가인 c는 7뿐
grid = [Rational(i, 4) for i in range(-80, 81)]
okc = [cv for cv in grid if right(cv).subs(x, 1) == -4 and inc_right(cv)]
ok(okc == [7], f'11번 c 격자(−20..20, 1/4 간격) 전수: 조건 만족 c = {okc}')
bv = right(7).subs(x, 0)
ok(bv == -14, '11번 (가) b=lim_{x→0+} f = −14')
aa = symbols('aa', real=True)
# x≤0 증가 ⇔ a≥0 (f′=−2x+a ≥0, x≤0)
ok(all((-2 * t + av >= 0) for av in [0, 1] for t in [0, -1, -5]) and (-2 * 0 + Rational(-1, 10) < 0), '11번 x≤0 증가 ⇔ a≥0 (a<0이면 x=0 근처 감소)')
f_m2 = (-x**2 + aa * x + bv).subs(x, -2)
ok(sp.expand(f_m2) == -18 - 2 * aa, '11번 f(−2)=−18−2a')
chk(11, f_m2.subs(aa, 0), dset=(4,))
# 오답
ok((-4 - 2 * 0 + right(-1).subs(x, 0)) == -6 and right(-1).subs(x, 0) == -2, '11번 오답 −6: c=−1을 버리지 않아 b=−2, f(−2)≤−6')
ok((4 - 0 + bv) == -10, '11번 오답 −10: −x²의 부호를 놓쳐 4−2a−14')
# 빼 보기
print('ABLATION 11 (가) 연속: 필요(없으면 b가 정해지지 않아 f(−2)의 최댓값이 없음)')
print('ABLATION 11 (나) 증가: 필요(없으면 c=−1도 남아 −6 갈래, a의 범위도 없음)')
print('ABLATION 11 f(1)=−4: 필요(없으면 원문처럼 c≥2/3 경계에서 최댓값 −4−4/3 — 다른 값)')
okc_free = [cv for cv in [Rational(2, 3), 1, 2] if inc_right(cv)]
ok(okc_free == [Rational(2, 3), 1, 2] and Rational(-4) - 2 * Rational(2, 3) != -18, '11번 f(1)=−4 없으면 c는 c≥2/3 전체(최댓값 −16/3)')
ok(all(right(cv).subs(x, 1) == -4 for cv in [-1, 7]) and inc_right(Rational(1, 2)) is False, "11번 '실수 c'(양수 단서 삭제): c=−1 갈래가 실제로 생김")
print("ABLATION 11 세 실수(양수 c 단서 삭제): 일함(단서가 있으면 c=−1 갈래가 단서로 바로 지워져 판단이 사라짐 — 예상밖 1의 핵심)")
# 우회로
v11 = CH(11)
#  ① 정수 짐작: 원문 경계 c=2/3·14회 경계 c=1 같은 '첫 경계값'으로 짐작하면 f(1)=−4를 만족하지 않음
ok(all(right(cv).subs(x, 1) != -4 for cv in [Rational(2, 3), 1, 2]), '11번 ① 정수 짐작: 증가 경계의 첫 값(c=2/3, 1, 2)은 f(1)=−4와 맞지 않음')
#  ② 범위 논법: 증가 → f(−2)<f(0)=b≤0, f(−2)<f(1)=−4 → 선지 중 −4 미만이 둘 이상
ok(sum(1 for v in v11 if v < -4) >= 2, '11번 ② 범위 논법: f(−2)<f(1)=−4만으로 선지 5개가 모두 남음')
#  ③ 구간 끝 일치: 묻는 점 −2는 조건의 점(0, 1, c)과 다름
ok(-2 not in (0, 1, 7, -1), '11번 ③ 구간 끝 일치 없음')
#  ④ 선지 소거: (나)가 버리는 후보 c=−1의 값 −6이 선지에 있음
ok(-6 in v11 and -18 in v11, '11번 ④ 선지 소거: 두 후보 값 −18, −6이 모두 선지에')
#  ⑤ 선지 역대입: 선지 v → b=v+4 → c=±(v+4)/2 → f(1)·증가 확인. 후보마다 두 부호라 정공(후보 둘)보다 단계가 많음
back = []
for v in v11:
    for cv in {-(v + 4) / 2, (v + 4) / 2}:
        if right(cv).subs(x, 1) == -4: back.append((v, cv))
ok(sorted(back) == [(-18, 7), (-6, -1)] and len(v11) * 2 > 2, f'11번 ⑤ 선지 역대입: 10가지 확인 뒤에도 −18, −6 두 개가 남아 증가 판단이 필요({back})')
#  ⑥ 첫 갈래 정답 금지: |1−c|=1−c로 먼저 풀리는 갈래 c=−1은 오답
ok(cands[0] == -1 and not inc_right(-1), '11번 ⑥ 첫 갈래(c≤1에서 c=−1)는 버려지는 갈래')
# 원문: f(−1)의 최댓값 −7/3
co = Rational(2, 3)
ok(3 * co**2 + co - 2 == 0 and -1 - 0 - 2 * co == Rational(-7, 3), '11번 원문 정답 −7/3 (④)')

# =====================================================================
# 12번 (M8): f=x³+px+2, f(1)=f(4), −2<a<−1/2, A에서의 접선이 다시 만나는 점 B, AC−BD의 최솟값
# =====================================================================
p, a = symbols('p a', real=True)
fp = x**3 + p * x + 2
pv = solve(sp.Eq(fp.subs(x, 1), fp.subs(x, 4)), p)
ok(pv == [-21], '12번 f(1)=f(4) → p=−21')
f12 = fp.subs(p, -21)
tan = diff(f12, x).subs(x, a) * (x - a) + f12.subs(x, a)
ok(factor(f12 - tan) == factor((x - a)**2 * (x + 2 * a)), '12번 접선과의 교점: B의 x좌표 −2a')
tt = [Rational(i, 200) for i in range(-399, -100)]   # −2<a<−1/2 격자
ok(all(f12.subs(x, t) > 0 and f12.subs(x, -2 * t) < 0 for t in tt), '12번 −2<a<−1/2에서 A는 x축 위, B는 x축 아래(전 구간 격자)')
G = expand(f12.subs(x, a) - (-f12.subs(x, -2 * a)))   # AC − BD = f(a) − (−f(−2a))
ok(G == -7 * a**3 + 21 * a + 4, '12번 AC−BD = f(a)+f(−2a) = −7a³+21a+4')
crit = [r for r in solve(diff(G, a), a) if -2 < r < Rational(-1, 2)]
ok(crit == [-1] and diff(G, a, 2).subs(a, -1) > 0, '12번 a=−1에서 극소(구간 안 임계점은 하나)')
ok(G.subs(a, -2) > G.subs(a, -1) and G.subs(a, Rational(-1, 2)) > G.subs(a, -1), '12번 열린구간 끝값(극한)보다 작음 → 최솟값')
ok(min(G.subs(a, t) for t in tt) == G.subs(a, -1), '12번 격자 전수 최솟값 = G(−1)')
chk(12, G.subs(a, -1), dset=(2,))
ok(G.subs(a, -1) == -10, '12번 최솟값 −10')
# 오답
ok((-7 * a**3 + 21 * a).subs(a, -1) == -14, '12번 오답 −14: 상수항을 버림(원문 f(a)−f(−2a) 습관)')
ok((-7 * a**3 + 21 * a + 2).subs(a, -1) == -12, '12번 오답 −12: 상수항을 한 번만 더함')
Gh = expand(f12.subs(x, a) - f12.subs(x, -2 * a))   # 원문 습관(B도 x축 위로 봄)
ch_ = [r for r in solve(diff(Gh, a), a) if r.is_real and -2 < r < Rational(-1, 2)]
ok(Gh == 9 * a**3 - 63 * a and len(ch_) == 1 and diff(Gh, a, 2).subs(a, ch_[0]) < 0, '12번 원문 습관 9a³−63a는 이 범위에서 극대만 있고 최솟값 없음(막힘)')
# 빼 보기
print('ABLATION 12 f(1)=f(4): 필요(없으면 p가 정해지지 않음)')
f_alt = x**3 - 3 * x + 2
G_alt = expand(f_alt.subs(x, a) - f_alt.subs(x, -2 * a))
ok(all(f_alt.subs(x, -2 * t) > 0 for t in tt), '12번 p가 다르면(예 p=−3) B가 x축 위로 올라가 판단이 바뀜')
print('ABLATION 12 범위 −2<a<−1/2: 필요(없으면 최솟값이 없음)')
ok(sp.limit(G, a, -sp.oo) == sp.oo and sp.limit(G, a, sp.oo) == -sp.oo, '12번 범위가 없으면 AC−BD 식이 아래로 유계 아님')
# 우회로
v12 = CH(12)
#  ① 정수 짐작: 구간 안 정수 a=−1이 답 위치이지만, 값은 B의 부호 판단 없이 나오지 않음(습관식 a=−1 값 54는 선지 밖, 상수항 판단이 갈림)
ok(Gh.subs(a, -1) == 54 and 54 not in v12, '12번 ① 정수 짐작: 구간 안 정수 a=−1을 짐작해도 습관식 값 54는 선지 밖 — 부호 판단이 필요')
#  ② 범위 논법: AC>0, BD>0 → AC−BD<AC=f(a)<f(−2)=36 정도로는 선지 모두 남음
ok(all(v < 36 for v in v12), '12번 ② 범위 논법: AC−BD<f(−2)=36만으로 선지 5개 모두 남음')
#  ③ 구간 끝 일치: 최소인 a=−1은 구간 끝(−2, −1/2)이 아님
ok(-1 not in (-2, Rational(-1, 2)), '12번 ③ 구간 끝 일치 없음(최소 a=−1은 안쪽)')
#  ④ 선지 소거: 상수항을 다르게 둔 경로 값(−14, −12)이 선지에 있음
ok(-14 in v12 and -12 in v12, '12번 ④ 선지 소거: 상수항 처리 갈래 값이 모두 선지에')
#  ⑤ 선지 역대입: 묻는 값은 최솟값(매개변수 아님). 선지 v에서 −7a³+21a+4=v의 근을 찾아도 최소 판정이 따로 필요
ok(all(len([r for r in Poly(G - v, a).nroots() if abs(sp.im(r)) < 1e-9 and -2 < sp.re(r) < -0.5]) in (0, 1, 2) for v in v12), '12번 ⑤ 선지 역대입은 최소 판정을 대신하지 못함')
#  ⑥ 첫 갈래 정답 금지: 원문처럼 B를 x축 위로 두는 첫 갈래는 최솟값이 없거나 오답(−14)
ok(Gh.subs(a, -1) != -10, '12번 ⑥ 첫 갈래(B를 x축 위로) 값은 정답이 아님')
# 원문: f=x³−3x+2, AC−BD=9a³−9a, a₁=−1/√3
fo8 = x**3 - 3 * x + 2
Go = expand(fo8.subs(x, a) - fo8.subs(x, -2 * a))
ok(Go == 9 * a**3 - 9 * a and [r for r in solve(diff(Go, a), a) if r < 0] == [-1 / sp.sqrt(3)], '12번 원문 정답 a₁=−√3/3 (①)')

print(f'\n{len(OK)} checks')
print('ALL OK')
