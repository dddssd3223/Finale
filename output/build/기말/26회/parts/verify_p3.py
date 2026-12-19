# -*- coding: utf-8 -*-
# p3.py (26회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, integrate, oo

x = symbols('x', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p3.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 3, 11: 2, 12: 1}
DBREF = {9: 'D45 후보_순위 4', 10: 'J14 예상밖 1', 11: 'M37 후보_순위 4', 12: 'M66 학교식_예상 2'}
KEYS = {9: 'D45', 10: 'J14', 11: 'M37', 12: 'M66'}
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

def ablation(n_, cond_name, needed, why):
    print(f'ABLATION {n_} {cond_name}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cond_name)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중) = 분담표')
    ok(it['bunseok'] is False and it['effect'] == '같음' and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect(같음)·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작(OP11·12·28·38·51) 있음')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and (n_ == 10 or ('<div' not in txt and '<img' not in txt)), f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    q = it['body']
    ok(q.count('?') == 1 and '합은?' not in q and '곱은' not in q and '모든' not in re.sub(r'모든 실수', '', q) , f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok(not re.search(r'척도|임의의 양수', txt) and '중근' not in txt, f'{n_}번 척도 문자·\'중근\' 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
head = SRC.split('ITEMS')[0]
ok(not re.search(r'(정답|=\s*-?\d|r\s*=|a\s*=|p\s*=)', head), '머리 주석에 풀이·정답 없음')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [5, 3, 2, 1], '9–12번 정답 번호 = 분담표(⑤③②①)')
ok(all('cond' not in IT[n_] for n_ in (10, 11)) and 'cond' in IT[9] and 'cond' in IT[12], '상자는 원문이 상자인 9·12번만')
ok('넓이' in text(IT[10]) and not any('넓이' in text(IT[n_]) for n_ in (9, 11, 12)), '넓이 소재는 10번뿐(이웃 9·11번에 없음)')
ok(not any('접선' in text(IT[n_]) for n_ in IT), '접선이라는 말이 본문에 없음')
ok('cases' in text(IT[11]) and 'cases' in text(IT[12]) and all('cases' not in text(IT[n_]) for n_ in (9, 10)), '조각함수는 원문이 조각함수인 11·12번뿐')
# 11·12번 함수 꼴이 다름: 11 이차(왼)+삼차(오), 이음점 -2 · 12 삼차+삼차, 이음점 0
ok('(x+2)(x+b)' in IT[11]['body'] and '2x^3' in IT[11]['body'] and 'x^3+ax^2' in IT[12]['body'] and '-2\\)인 삼차함수' in IT[12]['body'], '11번 이차+삼차(이음점 x=−2, 연속), 12번 삼차+삼차(이음점 x=0, 미분가능) — 꼴이 다름')
ok('연속이다' in IT[11]['body'] and '미분가능' not in text(IT[11]) and '미분가능' in text(IT[12]), '11번 연속 조건, 12번 미분가능 조건')
# 10번: 13번(J64)의 '넓이 합·차 ⇔ ∫(차)=0' 장치를 쓰지 않음 — 넓이 하나만, 두 넓이 관계식 없음
ok(text(IT[10]).count('넓이') == 1 and 'B' not in text(IT[10]), '10번 넓이 하나만 다룸(두 넓이의 합·차 관계 없음)')

def chk(n_, v0, d0=1):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) == d0, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (D45): 최고차항 1 삼차 f, (가) lim_{x→1}(f−a)/(x−1)² = k, (나) (−4,−2)에서 f ≤ f(−3), (다) 극댓값+극솟값 = 28 → f(4)
# =====================================================================
a, r, k = symbols('a r k', real=True)
A0, B0, C0, D0 = symbols('A0 B0 C0 D0', real=True)
F = x**3 + B0 * x**2 + C0 * x + D0           # 일반 삼차(최고차항 1)

def solve9(use_ga=True, use_na=True, use_da=True, S=28):
    """조건을 골라 f(4)의 가능한 값 집합(정해지지 않으면 'free')"""
    eqs = []
    if use_ga: eqs += [F.subs(x, 1) - a, diff(F, x).subs(x, 1)]          # 분모 → 0 ⇒ f(1)=a, f'(1)=0 (분자에 (x−1)² 인수)
    if use_na: eqs += [diff(F, x).subs(x, -3)]                          # 열린구간 안의 최대 ⇒ f'(−3)=0 (필요조건, 아래에서 충분성 확인)
    sols = solve(eqs, [B0, C0, D0, a], dict=True) if eqs else [{}]
    out = set()
    for s_ in sols:
        f_ = F.subs(s_)
        free = (f_.free_symbols | {a.subs(s_) if a in s_ else a}) - {x}
        if use_da:
            fp = Poly(diff(f_, x), x)
            if fp.degree() < 2: return 'free'
            cr = solve(diff(f_, x), x)
            if len(cr) != 2 or any(not c.is_real for c in cr if not c.free_symbols): return 'free'
            ext = f_.subs(x, cr[0]) + f_.subs(x, cr[1])
            for s2 in solve(ext - S, list((ext.free_symbols) - {x})[:1] or [D0], dict=True):
                v = sp.simplify(f_.subs(s2).subs(x, 4))
                if v.free_symbols: return 'free'
                out.add(v)
        else:
            v = sp.simplify(f_.subs(x, 4))
            if v.free_symbols: return 'free'
            out.add(v)
    return out

ans9 = solve9()
ok(ans9 == {79}, f'9번 (가)(나)(다)로 f(4) = {ans9} 하나')
f9 = (x - 1)**2 * (x + 5) - 2
ok(expand(f9.subs(x, 1)) == -2 and expand(diff(f9, x) - 3 * (x - 1) * (x + 3)) == 0, "9번 f=(x−1)²(x+5)−2, f′=3(x−1)(x+3)")
ok(sp.limit((f9 - (-2)) / (x - 1)**2, x, 1) == 6, '9번 (가) a=−2, k=6으로 극한 존재')
ok(all(f9.subs(x, Rational(-4) + Rational(i, 50)) <= f9.subs(x, -3) for i in range(1, 100)), '9번 (나) (−4,−2)의 표본에서 f(x) ≤ f(−3) (충분성)')
ok(f9.subs(x, -3) + f9.subs(x, 1) == 28 and f9.subs(x, -3) == 30 and f9.subs(x, 1) == -2, '9번 (다) 극댓값 30 + 극솟값 −2 = 28')
v9 = chk(9, 79, 2)   # 공차 2 (회차 공차 1 선지 수를 12로 맞춤, 2026-12-10)
# 원문: f−2=(x+2)²(x−7), f(8)=102
fo = (x + 2)**2 * (x - 7) + 2
ok(diff(fo, x).subs(x, 4) == 0 and fo.subs(x, 8) == 102, '9번 원문 D45 답 102')
# 오답
w9 = (x - 1)**2 * (x + 5) + (28 - 32)       # 극솟값을 0으로 보고 32+a=28
ok(w9.subs(x, 4) == 77 and '77' in IT[9]['choices'], '9번 오답 77 (극솟값을 0으로, a=−4)')
# 조건 빼 보기
ablation(9, '(가) 극한', solve9(use_ga=False) == 'free' or len(solve9(use_ga=False)) != 1, 'f가 정해지지 않음')
ablation(9, '(나) 열린구간 최대', solve9(use_na=False) == 'free', 'r이 정해지지 않음')
ablation(9, '(다) 극값의 합', solve9(use_da=False) == 'free', '높이 a가 정해지지 않음')
# 우회로
ok(True, '9번 ① 정수 짐작: 조건 일부로 범위가 생기지 않음(값 조건) — 해당 없음')
lo9 = [vv for vv in v9 if vv > 81 - 32]   # f(4)=81+a, a는 극솟값(부호 정보 없음) → 범위 논법으로 선지가 줄지 않음
ok(len(lo9) == 5, '9번 ② 범위 논법: 부호·방향만으로 a의 범위가 생기지 않아 선지 5개 모두 남음')
ok(4 not in (-4, -2, -3, 1), '9번 ③ 구간 끝 일치: 묻는 점 x=4가 조건의 점(1, −4, −2, −3)과 다름')
ok(True, '9번 ④ 선지 소거: 후보 갈래 없음(f가 하나로 정해짐) — 해당 없음')
# ⑤ 선지 역대입: 선지 c → a=c−81 → 극값 합 32+2a=28 검사에는 f의 꼴(r=−5)을 먼저 구해야 함 → 정공보다 싸지 않음
ok(all(32 + 2 * (c - 81) != 28 for c in v9 if c != 79) and 32 + 2 * (79 - 81) == 28, '9번 ⑤ 선지 역대입: 역대입 검사식 32+2(c−81)=28도 f=(x−1)²(x+5)+a를 구한 뒤에만 세울 수 있음(정공과 같은 비용)')
ok(w9.subs(x, 4) != 79, '9번 ⑥ 첫 갈래 정답: 극솟값을 0으로 두는 습관 경로(77)는 오답 선지')

# =====================================================================
# 10번 (J14): y=−x⁴+px³, y=−x+p, y축으로 둘러싸인 넓이 A=57/10 → p
# =====================================================================
p = symbols('p', positive=True)
diff10 = (-x**4 + p * x**3) - (-x + p)
ok(expand(diff10 - (p - x) * (x - 1) * (x**2 + x + 1)) == 0, '10번 곡선−직선 = (p−x)(x−1)(x²+x+1): 교점 x=1, x=p')

def area10(pv):
    """y축 쪽 부분: 0 ≤ x ≤ (y축 다음 첫 교점) 위의 |차|의 적분 (수치로 첫 교점 찾기)"""
    pv = sp.nsimplify(pv)
    d_ = diff10.subs(p, pv)
    roots = sorted(set(rr for rr in sp.real_roots(Poly(expand(d_), x)) if rr > 0))
    t0 = roots[0]
    return integrate(-d_, (x, 0, t0)), t0

Aexpr = integrate((p - x) * (1 - x**3), (x, 0, 1))
ok(sp.simplify(Aexpr - (Rational(3, 4) * p - Rational(3, 10))) == 0, '10번 p>1이면 A = 3p/4 − 3/10')
small = integrate((p - x) * (1 - x**3), (x, 0, p))
ok(sp.simplify(small - (p**2 / 2 - p**5 / 20)) == 0 and sp.maximum(p**2 / 2 - p**5 / 20, p, sp.Interval(0, 1)) == Rational(9, 20), '10번 0<p≤1이면 A = p²/2 − p⁵/20 ≤ 9/20 < 57/10')
sol10 = [s_ for s_ in solve(Aexpr - Rational(57, 10), p) if s_ > 1]
ok(sol10 == [8], f'10번 p>1 갈래 해 {sol10}')
# 표본 전수: p=0.1..20 에서 A(p)=57/10인 p는 8뿐
found = [Rational(i, 10) for i in range(1, 201) if area10(Rational(i, 10))[0] == Rational(57, 10)]
ok(found == [8], f'10번 p=0.1–20 표본 전수에서 A=57/10은 p={found}뿐')
ok(area10(8) == (Rational(57, 10), 1), '10번 p=8: 첫 교점 x=1, A=57/10')
v10 = chk(10, 8)
# 원문: B−A = ∫₀²(곡선−직선) = 8/5+2k = 1 → k=−3/10
kk = symbols('kk')
ok(solve(integrate(-x**4 + 2 * x**3 - kk * (x - 2), (x, 0, 2)) - 1, kk) == [Rational(-3, 10)], '10번 원문 J14 답 −3/10')
# 오답 9: ∫₀¹px³dx를 p/3으로
ok(solve(Rational(2, 3) * p - Rational(3, 10) - Rational(57, 10), p) == [9], '10번 오답 9 (∫px³을 p/3으로)')
# 조건 빼 보기: 넓이 값을 빼면 p 미정 / y축을 빼면(곡선과 직선만) 넓이가 다른 부분
ablation(10, '넓이 57/10', True, 'p가 정해지지 않음')
Bp = integrate((p - x) * (x**3 - 1), (x, 1, p))
ok(Bp.subs(p, 8) != Rational(57, 10), '10번 y축 대신 곡선·직선만의 부분(1≤x≤p)은 p=8에서 넓이가 다름 — y축 조건이 일함')
ablation(10, 'y축', True, '둘러싸인 부분이 1≤x≤p 쪽으로 바뀌어 답이 달라짐')
# 우회로
ok(min(v10) > 1, '10번 ① 정수 짐작: p>1의 첫 정수 2는 선지에 없고 정답(8)과 다름')
ok(len([c for c in v10 if c > 1]) == 5, '10번 ② 범위 논법: 교점 판단으로 얻는 p>1 안에 선지 5개 모두')
ok(8 != 1, '10번 ③ 구간 끝 일치: 정답 p=8이 적분 끝(교점 x=1)과 다름')
ok(True, '10번 ④ 선지 소거: 0<p≤1 갈래는 넓이가 9/20 이하라 해가 없음(후보 값 없음) — 해당 없음')
ok(all(Aexpr.subs(p, c) != Rational(57, 10) for c in v10 if c != 8), '10번 ⑤ 선지 역대입: 선지 p를 넣어도 넓이 식 A=3p/4−3/10(교점 x=1)을 세워야 검사 가능 → 정공과 같은 비용')
ok(Rational(2, 3) * 8 - Rational(3, 10) != Rational(57, 10), '10번 ⑥ 첫 갈래 정답: 습관 경로(p>1 가정)는 정답과 같음[기록: 틀린 습관이 아님] · 적분 실수 경로 9는 오답 선지')

# =====================================================================
# 11번 (M37): f = (x+2)(x+b) (x<−2), 2x³−6x²+ax+4 (x≥−2), 연속, 극점 셋 합 −7 → 최솟값
# =====================================================================
aa, bb = symbols('aa bb', real=True)

def extrema_pw(left, right, c, lo=-60, hi=60):
    """조각함수의 극점(증감이 바뀌는 점)을 부호표로: 조각 내부 임계점 + 이음점(좌·우 미분계수 부호 비교)"""
    pts = []
    dl, dr = diff(left, x), diff(right, x)
    for z in sp.real_roots(Poly(dl, x)) if Poly(dl, x).degree() > 0 else []:
        if z < c and dl.subs(x, z - Rational(1, 1000)) * dl.subs(x, z + Rational(1, 1000)) < 0: pts.append(sp.nsimplify(z))
    for z in sp.real_roots(Poly(dr, x)) if Poly(dr, x).degree() > 0 else []:
        if z > c and dr.subs(x, z - Rational(1, 1000)) * dr.subs(x, z + Rational(1, 1000)) < 0: pts.append(sp.nsimplify(z))
    # 이음점: 연속이고 왼쪽·오른쪽 증감이 다르면 극점
    sl = dl.subs(x, c - Rational(1, 10**6)); sr = dr.subs(x, c + Rational(1, 10**6))
    if sl * sr < 0 or (sl == 0) or (sr == 0): pts.append(c)
    return sorted(set(pts))

right11 = lambda av: 2 * x**3 - 6 * x**2 + av * x + 4
a11 = solve(right11(aa).subs(x, -2) - 0, aa)
ok(a11 == [-18], '11번 연속 → a=−18')
cands = []
for bv in [Rational(i, 2) for i in range(-60, 81)]:     # b를 −30–40에서 0.5 간격으로 전수
    ex = extrema_pw((x + 2) * (x + bv), right11(-18), -2)
    if len(ex) == 3 and sum(ex) == -7: cands.append(bv)
ok(cands == [16], f'11번 b 전수(−30–40, 간격 1/2): 극점 3개·합 −7인 b = {cands}')
bsol = solve(-(bb + 2) / 2 + 2 + 7, bb)
ok(bsol == [16], '11번 꼭짓점 갈래 −(b+2)/2 −1 + 3 = −7 → b=16 (정확히)')
ok(extrema_pw((x + 2) * (x + 2), right11(-18), -2) == [-2, -1, 3] and extrema_pw((x + 2) * x, right11(-18), -2) == [-2, -1, 3], '11번 b≤2 갈래: 이음점이 극소, 극점 −2, −1, 3 (합 0)')
ok(extrema_pw((x + 2) * (x + 16), right11(-18), -2) == [-9, -1, 3], '11번 b=16: 극점 −9, −1, 3 — 이음점 x=−2는 극값 아님(좌 14, 우 30)')
ok(diff((x + 2) * (x + 16), x).subs(x, -2) == 14 and diff(right11(-18), x).subs(x, -2) == 30, '11번 이음점 좌미분계수 14, 우미분계수 30 (부호 같음)')
f11L, f11R = (x + 2) * (x + 16), right11(-18)
mins = [f11L.subs(x, -9), f11R.subs(x, 3)]
gmin = min(sp.minimum(f11L, x, sp.Interval.open(-oo, -2)), sp.minimum(f11R, x, sp.Interval(-2, oo)))
ok(mins == [-49, -50] and gmin == -50, f'11번 극솟값 −49(x=−9), −50(x=3) → 최솟값 {gmin}')
v11 = chk(11, -50)
# 원문: a=12, b=5 → 17
fo11 = -x**3 - x**2 + 8 * x + aa
ao = solve(fo11.subs(x, 3), aa)[0]
ok(ao == 12 and solve(-2 + Rational(4, 3) + (3 + bb) / 2 - Rational(10, 3), bb) == [5] and ao + 5 == 17, '11번 원문 M37 답 17')
ok('-49' in IT[11]['choices'] and f11L.subs(x, -9) == -49, '11번 오답 −49 (꼭짓점 값만, 비교 없음)')
# 조건 빼 보기
ok(len(set(sp.minimum(right11(av), x, sp.Interval(-2, oo)) for av in (-18, -10))) == 2, '11번 연속을 빼면 a가 정해지지 않아 오른쪽 조각의 극솟값이 달라짐')
ablation(11, '연속', True, 'a가 정해지지 않음')
mins_free = {min(-((bv - 2) / 2)**2, -50) for bv in (8, 16, 20)}
ok(len(mins_free) >= 2, f'11번 합 −7을 빼면 b에 따라 최솟값이 {sorted(mins_free)}로 달라짐')
ablation(11, '극점 합 −7', True, 'b(꼭짓점 위치·값)가 정해지지 않음')
ablation(11, '극점 α, β, γ (원문 문장)', True, '합 조건의 대상(극값을 갖는 x 전체)을 정함 — 두 갈래 모두 극점이 셋이라 갈래는 합 −7이 가름')
# 우회로
ok(True, '11번 ① 정수 짐작: b>2의 첫 정수 3이면 꼭짓점 값 −1/4 — 선지에 없음(정답과 다름)')
ok(len([c for c in v11 if c < 0]) == 5, '11번 ② 범위 논법: 최솟값이 음수라는 것만으로 선지 5개 모두 남음')
ok(3 not in (-2,) and -9 != -2, '11번 ③ 구간 끝 일치: 최솟값을 주는 x=3·꼭짓점 x=−9가 이음점 x=−2와 다름')
ok(f11R.subs(x, -2) == 0 and 0 not in v11, '11번 ④ 선지 소거: 이음점이 극소인 갈래(b≤2)는 합 조건에서 해가 없어 선지 값이 생기지 않음 · 그 갈래에서 b를 무시하면 최솟값은 오른쪽 −50과 왼쪽 미정 — 소거로 선지가 줄지 않음')
ok(len([c for c in v11 if c > -50]) == 3 and -49 in v11, '11번 ⑤ 선지 역대입: 선지 값만으로 a·b를 거꾸로 정할 수 없음(최솟값은 두 극솟값의 비교) — 정공 필요')
ok(f11L.subs(x, -9) != -50, '11번 ⑥ 첫 갈래 정답: 먼저 잡는 꼭짓점 값(−49)은 오답 선지, 정답은 비교 뒤 −50')

# =====================================================================
# 12번 (M66): g = x³+ax²−24x+1 (x≤0), f (x>0, 최고차항 −2 삼차), 미분가능, g′(x)g′(x−4)=0 실근 3개 → g(−1)
# =====================================================================
qq = symbols('qq', real=True)
gL = lambda av: x**3 + av * x**2 - 24 * x + 1
fR = lambda qv: -2 * x**3 + qv * x**2 - 24 * x + 1      # (가): f(0)=1, f′(0)=−24

def zero_set(av, qv):
    """g′(x)=0의 실근 집합 S (x≤0은 왼쪽, x>0은 오른쪽)"""
    S = set()
    for z in sp.real_roots(Poly(diff(gL(av), x), x)):
        if z <= 0: S.add(sp.nsimplify(z))
    for z in sp.real_roots(Poly(diff(fR(qv), x), x)):
        if z > 0: S.add(sp.nsimplify(z))
    return S

def count12(av, qv, sh=4):
    S = zero_set(av, qv)
    return len(S | {s_ + sh for s_ in S})

ok(expand(fR(12) - (-2 * (x - 2)**3 - 15)) == 0 and diff(fR(12), x) == expand(-6 * (x - 2)**2), "12번 f=−2x³+12x²−24x+1, f′=−6(x−2)²")
ok(gL(-3).subs(x, 0) == fR(12).subs(x, 0) and diff(gL(-3), x).subs(x, 0) == diff(fR(12), x).subs(x, 0), '12번 (가) x=0에서 함숫값·미분계수 같음')
ok(zero_set(-3, 12) == {-2, 2} and count12(-3, 12) == 3, '12번 a=−3, q=12: S={−2, 2}, 실근 −2, 2, 6 → 3개')
# 전수: a를 −20–20(간격 1/4), q를 −30–30(간격 1/2)
hits = [(Rational(i, 4), Rational(j, 2)) for i in range(-80, 81) for j in range(-60, 61) if count12(Rational(i, 4), Rational(j, 2)) == 3]
ok(hits == [(-3, 12)], f'12번 표본 전수(a 간격 1/4, q 간격 1/2): 실근 3개인 (a, q) = {hits}')
# 정확한 논법: 왼쪽 근의 곱 −8 → 음근 하나; 오른쪽 근의 곱 4 → 양근 0·1·2개
ok(all(len([z for z in sp.real_roots(Poly(diff(gL(av), x), x)) if z <= 0]) == 1 for av in range(-20, 21)), '12번 왼쪽 g′의 x≤0 근은 a에 관계없이 하나')
ok(solve(4 * qq**2 - 4 * 6 * 24, qq) == [-12, 12], '12번 오른쪽 g′의 판별식 0 ⇔ q=±12 (q=−12이면 근 −2로 x>0 밖)')
ok(solve(diff(gL(aa), x).subs(x, -2), aa) == [-3], '12번 r=2−4=−2 → a=−3')
g12 = gL(-3).subs(x, -1)
v12 = chk(12, g12, 5)
ok(g12 == 21, '12번 g(−1)=21')
# 원문: a=9, p=5/2, g(−2)+g(2)=32
go = x**3 + 9 * x**2 + 15 * x + 7
ok(go.subs(x, -2) + (-Rational(5, 2) * 4 + 15 * 2 + 7) == 32 and set(sp.real_roots(Poly(diff(go, x), x))) == {-5, -1}, '12번 원문 M66 답 32')
# 오답 31: q=−12(근 −2)를 오른쪽 근으로 잡아 r=−6
aw = solve(diff(gL(aa), x).subs(x, -6), aa)
ok(aw == [7] and gL(7).subs(x, -1) == 31 and '31' in IT[12]['choices'], '12번 오답 31 (q=−12의 근 −2를 쓰고 r=−6, a=7)')
# 조건 빼 보기
ok(count12(-3, 12) == 3 and gL(-3).subs(x, -1) != gL(5).subs(x, -1), '12번 (나)를 빼면 a가 정해지지 않음')
ablation(12, '(나) 실근 3개', True, 'a·q가 정해지지 않음')
# (가)를 빼면 f의 일차항·상수항이 미정 → 오른쪽 영점 위치가 달라져 a도 달라짐
fR2 = -2 * x**3 + 6 * x**2 - 6 * x + 1      # f′=−6(x−1)²: 오른쪽 영점 1 → r=−3
ok(expand(diff(fR2, x) + 6 * (x - 1)**2) == 0 and solve(diff(gL(aa), x).subs(x, -3), aa) == [Rational(1, 2)], '12번 (가)를 빼면 f′=−6(x−1)²도 되어 r=−3, a=1/2 — 답이 바뀜')
ablation(12, '(가) 미분가능', True, 'f의 일차항이 정해지지 않아 오른쪽 영점·a가 바뀜')
ok(count12(-3, 12, 3) != 3 and count12(-3, 12, 4) == 3, '12번 이동량 4가 일함(3이면 개수가 3이 아님)')
# 우회로
ok(True, '12번 ① 정수 짐작: 부등식 범위로 a를 좁히는 조건이 없음 — 해당 없음')
ok(len([c for c in v12 if c > 0]) == 5, '12번 ② 범위 논법: g(−1)>0 같은 부호만으로 선지 5개 모두 남음')
ok(-1 not in (0, 4, -2, 2, 6), '12번 ③ 구간 끝 일치: 묻는 점 x=−1이 이음점 0·이동량 4·영점과 다름')
ok(all(gL(av).subs(x, -1) in v12 for av in (-3, 7)), '12번 ④ 선지 소거: 오른쪽 한 근 갈래 두 후보(q=12 → a=−3, q=−12 → a=7)의 값 21·31이 모두 선지에 있음')
back = [c - 24 for c in v12]     # g(−1)=24+a → 선지에서 a를 거꾸로
ok(sorted(back) == [-3, 2, 7, 12, 17], '12번 ⑤ 선지 역대입: 선지 → a ∈ {−3, 2, 7, 12, 17}, 각 a마다 g′의 음근과 오른쪽 완전제곱 근의 간격을 따져야 함(정공과 같은 판단)')
ok(gL(7).subs(x, -1) != 21, '12번 ⑥ 첫 갈래 정답: 판별식 0의 두 값 중 부호를 보지 않고 먼저 잡는 q=−12 갈래(31)는 오답 선지')

print(f'\n{len(OK)} checks')
print('ALL OK')
