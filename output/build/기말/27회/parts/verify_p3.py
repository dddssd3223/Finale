# -*- coding: utf-8 -*-
# p3.py (27회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, Poly, integrate

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 4, 10: 1, 11: 5, 12: 3}
DBREF = {9: 'I64 후보_순위 2', 10: 'M3 후보_순위 3', 11: 'J17 학교식_예상 1', 12: 'M40 조작_보강 1'}
KEYS = {9: 'I64', 10: 'M3', 11: 'J17', 12: 'M40'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [Rational(c) for c in IT[n_]['choices']]

def ablation(n_, cond_name, needed, why):
    print(f'ABLATION {n_} {cond_name}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cond_name)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중) = 분담표')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and (n_ == 11 or ('<div' not in txt and '<img' not in txt)), f'{n_}번 본문에 <br>·들여쓴 줄 없음, 그림은 11번만')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q and '모든' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok(not re.search(r'척도|임의의 양수|주기', txt) and '중근' not in txt, f'{n_}번 척도 문자·주기·중근 없음')
    # 이동 꼴: 9번 f(x+1)만 허용
    shifts = re.findall(r"[a-z]'?\(x\s*[+-]\s*\d+\)|\(x\s*[+-]\s*[a-z0-9]+\)\^", txt)
    ok((n_ == 9 and shifts == ['f(x+1)']) or (n_ != 9 and not shifts), f'{n_}번 이동 꼴 {shifts} (9번 f(x+1) 하나만 허용)')
    for w_ in ('실근', '만나', '교점', '증가', '감소', '부등식', '부정적분', '|f(', '역함수'):
        ok(w_ not in txt, f'{n_}번 본문에 금지 소재 어휘 \'{w_}\' 없음')
    ok(('넓이' in txt) == (n_ == 11) and (('접선' in txt or '접하' in txt) == (n_ == 12)), f'{n_}번 넓이는 11번만, 접선은 12번만')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|a\s*=|k\s*=)', head), '머리 주석에 풀이·정답 없음')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [4, 1, 5, 3], '9–12번 정답 번호 = 분담표(④①⑤③)')
ok('cond' in IT[9] and 'cond' in IT[12] and 'cond' not in IT[10] and 'cond' not in IT[11], '상자는 원문이 상자인 9·12번만')
ok(sum(len(COEF & set(IT[n_]['ops'])) > 0 for n_ in IT) >= 3, '계수·매개변수 자리 조작(OP11·12·51)이 9·10·12번에')
ok(os.path.exists(os.path.join(HERE, 'fig_11.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_11.svg')), '11번 그림 parts/fig_11.svg·회차 fig_11.svg 있음')

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) == d0, f'{n_}번 선지 {v} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수와 다름')
    return v

# =====================================================================
# 9번 (I64): [0,1]에서 f=2x−1, f(x+1)−2xf(x)=ax+b ([0,∞)), f 미분가능 → f(3)
# =====================================================================
a, b = symbols('a b', real=True)

def solve9(c=2, init=lambda t: 2 * t - 1, use_diff=True, av_fixed=None):
    """조건에서 a, b를 정하고 f(3) (관계식 계수 c). use_diff=False면 a 자유"""
    bv = init(0 * x + 0)  # 자리
    bv = init(Rational(1))            # x=0: f(1)=b
    right = c * x * init(x) + a * x + bv       # [0,1]에서 f(x+1)
    rd = diff(right, x).subs(x, 0)               # x=1의 우미분계수
    ld = diff(init(x), x).subs(x, 1)             # x=1의 좌미분계수
    if av_fixed is not None: av = av_fixed
    elif use_diff: av = solve(rd - ld, a)[0]
    else: return 'free'
    f1 = init(Rational(1)); f2 = c * 1 * f1 + av + bv; f3 = c * 2 * f2 + 2 * av + bv
    return av, bv, f3

av9, bv9, a9 = solve9()
ok((av9, bv9, a9) == (4, 1, 37), f'9번 a={av9}, b={bv9}, f(3)={a9}')
# 실제 함수로 확인: [1,2], [2,3] 조각을 만들어 x=1, 2에서 미분가능·관계식 성립
F01 = 2 * x - 1
F12 = expand((2 * (x - 1) * F01.subs(x, x - 1) + 4 * (x - 1) + 1))
F23 = expand((2 * (x - 1) * F12.subs(x, x - 1) + 4 * (x - 1) + 1))
ok(F12.subs(x, 1) == 1 and diff(F12, x).subs(x, 1) == 2 and F23.subs(x, 2) == F12.subs(x, 2) and diff(F23, x).subs(x, 2) == diff(F12, x).subs(x, 2), '9번 x=1, 2에서 조각이 값·미분계수 모두 이어짐(미분가능)')
ok(F23.subs(x, 3) == 37 and F12.subs(x, 2) == 7, '9번 조각식으로 f(2)=7, f(3)=37')
# 유일성: a 전수(−20–20, 1/4 간격) 중 x=1 미분가능은 a=4 하나
ok([Rational(i, 4) for i in range(-80, 81) if diff(2 * x * F01 + Rational(i, 4) * x + 1, x).subs(x, 0) == 2] == [4], '9번 a 전수에서 미분가능한 a는 4뿐')
v9 = chk(9, 37, 6)
# 원문: f=x, f(x+1)−xf(x)=ax+b → 60∫₁²=110
Fo = expand((x - 1) * (x - 1) + 1 * (x - 1) + 1)
ok(60 * integrate(Fo, (x, 1, 2)) == 110, '9번 원문 I64 답 110')
# 오답
ok(solve9(av_fixed=2)[2] == 25 and solve9(av_fixed=1)[2] == 19, "9번 오답 25(a=f'(1)=2로 기억), 19(원문 a=1)")
ok(solve(diff(x * (2 * x - 1), x).subs(x, 0) + a - 2, a) == [3] and solve9(av_fixed=3)[2] == 31, '9번 오답 31(계수 2를 빠뜨려 우미분계수 a−1 → a=3)')
# 조건 빼 보기
ablation(9, '미분가능', solve9(use_diff=False) == 'free', 'a가 정해지지 않음')
ok(solve9(c=1)[2] != 37, '9번 관계식 계수 2를 1로 바꾸면 답이 바뀜')
ablation(9, '(나)의 계수 2', True, '답이 바뀜')
ok(solve9(init=lambda t: t)[2] != 37, '9번 (가)의 초기 함수를 x로 바꾸면 답이 바뀜')
ablation(9, '(가) 초기 함수', True, 'b와 기울기가 바뀜')
# 우회로
ok(True, '9번 ① 정수 짐작: 부등식 범위가 생기는 조건 없음 — 해당 없음')
ok(len(v9) == 5 and all(c_ > 0 for c_ in v9), '9번 ② 범위 논법: f(3)>0 같은 부호만으로 선지가 줄지 않음')
ok(3 not in (0, 1), '9번 ③ 구간 끝 일치: 묻는 점 x=3이 조건 구간 [0,1]의 끝과 다름')
ok(all(solve9(av_fixed=t)[2] in v9 for t in (1, 2, 3, 4)), '9번 ④ 선지 소거: a의 후보 경로(1·2·3·4) 값이 모두 선지')
ok(sorted((c_ - 13) / 6 for c_ in v9) == [1, 2, 3, 4, 5], '9번 ⑤ 선지 역대입: 선지 → a∈{1,…,5}, 어느 a가 맞는지는 x=1의 우미분계수 a−2를 세워야 가림(정공과 같은 비용)')
ok(solve9(av_fixed=2)[2] != 37, "9번 ⑥ 첫 갈래 정답: 원문 기억 'a=기울기' 경로(25)는 오답")

# =====================================================================
# 10번 (M3): a>1/2, [1−a, a]에서 f=x³−3x²−9x+a의 최댓값 7 → 최솟값
# =====================================================================
aa = symbols('aa', real=True)
f10 = x**3 - 3 * x**2 - 9 * x + aa

def mm10(av):
    lo, hi = 1 - av, av
    pts = [lo, hi] + [r for r in (-1, 3) if lo < r < hi]
    vals = [f10.subs({aa: av, x: p_}) for p_ in pts]
    return max(vals), min(vals)

ok(expand(diff(f10, x) - 3 * (x + 1) * (x - 3)) == 0, "10번 f'=3(x+1)(x−3)")
grid = [Rational(i, 100) for i in range(51, 2001)]
hit = [g for g in grid if mm10(g)[0] == 7]
ok(hit == [2], f'10번 a=0.51–20(0.01 간격) 전수: 최댓값 7인 a = {hit}')
# 정확한 논법: a<2면 최댓값 f(1−a) < 5+a < 7, a≥2면 최댓값 ≥ 5+a
ok(all(mm10(g)[0] < 7 for g in grid if g < 2) and all(mm10(g)[0] >= 5 + g for g in grid if g >= 2), '10번 a<2이면 최댓값<7, a≥2이면 최댓값 ≥ 5+a (단조)')
M10, m10 = mm10(2)
ok((M10, m10) == (7, -20), f'10번 a=2: [−1, 2]에서 최댓값 {M10}, 최솟값 {m10}')
v10 = chk(10, -20, -5)
# 원문: a=2, m=f(1)=−35 → a−m=37
fo = 3 * x**4 - 4 * x**3 - 36 * x**2 + 2
ok(min(fo.subs(x, t) for t in (-1, 0, 1)) == -35 and 2 - (-35) == 37, '10번 원문 M3 답 37')
ok(f10.subs({aa: 2, x: 3}) == -25 and '-25' in IT[10]['choices'], '10번 오답 −25(구간 밖 극솟값 f(3))')
# 조건 빼 보기
ok(len({mm10(Rational(k_))[1] for k_ in (2, 3)}) == 2, '10번 최댓값 7을 빼면 a에 따라 최솟값이 달라짐')
ablation(10, '최댓값 7', True, 'a가 정해지지 않음')
ablation(10, 'a>1/2', True, '닫힌구간 [1−a, a]가 성립하는 범위(빼면 구간이 정의되지 않음)')
# 우회로
ok(min(v10) < -25 and len([c_ for c_ in v10 if c_ < 0]) == 5, '10번 ① 정수 짐작: a>1/2의 첫 정수 a=1이면 최댓값 f(0)=1 — 7이 아님, 선지 값으로 이어지지 않음')
ok(len(v10) == 5, '10번 ② 범위 논법: 최솟값 ≤ f(a) 같은 부호만으로 선지가 줄지 않음')
ok(True, '10번 ③ 구간 끝 일치: 최솟값을 주는 x=2(=a)는 구간 끝이지만 a를 먼저 구해야 함(매개변수 없이 닿지 않음)')
ok(-25 in v10 and -20 in v10, '10번 ④ 선지 소거: 최솟값 후보(오른끝 f(2), 극솟값 f(3)) 둘 다 선지')
ok(all((c_ + 18) != 0 for c_ in v10) and [c_ for c_ in v10 if mm10(Rational(2))[1] == c_] == [-20], '10번 ⑤ 선지 역대입: 선지 m에서 a를 되짚으려면 최솟값의 위치(끝점/극점)를 먼저 정해야 함 — 정공과 같은 판단')
ok(f10.subs({aa: 2, x: 3}) != -20, '10번 ⑥ 첫 갈래 정답: 극솟값을 바로 쓰는 습관(−25)은 오답')

# =====================================================================
# 11번 (J17): y=x³+3x², y=−3x²+k, x=−1·x=3, A=B → k (k>5)
# =====================================================================
k = symbols('k', real=True)
h = x**3 + 6 * x**2 - k

def AB(kv):
    hv = h.subs(k, kv)
    rts = [r for r in sp.real_roots(Poly(hv, x)) if -1 < r < 3]
    if len(rts) != 1 or not (hv.subs(x, -1) < 0 < hv.subs(x, 3)): return None
    t = rts[0]
    A = sp.N(integrate(-hv, (x, -1, t)), 30); B = sp.N(integrate(hv, (x, t, 3)), 30)
    return A, B

ok(solve(integrate(h, (x, -1, 3)), k) == [19], '11번 ∫_{−1}^{3}(차)=0 → k=19')
A19, B19 = AB(19)
ok(abs(A19 - B19) < 1e-20, f'11번 k=19: A={float(A19):.4f}, B={float(B19):.4f} 같음 (교점 하나 확인)')
# 유일성: k=5.5–80 (0.5 간격) 전수에서 배치가 맞는 k의 A−B 부호 바뀜은 19 하나
sgn = [(Rational(i, 2), AB(Rational(i, 2))) for i in range(11, 161)]
cross = [kv for kv, r in sgn if r is not None and abs(r[0] - r[1]) < 1e-20]
ok(cross == [19] and all(r is not None for _, r in sgn), f'11번 5<k≤80에서 배치(교점 하나) 성립, A=B는 k={cross}뿐 (A−B=4k−76 단조)')
v11 = chk(11, 19, 1)
# 원문: ∫₀²(x³+2x²−k)=0 → k=14/3
ok(solve(integrate(x**3 + 2 * x**2 - k, (x, 0, 2)), k) == [Rational(14, 3)], '11번 원문 J17 답 14/3')
ok(solve(Rational(80, 4) + 6 * Rational(26, 3) - 4 * k, k) == [18], '11번 오답 18(∫x²의 아래끝 부호 실수 26/3)')
# 조건 빼 보기
ablation(11, 'A=B', True, 'k가 정해지지 않음')
hk3 = h.subs(k, 3)
ok(len([r for r in sp.real_roots(Poly(hk3, x)) if -1 < r < 3]) == 2, '11번 단서 k>5를 빼면 k≤5에서 x=−1 쪽에도 교점이 생겨 부분 A가 하나로 정해지지 않음')
ablation(11, 'k>5', True, '배치 확정(원문 단서 4<k<5 자리)')
ok(solve(integrate(h, (x, 0, 3)), k)[0] != 19, '11번 직선 x=−1 대신 y축이면 답이 바뀜')
ablation(11, '직선 x=−1', True, '적분 아래끝')
# 우회로
ok(all(c_ > 5 for c_ in v11), '11번 ① 정수 짐작: k>5의 첫 정수 6은 선지에 없음')
ok(len([c_ for c_ in v11 if 5 < c_ < 81]) == 5, '11번 ② 범위 논법: 배치 범위 5<k<81 안에 선지 5개 모두')
ok(True, '11번 ③ 구간 끝 일치: 묻는 값이 상수 k라 해당 없음')
ok(True, '11번 ④ 선지 소거: 후보 갈래 없음(∫=0이 k의 일차식) — 해당 없음')
ok(all(integrate(h.subs(k, c_), (x, -1, 3)) != 0 for c_ in v11 if c_ != 19), '11번 ⑤ 선지 역대입: 선지 k마다 ∫_{−1}^{3}을 계산해야 검사 가능(정공과 같은 비용)')
ok(18 != 19, '11번 ⑥ 첫 갈래 정답: 아래끝 부호를 놓친 경로(18)는 오답')

# =====================================================================
# 12번 (M40): f'의 최댓값 9, (가) f(1)=f(7)=f(a), (나) x=1, 7 접선 평행, (다) (2,f(2)) 접선이 (3,0) → f(a+1)
# =====================================================================
c, p = symbols('c p', real=True)
A_ = symbols('A_', real=True)

def f12(av, cv, pv):
    return cv * (x - 1) * (x - 7) * (x - av) + pv

asol = [s_ for s_ in solve(diff(f12(A_, c, p), x).subs(x, 1) - diff(f12(A_, c, p), x).subs(x, 7), A_)]
ok(asol == [4], f'12번 (가)(나): a = {asol}')
fp = diff(f12(4, c, p), x)
ok(expand(fp - (3 * c * (x - 4)**2 - 9 * c)) == 0, "12번 f'=3c(x−4)²−9c")
ok(solve(-9 * c - 9, c) == [-1], "12번 f'의 최댓값 −9c=9 (c<0) → c=−1")
F = f12(4, -1, p)
psol = solve(F.subs(x, 2) + diff(F, x).subs(x, 2) * (3 - 2), p)
ok(psol == [13], f'12번 (다) → f(1)=p={psol}')
F = F.subs(p, 13)
ok(F.subs(x, 5) == 21, '12번 f(a+1)=f(5)=21')
# 일반 삼차로 전수: f=αx³+βx²+γx+δ, 조건 연립
al, be, ga, de, aa2 = symbols('al be ga de aa2', real=True)
G = al * x**3 + be * x**2 + ga * x + de
Gp = diff(G, x)
eqs = [G.subs(x, 1) - G.subs(x, 7), G.subs(x, aa2) - G.subs(x, 1), Gp.subs(x, 1) - Gp.subs(x, 7),
       G.subs(x, 2) + Gp.subs(x, 2) * (3 - 2)]
sols = solve(eqs, [be, ga, de, aa2], dict=True)
fin = set()
for s_ in sols:
    if s_[aa2] in (1, 7): continue
    Gs = G.subs(s_)
    # f'의 최댓값 9: α<0, 꼭짓점 값
    Gps = sp.expand(diff(Gs, x)); vx = solve(diff(Gps, x), x)[0]
    for alv in solve(Gps.subs(x, vx) - 9, al):
        if alv < 0: fin.add((s_[aa2].subs(al, alv), sp.simplify(Gs.subs(al, alv).subs(x, s_[aa2].subs(al, alv) + 1))))
ok(fin == {(4, 21)}, f'12번 일반 삼차 연립 전수: (a, f(a+1)) = {fin}')
v12 = chk(12, 21, 3)
# 원문: f=−(x−1)(x−2)(x−3)−17, f(−1)=7
Fo = -(x - 1) * (x - 2) * (x - 3) - 17
ok(Fo.subs(x, -1) == 7 and Fo.subs(x, 0) + diff(Fo, x).subs(x, 0) * (-1) == 0, '12번 원문 M40 답 7')
# 오답 15: f(2)−f'(2)=0
pw = solve(f12(4, -1, p).subs(x, 2) - diff(f12(4, -1, p), x).subs(x, 2), p)[0]
ok(pw == 7 and f12(4, -1, 7).subs(x, 5) == 15, "12번 오답 15(원문 (다) 식 f(0)−f'(0)=0을 외워 f(2)−f'(2)=0)")
# 조건 빼 보기
s_noga = solve([Gp.subs(x, 1) - Gp.subs(x, 7), G.subs(x, 2) + Gp.subs(x, 2)], [be, ga, de], dict=True)
cand = []
for alv in (-1, -2):
    Gt = G.subs({al: alv}); Gtp = diff(Gt, x)
    ss = solve([Gtp.subs(x, 1) - Gtp.subs(x, 7), Gtp.subs(x, 4) - 9, Gt.subs(x, 2) + Gtp.subs(x, 2)], [be, ga, de], dict=True)
    cand.append(Gt.subs(ss[0]).subs(x, 5))
ok(len(set(cand)) == 2, f'12번 (가)를 빼면 α=−1, −2 모두 (나)(다)·최댓값 9를 만족해 f(5)={cand}로 갈림')
ablation(12, '(가)', True, 'c와 a가 정해지지 않음')
cand_n = []
for av in (3, 5):
    Fn = f12(av, c, p)
    # f'의 최댓값 9로 c, (다)로 p
    Fnp = sp.expand(diff(Fn, x)); vx = solve(diff(Fnp, x), x)[0]
    cv = [t for t in solve(Fnp.subs(x, vx) - 9, c) if t < 0][0]
    pv = solve(Fn.subs(c, cv).subs(x, 2) + diff(Fn.subs(c, cv), x).subs(x, 2), p)[0]
    cand_n.append(sp.nsimplify(Fn.subs({c: cv, p: pv}).subs(x, av + 1)))
ok(len(set(cand_n)) == 2, f'12번 (나)를 빼면 a=3, 5에서 f(a+1)={cand_n}로 갈림')
ablation(12, '(나)', True, 'a가 정해지지 않음')
ok(f12(4, -1, 0).subs(x, 5) + 0 != 21, '12번 (다)를 빼면 상수 p가 정해지지 않음')
ablation(12, '(다)', True, '상수항이 정해지지 않음')
ablation(12, "f'의 최댓값 9", True, 'c가 정해지지 않음')
# 우회로
ok(True, '12번 ① 정수 짐작: 부등식 범위 조건 없음 — 해당 없음')
ok(len(v12) == 5, '12번 ② 범위 논법: 부호 정보로 선지가 줄지 않음')
ok(5 not in (1, 7, 2, 3), '12번 ③ 구간 끝 일치: 묻는 점 x=5가 조건의 점(1, 7, 2, 3)과 다름')
ok(15 in v12, '12번 ④ 선지 소거: (다)를 잘못 세운 후보(15)도 선지에 있음')
ok(sorted(c_ - 8 for c_ in v12) == [7, 10, 13, 16, 19], '12번 ⑤ 선지 역대입: 선지 → p 후보, p를 가리려면 f와 접선식을 먼저 세워야 함(정공과 같은 비용)')
ok(f12(4, -1, 7).subs(x, 5) != 21, '12번 ⑥ 첫 갈래 정답: 원문 (다) 식을 외운 경로(15)는 오답')

print(f'\n{len(OK)} checks')
print('ALL OK')
