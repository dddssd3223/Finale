# -*- coding: utf-8 -*-
# 36회 17번 (D44 변형, 설계 K17 3판) 검증 · author='claude'
# 필드 · 본문 문자열 · 극점 판정(부호 + 함숫값 직접 비교) · 구성표 · 후보 전수 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 우회로 · 조건 빼 보기 · 가까운 문항 대조 · 원문 재현
# 출력에는 정답 값 · 선지 값을 찍지 않는다(OK / FAIL만).
import os, sys, re
from fractions import Fraction as Fr
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
ok = True
warn = 0
x, ms = sp.symbols('x m', real=True)

# 이 문항의 수치(본문 문자열과 같은지 아래에서 확인)
P1, P2 = (-2, 6, 0), (-3, 10, -3)        # (가): 0<x<1, 1<=x<=3의 이차식 계수
CC, KK, VV, PT = Fr(9, 2), 3, Fr(17, 12), Fr(13, 2)   # 첨자 조건의 수 · 첨자 · 간격의 최솟값 · 묻는 점
O1, O2 = (-1, 1, 0), (-1, 4, -3)          # 원문 (가)


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


def red(t):
    """양의 실수 t를 한 주기 (0, 3]으로 옮긴다."""
    t = Fr(t)
    r = t - 3 * (t // 3)
    return Fr(3) if r == 0 else r


def fval(pc, t):
    a, b, c = pc[0] if red(t) < 1 else pc[1]
    u = red(t)
    return a * u * u + b * u + c


def dval(pc, t):
    """이음점이 아닌 t에서 f'(t)."""
    u = red(t)
    assert u not in (1, 3)
    a, b, _ = pc[0] if u < 1 else pc[1]
    return 2 * a * u + b


def ext(pc, m):
    """한 주기 (0, 3]에서 g=f-mx의 극점 [(위치, '대'/'소')]. g'의 부호가 바뀌는 점(조각 안 정지점 + 이음점)."""
    m = Fr(m)
    cand = {Fr(1), Fr(3)}
    for (a, b, _), lo, hi in ((pc[0], 0, 1), (pc[1], 1, 3)):
        z = Fr(m - b, 2 * a)
        if lo < z < hi:
            cand.add(z)
    cand = sorted(cand)
    out = []
    for i, p in enumerate(cand):
        left = cand[i - 1] if i else cand[-1] - 3
        right = cand[i + 1] if i + 1 < len(cand) else cand[0] + 3
        sl = dval(pc, (left + p) / 2 + 3) - m           # +3: 왼쪽 가운데 점이 0 이하가 되지 않게
        sr = dval(pc, (p + right) / 2) - m
        assert sl != 0 and sr != 0
        if sl > 0 > sr:
            out.append((p, '대'))
        elif sl < 0 < sr:
            out.append((p, '소'))
    return out


def alphas(pc, m, n=12):
    e = [p for p, _ in ext(pc, m)]
    out, j = [], 0
    while e and len(out) < n:
        out += [p + 3 * j for p in e]
        j += 1
    return out[:n]


def cnt(pc, m, c):
    return sum(1 for a in alphas(pc, m, 40) if a < c)


def mingap(pc, m):
    al = alphas(pc, m)
    return min(b - a for a, b in zip(al, al[1:])) if len(al) > 1 else None


def sat(pc, m, c=CC, k=KK, v=VV):
    return len(alphas(pc, m)) > 1 and cnt(pc, m, c) == k and mingap(pc, m) == v


def thresholds(pc):
    (a1, b1, _), (a2, b2, _) = pc
    return sorted({Fr(s) for s in (b1, 2 * a1 + b1, 2 * a2 + b2, 6 * a2 + b2) if s > 0})


def regimes(pc):
    R, prev = [], Fr(0)
    for t in thresholds(pc):
        R += [('open', prev, t), ('pt', t, t)]
        prev = t
    return R


def candidates(pc, quantity, v):
    """구성(구간)마다 quantity(극점 목록)가 m의 일차식임을 확인하고 quantity=v인 m을 모두 모은다(구간 끝 값 포함)."""
    out = set()
    for kind, lo, hi in regimes(pc):
        if kind == 'pt':
            out.add(lo)
            continue
        s = [lo + (hi - lo) * Fr(i, 7) for i in (1, 2, 3, 5)]
        al = [alphas(pc, t) for t in s]
        if not al[0]:
            continue
        for q in quantity:
            vals = [q(a) for a in al]
            slope = (vals[1] - vals[0]) / (s[1] - s[0])
            assert all(vals[i] == vals[0] + slope * (s[i] - s[0]) for i in (2, 3)), '일차식이 아님'
            if slope != 0:
                mm = s[0] + (v - vals[0]) / slope
                if lo < mm < hi:
                    out.add(mm)
            else:
                assert vals[0] != v, '구간 전체가 해'
    return sorted(out)


GAPS = [lambda a, i=i: a[i + 1] - a[i] for i in range(8)]
GRID = [Fr(i, 240) for i in range(1, 240 * 9 + 1)]


def fr(r):
    r = sp.nsimplify(r)
    return Fr(int(r.p), int(r.q))


def tofr(s):
    s = re.sub(r'\s', '', str(s))
    mm = re.fullmatch(r'(-?)\\d?frac\{?(\d+)\}?\{?(\d+)\}?', s)
    if mm:
        return Fr(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fr(int(s))


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond', 'after'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'D44' and IT['level'] == '최상' and IT['ans'] == 1, 'cand A17 · key D44 · level 최상 · 정답 번호 = 분담표')
check("판='D44-K17-3'" in IT['note'] and '단계 대응표' in IT['note'] and 'd_step' in IT['note'], 'note에 판 · 단계 대응표 · d_step')
check(IT['db_ref'].startswith('D44') and IT['bunseok'] is False, 'db_ref D44 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극대|극소|최솟값|정답|갈래|부호|구성|간격|꺾|정지점', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + IT['after']
for w in ('오직', '의 합', '보기', '이러한', '이와 같은', '순서쌍', '접선', '넓이', '중근', '<div', '<br>', '모든 값', '실근', '부등식', '거리', '교점', '만나'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and '?' in IT['after'], '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full) and '&lt;' in full, "수식 안 맨 '<' · '>' 없음")
ob = F.I['D44'][0]
s1 = '양의 실수 전체의 집합에서 정의된 함수 \\(f(x)\\)가 다음 조건을 만족시킨다.'
s2 = '모든 양의 실수 \\(x\\)에 대하여 \\(f(x+3)=f(x)\\)이다.'
s3 = ('양의 실수 \\(m\\)에 대하여 함수 \\(g(x)=f(x)-mx\\)라 할 때, 함수 \\(g(x)\\)가 \\(x=\\alpha\\)에서 극대 또는 극소인 모든 실수 \\(\\alpha\\)를 작은 수부터 차례대로 나열한 것을 '
      '\\(\\alpha_1\\), \\(\\alpha_2\\), \\(\\alpha_3\\), \\(\\cdots\\), \\(\\alpha_n\\), \\(\\cdots\\)이라 하자.')
check(s1 in ob and IT['body'] == s1, '발문 첫 문장 = 원문')
check(s2 in ob and IT['cond'][1] == ('나', s2), '(나) = 원문')
check(s3 in ob and IT['after'].startswith(s3), "'양의 실수 m … 이라 하자.' = 원문")
check('& (0<x<1)\\\\' in ob and '& (1\\le x\\le3)\\end{cases}' in ob and IT['cond'][0][0] == '가'
      and IT['cond'][0][1] == '\\(f(x)=\\begin{cases}-2x^2+6x & (0&lt;x&lt;1)\\\\ -3x^2+10x-3 & (1\\le x\\le3)\\end{cases}\\)', '(가) = 원문 꼴(두 조각 이차식, 구간 그대로, 계수만 바꿈)')
check(re.search(r'\\\(\\alpha_7<6\\le\\alpha_8\\\)이고 .*일 때, \\\(g\'\\left\(\\dfrac\{11\}3\\right\)\\\)의 값은\?$', ob) is not None
      and IT['after'].endswith("\\(\\alpha_3&lt;\\dfrac92\\le\\alpha_4\\)이고 자연수 \\(n\\)에 대하여 \\(\\alpha_{n+1}-\\alpha_n\\)의 최솟값이 \\(\\dfrac{17}{12}\\)일 때, \\(g'\\left(\\dfrac{13}2\\right)\\)의 값은?"),
      "'α_k<(수)≤α_{k+1}이고 …일 때, g'( )의 값은?' = 원문 꼴(합 → 최솟값 한 값)")
check((CC, KK, VV, PT) == (Fr(9, 2), 3, Fr(17, 12), Fr(13, 2)) and (P1, P2) == ((-2, 6, 0), (-3, 10, -3)), '검증에 쓰는 수치 = 본문 수치')
olen = len(re.sub(r'<[^>]+>', '', ob))
check(len(full) >= olen - 40, f'문장 길이 {len(full)} (원문 {olen}: 태그를 뺀 길이와 같은 수준)')

# ---------- (1) f의 연속 · 도함수
PC = (P1, P2)
q1 = P1[0] * x**2 + P1[1] * x + P1[2]
q2 = P2[0] * x**2 + P2[1] * x + P2[2]
check(q1.subs(x, 1) == q2.subs(x, 1) and q2.subs(x, 3) == q1.subs(x, 0) == 0, 'f는 x=1에서 이어지고 f(3) = (x→0+의 극한) → 양의 실수 전체에서 연속')
check(sp.diff(q1, x) == -4 * x + 6 and sp.diff(q2, x) == -6 * x + 10, "f'(x) = -4x+6 (0<x<1), -6x+10 (1<x<3)")
S = [sp.diff(q1, x).subs(x, 0), sp.diff(q1, x).subs(x, 1), sp.diff(q2, x).subs(x, 1), sp.diff(q2, x).subs(x, 3)]
check(S == [6, 2, 4, -8], "f'의 조각 끝 값 6, 2 | 4, -8")
check(thresholds(PC) == [2, 4, 6], '구성이 바뀌는 m의 값은 2, 4, 6')

# ---------- (2) 극점 판정: 부호 판정이 함숫값 직접 비교와 같은지
eps = Fr(1, 10**6)
bad = 0
for m in [Fr(i, 16) for i in range(1, 16 * 7 + 1)]:
    e = dict(ext(PC, m))
    pts = {Fr(1), Fr(3)} | {Fr(m - b, 2 * a) for (a, b, _), lo, hi in ((P1, 0, 1), (P2, 1, 3)) if lo < Fr(m - b, 2 * a) < hi}
    for p in pts:
        g = lambda t: fval(PC, t) - m * t
        gl, g0, gr = g(p + 3 - eps), g(p + 3), g(p + 3 + eps)
        kind = '대' if (gl < g0 > gr) else '소' if (gl > g0 < gr) else None
        if e.get(p) != kind:
            bad += 1
check(bad == 0, '부호로 고른 극점 = 함숫값을 직접 견준 극대 · 극소(m=1/16, …, 7 전부, 후보 점 전부)')

# ---------- (3) 구성표
okL = all(ext(PC, m) == [((10 - m) / 6, '대'), (Fr(3), '소')] for m in GRID if 0 < m <= 2)
okM = all(ext(PC, m) == [((6 - m) / 4, '대'), (Fr(1), '소'), ((10 - m) / 6, '대'), (Fr(3), '소')] for m in GRID if 2 < m < 4)
okH = all(ext(PC, m) == [((6 - m) / 4, '대'), (Fr(3), '소')] for m in GRID if 4 <= m < 6)
okN = all(ext(PC, m) == [] for m in GRID if m >= 6)
check(okL, '0<m≤2: 한 주기의 극점은 (10-m)/6(극대), 3(극소)')
check(okM, '2<m<4: 한 주기의 극점은 (6-m)/4, 1, (10-m)/6, 3')
check(okH, '4≤m<6: 한 주기의 극점은 (6-m)/4(극대), 3(극소)')
check(okN and max(S) == 6, "m≥6: 극점 없음(f'<6이라 g'<0)")
neg = [m for m in [Fr(-i, 16) for i in range(0, 16 * 12)] if cnt(PC, m, CC) == KK]
check(neg == [], 'm≤0에서는 첨자 조건이 성립하지 않음')

# ---------- (4) 후보 전수
cv = candidates(PC, GAPS, VV)
sol_c = [m for m in cv if sat(PC, m)]
sol_g = [m for m in GRID if sat(PC, m)]
val_only = [m for m in cv if mingap(PC, m) == VV]
check(len(sol_c) == 1 and sol_c == sol_g, f'두 조건을 모두 만족시키는 m은 하나(구성별 일차식의 해 {len(cv)}개 전부 대입 = 격자 1/240 전수)')
check(len(val_only) == 2 and all(0 < m <= 2 for m in val_only) and [m for m in GRID if mingap(PC, m) == VV] == val_only, '간격 조건만으로는 m이 둘(둘 다 0<m≤2 구성)')
idx = [m for m in GRID if cnt(PC, m, CC) == KK]
check(idx == [m for m in GRID if (1 < m <= 2) or (4 <= m < 6)], '첨자 조건만으로는 1<m≤2 또는 4≤m<6')
check(all(cnt(PC, m, CC) == 7 for m in GRID if 2 < m < 4) and all(mingap(PC, m) <= Fr(3, 4) for m in GRID if 2 < m < 4), '넷 구성: 첨자 조건의 수보다 작은 극점이 일곱, 간격의 최솟값은 3/4 이하 → 두 조건 모두에서 탈락')
check(all(mingap(PC, m) == (6 - m) / 4 <= Fr(1, 2) for m in GRID if 4 <= m < 6), '4≤m<6 구성: 간격의 최솟값 (6-m)/4 ≤ 1/2 → 간격 조건에서 탈락')
check(all(mingap(PC, m) == ((8 + m) / 6 if m <= 1 else (10 - m) / 6) for m in GRID if 0 < m <= 2), '0<m≤2 구성: 최솟값은 m≤1이면 주기 안 간격 (8+m)/6, m≥1이면 주기 경계를 넘는 간격 (10-m)/6')
m0 = sol_c[0]
other = [m for m in val_only if m != m0][0]
check(m0 > 1 > other and cnt(PC, other, CC) == KK - 1, '간격 조건의 다른 후보는 첨자 조건에서 탈락(작은 극점이 하나 모자람)')
al0 = alphas(PC, m0)
check(al0[2] < CC <= al0[3] and CC not in al0, '답에서 α3 < (수) ≤ α4, 등호가 성립하지 않음')
ans = dval(PC, PT) - m0
ch = [tofr(c) for c in IT['choices']]
check(ch[IT['ans'] - 1] == ans, '계산한 값 = 정해 준 정답 번호의 선지')
d = {b - a for a, b in zip(ch, ch[1:])}
check(len(set(ch)) == 5 and len(d) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순')
note('선지 공차 1/4(공차 1/2이면 첨자 조건의 범위에 선지가 하나만 남음)')
check(all(w in IT['choices'] and tofr(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(실제 경로 오답 2개 이상)')
nums = {Fr(int(a), int(b)) for a, b in re.findall(r'\\dfrac\{?(\d+)\}?\{?(\d+)\}?', full)} | {Fr(int(n)) for n in re.findall(r'(?<![\d{])\d+(?![\d}])', re.sub(r'\\dfrac\{?\d+\}?\{?\d+\}?|&[lg]t;', '', full))}
check(ans not in nums and -ans not in nums, '정답 ≠ 본문 수')
mstr = f'm=\\frac{m0.numerator}{m0.denominator}'
astr = f'\\frac{ans.numerator}{ans.denominator}'
check(mstr in IT['sol'] and IT['sol'].rstrip().endswith(astr + '\\]') and '\\frac{10-m}{6}=\\frac{17}{12}' in IT['sol'], 'sol의 식 · 값이 계산과 일치')
check(all(f'\\dfrac{{{a.numerator}}}{{{a.denominator}}}' in IT['sol'] for a in al0[:3] if a.denominator != 1), 'sol의 극점 나열이 계산과 일치')

# ---------- (5) 오답 경로 · 짐작 값 ≠ 정답
gp = lambda m: dval(PC, PT) - (m if isinstance(m, Fr) else fr(m))
W = {}
W['주기 안 간격만 봄: (8+m)/6 = 최솟값'] = gp(sp.solve(sp.Eq((8 + ms) / 6, sp.Rational(VV.numerator, VV.denominator)), ms)[0])
W['네 점을 모두 극점으로 두고 α4-α3 = 최솟값'] = gp(sp.solve(sp.Eq(3 - (10 - ms) / 6, sp.Rational(VV.numerator, VV.denominator)), ms)[0])
W['원문의 m=1/2 그대로'] = gp(Fr(1, 2))
W['등호 짐작 α3 = 첨자 조건의 수'] = gp(sp.solve(sp.Eq(3 + (10 - ms) / 6, sp.Rational(CC.numerator, CC.denominator)), ms)[0])
W['두 간격이 같아지는 m'] = gp(sp.solve(sp.Eq((8 + ms) / 6, (10 - ms) / 6), ms)[0])
W['정수 짐작 m=2'] = gp(2)
W['4≤m<6 구성의 식 (6-m)/4 = 최솟값'] = gp(sp.solve(sp.Eq((6 - ms) / 4, sp.Rational(VV.numerator, VV.denominator)), ms)[0])
W['넷 구성의 첫 간격 (m-2)/4 = 최솟값'] = gp(sp.solve(sp.Eq((ms - 2) / 4, sp.Rational(VV.numerator, VV.denominator)), ms)[0])
W['-m을 빠뜨림'] = dval(PC, PT)
W['부호 실수 f\'+m'] = dval(PC, PT) + m0
W['주기로 옮기지 않고 -4x+6에 대입'] = -4 * PT + 6 - m0
W['둘째 조각의 식에 대입'] = -6 * red(PT) + 10 - m0
W['원문 답'] = Fr(-5, 6)
W['가운데 선지'], W['가장 큰 선지'] = ch[2], max(ch)
W = {k_: (v_ if isinstance(v_, Fr) else fr(v_)) for k_, v_ in W.items()}
for nm, v in W.items():
    check(v != ans, f'짐작 · 오답 경로 [{nm}] ≠ 정답 ({"선지 안" if v in ch else "선지 밖"})')
check(W['주기 안 간격만 봄: (8+m)/6 = 최솟값'] == ch[4] == W['네 점을 모두 극점으로 두고 α4-α3 = 최솟값'] == W['원문의 m=1/2 그대로'], '주기 안 간격만 봄 · 네 점 습관 · 원문 m이 모두 같은 오답 선지')
check(W['등호 짐작 α3 = 첨자 조건의 수'] == ch[2] == W['두 간격이 같아지는 m'], '등호 짐작 · 두 간격이 같아지는 m이 같은 오답 선지')
check([tofr(w) for w in IT['wrongs']] == [ch[4], ch[2]], 'wrongs = 위 두 실제 경로 오답')
note('선지 둘은 뚜렷한 경로가 없다(등차를 채우는 값)')

# ---------- (6) 우회로
mch = [dval(PC, PT) - v for v in ch]                       # 선지마다 대응하는 m
check(not any(sat(PC, m) for m in range(1, 9)) and ans.denominator != 1, '① 정수 짐작: 정수 m은 조건에 맞지 않고 정답도 정수가 아님')
inidx = [i + 1 for i, m in enumerate(mch) if m > 0 and cnt(PC, m, CC) == KK]
check(len(inidx) == 2 and IT['ans'] in inidx, '② 범위 논법: 첨자 조건만으로 얻는 m의 범위에 선지가 둘 남음 → 간격 조건이 있어야 끝남')
g3 = [m for m in candidates(PC, [lambda a: a[2], lambda a: a[3]], CC)]
check(all(not sat(PC, m) for m in g3) and all(gp(m) != ans for m in g3), '③ 구간 끝 일치: α3 또는 α4가 첨자 조건의 수와 같다고 두면 조건에 맞지 않고 값도 정답이 아님')
check(all(m > 0 and len(ext(PC, m)) == 2 and 0 < m <= 2 for m in mch), '④ 선지 소거: 다섯 선지의 m이 모두 양수이고 같은 구성(0<m≤2)에 있어 계산 없이 지워지는 선지가 없음')
inval = [i + 1 for i, m in enumerate(mch) if mingap(PC, m) == VV]
both = [i + 1 for i, m in enumerate(mch) if sat(PC, m)]
check(len(inval) == 2 and both == [IT['ans']], '⑤ 선지 역대입: 간격 조건만 보면 선지 둘이 남고, 첨자 조건의 대소까지 봐야 하나로 줄어듦')
four = lambda m: [(6 - m) / 4, Fr(1), (10 - m) / 6, Fr(3)]   # 원문 습관: 네 점이 모두 극점
hab = set()
for e_ in ((ms - 2) / 4, (4 - ms) / 6, (8 + ms) / 6, (6 - ms) / 4):
    hab |= {fr(r) for r in sp.solve(sp.Eq(e_, sp.Rational(VV.numerator, VV.denominator)), ms)}
check(m0 not in hab and all(not (2 < m < 4) for m in hab), '⑥ 습관 풀이(네 점을 모두 극점으로 둠): 네 간격 식 어느 것으로도 답의 m이 나오지 않고, 얻은 m은 모두 넷 구성의 범위 밖')
check(all(sum(1 for j in range(3) for p in four(m) if p + 3 * j < CC) == 7 for m in (Fr(5, 2), Fr(3), Fr(7, 2))), '⑥ 네 점 습관으로는 첨자 조건도 맞출 수 없음(작은 극점이 일곱)')
check(W['주기 안 간격만 봄: (8+m)/6 = 최솟값'] in ch, '⑥ 첫 갈래(주기 안 간격만 봄)는 오답 선지')
note("답에서 α1이 주어진 최솟값과 같다(주기 경계를 넘는 간격 = α1). '주어진 수가 첫 극점'이라는 근거 없는 짐작은 맞는다")
check(al0[0] == VV, '위 기록 확인')

# ---------- (7) 조건 빼 보기
print(f'ABLATION 17 첨자 조건: 필요(빼면 m이 {len(val_only)}개 남아 값이 정해지지 않음)')
check(len(idx) > 100, '간격 조건을 빼면 m이 범위로 남음')
print('ABLATION 17 간격의 최솟값 조건: 필요(빼면 m이 범위로만 남음)')
alt_c = [m for m in cv if sat(PC, m, c=Fr(5))]
check(len(alt_c) == 2, '첨자 조건의 수를 5로 바꾸면 m이 둘')
print('ABLATION 17 첨자 조건의 수: 필요(5로 바꾸면 m이 둘 남음)')
alt_v = [m for m in candidates(PC, GAPS, Fr(11, 8)) if sat(PC, m, v=Fr(11, 8))]
check(len(alt_v) == 1 and alt_v[0] != m0, '최솟값을 11/8로 바꾸면 답이 바뀜')
print('ABLATION 17 최솟값의 수: 필요(바꾸면 답이 바뀜)')
alt_k = [m for m in cv if sat(PC, m, k=2)]
check(len(alt_k) == 1 and alt_k[0] == other, '첨자를 α2, α3으로 바꾸면 다른 후보가 답이 됨')
print('ABLATION 17 첨자: 필요(바꾸면 답이 바뀜)')
check(PT > 3, '묻는 점이 한 주기 밖 → (나)가 있어야 f\'을 알 수 있음. 극점 α3, α4도 x>3에 있음')
print('ABLATION 17 (나): 필요(빼면 x>3에서 f가 정해지지 않음)')
alt_f = [m for m in candidates((O1, O2), GAPS, VV) if sat((O1, O2), m)]
check(alt_f == [], '(가)를 원문 조각으로 바꾸면 조건에 맞는 m이 없음')
print('ABLATION 17 (가): 필요(원문 조각으로 바꾸면 해가 없음)')
check(neg == [] and sol_g == [m0], "'양의 실수 m'을 빼도(m≤0 허용) 답이 같음")
print("ABLATION 17 '양의 실수 m': 군더더기(답 그대로) — 원문 문장")
note("'양의 실수 m'은 빼도 답이 같다(원문 문장 유지)")

# ---------- (8) 가까운 문항 대조
check((P1, P2) != (O1, O2) and m0 != Fr(1, 2), '원문 · N제 277 · 272와 f · m이 다름')
check(sum(al0[:7]) != 18 and not (al0[6] < 6 <= al0[7]), '원문의 두 조건(α7<6≤α8, 합 18)이 이 문항에서 성립하지 않음')
check(sp.solve(sp.Eq(19 - 2 * ms, 18), ms) == [sp.Rational(1, 2)] and sp.solve(sp.Eq(10 + ms, sp.Rational(21, 2)), ms) == [sp.Rational(1, 2)]
      and sp.solve(sp.Eq((10 - ms) / 6, sp.Rational(17, 12)), ms) == [sp.Rational(3, 2)], '핵심 방정식이 원문(19-2m=18) · N제 276(10+m=21/2)과 다름')
check(PT not in (Fr(11, 3), Fr(17, 4), Fr(7, 2)) and ans not in (Fr(-5, 6), Fr(2), Fr(1), Fr(2, 3), Fr(1, 2), Fr(7)), '묻는 점 · 답이 원문 · 28회 9번 · 18회 14번 · N제 272 · 276 · 277과 다름')
mx = [p for p, t in ext(PC, m0) if t == '대']
check(min(mx) != Fr(3, 4), '28회 9번의 조건(극대가 되는 α의 최솟값 3/4)이 이 문항에서 성립하지 않음')
check(m0 not in thresholds(PC), '답의 m은 구성의 경계가 아님(N제 273 · 8회 7번의 경계 판정과 다름)')

# ---------- (9) 원문 재현
OC = (O1, O2)
osum = [lambda a: sum(a[:7])]
oc = [m for m in candidates(OC, osum, Fr(18)) if cnt(OC, m, Fr(6)) == 7 and sum(alphas(OC, m)[:7]) == 18]
og = [m for m in GRID if len(alphas(OC, m)) >= 8 and cnt(OC, m, Fr(6)) == 7 and sum(alphas(OC, m)[:7]) == 18]
check(oc == og == [Fr(1, 2)], '원문 조건(α7<6≤α8, 합 18)에서 m=1/2 하나')
oans = dval(OC, Fr(11, 3)) - Fr(1, 2)
check(oans == Fr(-5, 6) and F.I['D44'][2] == '⑤' and tofr(F.I['D44'][1][4]) == oans, "원문 g'(11/3) = 원문 정답 ⑤")
check(all(len(ext(OC, m)) == 4 for m in GRID if m < 1) and all(len(ext(OC, m)) == 2 for m in GRID if 1 <= m < 2) and all(ext(OC, m) == [] for m in GRID if m >= 2), '원문: m<1 넷, 1≤m<2 둘, m≥2 없음')

print(f'[기록 · 약점 {warn}건]')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
