# -*- coding: utf-8 -*-
# p3.py (21회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re, sys
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly, real_roots

x, u = symbols('x u', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 2, 10: 4, 11: 1, 12: 3}
DBREF = {9: 'M27 조작_보강 1', 10: 'J57 후보_순위 4', 11: 'M14 결합 1', 12: 'I31 학교식_예상 2'}
KEYS = {9: 'M27', 10: 'J57', 11: 'M14', 12: 'I31'}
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

def nroots(expr):
    return sorted(set(real_roots(Poly(expand(expr), x))), key=lambda r: float(r))

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작 있음')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div style' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄 없음')
    ok(('fig_10.svg' in txt) == (n_ == 10) and txt.count('<img') == (1 if n_ == 10 else 0), f'{n_}번 그림은 10번 하나뿐')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    q = re.sub(r'<div class="fig">.*?</div>', '', it['body'])
    ok(re.search(r'\?(\s*\(단,[^()]*(\\\([^()]*\\\)[^()]*)*\))?\s*$', q) is not None and not it.get('after'), f'{n_}번 질문이 본문 끝(상자 앞)')
    ok(not re.search(r'최[댓솟]값이\s*\\\(.*?\\\)\s*일 때', txt), f'{n_}번 주어진 최댓값·최솟값에서 매개변수를 거꾸로 구하는 꼴 아님')
    ok('cases' not in txt, f'{n_}번 조각함수 없음(원문도 조각함수 아님)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[9]['cond']] == ['가', '나'] and [c[0] for c in IT[12]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (10, 11)), '9·12번 (가)(나)(원문 상자), 10·11번 상자 없음')
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 2, 3, 4], '9–12번 정답 번호 ②④①③ = 분담표')
ok('넓이' in text(IT[10]) and '넓이' not in text(IT[9]) and '적분' not in text(IT[9]), '9·10번(같은 쪽) 소재: 9 수평선과의 교점 위치, 10 넓이 — 겹침 없음')
ok('개수' in text(IT[11]) and not any(w in text(IT[12]) for w in ('넓이', '개수', '만나')), '11·12번(같은 쪽): 11 교점 개수, 12 극값·정적분 조건 — 겹침 없음')
ok('4-x' in text(IT[9]) and not re.search(r'[0-9]\s*[-+]\s*\\alpha|\\alpha\s*[-+]\s*[0-9]', text(IT[12])), '대칭 중심 옮기기(OP12)는 9번 하나(12번은 원점 대칭축 그대로)')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'<div class="fig">.*?</div>', ' ', text(IT[n_]))
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', plain))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M27): 계수 양수 삼차, f(4−x)=−f(x), |f|와 수평선 y=k가 네 점에서 만나고 가장 큰 x좌표 8 → 극소인 x
# =====================================================================
c3, c2, c1, c0, a, b, kk = symbols('c3 c2 c1 c0 a b kk', real=True)
gen = c3*x**3 + c2*x**2 + c1*x + c0
sol9 = solve(Poly(expand(gen.subs(x, 4 - x) + gen), x).coeffs(), [c2, c1, c0], dict=True)
ok(len(sol9) == 1 and expand(gen.subs(sol9[0]) - (c3*(x - 2)**3 + (gen.subs(sol9[0]).diff(x).subs(x, 2))*(x - 2))) == 0, '9번 (가) ⇔ f=a(x−2)³+b(x−2) (점 (2,0) 대칭)')

def pts9(F, k):
    return nroots(F - k) + nroots(F + k) if k != 0 else nroots(F)

def four_k(F):
    """|F|와 수평선 y=k(k≥0)의 교점이 네 개인 k를 모두 찾음 — 교점 수는 k=0, 극값 높이에서만 바뀌므로 그 사이·위 표본으로 전수"""
    crit = [c for c in solve(diff(F, x), x) if c.is_real]
    hs = sorted({sp.Abs(F.subs(x, c)) for c in crit} | {sp.Integer(0)})
    samples = list(hs) + [(hs[i] + hs[i + 1]) / 2 for i in range(len(hs) - 1)] + [hs[-1] + 1]
    return [k for k in samples if k >= 0 and len(set(pts9(F, k))) == 4]

for av in [Rational(1, 2), sp.Integer(1), sp.Integer(3)]:
    for bv in [1, 0] + [-3*av*mm**2 for mm in (1, 2, 3, Rational(5, 2))]:
        F = av*(x - 2)**3 + bv*(x - 2)
        ks = four_k(F)
        if bv >= 0:
            ok(ks == [], f'9번 a={av}, b={bv}≥0: 네 점에서 만나는 k 없음')
            continue
        m = sp.sqrt(-bv / (3*av))
        P = sp.Abs(F.subs(x, 2 + m))
        P4 = sorted(set(pts9(F, P)), key=float)
        ok(ks == [P] and all(sp.simplify(p - q) == 0 for p, q in zip(P4, [2 - 2*m, 2 - m, 2 + m, 2 + 2*m])), f'9번 a={av}, b={bv}: 네 점은 k=P(봉우리 높이)뿐, x=2±m, 2±2m (m={m})')
# 가장 큰 x좌표 8 → m=3 → b=−27a, 극소 x=5 (a>0이면 a와 무관)
ms = solve(sp.Eq(2 + 2*u, 8), u)
ok(ms == [3], '9번 2+2m=8 → m=3')
for av in [Rational(1, 3), 1, 2, 5]:
    F = av*(x - 2)**3 - 27*av*(x - 2)
    crit = solve(diff(F, x), x)
    mins = [c for c in crit if diff(F, x, 2).subs(x, c) > 0]
    ok(mins == [5] and max(set(pts9(F, four_k(F)[0]))) == 8, f'9번 a={av}: 극소 x=5, 네 점 최대 x좌표 8')
chk(9, 5)
F_neg = -(x - 2)**3 + 27*(x - 2)
ok([c for c in solve(diff(F_neg, x), x) if diff(F_neg, x, 2).subs(x, c) > 0] == [-1] and max(set(pts9(F_neg, four_k(F_neg)[0]))) == 8, '9번 오답 경로 아님 확인: 계수 음수면 극소 x=−1(선지 밖)')
print('ABLATION 9 계수 양수: 필요(없으면 계수 음수일 때 극소 x=−1도 가능 — 답이 정해지지 않음)')
F_ab = x**3 - 3*x + 1   # (가) 없는 예: 두 봉우리 높이 1, 3이 달라 네 점은 k=2(사이 높이)에서 생기고 위치가 2±m 꼴이 아님
ok(four_k(F_ab) == [2], '9번 (가) 없으면 네 점의 높이·위치가 극점과 무관하게 정해짐(예 x³−3x+1, k=2)')
print('ABLATION 9 (가): 필요(없으면 두 봉우리 높이가 달라 극소인 x가 정해지지 않음)')
print('ABLATION 9 가장 큰 x좌표 8: 필요(없으면 m이 정해지지 않음)')
# 오답
ok(2*4 == 8 and 4 in [val(c) for c in IT[9]['choices']], '9번 오답 4: 원점 대칭으로 보아 2m=8, 극소 x=m=4')
ok(2 + 6 == 8 and 8 in [val(c) for c in IT[9]['choices']], '9번 오답 8: 바깥 점을 극점으로 보아 2+m=8, m=6, 극소 x=8')
# 원문: f=2x³+cx, |f|와 y=−f(1) 네 점 → c=−6, f(3)=36
cs = symbols('cs', real=True)
good = []
for cv in range(-30, 6):
    Fo = 2*x**3 + cv*x
    kv = -Fo.subs(x, 1)
    if kv > 0 and len(set(pts9(Fo, kv))) == 4: good.append(cv)
ok(good == [-6] and (2*x**3 - 6*x).subs(x, 3) == 36, '9번 원문 정답 c=−6, f(3)=36 (②)')

# =====================================================================
# 10번 (J57): y=x⁴−2x³−3x², y=ax(3−x)로 둘러싸인 부분이 x축으로 이등분, a>0 → 15a
# =====================================================================
A = symbols('A', real=True)
f10 = x**4 - 2*x**3 - 3*x**2
g10 = A*x*(3 - x)
ok(factor(g10 - f10) == factor(-x*(x - 3)*(x**2 + x + A)), '10번 g−f=x(3−x)(x²+x+a)')
low = integrate(-f10, (x, 0, 3)); up = integrate(g10, (x, 0, 3))
ok(low == Rational(189, 10) and sp.simplify(up - Rational(9, 2)*A) == 0, '10번 아래쪽 189/10(a와 무관), 위쪽 9a/2')
aa = solve(sp.Eq(up, low), A)
ok(aa == [Rational(21, 5)] and Rational(1, 4) < Rational(21, 5) < 5 and Rational(64, 15) < 5 and '0&lt;a&lt;5' in IT[10]['body'], '10번 a=21/5 (>1/4이라 두 곡선은 x=0, 3에서만 만남)')
ok(all(f10.subs(x, t) <= 0 for t in [Rational(i, 10) for i in range(0, 31)]) and all(g10.subs({A: Rational(21, 5), x: t}) >= 0 for t in [Rational(i, 10) for i in range(0, 31)]), '10번 0≤x≤3에서 아래 곡선 ≤0 ≤ 포물선 (x축이 영역을 위·아래로 나눔)')
chk(10, 15*Rational(21, 5))

def parts10(av):
    """수치: 두 곡선으로 둘러싸인 부분 전체(모든 교점 사이)의 x축 위·아래 넓이"""
    F = lambda t: t**4 - 2*t**3 - 3*t**2
    G = lambda t: av*t*(3 - t)
    pts = sorted(set([0.0, 3.0] + [float(r.real) for r in np.roots([1, 1, av]) if abs(r.imag) < 1e-12]))
    t = np.linspace(pts[0], pts[-1], 200001)
    top, bot = np.maximum(G(t), F(t)), np.minimum(G(t), F(t))
    return np.trapezoid(np.maximum(top, 0) - np.maximum(bot, 0), t), np.trapezoid(np.maximum(-bot, 0) - np.maximum(-top, 0), t)

diffs = {av: parts10(av)[0] - parts10(av)[1] for av in [0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 4, 4.2, 5, 8]}
ok(all(d < 0 for av, d in diffs.items() if av < 4.2) and all(d > 0 for av, d in diffs.items() if av > 4.2) and abs(diffs[4.2]) < 1e-6, '10번 a>0에서 위쪽−아래쪽 넓이는 a=21/5에서만 0 (0<a≤1/4도 해 없음, 수치)')
dn = [parts10(av)[0] - parts10(av)[1] for av in (-3.0, -2.0)]
ok(dn[0] > 0 > dn[1], '10번 a<0이면 a∈(−3,−2)에 다른 이등분 해가 생김(수치) → 단서 0<a<5 필요(정답 21/5, 오답 64/15 모두 5 미만)')
print('ABLATION 10 0<a<5: 필요(없으면 −3<a<−2에도 해가 있어 답이 정해지지 않음)')
print('ABLATION 10 이등분: 필요(없으면 a가 정해지지 않음)')
ok(15*solve(sp.Eq(up, integrate(-f10, (x, -1, 3))), A)[0] == 64, '10번 오답 64: 아래쪽을 −1≤x≤3으로 잡아 96/5 = 9a/2')
# 원문: ∫₀¹(-x⁴+x−ax(1−x))=∫₀¹(ax(1−x)−x⁴+x³) → a=3/4
ao = solve(sp.Eq(integrate(-x**4 + x - A*x*(1 - x), (x, 0, 1)), integrate(A*x*(1 - x) - (x**4 - x**3), (x, 0, 1))), A)
ok(ao == [Rational(3, 4)], '10번 원문 정답 a=3/4 (④)')

# =====================================================================
# 11번 (M14): f=x³+3x²−80, 원점을 지나고 기울기 f′(k)인 직선과 교점 1개인 정수 k의 개수
# =====================================================================
f11 = x**3 + 3*x**2 - 80
def cnt11(t):
    return len(nroots(f11 - t*x))
h11 = x**2 + 3*x - 80/x
ok(factor(sp.together(diff(h11, x)) * x**2) == factor((x + 4)*(2*x**2 - 5*x + 20)) and sp.discriminant(2*x**2 - 5*x + 20, x) < 0, "11번 h′=(x+4)(2x²−5x+20)/x², x<0 최소 x=−4")
ok(h11.subs(x, -4) == 24, '11번 경계 기울기 24 (원점에서 그은 접선, 접점 x=−4)')
for t in [-100, -3, 0, 9, 23, Rational(239, 10), 24, Rational(241, 10), 30, 200]:
    want = 1 if t < 24 else 2 if t == 24 else 3
    ok(cnt11(t) == want, f'11번 기울기 {t}: 교점 {cnt11(t)}개')
K1 = [k for k in range(-60, 61) if cnt11(diff(f11, x).subs(x, k)) == 1]
ok(K1 == [-3, -2, -1, 0, 1], f'11번 교점 1개인 정수 k(−60..60 전수) = {K1}')
ok(all(cnt11(diff(f11, x).subs(x, k)) == 3 for k in list(range(-60, -4)) + list(range(3, 61))), '11번 범위 밖 정수 k는 모두 교점 3개(개수는 유한)')
chk(11, len(K1))
ok(len([k for k in range(-60, 61) if cnt11(diff(f11, x).subs(x, k)) <= 2]) == 7, '11번 오답 7: 접할 때(교점 2개, k=−4, 2)도 넣음')
print('ABLATION 11 정수: 필요(없으면 k는 구간 (−4, 2) — 개수가 정해지지 않음)')
print('ABLATION 11 원점을 지남: 필요(없으면 직선이 정해지지 않음)')
# 원문: x³+3x²−27=tx, t>0, 좌우극한이 다른 a=9
fo = x**3 + 3*x**2 - 27
c_o = lambda t: len(nroots(fo - t*x))
ok((c_o(Rational(89, 10)), c_o(9), c_o(Rational(91, 10))) == (1, 2, 3) and all(c_o(t) == 1 for t in [1, 5, 8]) and all(c_o(t) == 3 for t in [10, 20]), '11번 원문 정답 a=9 (④)')

# =====================================================================
# 12번 (I31): 최고차 1 사차, ∫₀^α f′=∫₀^{−α} f′, x=1에서 극소, 극댓값 4 → f(3)
# =====================================================================
p3, p2, p1, p0, al = symbols('p3 p2 p1 p0 al', real=True)
g12 = x**4 + p3*x**3 + p2*x**2 + p1*x + p0
condA = expand(integrate(diff(g12, x), (x, 0, al)) - integrate(diff(g12, x), (x, 0, -al)))
sA = solve(Poly(condA, al).coeffs(), [p3, p1], dict=True)
ok(sA == [{p3: 0, p1: 0}], '12번 (가) ⇔ 홀수 차수 계수 0 (우함수)')
fe = g12.subs(sA[0])
sp2 = solve(diff(fe, x).subs(x, 1), p2)
ok(sp2 == [-2], "12번 f′(1)=0 → p=−2")
fe = fe.subs(p2, -2)
crit = solve(diff(fe, x), x)
mx = [c for c in crit if diff(fe, x, 2).subs(x, c) < 0]
ok(sorted(crit) == [-1, 0, 1] and mx == [0] and diff(fe, x, 2).subs(x, 1) > 0, '12번 x=±1 극소, x=0 극대(극대는 하나)')
q0 = solve(sp.Eq(fe.subs(x, 0), 4), p0)
ok(q0 == [4], '12번 극댓값 f(0)=q=4')
F12 = fe.subs(p0, 4)
chk(12, F12.subs(x, 3))
ok(F12.subs(x, 3) == 67, '12번 f(3)=67')
ok((x**4 - 2*x**2 + 5).subs(x, 3) == 68 and (x**4 - 2*x**2 + 5).subs(x, 1) == 4, '12번 오답 68: 4를 x=1에서의 값(극솟값)으로 보아 q=5')
# 빼 보기: (가) 없이 — f′=4x(x−1)(x+2)이면 x=1 극소, x=0 극대(극댓값 4)인데 우함수가 아님
alt = integrate(4*x*(x - 1)*(x + 2), x) + 4
ok(diff(alt, x, 2).subs(x, 1) > 0 and diff(alt, x, 2).subs(x, 0) < 0 and alt.subs(x, 0) == 4 and alt.subs(x, 3) != 67, f'12번 (가) 없으면 다른 예 f(3)={alt.subs(x, 3)}')
print('ABLATION 12 (가): 필요(없으면 f=x⁴+4x³/3−4x²+4도 (나)를 만족, f(3)=85)')
print('ABLATION 12 x=1에서 극소: 필요(없으면 p가 정해지지 않음)')
print('ABLATION 12 극댓값 4: 필요(없으면 q가 정해지지 않음)')
# 원문: f=x⁴−2x²+1, 30∫₋₁¹f=32
ok(30*integrate(x**4 - 2*x**2 + 1, (x, -1, 1)) == 32, '12번 원문 정답 32')

print(f'\n{len(OK)} checks')
print('ALL OK')
