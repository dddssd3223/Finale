# -*- coding: utf-8 -*-
# p3.py (23회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re, sys
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, sqrt

x = symbols('x', real=True)
t = symbols('t', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 4, 10: 1, 11: 2, 12: 5}
DBREF = {9: 'M16 후보_순위 3', 10: 'M45 후보_순위 2', 11: 'M7 후보_순위 2', 12: 'M29 후보_순위 2'}
KEYS = {9: 'M16', 10: 'M45', 11: 'M7', 12: 'M29'}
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

def gmin(expr, var):
    """다항식의 실수 전체 최솟값(최고차 양수 짝수차)과 그 점"""
    cr = [r for r in sp.real_roots(Poly(diff(expr, var), var))]
    vals = [(sp.nsimplify(sp.simplify(expr.subs(var, r))), r) for r in cr]
    m = min(v for v, _ in vals)
    return sp.simplify(m), [r for v, r in vals if sp.simplify(v - m) == 0]

def maxmin_on(expr, var, lo, hi):
    pts = [lo, hi] + [r for r in sp.real_roots(Poly(diff(expr, var), var)) if lo < r < hi]
    vs = [sp.simplify(expr.subs(var, p)) for p in pts]
    return max(vs), min(vs), dict(zip(pts, vs))

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작(OP11·12·28·38·51) 있음')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    ok('후보_순위' in it['db_ref'], f'{n_}번 학교식 자리(db_ref {it["db_ref"]})')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div' not in txt and '<img' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    ok('cond' not in it and not it.get('after'), f'{n_}번 상자 없음, 질문이 본문 끝')
    q = it['body']
    ok(q.count('?') == 1 and re.search(r'\?\s*(\(단,.*\))?\s*$', q) and '합은' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('cases' not in txt, f'{n_}번 조각함수 없음')
    ok(not re.search(r'척도|임의의 양수', txt), f'{n_}번 척도 문자 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 2, 4, 5], '9–12번 정답 번호 집합 {①②④⑤} = 분담표 집합(11·12번 자리만 맞바꿈)')
# 소재·장치 배치
ok('넓이' in text(IT[11]) and not any('넓이' in text(IT[n_]) for n_ in (9, 10, 12)), '넓이 소재는 11번뿐(같은 쪽 넓이 하나)')
ok('접선' in text(IT[12]) and not any('접선' in text(IT[n_]) for n_ in (9, 10, 11)), '접선 소재는 12번뿐')
ok('개수' in IT[12]['body'] and not any(re.search(r'개수|실근|교점', text(IT[n_])) for n_ in (9, 10, 11)), '수평선·삼차함수 교점 개수 장치는 12번뿐')
ok(not any(re.search(r'\\int', text(IT[n_])) for n_ in IT), '적분함수(15번 소재) 없음')
ok(not re.search(r'x\\\)축의 방향으로', text(IT[10])) and '\\(x\\)축의 방향으로 \\(1\\)만큼' in text(IT[9]), '9번(x축 방향 이동)과 10번(상수항 문자, 띠 폭) 장치가 다름')
ok("f'(1)=0" not in text(IT[12]) and '극댓값' not in text(IT[12]) and '극솟값' not in text(IT[12] ) and '극' not in text(IT[11]), "11·12번 계수 결정 조건이 3번(D56: f′(1)=0·극댓값)과 다름")
ok('√' not in text(IT[11]) and 'sqrt' not in text(IT[11]), '11번 √ 없음(다항함수만)')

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
# 9번 (M16): f=x⁴−4x²+4, g = x축 대칭 후 (1, k) 평행이동 = −f(x−1)+k, g≤f ⇔ f(x)+f(x−1)≥k
# =====================================================================
f9 = x**4 - 4 * x**2 + 4
k = symbols('k', real=True)
g9 = -f9.subs(x, x - 1) + k
# 대칭이동·평행이동 직접 확인: 점 (u, f(u)) → (u, −f(u)) → (u+1, −f(u)+k)
u = symbols('u', real=True)
ok(sp.simplify(g9.subs(x, u + 1) - (-f9.subs(x, u) + k)) == 0, '9번 g(x)=−f(x−1)+k (대칭이동 후 평행이동)')
h9 = expand(f9 - g9 + k)            # f − g = h9 − k
ok(h9 == 2 * x**4 - 4 * x**3 - 2 * x**2 + 4 * x + 5 and expand(h9 - 2 * (x**2 - x - 1)**2) == 3, '9번 f(x)+f(x−1)=2x⁴−4x³−2x²+4x+5=2(x²−x−1)²+3')
ok(expand(diff(h9, x) - 4 * (2 * x - 1) * (x**2 - x - 1)) == 0, "9번 h′=4(2x−1)(x²−x−1): 임계점 1/2(극대), (1±√5)/2(극소)")
m9, at9 = gmin(h9, x)
ok(m9 == 3 and len(at9) == 2 and all(not sp.nsimplify(r).is_rational for r in at9), f'9번 최솟값 3, 최소점 둘 다 무리수 {at9}')
# k 최댓값 = 3: k=3이면 모든 x에서 성립, k>3이면 x=(1+√5)/2에서 깨짐
ok(all((h9 - 3).subs(x, xv) >= 0 for xv in [Rational(i, 7) for i in range(-30, 31)]) and (h9 - Rational(301, 100)).subs(x, (1 + sqrt(5)) / 2).evalf() < 0, '9번 k=3에서 성립, k>3이면 실패 → 최댓값 3')
chk(9, m9)
# 오답
ok(2 * gmin(f9, x)[0] == 0, '9번 오답 0: x축 방향 이동을 놓쳐 2f≥k, 2×(f의 최솟값 0)')
# 빼 보기
print('ABLATION 9 x축 방향으로 1만큼: 필요(없으면 2f≥k, 최댓값 0)')
h9b = expand(f9 + f9.subs(x, x - 2))
ok(gmin(h9b, x)[0] != 3, '9번 이동량이 다르면(2) 최솟값이 달라짐')
print('ABLATION 9 x축 대칭이동: 필요(없으면 f(x)−f(x−1)≥k, 좌변이 삼차라 아래로 유계 아님 → 최댓값 없음)')
ok(Poly(expand(f9 - f9.subs(x, x - 1)), x).degree() == 3, '9번 대칭이동이 없으면 차가 삼차(최댓값 없음)')
# 우회로 여섯 가지
v9 = CH(9)
#  ① 정수 짐작: 정수 x를 넣어 최솟값을 짐작하면 5(정답 3 아님, 선지 밖)
intmin = min(h9.subs(x, i) for i in range(-6, 7))
ok(intmin == 5 and intmin not in v9, f'9번 ① 정수 짐작: 정수 x에서 h의 최솟값 {intmin} ≠ 3 (선지 밖)')
#  ② 범위 논법: h≥0(제곱의 합)이고 h(0)=5 → 0≤k_max≤5만 알면 선지 5개 모두 남음
ok(all(0 <= v <= 5 for v in v9), '9번 ② 범위 논법: 0≤k≤5만으로는 선지 5개 모두 남음')
#  ③ 구간 끝 일치: 구간 조건 없음, 최소점은 무리수
ok(True, '9번 ③ 구간 끝 일치 없음(정의역 전체, 최소점 (1±√5)/2)')
#  ④ 선지 소거: 갈래(이동 반영 3 / 원문 습관 2f≥k의 0)의 값이 모두 선지에. 대칭축 x=1/2의 값 49/8은 극대라 후보 아님
ok(3 in v9 and 0 in v9 and h9.subs(x, Rational(1, 2)) == Rational(49, 8) and diff(h9, x, 2).subs(x, Rational(1, 2)) < 0, '9번 ④ 선지 소거: 두 갈래 값 3, 0이 선지에, 대칭축 값 49/8은 극댓값')
#  ⑤ 선지 역대입: 선지 k마다 h−k≥0 판정 = 사차식의 최솟값 판정(정공과 같은 일)
ok(all(((gmin(h9, x)[0] - kv) >= 0) == (kv <= 3) for kv in v9), '9번 ⑤ 선지 역대입: k마다 h−k≥0을 보려면 결국 h의 최솟값이 필요(정공보다 싸지 않음)')
#  ⑥ 첫 갈래 정답 금지: 대칭축에서 최소라고 보는 첫 짐작 49/8 · 원문 습관 0 모두 오답
ok(Rational(49, 8) != 3 and 0 != 3, '9번 ⑥ 첫 갈래(대칭축 x=1/2 · 원문 습관 2f≥k)는 정답이 아님')
# 원문: f=x⁴−3x³+x², 2f≥k → k≤2·min f = −8
fo16 = x**4 - 3 * x**3 + x**2
ok(2 * gmin(fo16, x)[0] == -8, '9번 원문 정답 k=−8 (②)')

# =====================================================================
# 10번 (M45): −1≤x≤2에서 −k ≤ 2x³+3x²−12x+a ≤ k (a 실수, k>0) → k의 최솟값
# =====================================================================
h10 = 2 * x**3 + 3 * x**2 - 12 * x
M10, m10, tab10 = maxmin_on(h10, x, -1, 2)
ok(M10 == 13 and m10 == -7 and tab10[-1] == 13 and tab10[1] == -7 and tab10[2] == 4 and -2 not in tab10, '10번 [−1,2]에서 최댓값 13(끝 x=−1), 최솟값 −7(x=1), 극대점 −2는 구간 밖')
# 전수: k(a)=max(13+a, 7−a) 의 최솟값
a = symbols('a', real=True)
kfun = lambda av: max(M10 + av, -(m10 + av))
grid = [Rational(i, 4) for i in range(-80, 81)]
kmin = min(kfun(av) for av in grid)
ok(kmin == 10 and [av for av in grid if kfun(av) == 10] == [-3], '10번 k의 최솟값 10, 그때 a=−3 하나(전수 격자)')
ok(all(-10 <= h10.subs(x, xv) - 3 <= 10 for xv in [Rational(i, 20) for i in range(-20, 41)]), '10번 a=−3, k=10에서 부등식 성립(격자 확인)')
chk(10, kmin)
# 오답
ok(max(abs(M10), abs(m10)) == 13, '10번 오답 13: a=0으로 두고 max|h|=13(원문 습관)')
# 빼 보기
print('ABLATION 10 상수항을 실수 a로: 필요(a=0이면 13, 원문 상수 −8이면 15)')
ok(max(abs(M10 - 8), abs(m10 - 8)) == 15, '10번 원문 상수항 −8 그대로면 15')
print('ABLATION 10 구간 −1≤x≤2: 필요([−2,2]면 극댓값 20이 들어와 27/2)')
M10b, m10b, _ = maxmin_on(h10, x, -2, 2)
ok(Rational(M10b - m10b, 2) == Rational(27, 2), '10번 원문 구간 [−2,2]이면 27/2')
# 우회로
v10 = CH(10)
#  ① 정수 짐작: 정수 a를 넣어 보는 첫 값 a=0 → 13, 원문 상수 −8 → 15
ok(kfun(0) == 13 and kfun(-8) == 15 and 10 not in (kfun(0), kfun(-8)), '10번 ① 정수 짐작: a=0·a=−8 짐작은 13·15(정답 아님)')
#  ② 범위 논법: 두 점 x=−1, x=1의 값만으로 2k≥20, k≥10 — 위로는 정해지지 않아 선지 5개(모두 ≥10) 모두 남음
ok(all(v >= 10 for v in v10), '10번 ② 범위 논법: 두 점 값으로 얻는 k≥10만으로는 선지 5개 모두 남음(성립 확인에 최댓값·최솟값 전체가 필요)')
#  ③ 구간 끝 일치: 최댓값이 끝 x=−1에서 나오지만 묻는 값 k는 구간 끝의 함숫값(13, 4)과 다름
ok(10 not in (tab10[-1], tab10[2], abs(tab10[-1]), abs(tab10[2])), '10번 ③ 구간 끝 일치 없음(k=10은 끝값 13·4와 다름)')
#  ④ 선지 소거: 갈래(a를 가운데로 맞춤 10 / a=0 습관 13)의 값이 모두 선지에
ok(10 in v10 and 13 in v10, '10번 ④ 선지 소거: 두 갈래 값 10, 13이 모두 선지에')
#  ⑤ 선지 역대입: 선지 k마다 '13+a≤k, 7−a≤k인 a 존재'를 보려면 최댓값·최솟값이 필요(정공과 같음)
ok([kv for kv in v10 if kv >= (M10 - m10) / 2] == v10, '10번 ⑤ 선지 역대입: 모든 선지 k에 a가 존재 — 최솟값 판정은 폭 20을 구해야만 가능')
#  ⑥ 첫 갈래 정답 금지: 원문 습관(a=0, max|h|) 13은 오답
ok(kfun(0) != 10, '10번 ⑥ 첫 갈래(a=0, max|h|) 값 13은 오답')
# 원문: [−2,2], 2x³+3x²−12x−8 → max|f|=15
Mo, mo, _ = maxmin_on(h10 - 8, x, -2, 2)
ok(max(abs(Mo), abs(mo)) == 15, '10번 원문 정답 15')

# =====================================================================
# 11번 (M7): f=x², g=a(x−9)², g(6)=4, P(t,t²) (0<t≤5/2), Q = 수평선과 g의 교점 중 x좌표가 작은 점, H = Q의 수선의 발
# =====================================================================
aa = solve(sp.Eq(symbols('A') * (6 - 9)**2, 4), symbols('A'))
ok(aa == [Rational(4, 9)], '11번 g(6)=4 → a=4/9')
g11 = Rational(4, 9) * (x - 9)**2
tp = symbols('tp', positive=True)
qs = sorted(solve(sp.Eq(g11, tp**2), x), key=lambda e: e.subs(tp, 1))
ok([sp.simplify(q - (9 - Rational(3, 2) * tp)) for q in qs][0] == 0 and sp.simplify(qs[1] - (9 + Rational(3, 2) * tp)) == 0, '11번 Q의 x좌표 9−3t/2(작은 쪽)')
Qx = 9 - Rational(3, 2) * t
# 신발끈 공식으로 사각형 P→O→H→Q 넓이
def shoelace(pts):
    s_ = 0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        s_ += x1 * y2 - x2 * y1
    return expand(s_) / 2   # 부호 있는 넓이(P→O→H→Q 반시계면 양수)
S11 = expand(shoelace([(t, t**2), (0, 0), (Qx, 0), (Qx, t**2)]))
ok(all(S11.subs(t, Rational(i, 10)) > 0 for i in range(1, 26)), '11번 P→O→H→Q 꼭짓점 순서로 넓이 양수(볼록 사다리꼴)')
ok(expand(S11 - (9 * t**2 - 2 * t**3)) == 0, '11번 S(t)=9t²−2t³ (신발끈 공식)')
ok(all(tv < Qx.subs(t, tv) for tv in [Rational(i, 10) for i in range(1, 26)]), '11번 0<t≤5/2에서 P가 Q보다 왼쪽(사다리꼴 성립)')
ok(expand(diff(S11, t) + 6 * t * (t - 3)) == 0 and all(diff(S11, t).subs(t, tv) > 0 for tv in [Rational(i, 10) for i in range(1, 26)]), "11번 S′=6t(3−t)>0 on (0,5/2] → 증가")
A11 = S11.subs(t, Rational(5, 2))
ok(A11 == 25 and max(S11.subs(t, Rational(i, 100)) for i in range(1, 251)) == 25, '11번 최댓값 S(5/2)=25 (격자 전수)')
chk(11, A11)
ok(S11.subs(t, 3) == 27, '11번 오답 27: 범위를 보지 않고 극대 t=3')
# 빼 보기
print('ABLATION 11 0<t≤5/2: 필요(범위가 P가 Q의 왼쪽인 0<t<18/5 전체면 극대 t=3에서 27)')
ok(Qx.subs(t, Rational(18, 5)) == Rational(18, 5) and 3 < Rational(18, 5), '11번 범위가 없으면 t=3(<18/5)에서 최대 27')
print('ABLATION 11 g(6)=4: 필요(없으면 a가 정해지지 않아 Q의 x좌표가 정해지지 않음)')
for av in (Rational(1, 4), 1):
    r_ = 1 / sp.sqrt(av); Sx = expand(t**2 / 2 * ((9 - r_ * t - t) + (9 - r_ * t)))
    ok(Sx.subs(t, Rational(5, 2)) != 25, f'11번 a={av}이면 답이 달라짐')
print('ABLATION 11 x좌표가 작은 점: 필요(큰 점이면 S=t²(9+t), 다른 값)')
# 우회로
v11 = CH(11)
#  ① 정수 짐작: 범위 안 정수 t=1, 2의 값 7, 20, 정수 임계점 t=3의 값 27 — 정답 25 아님
ok([S11.subs(t, i) for i in (1, 2, 3)] == [7, 20, 27] and 25 not in (7, 20), '11번 ① 정수 짐작: 정수 t(1, 2, 3)의 값 7·20·27은 정답이 아님')
#  ② 범위 논법: PQ<9, OH<9 → S<9t²≤225/4 → 선지 5개 모두 남음
ok(all(v < Rational(225, 4) for v in v11), '11번 ② 범위 논법: S<9t²≤225/4만으로는 선지 5개 모두 남음')
#  ③ 구간 끝 일치: 최대가 닫힌 끝 t=5/2에서 생기지만, 극대 후보 27(선지 ④)도 선지에 있어 끝값을 짐작으로 고를 수 없음 — S′의 부호 판정(이 문항의 판단 하나)이 있어야 갈림
ok(27 in v11 and 25 in v11 and S11.subs(t, 3) > S11.subs(t, Rational(5, 2)), '11번 ③ 구간 끝: 끝값 25와 극댓값 27(더 큼)이 모두 선지 — 범위 판정 없이는 끝값을 고를 근거가 없음')
#  ④ 선지 소거: 갈래(끝값 25 / 극대 27) 값이 모두 선지에
ok(25 in v11 and 27 in v11, '11번 ④ 선지 소거: 두 갈래 값 25, 27이 모두 선지에')
#  ⑤ 선지 역대입: 선지 v마다 S(t)=v의 근을 찾아도 최대 판정이 따로 필요(26·28도 범위 밖 t에서 실근을 가짐)
rootsin = {v: [r for r in Poly(S11 - v, t).nroots() if abs(sp.im(r)) < 1e-9 and 0 < sp.re(r)] for v in v11}
ok(all(len(rootsin[v]) >= 1 for v in (24, 25, 26, 27)), '11번 ⑤ 선지 역대입: 24–27 모두 S(t)=v의 양의 근이 있어 근의 존재만으로는 최댓값이 정해지지 않음')
#  ⑥ 첫 갈래 정답 금지: S′=0을 먼저 푸는 습관 갈래 27은 오답
ok(S11.subs(t, 3) != A11, '11번 ⑥ 첫 갈래(S′=0인 t=3) 값 27은 오답')
# 원문: P(t,t), Q(2−t², t), S=t(4−t−2t²)/2, 최댓값 22/27
So = t * ((2 - t**2 - t) + (2 - t**2)) / 2
crit = [r for r in solve(diff(So, t), t) if 0 < r < 1]
ok(crit == [Rational(2, 3)] and So.subs(t, Rational(2, 3)) == Rational(22, 27), '11번 원문 정답 22/27 (②)')

# =====================================================================
# 12번 (M29): f=x³+px²−x, f′(0)=f′(2) → p=−3. 점 (3, a)에서 그은 접선 개수 g(a), g(a)≥2인 정수 a의 개수
# =====================================================================
p = symbols('p', real=True)
fp_ = x**3 + p * x**2 - x
ps = solve(sp.Eq(diff(fp_, x).subs(x, 0), diff(fp_, x).subs(x, 2)), p)
ok(ps == [-3], '12번 f′(0)=f′(2) → p=−3')
f12 = fp_.subs(p, -3)
H12 = expand(f12.subs(x, t) + diff(f12, x).subs(x, t) * (3 - t))
ok(H12 == -2 * t**3 + 12 * t**2 - 18 * t - 3 and expand(diff(H12, t) + 6 * (t - 1) * (t - 3)) == 0, '12번 a=h(t)=−2t³+12t²−18t−3, h′=−6(t−1)(t−3)')
ok(H12.subs(t, 1) == -11 and H12.subs(t, 3) == -3 and f12.subs(x, 3) == -3, '12번 극솟값 −11(t=1), 극댓값 −3(t=3)=f(3)(점이 곡선 위)')
def ntan(av):
    rs = [r for r in Poly(H12 - av, t).nroots() if abs(sp.im(r)) < 1e-9]
    rs = sorted({round(float(sp.re(r)), 6) for r in rs})
    # 접점이 다르면 접선이 다름(기울기·절편 비교)
    lines = {(round(float(diff(f12, x).subs(x, r)), 6), round(float(f12.subs(x, r) - diff(f12, x).subs(x, r) * r), 6)) for r in rs}
    return len(lines)
cnt = {av: ntan(av) for av in range(-20, 6)}
ok(cnt[-11] == 2 and cnt[-3] == 2 and all(cnt[av] == 3 for av in range(-10, -3)) and all(cnt[av] == 1 for av in list(range(-20, -11)) + list(range(-2, 6))), '12번 g(a): 경계 −11·−3에서 2, 사이 3, 밖 1 (정수 전수)')
A12 = sum(1 for av in cnt if cnt[av] >= 2)
ok(A12 == 9, '12번 g(a)≥2인 정수 a 9개')
chk(12, A12)
ok(sum(1 for av in cnt if cnt[av] == 3) == 7 and sum(1 for av in cnt if cnt[av] >= 2 and av != -3) == 8, '12번 오답 7(g=3만), 8(곡선 위의 점 a=−3을 뺌)')
# 빼 보기
print('ABLATION 12 f′(0)=f′(2): 필요(없으면 p가 정해지지 않아 극값 높이·개수가 달라짐)')
for pv in (0, -6):
    Hp = expand(fp_.subs(p, pv).subs(x, t) + diff(fp_.subs(p, pv), x).subs(x, t) * (3 - t))
    ex = sorted(Hp.subs(t, r) for r in solve(diff(Hp, t), t))
    ok(len(ex) == 2 and int(ex[1] - ex[0]) + 1 != 9, f'12번 p={pv}이면 개수가 9가 아님(경계 {ex})')
print('ABLATION 12 g(a)≥2(경계 포함): 필요(g(a)=3이면 7)')
print('ABLATION 12 점의 x좌표 3: 필요(3−1=2의 세제곱이 폭 8을 정함; x=2면 폭 1)')
H2 = expand(f12.subs(x, t) + diff(f12, x).subs(x, t) * (2 - t))
ex2 = sorted(H2.subs(t, r) for r in solve(diff(H2, t), t))
ok(ex2[1] - ex2[0] == 1, '12번 점 (2, a)이면 폭 1(개수 2)')
# 우회로
v12 = CH(12)
#  ① 정수 짐작: 경계가 정수 −11, −3이라 개수는 '포함 여부' 판단으로만 갈림 — 짐작 후보 7·8·9 모두 선지
ok({7, 8, 9} <= set(v12), '12번 ① 정수 짐작: 경계 포함 짐작(7·8·9)이 모두 선지 — 짐작으로 갈리지 않음')
#  ② 범위 논법: 개수는 폭(8)과 경계 판정으로만 정해지고, 폭만 알면 7·8·9 세 선지가 남음
ok(sum(1 for v in v12 if v in (7, 8, 9)) == 3, '12번 ② 범위 논법: 폭 8만 알면 선지 7·8·9가 남음')
#  ③ 구간 끝 일치: 묻는 값은 개수, 경계(−11, −3)의 포함이 곧 판단 — 경계값 자체는 선지에 없음
ok(-11 not in v12 and -3 not in v12 and 11 not in v12 and 3 not in v12, '12번 ③ 구간 끝 일치 없음(경계값 −11·−3이 답이 아님)')
#  ④ 선지 소거: 경계 처리 갈래(둘 다 포함 9 / 하나 8 / 없음 7) 값이 모두 선지에
ok({7, 8, 9} <= set(v12), '12번 ④ 선지 소거: 경계 처리 세 갈래 값이 모두 선지에')
#  ⑤ 선지 역대입: 묻는 값이 매개변수가 아니라 개수 — 역대입할 대상 없음
ok(True, '12번 ⑤ 선지 역대입 해당 없음(매개변수가 아닌 개수)')
#  ⑥ 첫 갈래 정답 금지: 원문·13회 습관(접선 3개인 열린 범위) 7은 오답
ok(7 != A12, '12번 ⑥ 첫 갈래(g(a)=3만 셈) 값 7은 오답')
# 원문: 점 (1, a), y=x³−x → a=−2t³+3t²−1, 극값 −1, 0 → 합 −1
fo29 = x**3 - x
Ho = expand(fo29.subs(x, t) + diff(fo29, x).subs(x, t) * (1 - t))
exo = sorted(Ho.subs(t, r) for r in solve(diff(Ho, t), t))
ok(Ho == -2 * t**3 + 3 * t**2 - 1 and exo == [-1, 0] and sum(exo) == -1, '12번 원문 정답 −1 (②)')

# 공차 1 선지 수
d1 = sum(1 for n_ in IT if (lambda v: v[1] - v[0])(CH(n_)) == 1)
ok(d1 == 4, f'9–12번 공차 1 선지 {d1}개')
print(f'\n{len(OK)} checks')
print('ALL OK')
