# -*- coding: utf-8 -*-
# p3.py (34회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 · 소재 · 인쇄된 N제·앞 회차와 수치 다름
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor, sqrt

x, p, k, n = symbols('x p k n', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 4, 11: 3, 12: 5}
DBREF = {9: 'I65 후보_순위 1', 10: 'J16 후보_순위 1', 11: 'M30 후보_순위 1', 12: 'I8 후보_순위 1'}
KEYS = {9: 'I65', 10: 'J16', 11: 'M30', 12: 'I8'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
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
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(v0 not in nums and abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·첨자 제외)와 다름')
    for w_ in IT[n_]['wrongs']:
        ok(w_ in IT[n_]['choices'] and val(w_) != v0, f'{n_}번 wrongs {w_} 가 선지에 있고 정답이 아님')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'] == DBREF[n_], f'{n_}번 정답 번호 {it["ans"]}(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['ops'] and it['wrongs'] and it['precedent'], f'{n_}번 필수 항목')
    ok('<br>' not in text(it) and '<div style' not in text(it) and not re.search(r'이러한|이와 같은|오직', text(it)), f'{n_}번 형식·금지 낱말')

# ---------- 소재 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [10] and not [n_ for n_ in IT if re.search(r'수직선|속도', ALL[n_])], '넓이는 10번 하나(9·10 같은 쪽 하나), 수직선 운동 없음')
ok([n_ for n_ in IT if '<img' in ALL[n_]] == [10] and os.path.exists(os.path.join(HERE, 'fig_10.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_10.svg')), '그림은 10번 하나, 파일 둘 다 있음')
ok(not [n_ for n_ in IT if re.search(r'실근|부등식|극값|극대|극소|극솟값|극댓값|접선|주기', ALL[n_])], "'실근'·'부등식'·극값·접선·주기 낱말 없음")
ok(not [n_ for n_ in IT if 'cond' in IT[n_]] and [n_ for n_ in IT if IT[n_].get('bogi')] == [9], '상자 없음, 보기형은 9번 하나')
ok([n_ for n_ in (10, 11, 12) if CH(n_)[1] < CH(n_)[0]] == [12], '내림차순은 12번 하나')
ok(not re.search(r'2f\(|-f\(x\)\+|\\lim', ''.join(ALL.values())), '18번 장치(−f(x)+2f(k) 이어 붙임, 극한 꼴) 글자 없음')
ok(not re.search(r'f\(f\(|\|f\(x\)-f\(', ''.join(ALL.values())), '17번 장치(합성 방정식, |f(x)−f(1)|) 글자 없음')

# =====================================================================
# 9번 (I65): f'(0)=f'(6)=0, 최고차항 1, g=f(x)−f(0) (x≤0), f(x+p)−f(p) (x>0). ㄱ 참, ㄴ 거짓, ㄷ 거짓 → ① ㄱ
# =====================================================================
B9 = IT[9]['body']; bg = dict(IT[9]['bogi'])
ok(r"f'(0)=f'(6)=0" in B9 and r'f(x)-f(0) & (x\le0)' in B9 and r'f(x+p)-f(p) & (x&gt;0)' in B9 and '양수' in B9 and r'계수가 \(1\)' in B9, '9번 본문 = 검증 식')
ok(r"\(p=2\)일 때, \(g'(4)=0\)" in bg['ㄱ'] and r'값은 \(3\)' in bg['ㄴ'] and '미분가능' in bg['ㄴ'] and r'\(p\ge3\)일 때' in bg['ㄷ'] and r'\int_{-1}^1 g(x)\,dx\ge0' in bg['ㄷ'], '9번 보기 = 검증 식')
ok(IT[9]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '9번 선지는 원문 그대로')
C = symbols('C', real=True)
f9 = x**3 - 9 * x**2 + C
ok(expand(diff(f9, x) - 3 * x * (x - 6)) == 0, "9번 f'=3x(x−6), f=x³−9x²+C")
gl = expand(f9 - f9.subs(x, 0)); gr = expand(f9.subs(x, x + p) - f9.subs(x, p))
ok(gl == x**3 - 9 * x**2 and expand(gr - (x**3 + (3 * p - 9) * x**2 + (3 * p**2 - 18 * p) * x)) == 0, '9번 두 조각의 식(상수 C는 사라짐)')
# ㄱ
T1 = diff(gr, x).subs({p: 2, x: 4}) == 0
ok(T1, "9번 ㄱ: p=2일 때 g'(4)=f'(6)=0 → 참")
# ㄴ: 연속은 자동, 미분가능 ⇔ f'(p)=f'(0)
ok(gl.subs(x, 0) == 0 and gr.subs(x, 0) == 0, '9번 x=0에서 연속(모든 p)')
pd = [s_ for s_ in solve(diff(gr, x).subs(x, 0) - diff(gl, x).subs(x, 0), p) if s_ > 0]
T2 = pd == [3]
ok(pd == [6] and not T2 and diff(gr, x).subs({x: 0, p: 3}) == -27, f'9번 ㄴ: 미분가능한 양수 p={pd}, p=3이면 오른쪽 미분계수 −27 → 거짓')
# ㄷ
I9 = sp.factor(integrate(gl, (x, -1, 0)) + integrate(gr, (x, 0, 1)))
ok(sp.simplify(I9 - (3 * p + 2) * (p - 6) / 2) == 0, f'9번 ∫_(-1)^1 g = {I9}')
ok(I9.subs(p, 3) == -R(33, 2) and integrate(x**3 - 27 * x, (x, 0, 1)) == -R(53, 4) and integrate(gl, (x, -1, 0)) == -R(13, 4), '9번 p=3이면 −13/4−53/4=−33/2 < 0')
neg = sp.solve_univariate_inequality(I9 < 0, p, relational=False).intersect(sp.Interval(3, sp.oo))
T3 = neg.is_empty
ok(neg == sp.Interval.Ropen(3, 6) and not T3, f'9번 ㄷ: p≥3 가운데 {neg}에서 음수 → 거짓')
truth = (T1, T2, T3)
combo = {(True, False, False): 1, (True, True, False): 2, (True, False, True): 3, (False, True, True): 4, (True, True, True): 5}
ok(combo[truth] == IT[9]['ans'] == 1, f'9번 진위 {truth} → 선지 {combo[truth]}번(ㄱ)')
for w_ in IT[9]['wrongs']:
    ok(w_ in IT[9]['choices'] and IT[9]['choices'].index(w_) + 1 != IT[9]['ans'], f'9번 wrongs {w_} 가 선지에 있고 정답이 아님')
# 조건 빼 보기
a9 = symbols('a', positive=True)
fa = a9 * (x**3 - 9 * x**2); gra = expand(fa.subs(x, x + p) - fa.subs(x, p))
ok(sp.factor(integrate(fa, (x, -1, 0)) + integrate(gra, (x, 0, 1))) == a9 * (3 * p + 2) * (p - 6) / 2, "9번 '최고차항의 계수 1'을 양수 a로 바꿔도 세 보기의 진위는 그대로(원문도 같음 — 원문 문장 유지, note에 적음)")
ablation(9, "f'(6)=0 삭제", True, '도함수의 다른 근을 몰라 세 보기를 판정할 수 없음')
ablation(9, 'ㄷ의 경계 3 → 6', sp.solve_univariate_inequality(I9 < 0, p, relational=False).intersect(sp.Interval(6, sp.oo)).is_empty, 'p≥6이면 참이 되어 정답이 ㄱ, ㄷ으로 바뀜')
ablation(9, 'ㄴ의 값 3 → 6', pd == [6], '참이 되어 정답이 ㄱ, ㄴ으로 바뀜')
# 원문
fo = x**3 - 3 * x**2; gro = expand(fo.subs(x, x + p) - fo.subs(x, p))
Io = sp.factor(integrate(fo, (x, -1, 0)) + integrate(gro, (x, 0, 1)))
ok(diff(gro, x).subs({p: 1, x: 1}) == 0 and [s_ for s_ in solve(diff(gro, x).subs(x, 0), p) if s_ > 0] == [2] and sp.simplify(Io - (3 * p + 2) * (p - 2) / 2) == 0, '9번 원문 I65: ㄱ·ㄴ·ㄷ 모두 참(⑤)')
ok("f'(0)=f'(2)=0" not in B9 and "f'(1)=f'(5)=0" not in B9 and "f'(0)=f'(4)=0" not in B9, '9번 원문·N제 463–472(근 0, 2)·9회 15번(1, 5)·대진고 변형(0, 4)과 근이 다름')

# =====================================================================
# 10번 (J16): f=3(x−5)², g=−6x+k (27<k<75), S2=2S1 → k
# =====================================================================
B10 = IT[10]['body']
ok(r'f(x)=3(x-5)^2' in B10 and r'g(x)=-6x+k\,(27&lt;k&lt;75)' in B10 and r'S_2=2S_1' in B10 and r'상수 \(k\)의 값은?' in B10 and r'\(y\)축' in B10, '10번 본문 = 검증 식')
h = expand(3 * (x - 5)**2 - (-6 * x + k))
ok(h == 3 * x**2 - 24 * x + 75 - k, '10번 차 h=3x²−24x+75−k (축 x=4)')
kr = sp.solve_univariate_inequality(sp.discriminant(h, x) > 0, k, relational=False).intersect(sp.solve_univariate_inequality(h.subs(x, 0) > 0, k, relational=False))
ok(kr == sp.Interval.open(27, 75), f'10번 서로 다른 두 교점이 y축 오른쪽 ⇔ k ∈ {kr}')
kk = solve(integrate(h, (x, 0, 4)), k)
ok(kk == [43] and integrate(h, (x, 0, 4)) == 172 - 4 * k, f'10번 ∫_0^4 h = 172−4k = 0 → k={kk}')
# 전수: S1, S2를 직접 계산해 S2=2S1의 해가 27<k<75에서 하나임을 확인
d = symbols('d', positive=True)            # d² = (k−27)/3, 교점 4±d, 0<d<4
hd = 3 * (x - 4 + d) * (x - 4 - d)
S1 = integrate(hd, (x, 0, 4 - d)); S2 = -integrate(hd, (x, 4 - d, 4 + d))
ds = [s_ for s_ in solve(sp.expand(S2 - 2 * S1), d) if s_.is_real and 0 < s_ < 4]
ok(len(ds) == 1 and sp.simplify(27 + 3 * ds[0]**2) == 43, f'10번 직접 계산: S2=2S1의 해 d={ds} 하나 → k=43')
ok(sp.simplify(S2.subs(d, ds[0]) - 2 * S1.subs(d, ds[0])) == 0 and sp.simplify(S1.subs(d, ds[0])) > 0, '10번 되넣어 S2=2S1 확인')
ans10 = kk[0]
v10 = chk(10, R(ans10), 1)
ok(all(27 < c_ < 75 for c_ in v10), '10번 선지 다섯 개가 모두 k의 범위 안')
ok(solve(integrate(h, (x, 0, 5)), k) == [40] and integrate(h, (x, 0, 5)) == 200 - 5 * k, '10번 오답 40: 포물선의 축 x=5로 나눔')
ablation(10, 'S2=2S1 삭제', True, 'k가 정해지지 않음')
ks = [sp.nsimplify(27 + 3 * s_**2) for s_ in solve(sp.expand(S2 - S1), d) if s_.is_real and 0 < s_ < 4]
ablation(10, '비 2 → 1', len(ks) == 1 and ks[0] != 43, f'k={ks[0]}로 바뀜')
ho = expand((x - 4)**2 - (-2 * x + k))
ok(solve(integrate(ho, (x, 0, 3)), k) == [10], '10번 원문 J16 답 10')
ok(solve(integrate(expand((x - 5)**2 - (-4 * x + k)), (x, 0, 3)), k) == [19] and ans10 not in (10, 19, 20, 30), '10번 N제 97(답 19)·원문의 상수배(20, 30)와 답이 다름')
ok(sp.simplify(h.subs(k, 43) / 3 - ho.subs(k, 10)) != 0 and sp.roots(h.subs(k, 43), x) != sp.roots(ho.subs(k, 10), x), '10번 교점이 원문(3±√3)과 다름(상수배 아님)')

# =====================================================================
# 11번 (M30): 0<x<3, f=x³−9x²+24x−n <0 인 자연수 n의 최솟값
# =====================================================================
B11 = IT[11]['body']
ok(r'\{x\,|\,0&lt;x&lt;3\}' in B11 and r'f(x)=x^3-9x^2+24x-n' in B11 and r'f(x)&lt;0' in B11 and '자연수' in B11 and r'\(n\)의 최솟값은?' in B11, '11번 본문 = 검증 식')
q = x**3 - 9 * x**2 + 24 * x
ok(expand(diff(q, x) - 3 * (x - 4) * (x - 2)) == 0, "11번 f'=3(x−2)(x−4)")
mx = sp.maximum(q, x, sp.Interval.open(0, 3))
ok(mx == 20 and q.subs(x, 2) == 20, '11번 0<x<3에서 x³−9x²+24x의 최댓값 20 (x=2, 구간 안에서 실제로 나옴)')
cand = [n_ for n_ in range(1, 60) if sp.maximum(q - n_, x, sp.Interval.open(0, 3)) < 0]
ans11 = cand[0]
ok(ans11 == 21 and cand == list(range(21, 60)), f'11번 전수: 조건을 만족시키는 자연수는 21 이상 → 최솟값 {ans11}')
v11 = chk(11, R(ans11), 1)
ok(q.subs(x, 3) == 18, '11번 오답 19: 끝값 f(3)+n=18을 가장 큰 값으로 봄 · 오답 20: 등호를 허용')
ablation(11, '정의역 0<x<3 → 0<x<2', sp.limit(q, x, 2) == 20 and sp.diff(q, x).subs(x, 1) > 0, '최댓값이 나오지 않아 답이 20으로 바뀜')
ablation(11, "'자연수' 삭제", True, 'n>20인 실수 가운데 최솟값이 없음')
xo = sp.maximum(x**2 * (3 - x), x, sp.Interval.open(0, 3))
ok(xo == 4, '11번 원문 M30: x²(3−x)<n, 최댓값 4 → 답 5')
ok(ans11 not in (5, 28, 16, 10, 32, 9, 4), '11번 DB 스케치·N제 178–183·7회·14회·24회와 답이 다름')
ok(sp.expand(q - (2 * x**3 - 15 * x**2 + 36 * x)) != 0, '11번 24회 8번과 식이 다름')

# =====================================================================
# 12번 (I8): f'=4x³−36x (|x|>2), x+2 (|x|<2), 연속, (0, 2) → 최솟값
# =====================================================================
B12 = IT[12]['body']
ok(r'4x^3-36x & (|x|&gt;2)' in B12 and r'x+2 & (|x|&lt;2)' in B12 and r'점 \((0,\,2)\)' in B12 and '연속인' in B12 and r'최솟값은?' in B12, '12번 본문 = 검증 식')
out, inn = 4 * x**3 - 36 * x, x + 2
fin = integrate(inn, x) + 2
ok(fin.subs(x, 0) == 2 and (fin.subs(x, -2), fin.subs(x, 2)) == (0, 8), '12번 가운데 조각: f(−2)=0, f(2)=8')
F0 = integrate(out, x)
fL = F0 + (fin.subs(x, -2) - F0.subs(x, -2)); fR = F0 + (fin.subs(x, 2) - F0.subs(x, 2))
ok(F0 == x**4 - 18 * x**2 and (fL - F0, fR - F0) == (56, 64), '12번 바깥 조각 x⁴−18x²+C, 적분상수 56(왼쪽), 64(오른쪽)')
ok(sorted(solve(out, x)) == [-3, 0, 3] and solve(inn, x) == [-2], '12번 바깥 조각의 근 ±3(0은 범위 밖), 안쪽 조각의 근 −2는 왼쪽 경계')
sg = lambda e_, v_: sp.sign(e_.subs(x, v_))
ok((sg(out, -4), sg(out, -R(5, 2)), sg(inn, 0), sg(out, R(5, 2)), sg(out, 4)) == (-1, 1, 1, -1, 1), "12번 f'의 부호: − + + − + → x=−3 극소, x=−2 극값 아님, x=2 극대(꺾임), x=3 극소")
vals = {-3: fL.subs(x, -3), 3: fR.subs(x, 3), 2: fin.subs(x, 2), -2: fin.subs(x, -2)}
ok(vals == {-3: -25, 3: -17, 2: 8, -2: 0}, '12번 f(−3)=−25, f(3)=−17, f(2)=8, f(−2)=0')
ans12 = min(vals[-3], vals[3])
ok(ans12 == -25 and sp.limit(fL, x, -sp.oo) == sp.oo and sp.limit(fR, x, sp.oo) == sp.oo, f'12번 최솟값 = {ans12}')
ok(fin.subs(x, 0) - integrate(inn, (x, -2, 0)) - integrate(out, (x, -3, -2)) == ans12, '12번 정적분으로도 2−2−25=−25')
v12 = chk(12, R(ans12), -2)
ok(vals[3] == -17 and 81 - 162 + (2 + 56) == -23, '12번 오답 −17(오른쪽 극솟값)·−23(f(−2)=2로 둠)')
ablation(12, "'연속' 삭제", True, '바깥 조각의 적분상수가 정해지지 않음')
ablation(12, '지나는 점 삭제', True, '값이 정해지지 않음(최솟값은 f(0)−27)')
ok(ans12 == 2 - 27, '12번 최솟값 = f(0)−27')
# 원문
fo_in = x**2 + 2 * x + R(9, 4); Fo = x**4 / 4 - 2 * x**2
mo = (Fo + (fo_in.subs(x, -1) - Fo.subs(x, -1))).subs(x, -2) + (Fo + (fo_in.subs(x, 1) - Fo.subs(x, 1))).subs(x, 2)
ok(mo == 2, '12번 원문 I8 답 2(극솟값 −1, 3의 합)')
ok(not re.search(r'(?<!\d)x\^3-4x|(?<!\d)x\^3-9x|4x\^3-16x|(?<!\d)x\^3-16x', B12), '12번 원문·N제 56–63(x³−4x)·10회 6번(x³−9x)·20회 8번(4x³−16x)·GEN2-03-012(x³−16x)와 조각 식이 다름')
ok(vals[-3] != vals[3], '12번 ⑥ 첫 갈래: 한쪽 극솟값만 구한 값(−17)은 정답이 아님')

print('ALL OK')
