# -*- coding: utf-8 -*-
# 34회 17번 (M34 변형, 설계 K17) 검증 · author='claude'
# 필드 · 본문 문자열 · (가) 전수 · g(t) 직접 세기 · 후보표 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 · 가까운 문항 대조 · 원문 재현
import os, sys, re, itertools
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, m, al, t = sp.symbols('x m alpha t', real=True)
ok = True
warn = 0
P0, X0, K = 4, R(11, 2), R(123, 16)          # 기준점, 극소점, 주어진 불연속점


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


def fam(mv, a=6, p=P0, lead=1):
    """f(x)=lead(x-p)^3(x-a)+상수, 극솟값이 mv가 되도록 상수를 정함"""
    Fx = lead * (x - p)**3 * (x - a)
    x0 = R(3 * a + p, 4)
    return sp.expand(Fx - Fx.subs(x, x0) + mv)


def nroots_eq(f, u, mv):
    """f(x)=u의 서로 다른 실근 개수(f는 극솟값 mv 하나만 갖는 사차함수)"""
    return sp.Poly(sp.expand(f - u), x).sqf_part().count_roots()


def gval(f, tv):
    """f(f(x))=tv의 서로 다른 실근 개수: 합성식을 직접 세움(16차, 겹치는 근은 한 번만)"""
    return sp.Poly(sp.expand(f.subs(x, f) - tv), x).sqf_part().count_roots()


def crit_levels(f):
    """g가 바뀔 수 있는 t: f(f(x))의 정지점에서의 값"""
    st = set(sp.Poly(sp.diff(f, x), x).real_roots())
    lv = set()
    for s in st:
        v = sp.Rational(f.subs(x, s))
        lv.add(sp.Rational(f.subs(x, v)))                      # f'(x)=0인 x에서 f(f(x))
        lv.add(v)                                              # f(x)=s (f'(f(x))=0)인 x에서 f(f(x))=f(s)
    return sorted(lv)


def disc_set(f):
    """g의 불연속점 전부와 구간별 값(유리수 계수). 정지점 값 사이에서는 g가 일정하다."""
    lv = crit_levels(f)
    pts = [lv[0] - 1] + [(a + b) / 2 for a, b in zip(lv, lv[1:])] + [lv[-1] + 1]
    mids = [gval(f, p) for p in pts]
    D, prof = [], [mids[0]]
    for i, v in enumerate(lv):
        gv = gval(f, v)
        if not (mids[i] == gv == mids[i + 1]):
            D.append(v)
            prof += [gv, mids[i + 1]]
    return D, prof


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M34' and IT['level'] == '최상' and IT['ans'] == 4, 'cand A17 · key M34 · level 최상 · 정답 ④')
check("판='M34-K17-1'" in IT['note'] and '단계 대응표' in IT['note'] and 'd_step' in IT['note'], 'note에 판 · 단계 대응표 · d_step')
check(IT['db_ref'].startswith('M34') and IT['bunseok'] is False, 'db_ref M34 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극소|극솟값|불연속|정답|갈래|치역|증가|감소|인수', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + (IT.get('after') or '')
for w in ('오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '접선', '넓이', '중근', '<div', '<br>', '모든 값'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and '?' in IT['body'] and full.count('극솟값') == 1, "질문 하나(body 안) · 묻는 값 하나 · '극솟값' 낱말 1회(원문 (나))")
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
ob = F.I['M34'][0]
check('실수 \\(\\alpha\\)와 최고차항의 계수가 \\(1\\)인 사차함수 \\(f(x)\\)가 다음 조건을 만족시킨다.' in ob
      and IT['body'].startswith('\\(4\\)가 아닌 실수 \\(\\alpha\\)와 최고차항의 계수가 \\(1\\)인 사차함수 \\(f(x)\\)가 다음 조건을 만족시킨다.'), '발문 첫 문장 = 원문 꼴(1 → 4)')
check('함수 \\(|f(x)-f(1)|\\)은 \\(x=\\alpha\\)에서만 미분가능하지 않다.' in ob
      and IT['cond'][0][1] == '함수 \\(|f(x)-f(4)|\\)는 \\(x=\\alpha\\)에서만 미분가능하지 않다.' and [kk for kk, _ in IT['cond']] == ['가', '나'], '상자 (가) = 원문에서 f(1) → f(4)만 바꿈')
check('에서 극솟값' in ob and IT['cond'][1][1] == '함수 \\(f(x)\\)는 \\(x=\\dfrac{11}{2}\\)에서 극솟값을 갖는다.', '상자 (나) = 극소 조건(극소점 11/2, 극솟값은 주지 않음)')
sent = '실수 \\(t\\)에 대하여 방정식 \\(f(f(x))=t\\)의 서로 다른 실근의 개수를 \\(g(t)\\)라 할 때, 함수 \\(g(t)\\)는 \\(t=\\beta\\)'
check(sent in ob and sent in IT['body'] and '에서만 불연속이다.' in ob and '에서만 불연속이다.' in IT['body'], "'f(f(x))=t의 서로 다른 실근의 개수 g(t) … 에서만 불연속' 문장 = 원문 꼴")
check('(단, \\(\\beta\\)는 실수이다.)' in ob and '(단, \\(\\beta\\)는 \\(\\dfrac{123}{16}\\)이 아닌 실수이다.)' in IT['body'] and r'\(\beta\)의 값은?' in IT['body'], '단서 원문 꼴 · 묻는 값 β 하나')

# ---------- (1) (가) 전수: 최고차항 1 사차식 f(x)-f(4)의 실근 겹침 꼴
# |P|가 미분가능하지 않은 점 = P에서 한 번만 곱해진 실근(두 번 이상 곱해진 근에서는 미분가능).
z = sp.symbols('z', real=True)
for kk, expect in ((1, False), (2, True), (3, True), (4, True)):
    q = (z**2 + 1)
    lim_l = sp.limit(sp.Abs(z**kk * q) / z, z, 0, '-')
    lim_r = sp.limit(sp.Abs(z**kk * q) / z, z, 0, '+')
    check((lim_l == lim_r) == expect, f'|z^{kk}·q(z)| (q(0)≠0)는 z=0에서 미분가능 {"" if expect else "아님"}(좌 {lim_l}, 우 {lim_r})')
pats = []
for k4 in range(1, 5):                           # x=4의 겹침 수
    rest = 4 - k4
    for others in ([()], [(1,), (2,), (3,)], [(1, 1), (1, 2), (2, 1)], [(1, 1, 1)]):
        for o in others:
            if sum(o) > rest or (rest - sum(o)) % 2:   # 남는 차수는 실근이 없는 이차식(짝수 차)
                continue
            simple_other = sum(1 for e in o if e == 1)
            nd = simple_other + (1 if k4 == 1 else 0)   # 미분가능하지 않은 점의 개수
            if nd == 1 and k4 >= 2:                     # 그 한 점이 4가 아님(α≠4)
                pats.append((k4, tuple(sorted(o))))
check(sorted(set(pats)) == [(3, (1,))], f"(가) · α≠4를 만족시키는 겹침 꼴은 (x-4)^3(x-α)뿐: {sorted(set(pats))}")
pats4 = []
for k4 in range(1, 5):
    rest = 4 - k4
    for o in [(), (1,), (2,), (3,), (1, 1), (1, 2), (1, 1, 1)]:
        if sum(o) > rest or (rest - sum(o)) % 2:
            continue
        nd = sum(1 for e in o if e == 1) + (1 if k4 == 1 else 0)
        if nd == 1:
            pats4.append((k4, o))
check(sorted(set(pats4)) == [(1, (3,)), (3, (1,))], f"α=4를 허용하면 (x-4)(x-q)^3 꼴(α=4)이 더 생김: {sorted(set(pats4))}")

# ---------- (2) (나): α=6, f(x)=(x-4)^3(x-6)+m+27/16
fg = (x - P0)**3 * (x - al)
dfg = sp.factor(sp.diff(fg, x))
check(sp.expand(dfg - (x - 4)**2 * (4 * x - 3 * al - 4)) == 0, "f'(x)=(x-4)^2(4x-3α-4)")
asol = sp.solve(sp.Eq((3 * al + 4) / 4, X0), al)
check(asol == [6], f'극소점 (3α+4)/4=11/2 ⇔ α={asol}')
fm = fam(m)
check(sp.expand(fm - ((x - 4)**3 * (x - 6) + m + R(27, 16))) == 0 and sp.simplify(fm.subs(x, X0) - m) == 0, 'f(x)=(x-4)^3(x-6)+m+27/16, f(11/2)=m')
check(sp.factor(sp.diff(fm, x)) == 2 * (x - 4)**2 * (2 * x - 11), "f'(x)=2(x-4)^2(2x-11): x<11/2 감소, x>11/2 증가(x=4에서는 부호가 안 바뀜)")
check(all(nroots_eq(fam(0), u, 0) == n for u, n in ((-1, 0), (0, 1), (R(1, 2), 2), (R(27, 16), 2), (5, 2))), 'f(x)=u의 실근 개수: u<m 0, u=m 1, u>m 2(u=f(4)도 2)')

# ---------- (3) g(t)를 직접 세어 불연속점 집합 확인(m 표본)
REG = {}
for mv in [-4, -1, 0, 2, 3, 4, R(9, 2), 5, R(21, 4), R(11, 2), R(23, 4), 6, 7, R(123, 16), 9]:
    f = fam(mv)
    D, prof = disc_set(f)
    fmv = sp.Rational(f.subs(x, mv))
    REG[mv] = (D, prof)
    if mv < X0:
        good = D == [mv, fmv] and prof == [0, 2, 4, 3, 2]
    elif mv == X0:
        good = D == [mv] and fmv == mv and prof == [0, 1, 2]
    else:
        good = D == [fmv] and prof == [0, 1, 2]
    check(good, f'm={mv}: 불연속점 {D}, g의 값 {prof} (f(m)={fmv})')
check(all(len(REG[mv][0]) == 2 for mv in REG if mv < X0) and all(len(REG[mv][0]) == 1 for mv in REG if mv >= X0), '불연속 두 곳 ⇔ m<11/2 (표본 전부)')
# f(m)>m (m≠11/2), f(m)=m ⇔ m=11/2
check(sp.factor(fm.subs(x, m) - m) == sp.factor((m - 4)**3 * (m - 6) + R(27, 16)) and sp.Poly(sp.expand((m - 4)**3 * (m - 6) + R(27, 16)), m).real_roots() == [X0, X0], 'f(m)-m=(m-4)^3(m-6)+27/16 ≥ 0, 등호는 m=11/2뿐')

# ---------- (4) 후보 전수
eq = sp.expand(fm.subs(x, m) - K)
check(sp.factor(eq) == (m - 6) * (m - 3) * (m**2 - 9 * m + 21) and sp.expand((m - 6) * ((m - 4)**3 + 1) - eq) == 0, 'f(m)=123/16 ⇔ (m-6){(m-4)^3+1}=0 ⇔ (m-6)(m-3)(m^2-9m+21)=0')
check(sp.discriminant(m**2 - 9 * m + 21, m) < 0 and sp.Poly(eq, m).real_roots() == [3, 6], '실근은 m=3, 6뿐')
cands = {'m=3 (f(m)=123/16)': 3, 'm=6 (f(m)=123/16)': 6, 'm=123/16 (극솟값이 123/16)': K}
sat = []
for nm, mv in cands.items():
    D, prof = disc_set(fam(mv))
    good = len(D) == 2 and K in D
    print(f'      후보 {nm}: 불연속점 {D}, g {prof} → {"조건에 맞음" if good else "탈락"}')
    if good:
        sat.append((mv, [d for d in D if d != K][0]))
check(sat == [(3, 3)], '조건(불연속이 β와 123/16 두 곳, β≠123/16)에 맞는 것은 m=3뿐 → β=3')
check(K > X0 and all(mv >= X0 for mv in (6, K)), 'm=6, m=123/16은 11/2 이상이라 불연속이 한 곳')
ft = fam(3)
check(sp.expand(ft - ((x - 4)**3 * (x - 6) + R(75, 16))) == 0, 'sol: f(x)=(x-4)^3(x-6)+75/16')
check([gval(ft, v) for v in (2, 3, 5, K, 8)] == [0, 2, 4, 3, 2], 'g(2)=0, g(3)=2, g(5)=4, g(123/16)=3, g(8)=2')
ans = sp.Integer(3)
ch = [sp.Integer(v) for v in IT['choices']]
check(ch[IT['ans'] - 1] == ans, f'정답 β={ans} = 선지 ④')
check(len(set(ch)) == 5 and len({q2 - q1 for q1, q2 in zip(ch, ch[1:])}) == 1 and ch == sorted(ch, reverse=True), '선지 5개 등차 · 내림차순(공차 1)')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(실제 경로 오답 2개 이상)')
nums = set(sp.nsimplify(n) for n in re.findall(r'\d+', re.sub(r'&[lg]t;', '', full)))
check(ans not in nums, f'정답 3 ≠ 본문 수 {sorted(nums)}')

# ---------- (5) 오답 경로 · 짐작 값 ≠ 정답
W = {}
W['첫 갈래 m=6'] = sp.Poly(eq, m).real_roots()[1]
W['원문 습관(증가 경우만): f(m)=123/16, m≥11/2'] = [r for r in sp.Poly(eq, m).real_roots() if r >= X0][0]
W['f(4)=123/16 → m=f(4)-27/16'] = K - R(27, 16)
W['(m-4)^3=-1에서 m-4=1'] = sp.Integer(5)
W['f(m)=f(4), m<11/2'] = [r for r in sp.solve((m - 4)**3 * (m - 6), m) if r < X0][0]
W['범위 β<11/2의 첫 정수'] = sp.floor(X0)
W['α'] = sp.Integer(6)
W['기준점'] = sp.Integer(P0)
W['극소점'] = X0
W['123/16을 극솟값으로(역할 뒤바꿈) β=f(123/16)'] = sp.nsimplify(fam(K).subs(x, K))
W['원문 답'] = R(-5, 16)
W['원문 β'] = R(11, 16)
W['원문 극솟값'] = sp.Integer(0)
W['가운데 선지'], W['가장 큰 선지'], W['가장 작은 선지'] = ch[2], max(ch), min(ch)
for nm, v in W.items():
    pos = ch.index(v) + 1 if v in ch else None
    check(v != ans, f'짐작 · 오답 경로 [{nm}] = {v} ≠ 정답' + (f' (선지 {pos})' if pos else ' (선지 밖)'))
check(W['첫 갈래 m=6'] == 6 == ch[0] and W['원문 습관(증가 경우만): f(m)=123/16, m≥11/2'] == 6 and W['f(4)=123/16 → m=f(4)-27/16'] == 6, '첫 갈래 · 원문 습관 · f(4) 높이 착각이 모두 ① 6')
check(W['(m-4)^3=-1에서 m-4=1'] == ch[1] and W['f(m)=f(4), m<11/2'] == ch[2], '② 5, ③ 4의 경로 값이 선지와 일치')
check(str(ch[0]) in IT['wrongs'] and str(ch[1]) in IT['wrongs'], 'wrongs = 실제 경로 오답 ① · ②')
note('⑤ 2는 뚜렷한 경로가 없다. ② · ③은 ①보다 약한 경로')

# ---------- (6) 우회로
check(ans not in nums, '① 정수 짐작: 정답이 본문 수가 아님(본문 수 4, 1, 11, 2, 123, 16)')
rng = [c for c in ch if c < X0]
check(len(rng) == 4 and max(rng) != ans, f'② 범위 논법: β<11/2로 남는 선지 {rng}, 범위의 첫 정수 5 ≠ 정답')
check(ans != X0 and ans != P0 and ans != 6, '③ 구간 끝 일치: 정답이 극소점 · 기준점 · α와 다름')
back = [c for c in ch if sp.simplify(fam(c).subs(x, c) - K) == 0]
check(back == [6, 3], f'④ · ⑤ 선지 역대입(f(β)=123/16): {back} 둘이 남음 → m<11/2 판단이 있어야 끝남')
note('선지 역대입이 선지를 6, 3 둘로 줄인다(식 f(β)=123/16을 세우려면 불연속점이 m, f(m)임을 알아야 함)')
check(W['원문 습관(증가 경우만): f(m)=123/16, m≥11/2'] in ch and W['원문 습관(증가 경우만): f(m)=123/16, m≥11/2'] != ans, '⑥ 습관 풀이 · 첫 갈래가 오답 선지 ①')
check(all(v not in ch for v in (R(-5, 16), R(11, 16))), '원문 답 기억: 원문 답 · 원문 β가 선지에 없음')
check(len({c % 2 for c in ch}) == 2 and [c for c in ch if c % 2 == ans % 2] != [ans], '짝수 논법: g의 값(0, 2, 4, 3, 2)은 β의 홀짝을 정하지 않고, 홀수 선지도 둘(5, 3)')

# ---------- (7) 조건 빼 보기
# (가) 또는 '4가 아닌'을 빼면: f(x)-f(4)=(x-4)(x-10)^3 (α=4)도 (나)와 불연속 조건을 만족
fB = lambda mv: sp.expand((x - 4) * (x - 10)**3 - ((x - 4) * (x - 10)**3).subs(x, X0) + mv)
check(sp.factor(sp.diff(fB(m), x)) == 2 * (x - 10)**2 * (2 * x - 11), "다른 꼴 (x-4)(x-10)^3+상수도 x=11/2에서만 극소")
rB = [r for r in sp.Poly(sp.expand(fB(m).subs(x, m) - K), m).real_roots() if sp.N(r) < sp.N(X0)]
check(len(rB) == 1 and abs(sp.N(rB[0]) - 3) > R(1, 10), f'그 함수에서 f(m)=123/16, m<11/2인 m≈{sp.N(rB[0], 8)} (3이 아님)')
mB = sp.Rational(int(sp.floor(sp.N(rB[0], 30) * 10**9)), 10**9)    # 극솟값을 유리수로 근사해 불연속 두 곳임을 직접 확인
DB_, profB = disc_set(fB(mB))
check(len(DB_) == 2 and profB == [0, 2, 4, 3, 2] and abs(sp.N(DB_[1]) - sp.N(K)) < 1e-6, f'이때 불연속점 ≈ {[sp.N(d, 8) for d in DB_]}, g {profB}')
print("ABLATION 17 (가): 필요(빼면 f의 꼴이 정해지지 않음. 예: (x-4)(x-10)^3+상수에서 β≈%s)" % sp.N(rB[0], 6))
print("ABLATION 17 '4가 아닌': 필요(빼면 α=4, f(x)-f(4)=(x-4)(x-10)^3에서 β≈%s도 답)" % sp.N(rB[0], 6))
# (나)를 빼면 α가 남는다: α=8
fA8 = lambda mv: fam(mv, a=8)
r8 = [r for r in sp.Poly(sp.expand(fA8(m).subs(x, m) - K), m).real_roots() if sp.N(r) < 7]
check(len(r8) >= 1 and all(abs(sp.N(r) - 3) > R(1, 10) for r in r8), f'(나) 없이 α=8이면 f(m)=123/16, m<7인 m≈{[sp.N(r, 6) for r in r8]}')
print('ABLATION 17 (나): 필요(빼면 α가 정해지지 않음. α=8이면 β≈%s)' % sp.N(r8[0], 6))
# 123/16을 다른 값으로
rK = [r for r in sp.Poly(sp.expand(fm.subs(x, m) - 8), m).real_roots() if sp.N(r) < sp.N(X0)]
check(len(rK) == 1 and rK[0] != 3, f'123/16 → 8이면 β≈{sp.N(rK[0], 6)}')
print('ABLATION 17 값 123/16: 필요(8로 바꾸면 β≈%s)' % sp.N(rK[0], 6))
# 단서 β≠123/16
D6, prof6 = disc_set(fam(6))
check(D6 == [K] and prof6 == [0, 1, 2], 'm=6이면 불연속은 t=123/16 한 곳')
print('ABLATION 17 단서(β는 123/16이 아닌): 필요(빼면 m=6, β=123/16도 문장에 맞아 답이 둘)')
# 최고차항 계수
f2 = fam(m, lead=2)
r2 = [r for r in sp.Poly(sp.expand(f2.subs(x, m) - K), m).real_roots() if sp.N(r) < sp.N(X0)]
check(len(r2) >= 1 and all(r != 3 for r in r2), f'최고차항 계수 2이면 β≈{[sp.N(r, 6) for r in r2]}')
print('ABLATION 17 최고차항의 계수 1: 필요(2이면 β≈%s)' % sp.N(r2[0], 6))
# 불연속이 두 곳이라는 문장 자체
print('ABLATION 17 불연속 조건: 필요(빼면 m이 자유)')

# ---------- (8) 가까운 문항 대조
core = sp.expand((m - 6) * ((m - 4)**3 + 1))
n199 = sp.expand((m - 1)**3 * (m + 1))                           # N제 199: f(m)=f(1)
check(sp.expand(core - n199) != 0 and set(sp.Poly(n199, m).real_roots()) != set(sp.Poly(core, m).real_roots()), 'N제 199의 식 (m-1)^3(m+1)=0과 다름(근 {1, -1} ≠ {3, 6})')
fo = (x - 1)**3 * (x + 1) + R(27, 16)                            # 원문 · N제 200–203의 함수
check(sp.expand(ft - fo) != 0 and sp.expand(ft - fo.subs(x, x - 3)) != 0, '원문 함수 · 그 평행이동과 다른 함수')
check(ans not in (9, 24, -72, 21, R(27, 16), 3 * 0 + 11) and sp.expand(ft - ((x - 2)**3 * (x + 2) + 27)) != 0 and sp.expand(ft - ((x - 1)**3 * (x + 3) + 27)) != 0, 'DB 조작_보강(α=-2, 답 9) · N제 204 · 205(α=-3, β=24)와 함수 · 답이 다름')
Do, profo = disc_set(fo)
check(Do == [R(11, 16)] and profo == [0, 1, 2], '원문 · N제는 불연속 한 곳(g: 0, 1, 2), 이 문항은 두 곳(0, 2, 4, 3, 2)')

# ---------- (9) 원문 재현
ao = sp.solve(sp.Eq(R(3, 4) * al + R(1, 4), R(-1, 2)), al)[0]
co = sp.solve(((x - 1)**3 * (x - ao)).subs(x, R(-1, 2)) + t, t)[0]
check(ao == -1 and co == R(27, 16) and Do[0] == fo.subs(x, 0) and ao + Do[0] == R(-5, 16), '원문 M34: α=-1, f(1)=27/16, β=f(0)=11/16, α+β=-5/16')
oc = F.I['M34'][1]
check(F.I['M34'][2] == '③' and oc[2] == '-\\dfrac{5}{16}', '원문 정답 ③ -5/16')

print(f'[기록 · 약점 {warn}건]')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
