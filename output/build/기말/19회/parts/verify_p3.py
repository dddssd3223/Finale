# -*- coding: utf-8 -*-
# p3.py (19회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re, sys
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly, oo, Piecewise

x, t, s = symbols('x t s', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 1, 11: 4, 12: 3}
DBREF = {9: 'M33 후보_순위 4', 10: 'I42 후보_순위 2', 11: 'M35 예상밖 3', 12: 'J69 v3_추가 2'}
KEYS = {9: 'M33', 10: 'I42', 11: 'M35', 12: 'J69'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{(\d+)\}\{(\d+)\}', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
ok('음수 \\(c\\)' in IT[9]['body'], '9번 2판: 음수 c를 본문에 줌(갈래·부호 판단 덜기)')
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect(어려워짐 아님)·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작 있음')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구(이러한·이와 같은·오직 하나) 없음')
    txt = text(it)
    ok('<br' not in txt and '<div style' not in txt and 'fig' not in txt and '<img' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    ok(re.search(r'\?(\s*\(단,[^()]*(\\\([^()]*\\\)[^()]*)*\))?\s*$', it['body']) is not None and not it.get('after'), f'{n_}번 질문이 본문 끝(상자 앞)')
    ok(not re.search(r'최[댓솟]값이\s*\\\(.*?\\\)\s*일 때', txt), f'{n_}번 주어진 최댓값·최솟값에서 매개변수를 거꾸로 구하는 꼴 아님')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[9]['cond']] == [''] and [c[0] for c in IT[12]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (10, 11)), '9번 라벨 없는 상자(원문), 12번 (가)(나)(원문), 10·11번 상자 없음')
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 3, 4, 5], '9–12번 정답 번호 묶음 ①③④⑤ = 분담표(④⑤①③) 묶음')
ok(sum('\\int' in text(IT[n_]) for n_ in (10, 11)) == 1, '10·11번 중 정적분으로 정의된 함수는 10번 하나(같은 장치 피함)')
ok(not any(w in text(IT[n_]) for n_ in (9, 10, 11) for w in ('수직선', '넓이')), '9·10·11번에 넓이·수직선 소재 없음(같은 쪽 넓이·수직선 둘 금지)')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    txt = text(IT[n_])
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', txt))
    body_nums = {Rational(s_) for s_ in re.findall(r'-?\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M33): f=x⁴+ax³+b, 실수 c, 미분가능한 g=f (x<c), 4−f (x≥c), S={k : |g−k| 미분가능}, S의 원소의 합 11/3 → 3f(1)
# =====================================================================
a, b, c, k = symbols('a b c k', real=True)
M9 = 4
fx = lambda av, bv: x**4 + av * x**3 + bv

def S_of(av, bv, cv):
    """g가 연속(f(c)=M/2)일 때 S를 정확히 구함. |h|는 h의 영점에서 h'=0일 때만 미분가능(h 미분가능일 때),
    h가 x=c에서 꺾이면(좌·우 미분계수 다름) 그 점이 영점일 때·아닐 때 모두 |g−k|는 미분가능하지 않음."""
    F = fx(av, bv); Fp = diff(F, x)
    assert sp.simplify(F.subs(x, cv) - Rational(M9, 2)) == 0
    if sp.simplify(Fp.subs(x, cv)) != 0:          # g가 x=c에서 꺾임 → 모든 k에서 |g−k| 미분불가
        return set()
    pieces = [(F, Fp, lambda r: r < cv), (M9 - F, -Fp, lambda r: r >= cv)]
    crit = set()
    for G, Gp, dom in pieces:
        for r in sp.Poly(Gp, x).real_roots():
            if dom(r): crit.add(sp.simplify(G.subs(x, r)))
    out = set()
    for kv in crit:                                # 임계값이 아닌 k는 g′≠0인 실근(사잇값 정리로 존재)이 있어 S 밖
        good = True
        for G, Gp, dom in pieces:
            for r in sp.Poly(expand(G - kv), x).real_roots():
                if dom(r) and sp.simplify(Gp.subs(x, r)) != 0: good = False
        if good: out.add(kv)
    return out

# 미분가능 ⇒ f(c)=2, f'(c)=0
fpc = factor(diff(fx(a, b), x).subs(x, c))
ok(fpc == c**2 * (3 * a + 4 * c), f"9번 f'(c)=c²(4c+3a) → c=0 또는 a=−4c/3 ({fpc})")
# (ii) c≠0: a=−4c/3, b=2+c⁴/3, S={g(0), 2}
bc = solve(fx(-Rational(4, 3) * c, b).subs(x, c) - 2, b)[0]
ok(expand(bc - (2 + c**4 / 3)) == 0, '9번 c≠0: f(c)=2에서 b=2+c⁴/3')
# c>0이면 g(0)=b, c<0이면 g(0)=4−b
neg = [r for r in solve(sp.Eq((4 - bc) + 2, Rational(11, 3)), c) if r.is_real]
ok(not [r for r in solve(sp.Eq(bc + 2, Rational(11, 3)), c) if r.is_real], '9번 (음수 c 없을 때) c>0: b+2=11/3 → c⁴=−1, 실수 해 없음(원문 습관 S={b,2}는 막힘)')
ok(sorted(neg) == [-1, 1] and [r for r in neg if r < 0] == [-1], f'9번 c<0: (4−b)+2=11/3 → c⁴=1, 음수 해 c=−1 (후보 {neg})')
A9, B9, C9 = Rational(4, 3), Rational(7, 3), -1
ok(S_of(A9, B9, C9) == {2, Rational(5, 3)} and sum(S_of(A9, B9, C9)) == Rational(11, 3), f'9번 해 a=4/3, b=7/3, c=−1에서 S={S_of(A9, B9, C9)}, 합 11/3')
# 전수: c≠0 격자(±1/4 간격)로 S의 원소의 합 = 11/3인 c는 −1뿐
grid = [Rational(i, 4) for i in range(-16, 17) if i != 0]
hit = [cv for cv in grid if sum(S_of(-Rational(4, 3) * cv, 2 + cv**4 / 3, cv)) == Rational(11, 3)]
ok(hit == [-1], f'9번 c≠0 격자 −4..4 전수: 합 11/3인 c = {hit}')
ok(all(len(S_of(-Rational(4, 3) * cv, 2 + cv**4 / 3, cv)) == 2 for cv in grid), '9번 c≠0이면 g는 감소함수이고 S는 원소 2개 {g(0), 2}')
# (i) c=0: b=2, a 임의 → S는 공집합 또는 {2}
c0 = {av: S_of(av, 2, 0) for av in [Rational(i, 2) for i in range(-8, 9)]}
ok(all((v == set()) if av != 0 else (v == {2}) for av, v in c0.items()), '9번 (음수 c 없을 때) c=0: a≠0이면 S=∅, a=0이면 S={2} → 합 11/3 불가')
# |g−k| 미분가능 판정 직접 확인(해에서 k=2: 근 x=−1, k=5/3: 근 x=0에서 좌·우 미분계수 0, k=1: 근에서 꺾임)
F9 = fx(A9, B9)
g9 = Piecewise((F9, x < C9), (M9 - F9, True))
for kv, r_ in ((2, -1), (Rational(5, 3), 0)):
    left = sp.limit((sp.Abs(g9 - kv) - sp.Abs(g9.subs(x, r_) - kv)) / (x - r_), x, r_, '-')
    right = sp.limit((sp.Abs(g9 - kv) - sp.Abs(g9.subs(x, r_) - kv)) / (x - r_), x, r_, '+')
    ok(left == 0 and right == 0, f'9번 k={kv}: |g−k|가 근 x={r_}에서 미분가능(좌·우 미분계수 0)')
r1 = [r for r in sp.Poly(expand(M9 - F9 - 1), x).real_roots() if r >= C9]
ok(len(r1) == 1 and diff(M9 - F9, x).subs(x, r1[0]) != 0, '9번 k=1: 근에서 g′≠0이라 |g−1|이 꺾임 → 1∉S')
ans9 = 3 * F9.subs(x, 1)
ok(ans9 == 14, f'9번 3f(1)={ans9}')
chk(9, ans9, dset=(2,))
ok(3 * fx(-Rational(4, 3), B9).subs(x, 1) == 6, '9번 오답 6: c⁴=1에서 c=1(양수)로 잡아 a=−4/3')
ok(3 * fx(0, B9).subs(x, 1) == 10, '9번 오답 10: f′(c)=0에서 a를 정하지 않고 a=0')
# 빼 보기
fam9 = {3 * fx(-Rational(4, 3) * cv, 2 + cv**4 / 3).subs(x, 1) for cv in (-1, -2, 1)}
ok(len(fam9) == 3, '9번 합 11/3이 없으면 c(≠0)마다 3f(1)이 달라 정해지지 않음')
print('ABLATION 9 S의 모든 원소의 합 11/3: 필요(없으면 c가 정해지지 않음)')
# '미분가능' 대신 원문처럼 '연속'만 주면: f'(c)≠0이면 S=∅이라 합 조건에서 f'(c)=0이 다시 나옴 → 답 같음(원문 '연속'도 같은 성질)
cv_ = Rational(1, 2); av_ = 1; bv_ = 2 - (cv_**4 + av_ * cv_**3)
ok(diff(fx(av_, bv_), x).subs(x, cv_) != 0 and S_of(av_, bv_, cv_) == set(), "9번 연속만이고 f'(c)≠0이면 x=c에서 꺾여 S=∅ (원문 핵심 판정)")
print("ABLATION 9 미분가능: 원문 '연속' 자리의 전제(빼도 S≠∅에서 연속·f'(c)=0이 다시 나와 답 그대로 — 원문 '연속'과 같은 성질). 꺾인 점 판정을 덜어 낸 경량화 문장(2판 note)")
print("ABLATION 9 음수 c: 원문 '양수 c' 자리의 전제(빼도 c=0은 S=∅·{2}, c>0은 c⁴<0으로 막혀 답 그대로 — 위 두 OK가 확인). 갈래·부호 판단을 덜어 낸 경량화 문장(2판, 측정 8.7 반영)")
# 원문 M33: c>0, 8−f, 개수 2·합 25/3 → f(2)=29/3
fo = x**4 - Rational(4, 3) * x**3 + Rational(13, 3)
ok(fo.subs(x, 1) == 4 and diff(fo, x).subs(x, 1) == 0 and fo.subs(x, 0) + 4 == Rational(25, 3) and fo.subs(x, 2) == Rational(29, 3), '9번 원문 M33 정답 29/3 (c=1, a=−4/3, b=13/3)')

# =====================================================================
# 10번 (I42): f=x²+a (x≤1), x²−6x+8 (x>1) 연속, g=∫_{−2}^x t f(t)dt의 최솟값
# =====================================================================
av = solve(sp.Eq(1 + a, 1 - 6 + 8), a)
ok(av == [2], f'10번 연속 조건 a={av}')
f1, f2 = x**2 + 2, x**2 - 6 * x + 8
def g10(X, A=2, lo=-2):
    F1 = x**2 + A
    if X <= 1: return integrate(t * F1.subs(x, t), (t, lo, X))
    return integrate(t * F1.subs(x, t), (t, lo, 1)) + integrate(t * f2.subs(x, t), (t, 1, X))
ok(all(f1.subs(x, xv) > 0 for xv in [Rational(i, 4) for i in range(-40, 5)]) and expand(f2 - (x - 2) * (x - 4)) == 0, '10번 x≤1에서 f>0, x>1에서 f=(x−2)(x−4)')
# g′=xf 부호: 경계 0, 2, 4
sgn = [sp.sign(xv * (f1 if xv <= 1 else f2).subs(x, xv)) for xv in (-1, 1, 3, 5)]
ok(sgn == [-1, 1, -1, 1], f"10번 g′=xf 부호 {sgn}: x=0·4 극소, x=2 극대")
vals = {p: g10(p) for p in (0, 1, 2, 4)}
ok(vals[0] == -8 and vals[1] == Rational(-27, 4) and vals[2] == -5 and vals[4] == -9, f'10번 g(0), g(1), g(2), g(4) = {vals}')
ok(integrate(t * f1.subs(x, t), (t, -1, 1)) == 0, '10번 기함수 소거: ∫_{−1}^{1} t(t²+2)dt=0')
# 전수: 정확 g의 격자 최솟값과 양 끝 극한
G1 = integrate(t * f1.subs(x, t), (t, -2, x)); G2 = vals[1] + integrate(t * f2.subs(x, t), (t, 1, x))
ok(sp.limit(G1, x, -oo) == oo and sp.limit(G2, x, oo) == oo, '10번 x→±∞일 때 g→∞ (최솟값 존재)')
crit = [r for r in sp.Poly(diff(G1, x), x).real_roots() if r <= 1] + [r for r in sp.Poly(diff(G2, x), x).real_roots() if r > 1]
mins = min([G1.subs(x, r) for r in crit if r <= 1] + [G2.subs(x, r) for r in crit if r > 1])
grid10 = min(min(G1.subs(x, Rational(i, 20)) for i in range(-200, 21)), min(G2.subs(x, Rational(i, 20)) for i in range(21, 200)))
ok(sorted(set(crit)) == [0, 2, 4] and mins == -9 and grid10 >= -9, f'10번 임계점 {sorted(set(crit))}, 최솟값 {mins} (격자 최솟값 {grid10} ≥ −9)')
ans10 = mins
chk(10, ans10)
ok(vals[0] == -8, '10번 오답 −8: 원문처럼 극소를 x=0 하나로 보아 g(0)')
ok(vals[2] == -5, '10번 오답 −5: f(x)=0인 x=2를 극소로 보아 g(2)')
# 빼 보기
mins_a = {}
for A in (1, 2, 3):
    H1 = integrate(t * (t**2 + A), (t, -2, x)); H2 = H1.subs(x, 1) + integrate(t * f2.subs(x, t), (t, 1, x))
    mins_a[A] = min(H1.subs(x, 0), H2.subs(x, 4))
ok(len(set(mins_a.values())) == 3, f'10번 연속 조건이 없으면 a마다 최솟값이 다름 {mins_a}')
print('ABLATION 10 실수 전체의 집합에서 연속: 필요(없으면 a가 정해지지 않음)')
# 원문 I42: ㄱ 참, ㄴ 거짓, ㄷ 참 → ③ ㄱ, ㄷ
fo1, fo2 = x**2 + 1, 2 * x
go1 = integrate(t * fo1.subs(x, t), (t, -1, x)); go2 = go1.subs(x, 1) + integrate(t * fo2.subs(x, t), (t, 1, x))
ok(go1.subs(x, 1) == 0 and go1.subs(x, 0) == Rational(-3, 4) and sp.limit(go1, x, -oo) == oo and sp.limit(go2, x, oo) == oo, '10번 원문 I42: g(1)=0, 극소 −3/4뿐(극대 없음), 양 끝 ∞ → 정답 ③ ㄱ, ㄷ')

# =====================================================================
# 11번 (M35): f=2x³−13x², g(t)=[t−1, t+3]에서 f의 최댓값, −5≤t≤5에서 g(t)=f(t+3)인 정수 t의 개수
# =====================================================================
f11 = 2 * x**3 - 13 * x**2
ok(expand(diff(f11, x) - 2 * x * (3 * x - 13)) == 0, "11번 f′=2x(3x−13): x=0 극대, x=13/3 극소")
ok(expand(f11.subs(x, s + 4) - f11.subs(x, s) - 8 * (s - 2) * (3 * s + 5)) == 0, '11번 f(s+4)−f(s)=8(s−2)(3s+5)')
def gmax(tv):
    lo, hi = tv - 1, tv + 3
    cand = [lo, hi] + [r for r in (0, Rational(13, 3)) if lo < r < hi]
    return max(f11.subs(x, r) for r in cand)
cnt = [tv for tv in range(-5, 6) if gmax(tv) == f11.subs(x, tv + 3)]
ok(cnt == [-5, -4, -3, 3, 4, 5], f'11번 −5..5 정수 전수: g(t)=f(t+3)인 t = {cnt}')
fine = [Rational(i, 8) for i in range(-80, 81)]
ok(all((gmax(tv) == f11.subs(x, tv + 3)) == (tv <= -3 or tv >= 3) for tv in fine), '11번 1/8 간격 −10..10: g(t)=f(t+3) ⇔ t≤−3 또는 t≥3')
ok(gmax(-3) == 0 == f11.subs(x, 0) and gmax(3) == f11.subs(x, 2) == f11.subs(x, 6) == -36, '11번 경계 t=−3(구간 [−4,0], 최댓값 f(0)), t=3(f(2)=f(6)=−36) 모두 포함')
ans11 = len(cnt)
chk(11, ans11)
ok(len([tv for tv in range(0, 6) if gmax(tv) == f11.subs(x, tv + 3)]) == 3, '11번 오답 3: t≥0쪽만 보면 3, 4, 5')
ok(len([tv for tv in cnt if tv != -3]) == 5, '11번 오답 5: t=−3을 극대점을 품는 구간으로만 보아 뺌')
# 빼 보기
ok(len([tv for tv in range(-50, 51) if gmax(tv) == f11.subs(x, tv + 3)]) == 96, '11번 −5≤t≤5가 없으면 정수 t가 끝없이 늘어남(−50..50에서 96개)')
print('ABLATION 11 −5≤t≤5: 필요(없으면 개수가 정해지지 않음)')
# 원문 M35: 합 4
fo = x**3 / 7 - x**2
def go(tv):
    cand = [tv, tv + 3] + [r for r in (0, Rational(14, 3)) if tv < r < tv + 3]
    return max(fo.subs(x, r) for r in cand)
gv = [go(Rational(i, 20)) for i in range(0, 101)]
ok(max(gv) + min(gv) == 4, '11번 원문 M35 정답 4 (최댓값 64/7, 최솟값 −36/7)')

# =====================================================================
# 12번 (J69): (가) 0≤t≤2 v=2t³−8t, (나) t>2 a=6t+c, v 연속, 방향 전환 t=3 → [0,4] 거리
# =====================================================================
C, D = symbols('C D', real=True)
def absint(V, lo, hi):
    """|V|의 정적분: 구간 안 실근에서 나눠 부호대로 더함"""
    pts = sorted({lo, hi} | {r for r in sp.Poly(expand(V), t).real_roots() if lo < r < hi})
    return sum(sp.Abs(integrate(V, (t, pts[i], pts[i + 1]))) for i in range(len(pts) - 1))
v1 = 2 * t**3 - 8 * t
v2 = 3 * t**2 + C * t + D
Dsol = solve(sp.Eq(v2.subs(t, 2), v1.subs(t, 2)), D)[0]
v2c = expand(v2.subs(D, Dsol))
ok(v1.subs(t, 2) == 0 and factor(v2c - (t - 2) * (3 * t + 6 + C)) == 0, '12번 v(2)=0, t>2에서 v=(t−2)(3t+6+c)')
def turns_at3(cv):
    V = v2c.subs(C, cv); e = Rational(1, 1000)
    return sp.sign(V.subs(t, 3 - e)) * sp.sign(V.subs(t, 3 + e)) < 0
cs_ = [Rational(i, 2) for i in range(-60, 21)]
ok([cv for cv in cs_ if turns_at3(cv)] == [-15], '12번 c 격자 −30..10(1/2 간격) 전수: t=3에서 방향이 바뀌는 c = −15')
ok(solve(v2c.subs(t, 3), C) == [-15], '12번 v(3)=0 ⇔ c=−15 (방향 전환의 필요조건)')
V12 = v2c.subs(C, -15)
ok(expand(V12 - 3 * (t - 3) * (t - 2)) == 0, '12번 c=−15: v=3(t−2)(t−3)')
ok(all(v1.subs(t, Rational(i, 10)) < 0 for i in range(1, 20)) and V12.subs(t, Rational(5, 2)) < 0, '12번 t=2 양쪽에서 v<0 → t=2에서는 방향이 바뀌지 않음')
dist = integrate(-v1, (t, 0, 2)) + integrate(-V12, (t, 2, 3)) + integrate(V12, (t, 3, 4))
ok(dist == 11 and dist == absint(v1, 0, 2) + absint(V12, 2, 4), f'12번 거리 8+1/2+5/2={dist}')
chk(12, dist)
ok(integrate(-v1, (t, 0, 2)) + integrate(V12, (t, 2, 4)) == 10, '12번 오답 10: t>2에서 v≥0이라 보고 ∫_2^4 v=2를 더함')
V18 = v2c.subs(C, -18)
ok(diff(V12, t).subs(t, 3) != 0 and expand(V18 - 3 * (t - 2) * (t - 4)) == 0 and integrate(-v1, (t, 0, 2)) + absint(V18, 2, 4) == 12, '12번 오답 12: a(3)=0으로 c=−18, v=3(t−2)(t−4), 거리 8+4')
ok(6 * 2 + (-15) != diff(v1, t).subs(t, 2), "12번 (나)를 t≥2로 쓰면 a(2)=−3 ≠ v′(2)=16이라 모순 → t>2가 필요")
# 빼 보기
dfam = set()
for Dv in (Dsol.subs(C, -15), 0, 6):
    W = 3 * t**2 + C * t + Dv
    for cv in solve(W.subs(t, 3), C):
        Wc = W.subs(C, cv)
        dfam.add(integrate(-v1, (t, 0, 2)) + absint(Wc, 2, 4))
ok(len(dfam) >= 2, f'12번 속도의 연속이 없으면 적분상수가 남아 거리가 정해지지 않음 {dfam}')
print('ABLATION 12 속도 v(t)의 연속: 필요(없으면 t>2의 적분상수가 정해지지 않음)')
ok(len({integrate(-v1, (t, 0, 2)) + absint(v2c.subs(C, cv), 2, 4) for cv in (-15, -12, 0)}) == 3, '12번 방향 전환 t=3이 없으면 c마다 거리가 다름')
print('ABLATION 12 운동 방향이 t=3에서 바뀜: 필요(없으면 c가 정해지지 않음)')
# 원문 J69: 17
vo = expand(integrate(6 * t + 4, (t, 2, t)))
ok(integrate(-v1, (t, 0, 2)) + integrate(vo, (t, 2, 3)) == 17 and all(vo.subs(t, Rational(i, 10)) >= 0 for i in range(20, 31)), '12번 원문 J69 정답 17')

print(f'{len(OK)} checks')
print('ALL OK')
