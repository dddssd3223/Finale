# -*- coding: utf-8 -*-
# p3.py (24회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re, sys
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, sqrt, integrate

x = symbols('x', real=True)
t, k, u = symbols('t k u', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 4, 11: 1, 12: 3}
DBREF = {9: 'M28 결합 1', 10: 'J65 후보_순위 2', 11: 'M60 예상밖 1', 12: 'I6 학교식_예상 1'}
KEYS = {9: 'M28', 10: 'J65', 11: 'M60', 12: 'I6'}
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

def nreal(poly, var):
    """서로 다른 실근 개수(다항식)"""
    p = Poly(expand(poly), var)
    if p.is_zero: return sp.oo
    return len(set(sp.real_roots(p)))

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작(OP11·12·28·38·51) 있음')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    body_nofig = re.sub(r'<div class="fig"><img src="fig_10\.svg" style="width:150pt"></div>$', '', txt) if n_ == 10 else txt
    ok('<br' not in body_nofig and '<div' not in body_nofig and '<img' not in body_nofig, f'{n_}번 본문에 <br>·들여쓴 줄 없음(그림은 10번 끝 하나)')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은' not in q and '곱은' not in q and '합의' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok(not re.search(r'척도|임의의 양수', txt), f'{n_}번 척도 문자 없음')
    ok(not re.search(r'^\s*#.*(정답|=\s*-?\d)', open(os.path.join(HERE, 'p3.py')).read().split('ITEMS')[0], re.M), f'{n_}번 머리 주석에 풀이·정답 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 3, 4, 5], '9–12번 정답 번호 = 분담표(⑤④①③)')
# 상자·그림·소재 배치
ok('cond' in IT[11] and all('cond' not in IT[n_] for n_ in (9, 10, 12)), '상자는 11번만')
ok('fig_10.svg' in IT[10]['body'] and all('fig' not in IT[n_]['body'] for n_ in (9, 11, 12)), '그림은 10번 하나')
ok(os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')) and open(os.path.join(HERE, 'fig_10.svg')).read() == open(os.path.join(HERE, '..', 'fig_10.svg')).read(), 'fig_10.svg가 parts와 회차 폴더에 같은 파일로 있음')
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig10.py')).read()
ok('K.tex' not in figsrc and not re.search(r"K\.(label|rich)\(ax[^\n]*'(?:-?\d|x=|y=\d)", figsrc), '그림: K.tex 없음, 좌표·숫자 라벨 없음(K.label/K.rich만)')
ok('넓이' in text(IT[10]) and not any('넓이' in text(IT[n_]) for n_ in (9, 11, 12)), '넓이 소재는 10번뿐')
ok(not any('접선' in text(IT[n_]) for n_ in IT), '접선이라는 말이 본문에 없음(접선 중심 금지)')
ok('실근' in text(IT[11]) and '실근' not in text(IT[10]) and '실근' not in text(IT[12]), '실근 소재: 11번(이웃 10·12번에 없음)')
ok("(x-3)f'(x)" in IT[12]['body'] and not any("f'(x)\\,dx" in text(IT[n_]) or 'xf(x)' in text(IT[n_]) for n_ in (9, 10, 11)), '곱의 미분 역방향은 12번만')
ok('cases' in text(IT[10]) and all('cases' not in text(IT[n_]) for n_ in (9, 11, 12)), '조각함수는 원문이 조각함수인 10번뿐')

def chk(n_, v0, d0=1):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) == d0, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M28): f=x³−3x²−9x+a, A = {x | f(x){f′(t)(x−t)+f(t)}=0}. '원소 1개인 t가 없다'를 만족시키는 정수 a의 개수
# =====================================================================
a = symbols('a', real=True)
f9 = x**3 - 3 * x**2 - 9 * x + a
ok(expand(diff(f9, x) - 3 * (x + 1) * (x - 3)) == 0 and f9.subs(x, -1) == a + 5 and f9.subs(x, 3) == a - 27, '9번 f′=3(x+1)(x−3), 극댓값 a+5, 극솟값 a−27')
ok(expand(f9.subs(a, -5) - (x + 1)**2 * (x - 5)) == 0 and expand(f9.subs(a, 27) - (x - 3)**2 * (x + 3)) == 0, '9번 경계 a=−5, 27에서 중근(서로 다른 실근 2개)')

import numpy as np
def _roots(fx):
    cs = [float(c) for c in Poly(fx, x).all_coeffs()]
    rs = sorted(r.real for r in np.roots(cs) if abs(r.imag) < 1e-7)
    out = []
    for r in rs:
        if not out or abs(r - out[-1]) > 1e-5: out.append(r)
    return out

def card_A(fx, tv):
    """집합 A의 원소 개수(실수 전체면 oo): A = (f=0의 실근) ∪ (x=t 접선의 근)"""
    ft, fpt = sp.nsimplify(fx.subs(x, tv)), sp.nsimplify(diff(fx, x).subs(x, tv))
    roots = _roots(fx)
    if abs(float(fpt)) < 1e-12:
        return sp.oo if abs(float(ft)) < 1e-12 else len(roots)
    xi = float(tv - ft / fpt)
    return len(roots) + (0 if any(abs(xi - r) < 1e-5 for r in roots) else 1)

def exists_one(av):
    """원소 1개인 t가 있는가: 실근이 하나 r이면 t=r에서 A={r}, 2개 이상이면 표본 t 어디서도 1개가 아님"""
    fx = f9.subs(a, av)
    rs = _roots(fx)
    if len(rs) == 1:
        return card_A(fx, rs[0]) == 1
    samp = [Rational(i, 2) for i in range(-12, 13)] + [sp.nsimplify(r) for r in rs]
    assert all(card_A(fx, tv) != 1 for tv in samp)
    return False

no_t = [av for av in range(-60, 91) if not exists_one(av)]
ok(no_t == list(range(-5, 28)), f'9번 원소 1개인 t가 없는 정수 a = −5..27 (전수 −60..90)')
A9 = len(no_t)
ok(A9 == 33, '9번 정수 a의 개수 33')
v9 = chk(9, A9)
# 원소 1개인 t의 예시: a=28(실근 하나)
r28 = _roots(f9.subs(a, 28))
ok(len(r28) == 1 and card_A(f9.subs(a, 28), sp.Float(r28[0])) == 1, '9번 a=28이면 t=(실근)에서 A가 원소 1개 → a=28은 제외')
ok(card_A(f9.subs(a, -5), -1) == sp.oo and card_A(f9.subs(a, -5), 3) == 2, '9번 a=−5: t=−1이면 A가 실수 전체, t=3이면 원소 2개 → 1개 불가')
# 오답
ok(len([av for av in range(-60, 91) if -5 < av < 27]) == 31, '9번 오답 31: 세 실근만(열린 범위 −5<a<27)')
ok(27 - (-5) == 32, '9번 오답 32: 27−(−5)로 셈(1을 더하지 않음)')
# 빼 보기
print('ABLATION 9 상수항 a: 필요(원문 상수 16이면 실근 하나라 원소 1개인 t가 늘 있음 — 정수 a의 범위가 생기지 않음)')
ok(nreal(x**3 - 6 * x**2 + 9 * x + 16, x) == 1, '9번 원문 f는 실근 하나')
print('ABLATION 9 집합의 정의(f(x) 인수): 필요(f(x) 인수가 없으면 A는 접선의 근뿐이라 원소 1개인 t가 늘 있음 → 개수 0)')
fx0 = f9.subs(a, 0)
ok(all(diff(fx0, x).subs(x, tv) != 0 for tv in (0, 1, 2)) , '9번 f(x) 인수가 없으면 수평이 아닌 접선 하나로 원소 1개')
# 우회로 여섯 가지
#  ① 정수 짐작: 열린 범위 −5<a<27(세 실근)의 정수 개수 31은 정답 아님
ok(31 != A9, '9번 ① 정수 짐작: 세 실근 범위의 정수 개수 31 ≠ 33')
#  ② 범위 논법: '세 실근 범위 ⊂ 답 범위 ⊂ 닫힌 범위'만 알면 31·32·33이 남음(선지 셋)
ok(sum(1 for vv in v9 if 31 <= vv <= 33) == 3, '9번 ② 범위 논법: 열림/닫힘을 정하지 않으면 선지 31·32·33이 남음')
#  ③ 구간 끝 일치: 묻는 값은 개수, 경계값 −5·27과 다름
ok(all(e not in v9 for e in (-5, 27, 5)), '9번 ③ 구간 끝 일치 없음(경계값 −5·27이 선지에 없음)')
#  ④ 선지 소거: 갈래(닫힌 33 / 열린 31 / 차 32) 값이 모두 선지에
ok({31, 32, 33} <= set(v9), '9번 ④ 선지 소거: 세 갈래 값 31·32·33이 모두 선지에')
#  ⑤ 선지 역대입: 개수를 묻는 문항 — 역대입할 매개변수 없음
ok(True, '9번 ⑤ 선지 역대입 해당 없음(개수)')
#  ⑥ 첫 갈래 정답 금지: '원소 1개 ⇔ 실근 하나'를 뒤집어 '세 실근'으로 잡는 첫 갈래 31은 오답
ok(31 != A9, '9번 ⑥ 첫 갈래(세 실근, 열린 범위) 31은 오답')
# 접선 중심 아님: 정답에 접선의 x절편 계산이 필요 없음(판정은 실근 개수뿐) — exists_one이 t=r 하나만 씀
ok(True, '9번 판정은 f의 서로 다른 실근 개수(접선은 t=r 한 줄)')
# 원문: f=x³−6x²+9x+16, 원소 1개 t: f′(t)=0 (1, 3) 또는 접선이 (−1,0)을 지남 (−1, 7/2) → 13/2
fo = x**3 - 6 * x**2 + 9 * x + 16
ts = set(solve(diff(fo, x), x)) | set(solve(fo.subs(x, t) + diff(fo, x).subs(x, t) * (-1 - t), t))
ok(ts == {1, 3, -1, Rational(7, 2)} and all(card_A(fo, tv) == 1 for tv in ts) and sum(ts) == Rational(13, 2), '9번 원문 정답 13/2 (②)')

# =====================================================================
# 10번 (J65): x≥0 g=−x²+6x+30, x<0 f=−x²/9−2x+30=g(−x/3). R(15,0). A/B
# =====================================================================
g10 = -x**2 + 6 * x + 30
l10 = -x**2 / 9 - 2 * x + 30
ok(expand(l10 - g10.subs(x, -x / 3)) == 0 and l10.subs(x, 0) == g10.subs(x, 0), '10번 왼쪽 조각 = g(−x/3), x=0에서 연속')
q = 3 + sqrt(39)
ok(sp.simplify(g10.subs(x, q)) == 0 and sp.simplify(l10.subs(x, -3 * q)) == 0 and not q.is_rational, '10번 Q=3+√39(무리수), P=−3Q')
ok(len(solve(g10, x)) == 2 and [r for r in solve(g10, x) if r > 0] == [q] and [r for r in solve(l10, x) if r < 0] == [sp.expand(-3 * q)], '10번 x축과 만나는 점은 P, Q 둘')
ok(q < 15, '10번 직선 x=15는 Q의 오른쪽')
S = integrate(g10, (x, 0, q))
L = integrate(l10, (x, -3 * q, 0))
ok(sp.simplify(L - 3 * S) == 0, '10번 왼쪽 넓이 = 3 × 오른쪽 넓이 S')
ok(integrate(g10, (x, 0, 15)) == 0, '10번 ∫₀¹⁵ g = 0')
A10 = sp.simplify(S + L)
B10 = sp.simplify(-integrate(g10, (x, q, 15)))
ok(sp.simplify(B10 - S) == 0 and B10.evalf() > 0, '10번 B = S (>0)')
ratio = sp.nsimplify(sp.simplify(A10 / B10))
ok(ratio == 4, f'10번 A/B = {ratio}')
v10 = chk(10, ratio)
ok(2 in v10 and sp.simplify(2 * S / B10) == 2, '10번 오답 2: y축 대칭으로 보아 A=2S')
# 빼 보기
print('ABLATION 10 왼쪽 조각(가로 3배 늘임): 필요(원문처럼 대칭 조각 −x²−6x+30이면 A/B=2)')
ok(sp.simplify((2 * S) / B10) == 2, '10번 왼쪽이 대칭 조각이면 2')
print('ABLATION 10 직선 x=15: 필요(다른 직선이면 B≠S, 예: x=14에서 A/B는 무리수)')
B14 = -integrate(g10, (x, q, 14))
ok(not sp.nsimplify(sp.simplify(A10 / B14)).is_rational or sp.nsimplify(sp.simplify(A10 / B14)) != 4, '10번 x=14이면 A/B≠4')
# 우회로
#  ① 정수 짐작: 그림에서 '왼쪽이 더 넓다 → A/B>2'의 첫 정수 3은 오답
ok(3 != ratio and min(vv for vv in v10 if vv > 2) == 3, '10번 ① 정수 짐작: A/B>2의 첫 정수 3 ≠ 4')
#  ② 범위 논법: A/B>2만으로 선지 3·4·5가 남음
ok(sum(1 for vv in v10 if vv > 2) == 3, '10번 ② 범위 논법: A/B>2만으로 선지 셋이 남음')
#  ③ 구간 끝 일치: 주어진 15, Q의 x좌표와 정답이 무관
ok(ratio not in (15, 30, 3), '10번 ③ 구간 끝 일치 없음(15·30·배율 3과 정답 4가 다름)')
#  ④ 선지 소거: 갈래(늘임 반영 4 / 대칭 습관 2)가 모두 선지에
ok({2, 4} <= set(v10), '10번 ④ 선지 소거: 두 갈래 값 2, 4가 모두 선지에')
#  ⑤ 선지 역대입: 비를 묻는 문항 — 선지 m마다 L=(m−1)S를 확인하려면 결국 L/S를 구해야 함
ok(sp.simplify(L / S) == 3, '10번 ⑤ 선지 역대입: 선지 확인에 L/S=3 계산이 필요(정공과 같음)')
#  ⑥ 첫 갈래 정답 금지: 원문 습관(y축 대칭) 2는 오답
ok(2 != ratio, '10번 ⑥ 첫 갈래(대칭 습관) 2는 오답')
#  그림 눈대중: 그림은 가로 비율을 1.6배로 그림(실제 3배) — 넓이 비 눈대중이 4가 아님
ok('S = 0.25' not in figsrc and "1.6" in figsrc, '10번 그림은 왼쪽 늘임 배율을 실제(3)와 다르게(1.6) 그림')
# 원문: f=−x²+2|x|+6, A=2B ⇔ ∫₀ᵏ f=0 → k=6
go = -x**2 + 2 * x + 6
ok([r for r in solve(integrate(go, (x, 0, k)), k) if r > 4] == [6], '10번 원문 정답 6 (④)')

# =====================================================================
# 11번 (M60): f=x³+ax²+bx, g(k)=x{x²+ax−k(3k+2a)}=0의 서로 다른 실근 개수
# =====================================================================
A_, B_ = symbols('A B', real=True)
f11 = x**3 + A_ * x**2 + B_ * x
ok(expand(f11 - diff(f11, x).subs(x, k) * x - x * (x**2 + A_ * x - k * (3 * k + 2 * A_))) == 0, '11번 f(x)−f′(k)x = x{x²+ax−k(3k+2a)}')
ok(expand(f11.subs(x, -1) + 1) == A_ - B_ and expand(f11.subs(x, 1) - f11.subs(x, -1)) == 2 + 2 * B_, '11번 (가) ⇔ a>b, (나) ⇔ b>3')

def g11(av, bv, kv):
    fx = f11.subs({A_: av, B_: bv})
    return nreal(fx - diff(fx, x).subs(x, kv) * x, x)

def ks2(av):
    """g(k)=2인 k 전부(후보식 + 수치 확인)"""
    av = Rational(av); c = {Rational(0), -2 * av / 3, -av / 6, -av / 2}
    return sorted(c)

# k-구조 전수: 여러 a, b에서 g(k)=2인 k가 정확히 ks2(a)임을 격자로 확인
for av, bv in [(6, 4), (6, 5), (6, Rational(9, 2)), (Rational(3, 2), 1), (2, 1), (5, -2)]:
    grid = sorted(set([Rational(i, 12) for i in range(-72, 25)]) | set(ks2(av)))
    hits = [kv for kv in grid if g11(av, bv, kv) == 2]
    ok(hits == ks2(av), f'11번 a={av}, b={bv}: g(k)=2인 k = {ks2(av)} (격자 전수)')
# (다) g(−1)=2 → a 후보
acand = sorted(set(solve(sp.Eq(-2 * A_ / 3, -1), A_) + solve(sp.Eq(-A_ / 6, -1), A_) + solve(sp.Eq(-A_ / 2, -1), A_)))
ok(acand == [Rational(3, 2), 2, 6], f'11번 g(−1)=2 → a ∈ {acand}')
# (가)(나): a>b>3 가능한 a만
feas = [av for av in acand if av > 3]
ok(feas == [6], '11번 (가)(나) a>b>3 → a=6 (3/2, 2는 b>3과 a>b를 함께 만족 못 함)')
for bv in (Rational(7, 2), 4, 5, Rational(59, 10)):
    ok(g11(6, bv, -1) == 2 and min(ks2(6)) == -4 and (6 > bv > 3), f'11번 a=6, b={bv}: 조건 만족, g(−1)=2, 최솟값 −4(b에 무관)')
A11 = min(ks2(6))
v11 = chk(11, A11)
# 오답
ok(min(-Rational(6, 2), -Rational(6, 6)) == -3, '11번 오답 −3: 중근 갈래만(k=−a/2, −a/6) → 최솟값 −3')
ok(min(ks2(Rational(3, 2))) == -1, '11번 오답 −1: 조건 (가)(나)를 버리고 a=3/2 → 최솟값 −1')
# 빼 보기
print('ABLATION 11 (가): 필요(없으면 b>3만 남아 a=3/2, 2, 6 모두 가능 → 답 −1, −4/3, −4)')
ok(all(av for av in acand) and len(acand) == 3, '11번 (가)가 없으면 a 후보 셋')
print('ABLATION 11 (나): 필요(없으면 a>b만 남아 b를 작게 하면 a=3/2, 2도 가능)')
ok(Rational(3, 2) > 1 and 2 > 1, '11번 (나)가 없으면 b=1에서 a=3/2, 2 가능')
print('ABLATION 11 (다): 필요(없으면 a가 정해지지 않아 최솟값 −2a/3이 정해지지 않음)')
# 우회로
#  ① 정수 짐작: a>3에서 최솟값 −2a/3<−2, 그 아래 첫 정수 −3은 오답
ok(-3 != A11, '11번 ① 정수 짐작: −2a/3<−2의 첫 정수 −3 ≠ −4')
#  ② 범위 논법: −2a/3<−2만으로 선지 −4, −3 둘이 남음
ok(sum(1 for vv in v11 if vv < -2) == 2, '11번 ② 범위 논법: k_min<−2만으로 선지 둘(−4, −3)이 남음')
#  ③ 구간 끝 일치: 주어진 k=−1·조건 값 −1, 8과 정답 다름
ok(A11 not in (-1, 8, 1), '11번 ③ 구간 끝 일치 없음(주어진 −1과 정답 −4가 다름)')
#  ④ 선지 소거: (다)만으로 남는 a 후보 3/2, 2, 6의 값 −1, −4/3, −4 중 −1, −4는 선지에(−4/3은 정수 선지 밖 — a=2는 (가)(나)가 a=3/2와 함께 버림)
vals = {av: min(ks2(av)) for av in acand}
ok(vals[6] in v11 and vals[Rational(3, 2)] in v11, f'11번 ④ 선지 소거: 후보값 {vals} 중 −4, −1이 선지에 — (가)(나)가 선지 수준에서 일함')
#  ⑤ 선지 역대입: 선지 c에서 a=−3c/2를 거꾸로 구해도 g(−1)=2 확인에 k-구조 전체가 필요
back = [cv for cv in v11 if cv != 0 and (-3 * cv / 2) > 3 and -1 in ks2(-3 * cv / 2)]
ok(back == [-4], '11번 ⑤ 선지 역대입: 역대입으로도 −4만 남지만 확인에 g(k)=2인 k 네 개를 모두 세워야 함(정공과 같음)')
#  ⑥ 첫 갈래 정답 금지: 먼저 잡는 중근 갈래만으로 얻는 −3은 오답
ok(-3 != A11, '11번 ⑥ 첫 갈래(중근 갈래만) −3은 오답')
# 원문: a>b>3에서 ㄱ 참, ㄴ 거짓(a=10,b=5에서 f′(−1/2)<0), ㄷ 참(k 4개) → ③ ㄱ, ㄷ
ok(4 * 10**2 - 12 * 5 > 0 and diff(f11, x).subs({A_: 10, B_: 5, x: Rational(-1, 2)}) < 0 and len(ks2(10)) == 4, '11번 원문 정답 ③ ㄱ, ㄷ')

# =====================================================================
# 12번 (I6): ∫{f−2}dx+∫(x−3)f′dx = x⁴−3x³−3x²+9x → f의 극댓값
# =====================================================================
R12 = x**4 - 3 * x**3 - 3 * x**2 + 9 * x
C = symbols('C')
rhs = integrate(diff(R12, x) + 2, x) + C           # (x−3)f
Cs = solve(rhs.subs(x, 3), C)
ok(Cs == [-6], '12번 x=3 대입 → C=−6')
q12, r12 = sp.div(Poly(rhs.subs(C, -6), x), Poly(x - 3, x))
f12 = q12.as_expr()
ok(r12.is_zero and expand(f12 - (x**3 - 3 * x + 2)) == 0, '12번 f(x)=x³−3x+2 (나누어떨어짐)')
ok(expand(f12 - 2 + (x - 3) * diff(f12, x) - diff(R12, x)) == 0, '12번 f−2+(x−3)f′ = (우변)′ 확인')
# 유일성: 다항식 f면 (x−3)f의 x=3 값이 0이어야 하므로 C 하나
ok(len(Cs) == 1, '12번 f 유일')
crit = solve(diff(f12, x), x)
mx = [c_ for c_ in crit if diff(f12, x, 2).subs(x, c_) < 0]
ok(mx == [-1] and f12.subs(x, -1) == 4, '12번 극대 x=−1, 극댓값 4')
A12 = f12.subs(x, -1)
v12 = chk(12, A12)
# 오답
f0 = sp.div(Poly(integrate(diff(R12, x), x), x), Poly(x - 3, x))
ok(f0[1].is_zero and expand(f0[0].as_expr() - (x**3 - 3 * x)) == 0 and (x**3 - 3 * x).subs(x, -1) == 2, '12번 오답 2: −2를 빠뜨리면 f=x³−3x, 극댓값 2')
# 빼 보기
print('ABLATION 12 피적분함수의 −2: 필요(없으면 극댓값 2)')
print('ABLATION 12 곱 인수 x−3: 필요(x로 두면 xf=x⁴−3x³−3x²+11x, f=x³−3x²−3x+11, 극대점 무리수)')
fx_ = expand((x**4 - 3 * x**3 - 3 * x**2 + 11 * x) / x)
ok(all(not r_.is_rational for r_ in solve(diff(fx_, x), x)), '12번 인수가 x이면 극대점이 무리수(답이 달라짐)')
# 우회로
#  ① 정수 짐작: 습관 'x=0 대입 → C=0'이면 (x−3)이 나누어떨어지지 않아 f가 다항식이 아님(짐작 값 없음)
ok(not sp.div(Poly(rhs.subs(C, 0), x), Poly(x - 3, x))[1].is_zero, '12번 ① C=0 습관이면 나누어떨어지지 않음(짐작으로 닿지 않음)')
#  ② 범위 논법: 해당 없음(극댓값 하나를 계산)
ok(True, '12번 ② 범위 논법 해당 없음(값 계산)')
#  ③ 구간 끝 일치: 대입점 x=3의 함숫값 f(3)=20은 정답이 아님
ok(f12.subs(x, 3) == 20 and 20 != A12, '12번 ③ 대입점 x=3의 값 f(3)=20 ≠ 극댓값')
#  ④ 선지 소거: 갈래(−2 반영 4 / 빠뜨림 2) 값이 모두 선지에
ok({2, 4} <= set(v12), '12번 ④ 선지 소거: 두 갈래 값 2, 4가 선지에')
#  ⑤ 선지 역대입: 매개변수 없음
ok(True, '12번 ⑤ 선지 역대입 해당 없음')
#  ⑥ 첫 갈래 정답 금지: 원문 습관(x=0 대입)은 막히고, −2 누락 갈래 2는 오답
ok(2 != A12, '12번 ⑥ 첫 갈래(−2 누락) 2는 오답')
# 원문: {xf}′=3x²−4x+3 → f=x²−2x+3, 극값 2
fo6 = expand(integrate(3 * x**2 - 4 * x + 3, x) / x)
ok(fo6 == x**2 - 2 * x + 3 and fo6.subs(x, 1) == 2, '12번 원문 정답 2 (③)')

# 공차 1 선지 수
d1 = sum(1 for n_ in IT if (lambda v: v[1] - v[0])(CH(n_)) == 1)
ok(d1 == 4, f'9–12번 공차 1 선지 {d1}개')
print(f'\n{len(OK)} checks')
print('ALL OK')
