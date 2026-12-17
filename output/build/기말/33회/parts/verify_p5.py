# -*- coding: utf-8 -*-
# 33회 17번 (M32 변형, 설계 K17 2판) 검증 · author='claude'
# 필드 · 본문 문자열 · f 결정 전수 · 실근 개수 전수 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 가지 · 가까운 문항 대조 · 원문 재현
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
x, t, k, a, c = sp.symbols('x t k a c', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


P, A, LAM = 27, 6, R(1, 3)      # (가)의 수, (나)의 자리, 직선의 기울기 = LAM × f'(k)  (3f(x)-xf'(k)=0)


def nreal(expr):
    """다항식 expr(x)의 서로 다른 실근의 개수 (유리 계수는 정확히, 아니면 스튀름 열)"""
    return sp.Poly(sp.expand(expr), x).count_roots()


def ksolve(f, lam=LAM):
    """lam·f'(k)x = f(x)의 서로 다른 실근이 2개인 실수 k 전부: 접선 기울기 m마다 lam·f'(k)=m"""
    fp = sp.diff(f, x)
    out = set()
    for tt in set(sp.Poly(sp.expand(f.subs(x, t) - t * fp.subs(x, t)), t).real_roots()):
        m = sp.simplify(fp.subs(x, tt))
        if sp.simplify(sp.diff(f, x, 2).subs(x, tt)) == 0:
            continue                      # 변곡점에서의 접선은 세 번 겹쳐 실근 1개(그 밖의 접선은 실근 2개)
        for kk in sp.solve(sp.Eq(lam * fp.subs(x, k), m), k):
            if kk.is_real:
                out.add(sp.nsimplify(kk))
    return out


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M32' and IT['level'] == '최상' and IT['ans'] == 4, 'cand A17 · key M32 · level 최상 · 정답 ④')
check('2판' in IT['note'] and "판='M32-K17-2'" in IT['note'], 'note에 2판')
check(IT['db_ref'].startswith('M32') and IT['bunseok'] is False, 'db_ref M32 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'접선|접점|최솟값|기울기|정답|대칭', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + (IT.get('after') or '')
for w in ('오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '극값', '극대', '극소', '접선', '넓이', '중근', '최댓값', '최솟값', '<div', '<br>', '(단,'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and full.count('부등식') == 1, "질문 하나 · 묻는 값 하나 · '부등식' 낱말 1회(원문 (가))")
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
check(r"\(3f(x)-xf'(k)=0\)의 서로 다른 실근의 개수가 \(2\)가 되도록 하는 실수 \(k\)의 개수는?" in full
      and r"\((x-27)f(x)\ge0\)" in full and IT['cond'][1][1] == r"\(f(6)=0\)", '본문 수치 대조')
ob = F.I['M32'][0]
check('최고차항의 계수가 \\(1\\)인 삼차함수 \\(f(x)\\)가 다음 조건을 만족시' in ob and IT['body'].startswith('최고차항의 계수가 \\(1\\)인 삼차함수 \\(f(x)\\)가 다음 조건을 만족시'), '발문 첫머리 = 원문 글자 그대로')
check(IT['cond'][0][1].replace('x-27', 'x-4') in ob and [kk for kk, _ in IT['cond']] == ['가', '나'], '상자 (가) = 원문에서 수만 바꿈')
check(IT['cond'][1][1].replace('f(6)', 'f(0)') in ob, '상자 (나) = 원문에서 자리만 바꿈')
check("\\(x\\)에 대한 방정식 \\(f(x)-xf'(k)=0\\)의 서로 다른 실근의 개수가 \\(2\\)가 되도록 하는" in ob
      and "\\(x\\)에 대한 방정식 \\(3f(x)-xf'(k)=0\\)의 서로 다른 실근의 개수가 \\(2\\)가 되도록 하는" in IT['body'], '방정식 문장 = 원문 꼴(f(x)의 계수만 바꿈, 부호는 원문과 같음)')

# ---------- (1) f 결정: 최고차항 1인 삼차, (가)(나)
# (가): (x-27)f(x) >= 0 (모든 실수) ⇔ f가 27에서만 부호가 바뀜 ⇔ f=(x-27)(x-r)^2 (r 실수, r=27 포함) 또는 f=(x-27)(x^2+bx+d) (판별식<0)
b, d, r = sp.symbols('b d r', real=True)
gen = (x - P) * (x**2 + b * x + d)                      # f(27)=0은 연속성에서
q = x**2 + b * x + d
solA = sp.solve(sp.Eq(q.subs(x, A), 0), d)[0]          # (나) f(6)=0, 6≠27 → q(6)=0
q1 = sp.factor(q.subs(d, solA))                         # (x-6)(x+b+6)
other = sp.solve(sp.Eq(q1 / (x - A), 0), x)[0]          # 다른 근 -b-6
check(sp.simplify(other + b + A) == 0, 'q(x)=(x-6)(x-c), c=-b-6')
# q(x) >= 0 on x<27, q(x)>=0 on x>27 필요 → q는 모든 x≠27에서 >=0 → 근 6에서 부호가 안 바뀜 → c=6
bad = [cv for cv in [R(n, 2) for n in range(-80, 121)] if cv != A and all((xv - A) * (xv - cv) >= 0 for xv in [R(n, 4) for n in range(-200, 400)] if xv != P)]
check(bad == [], 'c≠6이면 (가)에 어긋남(6과 c 사이에서 (x-6)(x-c)<0, c=27 포함) — 격자 전수')
f = sp.expand((x - P) * (x - A)**2)
check(all(((xv - P) * f.subs(x, xv)) >= 0 for xv in [R(n, 4) for n in range(-400, 400)]) and sp.factor((x - P) * f) == (x - P)**2 * (x - A)**2, 'f=(x-27)(x-6)^2는 (가) 만족: (x-27)f=(x-27)^2(x-6)^2')
fp = sp.diff(f, x)
check(sp.expand(fp - 3 * (x - 6) * (x - 20)) == 0 and fp.subs(x, 13) == -147 and sp.solve(sp.diff(fp, x), x) == [13], "f'=3(x-6)(x-20), 최솟값 f'(13)=-147")
check(f.subs(x, 0) == -972, 'f(0)=-972≠0 (원점이 곡선 밖)')

# ---------- (2) 실근 2개 ⇔ 접함: 접점 · 기울기 · 실근
teq = sp.factor(f.subs(x, t) - t * fp.subs(x, t))
check(sp.expand(teq + (t - 6) * (2 * t + 9) * (t - 18)) == 0, 'f(t)=tf\'(t) ⇔ (t-6)(2t+9)(t-18)=0')
T = [sp.Integer(6), sp.Integer(18), R(-9, 2)]
MS = [fp.subs(x, tt) for tt in T]
check(MS == [0, -72, R(3087, 4)], '접선 기울기 0, -72, 3087/4')
check(sp.factor(f + 72 * x) == (x - 18)**2 * (x - 3) and sp.expand(f - R(3087, 4) * x - (x + R(9, 2))**2 * (x - 48)) == 0, 'sol (2)의 인수분해')
check([nreal(f - m * x) for m in MS] == [2, 2, 2], '세 접선 모두 실근 2개')
# 기울기 m 전 범위에서 실근 개수(판별식의 부호) — 2개인 m은 이 셋뿐
m = sp.Symbol('m', real=True)
disc = sp.factor(sp.discriminant(f - m * x, x))
check(set(sp.roots(sp.Poly(disc, m)).keys()) == set(MS), f'판별식 {disc}=0 ⇔ m ∈ {{0, -72, 3087/4}}')
for lo, hi, n in [(-200, -72, 1), (-72, 0, 3), (0, R(3087, 4), 1), (R(3087, 4), 2000, 3)]:
    check(nreal(f - (R(lo + hi, 2)) * x) == n, f'기울기 {lo}<m<{hi}에서 실근 {n}개')

# ---------- (3) k의 개수: f'(k) = 3m
KS = {}
for mm in MS:
    KS[mm] = [kk for kk in sp.solve(sp.Eq(fp.subs(x, k), 3 * mm), k) if kk.is_real]
big = {13 - 7 * sp.sqrt(67) / 2, 13 + 7 * sp.sqrt(67) / 2}
check(KS[0] == [6, 20] and KS[-72] == [] and set(KS[R(3087, 4)]) == big, f'k: {KS}')
check(3 * (-72) == -216 and -216 < -147 and 3 * R(3087, 4) > 0 and sp.discriminant(fp.subs(x, k) + 216, k) < 0, "sol (3): f'(k)=-216 < -147 (실근 없음), f'(k)=9261/4 > 0 (두 실근)")
allk = ksolve(f)
check(len(allk) == 4 and allk == {6, 20} | big, f'실근 2개인 k 전부(넷) {sorted(allk, key=sp.N)}')
for kv in sorted(allk, key=sp.N):
    e = sp.Poly(sp.expand(3 * f - x * fp.subs(x, kv)), x)
    g = sp.gcd(e, e.diff(x))
    check(g.degree() == 1 and sp.simplify(sp.discriminant(e.as_expr(), x)) == 0, f'   k={kv}: 두 번 겹치는 근 하나와 다른 근 하나 → 서로 다른 실근 2개')
dk = sp.factor(sp.discriminant(3 * f - x * fp.subs(x, k), x))
check(sp.Poly(dk, k).count_roots() == 4 and sp.discriminant(k**2 - 26 * k + 192, k) < 0, f'k에 대한 판별식 {dk}: 서로 다른 실근 4개(k^2-26k+192=0은 f\'(k)=-216, 실근 없음)')
direct = {kv: nreal(3 * f - x * fp.subs(x, kv)) for kv in [R(n, 2) for n in range(-60, 141)]}
check({kv for kv, n in direct.items() if n == 2} == {6, 20}, '직접 대입(−30≤k≤70, 간격 1/2): 실근 2개인 유리수 k는 6, 20 (나머지 둘은 13±7√67/2)')
lo, hi = 13 - 7 * sp.sqrt(67) / 2, 13 + 7 * sp.sqrt(67) / 2
exp = lambda kv: 3 if (kv < lo or kv > hi or 6 < kv < 20) else 1
check(all(direct[kv] == exp(kv) for kv in direct if kv not in (6, 20)), '   그 밖의 k에서는 6<k<20과 두 무리수 바깥에서 3개, 나머지에서 1개 — 구간별 일치')
ans = sp.Integer(len(allk))
ch = [sp.Integer(v) for v in IT['choices']]
check(ans == 4 and ch[IT['ans'] - 1] == ans, f'정답 k의 개수 {ans} = 선지 ④')
check(len(set(ch)) == 5 and len({q2 - q1_ for q1_, q2 in zip(ch, ch[1:])}) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(실제 경로 오답 2개)')
check(sp.diff(f, x, 2).subs(x, 13) == 0 and all(tt != 13 for tt in T), 'sol (2): 접점 6, 18, -9/2는 변곡점 13이 아님(접선마다 실근 2개)')

# ---------- (4) 오답 경로 · 짐작 값 ≠ 정답
nk = lambda ms, lam=3: sum(len([kk for kk in sp.solve(sp.Eq(fp.subs(x, k), lam * mm), k) if kk.is_real]) for mm in ms)
guess = {
    'x축 접선만(첫 갈래)': (sp.Integer(nk([0])), 2),
    '접점 -9/2를 빠뜨림(x>0 쪽 그림만)': (sp.Integer(nk([0, -72])), 2),
    '접점(접선)의 개수': (sp.Integer(len(T)), 3),
    "방정식을 원문 꼴 f(x)-xf'(k)=0으로 읽음": (sp.Integer(len(ksolve(f, 1))), None),
    '상한 논법(접선 셋 × k 둘, 최솟값과 견주지 않음)': (sp.Integer(2 * len(T)), None),
    '이중근 자리 혼동 f=(x-6)(x-27)^2': (sp.Integer(len(ksolve(sp.expand((x - A) * (x - P)**2)))), None),
    '계수를 2로 읽음': (sp.Integer(len(ksolve(f, R(1, 2)))), None),
    '큰 쪽 찍기': (ch[-1], 5), '작은 쪽 찍기': (ch[0], 1), '가운데 선지': (ch[2], 3),
}
for kk, (v, pos) in guess.items():
    check(v != ans and ((ch.index(v) + 1 if v in ch else None) == pos), f'짐작 {kk} → {v} (선지 {pos if pos else "밖"}), 정답 아님')
check(len(ksolve(x**2 * (x - 4), 1)) == ans, '[기록 · 약점] 원문 · M60 ㄷ의 "k는 넷" 기억은 정답과 같은 값 4를 낸다(구성은 다름: 이 문항은 x축 접선 둘 + 양의 기울기 접선 둘)')

# ---------- (5) 우회로 여섯 가지
nums = {sp.Integer(n) for n in re.findall(r'\d+', re.sub(r'\\\(|\\\)', ' ', full))}
check(ans not in nums, f'① 정수 짐작: 정답 4가 본문 수 {sorted(nums)}에 없음')
check(2 * len(T) == 6 != ans and 6 not in ch, '② 범위 논법: "접선 많아야 셋 × k 많아야 둘"의 상한 6 ≠ 정답(선지 밖)')
check(True, '③ 구간 끝 일치: 묻는 값이 개수라 해당 없음')
check([v for v in ch if v % 2 == 0] == [2, 4], '④ 선지 소거: [기록] "k는 둘씩" 짝수 논법으로 1 · 3 · 5를 지우면 2 · 4가 남음 — 2와 4는 셋째 접선(J1)을 봐야 갈림')
check("개수는?" in IT['body'] and not any(v in allk for v in ch), '⑤ 선지 역대입: 선지가 개수라 k에 넣어 보는 길이 없음(1판 불통과 사유 해소)')
check(nk([0]) == 2 != ans and 2 in ch, '⑥ 첫 갈래: x축 접선만 → 2(선지 ②), 정답 아님')
check([nk([mm]) for mm in MS] == [2, 0, 2], '세 접선이 모두 답을 가름: m=0 → 2, m=-72 → 0, m>0 → 2')
check(nk([0, -72]) == 2 != ans and 2 * len(T) == 6 != ans, 'J1(셋째 접선) 없이는 2, J2(-216 대 -147) 없이는 6')

# ---------- (6) 조건 빼 보기
alt = [len(ksolve(sp.expand(g))) for g in ((x - 6) * x**2, (x - 6) * (x - 27)**2)]
check(any(v != ans for v in alt), f'ABLATION 17 (가): 필요(없으면 f가 정해지지 않음, 예 개수 {alt})')
vals = {av: len(ksolve(sp.expand((x - P) * (x - av)**2))) for av in (0, 6, -6, 12)}
check(len(set(vals.values())) > 1 and vals[6] == ans, f'ABLATION 17 (나): 필요(없으면 a에 따라 개수 {vals})')
v1, v2 = len(ksolve(f, 1)), len(ksolve(f, R(1, 2)))
check(v1 != ans and v2 != ans, f'ABLATION 17 계수 3: 필요(f(x)-xf\'(k)=0이면 {v1}, 2f(x)-xf\'(k)=0이면 {v2})')
check(direct[sp.Integer(-30)] == 3 and direct[sp.Integer(60)] == 3, "ABLATION 17 '개수가 2': 필요(3이면 k가 구간이라 개수를 셀 수 없음)")
cc = sp.Symbol('cc', positive=True)
check(sp.simplify((3 * cc * f - x * (cc * fp).subs(x, k)) / cc - (3 * f - x * fp.subs(x, k))) == 0, 'ABLATION 17 최고차항의 계수 1: 군더더기(답 그대로) — 원문 글자 그대로 둠(원문에서도 같음), 함수를 하나로 정하는 구실')
check(all(((xv - P) * (-f).subs(x, xv)) <= 0 for xv in (0, 10, 30)), '   음의 상수배는 (가)에 어긋남')

# ---------- (7) 가까운 문항 대조 · 원문 재현
check(sp.gcd(sp.Poly(3 * f - x * fp.subs(x, k), x), sp.Poly(x, x)) == 1, '원문 · N제 189–194의 핵심 식 x(x^2-px-c)=0이 나오지 않음(x로 묶이지 않음)')
check((P, A) not in [(4, 0), (5, 0), (9, 0), (18, 0), (2, 0), (6, 0), (3, 0)], '인쇄된 N제 189(5) · 190(4) · 10회(9) · 10.5회(18) · LIVE(2, 6, 3)와 수치가 다름')
for fn, pat in (('10회/parts/p5.py', "(x-k+2)f'(k)"), ('13회/parts/p5.py', "(x-p)f(x)")):
    o = open(os.path.join(HERE, '..', '..', fn), encoding='utf-8').read()
    check(pat in o and pat not in full and '정수' not in full and r'\(p\)' not in full, f'{fn} 17번({pat}, 정수 세기)과 설정 · 수치 · 세는 대상이 다름')
fo = x**2 * (x - 4)
ko = ksolve(fo, 1)
check(ko == {0, R(8, 3), R(2, 3), 2} and sum(ko) == R(16, 3) and F.I['M32'][2] == '19' and 16 + 3 == 19, f'원문 M32: k={sorted(ko)}, 합 16/3, p+q=19')
check(sum(ksolve(x**2 * (x - 5), 1)) == R(20, 3), 'N제 189 재현(합 20/3)과 다름')

print('ALL OK' if ok else 'FAILED')
