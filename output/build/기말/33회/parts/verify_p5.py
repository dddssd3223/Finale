# -*- coding: utf-8 -*-
# 33회 17번 (M36 변형, 설계 K17 'M36판') 검증 · author='claude'
# 필드 · 본문 문자열 · f 전수(판별식) · 후보표 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 가지 · 가까운 문항 대조 · 원문 재현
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
x, a, b, r, k = sp.symbols('x a b r k', real=True)
S6 = sp.sqrt(6)
ok = True
warn = 0


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


C, D = 1, 2                      # (가)의 f(C), f'(D)


def fam(rv, d=D):
    """f'(x)=4x(x-d)(x-rv)인 f(x)=x^4+ax^3+bx^2"""
    return sp.expand(x**4 - R(4, 3) * (d + rv) * x**3 + 2 * d * rv * x**2)


def droots(expr):
    """다항식 expr(x)의 서로 다른 실근(오름차순). 겹치는 근은 gcd로 정확히 걷어 낸 뒤 50자리 수치"""
    P = sp.Poly(sp.expand(expr), x, extension=True)
    Q = sp.quo(P, sp.gcd(P, P.diff(x)))            # 겹치는 근을 한 번만 남김(정확한 계산)
    rs = sorted(sp.re(z) for z in Q.nroots(n=50, maxsteps=500) if abs(sp.im(z)) < sp.Float('1e-25'))
    out = []
    for z in rs:
        if not out or abs(z - out[-1]) > sp.Float('1e-20'):
            out.append(z)
    return out


def pmin(f, lv):
    """x>=k인 모든 x에서 f(x)>=lv가 되는 k의 최솟값(없으면 None: 모든 실수에서 성립)"""
    g = sp.expand(f - lv)
    rs = droots(g)
    cut = None
    for i, z in enumerate(rs):                      # 오른쪽부터: 근 사이 구간에서 음수가 되는 가장 오른쪽 구간의 오른쪽 끝
        left = rs[i - 1] if i > 0 else z - 1
        mid = (left + z) / 2
        if sp.N(g.subs(x, mid), 40) < 0:
            cut = z
    return cut


def val(pv):
    return sp.nsimplify(sp.simplify(3 * (pv - 1)**2))


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M36' and IT['level'] == '최상' and IT['ans'] == 4, 'cand A17 · key M36 · level 최상 · 정답 ④')
check("판='M36-K17-1'" in IT['note'] and '단계 대응표' in IT['note'] and 'd_step' in IT['note'], 'note에 판 · 단계 대응표 · d_step')
check(IT['db_ref'].startswith('M36') and IT['bunseok'] is False, 'db_ref M36 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'접선|접점|접하|극점|극소|극대|정답|sqrt|무리수|범위', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + (IT.get('after') or '')
for w in ('오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '극값', '극대', '극소', '접선', '넓이', '중근', '<div', '<br>'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and full.count('부등식') == 1 and '?' in IT['body'], "질문 하나(body 안) · 묻는 값 하나 · '부등식' 낱말 1회(원문 발문)")
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
ob = F.I['M36'][0]
check('함수 \\(f(x)=x^4+ax^3+bx^2\\)이 다음 조건을 만족시킨다.' in ob and IT['body'].startswith('함수 \\(f(x)=x^4+ax^3+bx^2\\)이 다음 조건을 만족시킨다.'), '발문 첫 문장 = 원문 글자 그대로')
check(IT['cond'][0][1].replace('f(1)', 'f(3)') in ob and [kk for kk, _ in IT['cond']] == ['가', '나'], "상자 (가) = 원문에서 f(3) → f(1)만 바꿈(f'(2)는 그대로)")
check(IT['cond'][1][1] == r"\(f(1)&lt;0\)", '상자 (나) = 값의 대소 부등식 f(1)<0')
check('\\(x\\ge k\\)인 모든 실수 \\(x\\)에 대하여 부등식 \\(f(x)\\ge f(3)\\)이 성립하도록 하는 실수 \\(k\\)의 최솟값' in ob
      and '\\(x\\ge k\\)인 모든 실수 \\(x\\)에 대하여 부등식 \\(f(x)\\ge f(1)\\)이 성립하도록 하는 실수 \\(k\\)의 최솟값' in IT['body'], "'x≥k인 모든 실수 x … k의 최솟값' 문장 = 원문 꼴(f(3) → f(1))")
check('(단, \\(a\\), \\(b\\)는 상수이다.)' in ob and '(단, \\(a\\), \\(b\\)는 상수이다.)' in IT['body'] and r'\(3(p-1)^2\)의 값은?' in IT['body'], '단서 원문 그대로 · 묻는 식 3(p-1)^2')

# ---------- (1) f'(2)=0 ⇔ f'(x)=4x(x-2)(x-r)
fg = x**4 + a * x**3 + b * x**2
bsol = sp.solve(sp.diff(fg, x).subs(x, D), b)[0]
check(sp.expand(bsol - (-8 - 3 * a)) == 0, "f'(2)=0 ⇔ b=-8-3a")
fa = fg.subs(b, bsol)
asub = -R(4, 3) * (D + r)
check(sp.expand(fa.subs(a, asub) - fam(r)) == 0 and sp.factor(sp.diff(fam(r), x)) == 4 * x * (x - 2) * (x - r), "a=-4(2+r)/3로 놓으면 f'=4x(x-2)(x-r) (a와 r는 일대일)")
f1, f2, fr = fam(r).subs(x, 1), fam(r).subs(x, 2), fam(r).subs(x, r)
check(sp.simplify(f1 - (8 * r - 5) / 3) == 0 and sp.simplify(f2 - 16 * (r - 1) / 3) == 0 and sp.simplify(fr - (-r**4 / 3 + R(4, 3) * r**3)) == 0, 'f(1)=(8r-5)/3, f(2)=16(r-1)/3, f(r)=-r^4/3+4r^3/3')
check(sp.solve(f1 < 0, r) == (r < R(5, 8)) or sp.solveset(f1 < 0, r, sp.S.Reals) == sp.Interval.open(-sp.oo, R(5, 8)), '(나) f(1)<0 ⇔ r<5/8')

# ---------- (2) (가) 전수: f(x)=f(1)이 겹치는 실근을 갖는 r 전부(판별식)
disc = sp.factor(sp.discriminant(sp.expand(fam(r) - f1), x))
droots_r = sorted(set(sp.Poly(sp.numer(sp.together(disc)), r).real_roots()), key=sp.N)
CAND = [R(5, 8), 1, R(11, 8), 1 - S6, 1 + S6]
check(set(sp.nsimplify(z) for z in droots_r) == set(sp.nsimplify(z) for z in CAND), f'판별식 {disc}=0의 실근 r = 5/8, 1, 11/8, 1±√6 (다섯뿐)')
check(sp.factor(sp.numer(sp.together(fr - f1))) == -(r - 1)**2 * (r**2 - 2 * r - 5) and sp.expand(r**4 - 4 * r**3 + 8 * r - 5 - (r - 1)**2 * (r**2 - 2 * r - 5)) == 0, 'sol (3): f(r)=f(1) ⇔ r^4-4r^3+8r-5=(r-1)^2(r^2-2r-5)=0')
check(sp.solve(f1, r) == [R(5, 8)] and sp.solve(sp.Eq(f1, f2), r) == [R(11, 8)], 'sol (3): f(1)=0 ⇔ r=5/8, f(1)=f(2) ⇔ r=11/8')
# 실근이 3개가 아닌 r에서는 판별식≠0 구간마다 개수 일정(2 또는 4) → 3개는 위 다섯에서만
samples = [-3, -2, -1, 0, R(1, 2), R(3, 4), R(9, 8), R(5, 4), 2, 3, 4, 5]
check(all(len(droots(fam(rv) - fam(rv).subs(x, 1))) in (2, 4) for rv in samples), f'판별식≠0인 r(표본 {len(samples)}개)에서는 실근 2개 또는 4개')
TAB = {}
for rv in CAND:
    f = fam(rv)
    lv = sp.simplify(f.subs(x, 1))
    n = len(droots(f - lv))
    pv = pmin(f, lv)
    TAB[rv] = (n, lv, pv)
    print(f'      r={rv}: 실근 {n}개, f(1)={lv}, f(2)={sp.simplify(f.subs(x, 2))}, p≈{sp.N(pv, 8) if pv is not None else None}')
check(all(TAB[rv][0] == 3 for rv in CAND), '다섯 후보 모두 (가)를 만족(실근 3개) — (가)만으로는 다섯 함수')
sat = [rv for rv in CAND if sp.N(TAB[rv][1]) < 0]
check(sat == [1 - S6], '(나) f(1)<0을 만족시키는 후보는 r=1-√6 하나 → f 유일')
check([sp.nsimplify(TAB[rv][1]) for rv in CAND[:3]] == [0, 1, 2] and sp.N(TAB[1 + S6][1]) > 0, '버려지는 넷: f(1)=0(접점 0), 1(접점 1), 2(접점 2), 양수(r=1+√6)')

# ---------- (3) 답의 함수
rt = 1 - S6
ft = fam(rt)
e = sp.simplify((5 - 2 * rt) / 3)
check(sp.simplify(e - (1 + 2 * S6 / 3)) == 0, 'e=(5-2r)/3=1+2√6/3')
check(sp.expand(ft - ft.subs(x, 1) - (x - rt)**2 * (x - 1) * (x - e)) == 0, 'f(x)-f(1)=(x-r)^2(x-1)(x-e) (전개 일치)')
check(sp.simplify(2 * rt + 1 + e - R(4, 3) * (2 + rt)) == 0, 'sol (4): 삼차항 계수 2r+1+e=4(2+r)/3')
check(rt < 0 < 1 < 2 < e and sp.simplify(ft.subs(x, 2) - ft.subs(x, 1) - (8 * rt - 11) / 3) == 0 and (8 * rt - 11) / 3 < 0 and ft.subs(x, 1) < 0,
      'sol (3) 확인: r<0<2, f(2)<f(1)=f(r)<0=f(0) (f(1)은 두 극솟값 중 큰 쪽)')
check(sp.simplify(sp.diff(ft, x).subs(x, rt)) == 0 and sp.simplify(sp.diff(ft, x).subs(x, 2)) == 0 and sp.simplify(ft.subs(x, rt) - ft.subs(x, 1)) == 0, "f'(r)=f'(2)=0, f(r)=f(1)")
g = sp.expand(ft - ft.subs(x, 1))
check(all(sp.N(g.subs(x, xv)) < 0 for xv in [R(n, 20) for n in range(21, 52)]) and all(sp.N(g.subs(x, xv), 30) > 0 for xv in [R(n, 10) for n in range(-80, 10) if abs(R(n, 10) - rt) > R(1, 100)] + [e + R(n, 10) for n in range(1, 80)]) and sp.simplify(g.subs(x, 1)) == 0 and sp.simplify(g.subs(x, e)) == 0 and sp.simplify(g.subs(x, rt)) == 0,
      'f(x)>=f(1) ⇔ x<=1 또는 x>=e (격자: 1<x<e에서 음수, 그 밖에서 양수, x=r, 1, e에서 0)')
pt = pmin(ft, ft.subs(x, 1))
check(abs(pt - sp.N(e, 50)) < sp.Float('1e-30'), 'p=e (k<e이면 x≥k에 (1, e)의 점이 들어가거나 e 바로 왼쪽에서 깨짐)')
ans = val(e)
ch = [sp.Integer(v) for v in IT['choices']]
check(ans == 8 and ch[IT['ans'] - 1] == ans, f'정답 3(p-1)^2={ans} = 선지 ④')
check(len(set(ch)) == 5 and len({q2 - q1 for q1, q2 in zip(ch, ch[1:])}) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순(공차 2)')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(실제 경로 오답 2개)')
nums = set(int(n) for n in re.findall(r'\d+', re.sub(r'&[lg]t;', '', full)))
check(int(ans) not in nums, f'정답 8 ≠ 본문 수 {sorted(nums)}')
check(sp.simplify(-R(4, 3) * (2 + rt) - (-4 + 4 * S6 / 3)) == 0 and sp.simplify(4 * rt - (4 - 4 * S6)) == 0, 'note: a=-4+4√6/3, b=4-4√6')

# ---------- (4) 오답 경로 · 짐작 값 ≠ 정답
fh = fam(1)
check(sp.factor(fh) == x**2 * (x - 2)**2 and sp.factor(fh - 1) == (x - 1)**2 * (x**2 - 2 * x - 1) and fh.subs(x, 1) == 1, "원문 풀이(f'(1)=0): f=x^2(x-2)^2, f-1=(x-1)^2(x^2-2x-1), f(1)=1>0 → (나)에 어긋남")
ph = 1 + sp.sqrt(2)
check(abs(pmin(fh, 1) - sp.N(ph, 50)) < sp.Float('1e-30') and val(ph) == 6, '   그 값 p=1+√2, 3(p-1)^2=6 (③)')
fo = sp.expand(x**4 - R(20, 3) * x**3 + 12 * x**2)        # 원문 함수
guess = {
    "원문 풀이 그대로(f'(1)=0, (나) 확인 안 함)": (sp.Integer(6), 3),
    '원문 답 기억': (sp.Integer(int(F.I['M36'][2])), 5),
    '접점을 x=0으로(f(1)=0)': (val(sp.nsimplify(TAB[R(5, 8)][2])), None),
    '접점을 x=2로(f(1)=f(2))': (val(sp.nsimplify(TAB[R(11, 8)][2])), None),
    'r=1+√6을 고르고 영역을 바로 읽음': (val(sp.nsimplify(TAB[1 + S6][2])), None),
    'p=1(본문의 수)': (val(sp.Integer(1)), None), 'p=2(극소점)': (val(sp.Integer(2)), None), 'p=0': (val(sp.Integer(0)), None),
    'p를 접점 r로': (val(rt), None),
    '원문 함수에 넣음': (val(sp.nsimplify(pmin(fo, fo.subs(x, 1)))), None),
    '큰 쪽 찍기': (ch[-1], 5), '작은 쪽 찍기': (ch[0], 1), '가운데 선지': (ch[2], 3),
}
for nm, (v, pos) in guess.items():
    where = f'선지 {"①②③④⑤"[pos - 1]}' if pos else '선지 밖'
    check(v != ans and ((ch[pos - 1] == v) if pos else (v not in ch)), f'짐작 [{nm}] → {v} ≠ 8 ({where})')
check(val(sp.nsimplify(TAB[R(5, 8)][2])) == R(27, 4) and val(rt) == 18 and val(sp.Integer(2)) == 3, '   wrong · note의 값: 접점 0 → 27/4, p=r → 18, p=2 → 3')
e2 = sp.simplify((5 - 2 * (1 + S6)) / 3)
if val(e2) == ans:
    note('r=1+√6을 고르고((나)를 쓰지 않음) 넷째 근 e\'=1-2√6/3을 p로 잘못 읽으면(영역 오독) 3(p-1)^2=8 — 두 겹 실수가 정답 값. 바르게 읽으면 p=1, 값 0')

# ---------- (5) 조건 빼 보기
vals = [val(sp.nsimplify(TAB[rv][2])) for rv in CAND]
print(f'[17] ABLATION 17 (나): 필요(빼면 후보 다섯, 값 {vals})')
check(len(set(vals)) >= 3 and vals.count(ans) == 1, '   (나)를 빼면 값이 여러 개(27/4, 6, 0, 8)')
# (가) 전체를 빼면: f'(2)=0도 실근 조건도 없음 → 예: f=x^2(x-1)(x-t)-s 꼴이 아니어도 f(1)<0인 함수 둘의 p가 다름
A1, A2 = fam(R(-1)), fam(R(-2))
v1, v2 = val(sp.nsimplify(pmin(A1, A1.subs(x, 1)), rational=False)), val(sp.nsimplify(pmin(A2, A2.subs(x, 1)), rational=False))
check(A1.subs(x, 1) < 0 and A2.subs(x, 1) < 0 and sp.N(v1 - v2) != 0, f'ABLATION 17 (가): 필요(빼면 f가 정해지지 않음 — r=-1, -2 모두 (나)를 만족하고 값이 다름: {sp.N(v1, 6)}, {sp.N(v2, 6)})')
# (가)에서 f'(2) 항을 빼면: f(x)=f(1)의 실근 3개 + (나)만 → f=x^4+ax^3+bx^2에서 x=0에서 접하는 꼴은 (나)로 지워지지만 x=1이 아닌 극점에서 접하는 함수가 한없이 많음
B1 = sp.expand(x**4 - R(4, 3) * (3 + (-1)) * x**3 + 2 * 3 * (-1) * x**2)   # 극점 0, 3, -1
tq = sp.symbols('tq', real=True)
famd = lambda d, rv: sp.expand(x**4 - R(4, 3) * (d + rv) * x**3 + 2 * d * rv * x**2)
alt = []
for dv in (3, 4):
    eq = sp.numer(sp.together(famd(dv, tq).subs(x, tq) - famd(dv, tq).subs(x, 1)))
    for rv in sp.Poly(eq, tq).real_roots():
        fx = famd(dv, rv)
        if rv != 1 and sp.N(fx.subs(x, 1)) < 0 and len(droots(fx - fx.subs(x, 1))) == 3:
            alt.append((dv, rv, sp.N(3 * (pmin(fx, fx.subs(x, 1)) - 1)**2, 8)))
check(len(alt) >= 2 and len({round(float(t[2]), 5) for t in alt} | {8.0}) >= 3, f"ABLATION 17 (가)의 f'(2) 항: 필요(빼면 극점이 2가 아닌 함수도 됨 — 예 {[(d_, sp.N(r_, 5), v_) for d_, r_, v_ in alt]})")
# 개수 3 → 4: r가 범위로 남음
four = [rv for rv in [R(n, 8) for n in range(-40, 41)] if sp.N(fam(rv).subs(x, 1)) < 0 and len(droots(fam(rv) - fam(rv).subs(x, 1))) == 4]
check(len(four) >= 5, f"ABLATION 17 '실근의 개수 3': 필요(4로 바꾸면 (나)를 만족하는 r가 범위로 남음, 표본 {len(four)}개)")
# (나)를 세 항으로 쓰면 한쪽이 군더더기임(두 항으로 둔 근거)
three = [rv for rv in CAND if sp.N(fam(rv).subs(x, 2) - fam(rv).subs(x, 1)) < 0 and sp.N(fam(rv).subs(x, 1)) < 0]
check(three == sat, '참고: (나)를 f(2)<f(1)<0으로 써도 같은 함수 — 앞쪽 부등식은 빼도 답이 같아 두 항으로 둠')

# ---------- (6) 우회로 여섯 가지
ints = {val(sp.Integer(n)) for n in range(-5, 8)}
check(ans not in ints and ints & set(ch) == set(), f'우회로 ① 정수 짐작: 정수 p의 값 {sorted(ints)[:6]}…은 정답도 선지도 아님')
check(sp.N(e) > R(5, 4) and val(R(5, 4)) != ans, '우회로 ② 범위 논법: (나)에서 얻는 것은 r<5/8, e>5/4뿐 — 값이 정해지지 않음')
check(all(val(sp.Integer(n)) != ans for n in (0, 1, 2, 3)) and val(rt) != ans, '우회로 ③ 구간 끝 · 본문의 점(0, 1, 2, 3, 접점 r)을 p로 넣은 값 ≠ 8')
back = {v: 1 + sp.sqrt(sp.Integer(v) / 3) for v in ch}
check(all(sp.N(fh.subs(x, pv) - 1) != 0 or v == 6 for v, pv in back.items()) and len({sp.N(pv, 10) for pv in back.values()}) == 5,
      '우회로 ④ · ⑤ 선지 소거 · 역대입: 선지마다 p=1+√(v/3)이 정해질 뿐 넣어 볼 f가 없고(원문 풀이의 f에는 6만 맞음), 다섯 값 모두 무리수 꼴이라 꼴로 지울 수 없음')
check(guess["원문 풀이 그대로(f'(1)=0, (나) 확인 안 함)"][0] == 6 and 6 in ch and ch.index(6) + 1 == 3, '우회로 ⑥ 첫 갈래(습관 풀이)의 값 6은 오답 선지 ③')
check(int(F.I['M36'][2]) == 10 and ch[4] == 10, '원문 답 기억 10은 오답 선지 ⑤')

# ---------- (7) 가까운 문항 대조: 원문 · N제 · DB 후보의 핵심 식이 그대로 나오지 않음
def other(c, d):
    """f(r)=f(c)에서 (r-c)^2을 떼고 남는 이차식"""
    q = sp.cancel(sp.numer(sp.together(famd(d, r).subs(x, r) - famd(d, r).subs(x, c))) / (r - c)**2)
    return sp.Poly(q, r).monic().as_expr()
mine = other(1, 2)
check(sp.expand(mine - (r**2 - 2 * r - 5)) == 0, f'이 문항의 남는 이차식 {mine}')
for nm, (c, d) in {'원문 · N제 215–217 · 219 (c=3, d=2)': (3, 2), 'DB 숫자만 GEN1-02-075 · N제 214 (c=4, d=3)': (4, 3), 'DB 학교식 1 · N제 218 (c=5, d=3)': (5, 3)}.items():
    q = other(c, d)
    rr = [z for z in sp.Poly(q, r).real_roots()]
    check(sp.expand(q - mine) != 0 and (c, d) != (C, D), f'{nm}: 남는 이차식 {q}, 실근 {rr} — 이 문항과 다르고 그 문항들은 접점이 c')
check('1' not in [str(v) for v in (3, 4, 5)] and IT['cond'][0][1].count('f(1)') == 1 and "f'(2)" in IT['cond'][0][1], '(가)의 수: f(1), f\'(2) — 원문 (3, 2) · DB (4, 3), (5, 3) · 11회 18번(f(2), f(3))과 다름')

# ---------- (8) 원문 재현
oq = other(3, 2)
check(sp.Poly(oq, r).real_roots() == [], '원문: f(r)=f(3)의 실근은 r=3뿐')
check(sp.factor(sp.diff(fo, x)) == 4 * x * (x - 2) * (x - 3) and fo.subs(x, 3) == 9 and 0 < fo.subs(x, 3) < fo.subs(x, 2), "원문: f'=4x(x-2)(x-3), 0<f(3)=9<f(2)=32/3")
po = (1 + sp.sqrt(10)) / 3
check(sp.expand(fo - 9 - (x - 3)**2 * (x**2 - R(2, 3) * x - 1)) == 0 and abs(pmin(fo, 9) - sp.N(po, 50)) < sp.Float('1e-30') and sp.simplify((3 * po - 1)**2) == 10 and F.I['M36'][2] == '10',
      '원문: f-9=(x-3)^2(x^2-2x/3-1), p=(1+√10)/3, (3p-1)^2=10 = 원문 답')

print(f'[17] 기록 · 약점 {warn}건')
print('ALL OK' if ok else 'FAILED')
