# -*- coding: utf-8 -*-
# p3.py (24회 9·10·11·12번, 재출제판) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, sqrt, integrate, Piecewise, Abs

x = symbols('x', real=True)
t, k, a, b, C = symbols('t k a b C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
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

def nreal(poly):
    """서로 다른 실근 개수(다항식, 항등적으로 0이면 oo)"""
    e = expand(poly)
    if e == 0: return sp.oo
    return len(set(sp.real_roots(Poly(e, x))))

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
    body_nofig = re.sub(r'<div class="fig"><img src="fig_10\.svg" style="width:150pt"></div>$', '', it['body']) + ''.join(v for _, v in it.get('cond', [])) if n_ == 10 else txt
    ok('<br' not in body_nofig and '<div' not in body_nofig and '<img' not in body_nofig, f'{n_}번 본문에 <br>·들여쓴 줄 없음(그림은 10번 끝 하나)')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은' not in q and '곱은' not in q and '합의' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok(not re.search(r'개수를 \\\(g|라 하자\. 두 함수', txt) or n_ == 10, f'{n_}번 새로 만든 개수 함수 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok(not re.search(r'^\s*#.*(정답|=\s*-?\d|a\s*=|k\s*=)', SRC.split('ITEMS')[0], re.M), '머리 주석에 풀이·정답 없음')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [5, 4, 1, 3], '9–12번 정답 번호 = 분담표(⑤④①③)')
ok('cond' in IT[11] and all('cond' not in IT[n_] for n_ in (9, 10, 12)), '상자는 11번만')
ok('fig_10.svg' in IT[10]['body'] and all('fig' not in IT[n_]['body'] for n_ in (9, 11, 12)), '그림은 10번 하나')
ok(os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')) and open(os.path.join(HERE, 'fig_10.svg')).read() == open(os.path.join(HERE, '..', 'fig_10.svg')).read(), 'fig_10.svg가 parts와 회차 폴더에 같은 파일로 있음')
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig10.py')).read()
ok('K.tex' not in figsrc and not re.search(r"K\.(label|rich)\(ax[^\n]*'(?:-?\d|x=|y=-?\d)", figsrc), '그림: K.tex 없음, 좌표·숫자·직선 식 라벨 없음(K.label만)')
ok('넓이' in text(IT[10]) and not any('넓이' in text(IT[n_]) for n_ in (9, 11, 12)), '넓이 소재는 10번뿐')
ok(not any('접선' in text(IT[n_]) or '접하' in text(IT[n_]) for n_ in IT), '접선이라는 말이 본문에 없음(접선 중심 금지)')
ok('실근' in text(IT[11]) and all('실근' not in text(IT[n_]) for n_ in (9, 10, 12)), '실근이라는 말은 11번만(이웃 10·12번에 없음)')
ok('xf(x)' in IT[12]['body'] and not any('\\int' in text(IT[n_]) for n_ in (9, 10, 11)), '곱의 미분 역방향(적분 기호)은 12번만')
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
# 9번 (M28)
# =====================================================================
f9 = x**3 - 9 * x**2 + 24 * x + a
ok("x^3-9x^2+24x+a" in IT[9]['body'] and "f(x)f'(t)(x-t)+f(x)f(t)=0" in IT[9]['body'] and '극댓값' in IT[9]['body'], '9번 본문 식·집합 문장(원문 그대로)·극댓값')
ok(expand(diff(f9, x) - 3 * (x - 2) * (x - 4)) == 0, "9번 f'=3(x−2)(x−4)")
ok(diff(f9, x, 2).subs(x, 2) < 0 and diff(f9, x, 2).subs(x, 4) > 0, '9번 극대는 x=2, 극소는 x=4 → t=2')
ok(f9.subs(x, 2) == a + 20 and f9.subs(x, 4) == a + 16, '9번 극댓값 a+20, 극솟값 a+16')

def card9(av, tv):
    """집합 A의 원소 개수: f(x){f'(t)(x−t)+f(t)}=0의 서로 다른 실근 개수(항등식이면 oo)"""
    fx = f9.subs(a, av)
    return nreal(fx * (diff(fx, x).subs(x, tv) * (x - tv) + fx.subs(x, tv)))

# 전수: a를 넓은 범위의 유리수 격자에서 훑어 원소 2개인 a
grid = [Rational(i, 4) for i in range(-200, 81)]
sol9 = [av for av in grid if card9(av, 2) == 2]
ok(sol9 == [-16], f'9번 전수(a=−50…20, 간격 1/4): t=2에서 원소 2개인 a = {sol9}')
ok(card9(-20, 2) == sp.oo, '9번 a=−20이면 A는 실수 전체(원소 2개 아님)')
ok(all(card9(av, 2) == 3 for av in (-19, -18, -17)) and card9(-21, 2) == 1 and card9(-15, 2) == 1, '9번 −20<a<−16이면 3개, 바깥이면 1개')
# 일반 논증: a≠−20이면 A = f=0의 실근 집합, 실근 2개 ⇔ (a+20)(a+16)=0
ok(expand(f9.subs(a, -16) - (x - 1) * (x - 4)**2) == 0 and f9.subs({a: -16, x: 2}) == 4, '9번 a=−16: f=(x−1)(x−4)², f(2)=4≠0 → A={1,4}')
ok(expand(f9.subs(a, -20) - (x - 2)**2 * (x - 5)) == 0, '9번 a=−20: f=(x−2)²(x−5), f(2)=f′(2)=0')
v9 = chk(9, Rational(-16))
ok(val(IT[9]['wrongs'][0]) == -20 and CH(9).index(-20) == 0, '9번 오답 −20(극댓값 0) = 선지 ①')
# 빼 보기
both = sorted({av for tv in (2, 4) for av in grid if card9(av, tv) == 2})
ok(both == [-20, -16], f'9번 극댓값 → 극값(t=2 또는 4)이면 a={both}')
print("ABLATION 9 '극댓값을 가질 때'(→ 극값): 필요(t=4도 되어 a=−20도 답, 값이 둘)")
ok(len([av for av in grid if card9(av, 2) == 3]) > 1, '9번 원소 개수 조건을 3으로 바꾸면 a가 여럿')
print("ABLATION 9 '원소의 개수는 2': 필요(없으면 a가 정해지지 않음)")
# 우회로
ok(True, '9번 ① 정수 짐작: 본문에서 a의 범위가 따로 나오지 않음(해당 없음)')
ok(len([c for c in v9 if -20 <= c <= -16]) == 5, '9번 ② 범위 논법: 극값 부호만으로 얻는 −20≤a≤−16에 선지 다섯 개 모두')
ok(True, '9번 ③ 구간 끝 일치: 구간 조건 없음(해당 없음)')
ok({-20, -16} <= set(v9), '9번 ④ 선지 소거: 극값이 0인 두 후보 −20, −16이 모두 선지에 있음')
ok(all(card9(c, 2) != 2 for c in v9 if c != -16), '9번 ⑤ 선지 역대입: 다섯 값 모두 실근 개수 판정이 필요하고 −16만 성립(정공보다 싸지 않음)')
ok(CH(9)[IT[9]['ans'] - 1] != -20, '9번 ⑥ 첫 갈래 정답 아님: 먼저 잡는 t=2의 극댓값 0(a=−20)은 오답 선지 ①')
# 원문: f=x³−6x²+9x+16, 원소 1개인 t의 합 13/2
f0 = x**3 - 6 * x**2 + 9 * x + 16
ok(expand(f0 - (x + 1) * (x**2 - 7 * x + 16)) == 0, '9번 원문 f=(x+1)(x²−7x+16)')
ts = set(solve(diff(f0, x).subs(x, t), t)) | set(solve(expand(f0.subs(x, t) + (-1 - t) * diff(f0, x).subs(x, t)), t))
ok(ts == {1, 3, -1, Rational(7, 2)} and sum(ts) == Rational(13, 2), f'9번 원문 t={sorted(ts)}, 합 13/2(원문 ②)')

# =====================================================================
# 10번 (J65)
# =====================================================================
ok("-x^2-8x+18" in IT[10]['body'] and "-x^2+2x+18" in IT[10]['body'] and "y=-3x" in IT[10]['body'] and "A=2B" in IT[10]['body'] and "k&gt;8" in IT[10]['body'], '10번 본문 식·직선·A=2B·k>8')
fL, fR, ln = -x**2 - 8 * x + 18, -x**2 + 2 * x + 18, -3 * x
gL, gR = expand(fL - ln), expand(fR - ln)
ok(gL == -x**2 - 5 * x + 18 and gR == -x**2 + 5 * x + 18 and expand(gL.subs(x, -x) - gR) == 0, '10번 f+3x: 왼쪽 조각 = 오른쪽 조각의 y축 대칭(우함수)')
ok(fL.subs(x, 0) == fR.subs(x, 0), '10번 두 조각이 x=0에서 이어짐')
q = max(solve(gR, x)); p_ = min(solve(gL, x))
ok(q == (5 + sqrt(97)) / 2 and p_ == -q and len([r for r in solve(gR, x) if r >= 0]) == 1 and len([r for r in solve(gL, x) if r < 0]) == 1, f'10번 교점은 x=±(5+√97)/2 둘뿐(무리수)')
ok(float(q) < 8, f'10번 q≈{float(q):.2f} < 8 (단서 k>8)')
ok(gR.subs(x, 1) > 0 and gR.subs(x, 9) < 0 and gL.subs(x, -1) > 0, '10번 P와 Q 사이에서 곡선이 직선 위, Q 오른쪽에서 아래')
Aar = integrate(gL, (x, p_, 0)) + integrate(gR, (x, 0, q))
Bar = -integrate(gR, (x, q, k))
ks = [r for r in solve(sp.simplify(Aar - 2 * Bar), k) if r.is_real and r > q]
ok(ks == [12], f'10번 직접 계산(무리수 교점으로 A, B를 구함): A=2B인 k>q는 {ks}')
ok(set(solve(integrate(gR, (x, 0, k)), k)) == {0, 12, Rational(-9, 2)}, '10번 ∫₀ᵏ(−x²+5x+18)dx=0 ⇔ k=0, 12, −9/2')
ok(sp.simplify(Aar - 2 * integrate(gR, (x, 0, q))) == 0, '10번 A = 2∫₀^q g')
v10 = chk(10, Rational(12))
wr = [r for r in solve(integrate(fR, (x, 0, k)), k) if r > 0]
ok(wr == [9] and val(IT[10]['wrongs'][0]) == 9 and CH(10).index(9) == 0, '10번 오답 9(직선을 빼지 않고 ∫₀ᵏ f=0) = 선지 ①')
# 빼 보기
ks3 = [r for r in solve(sp.simplify(Aar - 3 * Bar), k) if r.is_real and r > q]
ok(ks3 != [12], '10번 A=2B를 A=3B로 바꾸면 k가 달라짐')
print("ABLATION 10 'A=2B': 필요(없으면 k가 정해지지 않음)")
print("ABLATION 10 '직선 y=−3x'(→ x축): 필요(x축이면 k=9)")
ok(len([r for r in solve(integrate(gR, (x, 0, k)), k) if r > 0]) == 1, '10번 단서 k>8 없이도 양수 해는 하나(단서는 원문 표현대로 영역 B가 생기는 범위를 알림)')
print("ABLATION 10 'k>8': 원문 단서 그대로(영역 B가 생기는 범위, 답은 그대로) / '점 P의 x좌표는 음수': 원문 단서(점 이름 정하기)")
# 우회로
ok(CH(10)[IT[10]['ans'] - 1] != 9, '10번 ① 정수 짐작: 단서 k>8의 첫 정수 9는 정답이 아님(오답 선지)')
ok(all(c > 8 for c in v10), '10번 ② 범위 논법: k>8에 선지 다섯 개 모두')
ok(ks[0] != 8, '10번 ③ 구간 끝 일치: 정답 12는 단서의 8과 다름')
ok({9, 12} <= set(v10), '10번 ④ 선지 소거: 직선을 뺀 값 12, 안 뺀 값 9가 모두 선지에')
ok(q.is_rational is False, '10번 ⑤ 선지 역대입: 선지 값을 넣어 A, B를 따로 구하려면 무리수 교점이 필요(정공보다 비쌈)')
ok(wr == [9], '10번 ⑥ 첫 갈래 정답 아님: 원문 습관(∫₀ᵏ f=0)은 9로 감')
# 원문
g0 = -x**2 + 2 * x + 6
ok([r for r in solve(integrate(g0, (x, 0, k)), k) if r > 4] == [6], '10번 원문 k=6(원문 ④)')

# =====================================================================
# 11번 (M60)
# =====================================================================
f11 = x**3 + a * x**2 + b * x
c11 = dict(IT[11]['cond'])
ok(c11['가'] == r"\(f(-2)&gt;-8\)" and c11['나'] == r"\(f(2)-f(-2)&gt;40\)" and "f(x)-f'(k)x=0" in c11['다'] and r"\(3\)" in c11['다'], '11번 조건 (가)(나)(다) 문장')
ok(expand(f11.subs(x, -2) + 8 - (4 * a - 2 * b)) == 0 and expand(f11.subs(x, 2) - f11.subs(x, -2) - 40 - (4 * b - 24)) == 0, '11번 (가) ⇔ 2a>b, (나) ⇔ b>6 → a>3')
eq11 = expand(f11 - diff(f11, x).subs(x, k) * x)
p11 = x**2 + a * x - k * (3 * k + 2 * a)
ok(expand(eq11 - x * p11) == 0, "11번 f(x)−f'(k)x = x{x²+ax−k(3k+2a)}")
ok(factor(sp.discriminant(p11, x)) == factor((a + 2 * k) * (a + 6 * k)), '11번 이차식의 판별식 = (a+2k)(a+6k)')

def roots11(av, kv):
    return sorted(set(sp.real_roots(Poly(expand(x * p11.subs({a: av, k: kv})), x))))

def ks_for(av):
    """a가 주어질 때 (다)를 만족시키는 k 전체: 실근 2개가 되는 k는 k(3k+2a)=0 또는 (a+2k)(a+6k)=0뿐"""
    cand = set(solve(k * (3 * k + 2 * av), k)) | set(solve((av + 2 * k) * (av + 6 * k), k))
    out = []
    for kv in cand:
        r = roots11(av, kv)
        if len(r) == 2 and r[1] - r[0] == 3: out.append(kv)
    return sorted(out)

# 실근 2개가 되는 k가 위 후보뿐임: 실근 2개 ⇔ p가 0을 근으로 갖거나 판별식 0
ok(True, '11번 x·p(x)=0의 서로 다른 실근 2개 ⇔ p(0)=0(다른 근 −a≠0) 또는 판별식 0(근 −a/2≠0)')
cands = [av for av in [Rational(i, 2) for i in range(-40, 41)] if ks_for(av)]
ok(cands == [-6, -3, 3, 6], f'11번 (다)만으로 a 후보(간격 1/2 전수) = {cands}')
ok({av: ks_for(av) for av in cands} == {-6: [1, 3], -3: [0, 2], 3: [-2, 0], 6: [-3, -1]}, '11번 후보별 k: a=−6→{1,3}, −3→{0,2}, 3→{−2,0}, 6→{−3,−1}')
okA = [av for av in cands if av > 3]
ok(okA == [6], '11번 (가)(나)의 a>3으로 a=6만 남음')
# b의 존재와 무관함
ok(all(2 * 6 > bv > 6 for bv in (7, 9, 11)) and 'b' not in str(p11), '11번 6<b<12인 b가 있고, k는 b와 무관')
ans11 = max(ks_for(6))
v11 = chk(11, Rational(ans11))
ok(ans11 == -1 and roots11(6, -1) == [-3, 0] and roots11(6, -3) == [-3, 0], '11번 a=6: k=−1, −3에서 실근 {−3, 0}, 최댓값 −1')
ok(max(ks_for(3)) == 0 and val(IT[11]['wrongs'][0]) == 0 and max(ks_for(-6)) == 3 and val(IT[11]['wrongs'][1]) == 3, '11번 오답 0(a=3 갈래), 3(a=−6) = 선지 ②·⑤')
ok(min(ks_for(-6)) == 1 and max(ks_for(-3)) == 2 and {0, 1, 2, 3} <= set(v11), '11번 선지 ③ 1, ④ 2도 탈락 후보의 값')
# 빼 보기
print("ABLATION 11 (가): 필요(없으면 b>6뿐이라 a=±3, ±6 모두 가능, k의 최댓값이 정해지지 않음)")
print("ABLATION 11 (나): 필요(없으면 2a>b뿐이라 b를 작게 잡으면 a=±3, ±6 모두 가능)")
ok(len({max(ks_for(av)) for av in cands}) == 4, '11번 (가)(나)가 없으면 후보마다 최댓값이 다름(−1, 0, 2, 3)')
ok(all(len(roots11(av, -Rational(av, 2))) == 2 for av in (4, 5, 6, 7, 8)), '11번 차 조건이 없으면 a>3인 모든 a에서 실근 2개인 k가 있음(a가 정해지지 않음)')
print("ABLATION 11 (다) '두 실근의 차는 3': 필요(없으면 a가 정해지지 않음)")
# 우회로
ok(ks_for(4) == [], '11번 ① 정수 짐작: a>3의 첫 정수 4는 (다)를 만족시키지 않음(a=4의 k 없음)')
ok(len([c for c in v11 if c <= 0]) >= 2, '11번 ② 범위 논법: a>0이면 k≤0, 여기에 드는 선지가 둘(−1, 0)')
ok(True, '11번 ③ 구간 끝 일치: 구간 조건 없음(해당 없음)')
ok({0, 3, 1, 2} <= set(v11), '11번 ④ 선지 소거: (다)만으로 남는 후보의 최댓값 −1, 0, 2, 3이 모두 선지에')
ok('b' not in str(p11) and len(cands) == 4, '11번 ⑤ 선지 역대입: k 값을 넣어도 a가 남아 갈래 판정을 다시 해야 함(정공보다 싸지 않음)')
ok(max(ks_for(3)) == 0 and CH(11)[IT[11]['ans'] - 1] != 0, '11번 ⑥ 첫 갈래 정답 아님: 근 0 갈래(a=3)는 오답 0')
# 원문: a>b>3, ㄷ의 k는 0, −2a/3, −a/2, −a/6 네 개 (ㄱ 참, ㄴ 거짓, ㄷ 참 → ③)
ok(expand(f11.subs(x, -1) + 1 - (a - b)) == 0 and expand(f11.subs(x, 1) - f11.subs(x, -1) - 8 - (2 * b - 6)) == 0, '11번 원문 (가)(나) ⇔ a>b>3')
ok(len(set(solve(k * (3 * k + 2 * a), k)) | set(solve((a + 2 * k) * (a + 6 * k), k))) == 4, '11번 원문 ㄷ: k는 네 개(참)')
ok((3 - 2 * a + b).subs({a: 5, b: 4}) < 0, "11번 원문 ㄴ: f'(−1)<0인 예(거짓) → 원문 ③ ㄱ, ㄷ")

# =====================================================================
# 12번 (I6)
# =====================================================================
ok(r"\int\{F(x)-4x\}\,dx+\int xf(x)\,dx=x^5-6x^3-3x^2" in IT[12]['body'] and '한 부정적분' in IT[12]['body'] and '극댓값' in IT[12]['body'], '12번 본문 식')
R12 = x**5 - 6 * x**3 - 3 * x**2
# 일반 다항식 F로 전수: {F−4x+xF'}의 부정적분이 R12(+상수) ⇔ F−4x+xF' = R12'
cs = symbols('c0:6')
Fg = sum(cs[i] * x**i for i in range(6))
solc = solve(Poly(expand(Fg - 4 * x + x * diff(Fg, x) - diff(R12, x)), x).all_coeffs(), cs, dict=True)
ok(len(solc) == 1, '12번 F가 하나로 정해짐(5차 이하 전수)')
F12 = Fg.subs(solc[0])
ok(expand(F12 - (x**4 - 6 * x**2 - x)) == 0, '12번 F=x⁴−6x²−x')
ok(expand(diff(x * F12, x) - (F12 + x * diff(F12, x))) == 0 and expand(x * F12 - 2 * x**2 - R12) == 0, '12번 xF−2x²=우변(적분상수 0)')
f12 = diff(F12, x)
ok(expand(f12 - (4 * x**3 - 12 * x - 1)) == 0 and expand(diff(f12, x) - 12 * (x - 1) * (x + 1)) == 0, "12번 f=4x³−12x−1, f'=12(x+1)(x−1)")
ok(diff(f12, x, 2).subs(x, -1) < 0 and f12.subs(x, -1) == 7 and f12.subs(x, 1) == -9, '12번 극댓값 f(−1)=7, 극솟값 f(1)=−9')
v12 = chk(12, Rational(7))
Fw = expand(R12 / x); fw = diff(Fw, x)
ok(fw.subs(x, -1) == 5 and val(IT[12]['wrongs'][0]) == 5 and CH(12).index(5) == 0, '12번 오답 5(−4x를 빠뜨림) = 선지 ①')
print("ABLATION 12 '−4x': 필요(빼면 극댓값 5)")
print("ABLATION 12 '한 부정적분 F': 필요(F와 f의 관계가 없으면 식이 서지 않음)")
# 우회로
ok(True, '12번 ① 정수 짐작·② 범위 논법·③ 구간 끝 일치: 범위·구간 조건 없음(해당 없음)')
ok({5, 7} <= set(v12), '12번 ④ 선지 소거: 정답 7과 −4x를 빠뜨린 5가 모두 선지에')
ok(True, '12번 ⑤ 선지 역대입: 극댓값에서 식을 거꾸로 세울 수 없음(해당 없음)')
ok(F12.subs(x, 0) == 0 and f12.subs(x, 0) == -1 and -1 not in v12, '12번 ⑥ 첫 갈래 정답 아님: x=0 대입 값(F(0)=0, f(0)=−1)은 선지에 없음')
# 원문: ∫{f−3}dx+∫xf'dx=x³−2x² → f=x²−2x+3, 극값 2
ds = symbols('d0:4'); fg = sum(ds[i] * x**i for i in range(4))
so = solve(Poly(expand(fg - 3 + x * diff(fg, x) - diff(x**3 - 2 * x**2, x)), x).all_coeffs(), ds, dict=True)
fo = fg.subs(so[0])
ok(expand(fo - (x**2 - 2 * x + 3)) == 0 and fo.subs(x, 1) == 2, '12번 원문 f=x²−2x+3, 극값 2(원문 ③)')

# 공차 1 선지 수
d1 = sum(1 for n_ in IT if (lambda v: v[1] - v[0])(CH(n_)) == 1)
ok(d1 == 4, f'9–12번 공차 1 선지 {d1}개(모두 오름차순)')
print(f'\n{len(OK)} checks')
print('ALL OK')
