# -*- coding: utf-8 -*-
# p4.py (29회 13·14·15·16번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, sqrt, Abs, Piecewise, nsimplify, factor

x, t, k, c = symbols('x t k c', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p4.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {13: 4, 14: 3, 15: 5, 16: 1}
DBREF = {13: 'J59 후보_순위 2', 14: 'D47 조작_보강 1', 15: 'M45 후보_순위 1', 16: 'M64 학교식_예상 1'}
KEYS = {13: 'J59', 14: 'D47', 15: 'M45', 16: 'M64'}
LEVEL = {13: '중상', 14: '중상', 15: '중상', 16: '상'}
EFFECT = {13: '같음', 14: '같음', 15: '어려워짐', 16: '같음'}
OKS = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OKS.append(msg)

def val(c_):
    c_ = re.sub(r'\s', '', str(c_))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c_)
    return R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else R(c_)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [val(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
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
    ok('<br' not in t_ and '<img' not in t_ and '<div' not in t_, f'{n_}번 본문에 <br>·<div>·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '주기' not in t_ and '실근' not in t_ and not re.search(r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", t_), f"{n_}번 '중근'·'실근'·주기·이동 꼴 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\ba\s*=|\bq\s*=)', head), '머리 주석에 풀이·정답 없음')
ok([n_ for n_ in IT if '넓이' in text(IT[n_])] == [13], '넓이는 13번뿐(서답형 2와 둘, 같은 쪽 14번에 없음)')
ok([n_ for n_ in IT if re.search(r'\\int', text(IT[n_]))] == [], '적분 기호·적분으로 정의된 함수 없음(18번 장치와 다름)')
ok([n_ for n_ in IT if re.search(r'\||\\left', text(IT[n_]))] == [], '절댓값 기호 없음(12·18번이 이미 씀 — 13번 꺾인 직선은 조각 정의)')
ok(all('합' not in text(IT[n_]).replace('집합', '') for n_ in IT), "본문·조건에 '합' 없음(여러 값의 합 금지)")
ok([n_ for n_ in IT if 'cond' in IT[n_]] == [16], '상자는 16번뿐(원문도 상자)')
ok(sum(1 for n_ in IT if IT[n_]['effect'] == '어려워짐') == 1, "13–16번 '어려워짐'은 15번 하나")
ok([n_ for n_ in IT if 'cases' in text(IT[n_])] == [13, 16], '조각 정의는 13번(꺾인 직선)·16번(원문)')

# =====================================================================
# 13번 (J59): f=−2x³−9x²−10x−3, g=−10|x+1|+k (k>0), 만나는 점 2개 → 넓이
# =====================================================================
f13 = -2 * x**3 - 9 * x**2 - 10 * x - 3
def npts13(kv, f_=f13, m_=10, v_=-1):
    """교점의 x좌표(서로 다른 실수) 목록"""
    pts = set()
    for r_ in sp.real_roots(sp.Poly(f_ - (-m_ * (x - v_) + kv), x)):
        if r_ >= v_: pts.add(sp.nsimplify(r_))
    for r_ in sp.real_roots(sp.Poly(f_ - (m_ * (x - v_) + kv), x)):
        if r_ < v_: pts.add(sp.nsimplify(r_))
    return sorted(pts, key=lambda z: float(z))
p13 = expand(f13 + 10 * (x + 1)); q13 = expand(f13 - 10 * (x + 1))
ok(p13 == -2 * x**3 - 9 * x**2 + 7 and q13 == -2 * x**3 - 9 * x**2 - 20 * x - 13, '13번 x≥−1: p=−2x³−9x²+7=k, x<−1: q=−2x³−9x²−20x−13=k')
ok(expand(diff(p13, x) + 6 * x * (x + 3)) == 0 and p13.subs(x, -1) == 0 and p13.subs(x, 0) == 7 and f13.subs(x, -1) == 0, "13번 p'=−6x(x+3), p(−1)=0, p(0)=7(최댓값), 꺾인 점이 곡선 위 f(−1)=0")
ok(sp.discriminant(diff(q13, x), x) < 0 and q13.subs(x, -1) == 0, "13번 q'<0(판별식 음수)이라 q는 감소, q(−1)=0 → k>0이면 x<−1에서 늘 한 점")
cnt = {kv: len(npts13(kv)) for kv in [R(-3), R(-1, 2), 0, R(1, 2), 1, 3, 5, R(13, 2), 7, R(15, 2), 9, 20]}
ok(all((cnt[kv] == 1) for kv in cnt if kv < 0 or kv > 7) and cnt[0] == 2 and cnt[7] == 2 and all(cnt[kv] == 3 for kv in cnt if 0 < kv < 7), f'13번 교점 수: k<0 1개, k=0 2개, 0<k<7 3개, k=7 2개, k>7 1개 → k>0에서 2개는 k=7뿐 {cnt}')
ok(npts13(7) == [-2, 0], '13번 k=7일 때 교점 x=−2, 0')
S13a = integrate((10 * (x + 1) + 7) - f13, (x, -2, -1)); S13b = integrate((-10 * (x + 1) + 7) - f13, (x, -1, 0))
ok(S13a == R(7, 2) and S13b == R(5, 2) and S13a + S13b == 6, '13번 넓이 7/2+5/2=6')
ok(all(((10 * (x + 1) + 7) - f13).subs(x, R(-2) + R(i, 10)) >= 0 for i in range(11)) and all(((-10 * (x + 1) + 7) - f13).subs(x, R(-1) + R(i, 10)) >= 0 for i in range(11)), '13번 −2≤x≤0에서 g≥f(부호 일정)')
v13 = chk(13, R(6), 1)
ok(2 * S13b == 5 and 2 * S13a == 7 and val(IT[13]['wrongs'][0]) == 5 and val(IT[13]['wrongs'][1]) == 7, '13번 오답 5(오른쪽 조각 두 배)·7(왼쪽 조각 두 배, k 값)')
# 빼 보기
pts0 = npts13(0)
S0 = integrate(Abs((-10 * (x + 1)) - f13), (x, -1, pts0[1]))
ablation(13, '단서 k>0', len(pts0) == 2 and sp.simplify(S0 - 6) != 0, f'k=0도 두 점(x=−1, {pts0[1]})에서 만나고 넓이 {sp.nsimplify(sp.simplify(S0))}≠6이라 값이 둘')
ablation(13, '만나는 점의 개수가 2', len({len(npts13(kv)) for kv in (1, 7, 9)}) == 3, 'k가 정해지지 않음(k=1이면 3개, k=9이면 1개)')
ablation(13, '절댓값(꺾인 직선)', integrate((-10 * (x + 1) + 7) - f13, (x, -1, 0)) != 6, '한 직선 −10(x+1)+7만 쓰면 접점 하나뿐이라 둘러싸인 부분이 달라짐')
# 우회로
ok(7 not in [v for v in v13 if v == 6] and S13a != S13b, '13번 ③ 구간 끝·대칭: 두 조각 넓이가 달라(7/2, 5/2) 한 조각 두 배는 오답 5·7')
ok(len([v for v in v13 if v in (5, 6, 7)]) == 3, '13번 ④⑤ 선지 소거·역대입: 넓이는 k를 정한 뒤 적분해야 나오고 5·6·7이 모두 선지에 있음')
ok(p13.subs(x, 0) == 7 and solve(diff(f13, x) + 10, x) == [-3, 0], "13번 ⑥ 첫 갈래: 원문 습관(오른쪽에서 f'=기울기)으로 f'(x)=−10 → x=0(x≥−1)에서 접함 — 판정은 같은 쪽이지만 최댓값 쪽 접함이라 부호를 뒤집어 넓이를 g−f로 적분")
# 원문
fo = x**3 + x**2 - x
So = integrate(fo - (-4 * x - 3), (x, -1, 0)) + integrate(fo - (4 * x - 3), (x, 0, 1))
ok(30 * So == 80, '13번 원문 J59 정답 80')

# =====================================================================
# 14번 (D47): 최고차항 1 삼차, x=1에서 극솟값 2, g(t)=[t−1,t+1]에서 f'의 최솟값, g(−3)=g(1)=k → f(3)+k
# =====================================================================
m_ = symbols('m', real=True)
def gmin(fp, tv, w=1):
    """이차함수 fp(아래로 볼록)의 [tv−w, tv+w]에서의 최솟값"""
    ax = solve(diff(fp, x), x)[0]
    lo, hi = tv - w, tv + w
    if ax < lo: return fp.subs(x, lo)
    if ax > hi: return fp.subs(x, hi)
    return fp.subs(x, ax)
def build14(ax, e=1, mval=2, lead=1):
    r_ = 2 * ax - e
    fp = 3 * lead * (x - e) * (x - r_)
    F = integrate(fp, x); F = F + mval - F.subs(x, e)
    return expand(F), expand(fp)
# 축 m을 유리수 격자와 기호로 전수: g(−3)=g(1)인 축
cands = []
for i in range(-120, 121):
    ax = R(i, 10)
    if ax == 1: continue
    F, fp = build14(ax)
    if gmin(fp, -3) == gmin(fp, 1): cands.append(ax)
ok(cands == [-1], f'14번 축 −12…12(0.1 간격) 전수: g(−3)=g(1)인 축은 {cands}뿐')
# 기호 확인: 축이 두 구간 사이(−2<m<0)일 때 f'(−2)=f'(0) ⇔ m=−1, 그 밖에서는 같을 수 없음
fpm = 3 * (x - 1) * (x - (2 * m_ - 1))
ok(solve(fpm.subs(x, -2) - fpm.subs(x, 0), m_) == [-1], "14번 −2<m<0: f'(−2)=f'(0) ⇔ m=−1")
ok(solve(sp.Eq(fpm.subs(x, m_), fpm.subs(x, 0)), m_) == [0] and solve(sp.Eq(fpm.subs(x, m_), fpm.subs(x, -2)), m_) == [-2], "14번 축이 한 구간 안이면 f'(m)=다른 구간 끝값 ⇔ m이 그 끝(구간이 떨어져 있어 불가)")
ok(solve(sp.Eq(fpm.subs(x, -4), fpm.subs(x, 0)), m_) == [-2] and solve(sp.Eq(fpm.subs(x, -2), fpm.subs(x, 2)), m_) == [0], "14번 m<−4(왼쪽 끝끼리)·m>2(오른쪽 끝끼리)는 m=−2, 0이 나와 범위 밖")
F14, fp14 = build14(-1)
ok(fp14 == 3 * x**2 + 6 * x - 9 and F14 == x**3 + 3 * x**2 - 9 * x + 7, "14번 f'=3(x−1)(x+3), f=x³+3x²−9x+7")
ok(F14.subs(x, 1) == 2 and diff(F14, x, 2).subs(x, 1) > 0, '14번 x=1에서 극솟값 2')
k14 = gmin(fp14, -3)
ok(k14 == gmin(fp14, 1) == -9 and fp14.subs(x, -2) == fp14.subs(x, 0) == -9, "14번 k=f'(−2)=f'(0)=−9")
a14 = F14.subs(x, 3) + k14
ok(F14.subs(x, 3) == 34 and a14 == 25, '14번 f(3)=34, f(3)+k=25')
v14 = chk(14, R(25), 3)
w22 = F14.subs(x, 3) + fp14.subs(x, -1)
Fw, fpw = build14(-2); w31 = Fw.subs(x, 3) + fpw.subs(x, -4); w19 = Fw.subs(x, 3) + fpw.subs(x, -2)
Fr, fpr = build14(0); w31b = Fr.subs(x, 3) + fpr.subs(x, -2)
ok(w22 == 22 and w31 == 31 and w31b == 31 and w19 == 19 and fpw.subs(x, -4) == fpw.subs(x, 0), "14번 오답 22(k=f'(−1)=−12)·31(왼쪽 끝값끼리 f'(−4)=f'(0), 축 −2; 오른쪽 끝값끼리도 31)·19(축 −2, k=f'(−2)=−27)")
ok(all(str(w) in IT[14]['choices'] for w in (22, 31, 19)), '14번 오답 값이 선지에 있음')
# 빼 보기
ablation(14, 'g(−3)=g(1)', len({build14(ax)[0].subs(x, 3) + gmin(build14(ax)[1], -3) for ax in (-3, -1, R(1, 2))}) == 3, '축이 정해지지 않아 값이 여러 개')
ablation(14, 'x=1에서 극소', build14(-1, e=2)[0].subs(x, 3) + gmin(build14(-1, e=2)[1], -3) != 25, "f'의 근이 정해지지 않음(극소점이 2이면 값이 달라짐)")
ablation(14, '극솟값 2', build14(-1, mval=5)[0].subs(x, 3) - 9 != 25, '적분상수가 정해지지 않음')
ablation(14, '최고차항의 계수 1', build14(-1, lead=2)[0].subs(x, 3) + gmin(build14(-1, lead=2)[1], -3) != 25, "f'의 크기가 정해지지 않음")
ablation(14, "구간 [t−1, t+1](두 구간이 떨어짐)", gmin(fp14, -3) != fp14.subs(x, -1), '구간이 맞닿는 원문 꼴이면 k가 꼭짓점 값 −12가 되어 22')
# 우회로
ok(a14 not in (F14.subs(x, 3), k14, F14.subs(x, 1) + k14), '14번 ① 정수 짐작: 답 25는 f(3)=34, k=−9, 원문 꼴 f(1)+k=−7 어느 것과도 다름')
ok(w22 != a14 and w31 != a14 and w19 != a14, '14번 ⑥ 첫 갈래(원문 습관: 공통점=꼭짓점, 끝값 고정)는 22·19·31로 오답')
ok(len(set(v14)) == 5 and sorted([w22, w19, w31, a14]) == [19, 22, 25, 31], '14번 ④⑤ 선지 소거·역대입: 선지 값은 f(3)+k 한 값이라 역대입할 식이 없고 오답 세 값이 선지에 있음')
ok(gmin(fp14, -2) != k14 and gmin(fp14, 0) != k14, '14번 ②③ 범위·구간 끝: g(−2)=g(0)=−12≠k라 원문처럼 구간 [−3,1]에서 g가 상수가 아님')
# 원문
Fo, fpo = build14(-2, e=-1, mval=2)
ok(Fo.subs(x, 1) + fpo.subs(x, -2) == 19, '14번 원문 D47 정답 19')

# =====================================================================
# 15번 (M45): −2≤x≤4, −k≤2x³−3x²−12x+c≤k인 양수 k의 최솟값이 27 → c의 최댓값
# =====================================================================
f15 = 2 * x**3 - 3 * x**2 - 12 * x
def rng15(lo, hi, f_=f15):
    pts = [lo, hi] + [r_ for r_ in solve(diff(f_, x), x) if lo <= r_ <= hi]
    vals = [f_.subs(x, p_) for p_ in pts]
    return max(vals), min(vals)
M15, m15 = rng15(-2, 4)
ok(expand(diff(f15, x) - 6 * (x - 2) * (x + 1)) == 0 and [f15.subs(x, p_) for p_ in (-2, -1, 2, 4)] == [-4, 7, -20, 32], "15번 f'=6(x+1)(x−2), f(−2)=c−4, f(−1)=c+7, f(2)=c−20, f(4)=c+32")
ok(M15 == 32 and m15 == -20, '15번 [−2,4]에서 최댓값 c+32(끝값), 최솟값 c−20(극솟값)')
def kmin15(cv, M=M15, m=m15, up=True, dn=True):
    return max(([M + cv] if up else []) + ([-(m + cv)] if dn else []))
def solmax15(M, m, K):
    """max(M+c, −(m+c))=K인 c: 갈래마다 일차방정식을 풀고 다른 쪽이 K 이하인지 확인"""
    out = set()
    for cv in (K - M, -K - m):
        if max(M + cv, -(m + cv)) == K: out.add(cv)
    return sorted(out)
sol15 = solmax15(M15, m15, 27)
ok(sol15 == [-7, -5], f'15번 max(c+32, 20−c)=27의 해 {sol15}')
ok(kmin15(-5) == 27 and kmin15(-7) == 27 and all(kmin15(R(i, 4)) != 27 for i in range(-200, 201) if R(i, 4) not in (-5, -7)), '15번 c=−50…50(0.25 간격) 전수: k의 최솟값이 27인 c는 −5, −7뿐')
ok(all(kmin15(cv) > 0 for cv in (-5, -7)) and min(kmin15(R(i, 4)) for i in range(-200, 201)) == 26, '15번 k는 양수이고 k의 최솟값은 c에 관계없이 26 이상(27>26이라 두 값)')
a15 = max(sol15)
v15 = chk(15, R(-5), 1)
ok(solve(sp.Eq(M15 + c, -(m15 + c)), c) == [-6] and kmin15(-6) == 26 and '-6' in IT[15]['choices'] and '-7' in IT[15]['choices'], '15번 오답 −6(두 절댓값이 같을 때, 이때 k=26)·−7(아래쪽 갈래만)')
# 빼 보기
ablation(15, "위쪽 부등식 '≤k'", solve(sp.Eq(-(m15 + c), 27), c) == [-7], '아래쪽만 남으면 c=−7 하나라 답이 −7로 바뀜')
M3, m3 = rng15(-2, 3)
s3 = solmax15(M3, m3, 27)
ablation(15, '구간 끝 4', max(s3) != -5, f'구간이 [−2,3]이면 최댓값이 극댓값 c+7이 되어 c={s3}, 최댓값 {max(s3)}')
ablation(15, 'k의 최솟값 27', solmax15(M15, m15, 30) == [-10, -2], '값이 없으면 c가 정해지지 않음(30이면 c=−2, −10)')
ablation(15, '묻는 쪽(최댓값)', min(sol15) != max(sol15), 'c가 둘(−7, −5)이라 최댓값을 물어야 값이 하나')
print("기록 15 아래쪽 부등식 '−k≤': 빼면 c+32=27에서 c=−5 하나만 남아 답은 같다. 원문 M45도 한쪽 부등식이 답을 정하는 꼴(양쪽이 한 조건 |f(x)|≤k)이고, 이 문항에서 아래쪽은 오답 갈래 −7(선지 ③)과 −6(선지 ④)을 만든다.")
# 우회로
ok(solve(sp.Eq(7 + c, 27), c) == [20] and '20' not in IT[15]['choices'], '15번 ③ 구간 끝: 끝값 f(4)를 빼고 극댓값 c+7로 풀면 c=20(선지에 없음)')
ok(solve(sp.Eq(-(m15 + c), 27), c) == [-7] and -7 != a15, '15번 ⑥ 첫 갈래(원문 습관: 음의 극솟값이 이김)는 −7로 오답')
ok([cv for cv in v15 if kmin15(cv) == 27] == [-7, -5], '15번 ⑤ 선지 역대입: −7과 −5가 모두 조건을 만족시켜 최댓값 판단이 남음(역대입만으로는 ③·⑤ 둘)')
ok(a15 not in (27, 32, 20, 7), '15번 ①② 정수 짐작·범위: 답 −5는 본문 수·중간값과 다름')
# 원문
fo15 = 2 * x**3 + 3 * x**2 - 12 * x - 8
vals = [fo15.subs(x, p_) for p_ in (-2, 1, 2)]
ok(max(abs(v_) for v_ in vals) == 15, '15번 원문 M45 정답 15')

# =====================================================================
# 16번 (M64): f=a(x+1)²+c0 (a<0), g=px³+qx+r, h 연속, (가) f'(0)g'(0)=−36, (나) h(x)=h(0)의 해의 합 1, (다) [0,2]에서 최대−최소=4√3
# =====================================================================
a_, p_, q_ = symbols('a p q', real=True)
def roots_sum16(av, pv, qv):
    """h(x)=h(0)의 모든 실수 해의 합 (a<0, 연속)"""
    rs = [-2, 0]
    if pv != 0 and -qv / pv > 0: rs.append(sqrt(-qv / pv))
    return sum(rs)
def diff16(pv, qv, lo=0, hi=2):
    """x≥0 조각 h(x)−h(0)=px³+qx의 [lo,hi]에서 최댓값−최솟값 (lo≥0)"""
    e = pv * x**3 + qv * x
    pts = [lo, hi] + [r_ for r_ in solve(diff(e, x), x) if r_.is_real and lo < r_ < hi]
    vals = [sp.simplify(e.subs(x, z)) for z in pts]
    return sp.simplify(max(vals, key=lambda z: float(z)) - min(vals, key=lambda z: float(z)))
# 경우 전수: a<0에서 (가) q=−18/a>0. (나) p>0이면 양의 해 없음 → 합 −2. p<0이면 √(−q/p)=3 → p=−q/9.
ok(sp.limit(diff(a_ * (x + 1)**2, x), x, 0, '-') == 2 * a_ and sp.limit(diff(p_ * x**3 + q_ * x, x), x, 0, '+') == q_, "16번 (가)의 두 극한은 f'(0)=2a, g'(0)=q")
ok('h(x)-h(0)}' not in text(IT[16]) and "h'(x)" in dict(IT[16]['cond'])['가'], "16번 (가)는 h'(x)의 좌·우 극한(평균변화율 극한이 아니라서 연속이 따로 필요)")
ok(expand((a_ * (x + 1)**2).subs(x, -2) - (a_ * (x + 1)**2).subs(x, 0)) == 0, '16번 (나) f(−2)=f(0)(축 x=−1) → h(−2)=h(0)')
ok(solve(sp.Eq((p_ * x**3 + q_ * x).subs(x, 3), 0), p_) == [-q_ / 9] and "h(-2)=h(3)" in dict(IT[16]['cond'])['나'], '16번 (나) g(3)=g(0) ⇔ 27p+3q=0 ⇔ p=−q/9')
qq = symbols('qq', positive=True)
e16 = qq * (x - x**3 / 9)
ok(solve(diff(e16, x), x) == [-sqrt(3), sqrt(3)] or set(solve(diff(e16, x), x)) == {-sqrt(3), sqrt(3)}, "16번 (다) x>0에서 h'(x)=q(1−x²/3)=0 ⇔ x=√3(구간 [0,2] 안)")
ok(sp.simplify(e16.subs(x, sqrt(3)) - 2 * sqrt(3) * qq / 3) == 0 and e16.subs(x, 2) == 10 * qq / 9, '16번 (다) h(√3)−h(0)=(2√3/3)q, h(2)−h(0)=10q/9>0 → 최소 h(0), 최대 h(√3)')
sq = solve(sp.Eq(2 * sqrt(3) * qq / 3, 4 * sqrt(3)), qq)
ok(sq == [6], '16번 (다) (2√3/3)q=4√3 ⇔ q=6')
q16 = 6; p16 = -R(q16, 9); a16 = R(-36, 2 * q16)
ok(p16 == -R(2, 3) and a16 == -3 and 2 * a16 * q16 == -36, '16번 q=6, p=−2/3, a=−3')
ok(sp.simplify(diff16(p16, q16) - 4 * sqrt(3)) == 0 and 27 * p16 + 3 * q16 == 0, '16번 세 조건 대입 확인')
# 유일성: a<0 격자(유리수)에서 q=−18/a, p=−q/9로 묶인 뒤 (다)를 만족시키는 a 전수
un = [R(-i, 8) for i in range(1, 200) if sp.simplify(diff16(-R(-18, R(-i, 8)) / 9, R(-18) / R(-i, 8)) - 4 * sqrt(3)) == 0]
ok(un == [-3], f'16번 a=−1/8…−199/8 전수: 세 조건을 만족시키는 a는 {un}뿐((다)의 차가 q에 대해 일차라 하나)')
hl = a16 * (x + 1)**2; hr = p16 * x**3 + q16 * x + a16
ans16 = diff(hl, x).subs(x, -3) + diff(hr, x).subs(x, 2)
ok(diff(hl, x).subs(x, -3) == 12 and diff(hr, x).subs(x, 2) == -2 and ans16 == 10, "16번 h'(−3)=12, h'(2)=−2, 합 10")
v16 = chk(16, R(10), 2)
w14 = 12 + diff(R(2, 3) * x**3 - 6 * x, x).subs(x, 2); w18 = 12 + q16; w12 = 12
ok(w14 == 14 and w18 == 18 and w12 == 12 and all(str(w) in IT[16]['choices'] for w in (14, 18, 12)), "16번 오답 14(원문 꼴 q=−6, p=2/3)·18(g'(2)에서 3px² 누락)·12(h'(−3)만)")
ok(2 * (-3) * (-6) == 36, '16번 오답 14의 갈래는 (가)의 곱이 +36이 되어 조건에 어긋남(탈락 근거: (가))')
# 빼 보기
def val16(av, pv, qv):
    return diff(av * (x + 1)**2, x).subs(x, -3) + diff(pv * x**3 + qv * x, x).subs(x, 2)
ablation(16, '(가) 좌·우 극한의 곱', len({val16(av, p16, q16) for av in (-1, -3, -5)}) == 3, 'q=6, p=−2/3만 정해지고 a가 남아 값이 여러 개')
# (나)가 없으면 p가 자유: 예 p=−q/27(극대점 3이 구간 밖)이면 (다)에서 46q/27=4√3
q_alt = sp.Rational(27, 46) * 4 * sqrt(3); p_alt = -q_alt / 27
ok(sp.simplify(diff16(p_alt, q_alt) - 4 * sqrt(3)) == 0, '16번 (나)를 뺀 다른 해: p=−q/27, q=54√3/23도 (다)를 만족')
ablation(16, '(나) h(−2)=h(3)', sp.simplify(val16(-18 / q_alt, p_alt, q_alt) - 10) != 0, 'p가 정해지지 않아 다른 값이 나옴')
ablation(16, '(다) 구간 [0,2]의 차', len({val16(R(-18, qv), -R(qv, 9), qv) for qv in (3, 6, 9)}) == 3, 'q가 정해지지 않아 값이 여러 개')
# 연속이 없으면 g의 상수항 r이 자유: h(3)=h(−2)=f(0)에서 27p+3q+r=f(0)이라 p가 r에 따라 달라짐
p_dis = solve(sp.Eq(27 * p_ + 3 * 6 + (-3 + 1), -3), p_)[0]
ablation(16, '연속', p_dis != p16, f'g의 상수항이 f(0)보다 1 크면 같은 q=6에서 p={p_dis}로 달라짐')
# 극대를 빼면(극소 허용) a>0, q<0, p>0 갈래가 살아 값이 −10
ok(2 * 3 * (-6) == -36 and 27 * R(2, 3) + 3 * (-6) == 0 and sp.simplify(diff16(R(2, 3), -6) - 4 * sqrt(3)) == 0, '16번 a=3, q=−6, p=2/3(극소 갈래)도 (가)(나)(다)를 만족')
ablation(16, 'x=−1에서 극대', val16(3, R(2, 3), -6) == -10, '극소 갈래 a=3, q=−6, p=2/3이 살아 값이 −10과 10 둘')
# (다)의 구간을 x≤0까지 넓히면 해가 둘이 됨(note 근거): [−3,2], 차 12, 곱 −12로 보기
def diffL(av, qv, L=-3, Rr=2):
    pv = -R(1) * qv / 9
    left = [av * (z + 1)**2 - av for z in (L, -1, 0)]
    e = pv * x**3 + qv * x
    right = [e.subs(x, z) for z in ([Rr] + [r_ for r_ in solve(diff(e, x), x) if 0 < r_ < Rr])]
    vals = left + right
    return max(vals, key=lambda z: float(z)) - min(vals, key=lambda z: float(z))
ok(sp.simplify(diffL(-3, 2) - 12) == 0, '16번 참고: 구간 [−3,2]·차 12·곱 −12이면 a=−3이 해')
a2 = (12 - sqrt(144 - 48 * sqrt(3))) / 6
ok(abs(float(diffL(-a2, 6 / a2)) - 12) < 1e-9, '16번 참고: 같은 조건에서 a=−(12−√(144−48√3))/6도 해 → 넓힌 구간은 값이 둘이라 쓰지 않음')
# 우회로
ok(ans16 not in (36, 12, -2, 6), "16번 ① 정수 짐작: 답 10은 본문 수·중간값(12, −2, 6)과 다름")
ok(w14 != ans16, '16번 ⑥ 첫 갈래(원문 꼴: x>0에서 감소하다 증가)는 14로 오답')
ok(sp.simplify(e16.subs({x: 2, qq: 6}) - 4 * sqrt(3)) != 0, '16번 ③ 구간 끝: 최댓값을 끝값 h(2)로 보면 차가 20/3이라 4√3과 맞지 않음(극댓값 판단 필요)')
ok(len(set(v16)) == 5, '16번 ④⑤ 선지 소거·역대입: 선지는 도함숫값의 합이라 역대입할 식이 없음')
# 원문
Ao = -3; Bo = R(2, 3)
ok(diff(Ao * (x + 1)**2, x).subs(x, -3) + diff(Bo * x**3 + 2 * Ao * x, x).subs(x, 4) == 38, '16번 원문 M64 정답 38')

print(f'\n검사 {len(OKS)}개')
print('ALL OK')
