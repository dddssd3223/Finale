# -*- coding: utf-8 -*-
# 33회 17번 (M32 변형, 설계 K17 1판) 검증 · author='claude'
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


P, A, LAM = 27, 6, -R(1, 3)      # (가)의 수, (나)의 자리, 직선의 기울기 = LAM × f'(k)  (3f(x)+xf'(k)=0)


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
check(IT['db_ref'].startswith('M32') and IT['bunseok'] is False, 'db_ref M32 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'접선|접점|최솟값|기울기|정답|대칭', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(cc for _, cc in IT['cond']) + (IT.get('after') or '')
for w in ('오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '극값', '극대', '극소', '접선', '넓이', '중근', '<div', '<br>', '(단,'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and full.count('부등식') == 1, "질문 하나 · 묻는 값 하나 · '부등식' 낱말 1회(원문 (가))")
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
check(r"\(3f(x)+xf'(k)=0\)의 서로 다른 실근의 개수가 \(2\)가 되도록 하는 \(k\)의 최댓값은?" in full
      and r"\((x-27)f(x)\ge0\)" in full and IT['cond'][1][1] == r"\(f(6)=0\)", '본문 수치 대조')
ob = F.I['M32'][0]
check('최고차항의 계수가 \\(1\\)인 삼차함수 \\(f(x)\\)가 다음 조건을 만족시' in ob and IT['body'].startswith('최고차항의 계수가 \\(1\\)인 삼차함수 \\(f(x)\\)가 다음 조건을 만족시'), '발문 첫머리 = 원문 글자 그대로')
check(IT['cond'][0][1].replace('x-27', 'x-4') in ob and [kk for kk, _ in IT['cond']] == ['가', '나'], '상자 (가) = 원문에서 수만 바꿈')
check(IT['cond'][1][1].replace('f(6)', 'f(0)') in ob, '상자 (나) = 원문에서 자리만 바꿈')
check("\\(x\\)에 대한 방정식 \\(f(x)-xf'(k)=0\\)의 서로 다른 실근의 개수가 \\(2\\)가 되도록 하는" in ob
      and "\\(x\\)에 대한 방정식 \\(3f(x)+xf'(k)=0\\)의 서로 다른 실근의 개수가 \\(2\\)가 되도록 하는" in IT['body'], '방정식 문장 = 원문 꼴(계수만 바꿈)')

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

# ---------- (3) k: f'(k) = -3m
KS = {}
for mm in MS:
    KS[mm] = [kk for kk in sp.solve(sp.Eq(fp.subs(x, k), -3 * mm), k) if kk.is_real]
check(KS[0] == [6, 20] and KS[-72] == [2, 24] and KS[R(3087, 4)] == [], f'k: {KS}')
check(-3 * R(3087, 4) == -R(9261, 4) and -R(9261, 4) < -147 and sp.expand((k - 6) * (k - 20) - 72 - (k**2 - 26 * k + 48)) == 0, "sol (3): f'(k)=-9261/4 < -147, k^2-26k+48=0")
allk = ksolve(f)
check(allk == {2, 6, 20, 24}, f'실근 2개인 k 전부 {sorted(allk)}')
# 독립 확인: k를 직접 넣어 실근 개수 세기 (정수 · 반정수 격자)
direct = {kv: nreal(3 * f + x * fp.subs(x, kv)) for kv in [R(n, 2) for n in range(-40, 101)]}
check({kv for kv, n in direct.items() if n == 2} == {2, 6, 20, 24}, '직접 대입(−20≤k≤50, 간격 1/2): 실근 2개인 k는 2, 6, 20, 24')
check(all(direct[kv] == (3 if (2 < kv < 6 or 20 < kv < 24) else 1) for kv in direct if kv not in (2, 6, 20, 24)), '   2<k<6, 20<k<24에서 3개, 그 밖에서 1개')
dk = sp.factor(sp.discriminant(3 * f + x * fp.subs(x, k), x))
rk = sp.roots(sp.Poly(dk, k), filter='R')
check(set(rk.keys()) == {2, 6, 20, 24}, f'k에 대한 판별식의 실근 {sorted(rk)} (그 밖의 k에서는 실근 1개 또는 3개)')
ans = max(allk)
ch = [sp.Integer(v) for v in IT['choices']]
check(ans == 24 and ch[IT['ans'] - 1] == ans, f'정답 k의 최댓값 {ans} = 선지 ④')
check(len(set(ch)) == 5 and len({q2 - q1_ for q1_, q2 in zip(ch, ch[1:])}) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님')
# fast의 계수 비교
al, be = sp.symbols('alpha beta', real=True)
check(sp.expand(f) == x**3 - 39 * x**2 + 360 * x - 972 and sp.factor(2 * al**3 - 39 * al**2 + 972) == (al - 6) * (2 * al + 9) * (al - 18), 'fast: 2α^3-39α^2+972=(α-6)(2α+9)(α-18)')
check([(39 - 2 * av, 3 * (av**2 + 2 * av * (39 - 2 * av) - 360)) for av in (6, 18, R(-9, 2))] == [(27, 0), (3, 216), (48, -R(9261, 4))], "fast: (β, f'(k)) = (27,0), (3,216), (48,-9261/4)")

# ---------- (4) 오답 경로 · 짐작 값 ≠ 정답
mirror = lambda v: 26 - v
guess = {
    '접점을 k로 읽음(가장 큰 접점)': (max(T), 1),
    'x축 접선만(첫 갈래, f\'(k)=0)': (max(KS[0]), 2),
    '접점과 그 대칭점을 k로': (max(set(T) | {mirror(v) for v in T if v > 0}), 2),
    '대칭축 2배(두 k의 합)': (sp.Integer(26), 5),
    '원문 꼴 f(x)-xf\'(k)=0으로 읽음': (max(ksolve(f, 1)), None),
    '이중근 자리 혼동 f=(x-6)(x-27)^2': (max(ksolve(sp.expand((x - A) * (x - P)**2))), None),
    '본문 수 27': (sp.Integer(27), None), '본문 수 6': (sp.Integer(6), None), '꼭짓점 13': (sp.Integer(13), None),
    '곡선의 x절편·극점 중 큰 값 20': (sp.Integer(20), 2),
    '큰 쪽 찍기': (ch[-1], 5), '작은 쪽 찍기': (ch[0], 1), '가운데 선지': (ch[2], 3),
}
for kk, (v, pos) in guess.items():
    check(v != ans and ((ch.index(v) + 1 if v in ch else None) == pos), f'짐작 {kk} → {v} (선지 {pos if pos else "밖"}), 정답 아님')
check(max(ksolve(f, 1)) == R(61, 2) and ksolve(sp.expand((x - A) * (x - P)**2)) == {13, 27}, 'wrong의 선지 밖 값 61/2 · 27')
check(direct[sp.Integer(18)] == 1 and mirror(18) == 8, 'wrong ①: k=18이면 실근 1개, 접점 18의 대칭점은 8(정답 쪽 k=2, 24와 다름)')

# ---------- (5) 우회로 여섯 가지
# ① 정수 짐작: 본문 수와 그 간단한 결합
simple = {27, 6, 3, 2, 1, 27 - 6, 27 + 6, 27 - 3, 6 * 3, 27 // 3, 6 + 3, 2 * 6, 6 * 2 + 6, 20, 13, 26}
hit = [s for s in simple if s == ans]
check(hit == [24], f'① 정수 짐작: 본문 수의 결합 중 27-3만 {ans}와 같음(근거 없는 뺄셈) — 본문 수 자체(27, 6, 3, 2) · 극점(6, 20) · 꼭짓점(13) · 합(26)은 모두 정답 아님')
# ② 범위 논법: 접선 분석 없이 얻는 한계(극점 · 근 · f'≥-147)로는 24가 나오지 않음
bounds = {'극점': 20, '근': 27, '꼭짓점': 13, "f'(k)=147의 큰 근": max(sp.solve(sp.Eq(fp.subs(x, k), 147), k)), "f'(k)=3·147의 큰 근": max(sp.solve(sp.Eq(fp.subs(x, k), 441), k))}
check(all(v != ans for v in bounds.values()), f'② 범위 논법: 손쉬운 한계 {bounds} ≠ {ans}')
# ③ 구간 끝 일치: 정답이 본문에 적힌 수 · 조건의 경계와 같지 않음
nums = {sp.Integer(n) for n in re.findall(r'\d+', re.sub(r'\\\(|\\\)', ' ', full))}
check(ans not in nums and ans not in (P, A, 0), f'③ 구간 끝 일치: 본문 수 {sorted(nums)}에 정답 없음')
# ④ 선지 소거: x축 접선(k=20)을 알아도 넷이 남고, 홀짝 · 부호 · 정수성으로 지워지는 선지 없음
left = [v for v in ch if v >= 20]
check(len(left) == 4 and all(v % 2 == 0 for v in ch) and all(v > 13 for v in ch), f'④ 선지 소거: k=20이 된다는 것만으로는 {left} 넷이 남음')
# ⑤ 선지 역대입: 각 선지를 k에 넣은 삼차방정식의 실근 개수
cnt = {int(v): nreal(3 * f + x * fp.subs(x, v)) for v in ch}
check(cnt == {18: 1, 20: 2, 22: 3, 24: 2, 26: 1}, f'⑤ 역대입: 실근 개수 {cnt} — 20과 24가 함께 남음(작은 쪽부터 넣어 20에서 멈추면 오답)')
rat26 = sp.roots(sp.Poly(3 * f + x * fp.subs(x, 26), x), filter='Q')
check(rat26 == {}, '   k=26의 삼차방정식은 유리근이 없어 인수분해로 개수를 셀 수 없음(26을 지우려면 그래프 판정이 필요)')
# ⑥ 첫 갈래: 가장 먼저 보이는 접선(x축)만으로는 20
check(max(KS[0]) == 20 != ans and max(KS[0]) in ch, '⑥ 첫 갈래(x축 접선) → 20 (선지 ②), 정답 아님')
# 판단 둘이 다 일함
check(max(KS[0]) != ans and max(T) != ans and ans in KS[-72] and ans not in T, 'J1(접선 셋) 없이는 20, J2(k≠접점) 없이는 18 — 정답은 기울기가 음수인 접선에서, 접점이 아닌 값')
check(R(3087, 4) > 49 and 3 * 49 == 147, 'J2: 셋째 접선은 기울기 > 49라 f\'(k)=-3m < -147 (값 계산 없이 탈락)')

# ---------- (6) 조건 빼 보기
# (가) 없음: f(6)=0뿐 → 예: f=(x-6)x^2, f=(x-6)(x-1)(x+1)
alt = [ksolve(sp.expand(g)) for g in ((x - 6) * x**2, (x - 6)**2 * (x - 3))]
check(all(max(s) != ans for s in alt if s) , f'ABLATION 17 (가): 필요(없으면 f가 정해지지 않음, 예 최댓값 {[max(s) if s else None for s in alt]})')
# (나) 없음: f=(x-27)(x-a)^2, a 자유
vals = {av: max(ksolve(sp.expand((x - P) * (x - av)**2))) for av in (0, 3, 6, -6)}
check(len(set(vals.values())) > 1 and vals[6] == ans, f'ABLATION 17 (나): 필요(없으면 a에 따라 최댓값 {vals})')
# 방정식의 계수 3 · 부호
v1, v2 = max(ksolve(f, 1)), max(ksolve(f, -1))
check(v1 != ans and v2 != ans, f'ABLATION 17 방정식의 계수: 필요(f(x)-xf\'(k)=0이면 {v1}, f(x)+xf\'(k)=0이면 {v2})')
# '서로 다른 실근의 개수가 2' → 3이면 구간이라 최댓값 없음
check(direct[sp.Integer(21)] == 3 and direct[sp.Integer(23)] == 3, "ABLATION 17 '개수가 2': 필요(3이면 2<k<6, 20<k<24라 최댓값이 없음)")
# 최고차항의 계수 1: 방정식이 f의 상수배에 대해 그대로
cc = sp.Symbol('cc', positive=True)
check(sp.simplify((3 * cc * f + x * (cc * fp).subs(x, k)) / cc - (3 * f + x * fp.subs(x, k))) == 0, 'ABLATION 17 최고차항의 계수 1: 군더더기(답 그대로) — 원문 글자 그대로 둠(원문에서도 같음), 함수를 하나로 정하는 구실')
check(all(((xv - P) * (-f).subs(x, xv)) <= 0 for xv in (0, 10, 30)), '   음의 상수배는 (가)에 어긋남')

# ---------- (7) 가까운 문항 대조 · 원문 재현
check(sp.gcd(sp.Poly(3 * f + x * fp.subs(x, k), x), sp.Poly(x, x)) == 1, '원문 · N제 189–194의 핵심 식 x(x^2-px-c)=0이 나오지 않음(x로 묶이지 않음)')
check((P, A) not in [(4, 0), (5, 0), (9, 0), (18, 0), (2, 0), (6, 0), (3, 0)], '인쇄된 N제 189(5) · 190(4) · 10회(9) · 10.5회(18) · LIVE(2, 6, 3)와 수치가 다름')
check('개수는' not in full and "(x-k" not in full, '10회 · 13회 17번(정수 k의 개수, k의 개수 조건)과 묻는 값이 다름')
fo = x**2 * (x - 4)
ko = ksolve(fo, 1)
check(ko == {0, R(8, 3), R(2, 3), 2} and sum(ko) == R(16, 3) and F.I['M32'][2] == '19' and 16 + 3 == 19, f'원문 M32: k={sorted(ko)}, 합 16/3, p+q=19')
check(sum(ksolve(x**2 * (x - 5), 1)) == R(20, 3), 'N제 189 재현(합 20/3)과 다름')

print('ALL OK' if ok else 'FAILED')
