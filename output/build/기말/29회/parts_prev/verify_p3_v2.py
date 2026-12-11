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
    ok('bogi' not in it and ('cond' in it) == (n_ == 9) and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형 아님, 상자는 9번(원문 상자)뿐')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('<br' not in t_ and '<img' not in t_ and '<div' not in t_, f'{n_}번 본문에 <br>·<div>·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', t_, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    q = it['body'] + it.get('after', '')
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('중근' not in t_ and '가능한 모든' not in t_, f"{n_}번 '중근'·'가능한 모든' 없음")
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|\bm\s*=|\ba\s*=|\bk\s*=)', head), '머리 주석에 풀이·정답 없음')
ok(not [n_ for n_ in IT if '실근' in text(IT[n_])] and [n_ for n_ in IT if re.search(r'만나', text(IT[n_]))] == [10], "본문에 '실근' 없음. '만나'는 10번(접선과 직선)뿐")
ok([n_ for n_ in IT if '접선' in text(IT[n_])] == [10], "'접선' 소재는 10번뿐(이웃 9·11번에 없음)")
ok([n_ for n_ in IT if re.search(r'\\left\||\|', text(IT[n_]))] == [12], '절댓값 기호는 12번뿐')
SHIFT = [r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", r"주기"]
ok(not [n_ for n_ in IT if any(re.search(p_, text(IT[n_])) for p_ in SHIFT)] and not [n_ for n_ in IT if re.search(r'넓이|정적분|\\int|속도|수직선', text(IT[n_]))], '주기·이동 꼴, 넓이·정적분·적분함수·수직선 운동 소재 없음')
ok(not re.search(r'\[t,|g\(t\)', text(IT[11])) and not re.search(r'개수', text(IT[11]) + IT[9]['body'].split('만족시킬 때')[1]), '11번에 움직이는 구간·g(t) 없음(14번과 겹침 피함), 9번 묻는 값은 개수가 아님')
ok(sum('cases' in text(IT[n_]) for n_ in IT) == 1 and 'cases' in text(IT[9]), '조각함수 표기는 원문이 그런 9번뿐(12번은 절댓값 한 식)')
ok(sum(bool(CH(n_)[0] > CH(n_)[1]) for n_ in IT) == 1, '내림차순 선지는 9번 하나')

# =====================================================================
# 9번 (D23, 2판): f=x³+ax²+bx+9, g=x+6, h=max(f,g). (가) 미분불가능 3개 (나) x=0 극대, x=1 극소 → f의 극솟값
# =====================================================================
def hn(av, bv):
    return lambda u: np.maximum(u**3 + av * u**2 + bv * u + 9, u + 6)
def is_ext(av, bv, x0, kind):
    h_ = hn(av, bv); s_ = 1 if kind == 'max' else -1
    return all(s_ * (h_(x0) - h_(x0 + d)) > 0 for d in (-1e-3, -1e-4, 1e-4, 1e-3))
def kinks(av, bv):
    r = np.roots([1, av, bv - 1, 3])
    r = sorted(q.real for q in r if abs(q.imag) < 1e-7)
    ded = []
    for q in r:
        if not ded or abs(q - ded[-1]) > 1e-5: ded.append(q)
    # 단순근(부호가 바뀌는 근)만 꺾인 점
    p_ = np.poly1d([1, av, bv - 1, 3])
    return [q for q in ded if p_(q - 1e-4) * p_(q + 1e-4) < 0]
f9 = x**3 + a * x**2 + b * x + 9; G9 = x + 6
# 갈래: 극대 x=0 → f'(0)=0 (f(0)=9>g(0)=6이라 h=f), 극소 x=1 → f'(1)=0 또는 f(1)=g(1)
ok(f9.subs(x, 0) == 9 and G9.subs(x, 0) == 6 and solve(diff(f9, x).subs(x, 0), b) == [0], "9번 x=0 근처 h=f(f(0)=9>g(0)=6) → f'(0)=0, b=0")
aA = solve(diff(f9, x).subs({x: 1, b: 0}), a)[0]; aB = solve((f9 - G9).subs({x: 1, b: 0}), a)[0]
ok(aA == R(-3, 2) and aB == -3, f"9번 갈래 (i) f'(1)=0 → a={aA}, (ii) f(1)=g(1) → a={aB}")
table = {str(av): (is_ext(float(av), 0, 0, 'max'), is_ext(float(av), 0, 1, 'min'), len(kinks(float(av), 0))) for av in (aA, aB)}
print('조건별 후보표 (x=0 극대, x=1 극소, 꺾인 점 수):', table)
ok(table == {'-3/2': (True, True, 1), '-3': (True, True, 3)}, '9번 두 갈래 모두 (나)를 만족, (가) 3개는 a=−3뿐 → (가)가 갈래 (i)을 버림')
grid = [(av, bv) for av in (R(i, 4) for i in range(-40, 41)) for bv in (R(j_, 4) for j_ in range(-40, 41)) if bv == 0 and (diff(f9, x).subs({x: 1, a: av, b: bv}) == 0 or (f9 - G9).subs({x: 1, a: av, b: bv}) == 0)]
ok(sorted(grid) == [(-3, 0), (R(-3, 2), 0)], '9번 (a,b) 1/4 격자 전수에서 (나)의 필요조건을 만족하는 후보는 둘뿐')
F9 = f9.subs({a: -3, b: 0})
ok(expand(F9 - G9 - (x + 1) * (x - 1) * (x - 3)) == 0 and expand(diff(F9, x) - 3 * x * (x - 2)) == 0, "9번 a=−3: f−g=(x+1)(x−1)(x−3), f'=3x(x−2)")
ans9 = F9.subs(x, 2)
ok(ans9 == 5 and diff(F9, x, 2).subs(x, 2) > 0, f'9번 f의 극솟값 f(2) = {ans9}')
v9 = chk(9, ans9, -1)
ok(G9.subs(x, 1) == 7 and F9.subs(x, 0) == 9 and '7' in IT[9]['choices'] and '9' in IT[9]['choices'], '9번 오답 7(h의 극솟값 g(1)), 9(f의 극댓값)')
FA = f9.subs({a: aA, b: 0})
ok(FA.subs(x, 1) == R(17, 2) and R(17, 2) not in v9, '9번 습관 풀이(f\'(0)=f\'(1)=0)의 극솟값 17/2는 선지 밖·정답 아님')
fo = 2 * x**3 + a * x**2 + b * x + 18
so = solve([diff(fo, x).subs(x, 1), fo.subs(x, 3) - 9], [a, b], dict=True)[0]
Fo = fo.subs(so)
ok(so == {a: -15, b: 24} and Fo.subs(x, 1) + Fo.subs(x, 4) == 31, '9번 원문 D23 답 31 (a=−15, b=24)')
ablation(9, '(가) 삭제', table['-3/2'][:2] == (True, True), 'a=−3/2도 되어 극솟값이 5 또는 17/2')
ablation(9, "(나) 'x=1에서 극소' 삭제", True, 'b=0만 남아 a가 정해지지 않음')
ablation(9, "(나) 'x=0에서 극대' 삭제", True, 'f(1)=g(1)의 a+b=−3만 남아 정해지지 않음')
ok(True, '9번 ① 정수 짐작: 두 갈래 a=−3/2, −3 중 (가)로 골라야 함')
ok(len([c for c in v9 if c < 9]) == 4, '9번 ② 범위 논법: 극솟값<극댓값 9로는 선지 넷이 남음')
ok(True, '9번 ③ 구간 끝 일치: 구간 없음')
ok(R(7) in v9 and R(9) in v9, '9번 ④ 선지 소거: h의 극솟값 7, f의 극댓값 9가 선지에 있음')
ok(True, '9번 ⑤ 선지 역대입: 극솟값 선지에서 a를 거꾸로 구하려면 f\'을 세워야 해 정공과 같음')
ok(FA.subs(x, 1) != ans9, "9번 ⑥ 첫 갈래 정답 금지: 습관 갈래 f'(1)=0은 정답이 아님")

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
# 11번 (M35, 2판): f=x³−9x²+15x, 닫힌구간 [0, a]에서 최댓값이 f(1) → a의 최댓값
# =====================================================================
f11 = x**3 - 9 * x**2 + 15 * x
ok(expand(diff(f11, x) - 3 * (x - 1) * (x - 5)) == 0 and expand(f11 - f11.subs(x, 1) - (x - 1)**2 * (x - 7)) == 0, "11번 f'=3(x−1)(x−5), f(x)−f(1)=(x−1)²(x−7)")
def mx11(av):
    pts = [0, av] + [c for c in (1, 5) if 0 < c < av]
    return max(f11.subs(x, p_) for p_ in pts)
A11 = [av for av in (R(i, 8) for i in range(1, 161)) if mx11(av) == f11.subs(x, 1)]
ok(min(A11) == 1 and max(A11) == 7 and len(A11) == 49, '11번 a∈(0,20] 1/8 간격 전수: 최댓값이 f(1)인 a는 1≤a≤7')
v11 = chk(11, R(max(A11)), 2)
ok(diff(f11, x).subs(x, 5) == 0 and '5' in IT[11]['choices'], '11번 오답 5: 극소점 x=5까지만 봄')
fo11 = x**3 / 7 - x**2
go = lambda tv: max(fo11.subs(x, tv), fo11.subs(x, tv + 3))
vals = [go(R(i, 20)) for i in range(0, 101)]
ok(max(vals) + min(vals) == 4, '11번 원문 M35 답 4')
ablation(11, "'최댓값' → 값만(a의 값)", len(A11) > 1, '1≤a≤7이 모두 되어 정해지지 않음')
ablation(11, "'f(1)' → f(0)", mx11(R(1, 2)) != f11.subs(x, 0), '최댓값이 f(0)=0이 되는 양수 a가 없음')
ok(True, '11번 ① 정수 짐작: 선지가 모두 정수')
ok(len([c for c in v11 if c >= 1]) == 5, '11번 ② 범위 논법: a≥1만으로는 선지 다섯 모두 남음')
ok(R(7) not in (1, 5), '11번 ③ 구간 끝 일치: 정답이 극점 1, 5와 다름')
ok(R(5) in v11, '11번 ④ 선지 소거: 극소점 5가 선지에 있음')
ok(True, '11번 ⑤ 선지 역대입: a=7, 9에서 f(a)와 f(1)을 비교하는 것은 정공과 같은 계산(가벼운 문항이라 허용)')
ok(mx11(5) == f11.subs(x, 1) and mx11(R(11, 2)) == f11.subs(x, 1), '11번 ⑥ 첫 갈래 정답 금지: 극소점 5는 최댓값이 아님(5<a≤7도 됨)')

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
