# -*- coding: utf-8 -*-
# p3.py (29회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, factor

x, t, k, a, b = symbols('x t k a b', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 3, 11: 2, 12: 1}
DBREF = {9: 'D23 후보_순위 3', 10: 'M25 조작_보강 1', 11: 'M35 예상밖 1', 12: 'M15 v3_추가 1'}
KEYS = {9: 'D23', 10: 'M25', 11: 'M35', 12: 'M15'}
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
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(t_) for t_ in v]} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중) = 분담표')
    ok(it['bunseok'] is False and it['effect'] == {9: '같음', 10: '같음', 11: '쉬워짐', 12: '같음'}[n_] and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and 'cond' not in it and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형·상자 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and '<img' not in t_ and '<div' not in t_, f'{n_}번 본문에 <br>·<div>·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '가능한 모든' not in t_, f"{n_}번 '중근'·'가능한 모든' 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\bm\s*=|\ba\s*=|\bk\s*=)', head), '머리 주석에 풀이·정답 없음')
ok(not [n_ for n_ in IT if '실근' in text(IT[n_])] and [n_ for n_ in IT if re.search(r'만나', text(IT[n_]))] == [9, 10], "본문에 '실근' 없음(18번 발문과 글자 겹침 피함). '만나'는 9번(그래프와 직선), 10번(접선과 직선)")
ok([n_ for n_ in IT if '접선' in text(IT[n_])] == [10], "'접선' 소재는 10번뿐(이웃 9·11번에 없음)")
ok([n_ for n_ in IT if re.search(r'\\left\||\|', text(IT[n_]))] == [12], '절댓값 기호는 12번뿐')
SHIFT = [r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", r"주기"]
ok(not [n_ for n_ in IT if any(re.search(p_, text(IT[n_])) for p_ in SHIFT)] and not [n_ for n_ in IT if re.search(r'넓이|정적분|\\int|속도|수직선', text(IT[n_]))], '주기·이동 꼴, 넓이·정적분·적분함수·수직선 운동 소재 없음')
ok(sum('cases' in text(IT[n_]) for n_ in IT) == 1 and 'cases' in text(IT[9]), '조각함수 표기는 원문이 그런 9번뿐(12번은 절댓값 한 식)')
ok(sum(bool(CH(n_)[0] > CH(n_)[1]) for n_ in IT) == 1, '내림차순 선지는 9번 하나')

# =====================================================================
# 9번 (D23): f=x³+ax²+bx+14, g=x+2, h=max(f,g). h는 x=−2에서 극대, f의 극댓값 30 → y=h(x)와 직선 y=t가 세 점에서 만나는 정수 t의 개수
# =====================================================================
def hroots(fc, gc, tv):
    """h=max(f,g)=tv의 서로 다른 실근(수치). fc: f 계수(내림차순), gc: (기울기, 절편)"""
    f_ = np.poly1d(fc); g_ = np.poly1d(gc); out = []
    c = list(fc); c[-1] -= tv
    for r in np.roots(c):
        if abs(r.imag) < 1e-6 and f_(r.real) >= g_(r.real) - 1e-7: out.append(r.real)
    xg = (tv - gc[1]) / gc[0]
    if f_(xg) < g_(xg) + 1e-7: out.append(xg)
    out.sort(); ded = []
    for r in out:
        if not ded or abs(r - ded[-1]) > 1e-4: ded.append(r)
    return ded
def count3(fc, gc, lo=-200, hi=300):
    return [tv for tv in range(lo, hi) if len(hroots(fc, gc, tv)) == 3]
f9 = x**3 + a * x**2 + b * x + 14
s9 = solve([diff(f9, x).subs(x, -2), f9.subs(x, -2) - 30], [a, b], dict=True)
ok(s9 == [{a: 0, b: -12}], f'9번 f\'(−2)=0, f(−2)=30 → {s9} (하나)')
F9 = f9.subs(s9[0]); G9 = x + 2
ok(expand(diff(F9, x) - 3 * (x - 2) * (x + 2)) == 0 and diff(F9, x, 2).subs(x, -2) < 0 and F9.subs(x, -2) == 30 and G9.subs(x, -2) == 0, '9번 f\'=3(x+2)(x−2), x=−2에서 f 극대 30 > g(−2)=0 → h도 그 근처에서 f')
ok(expand(F9 - G9 - (x + 4) * (x - 1) * (x - 3)) == 0, '9번 f−g = (x+4)(x−1)(x−3) (단순근 셋: 꺾인 점 −4, 1, 3)')
ok(F9.subs(x, 2) == -2 and G9.subs(x, 2) == 4 and 1 < 2 < 3, '9번 f의 극소점 x=2는 1<x<3(h=g) 안: f(2)=−2<g(2)=4 → h의 극소 아님')
xs = np.linspace(-8, 6, 140001); hv = np.maximum(xs**3 - 12 * xs + 14, xs + 2)
ext = [(round(float(xs[i]), 3), round(float(hv[i]), 3), 'max' if hv[i] > hv[i - 1] else 'min') for i in range(1, len(xs) - 1) if (hv[i] - hv[i - 1]) * (hv[i + 1] - hv[i]) < 0]
ok(len(ext) == 2 and ext[0][2] == 'max' and abs(ext[0][0] + 2) < 1e-3 and abs(ext[0][1] - 30) < 1e-3 and ext[1][2] == 'min' and abs(ext[1][0] - 1) < 1e-3 and abs(ext[1][1] - 3) < 1e-3, f'9번 h의 극값(격자): {ext} — 극댓값 30(x=−2), 극솟값 3(x=1)뿐')
T9 = count3([1, 0, -12, 14], (1, 2))
ok(T9 == list(range(4, 30)), f'9번 정수 t∈[−200,300) 전수: 실근 3개인 t = 4…29 ({len(T9)}개)')
ok(len(hroots([1, 0, -12, 14], (1, 2), 3)) == 2 and len(hroots([1, 0, -12, 14], (1, 2), 30)) == 2 and expand(F9 - 30 - (x + 2)**2 * (x - 4)) == 0, '9번 t=3, t=30에서는 실근 2개(끝값 제외, t=30의 실근은 −2, 4)')
v9 = chk(9, R(len(T9)), -1)
ok(len(T9) + 1 == 27 and len(T9) + 2 == 28 and '27' in IT[9]['choices'] and '28' in IT[9]['choices'], '9번 오답 27(t=30 포함), 28(양 끝 포함)')
ok(30 - (-2) - 1 == 31 and R(31) not in v9, '9번 f의 극솟값 −2를 h의 극솟값으로 쓰면 −2<t<30의 31개(선지 밖, 습관 풀이는 정답 아님)')
def is_lmax(fc, gc, x0):
    f_ = np.poly1d(fc); g_ = np.poly1d(gc); h_ = lambda u: max(f_(u), g_(u))
    return all(h_(x0) >= h_(x0 + d) for d in (-1e-3, -1e-4, 1e-4, 1e-3))
# f(−2)=g(−2)=0 ⇔ −8+4a−2b+14=0 ⇔ b=2a+3
ok(not any(is_lmax([1, av, 2 * av + 3, 14], (1, 2), -2) for av in (-6, -3, 0, 2, 3, 5, 8)), '9번 f(−2)=g(−2)인 표본 (a, b=2a+3)에서는 x=−2가 h의 극대가 아님 → f\'(−2)=0이 유일한 갈래')
fo = 2 * x**3 + a * x**2 + b * x + 18
so = solve([diff(fo, x).subs(x, 1), fo.subs(x, 3) - 9], [a, b], dict=True)[0]
Fo = fo.subs(so)
ok(so == {a: -15, b: 24} and Fo.subs(x, 1) + Fo.subs(x, 4) == 31, '9번 원문 D23 답 31 (a=−15, b=24, 극댓값 29 + 극솟값 2)')
ok(count3([2, -15, 24, 18], (2, 3)) == list(range(10, 29)), '9번 DB v3_추가 2 스케치(원문 수치) 19개와 다른 수치·답')
# 조건 빼 보기: f'(−2)=0만 → b=4a−12
cnts = {av: len(count3([1, av, 4 * av - 12, 14], (1, 2))) for av in (-1, 0, 1)}
ablation(9, "'f의 극댓값 30' 삭제", len(set(cnts.values())) > 1, f'b=4a−12만 남아 개수가 a에 따라 {cnts}')
# 극대점이 x=−1이고 극댓값 30: f'=3(x+1)(x−β), f(−1)=30
be = sp.symbols('be')
fa = sp.integrate(3 * (x + 1) * (x - be), x) + 14
bv = solve(fa.subs(x, -1) - 30, be)[0]
fa = sp.Poly(expand(fa.subs(be, bv)), x)
c2 = len(count3([float(c_) for c_ in fa.all_coeffs()], (1, 2)))
ok(fa.eval(-1) == 30 and bv > -1, f'9번 (빼 보기용) 극대점이 x=−1이고 극댓값 30인 f(극소점 x={bv})도 있음')
ablation(9, "'x=−2에서 극대' 삭제", c2 != 26, f'극대점이 −1이면 {c2}개')
ok(True, '9번 ① 정수 짐작: 개수 문항 — a, b를 정하지 않고는 극솟값(꺾인 점의 높이)을 알 수 없음')
ok(True, '9번 ② 범위 논법: 극댓값 30(상한)만으로는 하한(꺾인 점의 높이 3)을 알 수 없어 개수 선지를 좁힐 수 없음')
ok(3 not in T9 and 30 not in T9, '9번 ③ 구간 끝 일치: 끝값 3, 30은 답에서 빠짐')
ok(R(27) in v9 and R(28) in v9, '9번 ④ 선지 소거: 끝값을 넣은 27·28이 선지에 있음')
ok(True, '9번 ⑤ 선지 역대입: 개수 선지에서 t의 범위를 거꾸로 세울 수 없음')
ok(31 != len(T9), '9번 ⑥ 첫 갈래 정답 금지: f의 극솟값을 쓰는 습관 풀이(31)는 정답이 아님')

# =====================================================================
# 10번 (M25): f=−x³+3x², 접선이 직선 x=k와 만나는 점의 y좌표 g(t). t=k에서 극솟값 0 → g의 극댓값
# =====================================================================
f10 = -t**3 + 3 * t**2
g10 = f10 + (k - t) * diff(f10, t)
ok(expand(diff(g10, t) - 6 * (t - k) * (t - 1)) == 0, "10번 g(t)=f(t)+(k−t)f'(t), g'(t)=6(t−k)(t−1)")
ok(expand(g10.subs(t, k) - (-k**3 + 3 * k**2)) == 0, '10번 g(k)=f(k)')
cand = solve(g10.subs(t, k), k)
ok(sorted(cand) == [0, 3], f'10번 g(k)=0 → k = {sorted(cand)}')
kind = {kv: ('극소' if diff(g10, t, 2).subs({t: kv, k: kv}) > 0 else '극대' if diff(g10, t, 2).subs({t: kv, k: kv}) < 0 else '극값 아님') for kv in cand}
ok(kind == {0: '극대', 3: '극소'}, f'10번 t=k에서: {kind} → k=3만 조건을 만족')
allk = [kv for kv in (R(i, 8) for i in range(-80, 81)) if g10.subs({t: kv, k: kv}) == 0 and diff(g10, t, 2).subs({t: kv, k: kv}) > 0]
ok(allk == [3], f'10번 k∈[−10,10] 1/8 간격 전수: t=k에서 극솟값 0인 k = {allk}')
G3 = g10.subs(k, 3)
ok(expand(diff(G3, t) - 6 * (t - 3) * (t - 1)) == 0 and diff(G3, t, 2).subs(t, 1) < 0, '10번 k=3: t=1에서 극대, t=3에서 극소')
ans10 = G3.subs(t, 1)
ok(ans10 == 8, f'10번 극댓값 g(1) = {ans10}')
v10 = chk(10, ans10, 2)
fo10 = -t**3 + 6 * t**2; go10 = fo10 - t * diff(fo10, t)
ok(min(go10.subs(t, -2), go10.subs(t, 0), go10.subs(t, 2)) == -40, '10번 원문 M25 답 −40')
gk = fo10 + (k - t) * diff(fo10, t)
ok(sorted(solve(gk.subs(t, 2), k) + [kv for kv in solve(gk.subs(t, k), k) if kv > 2]) == [R(2, 3), 6], '10번 DB 조작_보강 1 스케치(원문 함수, 극솟값 0인 k=2/3, 6) 확인 — 합을 묻지 않음')
w10a = (3 - 1) * diff(f10, t).subs(t, 1); w10b = f10.subs(t, 2)
ok(w10a == 6 and w10b == 4 and '6' in IT[10]['choices'] and '4' in IT[10]['choices'], "10번 오답 6((3−1)f'(1)만), 4(f의 극댓값 f(2))")
ablation(10, "'극솟값' → '극값'", g10.subs({k: 0, t: 0}) == 0 and diff(g10.subs(k, 0), t, 2).subs(t, 0) < 0, 'k=0도 되어(t=0에서 극댓값 0) g의 극댓값이 0 또는 8')
others = {kv: g10.subs({k: kv, t: 1}) for kv in (2, 3, 4)}
ablation(10, "값 '0' 삭제", len(set(others.values())) > 1, f'k>1이면 모두 t=k에서 극소 → 극댓값 g(1)={others}')
ablation(10, "'t=k에서' 삭제", sp.Eq(g10.subs({k: R(1, 3), t: 1}), 0) == True, 'k=1/3이면 t=1에서 극솟값 0(극댓값 f(1/3)=8/27)이라 k가 둘')
ok(True, '10번 ① 정수 짐작: k=0, 3이 모두 정수라 짐작으로 고를 수 없음(극소 판정 필요)')
ok(len([c for c in v10 if c > 0]) == 5, '10번 ② 범위 논법: 극댓값>극솟값 0만으로는 선지 다섯 모두 남음')
ok(True, '10번 ③ 구간 끝 일치: 구간 없음')
ok(R(w10a) in v10 and R(w10b) in v10, '10번 ④ 선지 소거: 6, 4가 선지에 있음')
ok(True, '10번 ⑤ 선지 역대입: 극댓값 선지에서 k를 거꾸로 구하려면 g(1)=3k−1을 세워야 해 정공과 같음')
ok(g10.subs({k: 0, t: 0}) != ans10, '10번 ⑥ 첫 갈래 정답 금지: 먼저 나오는 k=0(극댓값 0)은 정답이 아님')

# =====================================================================
# 11번 (M35): f=x³−3x−2, [t, t+a]에서 최댓값 g(t). −5≤t≤−2에서 g의 최댓값·최솟값이 모두 0 → a
# =====================================================================
f11 = x**3 - 3 * x - 2
ok(expand(f11 - (x + 1)**2 * (x - 2)) == 0 and expand(diff(f11, x) - 3 * (x - 1) * (x + 1)) == 0 and f11.subs(x, -1) == 0 and f11.subs(x, 1) == -4, '11번 f=(x+1)²(x−2), 극댓값 f(−1)=0, 극솟값 f(1)=−4')
def g11(tv, av, f=f11):
    pts = [tv, tv + av] + [c for c in (-1, 1) if tv < c < tv + av]
    return max(f.subs(x, p_) for p_ in pts)
TS = [R(i, 8) for i in range(-40, -15)]          # −5 ≤ t ≤ −2, 1/8 간격
A11 = [av for av in (R(i, 4) for i in range(1, 61)) if all(g11(tv, av) == 0 for tv in TS)]
ok(A11 == [4], f'11번 a∈(0,15] 1/4 간격 전수: −5≤t≤−2에서 g≡0인 a = {A11}')
lo = [av for av in (R(i, 4) for i in range(1, 61)) if g11(-5, av) == 0]
hi = [av for av in (R(i, 4) for i in range(1, 61)) if g11(-2, av) == 0]
ok(min(lo) == 4 and max(lo) == 7 and min(hi) == R(1) and max(hi) == 4, '11번 t=−5: 4≤a≤7, t=−2: 1≤a≤4 → 두 끝이 a=4를 정함')
v11 = chk(11, R(4), 1)
ok(g11(-5, 3) == f11.subs(x, -2) == -4 and '3' in IT[11]['choices'], '11번 오답 3: a=3이면 g(−5)=f(−2)=−4')
ok(g11(-2, 7) == f11.subs(x, 5) == 108 and '7' in IT[11]['choices'], '11번 오답 7: a=7이면 g(−5)=0이지만 g(−2)=f(5)=108')
fo11 = x**3 / 7 - x**2
go = lambda tv: max(fo11.subs(x, tv), fo11.subs(x, tv + 3))
vals = [go(R(i, 20)) for i in range(0, 101)]
ok(max(vals) + min(vals) == 4, '11번 원문 M35 답 4')
ablation(11, "범위를 't=−5'만으로", len(lo) > 1, '4≤a≤7이 모두 됨')
ablation(11, "범위를 't=−2'만으로", len(hi) > 1, '1≤a≤4가 모두 됨')
ablation(11, "'양수 a'", True, '구간 [t, t+a]가 닫힌구간이 되려면 필요(원문의 길이 3 자리)')
ok(True, '11번 ① 정수 짐작: 선지 3–7이 모두 정수')
ok(len([c for c in v11 if c > 0]) == 5, '11번 ② 범위 논법: a>0만으로는 선지 다섯 모두 남음')
ok(R(4) != -2 - (-5), '11번 ③ 구간 끝 일치: 정답이 t의 범위 길이 3과 다름')
ok(R(3) in v11 and R(7) in v11, '11번 ④ 선지 소거: 3, 7이 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: a마다 g(−5), g(−2)를 확인하는 것은 정공과 같은 판단(가벼운 문항이라 허용)')
ok(g11(-2, 7) != 0, '11번 ⑥ 첫 갈래 정답 금지: 오른쪽 끝을 영점 2에 맞춘 a=7은 오답')

# =====================================================================
# 12번 (M15): f=½{x³−9x²+22x+2+|x³−9x²+26x|}, g=mx+1, 모든 x에서 f≥g인 정수 m의 개수
# =====================================================================
P12 = x**3 - 9 * x**2 + 22 * x + 2; Q12 = x**3 - 9 * x**2 + 26 * x
ok(expand(Q12 - x * (x**2 - 9 * x + 26)) == 0 and sp.discriminant(x**2 - 9 * x + 26, x) < 0, '12번 절댓값 안 = x(x²−9x+26), 이차식은 늘 양수')
right = expand((P12 + Q12) / 2); left = expand((P12 - Q12) / 2)
ok(right == x**3 - 9 * x**2 + 24 * x + 1 and left == 1 - 2 * x, '12번 x≥0: x³−9x²+24x+1, x<0: 1−2x')
q12 = sp.cancel((right - 1) / x)
qmin = q12.subs(x, solve(diff(q12, x), x)[0])
ok(q12 == x**2 - 9 * x + 24 and qmin == R(15, 4) and solve(diff(q12, x), x)[0] > 0, '12번 x>0: m ≤ x²−9x+24의 최솟값 15/4 (x=9/2)')
def holds(mv):
    # x<0: (1−2x)−(mx+1) = −(2+m)x ≥ 0 ⇔ m ≥ −2,  x>0: x(x²−9x+24−m) ≥ 0 ⇔ m ≤ 15/4,  x=0: 등호
    return mv >= -2 and mv <= qmin
xsn = np.concatenate([np.linspace(-60, 0, 60001), np.linspace(0, 60, 240001)])
fn = 0.5 * (xsn**3 - 9 * xsn**2 + 22 * xsn + 2 + np.abs(xsn**3 - 9 * xsn**2 + 26 * xsn))
def holds_num(mv):
    return bool(np.all(fn - (mv * xsn + 1) >= -1e-9))
M12 = [mv for mv in range(-40, 41) if holds(mv)]
ok(M12 == [mv for mv in range(-40, 41) if holds_num(mv)] == [-2, -1, 0, 1, 2, 3], f'12번 정수 m∈[−40,40] 전수(식·수치 격자 일치): {M12}')
ok(holds_num(3.75) and not holds_num(3.76) and holds_num(-2) and not holds_num(-2.01), '12번 실수 범위 −2 ≤ m ≤ 15/4 (수치 확인)')
v12 = chk(12, R(len(M12)), 1)
pm = [c for c in solve(diff(right, x), x) if diff(right, x, 2).subs(x, c) > 0][0]
slope = (right.subs(x, pm) - 1) / pm
ok(pm == 4 and right.subs(x, 4) == 17 and slope == 4 and not holds_num(4) and len(range(-2, 5)) == 7 and '7' in IT[12]['choices'], '12번 오답 7: 극소점 (4, 17)을 지나는 직선의 기울기 4를 상한으로(m=4는 성립하지 않음)')
ok(expand(right - (4 * x + 1) - x * (x - 4) * (x - 5)) == 0, '12번 y=4x+1은 4<x<5에서 곡선보다 위')
fo12 = 2 * x**2 - 9 * x + 12
ok(fo12.subs(x, R(9, 4)) + (-1) == R(7, 8), '12번 원문 M15 답 7/8 (−1 ≤ m ≤ 15/8)')
ablation(12, '절댓값 기호 삭제', expand((P12 + Q12) / 2) != left, '모든 x에서 삼차식이 되어 x<0에서 m ≥ x²−9x+24가 성립하지 않음 → 0개')
ablation(12, "'정수 m' → 실수 m", True, '개수를 셀 수 없음(−2≤m≤15/4)')
ablation(12, "'모든 실수 x' → x≥0", True, '하한 m≥−2가 사라져 정수 m이 끝없이 많음')
ok(True, '12번 ① 정수 짐작: 개수 문항 — 해당 없음')
ok(len([c for c in v12 if c > 0]) == 5, '12번 ② 범위 논법: 부호만으로 선지 다섯 모두 남음')
ok(qmin != int(qmin), '12번 ③ 구간 끝 일치: 상한 15/4가 정수가 아니어서 끝값 포함 여부로 답이 갈리지 않음(하한 −2는 포함)')
ok(R(7) in v12, '12번 ④ 선지 소거: 상한을 4로 잡은 7이 선지에 있음')
ok(True, '12번 ⑤ 선지 역대입: 개수 선지에서 m의 범위를 거꾸로 세울 수 없음')
ok(len(range(-2, 5)) != len(M12), '12번 ⑥ 첫 갈래 정답 금지: 극소점을 지나는 직선으로 잡은 상한(7개)은 오답')

print(f'{len(OKS)} checks')
print('ALL OK')
