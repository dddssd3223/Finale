# -*- coding: utf-8 -*-
# 29회 17번 후보 K2 (M48 변형) 검증 · author='claude'
# 정답 · 조건별 후보 전수 · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 원문 M48 재현
import os, sys, re, itertools
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K2.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
t = sp.symbols('t', real=True)
m = sp.symbols('m', positive=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


CQ, T0 = 5, 3            # 본문: 점 Q의 속도, 점 P가 처음으로 방향을 바꾸는 시각

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K2' and IT['key'] == 'M48' and IT['level'] == '최상' and IT['ans'] == 5, 'cand K2 · key M48 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'중근|m=|갈래|근의 순서|앞지르', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '교점', r'\int', '|', '넓이', '접선', '최솟값', '최댓값', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '구간', '거리', '극대', '극소'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check('x_1=t^3+at^2+bt' in full and 'x_2=5t' in full and r'\(t=3\)' in full and r'횟수는 \(1\)' in full and r'횟수는 \(2\)' in full, '본문 수치 대조')


# ---------- 횟수 세기 (정확한 유리수 계산): 이차식 t^2+pt+q, 3t^2+2pt+q의 서로 다른 양의 실근 개수
def npos(A, B, C):
    """A t^2 + B t + C = 0 (A>0)의 서로 다른 양의 실근 개수"""
    D = B * B - 4 * A * C
    if D < 0: return 0
    if D == 0: return 1 if -B > 0 else 0
    s, pr = -B / A, C / A          # 합, 곱
    if pr < 0: return 1
    if pr == 0: return 1 if s > 0 else 0
    return 2 if s > 0 else 0


def counts(p, q):                  # D(t)=t(t^2+pt+q): (만나는 횟수, 속도가 같아지는 횟수)
    return npos(1, p, q), npos(3, 2 * p, q)


# (가)(나) 전수: p=a, q=b-5의 유리수 격자 + 포물선 q=p^2/4 위의 점 + 축 위의 점
grid = [(R(i, 4), R(j, 4)) for i in range(-60, 61) for j in range(-80, 161)]
grid += [(-2 * R(i, 6), R(i, 6)**2) for i in range(-30, 61)]
hit = [(p, q) for p, q in grid if counts(p, q) == (1, 2)]
check(len(hit) > 20 and all(p < 0 and 4 * q == p * p for p, q in hit), f'(가)(나) ⇔ D=t(t-m)^2, m>0: 격자 {len(grid)}점 중 맞는 {len(hit)}점이 모두 q=p^2/4, p<0 위')
check(all(counts(-2 * mm, mm * mm) == (1, 2) for mm in [R(i, 7) for i in range(1, 80)]), '거꾸로: 모든 m>0에서 D=t(t-m)^2은 (가)(나)를 만족')
onlyA = [(p, q) for p, q in grid if counts(p, q)[0] == 1]
B = [(p, q) for p, q in onlyA if 4 * q != p * p]
check(len(B) > 100 and all(q < 0 or (q == 0 and p < 0) for p, q in B) and all(counts(p, q)[1] == 1 for p, q in B), f'(가)만: 스쳐 지나가는 갈래(다른 근 r≤0) {len(B)}점이 남고, 그 갈래는 속도가 같아지는 횟수가 모두 1 → (나)가 버림')
onlyN = [(p, q) for p, q in grid if counts(p, q)[1] == 2]
check(len({counts(p, q)[0] for p, q in onlyN}) == 3, '(나)만: 만나는 횟수가 0 · 1 · 2인 것이 모두 있음 → (가)가 필요')

# ---------- (다): v1 = D' + 5
D = t * (t - m)**2
v1 = sp.expand(sp.diff(D, t) + CQ)
check(sp.expand(v1 - (3 * t**2 - 4 * m * t + m**2 + 5)) == 0 and sp.factor(sp.diff(D, t)) == (t - m) * (3 * t - m) or sp.expand(sp.diff(D, t) - (t - m) * (3 * t - m)) == 0, "D'=(t-m)(3t-m), v1=3t^2-4mt+m^2+5")
ms = sorted(sp.solve(sp.Eq(v1.subs(t, T0), 0), m))
check(ms == [4, 8], f'v1(3)=0 → m={ms}')


def turns(mm):                     # 점 P가 방향을 바꾸는 시각(부호가 바뀌는 양의 근)
    rs = sorted(r for r, mult in sp.roots(v1.subs(m, mm), t).items() if r.is_real and r > 0 and mult % 2 == 1)
    return rs


tr = {mm: turns(mm) for mm in ms}
check(tr[4] == [R(7, 3), 3] and tr[8] == [3, R(23, 3)], f'방향을 바꾸는 시각: m=4 {tr[4]}, m=8 {tr[8]}')
good = [mm for mm in ms if tr[mm] and tr[mm][0] == T0]
check(good == [8], "'처음으로' → m=8만 남음 (m=4는 t=3이 두 번째)")
M = good[0]
x1 = sp.expand(D.subs(m, M) + CQ * t)
check(x1 == t**3 - 16 * t**2 + 69 * t, f'x1={x1} (a=-16, b=69)')
check(counts(-16, 69 - CQ) == (1, 2), '정해진 함수가 (가)(나)를 만족')
vv = sp.diff(x1, t)
neg = sp.solve_univariate_inequality(vv < 0, t, relational=False).intersect(sp.Interval(0, sp.oo))
check(neg == sp.Interval.open(3, R(23, 3)), f'서로 반대 방향(v1<0, 점 Q의 속도 5>0): {neg}')
ans = neg.end - neg.start
check(ans == R(14, 3), f'β-α={ans}')
check(vv.subs(t, 0) > 0 and vv.subs(t, 1) > 0, '0≤t<3에서 v1>0')


# ---------- 선지
def val(c):
    c = re.sub(r'\s', '', c)
    mt = re.fullmatch(r'\\dfrac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(mt[1]), int(mt[2])) if mt else R(c)


ch = [val(c) for c in IT['choices']]
check(ch == [R(2, 3), R(5, 3), R(8, 3), R(11, 3), R(14, 3)] and {ch[i + 1] - ch[i] for i in range(4)} == {1}, f'선지 오름차순 공차 1 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ⑤ = 14/3')
check(ans not in (1, 2, 3, 5), '정답 ≠ 본문 수')
check(all(s in IT['sol'] for s in ('m^2-12m+32=0', '(3t-7)(t-3)', '(t-3)(3t-23)', r'\dfrac{14}3', 't(t-m)^2')), 'sol의 식 대조')

# ---------- 오답 경로 · 짐작 값 ≠ 정답 (같으면 실패)
guess = {}
guess['첫 갈래(작은 근 m=4)'] = tr[4][1] - tr[4][0]
guess['정수 짐작(m=1,2,…에서 처음 맞는 값)'] = next(turns(k)[1] - turns(k)[0] for k in range(1, 20) if v1.subs({m: k, t: T0}) == 0)
guess["m=4, D'<0인 동안"] = 4 - R(4, 3)
guess["m=8, D'<0인 동안"] = 8 - R(8, 3)
guess['m=8, 처음 속도가 같아지는 시각 m/3'] = R(8, 3)
d9 = sp.roots(v1.subs(m, 9), t)
guess['일치 짐작(t=3에 속도가 같아짐, m=9)'] = max(d9) - min(d9)
dq = sorted(sp.solve(sp.diff(D, t).subs(t, T0), m))
check(dq == [3, 9], "Q의 속도를 빼면 m=3, 9")
guess["Q의 속도를 뺌(v1=D', m=9)"] = 9 - 3
guess['두 번째로 방향을 바꾸는 시각 그대로'] = R(23, 3)
check(v1.subs({m: 3, t: T0}) == 5, "일치 짐작(t=3에 만남, m=3): v1(3)=5≠0이라 모순(값 없음)")
for nm, g in guess.items():
    g = sp.nsimplify(g)
    check(sp.simplify(g - ans) != 0, f'짐작 [{nm}] 값 {g} ≠ 정답 {ans}')
    inch = any(sp.simplify(g - c) == 0 for c in ch)
    far = abs(sp.N(g - ans)) > 0.5
    check(inch or far, f'    그 값은 {"선지에 있음" if inch else "선지 밖 · 정답 선지와 " + str(round(float(abs(sp.N(g - ans))), 2)) + " 떨어짐(공차의 절반 초과)"}')
wr = [val(w) for w in IT['wrongs']]
check(wr == [R(2, 3), R(8, 3)] and all(w in ch for w in wr) and guess['첫 갈래(작은 근 m=4)'] == R(2, 3) and guess["m=4, D'<0인 동안"] == R(8, 3), '실제 경로 오답 둘(① 2/3, ③ 8/3)이 선지에 있음')

# ---------- 조건 빼 보기 (ABLATION 17)
print('ABLATION 17')
r = sp.symbols('r', real=True)
DB = t * (t - m) * (t - r)                       # (나)를 뺌: 스쳐 지나가는 갈래 D=t(t-m)(t-r), r≤0
vB = sp.diff(DB, t) + CQ
vals = []
for rv in (0, R(-1, 2), -1, -2, -5):
    for mv in sp.solve(sp.Eq(vB.subs({r: rv, t: T0}), 0), m):
        if not (mv.is_real and mv > 0) or counts(-(mv + rv), mv * rv)[0] != 1: continue
        w = sp.expand(vB.subs({r: rv, m: mv}))
        rs = sorted(z for z, mu in sp.roots(w, t).items() if z.is_real and z > 0 and mu % 2 == 1)
        if rs and rs[0] == T0:
            ng = sp.solve_univariate_inequality(w < 0, t, relational=False).intersect(sp.Interval.open(0, sp.oo))
            vals.append((rv, mv, ng, ng.measure))
check(len(vals) >= 2 and all(v[3] == 3 and v[2] == sp.Interval.open(0, 3) for v in vals), f'(나)를 뺌: 스쳐 지나가는 갈래 {[(v[0], v[1]) for v in vals]}도 (가)(다)에 맞고 그때는 0<t<3 동안 반대 방향(값 3) → 값이 둘(3, 14/3)')
guess['(나)를 안 쓴 갈래(스쳐 지나감)'] = 3
check(3 not in ch and abs(3 - ans) > R(1, 2), '    그 값 3은 선지 밖 · 정답 선지와 5/3 떨어짐')
p_, q_ = sp.symbols('p_ q_', real=True)
fam = []
for pv in (R(-12), R(-14), R(-16)):              # (가)를 뺌: v1(3)=0만으로 q가 p마다 하나씩
    qv = sp.solve(sp.Eq(27 + 6 * pv + q_ + CQ, 0), q_)[0]
    if counts(pv, qv)[1] == 2: fam.append((pv, qv, counts(pv, qv)[0]))
check(len(fam) >= 2, f'(가)를 뺌: (나)와 v1(3)=0에 맞는 (a, b-5)가 여럿 {fam} → 정해지지 않음')
check(len(ms) == 2 and guess['첫 갈래(작은 근 m=4)'] != ans, "(다)에서 '처음으로'를 뺌: m=4(값 2/3)도 맞아 값이 둘")
s_ = sp.symbols('s_', positive=True)
check(sp.sqrt(T0**2 - CQ) == 2 and 2 > R(T0, 2), "수치: m=2·3±2, 2>3/2라 작은 쪽 m=4에서 t=3이 두 번째 근(같으면 중근, 작으면 두 값 모두 맞음)")

# ---------- 우회로 여섯
print('우회로')
check(guess['정수 짐작(m=1,2,…에서 처음 맞는 값)'] == R(2, 3), '① 정수 짐작 → 2/3 (오답 ①)')
check(all(c > 0 for c in ch), '② 범위 논법: 다섯 모두 양수라 범위로 지워지지 않음')
check(sp.simplify(guess['일치 짐작(t=3에 속도가 같아짐, m=9)'] - 2 * sp.sqrt(66) / 3) == 0, '③ 일치 짐작: m=3은 모순, m=9는 2√66/3(선지 밖)')
check(len({c.q for c in ch}) == 1, '④ 선지 소거: 다섯 모두 분모 3인 양수')
check(tr[4][1] - tr[4][0] != tr[8][1] - tr[8][0], '⑤ 역대입: 차 하나로는 m이 정해지지 않고 m의 방정식을 세워야 함')
check(guess['첫 갈래(작은 근 m=4)'] in ch and guess['첫 갈래(작은 근 m=4)'] != ans, '⑥ 첫 갈래 → 2/3 (오답 ①)')

# ---------- 원문 M48 재현
src = F.I['M48']
tt = [z for z in sp.solve(sp.Eq(sp.diff(t**3 - 2 * t**2 + 3 * t, t), sp.diff(t**2 + 12 * t, t)), t) if z >= 0]
check(tt == [3] and abs((t**3 - 2 * t**2 + 3 * t - t**2 - 12 * t).subs(t, 3)) == 27 and src[2] == '27', '원문 M48 재현: t=3, 거리 27')
plain = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자 (90% 이상)')
dstep = (0.5 + 0.5 + 1 + 1 + 3) / 7
check(dstep >= 0.78 and '6/7' in IT['note'], f'd_step {dstep:.2f} (6/7)')
print('ALL OK' if ok else 'FAILED')
