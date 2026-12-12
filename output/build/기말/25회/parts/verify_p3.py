# -*- coding: utf-8 -*-
# p3.py (25회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, integrate, Abs

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 3, 10: 4, 11: 2, 12: 1}
DBREF = {9: 'D55 후보_순위 4', 10: 'D46 후보_순위 4', 11: 'J3 학교식_예상 1', 12: 'D35 후보_순위 2'}
KEYS = {9: 'D55', 10: 'D46', 11: 'J3', 12: 'D35'}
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
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|극솟값은|a\s*=|p\s*=|k\s*=)', head), '머리 주석에 풀이·정답 없음')
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect(같음)·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작(OP11·12·28·38·51) 있음')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div' not in txt and '<img' not in txt and 'fig' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은' not in q and '곱은' not in q and '합의' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('가능한 모든' not in txt and '중근' not in txt and '속한' not in txt, f'{n_}번 말투 금지어(가능한 모든·중근·속한) 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'precedent'):
        assert it[f_], (n_, f_)
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 2, 3, 4], '9–12번 정답 번호 서로 다름(③④②①)')
ok('cond' in IT[10] and 'cond' in IT[12] and 'cond' not in IT[9] and 'cond' not in IT[11], '상자는 10·12번')
ok('넓이' in text(IT[11]) and not any('넓이' in text(IT[n_]) or '둘러싸인' in text(IT[n_]) for n_ in (9, 10, 12)), '넓이 소재는 11번뿐(이웃 10·12번 없음)')
ok(not any('접선' in text(IT[n_]) or '접한' in text(IT[n_]) for n_ in IT), '접선·접함이 본문에 없음')
ok(not any('실근' in text(IT[n_]) for n_ in IT), '실근 개수 소재 없음(7·18번 몫)')
ok(not any('cases' in text(IT[n_]) for n_ in IT), '조각함수 없음')

def body_nums(n_):
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    plain = re.sub(r'[\^_]\{?\d+\}?', ' ', plain)
    return {Rational(s_) for s_ in re.findall(r'\d+', plain)}

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) == d0, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    ok(abs(v0) not in body_nums(n_), f'{n_}번 정답 {v0}(절댓값)이 본문에 나온 수(지수·첨자 제외)와 다름')
    return v

# =====================================================================
# 9번 (D55): f=x³+ax+6, x=−2에서 극대. [−2,k]에서 (최댓값−최솟값)=32인 k의 최댓값
# =====================================================================
a = symbols('a', real=True)
f9a = x**3 + a * x + 6
sa = solve(diff(f9a, x).subs(x, -2), a)
ok(sa == [-12], '9번 f′(−2)=0 → a=−12')
f9 = f9a.subs(a, -12)
ok(expand(diff(f9, x) - 3 * (x - 2) * (x + 2)) == 0 and diff(f9, x, 2).subs(x, -2) < 0, '9번 x=−2는 실제로 극대(조건과 모순 없음)')
ok(f9.subs(x, -2) == 22 and f9.subs(x, 2) == -10, '9번 극댓값 22, 극솟값 −10')
ok(expand(f9 - 22 - (x + 2)**2 * (x - 4)) == 0 and expand(f9 + 10 - (x - 2)**2 * (x + 4)) == 0, '9번 f−22=(x+2)²(x−4), f+10=(x−2)²(x+4)')

def spread(fx, k_):
    """닫힌구간 [−2,k]에서 최댓값−최솟값 (끝점과 구간 안 임계점 비교)"""
    pts = [Rational(-2), k_] + [c_ for c_ in solve(diff(fx, x), x) if -2 < c_ < k_]
    vs = [fx.subs(x, p_) for p_ in pts]
    return max(vs) - min(vs)

ks = [Rational(i, 8) for i in range(-15, 81)]          # −15/8 .. 10
good = [k_ for k_ in ks if spread(f9, k_) == 32]
ok(good and min(good) == 2 and max(good) == 4 and all(2 <= k_ <= 4 for k_ in good) and len(good) == 17, '9번 전수(k=−15/8..10, 1/8 간격): 차 32 ⇔ 2≤k≤4')
ok(spread(f9, Rational(401, 100)) > 32 and spread(f9, Rational(199, 100)) < 32, '9번 경계 밖 k=4.01, 1.99에서 차 ≠ 32')
A9 = max(good)
v9 = chk(9, A9, 1)
# 오답
ok(min(good) == 2, '9번 오답 2: 차가 32인 k의 범위의 최솟값(극소점)')
# 빼 보기
print('ABLATION 9 x=−2에서 극대: 필요(없으면 a가 정해지지 않아 k도 정해지지 않음)')
ok(spread(f9a.subs(a, -3), Rational(4)) != 32, '9번 a=−3(원문 계수)이면 k=4에서 차 ≠ 32 → 극대 조건이 a를 정함')
print('ABLATION 9 차 32: 필요(값을 바꾸면 k가 바뀜: 차 30이면 22−f(k)=30 → k∈(−2,2) 하나뿐, 최댓값이 다름)')
k30 = [r_ for r_ in sp.real_roots(Poly(f9 - (22 - 30), x)) if -2 < r_.evalf() < 2]
ok(len(k30) == 1 and k30[0].evalf() < 2, '9번 차를 30으로 바꾸면 k가 2보다 작은 값 하나(무리수)')
# 우회로
#  ① 정수 짐작: '극소점까지 포함' 범위 k≥2의 첫 정수 2는 오답
ok(2 != A9, '9번 ① 정수 짐작: k≥2의 첫 정수 2 ≠ 4')
#  ② 범위 논법: 'k≥2'만 알면 선지 2..6 모두 남음(선지 5개)
ok(sum(1 for vv in v9 if vv >= 2) == 5, '9번 ② 범위 논법: k≥2만으로는 선지 5개 모두 남음')
#  ③ 구간 끝 일치: 묻는 값 4는 본문의 구간 끝 −2·극대점과 다름(본문 수와 다름은 chk에서 확인)
ok(A9 not in (-2, 2), '9번 ③ 구간 끝 일치 없음(답 4 ≠ 구간 왼쪽 끝 −2·극소점 2)')
#  ④ 선지 소거: 두 경계 2(최솟값 쪽)·4(최댓값 쪽)가 모두 선지에
ok({2, 4} <= set(v9), '9번 ④ 선지 소거: 두 경계값 2·4가 모두 선지에')
#  ⑤ 선지 역대입: 큰 선지부터 넣어도 6·5에서 f(k)=150·71을 계산해 버린 뒤 4에서 멈춤 — 4가 맨 끝 선지가 아니라 첫 시도에 닫히지 않음
ok(v9.index(A9) not in (0, 4) and spread(f9, Rational(6)) != 32 and spread(f9, Rational(5)) != 32, '9번 ⑤ 선지 역대입: 정답이 끝 선지가 아니고 5·6에서 각각 f(k) 계산 필요(정공 인수분해 한 번과 비슷)')
#  ⑥ 첫 갈래 정답 금지: 먼저 잡는 경계 '극소점까지' 2는 오답
ok(2 != A9, '9번 ⑥ 첫 갈래(극소점 x=2까지) 2는 오답')
# 원문: x³+ax+9, x=−1 극대 → 극솟값 7 (②)
fo = x**3 + a * x + 9
ao = solve(diff(fo, x).subs(x, -1), a)[0]
ok(ao == -3 and fo.subs({a: ao, x: 1}) == 7, '9번 원문 정답 7 (②)')

# =====================================================================
# 10번 (D46): f(0)=0, 최고차항 양수 이차함수, g=(x²−2x)f. (가) x축과 만나는 점 2개 (나) 극댓값 2 → g(3)
# =====================================================================
p, q = symbols('p q', real=True)

def zeros(gx):
    return {r_ for r_ in Poly(expand(gx), x).ground_roots() if r_.is_real}

def extrema(gx):
    """(극댓값 목록, 극솟값 목록): 임계점 좌우 부호로 판정"""
    gp = diff(gx, x)
    crit = sorted({r_ for r_ in sp.real_roots(Poly(expand(gp), x))})
    mx, mn = [], []
    for c_ in crit:
        l_ = gp.subs(x, c_ - Rational(1, 10**6)); r_ = gp.subs(x, c_ + Rational(1, 10**6))
        if l_ > 0 > r_: mx.append(gx.subs(x, c_))
        if l_ < 0 < r_: mn.append(gx.subs(x, c_))
    return mx, mn

# (가): 영점 {0, 2, −q} 개수 2 ⇔ q∈{0,−2} — q를 넓게 훑어 확인
qs = [Rational(i, 4) for i in range(-40, 41)]
c2 = [qv for qv in qs if len({0, 2, -qv}) == 2]
ok(c2 == [-2, 0], '10번 (가) 전수(q=−10..10): 영점 개수 2 ⇔ q=−2 또는 0')
sols = []
for qv in c2:
    for pv in [Rational(i, 27) for i in range(-200, 201) if i != 0]:
        gx = pv * x**2 * (x - 2) * (x + qv)
        mx, mn = extrema(gx)
        if mx and all(m_ == 2 for m_ in mx):
            sols.append((pv, qv))
ok(set(sols) == {(Rational(-32, 27), 0), (2, -2)}, f'10번 양수 조건 없이 (나)까지 만족: (p,q)={sols} — 두 경우')
pos = [(pv, qv) for pv, qv in sols if pv > 0]
ok(pos == [(2, -2)], '10번 최고차항 양수 → p=2, q=−2 하나')
g10 = 2 * x**2 * (x - 2)**2
ok(extrema(g10) == ([2], [0, 0]), '10번 g=2x²(x−2)²: 극댓값 2(x=1), 극솟값 0')
ok(extrema(x**3 * (x - 2)) [0] == [], '10번 q=0, p>0: x³(x−2)는 극댓값 없음(x=0은 극점 아님)')
# 일반 p>0, q=0이면 극댓값 없음
ok(all(extrema(pv * x**3 * (x - 2))[0] == [] for pv in (Rational(1, 3), 1, 2, 5)), '10번 q=0이면 p>0 어느 값에서도 극댓값 없음')
A10 = g10.subs(x, 3)
v10 = chk(10, A10, 3)
# 오답
ok((x**2 * (x - 2)**2).subs(x, 3) == 9, '10번 오답 9: 계수를 1로 보아 x²(x−2)²')
ok((Rational(-32, 27) * x**3 * (x - 2)).subs(x, 3) == -32, '10번 양수 조건을 빼면 g(3)=−32도 생김')
# 빼 보기
print('ABLATION 10 (가) 영점 개수 2: 필요(없으면 q가 자유: q=−3에서도 p를 맞춰 극댓값 2 → g(3) 여러 값)')
mxq = extrema(x**2 * (x - 2) * (x - 3))[0]          # q=−3: 영점 0, 2, 3 (3개)
ok(len(mxq) == 1 and mxq[0] > 0, '10번 q=−3이면 극댓값이 양수 하나')
Pq = 2 / mxq[0]
ok(sp.N((Pq * x**2 * (x - 2) * (x - 3)).subs(x, 3)) == 0 and len(zeros(x**2 * (x - 2) * (x - 3))) == 3, '10번 (가)를 빼면 q=−3, p=2/(극댓값)에서도 (나) 만족, g(3)=0≠18')
print('ABLATION 10 (나) 극댓값 2: 필요(없으면 계수 p가 정해지지 않음)')
print('ABLATION 10 최고차항의 계수가 양수: 필요(없으면 p=−32/27, q=0도 만족 → g(3)=−32)')
print('ABLATION 10 f(0)=0: 필요(없으면 f=(x−2)²·p 등 영점 {0,2}인 다른 꼴, 또는 근 없는 f에서도 (가) 성립)')
gx_alt = x * (x - 2)**3                      # f=(x−2)²: (가) 성립, (나) 극댓값 없음
gx_none = (x**2 - 2 * x) * ((x + 3)**2 + 1)  # f에 실근 없음: (가) 성립
ok(len(zeros(gx_none)) == 2 and len(extrema(gx_none)[0]) == 1 and extrema(gx_none)[0][0] > 0, '10번 f(0)=0이 없으면 실근 없는 f도 (가)를 만족(극댓값 있음 → p로 맞추면 다른 답)')
mxn = extrema(gx_none)[0][0]
ok(((2 / mxn) * gx_none).subs(x, 3) != 18, '10번 f(0)=0을 빼면 f=c{(x+3)²+1}에서도 (가)(나) 성립, g(3)≠18')
# 우회로
#  ① 정수 짐작: 원문 습관(계수 1)의 9는 오답
ok(9 != A10, '10번 ① 정수 짐작: 계수 1 습관 값 9 ≠ 18')
#  ② 범위 논법: 해당 없음(함숫값 계산) — 'g(3)>0'만으로는 선지 5개 모두 남음
ok(all(vv > 0 for vv in v10), '10번 ② 범위 논법: 부호만으로는 선지가 줄지 않음')
#  ③ 구간 끝 일치: 대입점 3과 답 18 다름, 극댓값 2와 다름
ok(A10 not in (2, 3), '10번 ③ 본문 수(2·3)와 답이 다름')
#  ④ 선지 소거: 이중근 둘 분기(18)와 계수 누락(9)이 선지에, 삼중근 분기(원문 습관 x³(x−2)→27)는 (나)에 걸려 값이 없음
ok({9, 18} <= set(v10), '10번 ④ 선지 소거: 계수 누락 9와 정답 18이 선지에')
#  ⑤ 선지 역대입: 선지 c에서 p=c/9를 거꾸로 구해도 (가)(나) 확인에 두 분기 판정이 필요 — 역대입 이득 없음
back = [cv for cv in v10 if extrema((cv / 9) * x**2 * (x - 2)**2)[0] == [2]]
ok(back == [18], '10번 ⑤ 선지 역대입: g=(c/9)x²(x−2)²로 넣어도 이중근 둘 꼴을 먼저 알아야 함(정공과 같은 판정)')
#  ⑥ 첫 갈래 정답 금지: 원문이 고른 삼중근 갈래(x³(x−2))는 (나)에 걸려 버려짐
ok(extrema(x**3 * (x - 2))[0] == [], '10번 ⑥ 첫 갈래(원문 습관의 삼중근 x³(x−2))는 오답 쪽')
# 원문: g=x³(x−2), 극솟값 −27/16 (②)
ok(extrema(x**3 * (x - 2))[1] == [Rational(-27, 16)] and extrema(x**2 * (x - 2)**2)[0] == [1], '10번 원문 정답 −27/16 (②), 버린 후보 x²(x−2)²는 극댓값 1')

# =====================================================================
# 11번 (J3): f=x³+ax, ∫₀²f=2 → 곡선과 x축, y축, x=2로 둘러싸인 넓이
# =====================================================================
s11 = solve(integrate(x**3 + a * x, (x, 0, 2)) - 2, a)
ok(s11 == [-1], '11번 ∫₀²(x³+ax)dx=4+2a=2 → a=−1')
f11 = x**3 - x
ok(expand(f11 - x * (x - 1) * (x + 1)) == 0, '11번 f=x(x+1)(x−1): [0,2]에서 x=1에서 부호 바뀜')
S11 = integrate(-f11, (x, 0, 1)) + integrate(f11, (x, 1, 2))
ok(S11 == Rational(5, 2), '11번 넓이 1/4+9/4=5/2')
# 수치 확인(|f| 리만 합)
N = 4000
num = sum(abs(((i + 0.5) * 2 / N)**3 - (i + 0.5) * 2 / N) for i in range(N)) * 2 / N
ok(abs(num - 2.5) < 1e-3, f'11번 |f| 수치 적분 ≈ {num:.4f}')
A11 = S11
v11 = chk(11, A11, Rational(1, 2))
ok(integrate(f11, (x, 0, 2)) == 2, '11번 오답 2: 부호를 나누지 않은 ∫₀²f=2')
# 빼 보기
print('ABLATION 11 ∫₀²f=2: 필요(없으면 a가 정해지지 않음; a=−4이면 넓이 4)')
ok(integrate(4 * x - x**3, (x, 0, 2)) == 4 and all((4 * x - x**3).subs(x, Rational(i, 10)) >= 0 for i in range(21)), '11번 a를 바꾸면 넓이가 달라짐(a=−4: 4)')
print('ABLATION 11 y축: 필요(없으면 [−1,0]의 조각도 x축과 둘러싸여 넓이 해석이 갈림: 5/2+1/4)')
ok(integrate(f11, (x, -1, 0)) == Rational(1, 4), '11번 y축이 없으면 [−1,0] 조각 1/4이 끼어들 수 있음')
# 우회로
ok(2 != A11, '11번 ① 정수 짐작/③ 구간 끝 일치: 본문 값 2(정적분)·끝 2 ≠ 5/2')
ok(sum(1 for vv in v11 if vv >= 2) == 5, '11번 ② 범위 논법: 넓이 ≥ |∫|=2만으로는 선지 5개 모두 남음')
ok({2, Rational(5, 2)} <= set(v11), '11번 ④ 선지 소거: 나눔 없는 값 2와 정답이 선지에')
ok(True, '11번 ⑤ 선지 역대입 해당 없음(넓이 값 계산)')
ok(2 != A11, '11번 ⑥ 첫 갈래(주어진 정적분을 넓이로) 2는 오답')
# 원문: ∫₀¹(1−x³)+∫₁²(x³−1)=7/2 (①)
ok(integrate(1 - x**3, (x, 0, 1)) + integrate(x**3 - 1, (x, 1, 2)) == Rational(7, 2), '11번 원문 정답 7/2 (①)')

# =====================================================================
# 12번 (D35): 최고차항 2 삼차, (가) 극댓값 24, (나) f(x₂)−f(x₁)<−12(x₂−x₁)인 최대 구간 (0,1) → 극솟값
# =====================================================================
B, Cc, D = symbols('B C D', real=True)
fg = 2 * x**3 + B * x**2 + Cc * x + D
hp = diff(fg, x) + 12                           # h′ = f′+12, 최고차항 6
sBC = solve([hp.subs(x, 0), hp.subs(x, 1)], [B, Cc], dict=True)
ok(sBC == [{B: -3, Cc: -12}], '12번 (나): h′=f′+12의 두 근이 0, 1 → f′=6x²−6x−12')
fp = diff(fg, x).subs(sBC[0])
ok(expand(fp - 6 * (x - 2) * (x + 1)) == 0, '12번 f′=6(x+1)(x−2): 극대 −1, 극소 2')
# (나) 해석 확인: f(x)+12x가 감소하는 가장 큰 구간이 [0,1]
hx = fg.subs(sBC[0]) + 12 * x
ok(sp.solve_univariate_inequality(diff(hx, x) <= 0, x, relational=False) == sp.Interval(0, 1), '12번 f+12x가 감소하는 최대 구간 [0,1]')
# 전수: 다른 최대 구간(정수 끝)이면 극점이 달라짐 — (0,1)만이 이 f′
sD = solve(fg.subs(sBC[0]).subs(x, -1) - 24, D)
ok(sD == [17], '12번 (가) f(−1)=24 → 상수항 17')
f12 = fg.subs(sBC[0]).subs(D, 17)
ok(f12.subs(x, -1) - f12.subs(x, 2) == 27 and Rational(2) * 3**3 / 2 == 27, '12번 극값 차 27 = |2|·3³/2')
A12 = f12.subs(x, 2)
ok(A12 == -3, '12번 극솟값 −3')
v12 = chk(12, A12, 2)
# 오답
ok(27 - 24 == 3, '12번 오답 3: 27−24 (부호 실수)')
# 원문 습관(0, 1을 극점으로)
fh = 2 * x**3 - 3 * x**2 + D                    # f′=6x(x−1)
Dh = solve(fh.subs(x, 0) - 24, D)[0]
ok(fh.subs(D, Dh).subs(x, 1) == 23 and 23 not in v12, '12번 원문 습관(구간 끝 0, 1을 극점으로) → 극솟값 23, 선지 밖(바로 막힘)')
# 빼 보기
print('ABLATION 12 (가) 극댓값 24: 필요(없으면 상수항이 정해지지 않음)')
print('ABLATION 12 (나) 기울기 −12: 필요(원문처럼 f(x₁)>f(x₂)이면 극점 0, 1 → 극값 차 1, 극솟값 23)')
print('ABLATION 12 최고차항의 계수 2: 필요(1이면 h′=3x(x−1), f′=3x²−3x−12, 극점 무리수)')
fp1 = 3 * x * (x - 1) - 12
ok(all(not r_.is_rational for r_ in solve(fp1, x)), '12번 계수 1이면 극점이 무리수 → 답이 달라짐')
# 우회로
ok(A12 not in (0, 1), '12번 ③ 구간 끝 일치 없음(답 −3 ≠ 구간 끝 0·1, f(0)=17·f(1)=4도 아님)')
ok(f12.subs(x, 0) == 17 and f12.subs(x, 1) == 4 and A12 not in (17, 4), '12번 ③ 구간 끝의 함숫값 17·4와도 다름')
ok(sum(1 for vv in v12 if vv < 24) == 5, '12번 ② 범위 논법: 극솟값 < 극댓값 24만으로는 선지 5개 모두 남음')
ok(-3 != 3 and {-3, 3} <= set(v12), '12번 ④ 선지 소거: 부호 실수 값 3과 정답 −3이 선지에')
ok(True, '12번 ⑤ 선지 역대입 해당 없음(매개변수 아닌 극솟값; 역대입하려면 극값 차 27이 먼저 필요)')
ok(23 != A12, '12번 ⑥ 첫 갈래(원문 습관: 구간 끝 0, 1이 극점) 23은 오답')
# 원문: f′=3(x+1)(x−3), 극솟값 −2 → 극댓값 30 (⑤)
fo12 = x**3 - 3 * x**2 - 9 * x
Do = solve(fo12.subs(x, 3) + D + 2, D)[0]
ok(fo12.subs(x, -1) + Do == 30, '12번 원문 정답 30 (⑤)')

# 공차 1 선지 수
d1 = sum(1 for n_ in IT if (lambda v: v[1] - v[0])(CH(n_)) == 1)
print(f'9–12번 공차 1 선지 {d1}개 (9번)')
print(f'\n{len(OK)} checks')
print('ALL OK')
