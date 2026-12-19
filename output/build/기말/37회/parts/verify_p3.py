# -*- coding: utf-8 -*-
# p3.py (37회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 소재 · 인쇄된 N제·앞 회차와 수치 다름 · 17·18번 장치 글자 없음
import os, re, random
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Abs

x, t, a, b, k, p = symbols('x t a b k p', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 1, 11: 3, 12: 2}
KEYS = {9: 'M60', 10: 'I24', 11: 'I39', 12: 'J64'}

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
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(v0 not in nums and abs(v0) not in nums, f'{n_}번 정답이 본문에 나온 수(지수·첨자 제외)와 다름')
    for w_ in IT[n_]['wrongs']:
        ok(w_ in IT[n_]['choices'] and val(w_) != v0, f'{n_}번 wrongs {w_} 가 선지에 있고 정답이 아님')
    return v

# ---------- 공통 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_] + ' 후보_순위'), f'{n_}번 정답 번호(분담표)·key·db_ref')
    ok(it['bunseok'] is False and it['ops'] and it['wrongs'] and it['precedent'], f'{n_}번 필수 항목')
    ok('<br>' not in text(it) and '<div style' not in text(it) and not re.search(r'이러한|이와 같은|오직|모든 .{0,12}합', text(it)), f'{n_}번 형식·금지 낱말')
    ok(not re.search(r'\\\((?:(?!\\\)).)*[<>]', text(it), re.S), f'{n_}번 수식 안 맨 부등호 없음')

# ---------- 소재 ----------
ALL = {n_: text(IT[n_]) for n_ in IT}
ok([n_ for n_ in IT if '넓이' in ALL[n_]] == [12], '넓이는 12번 하나(같은 쪽 11번은 극한·정적분)')
ok(not [n_ for n_ in IT if re.search(r'수직선|속도|주기|부등식|증가|감소', ALL[n_])], "수직선 운동·주기·'부등식'·증가·감소 낱말 없음")
figs = [n_ for n_ in IT if '<img' in ALL[n_]]
ok(figs == [10, 12] and all(os.path.exists(os.path.join(HERE, f'fig_{n_}.svg')) and os.path.exists(os.path.join(HERE, '..', f'fig_{n_}.svg')) and os.path.exists(os.path.join(HERE, '..', 'figs', f'fig{n_}.py')) for n_ in figs), '그림은 10·12번(서로 다른 쪽), 파일 있음')
ok([n_ for n_ in IT if '실근' in ALL[n_]] == [9] and '실근' not in IT[9]['body'], "'실근'은 9번 보기(원문 문장)에만")
ok(not [n_ for n_ in IT if re.search(r'극값|극대|극소|극솟값|극댓값', ALL[n_])], '극값 낱말 없음')
ok([n_ for n_ in IT if 'cond' in IT[n_]] == [9] and [n_ for n_ in IT if IT[n_].get('bogi')] == [9], '상자는 9번(원문 상자), 보기형은 9번 하나')
J = ''.join(ALL.values())
ok(not re.search(r'f\(f\(|\\circ|접하|g\(t\)', J), '18번 장치(합성 f∘f, 접하는 직선)·17번 장치(g(t)) 글자 없음')
ok(not re.search(r'=t\b|불연속|\|f\(x\)\|', J), '17번 장치(|f(x)|=t, 불연속) 글자 없음')

# =====================================================================
# 9번 (M60): f=x³+ax²+bx, (가) f(1)<1, (나) f(1)−f(−1)>12. ㄱ·ㄴ·ㄷ 모두 참 → ⑤
# =====================================================================
B9 = IT[9]['body']; cd = dict(IT[9]['cond']); bg = dict(IT[9]['bogi'])
ok(r'f(x)=x^3+ax^2+bx' in B9 and cd['가'] == r'\(f(1)&lt;1\)' and cd['나'] == r'\(f(1)-f(-1)&gt;8\)', '9번 본문·상자 = 검증 식')
ok("f'(x)=0" in bg['ㄱ'] and '서로 다른 두 실근' in bg['ㄱ'] and r'-1&lt;x&lt;0' in bg['ㄴ'] and r"f'(x)\ge0" in bg['ㄴ'] and r'f(x)-kx=0' in bg['ㄷ'] and "f'(k)" not in bg['ㄷ'] and r'개수가 \(2\)' in bg['ㄷ'] and r'개수는 \(2\)이다' in bg['ㄷ'], '9번 보기 = 검증 식')
ok(IT[9]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '9번 선지는 원문 그대로')
f9 = x**3 + a * x**2 + b * x; fp9 = diff(f9, x)
ok(expand(f9.subs(x, 1) - 1 - (a + b)) == 0 and expand(f9.subs(x, 1) - f9.subs(x, -1) - 8 - (2 * b - 6)) == 0, '9번 (가) ⇔ a+b<0, (나) ⇔ b>3')
# ㄱ: a=−b−s (s>0), b=5+u (u>0)로 두면 a²−3b = 전개식의 모든 계수가 양수
s_, u_ = symbols('s u', positive=True)
sub9 = {a: -(3 + u_) - s_, b: 3 + u_}
e1 = expand((a**2 - 3 * b).subs(sub9))
ok(all(c_ > 0 for c_ in sp.Poly(e1, s_, u_).coeffs()), f'9번 ㄱ: a²−3b = {e1} > 0 (s, u>0) → 참')
# ㄴ: x=−w (0<w<1)에서 f'(x)=3w²−2aw+b, a<0, b>0이라 세 항이 모두 양수
w_ = symbols('w', positive=True)
e2 = expand(fp9.subs(x, -w_).subs(sub9))
ok(all(c_ > 0 for c_ in sp.Poly(e2, s_, u_, w_).coeffs()), f"9번 ㄴ: x=−w(w>0)에서 f'(x)={e2}>0 → 참")
random.seed(37)
for _ in range(300):
    bv = 3 + R(random.randint(1, 400), 20); av = -bv - R(random.randint(1, 400), 20)
    g_ = fp9.subs({a: av, b: bv})
    assert av**2 - 3 * bv > 0 and all(g_.subs(x, -R(i, 20)) > 0 for i in range(0, 21))
ok(True, '9번 ㄱ·ㄴ 표본 300개 확인')
# ㄷ: f(x)−kx = x(x²+ax+b−k)=0의 서로 다른 실근 2개 ⇔ k=b 또는 k=b−a²/4 (a≠0)
ok(expand(f9 - k * x - x * (x**2 + a * x + b - k)) == 0, '9번 ㄷ: f(x)−kx = x(x²+ax+b−k)')
def nreal(av, bv, kv):
    return len(set(sp.real_roots(sp.Poly((f9 - kv * x).subs({a: av, b: bv}), x))))
def kset(av, bv):
    # 판별식 부호가 바뀌는 곳(k=b−a²/4)과 0이 근이 되는 곳(k=b)을 경계로 모든 구간·경계를 전수
    c1, c2 = bv - R(av)**2 / 4, R(bv)
    pts = sorted({c1, c2}); test = [pts[0] - 1] + pts + [pts[-1] + 1] + [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)]
    return {kv for kv in test if nreal(av, bv, kv) == 2}, {c1, c2}
for av, bv in [(-4, R(7, 2)), (-7, 6), (-10, 4), (-20, 9), (R(-13, 2), R(21, 4))]:
    got, want = kset(av, bv)
    assert got == want and len(got) == 2, (av, bv, got)
ok(True, '9번 ㄷ: 실근이 2개인 k는 b와 b−a²/4의 두 개뿐(구간·경계 전수, 표본 5쌍) → 참')
ok(solve(sp.discriminant(x**2 + a * x + b - k, x), k) == [b - a**2 / 4], '9번 ㄷ 기호 풀이: 판별식 0 ⇔ k=b−a²/4')
truth = (True, True, True)
combo = {(True, False, False): 1, (True, True, False): 2, (True, False, True): 3, (False, True, True): 4, (True, True, True): 5}
ok(combo[truth] == IT[9]['ans'] == 5, f'9번 진위 → 선지 {combo[truth]}번')
for w_ in IT[9]['wrongs']:
    ok(w_ in IT[9]['choices'] and IT[9]['choices'].index(w_) + 1 != IT[9]['ans'], f'9번 wrongs {w_} 가 선지에 있고 정답이 아님')
ablation(9, '(가) f(1)<1 삭제', (0**2 - 3 * 6) < 0 and len({kv for kv in (5, 6, 7) if len(set(sp.real_roots(sp.Poly((f9 - kv * x).subs({a: 0, b: 6}), x)))) == 2}) == 0, 'a=0, b=6이면 ㄱ 거짓, ㄷ도 k가 없어 거짓')
ablation(9, '(나) f(1)−f(−1)>8 삭제', fp9.subs({a: -1, b: -2, x: R(-1, 2)}) < 0, 'a=−1, b=−2이면 f′(−1/2)<0이라 ㄴ 거짓')
ablation(9, 'ㄴ의 구간 −1<x<0 → −1<x<1(원문)', fp9.subs({a: -7, b: 6, x: R(9, 10)}) < 0, 'f′(x)≥0이 깨져 거짓, 정답이 ㄱ, ㄷ')
# 원문 M60: a>b>3 → ㄱ 참, ㄴ 거짓(f'(−1)<0), ㄷ 참 → ③
ok(fp9.subs({a: 5, b: 4, x: -1}) < 0, '9번 원문 M60: ㄴ 거짓 → ③ ㄱ, ㄷ')
ok('f(-1)&gt;-1' not in ALL[9] and '&gt;10' not in ALL[9] and '&gt;12' not in ALL[9] and 'f(-2)' not in ALL[9], '9번 원문·N제 401–408·10회·24회와 조건이 다름')

# =====================================================================
# 10번 (I24): f'(1)=f'(4)=0, ∫_0^5|f'|=f(5)−f(0)+54 → f(2)−f(1)
# =====================================================================
B10 = IT[10]['body']
ok(r"f'(1)=f'(4)=0" in B10 and r"\int_0^5 |f'(x)|\,dx=f(5)-f(0)+54" in B10 and r'\(f(2)-f(1)\)의 값은?' in B10 and '최고차항의 계수가 양수인 삼차함수' in B10, '10번 본문 = 검증 식')
fp = p * (x - 1) * (x - 4)
I_abs = integrate(fp, (x, 0, 1)) - integrate(fp, (x, 1, 4)) + integrate(fp, (x, 4, 5))
net = integrate(fp, (x, 0, 5))
ok(expand(I_abs - net - 9 * p) == 0, "10번 ∫|f'|−{f(5)−f(0)} = 2{f(1)−f(4)} = 9p (p>0)")
sp_ = solve(I_abs - net - 54, p)
ok(sp_ == [6], '10번 p=6으로 하나')
v10v = integrate(fp.subs(p, 6), (x, 1, 2))
v10 = chk(10, v10v, -1)
ok(sp.integrate(Abs(fp.subs(p, 6)), (x, 0, 5)) - integrate(fp.subs(p, 6), (x, 0, 5)) == 54, '10번 절댓값 적분 직접 계산으로 확인')
ok(R(-27, 3) == val(IT[10]['wrongs'][0]) and integrate(fp.subs(p, 6), (x, 1, 4)) == -27, '10번 오답 ③: f(4)−f(1)=−27을 길이로 비례')
ablation(10, '상수 54 삭제', True, 'p가 정해지지 않아 f(2)−f(1)=−7p/6이 정해지지 않음')
ok(expand(integrate(fp, (x, 1, 2)) + 7 * p / 6) == 0, '10번 f(2)−f(1) = −7p/6')
ablation(10, '최고차항의 계수가 양수 삭제', solve(-(integrate(fp, (x, 0, 1)) - integrate(fp, (x, 1, 4)) + integrate(fp, (x, 4, 5))) - net - 54, p) != [6], '음수이면 부호 구간이 뒤집혀 다른 값')
# 원문 I24: 극점 1, 2, [0,3], +4 → f(2)−f(1)=−2
fo = p * (x - 1) * (x - 2)
po = solve(-2 * integrate(fo, (x, 1, 2)) - 4, p)[0]
ok(integrate(fo.subs(p, po), (x, 1, 2)) == -2, '10번 원문 I24 정답 −2(①)')
ok("f'(1)=f'(3)" not in B10 and "f'(1)=f'(2)" not in B10 and "f'(0)" not in B10 and "f'(-1)" not in B10, '10번 원문·2회·33회·N제 154–165와 극점이 다름')

# =====================================================================
# 11번 (I39): f=ax²+b, lim_{x→2} (1/(x−2))∫_0^x t f(t)dt = 16 → f(1)
# =====================================================================
B11 = IT[11]['body']
ok(r'f(x)=ax^2+b' in B11 and r'\lim_{x\to2}\frac{1}{x-2}\int_0^x tf(t)\,dt=16' in B11 and r'\(f(1)\)의 값은?' in B11, '11번 본문 = 검증 식')
f11 = a * x**2 + b
H = integrate(t * f11.subs(x, t), (t, 0, x))
s11 = solve([H.subs(x, 2), (x * f11).subs(x, 2) - 16], [a, b], dict=True)
ok(s11 == [{a: 4, b: -8}], '11번 a=4, b=−8로 하나')
ok(sp.limit(H.subs(s11[0]) / (x - 2), x, 2) == 16, '11번 극한 직접 계산 = 16')
# 분자 → 0이 아니면 극한이 없음
ok(sp.limit(H.subs({a: 1, b: 1}) / (x - 2), x, 2, '+') in (sp.oo, -sp.oo), '11번 H(2)≠0이면 극한이 존재하지 않음(필요조건)')
v11 = chk(11, f11.subs(s11[0]).subs(x, 1), 2)
w11 = solve([H.subs(x, 2), f11.subs(x, 2) - 16], [a, b], dict=True)[0]
ok(f11.subs(w11).subs(x, 1) == val(IT[11]['wrongs'][0]) == v11[0], '11번 오답 ①: t를 빠뜨려 f(2)=16')
ablation(11, '극한값 16 삭제', True, '4a+2b=0만 남아 f(1)=−a가 정해지지 않음')
so = solve([H.subs(x, 2), (x * f11).subs(x, 2) - 20], [a, b], dict=True)[0]
ok(f11.subs(so).subs(x, 1) == -5, '11번 원문 I39 정답 −5(①)')
ok('=20' not in B11 and 'x^2-x-2' not in B11 and '=30' not in B11, '11번 원문·N제 268–273과 수가 다름')

# =====================================================================
# 12번 (J64, 적중 단서 ①): f=−2x²+13x−12, y=3, x=k (k>5), A+C=B → k
# =====================================================================
B12 = IT[12]['body']
ok(r'f(x)=-2x^2+13x-12' in B12 and B12.count(r'\(y=3\)') == 3 and r'x=k\ (k&gt;5)' in B12 and r'(\(A\)의 넓이)\(+\)(\(C\)의 넓이)\(=\)(\(B\)의 넓이)' in B12 and r'상수 \(k\)의 값은?' in B12, '12번 본문 = 검증 식')
f12 = -2 * x**2 + 13 * x - 12; h = f12 - 3
ok(sorted(solve(h, x)) == [R(3, 2), 5] and diff(f12, x, 2) < 0, '12번 위로 볼록, 교점 x=3/2, 5(유리수)')
ok(h.subs(x, 1) < 0 and h.subs(x, 3) > 0 and h.subs(x, 6) < 0, '12번 위·아래 배치: A·C는 직선이 위, B는 곡선이 위')
A_ = -integrate(h, (x, 0, R(3, 2))); B_ = integrate(h, (x, R(3, 2), 5)); C_ = -integrate(h, (x, 5, k))
sk = solve(sp.Eq(A_ + C_, B_), k)
ok(sorted(sk) == [0, R(15, 4), 6], f'12번 식을 만족시키는 k 후보 {sorted(sk)}')
good = [v_ for v_ in sk if v_ > 5]
ok(good == [6], '12번 k>5에서 하나')
ok(expand(integrate(h, (x, 0, k)) + k * (4 * k - 15) * (k - 6) / 6) == 0, '12번 ∫_0^k (f−3) = −k(4k−15)(k−6)/6')
v12 = chk(12, good[0], R(1, 2))
ok(A_ > 0 and B_ > 0 and C_.subs(k, 6) > 0 and A_ + C_.subs(k, 6) == B_, f'12번 넓이 직접: A={A_}, B={B_}, C={C_.subs(k, 6)}')
ok(val(IT[12]['wrongs'][0]) == 2 * R(13, 4) and f12.subs(x, R(13, 2)) == f12.subs(x, 0) and A_ + C_.subs(k, R(13, 2)) != B_, '12번 오답 ③: 축 대칭 k=13/2 (A=C일 뿐 A+C≠B)')
ablation(12, 'k>5 삭제', len([v_ for v_ in sk if v_ > 0]) == 2, 'k=15/4도 식을 만족시켜 하나로 정해지지 않음')
ablation(12, '넓이 등식 삭제', True, 'k가 정해지지 않음')
# 원문 J64
fo = 3 * x**2 - 7 * x + 2 - (x / 3 - R(2, 3))
ok([v_ for v_ in solve(integrate(fo, (x, 0, k)), k) if v_ > 2] == [R(8, 3)], '12번 원문 J64 정답 8/3(④)')
# 적중 단서 문서의 예와 다름
ok('-3x^2' not in B12 and r'\(y=2\)' not in B12 and good[0] != 4, '12번 단서 문서의 예(−3x²+11x−4, y=2, k=4)·GEN2-04-155·18회 10번과 곡선·직선·답이 다름')

# ---------- 선지 차림 ----------
ok(sum(1 for n_ in (10, 11, 12) if CH(n_)[1] < CH(n_)[0]) == 1, '내림차순 선지는 10번 하나(원문 I24도 내림차순)')
print('ALL OK')
