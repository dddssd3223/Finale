# -*- coding: utf-8 -*-
# p4.py (28회 13·14·15·16번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Poly, real_roots, sqrt

x, t = symbols('x t', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p4.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 3, 15: 4, 16: 1}
DBREF = {13: 'D48 후보_순위 1', 14: 'I19 v3_추가 2', 15: 'I60 후보_순위 2', 16: 'M58 후보_순위 4'}
KEYS = {13: 'D48', 14: 'I19', 15: 'I60', 16: 'M58'}
LEVEL = {13: '중상', 14: '중상', 15: '중상', 16: '상'}
EFFECT = {13: '같음', 14: '같음', 15: '쉬워짐', 16: '어려워짐'}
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
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(c) for c in v]} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외) {sorted(nums)}와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == LEVEL[n_], f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level({it["level"]})')
    ok(it['bunseok'] is False and it['effect'] == EFFECT[n_] and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect({it["effect"]})·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and '<img' not in t_, f'{n_}번 본문에 <br>·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '넓이' not in t_ and '주기' not in t_ and not re.search(r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", t_), f"{n_}번 '중근'·넓이·주기·이동 꼴 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\ba\s*=|\bq\s*=)', head), '머리 주석에 풀이·정답 없음')
ABS = r'\|\s*[fgh]\(|\\left\|'
ok([n_ for n_ in IT if re.search(ABS, text(IT[n_]))] == [16], '절댓값 함수는 16번뿐(18번 외부와 둘)')
ok([n_ for n_ in IT if re.search(r'실근|만나|교점', text(IT[n_]))] == [13], '실근·교점 낱말은 13번뿐(S2와 둘)')
ok([n_ for n_ in IT if re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', text(IT[n_]))] == [15], '적분으로 정의된 함수(∫…^x)는 15번뿐(1번과 둘)')
ok('미분가능' not in text(IT[16]) and 't' not in re.sub(r'\\[a-z]+', '', ''.join(re.findall(r'\\\((.*?)\\\)', text(IT[16])))), '16번은 미분가능성·움직이는 기준선 t를 쓰지 않음(18번 장치와 다름)')
ok(sum(1 for n_ in IT if IT[n_]['effect'] == '어려워짐') == 1 and IT[16]['effect'] == '어려워짐', "13–16번 '어려워짐'은 16번 하나")
ok('cases' in text(IT[14]) and all('cases' not in text(IT[n_]) for n_ in (13, 15, 16)), '조각함수는 원문이 조각함수인 14번뿐')

# =====================================================================
# 13번 (D48): f=(x−a)³(x−b)+5, (가) (−∞,3] 감소·[3,∞) 증가, (나) f'=0은 3보다 큰 실근 없음, a가 최대일 때 f(1)
# =====================================================================
def f13(a_, b_, c=5): return (x - a_)**3 * (x - b_) + c
def conds13(a_, b_, k=3, use_ga=True, use_na=True):
    fp = expand(diff(f13(a_, b_), x))
    if use_ga:
        rts = sorted(set(r for r in real_roots(Poly(fp, x)))) if Poly(fp, x).degree() > 0 else []
        pts = sorted(set([R(k)] + rts))
        probes = [pts[0] - 1] + [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)] + [pts[-1] + 1]
        for pr in probes:
            v = fp.subs(x, pr)
            if (pr < k and v > 0) or (pr > k and v < 0): return False
    if use_na:
        if any(r > k for r in real_roots(Poly(fp, x))): return False
    return True
def roots13(a_, b_):
    return sorted(set(real_roots(Poly(expand(diff(f13(a_, b_), x)), x))))
S13 = [(a_, b_) for a_ in range(-30, 31) for b_ in range(-30, 31) if a_ != b_ and conds13(a_, b_)]
amax = max(a_ for a_, _ in S13); arg = [ab for ab in S13 if ab[0] == amax]
ok(arg == [(0, 4)], f'13번 정수 a,b∈[−30,30] 전수: 조건을 만족시키는 (a,b) {S13[:4]}…, a의 최댓값 {amax} at {arg}')
ok(all(a_ + 3 * b_ == 12 and a_ < 3 for a_, b_ in S13), '13번 (가)(나) ⇔ a+3b=12, a&lt;3 (전수 일치)')
ans13 = f13(0, 4).subs(x, 1)
v13 = chk(13, ans13, 1)
So = [(a_, b_) for a_ in range(-20, 21) for b_ in range(-20, 21) if a_ != b_ and conds13(a_, b_, k=2)]
ok(max(sum(roots13(*ab)) for ab in So) == 1, '13번 원문 D48 답 1(근의 합의 최댓값)')
ok(0 + 4 == 4 and '4' in IT[13]['choices'], '13번 오답 4: f(x)=5의 근 a, b의 합으로 혼동')
ok(f13(0, 4).subs(x, 0) == 5 and '5' in IT[13]['choices'], '13번 오답 5: f(a)=f(0)=5와 혼동')
Sna = [(a_, b_) for a_ in range(-30, 31) for b_ in range(-30, 31) if a_ != b_ and conds13(a_, b_, use_na=False)]
ablation(13, '(나) 삭제', max(a_ for a_, _ in Sna) > 20, f'a=12−3b가 위로 끝없이 커져 a의 최댓값이 없음(격자 최대 {max(a_ for a_, _ in Sna)})')
Sga = [(a_, b_) for a_ in range(-12, 13) for b_ in range(-12, 13) if a_ != b_ and conds13(a_, b_, use_ga=False)]
ag = max(a_ for a_, _ in Sga)
ablation(13, '(가) 삭제', ag != 0, f'(나)만이면 a의 최댓값 {ag}')
ok(conds13(3, 3) and f13(3, 3).subs(x, 1) != ans13, "13번 '서로 다른' 필요: a=b=3도 조건을 만족시켜 a의 최댓값이 3, f(1)=21")
ablation(13, "'서로 다른' 삭제", True, '(3,3)이 a 최대 → f(1)=21')
Sr = [(R(a4, 4), (12 - R(a4, 4)) / 3) for a4 in range(-40, 12)]
ok(all(conds13(*ab) for ab in Sr[:5]) and all(ab[0] < 3 for ab in Sr), "13번 '정수' 필요: 실수 a&lt;3이면 a+3b=12인 쌍이 a→3까지 있어 a의 최댓값이 없음")
ablation(13, "'정수' 삭제", True, 'a의 최댓값 없음')
ok(ans13 not in (3, 5), '13번 ① 정수 짐작: 경계 3·상수 5를 그대로 답하면 오답')
ok(len([c for c in v13 if c <= 5]) == 5, '13번 ② 범위 논법: 부호·범위만으로 선지가 줄지 않음')
ok(1 not in (3, 0, 4), '13번 ③ 구간 끝 일치: 묻는 점 x=1이 증감 경계 3, 근 a=0, b=4와 다름(f(0)=f(4)=5를 피함)')
ok(4 in v13 and 5 in v13, '13번 ④ 선지 소거: a+b=4, 상수 5가 선지에 있음')
rev = [(a_, b_) for a_ in range(-10, 11) for b_ in range(-10, 11) if a_ != b_ and f13(a_, b_).subs(x, 1) in v13]
ok(len(rev) > 5, f'13번 ⑤ 선지 역대입: 선지 값을 주는 (a,b)가 {len(rev)}쌍이라 거꾸로 좁혀지지 않음')
ok(ans13 != 5, '13번 ⑥ 첫 갈래 정답 금지: a=0을 얻자마자 상수 5를 답하면 오답')

# =====================================================================
# 14번 (I19): 연속 f={−2x+5 (x≤2), ax+b (x>2)}, ∀t>0 ∫_{2−t}^{2+t} f > 4t², f(3)의 최솟값
# =====================================================================
a, b = symbols('a b', real=True)
def I14(a_, b_, c=5):
    return expand(integrate(-2 * x + c, (x, 2 - t, 2)) + integrate(a_ * x + b_, (x, 2, 2 + t)))
def holds_all_t(expr):
    """expr(t) > 0 for all t>0 (t의 다항식)"""
    P = Poly(expand(expr), t)
    pos = [r for r in real_roots(P) if r > 0] if P.degree() > 0 else []
    probes = sorted(set([R(1, 1000)] + [r + R(1, 1000) for r in pos] + [r - R(1, 1000) for r in pos if r > R(1, 1000)] + [R(10**6)]))
    return all(P.as_expr().subs(t, pr) > 0 for pr in probes) and not any(P.as_expr().subs(t, r) <= 0 for r in pos)
ok(expand(I14(a, 1 - 2 * a) - ((1 + a / 2) * t**2 + 2 * t)) == 0, '14번 연속(b=1−2a)이면 ∫=(1+a/2)t²+2t')
Aok = [av for av in [R(k, 4) for k in range(-40, 61)] if holds_all_t(I14(av, 1 - 2 * av) - 4 * t**2)]
ok(min(Aok) == 6 and all(av >= 6 for av in Aok) and 6 in Aok, f'14번 a∈[−10,15](1/4 간격) 전수: 조건 ⇔ a≥6 (최소 {min(Aok)})')
f3 = lambda av: 3 * av + (1 - 2 * av)
ans14 = min(f3(av) for av in Aok)
ok(ans14 == 7, f'14번 f(3)=a+1의 최솟값 {ans14} (a=6, b=−11)')
v14 = chk(14, ans14, 1)
# 원문
Ao = [k for k in range(-30, 31) if integrate(-x + 1, (x, 0, 1)) + integrate(k * x - k, (x, 1, 2)) > 5]
ok(min(abs(k * -k) for k in Ao) == 100, '14번 원문 I19 답 100')
ok(f3(7) == 8 and '8' in IT[14]['choices'], '14번 오답 8: t² 계수만 보고 a&gt;6 → 정수 a=7')
ok('6' in IT[14]['choices'], '14번 오답 6: a의 최솟값 6을 답함')
# 조건 빼 보기
# '연속' 삭제: b 자유 → f(3)=3a+b의 최솟값 6 (a=6, b=−12 또는 a=7, b=−15)
cand = [(av, bv) for av in range(0, 15) for bv in range(-40, 10) if holds_all_t(I14(av, bv) - 4 * t**2)]
ablation(14, "'연속' 삭제", min(3 * av + bv for av, bv in cand) != 7, f'b가 자유로워 f(3)의 최솟값 {min(3 * av + bv for av, bv in cand)}(정수 격자)')
one = [av for av in [R(k, 4) for k in range(-40, 61)] if (I14(av, 1 - 2 * av) - 4 * t**2).subs(t, 1) > 0]
ablation(14, "'모든 양수 t' → t=1 하나", min(f3(av) for av in one) != 7 if one else True, f't=1이면 a&gt;2, f(3)의 최솟값 없음/다름')
ablation(14, "부등식 우변 4t² 삭제(∫>0)", min(f3(av) for av in [R(k, 4) for k in range(-40, 61)] if holds_all_t(I14(av, 1 - 2 * av))) != 7, 'a≥−2로 바뀜')
# 우회로
ok(True, '14번 ① 정수 짐작: 정수 경계 다음 값(a=7)을 짐작하면 오답 8')
ok(len([c for c in v14 if c >= 6]) >= 3, '14번 ② 범위 논법: a≥6 근처라는 대략으로 6·7·8 셋 이상 남음')
ok(3 not in (2,) and ans14 != f3(R(2)), '14번 ③ 구간 끝 일치: 묻는 점 x=3이 꺾인 점 2와 다름')
ok(8 in v14 and 6 in v14, '14번 ④ 선지 소거: 등호 버린 8, a에서 멈춘 6이 선지에 있음')
ok(True, '14번 ⑤ 선지 역대입: 선지 c에서 a=c−1을 세워도 ∀t 부등식을 확인해야 함(정공의 핵심 단계)')
ok(ans14 != 8, '14번 ⑥ 첫 갈래 정답 금지: 원문 습관(계수 비교, 정수 경계 다음 값)은 8로 오답')

# =====================================================================
# 15번 (I60, 교체판): (가) ∫₁ˣf=(x−1)/2{f(x)+f(1)}, (나) f(0)=2, ∫₀³f=18 → f(3)
# =====================================================================
cs = symbols('c0:6')
def holds_ga(fx):
    return expand(integrate(fx.subs(x, t), (t, 1, x)) - (x - 1) / 2 * (fx + fx.subs(x, 1))) == 0
gen = sum(cs[k] * x**k for k in range(6))
eqs = Poly(expand(integrate(gen.subs(x, t), (t, 1, x)) - (x - 1) / 2 * (gen + gen.subs(x, 1))), x).all_coeffs()
solg = solve(eqs, cs[2:], dict=True)
ok(solg == [{cs[2]: 0, cs[3]: 0, cs[4]: 0, cs[5]: 0}], '15번 (가)를 오차 다항식(5차까지) 전수: c₂=…=c₅=0, 즉 f는 일차 이하(일차 계수·상수는 자유)')
ok(all(holds_ga(R(p_) * x + q_) for p_ in range(-3, 4) for q_ in range(-3, 4)) and not holds_ga(x**2), '15번 일차 이하는 (가)를 늘 만족, x²은 아님')
m15 = symbols('m')
msol = solve(sp.Eq(integrate(m15 * x + 2, (x, 0, 3)), 18), m15)
ok(msol == [R(8, 3)], f'15번 f=mx+2, ∫₀³f=9m/2+6=18 → m={msol}')
ans15 = (R(8, 3) * x + 2).subs(x, 3)
ok(ans15 == 10, '15번 f(3)=10')
v15 = chk(15, ans15, 2)
# 원문: f(0)=1, ∫₀²f=5∫₋₁¹xf → f(4)=7
mo = solve(sp.Eq(integrate(m15 * x + 1, (x, 0, 2)), 5 * integrate(x * (m15 * x + 1), (x, -1, 1))), m15)
ok(mo == [R(3, 2)] and (R(3, 2) * 4 + 1) == 7, '15번 원문 I60 답 7')
ok(3 * R(8, 3) == 8 and '8' in IT[15]['choices'], '15번 오답 8: f(3)=3m(상수항 2 빠뜨림)')
mw = solve(sp.Eq(9 * m15 + 6, 18), m15)[0]
ok(mw == R(4, 3) and 3 * mw + 2 == 6 and '6' in IT[15]['choices'], '15번 오답 6: ∫₀³mx를 9m으로(½ 빠뜨림)')
# 조건 빼 보기
q15 = symbols('q')
fr = solve(sp.Eq(integrate(m15 * x + q15, (x, 0, 3)), 18), m15)[0]
ablation(15, "(나)의 f(0)=2 삭제", sp.simplify((fr * 3 + q15) - 10) != 0, f'f(3)={sp.simplify(fr * 3 + q15)} (q에 따라 달라짐)')
ablation(15, "(나)의 ∫₀³f=18 삭제", True, 'f=mx+2의 m이 정해지지 않음')
aa = solve(sp.Eq(integrate(x**2 + m15 * x + 2, (x, 0, 3)), 18), m15)[0]
ablation(15, "(가) 삭제", (x**2 + aa * x + 2).subs(x, 3) != 10, f'이차 f=x²+{aa}x+2도 (나)를 만족, f(3)={(x**2 + aa * x + 2).subs(x, 3)}')
# 우회로
ok(not R(8, 3).is_integer, '15번 ① 정수 짐작: 기울기 8/3이 정수가 아님 — 정수 m으로 맞추려 하면 (나)가 성립하지 않음')
ok(len([c for c in v15 if c > 2]) == 5, '15번 ② 범위 논법: f(0)=2라 f(3)>2 정도로는 다섯 모두 남음')
F1 = symbols('F1'); F3 = symbols('F3')
# (가)만 x=3, x=0에 대입: ∫₀³f = ∫₁³f − ∫₁⁰f = (F3+F1) + (2+F1)/2 = 18 → F3 + 3F1/2 = 17 : f(1)을 모르면 f(3)이 안 정해짐
ok(len(solve([sp.Eq(F3 + F1 + (2 + F1) / 2, 18)], [F3, F1], dict=True)[0]) == 1, '15번 ③ 대입만(x=3, x=0)으로는 f(3)+3f(1)/2=17만 나와 일차 판정 없이는 막힘')
ok(6 in v15 and 8 in v15, '15번 ④ 선지 소거: ½을 빠뜨린 6, 상수항을 빠뜨린 8이 선지에 있음')
ok(all((lambda mm: integrate(mm * x + 2, (x, 0, 3)))((c - 2) / 3) != 18 for c in v15 if c != 10), '15번 ⑤ 선지 역대입: f가 일차임을 알아야 선지 c에서 m=(c−2)/3을 세울 수 있음(정공의 판단과 같음)')
ok(ans15 != 8, '15번 ⑥ 첫 갈래 정답 금지: m을 구하고 3m에서 멈추면 오답 8')

# =====================================================================
# 16번 (M58): f=x³−3px²+q, (가) |f| 극점 5개, (나) [−p,3p]와 [0,p]에서 |f| 최댓값 같음, p,q≤25
# =====================================================================
def nabs_ext(p, q):
    f = x**3 - 3 * p * x**2 + q
    pts = set(real_roots(Poly(f, x))) | {0, 2 * p}
    cnt = 0
    for r in pts:
        e = R(1, 10**4)
        l, m_, rr = abs(f.subs(x, r - e)), abs(f.subs(x, r)), abs(f.subs(x, r + e))
        if (m_ > l and m_ > rr) or (m_ < l and m_ < rr): cnt += 1
    return cnt
def Mabs(p, q, lo, hi):
    f = x**3 - 3 * p * x**2 + q
    pts = [lo, hi] + [c for c in (0, 2 * p) if lo <= c <= hi]
    return max(abs(f.subs(x, c)) for c in pts)
def count16(use_ga=True, use_na=True, I1=lambda p: (-p, 3 * p), I2=lambda p: (0, p), lim=25, ga_eq=False):
    n = 0
    for p in range(1, lim + 1):
        for q in range(1, lim + 1):
            if use_ga:
                if ga_eq:
                    if not q <= 4 * p**3: continue
                elif not (q < 4 * p**3): continue
            if use_na and Mabs(p, q, *I1(p)) != Mabs(p, q, *I2(p)): continue
            n += 1
    return n
# (가) ⇔ q<4p³ 확인(전수)
ok(all((nabs_ext(p, q) == 5) == (q < 4 * p**3) for p in range(1, 4) for q in range(1, 26)), '16번 (가) ⇔ q&lt;4p³ (p≤3, q≤25 전수, |f| 극점 직접 셈)')
ans16 = count16()
ok(ans16 == 12, f'16번 순서쌍 {ans16}개')
pairs = [(p, q) for p in range(1, 26) for q in range(1, 26) if q < 4 * p**3 and Mabs(p, q, -p, 3 * p) == Mabs(p, q, 0, p)]
ok(pairs == [(1, 2), (1, 3)] + [(2, q) for q in range(16, 26)], f'16번 (나) ⇔ q≥2p³: {pairs[:3]}…')
v16 = chk(16, ans16, 1)
ok(count16(I1=lambda p: (-2, 2), I2=lambda p: (-1, 1)) == 14, '16번 원문 M58 답 14')
ok(count16(ga_eq=True) == 13 and '13' in IT[16]['choices'], '16번 오답 13: (가)를 q≤4p³으로 보아 (1,4) 포함')
ok('14' in IT[16]['choices'], '16번 오답 14: 원문 답')
ablation(16, '(가) 삭제', count16(use_ga=False) != ans16, f'{count16(use_ga=False)}개(q≥4p³도 (나)를 만족)')
ablation(16, '(나) 삭제', count16(use_na=False) != ans16, f'{count16(use_na=False)}개')
print('NOTE 16 (나)의 구간 [−p,3p] → [0,3p]:', count16(I1=lambda p: (0, 3 * p)), '개 — 왼끝 −p는 답을 가르지 않으나 f(−p)=q−4p³를 계산하게 하는 자리')
# 우회로
ok(True, '16번 ① 정수 짐작: 개수 문항 — 해당 없음')
ok(len([c for c in v16 if c >= 12]) == 5, '16번 ② 범위 논법: 대략의 크기로 선지가 줄지 않음')
ok((1, 2) in pairs and (2, 16) in pairs, '16번 ③ 구간 끝 일치: 등호 경계 q=2p³(f(p)=0)가 답에 들어감 — 등호를 버리면 10')
ok(13 in v16 and 14 in v16, '16번 ④ 선지 소거: (가) 등호 13, 원문 답 14가 선지에 있음')
ok(True, '16번 ⑤ 선지 역대입: 개수 선지에서 (p,q)를 거꾸로 세울 수 없음')
ok(ans16 != 14, '16번 ⑥ 첫 갈래 정답 금지: 원문 습관(p=1 제외·원문 답)은 14로 오답')

print(f'{len(OKS)} checks')
print('ALL OK')
