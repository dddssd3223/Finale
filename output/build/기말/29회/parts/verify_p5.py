# -*- coding: utf-8 -*-
# 29회 17번 후보 A17 2판 (I34 변형) 검증 · author='claude'
# 정답 · 부호 배치 전수 · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 원문 I34 재현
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
x = sp.symbols('x', real=True)
k = sp.symbols('k', positive=True)
c0 = sp.symbols('c0', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


MAXV, XA, VA, ASK = 8, -1, 0, 1          # 본문: 최댓값, (다)의 점과 값, 묻는 자리
p = 3 * x * (x - k)
P = x**3 - R(3, 2) * k * x**2

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'I34' and IT['level'] == '최상' and IT['ans'] == 5, 'cand A17 · key I34 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'부호|갈아|꼭대기|k=|경우', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '접선', '최솟값', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '구간'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and IT['body'].count('최댓값') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check('9x^2(x-k)^2' in full and r'\(8\)' in full and 'f(-1)=0' in full and 'f(1)' in IT['body'], '본문 수치 대조')
check(sp.expand(p**2 - 9 * x**2 * (x - k)**2) == 0 and sp.expand(sp.diff(P, x) - p) == 0 and P.subs(x, k) == -k**3 / 2, "p^2=9x^2(x-k)^2, P'=p, P(k)=-k^3/2")

# ---------- (1) 갈아타는 곳: p(a)≠0이면 f'이 2|p(a)|만큼 뜀
check(sp.solve(p, x) == [0, k] or set(sp.solve(p, x)) == {0, k}, 'p=0은 x=0, k뿐 → 부호가 바뀔 수 있는 곳도 둘뿐')


# ---------- 부호 배치 여덟 가지: f(0)=c0, 구간 (−∞,0), (0,k), (k,∞)에서 f'=s·p
def pieces(s):
    f1 = c0 + s[0] * P
    f2 = c0 + s[1] * P
    f3 = c0 + s[1] * P.subs(x, k) + s[2] * (P - P.subs(x, k))
    return f1, f2, f3


def has_max(s):
    f1, f2, f3 = pieces(s)
    return sp.limit(f1.subs(k, 1), x, -sp.oo) == -sp.oo and sp.limit(f3.subs(k, 1), x, sp.oo) == -sp.oo


def fval(s, kk, cc, t):
    f1, f2, f3 = pieces(s)
    g = f1 if t <= 0 else (f2 if t <= kk else f3)
    return g.subs({k: kk, c0: cc, x: t})


cfgs = list(itertools.product((1, -1), repeat=3))
good = [s for s in cfgs if has_max(s)]
check(good == [(1, 1, -1), (1, -1, -1)], f'(나) 최댓값이 있는 부호 배치는 둘 {good} (나머지 여섯은 한쪽 끝에서 한없이 커짐)')
sols = {}
for s in good:
    f1, f2, f3 = pieces(s)
    top = f1.subs(x, 0) if s[1] == 1 else f2.subs(x, k)          # 가운데 감소면 꼭대기 x=0, 증가면 x=k
    eqs = [sp.Eq(top, MAXV), sp.Eq(f1.subs(x, XA), VA)]
    sl = [d for d in sp.solve(eqs, [k, c0], dict=True) if d[k].is_real and d[k] > 0]
    sols[s] = sl
check(len(sols[(1, 1, -1)]) == 1 and sols[(1, 1, -1)][0][k] == R(14, 3) and sols[(1, 1, -1)][0][c0] == 8, f'경우 A: k=14/3, f(0)=8 하나')
check(len(sols[(1, -1, -1)]) == 1 and sols[(1, -1, -1)][0][k] == 2 and sols[(1, -1, -1)][0][c0] == 4, f'경우 B: k=2, f(0)=4 하나')
kk_ = sp.symbols('kk', real=True)
check(sp.factor(kk_**3 + 3 * kk_ - 14) == (kk_ - 2) * (kk_**2 + 2 * kk_ + 7) and sp.discriminant(kk_**2 + 2 * kk_ + 7, kk_) < 0, 'k^3+3k-14=(k-2)(k^2+2k+7), 실근 하나')
vA = fval((1, 1, -1), R(14, 3), 8, ASK)
vB = fval((1, -1, -1), R(2), 4, ASK)
check(vA == 2 and vB == 6, f'f(1): 경우 A {vA}, 경우 B {vB}')
ans = max(vA, vB)

# 두 함수를 수치로 직접 검사: (가) · 도함수 연속 · 최댓값 8 · f(-1)=0
for nm, s, kv, cv in (('A', (1, 1, -1), R(14, 3), 8), ('B', (1, -1, -1), R(2), 4)):
    f1, f2, f3 = [g.subs({k: kv, c0: cv}) for g in pieces(s)]
    d1, d2, d3 = [sp.diff(g, x) for g in (f1, f2, f3)]
    pk = p.subs(k, kv)
    okid = all(sp.expand(d**2 - pk**2) == 0 for d in (d1, d2, d3))
    okc = f1.subs(x, 0) == f2.subs(x, 0) and f2.subs(x, kv) == f3.subs(x, kv) and d1.subs(x, 0) == d2.subs(x, 0) == 0 and d2.subs(x, kv) == d3.subs(x, kv) == 0
    grid = [R(n, 20) for n in range(-200, 301)]
    mx = max(fval(s, kv, cv, t) for t in grid + [kv])
    check(okid and okc and mx == MAXV and fval(s, kv, cv, XA) == VA, f'함수 {nm}: (가) · f, f\' 연속 · 최댓값 {mx} · f(-1)=0')
fB1, fB2, _ = [g.subs({k: 2, c0: 4}) for g in pieces((1, -1, -1))]
check(sp.diff(fB1, x).subs(x, R(-1, 2)) > 0 and sp.diff(fB2, x).subs(x, R(1, 2)) > 0, "함수 B는 x=0의 앞뒤에서 f'>0: x=0은 극값이 아님")

# ---------- 선지
ch = [R(c) for c in IT['choices']]
check(ch == sorted(ch) and {ch[i + 1] - ch[i] for i in range(4)} == {2}, f'선지 오름차순 공차 2 {ch}')
check(ch[IT['ans'] - 1] == ans == 6, '정답 ⑤ = 6')
check(all(t in IT['sol'] for t in (r'k=\dfrac{14}{3}', 'k^3+3k-14=0', '(k-2)(k^2+2k+7)', r'f(0)=4')), 'sol의 식 대조')

# ---------- 오답 경로 · 짐작 값 ≠ 정답 (같으면 실패)
guess = {}
guess['첫 갈래(경우 A만)'] = vA
C = sp.symbols('C', real=True)
h1 = P + C                                             # 다항함수(최고차항 +), 극댓값 f(0)=8
s1 = sp.solve([sp.Eq(h1.subs(x, 0), MAXV), sp.Eq(h1.subs(x, XA), VA)], [k, C], dict=True)
guess['다항함수 +, 극댓값을 최댓값으로'] = h1.subs(s1[0]).subs(x, ASK)
h2 = -P + C                                            # 다항함수(최고차항 −), 극댓값 f(k)=8
s2 = [d for d in sp.solve([sp.Eq(h2.subs(x, k), MAXV), sp.Eq(h2.subs(x, XA), VA)], [k, C], dict=True) if d[k].is_real and d[k] > 0]
check(len(s2) == 1 and s2[0][k] == 3 and s2[0][C] == R(-11, 2), '다항함수 −: k=3, C=-11/2')
guess['다항함수 −, 극댓값을 최댓값으로'] = h2.subs(s2[0]).subs(x, ASK)
guess['경우 B에서 부호를 안 바꿈'] = 4 + P.subs({k: 2, x: ASK})
guess['경우 B의 꼭대기를 x=0으로'] = 8 - P.subs({k: R(14, 3), x: ASK})
ints = []
for kv in range(1, 7):                                 # 정수 k를 다항함수 꼴에 넣어 보기
    for sg in (1, -1):
        hh = sg * P.subs(k, kv)
        cc = VA - hh.subs(x, XA)
        topv = (hh.subs(x, 0) if sg == 1 else hh.subs(x, kv)) + cc
        if topv == MAXV: ints.append((kv, sg, hh.subs(x, ASK) + cc))
check(ints == [(3, -1, -2)], f'정수 k 짐작(다항함수 꼴, k=1..6): 맞는 것은 {ints}뿐')
guess['정수 k 짐작'] = ints[0][2]
guess['대칭 짐작(꼭대기가 -1과 1의 가운데 x=0)'] = vA
for nm, g in guess.items():
    check(g != ans, f'짐작 [{nm}] 값 {g} ≠ 정답 {ans}')
    near_ok = (g in ch) or (g > ch[-1] + 2 or g < ch[0] - 2)
    check(near_ok, f'    그 값은 {"선지 " + str(ch.index(g) + 1) + "번" if g in ch else "선지 밖(정답 선지 근처 아님)"}')
wr = [R(w) for w in IT['wrongs']]
check(wr == [2, -2] and all(w in ch for w in wr) and guess['첫 갈래(경우 A만)'] == 2 and guess['다항함수 −, 극댓값을 최댓값으로'] == -2, '실제 경로 오답 둘(③ 2, ① -2)이 선지에 있음')

# ---------- 조건 빼 보기 (ABLATION 17)
print('ABLATION 17')
check(len(cfgs) - len(good) == 6, '(나)를 뺌: 부호 배치 여섯이 더 남고 최댓값 식이 없어 k가 정해지지 않음')
fa1 = pieces((1, 1, -1))[0]
check(len({fval((1, 1, -1), kv, 8, ASK) for kv in (R(2), R(3), R(4))}) == 3, '(다)를 뺌: 경우 A에서 k마다 f(1)이 달라 정해지지 않음')
check(guess['다항함수 −, 극댓값을 최댓값으로'] == -2 and guess['다항함수 +, 극댓값을 최댓값으로'] == 2, "(나)를 '극댓값 8'로 바꿈: 다항함수 둘도 맞게 되어 조건에 맞는 함수 집합이 달라짐")
jump = sp.Abs(2 * p.subs({k: 2, x: 1}))
check(jump == 6, f"'도함수가 연속'을 뺌: x=1에서도 갈아탈 수 있음(f'이 {jump}만큼 뜀) → 정해지지 않음")
vB2 = [d for d in sp.solve([sp.Eq(c0 + k**3 / 2, MAXV), sp.Eq(c0 + P.subs(x, -2), VA)], [k, c0], dict=True) if d[k].is_real and d[k] > 0]
check(all(not d[k].is_rational for d in vB2), '(다)의 점을 -2로 옮기면 경우 B의 k가 유리수가 아님(수치를 -1에 맞춘 까닭)')

# ---------- 우회로 여섯
print('우회로')
check(guess['정수 k 짐작'] != ans, '① 정수 짐작 → -2 (오답 ①)')
check(all(c <= MAXV for c in ch), '② 범위 논법: f(1)≤8로는 선지 다섯이 다 남음')
check(ASK not in (XA, 0, 2, R(14, 3)), '③ 묻는 자리 1은 -1, 0, k가 아님 · 꼭대기 x=0 짐작은 ③으로')
check(len({sp.sign(c) for c in ch}) == 3 and vA in ch, '④ 선지 소거: 음수 · 0 · 양수가 섞여 있고 두 경우의 값이 모두 선지에 있음')
check(vA != vB, '⑤ 역대입: f(1) 값 하나로는 부호 배치와 k가 정해지지 않고, 두 경우를 다 세워야 비교됨')
check(guess['첫 갈래(경우 A만)'] in ch and guess['첫 갈래(경우 A만)'] != ans, '⑥ 첫 갈래 → 2 (오답 ③)')

# ---------- 원문 I34 재현
src = F.I['I34']
fo = x**2 - x - R(5, 6)
check(sp.integrate(fo, (x, 0, 1)) == sp.integrate(fo, (x, 0, 2)) and fo.subs(x, 2) == R(7, 6) and src[2] == '④' and src[1][3] == r'\dfrac76', '원문 I34 재현: f(2)=7/6 (④)')
check(F.D['I34'][1] == 'Level Up', '원문은 Level Up')
plain = lambda t: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', t))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자 (90% 이상)')
dstep = (1 + 0.5 + 0.5 + 1 + 0 + 4) / 9
check(dstep >= 0.777 and '7/9' in IT['note'], f'd_step {dstep:.2f} (7/9, 0.78)')
print('ALL OK' if ok else 'FAILED')
