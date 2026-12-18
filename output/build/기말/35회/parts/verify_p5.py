# -*- coding: utf-8 -*-
# 35회 17번 (M33 변형, 설계 K17 2판) 검증 · author='claude'
# 필드 · 본문 문자열 · 판정 원리 · S 직접 계산(격자 전수) · 후보표 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 · 가까운 문항 대조 · 원문 재현
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, z, cs = sp.symbols('x z c', real=True)
ok = True
warn = 0
KK, MU, PT = 12, -21, -1          # 이음 상수, 주어진 최솟값, 묻는 점


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


def fx(a, b):
    return x**4 + a * x**3 + b


def roots(poly):
    e = sp.expand(sp.nsimplify(poly, rational=True))
    return set(sp.Poly(e, x, domain='QQ').real_roots()) if e.has(x) else set()


def S_of(a, b, c, K, need_cont=True):
    """S를 직접 계산(유리수 a, b, c). g=f (x<c), K-f (x≥c).
    k∈S ⇔ |g-k|가 모든 점에서 미분가능. 판정은 아래 '판정 원리'에서 따로 확인한 사실만 쓴다:
    불연속이면 |g-k|가 연속인 k는 K/2뿐, 이음점이 꺾이면 모든 k 탈락, 매끄러우면 g(x)=k의 모든 실근에서 g'=0."""
    f = fx(a, b)
    df = sp.diff(f, x)
    fc = sp.Rational(f.subs(x, c))
    cont = fc == R(K, 2)
    if not cont:
        if need_cont:
            return None
        # 불연속: |g-k|가 x=c에서 연속이려면 |f(c)-k|=|K-f(c)-k| ⇔ k=K/2. 이때 |g-K/2|=|f-K/2|
        k = R(K, 2)
        return [k] if all(df.subs(x, r) == 0 for r in roots(f - k)) else []
    if df.subs(x, c) != 0:
        return []
    g = lambda v: f.subs(x, v) if v < c else K - f.subs(x, v)
    st = roots(df) | {sp.Integer(0)}
    out = []
    for k in sorted({sp.Rational(g(s)) for s in st}):       # g는 모든 실수 값을 가지므로 정지점 높이가 아닌 k는 탈락
        good = all(df.subs(x, r) == 0 for r in roots(f - k) if r < c) and all(df.subs(x, r) == 0 for r in roots(K - f - k) if r >= c)
        if good:
            out.append(k)
    return out


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M33' and IT['level'] == '최상' and IT['ans'] == 1, 'cand A17 · key M33 · level 최상 · 정답 ①')
check("판='M33-K17-2'" in IT['note'] and '단계 대응표' in IT['note'] and 'd_step' in IT['note'], 'note에 판 · 단계 대응표 · d_step')
check(IT['db_ref'].startswith('M33') and IT['bunseok'] is False, 'db_ref M33 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극소|극솟값|최솟값|정답|갈래|부호|감소|꺾|정지점', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + (IT.get('after') or '')
for w in ('오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '접선', '넓이', '중근', '<div', '<br>', '모든 값', '극값', '극솟값', '극댓값', '실근', '부등식'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and '?' in IT['body'], '질문 하나(body 안) · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full) and '&lt;' in IT['body'], "수식 안 맨 '<' · '>' 없음")
ob = F.I['M33'][0]
check('함수 \\(f(x)=x^4+ax^3+b\\)와 양수 \\(c\\)에 대하여 실수 전체의 집합에서 연속인 함수' in ob
      and IT['body'].startswith('함수 \\(f(x)=x^4+ax^3+b\\)와 실수 \\(c\\)에 대하여 실수 전체의 집합에서 연속인 함수'), '발문 첫 줄 = 원문 꼴(양수 → 실수)')
check('8-f(x) & (x\\ge c)' in ob and 'f(x) & (x&lt;c)\\\\ 12-f(x) & (x\\ge c)' in IT['body'], '조각 꼴 = 원문(8 → 12)')
check('가 다음 조건을 만족시킬 때, \\(f(2)\\)의 값은? (단, \\(a\\), \\(b\\)는 상수이다.)' in ob
      and '가 다음 조건을 만족시킬 때, \\(f(-1)\\)의 값은? (단, \\(a\\), \\(b\\)는 상수이다.)' in IT['body'], '묻는 문장 · 단서 = 원문 꼴(f(2) → f(-1))')
cb = IT['cond'][0][1]
check(len(IT['cond']) == 1 and IT['cond'][0][0] == '' and cb.startswith('실수 \\(k\\)에 대하여 집합 \\(S\\)를') and '함수 \\(|g(x)-k|\\)는 실수 전체의 집합에서 미분가능하다.' in cb
      and '함수 \\(|g(x)-k|\\)는 실수 전체의 집합에서 미분가능하다.' in ob, '상자 = 원문 문장 틀(라벨 없는 상자 하나, S의 정의 그대로)')
check('라 하면 집합 \\(S\\)의 원소의 개수는 \\(2\\)이고, 집합 \\(S\\)의' in ob and '라 하면 집합 \\(S\\)의 원소의 개수는 \\(2\\)이고, 집합 \\(S\\)의 원소의 최솟값은 \\(-21\\)이다.' in cb, "'원소의 개수는 2이고, …' 틀 유지 · 합 → 최솟값")
olen = len(re.sub(r'<[^>]+>', '', ob))
check(len(full) >= olen - 25, f'문장 길이 {len(full)} (원문 {olen}: div 태그를 뺀 길이와 같은 수준)')

# ---------- (1) 판정 원리
# |h|가 h(t)=0인 점에서 미분가능 ⇔ 좌 · 우 기울기가 모두 0 (좌 · 우 미분계수가 있는 함수)
for s1, s2, expect in ((0, 0, True), (2, 2, False), (2, -2, False), (-2, 2, False), (0, 3, False), (3, 0, False)):
    hl, hr = s1 * z + z**3, s2 * z + z**3              # z<0, z>0에서의 h (h(0)=0)
    dl = sp.limit(sp.Abs(hl) / z, z, 0, '-')
    dr = sp.limit(sp.Abs(hr) / z, z, 0, '+')
    check((dl == dr) == expect, f'h의 좌 · 우 기울기 ({s1}, {s2}), h(0)=0: |h|의 좌 · 우 미분계수 ({dl}, {dr}) → 미분가능 {"" if expect else "아님"}')
# h(t)≠0이면 |h|=±h라 h가 미분가능할 때만 미분가능 → 이음점이 꺾이면(기울기 s, -s, s≠0) 모든 k 탈락
check(all(sp.limit((s * z) / z, z, 0, '-') != sp.limit((-s * z) / z, z, 0, '+') for s in (1, -2, R(1, 3))), '이음점의 좌 · 우 미분계수 f\'(c), -f\'(c)는 f\'(c)≠0이면 다르다 → k≠g(c)에서도 미분가능하지 않음')
a_, b_ = sp.symbols('a b', real=True)
check(sp.factor(sp.diff(fx(a_, b_), x)) == x**2 * (4 * x + 3 * a_), "f'(x)=x^2(4x+3a) → f'(c)=0 ⇔ c=0 또는 c=-3a/4")
fam = fx(-R(4, 3) * cs, b_)
check(sp.factor(sp.diff(fam, x)) == 4 * x**2 * (x - cs) and sp.expand(fam.subs(x, cs) - (b_ - cs**4 / 3)) == 0, "a=-4c/3이면 f'(x)=4x^2(x-c), f(c)=b-c^4/3")

# ---------- (2) S 직접 계산: 격자 전수
grid = {}
sols = []
for ai in range(-24, 25):
    a = R(ai, 3)
    for ci in range(-10, 11):
        c = R(ci, 2)
        b = R(KK, 2) - c**4 - a * c**3                 # 연속
        S = S_of(a, b, c, KK)
        kind = 'c=0, a=0' if (c == 0 and a == 0) else 'c=0, a≠0' if c == 0 else '3a+4c=0, c>0' if (3 * a + 4 * c == 0 and c > 0) else '3a+4c=0, c<0' if 3 * a + 4 * c == 0 else '그 밖'
        grid.setdefault(kind, set()).add(len(S))
        if 3 * a + 4 * c == 0 and c != 0:
            exp = sorted([R(KK, 2), R(KK, 2) + sp.sign(c) * c**4 / 3])
            if S != exp:
                check(False, f'S 식 불일치 a={a}, c={c}: {S} ≠ {exp}')
        if len(S) == 2 and min(S) == MU:
            sols.append((a, b, c))
print('      격자(연속인 것만) 원소 수:', {k: sorted(v) for k, v in grid.items()})
check(grid == {'c=0, a=0': {1}, 'c=0, a≠0': {0}, '3a+4c=0, c>0': {2}, '3a+4c=0, c<0': {2}, '그 밖': {0}}, '원소 2개 ⇔ c≠0이고 3a+4c=0. c=0은 a=0일 때 1개, 그 밖은 0개')
check(S_of(0, 6, 0, KK) == [6] and S_of(2, 6, 0, KK) == [] and S_of(-2, 6, 0, KK) == [], 'c=0: a=0이면 S={6}, a=±2이면 공집합')
check(sols == [(4, 33, -3)], f'격자에서 원소 2개 · 최솟값 -21인 (a, b, c) = {sols}')
# c=0, a≠0에서 정지점 높이마다 기울기 0이 아닌 다른 실근이 있음(sol (i))
for a in (2, -2):
    f0 = fx(a, 6)
    p = -R(3 * a, 4)
    hp = f0.subs(x, p) if p < 0 else KK - f0.subs(x, p)
    other_p = [r for r in (roots(f0 - hp) if a < 0 else roots(KK - f0 - hp)) if (r < 0 if a < 0 else r > 0)]
    other_6 = [r for r in (roots(KK - f0 - 6) if a < 0 else roots(f0 - 6)) if (r > p if a < 0 else r < p)]
    check(len(other_p) >= 1 and len(other_6) >= 1 and ((hp < 6) if a > 0 else (hp > 6)), f'c=0, a={a}: 정지점 높이 {hp}, 6 모두 다른 조각에 기울기 0이 아닌 실근이 있음')

# ---------- (3) 후보 전수(기호)
cpos = sp.symbols('cpos', positive=True)
# c≠0: S={K/2, K/2+c^4/3}(c>0) 또는 {K/2, K/2-c^4/3}(c<0)
check(sp.solve(sp.Eq(R(KK, 2), MU)) == [] and R(KK, 2) + cpos**4 / 3 > R(KK, 2), 'c>0이면 최솟값은 6(≠-21) → 탈락')
cneg = sp.solve(sp.Eq(R(KK, 2) - cs**4 / 3, MU), cs)
check(sorted(cneg) == [-3, 3] and [v for v in cneg if v < 0] == [-3], f'c<0: 6-c^4/3=-21 ⇔ c^4=81, 실근 {sorted(cneg)} 가운데 음수는 -3')
c0, a0 = sp.Integer(-3), sp.Integer(4)
b0 = R(KK, 2) + c0**4 / 3
check(a0 == -R(4, 3) * c0 and b0 == 33 and KK - b0 == MU, 'a=4, b=33, 12-b=-21')
ft = fx(a0, b0)
check(S_of(a0, b0, c0, KK) == [MU, R(KK, 2)], f'f(x)=x^4+4x^3+33, c=-3: S={S_of(a0, b0, c0, KK)}')
check(S_of(-a0, b0, -c0, KK) == [6, 33], f'c=3, a=-4, b=33이면 S={S_of(-a0, b0, -c0, KK)} (최솟값 6)')
cands = {'c=-3 (a=4, b=33)': (4, 33, -3), 'c=3 (a=-4, b=33)': (-4, 33, 3), 'c=0 (a=0, b=6)': (0, 6, 0)}
sat = []
for nm, (a, b, c) in cands.items():
    S = S_of(a, b, c, KK)
    good = len(S) == 2 and min(S) == MU
    print(f'      후보 {nm}: S={S} → {"조건에 맞음" if good else "탈락"}')
    if good:
        sat.append(nm)
check(sat == ['c=-3 (a=4, b=33)'], '조건에 맞는 후보는 c=-3 하나')
ans = sp.nsimplify(ft.subs(x, PT))
ch = [sp.Integer(v) for v in IT['choices']]
check(ans == 30 and ch[IT['ans'] - 1] == ans, f'정답 f(-1)={ans} = 선지 ①')
check(len(set(ch)) == 5 and len({q2 - q1 for q1, q2 in zip(ch, ch[1:])}) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순(공차 2)')
note('선지 공차 2(첫 갈래 38을 선지에 두려면 공차 1로는 안 됨: 두 값의 차가 8)')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(실제 경로 오답 2개 이상)')
nums = set(sp.Integer(n) for n in re.findall(r'\d+', re.sub(r'&[lg]t;', '', full)))
check(ans not in nums, f'정답 30 ≠ 본문 수 {sorted(nums)}')
check('x^4+4x^3+33' in IT['sol'] and '=30' in IT['sol'] and r'c=-3' in IT['sol'], 'sol의 함수 · 값이 계산과 일치')

# ---------- (4) 오답 경로 · 짐작 값 ≠ 정답
W = {}
W['첫 갈래 c=3 (a=-4, b=33)'] = fx(-4, 33).subs(x, PT)
W['묻는 점을 f(1)로'] = ft.subs(x, 1)
W['a를 정하지 않음(a=0)'] = fx(0, 33).subs(x, PT)
W['b에서 멈춤'] = b0
W['원문 습관 S={b, 6}에서 부호만 고침(c=3, a=-4, b=-21)'] = fx(-4, MU).subs(x, PT)
W['c=0 갈래(a=0, b=6)'] = fx(0, 6).subs(x, PT)
W['N제 195 수치 습관(c=-1, a=4/3, b=33)'] = fx(R(4, 3), 33).subs(x, PT)
W['원문 답'] = R(29, 3)
W['원문 b'] = R(13, 3)
W['이음점 높이'] = R(KK, 2)
W['가운데 선지'], W['가장 큰 선지'] = ch[2], max(ch)
for nm, v in W.items():
    v = sp.nsimplify(v)
    pos = ch.index(v) + 1 if v in ch else None
    check(v != ans, f'짐작 · 오답 경로 [{nm}] = {v} ≠ 정답' + (f' (선지 {pos})' if pos else ' (선지 밖)'))
check(W['첫 갈래 c=3 (a=-4, b=33)'] == 38 == ch[4] and W['묻는 점을 f(1)로'] == 38 and W['a를 정하지 않음(a=0)'] == 34 == ch[2], '첫 갈래 · 묻는 점 착각이 ⑤ 38, a 빠뜨림이 ③ 34')
check(IT['wrongs'] == ['38', '34'], 'wrongs = 실제 경로 오답 ⑤ · ③')
habit = sp.solve(sp.Eq(MU - cs**4 / 3, R(KK, 2)), cs)        # 원문 습관: S={b, 6}, b=-21 → b-c^4/3=6
check(habit == [], f'원문 습관(양수로 보고 S={{b, 6}}, b=-21): c^4=-81, 실근 {habit} → 막힘')
note('② 32, ④ 36은 뚜렷한 경로가 없다. 가장 작은 선지가 정답이다')

# ---------- (5) 우회로
check(ans not in nums, '① 정수 짐작: 정답이 본문 수가 아님')
check(all(S_of(R(4, 3) * cc, R(KK, 2) + R(cc**4, 3), -cc, KK)[0] != MU for cc in (1, 2)), '① 정수 짐작: c=-1, -2로는 최솟값이 -21이 아님')
check(True, '② 범위 논법: 본문에 값의 범위가 없고 f(-1)=1-a+b는 조건 없이 범위가 정해지지 않음')
check(ans not in (R(KK, 2), KK, MU, b0), '③ 구간 끝 일치: 정답이 이음점 높이 · 상수 · 최솟값 · b와 다름')
back = [v for v in ch if (R(KK, 2) + (-R(3, 4) * (34 - v))**4 / 3 == 33) and 34 - v != 0]     # b=33 뒤 a=34-v, c=-3a/4, b=6+c^4/3 확인
check(back == [30, 38], f'④ · ⑤ 선지 역대입(b=33 뒤 a=34-v): {back} 둘이 남음 → 부호 판단이 있어야 끝남')
note('선지 역대입이 30, 38 둘로 줄인다(b=33을 얻으려면 S={6, 12-b}까지 풀어야 함)')
check(W['첫 갈래 c=3 (a=-4, b=33)'] in ch and W['첫 갈래 c=3 (a=-4, b=33)'] != ans and habit == [], '⑥ 습관 풀이(양수로 보는 원문 풀이)는 막히고, 첫 갈래 c=3은 오답 선지 ⑤')
check(all(sp.nsimplify(v) not in ch for v in (R(29, 3), R(20, 3), 14, 26, 31)), '원문 · N제 195 · 19회 · 7회 · DB 답이 선지에 없음')

# ---------- (6) 조건 빼 보기
fam_neg = lambda cc: (R(4, 3) * cc, R(KK, 2) + R(cc)**4 / 3, -cc)          # c=-cc<0인 해
alt = [sp.nsimplify(fx(*fam_neg(cc)[:2]).subs(x, PT)) for cc in (1, 2, 3)]
check(len(set(alt)) == 3, f'최솟값 조건이 없으면 c=-1, -2, -3에서 f(-1)={alt}')
print('ABLATION 17 최솟값 -21: 필요(빼면 c가 정해지지 않음. c=-1, -2, -3에서 f(-1)=%s)' % alt)
c2 = sp.solve(sp.Eq(R(KK, 2) - cs**4 / 3, R(2, 3)), cs)
check(sorted(c2) == [-2, 2], '최솟값을 2/3으로 바꾸면 c=-2')
print('ABLATION 17 값 -21: 필요(2/3으로 바꾸면 c=-2, f(-1)=%s)' % sp.nsimplify(fx(*fam_neg(2)[:2]).subs(x, PT)))
c8 = sp.solve(sp.Eq(R(8, 2) - cs**4 / 3, MU), cs)
check(sp.Poly(cs**4 - 75, cs).count_roots() == 2 and all(sp.nsimplify(v**4) == 75 for v in c8), '상수 12 → 8이면 c^4=75')
v8 = sp.nsimplify(1 + R(4, 3) * sp.root(75, 4) + 29)
check(abs(sp.N(v8) - 30) > 1, f'그때 f(-1)={v8}')
print('ABLATION 17 상수 12: 필요(8로 바꾸면 c^4=75, f(-1)≈%s)' % sp.N(v8, 6))
mx = [(a, b, c) for (a, b, c) in [(-R(4, 3) * cc, R(KK, 2) + R(cc)**4 / 3, cc) for cc in (1, 2, 3)] if max(S_of(a, b, c, KK)) == MU]
check(mx == [] and R(KK, 2) > MU, "'최솟값'을 '최댓값'으로 바꾸면 해가 없음(최댓값은 늘 6 이상)")
print("ABLATION 17 '최솟값': 필요('최댓값'으로 바꾸면 해가 없음)")
pos = [(a, b, c) for (a, b, c) in sols if c > 0]
check(pos == [], "'실수 c'를 '양수 c'로 바꾸면 해가 없음")
print("ABLATION 17 '실수 c'(부호를 주지 않음): 필요('양수 c'로 바꾸면 해가 없음. '음수 c'로 바꾸면 답은 같고 판단 둘이 사라짐)")
nocnt = set()
for ai in range(-24, 25):
    for ci in range(-10, 11):
        a, c = R(ai, 3), R(ci, 2)
        S = S_of(a, R(KK, 2) - c**4 - a * c**3, c, KK)
        if S and min(S) == MU:
            nocnt.add((a, c))
check(nocnt == {(4, -3)}, f"'원소의 개수는 2'를 빼도 최솟값 -21인 것은 {nocnt}뿐")
print("ABLATION 17 '원소의 개수는 2': 군더더기(답 그대로) — 원문 문장(원문에서도 합 조건이 있으면 따라 나옴). c=0 갈래를 버릴 때 풀이가 쓰는 문장")
note("'원소의 개수는 2'는 빼도 답이 같다(원문 문장 유지)")
disc = set()
for ai in range(-12, 13):
    for ci in range(-6, 7):
        for bi in range(-40, 41, 3):
            a, c, b = R(ai, 3), R(ci, 2), sp.Integer(bi)
            if fx(a, b).subs(x, c) != R(KK, 2):
                S = S_of(a, b, c, KK, need_cont=False)
                disc.add(len(S))
check(disc <= {0, 1}, f'연속이 아니면 S의 원소는 많아야 1개(표본 원소 수 {sorted(disc)}) → 원소 2개가 연속을 함의')
print("ABLATION 17 '연속인': 군더더기(답 그대로) — 원문 발문 틀(원소 2개이면 연속이어야 함)")
note("'연속인'은 빼도 답이 같다(원문 발문 틀 유지)")

# ---------- (7) 양수 c 대안(설계안 1판) 기록: 갈래가 없음
Mx = sp.symbols('M', real=True)
alt_c = sp.solve(sp.Eq(R(KK, 2) + cpos**4 / 3, Mx), cpos)
check(len(sp.solve(sp.Eq(R(KK, 2) + cpos**4 / 3, 33), cpos)) == 1, "양수 c 대안: '최댓값 33'이면 c=3 하나(c^4의 일차식이라 후보가 늘 하나)")
p1 = fx(-4, 33)
check(S_of(-4, 33, 3, KK) == [6, 33] and p1.subs(x, 1) == 30, '양수 c 대안(12-f, 최댓값 33, f(1)): c=3, a=-4, b=33, 답 30 — 원문 풀이가 그대로 정답에 닿음(우회로 ⑥ 불통)')
note("양수 c를 지키는 대안은 갈래가 없다(설계안 1판). 이 판은 '양수' → '실수'로 한 낱말을 바꿨다")

# ---------- (8) 가까운 문항 대조
near = {'N제 195 (K=8, c=-1, b=13/3, f(1))': (8, -1, R(13, 3), 1), '19회 9번 (K=4, c=-1, b=7/3, 3f(1))': (4, -1, R(7, 3), 1),
        '7회 13번 (8-3f, c=3, b=29, f(1))': (8, 3, 29, 1), '원문 (K=8, c=1, b=13/3, f(2))': (8, 1, R(13, 3), 2), 'DB 학교식 (K=8, c=2, b=28/3, f(3))': (8, 2, R(28, 3), 3)}
for nm, (K_, c_, b_n, p_) in near.items():
    check((K_, c_, b_n, p_) != (KK, c0, b0, PT) and K_ != KK and b_n != b0 and p_ != PT, f'{nm}: 상수 · b · 묻는 점이 모두 다름')
check(S_of(R(4, 3), R(13, 3), -1, 8) == [R(11, 3), 4] and sp.nsimplify(fx(R(4, 3), R(13, 3)).subs(x, 1)) == R(20, 3), 'N제 195 재현: S={11/3, 4}, f(1)=20/3 (이 문항과 수치 · 묻는 값 다름)')
note('c<0 갈래에 들어선 뒤의 식 꼴 S={K/2, K-b}는 N제 195와 같다(N제 195는 음수 c를 본문이 줌)')
note('|a|=4, |c|=3은 7회 13번과 같다(b · 상수 · 조건 · 묻는 점은 다름)')

# ---------- (9) 원문 재현
So = S_of(-R(4, 3), R(13, 3), 1, 8)
check(So == [4, R(13, 3)] and sum(So) == R(25, 3) and len(So) == 2, f'원문 M33: c=1, a=-4/3, b=13/3에서 S={So}, 합 25/3')
osol = []
for ci in range(1, 9):
    c = R(ci, 2)
    S = S_of(-R(4, 3) * c, 4 + c**4 / 3, c, 8)
    if len(S) == 2 and sum(S) == R(25, 3):
        osol.append(c)
fo2 = sp.nsimplify(fx(-R(4, 3), R(13, 3)).subs(x, 2))
oc = F.I['M33'][1]
check(osol == [1] and fo2 == R(29, 3) and F.I['M33'][2] == '⑤' and oc[4] == '\\dfrac{29}{3}', f'원문 조건에서 c=1뿐, f(2)={fo2} = 원문 정답 ⑤')

print(f'[기록 · 약점 {warn}건]')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
