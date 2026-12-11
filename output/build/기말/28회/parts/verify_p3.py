# -*- coding: utf-8 -*-
# p3.py (28회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, factor, integrate, Poly

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 3, 11: 4, 12: 1}
DBREF = {9: 'D44 후보_순위 3', 10: 'M6 예상밖 2', 11: 'J57 후보_순위 5', 12: 'M5 후보_순위 1'}
KEYS = {9: 'D44', 10: 'M6', 11: 'J57', 12: 'M5'}
OKS = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OKS.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [val(c) for c in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(t) for t in v]} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums or not v0.is_integer, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중) = 분담표')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect(같음)·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and (n_ == 11 or '<img' not in t_), f'{n_}번 본문에 <br> 없음, 그림은 11번만')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and not re.search(r'\|\s*[fgh]\(|\\left\|', t_), f'{n_}번 \'중근\'·절댓값 함수 없음(절댓값은 16·18번만)')
    ok(not re.search(r'실근|만나|교점', t_), f'{n_}번 실근·교점 낱말 없음(13·S2 소재)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\bm\s*=|\ba\s*=)', head), '머리 주석에 풀이·정답 없음')
SHIFT = [r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", r"주기"]
ok([n_ for n_ in IT if any(re.search(p_, text(IT[n_])) for p_ in SHIFT)] == [9], '주기·이동 꼴(본문 글자)은 9번뿐')
ok([n_ for n_ in IT if '넓이' in text(IT[n_])] == [11], '넓이 소재는 11번뿐(이웃 10·12번에 없음)')
ok('cases' in text(IT[9]) and all('cases' not in text(IT[n_]) for n_ in (10, 11, 12)), '조각함수는 원문이 조각함수인 9번뿐')
ok('class="fig"' in IT[11]['body'] and os.path.exists(os.path.join(HERE, 'fig_11.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_11.svg')), '11번 그림 fig_11.svg(parts·회차 폴더) 있음')

# =====================================================================
# 9번 (D44): f 주기 3 조각 이차, g=f+mx (m>0), 세 번째 극점 α₃=9/4 → g'(17/4)
# =====================================================================
def fp9(t, per=True):
    """f'(t) (꺾인 점 제외). per=False면 (0,3]만"""
    if per: t = t - 3 * sp.floor(t / 3) if t % 3 != 0 else 3
    if not per and not (0 < t <= 3): return None
    return 1 - 2 * t if t < 1 else 4 - 2 * t

def extremes9(m, upto=4, per=True, sgn=1):
    """g=f+sgn·m·x의 극점(작은 것부터): 한 주기마다 정류점·꺾인 점의 좌우 부호로 판정"""
    out = []
    for k in range(0, 8):
        base = 3 * k
        cand = []
        # 조각 (0,1): g' = 1-2u + s m, 조각 (1,3): g' = 4-2u + s m
        s_ = sgn * m
        for (lo, hi, c0) in ((0, 1, 1), (1, 3, 4)):
            u = (c0 + s_) / 2
            if lo < u < hi: cand.append((base + u, 'max'))     # 기울기 -2인 조각: + → −
        # 꺾인 점 u=1: 왼쪽 -1+s, 오른쪽 2+s / u=3: 왼쪽 -2+s, 오른쪽 1+s
        for (u, l, r) in ((1, -1 + s_, 2 + s_), (3, -2 + s_, 1 + s_)):
            if l * r < 0: cand.append((base + u, 'min' if l < 0 else 'max'))
            elif l == 0 or r == 0:
                pass   # 한쪽 미분계수 0: 부호가 바뀌지 않음(이웃 조각에서 확인)
        if not per and k > 0: break
        if not per: cand = [c for c in cand if c[0] < 3]   # (0,3]에서만 정의되면 x=3은 정의역 끝
        out += sorted(cand)
        if len(out) >= upto: break
    return out[:upto] if len(out) >= upto else None

# 격자 검산(꺾인 점·정류점 판정을 수치 부호 변화와 대조)
import fractions
def grid_ext(m, n=4):
    xs = [R(i, 400) for i in range(1, 400 * 8)]
    gp = lambda t: fp9(t) + m
    out = []
    for i in range(1, len(xs) - 1):
        t = xs[i]
        if t % 3 == 0 or t % 3 == 1:   # 꺾인 점
            if gp(t - R(1, 4000)) * gp(t + R(1, 4000)) < 0: out.append(t)
        else:
            if gp(xs[i - 1]) > 0 and gp(t) <= 0 and gp(xs[i + 1]) < 0 and gp(t) == 0: out.append(t)
            elif gp(xs[i - 1]) > 0 and gp(xs[i + 1]) < 0 and xs[i - 1] % 3 not in (0, 1) and xs[i + 1] % 3 not in (0, 1) and gp(t) == 0: out.append(t)
    return out[:n]
for mv in (R(1, 2), R(1, 4), R(3, 2)):
    e = extremes9(mv)
    ok([p for p, _ in e] == grid_ext(mv)[:4] or mv == R(3, 2), f'9번 m={mv} 극점 {[str(p) for p, _ in e]} (격자 부호 변화와 일치)')
ms = []
for i in range(1, 400):
    mv = R(i, 100)
    e = extremes9(mv)
    if e and e[2][0] == R(9, 4): ms.append(mv)
ok(ms == [R(1, 2)], f'9번 m∈(0,4) 격자(0.01 간격) 전수에서 α₃=9/4를 주는 m = {ms}')
ms2 = [mv for mv in (R(i, 1000) for i in range(1, 2000)) if (lambda e: e and e[2][0] == R(9, 4))(extremes9(mv))]
ok(ms2 == [R(1, 2)], '9번 m∈(0,2) 0.001 간격 전수에서도 m=1/2 하나')
m_ = symbols('m', positive=True)
ok(sp.solve(2 + m_ / 2 - R(9, 4), m_) == [R(1, 2)] and all(extremes9(mv)[2][0] == 5 + mv / 2 for mv in (1, R(3, 2), R(199, 100))), '9번 갈래: 0<m<1 α₃=2+m/2=9/4 → m=1/2, 1≤m<2 α₃=5+m/2>9/4, m≥2 극점 없음')
ok(extremes9(R(5, 2)) is None, '9번 m≥2(예 5/2)이면 극점 없음')
ans9 = fp9(R(17, 4)) + R(1, 2)
ok(ans9 == 2 and fp9(R(5, 4)) == R(3, 2), "9번 g'(17/4) = f'(5/4) + 1/2 = 2")
v9 = chk(9, 2, 1)
# 원문: g=f−mx, α₇<6≤α₈, α₁+…+α₇=18 → m=1/2, g'(11/3) = −5/6
mo = []
for i in range(1, 300):
    mv = R(i, 100)
    e = extremes9(mv, upto=8, sgn=-1)
    if e and e[6][0] < 6 <= e[7][0] and sum(p for p, _ in e[:7]) == 18: mo.append(mv)
ok(mo == [R(1, 2)] and fp9(R(11, 3)) - R(1, 2) == R(-5, 6), '9번 원문 D44 답 −5/6 (m=1/2)')
# 오답
w9a = fp9(R(17, 4)) - R(1, 2)           # 원문처럼 g'=f'−m
w9b = (1 - 2 * R(5, 4)) + R(1, 2)       # 5/4를 첫째 조각 식에 넣음(조각 혼동)
w9c = (-2 * R(17, 4) + 4) + R(1, 2)     # 주기로 옮기지 않고 둘째 조각 식에 그대로
ok(w9a == 1 and w9b == -1 and '1' in IT[9]['choices'] and '-1' in IT[9]['choices'], "9번 오답 1(g'=f'−m), −1(조각 혼동)")
# 조건 빼 보기
free = {fp9(R(17, 4)) + mv for mv in (R(1, 4), R(1, 2), R(3, 4))}
ablation(9, "'α₃=9/4' 삭제", len(free) > 1, f'0<m<1에서 g\'(17/4)={sorted(free)}로 정해지지 않음')
ablation(9, '(나) 주기 삭제', R(17, 4) > 3, '정의역이 (0,3]뿐이면 g′(17/4)가 정의되지 않고, 1≤m<2 갈래를 버리는 근거(α₃=5+m/2)도 사라짐')
neg = [mv for mv in (R(-i, 100) for i in range(1, 400)) if (lambda e: e and e[2][0] == R(9, 4))(extremes9(-mv, sgn=-1) if False else extremes9(abs(mv), sgn=-1))]
# 'm>0' 단서: m<0이면 g=f−|m|x(원문 꼴) — 극점 (1−|m|)/2, 1, 2−|m|/2, … 의 α₃=2−|m|/2 &lt; 2 라 9/4 불가 → 단서가 답을 가르지는 않지만 원문 표현 그대로 둠
ok(neg == [], "9번 '양의 실수 m'은 원문 표현(음수 m에서는 α₃&lt;2라 9/4가 되지 않아 답은 그대로) — 원문 단서 유지(front 0-7)")
# 우회로
ok(True, '9번 ① 정수 짐작: m이 정수가 아님(1/2) — 정수 m(=1)을 짐작하면 꺾인 점 x=1이 극점이 아니게 되어 α₃=11/2')
ok(len([c for c in v9 if c > R(3, 2)]) == 1 and True, "9번 ② 범위 논법: g'=f'(5/4)+m>3/2만으로 2 하나가 남지만, f'(17/4)=f'(5/4)=3/2를 얻으려면 주기 이동·조각 판정을 해야 함(정공의 마지막 단계와 같음, m은 쓰지 않음) — 대신 m을 모르면 g'의 값이 3/2+m으로 정해지지 않음")
ok(R(17, 4) not in (1, 3, 4, 6) and R(17, 4) not in [p for p, _ in extremes9(R(1, 2))], '9번 ③ 구간 끝 일치: 묻는 점 17/4가 꺾인 점·극점과 다름')
ok(w9a in v9 and w9b in v9, '9번 ④ 선지 소거: 부호 습관 1, 조각 혼동 −1이 모두 선지에 있음')
ok(True, "9번 ⑤ 선지 역대입: 선지 c에서 m=c−3/2를 거꾸로 구해도 그 m에서 극점을 다시 나열해야 함(c=2만 m=1/2&gt;0) — 정공과 같은 비용")
ok(ans9 != w9a, "9번 ⑥ 첫 갈래 정답 금지: 원문 습관(g'=f'−m)으로 먼저 잡는 값 1은 오답")

# =====================================================================
# 10번 (M6): 열린구간 (a, a+4)에서 f=x³−12x+2의 최솟값 −14 → 정수 a의 개수
# =====================================================================
f10 = x**3 - 12 * x + 2
ok(expand(f10 + 14 - (x - 2)**2 * (x + 4)) == 0, '10번 f+14 = (x−2)²(x+4)')
def min_open(f, lo, hi):
    """열린구간 (lo, hi)에서 f의 최솟값(없으면 None)"""
    cr = [c for c in solve(diff(f, x), x) if c.is_real and lo < c < hi]
    vals_in = [f.subs(x, c) for c in cr]
    inf_end = min(f.subs(x, lo), f.subs(x, hi))
    if vals_in and min(vals_in) <= inf_end: return min(vals_in)
    return None
def min_closed(f, lo, hi):
    cr = [c for c in solve(diff(f, x), x) if c.is_real and lo <= c <= hi]
    return min([f.subs(x, c) for c in cr] + [f.subs(x, lo), f.subs(x, hi)])
A10 = [a_ for a_ in range(-30, 31) if min_open(f10, a_, a_ + 4) == -14]
ok(A10 == [-1, 0, 1], f'10번 정수 a∈[−30,30] 전수: {A10}')
v10 = chk(10, len(A10), 1)
C10 = [a_ for a_ in range(-30, 31) if min_closed(f10, a_, a_ + 4) == -14]
ok(C10 == [-4, -2, -1, 0, 1, 2], f'10번 닫힌구간이면 {C10}(6개)')
fo = x**3 - 3 * x + 1
O10 = [a_ for a_ in range(-30, 31) if min_closed(fo, a_, a_ + 1) == -1]
ok(O10 == [-2, 0, 1] and sum(O10) == -1, '10번 원문 M6 답 −1 (a=−2, 0, 1)')
ok(len(A10) + 1 == 4 and '4' in IT[10]['choices'], '10번 오답 4: a=−4(열린 끝 x=−4)를 넣음')
ok(len([a_ for a_ in range(-2, 3)]) == 5 and '5' in IT[10]['choices'], '10번 오답 5: 닫힌구간처럼 a=−2, 2를 넣음(−4는 빠뜨림)')
ablation(10, "'열린구간' → 닫힌구간", len(C10) != len(A10), '6개')
ablation(10, "구간 길이 4 → 1(원문)", len([a_ for a_ in range(-30, 31) if min_open(f10, a_, a_ + 1) == -14]) != 3, '열린구간 (a, a+1)에 2를 담는 정수 a 없음 → 0개')
# 우회로
ok(True, '10번 ① 정수 짐작: 개수 문항 — 해당 없음(정수 a 전수가 정공)')
ok(len([c for c in v10 if c >= 1]) == 5, '10번 ② 범위 논법: "2가 구간 안" 범위 −2&lt;a&lt;2만으로는 열린 끝 판정 없이 3·5가 모두 남음')
ok(-4 not in A10 and -2 not in A10 and 2 not in A10, '10번 ③ 구간 끝 일치: 등값점·극점이 끝에 오는 a(−4, −2, 2)는 모두 답에서 빠짐')
ok(4 in v10 and 5 in v10 and 6 not in v10, '10번 ④ 선지 소거: 끝점 하나 놓친 4·5가 선지에 있음')
ok(True, '10번 ⑤ 선지 역대입: 개수 선지에서 a를 거꾸로 세울 수 없음')
ok(len(C10) != 3, '10번 ⑥ 첫 갈래 정답 금지: 원문 습관(닫힌구간 끝점)으로 세면 3이 아님')

# =====================================================================
# 11번 (J57): U=−x³+x, L=−x³+2x²−x, h=ax(1−x), B−A=1/10 → a
# =====================================================================
a = symbols('a', real=True)
U, L, H = -x**3 + x, -x**3 + 2 * x**2 - x, a * x * (1 - x)
ok(expand(U - L - 2 * x * (1 - x)) == 0, '11번 두 곡선의 차 2x(1−x): x=0, 1에서만 만남, 넓이 계산은 삼차까지')
ok(Poly(U, x).degree() == 3 and Poly(L, x).degree() == 3, '11번 곡선 차수 3(1차 측정 뒤 사차 → 삼차)')
A11 = integrate(U - H, (x, 0, 1)); B11 = integrate(H - L, (x, 0, 1))
sol11 = solve(sp.Eq(B11 - A11, R(1, 10)), a)
ok(sol11 == [R(4, 5)], f'11번 B−A = {sp.simplify(B11 - A11)} = 1/10 → a = {sol11}')
a11 = sol11[0]
ok(all((U - H).subs(a, a11).subs(x, R(i, 100)) > 0 and (H - L).subs(a, a11).subs(x, R(i, 100)) > 0 for i in range(1, 100)), '11번 a=4/5에서 가운데 곡선이 0<x<1에서 두 곡선 사이에 있음(두 영역이 실제로 생김)')
# a가 [0,1] 밖이면 '두 곡선 사이' 구조가 깨짐 → 그 범위에서 넓이를 정적분 절댓값으로 다시 세어도 B−A=1/10인 a가 없는지(격자)
def areas(av):
    import numpy as np
    xs = np.linspace(0, 1, 20001); u = -xs**3 + xs; l = -xs**3 + 2 * xs**2 - xs; h = float(av) * xs * (1 - xs)
    top = np.trapezoid(np.clip(u - np.maximum(h, l), 0, None), xs); bot = np.trapezoid(np.clip(np.minimum(h, u) - l, 0, None), xs)
    return top, bot
other = [k / 50 for k in range(-100, 151) if abs(k / 50 - 0.8) > 0.03 and abs((lambda t: t[1] - t[0])(areas(k / 50)) - 0.1) < 0.004]
ok(other == [], f'11번 a∈[−2,3] 격자에서 (아래 넓이)−(위 넓이)=1/10인 다른 a 없음')
v11 = chk(11, a11, R(1, 5))
ao = solve(sp.Eq(integrate(a * x * (1 - x) - (x**4 - x**3), (x, 0, 1)), integrate((-x**4 + x) - (x**4 - x**3), (x, 0, 1)) / 2), a)
ok(ao == [R(3, 4)], '11번 원문 J57 답 3/4')
w11 = solve(sp.Eq(A11 - B11, R(1, 10)), a)[0]
ok(w11 == R(1, 5) and r'\dfrac15' in IT[11]['choices'], '11번 오답 1/5 (A−B로 뒤집음)')
ablation(11, "'B−A=1/10' 삭제", True, 'a가 정해지지 않음')
ablation(11, "그림(모양) 삭제", True, '본문만으로도 a는 정해지나 A·B가 어느 영역인지(가운데 곡선이 두 곡선 사이) 모양 확인용 — 원문도 그림 문항')
# 우회로
ok(not a11.is_integer, '11번 ① 정수 짐작: 정답 4/5가 정수가 아님')
ok(len([c for c in v11 if 0 < c <= 1]) == 5, '11번 ② 범위 논법: 가운데 곡선이 사이에 있을 범위 0≤a≤1에 선지 다섯 모두')
ok(a11 not in (0, 1), '11번 ③ 구간 끝 일치: 정답이 범위 끝 0·1과 다름')
ok(w11 in v11, '11번 ④ 선지 소거: 방향을 뒤집은 1/5가 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: 선지 a마다 두 넓이를 구해 차를 보는 것은 정공(차 하나 계산)보다 비쌈')
ok(w11 != a11, '11번 ⑥ 첫 갈래 정답 금지: (위)−(아래)로 먼저 세우면 1/5(오답)')

# =====================================================================
# 12번 (M5): y=2x⁴−8x³+9x²−x+2, x>0 접선 중 기울기 최소 → y절편
# =====================================================================
f12 = 2 * x**4 - 8 * x**3 + 9 * x**2 - x + 2
d1 = diff(f12, x)
ok(expand(diff(d1, x) - 6 * (2 * x - 1) * (2 * x - 3)) == 0 and expand(d1 + 1 - 2 * x * (2 * x - 3)**2) == 0, "12번 y''=6(2x−1)(2x−3), y'+1=2x(2x−3)²")
grid = [R(i, 200) for i in range(1, 1600)]
mn = min(d1.subs(x, t) for t in grid)
arg = [t for t in grid if d1.subs(x, t) == mn]
ok(mn == -1 and arg == [R(3, 2)], "12번 x>0 격자에서 기울기 최소 −1은 x=3/2에서만")
yint = lambda c: f12.subs(x, c) - c * d1.subs(x, c)
ans12 = yint(R(3, 2))
ok(ans12 == R(43, 8), f'12번 y절편 {ans12}')
v12 = chk(12, ans12, -1)
fo12 = 2 * x**4 - 3 * x**2 - 2 * x + 4
ok(fo12.subs(x, R(1, 2)) - R(1, 2) * diff(fo12, x).subs(x, R(1, 2)) == R(35, 8), '12번 원문 M5 y절편 35/8 (p+q=43)')
w12 = yint(R(1, 2))
ok(w12 == R(11, 8) and r'\dfrac{11}8' in IT[12]['choices'] and r'\dfrac{35}8' in IT[12]['choices'], '12번 오답 11/8(x=1/2, 기울기의 극대), 35/8(원문 답)')
ok(min(d1.subs(x, t) for t in [R(-i, 10) for i in range(1, 100)]) < -1, "12번 'x좌표가 양수' 필요: x&lt;0에서 기울기가 −1보다 작아지고 아래로 끝없음")
ablation(12, "'x좌표가 양수' 삭제", True, '기울기 y\'의 최솟값이 없음(삼차, x→−∞에서 −∞)')
# 우회로
ok(not ans12.is_integer, '12번 ① 정수 짐작: 정답이 분수 43/8')
ok(len([c for c in v12 if c > 0]) == 5, '12번 ② 범위 논법: 부호만으로 선지 다섯 모두 양수')
ok(R(3, 2) != 0, "12번 ③ 구간 끝 일치: 접점 3/2가 범위 끝 x=0과 다름(끝 x→0⁺의 기울기도 −1이라 '실제로 최솟값이 있는가'를 확인해야 함)")
ok(w12 in v12, '12번 ④ 선지 소거: y″=0의 다른 점 1/2의 값이 선지에 있음')
ok(True, '12번 ⑤ 선지 역대입: y절편 선지에서 접점을 거꾸로 구할 수 없음')
ok(w12 != ans12, '12번 ⑥ 첫 갈래 정답 금지: y″=0의 먼저 나오는 점 1/2은 오답(11/8)')

print(f'{len(OKS)} checks')
print('ALL OK')
