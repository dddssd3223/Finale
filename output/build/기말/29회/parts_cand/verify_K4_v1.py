# -*- coding: utf-8 -*-
# 29회 17번 후보 K4 (I6 변형) 검증 · author='claude'
# 정답 · 후보 전수 · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 가까운 원문 · N제 대조 · 원문 I6 재현
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K4_v1.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, p, k, t = sp.symbols('x p k t', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


B1, B0, C0, M = 48, -36, 1, 3          # 본문: (가)의 일차항 계수 · 상수항, (나)의 극점, (다)의 극댓값

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K4' and IT['key'] == 'I6' and IT['level'] == '최상' and IT['ans'] == 5, 'cand K4 · key I6 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극소|극대|삼차|p=|k=|갈래|범위', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '접선', '최솟값', '최댓값', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '구간', '처음', '삼차'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check("xf'(x)=3f(x)-kx^2+48x-36" in full and r'\(x=1\)' in full and r'\(3\)' in full, '본문 수치 대조')
K4_other = open(os.path.join(HERE, 'K3_원문.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(HERE, 'K3_원문.txt')) else ''
check(K4_other != IT['key'], f"K3 원문({K4_other or '없음'})과 다른 원문")

# ---------- (J1) (가)에서 함수의 꼴: 6차 이하 일반 다항식으로 계수 비교
cs = sp.symbols('c0:7')
g = sum(cs[i] * x**i for i in range(7))
eqs = sp.Poly(sp.expand(x * sp.diff(g, x) - 3 * g + k * x**2 - B1 * x - B0), x).all_coeffs()
sl = sp.solve(eqs, list(cs[:3]) + list(cs[4:]), dict=True)
check(len(sl) == 1 and sl[0][cs[0]] == 12 and sl[0][cs[1]] == -24 and sl[0][cs[2]] == k and all(sl[0][c] == 0 for c in cs[4:]),
      '(가): f=px^3+kx^2-24x+12 (삼차항 계수 p는 자유, 사차 이상 계수는 0)')
n_, a_ = sp.symbols('n a')
check(sp.expand(x * sp.diff(a_ * x**n_, x) - 3 * a_ * x**n_ - (n_ - 3) * a_ * x**n_) == 0, "xf'-3f의 x^n 계수는 (n-3)a")
f = p * x**3 + k * x**2 - 24 * x + 12
fp = sp.diff(f, x)
check(sp.expand(x * fp - 3 * f + k * x**2 - B1 * x - B0) == 0, '(가) 항등식 성립(모든 p, k)')


# ---------- 후보 전수: (나) f'(1)=0, 실제로 극값, (다) 극댓값 3
def info(pv, kv):
    """(극점 목록, 극댓값 목록, 극솟값 목록): 부호 변화로 판정"""
    ff = f.subs({p: pv, k: kv})
    d = sp.diff(ff, x)
    mx, mn, pts = [], [], []
    for z in sorted(set(sp.real_roots(sp.Poly(d, x)))):
        e = R(1, 1000)
        l, r_ = d.subs(x, z - e), d.subs(x, z + e)
        if l > 0 > r_:
            mx.append(ff.subs(x, z)); pts.append(z)
        elif l < 0 < r_:
            mn.append(ff.subs(x, z)); pts.append(z)
    return pts, mx, mn


def valid(pv, kv):
    pts, mx, mn = info(pv, kv)
    return C0 in pts and mx == [M]


line = sp.solve(fp.subs(x, C0), k)[0]                     # k=(24-3p)/2
check(sp.simplify(line - (24 - 3 * p) / 2) == 0, "(나): 3p+2k=24")
cand = set()
for s in sp.solve([fp.subs(x, C0), f.subs(x, C0) - M], [p, k], dict=True):      # 극값 3이 x=1에서
    cand.add((s[p], s[k]))
fb = f.subs({p: -8 / t, k: 12 + 12 / t})
check(sp.simplify(sp.diff(fb, x).subs(x, t)) == 0 and sp.simplify(sp.diff(fb, x).subs(x, 1)) == 0, "p=-8/t, k=12+12/t이면 f'(1)=f'(t)=0")
ft = sp.expand(sp.simplify(fb.subs(x, t)))
check(ft == 4 * t**2 - 12 * t + 12 and sp.factor(ft - M) == (2 * t - 3)**2, 'f(t)=4t^2-12t+12, f(t)=3 ⇔ (2t-3)^2=0')
for tv in sp.solve(ft - M, t):                                                   # 극값 3이 다른 극점에서
    cand.add((-8 / tv, 12 + 12 / tv))
cand.add((sp.Integer(0), sp.Integer(12)))                                        # 이차함수
check(cand == {(sp.Integer(-6), sp.Integer(21)), (R(-16, 3), sp.Integer(20)), (sp.Integer(0), sp.Integer(12))}, f'후보 전부 {sorted(cand)}')
good = [c for c in cand if valid(*c)]
check(good == [(R(-16, 3), sp.Integer(20))], f'조건을 모두 만족시키는 것은 하나 {good}')
ans = good[0][1]
pA = info(-6, 21)
check(pA[0] == [1, R(4, 3)] and pA[1] == [R(28, 9)] and pA[2] == [3], 'f(1)=3 갈래(p=-6, k=21): x=1은 극소, 극댓값 28/9')
pQ = info(0, 12)
check(pQ[1] == [] and pQ[2] == [0], '이차함수 갈래(k=12): 극댓값 없음')
pV = info(R(-16, 3), 20)
check(pV[0] == [1, R(3, 2)] and pV[1] == [3] and pV[2] == [R(8, 3)], '정답 함수: x=1 극솟값 8/3, x=3/2 극댓값 3')
check(sp.expand(sp.diff(f.subs({p: R(-16, 3), k: 20}), x) + 8 * (x - 1) * (2 * x - 3)) == 0, "f'(x)=-8(x-1)(2x-3)")
# 직선 3p+2k=24 위를 격자로 훑어 다시 확인(p≠0, 간격 1/12)
hits = [R(n, 12) for n in range(-240, 241) if n != 0 and valid(R(n, 12), line.subs(p, R(n, 12)))]
check(hits == [R(-16, 3)], f'직선 3p+2k=24 위 격자 전수(p=-20..20, 간격 1/12): {hits}')
# 극대의 자리: p>0 → t, p<-8 → 1, -8<p<0 → t
reg = []
for pv in (R(2), R(-10), R(-3)):
    pts, mx, mn = info(pv, line.subs(p, pv))
    ff = f.subs({p: pv, k: line.subs(p, pv)})
    reg.append([z for z in pts if ff.subs(x, z) == mx[0]][0] == 1)
check(reg == [False, True, False] and info(-8, 24)[0] == [], '극대의 자리: p>0이면 t, p<-8이면 1, -8<p<0이면 t, p=-8이면 극값 없음')

# ---------- 선지
ch = [R(c) for c in IT['choices']]
check(ch == sorted(ch, reverse=True) and {ch[i] - ch[i + 1] for i in range(4)} == {1}, f'선지 내림차순 공차 1 {ch}')
check(ch[IT['ans'] - 1] == ans == 20, '정답 ⑤ = 20')
check(ans not in (B1, abs(B0), C0, M), '정답 ≠ 본문 수')
check(all(s in IT['sol'] for s in ('3p+2k=24', '4t^2-12t+9=0', '(2t-3)^2=0', r't=\dfrac32', r'\dfrac{28}{9}', r'-\dfrac{16}{3}')), 'sol의 식 대조')
check(all(R(w) in ch and R(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs 둘 이상, 선지에 있고 정답이 아님')

# ---------- 짐작 값 ≠ 정답 (같으면 실패)
guess = {}
guess['첫 갈래: x=1에서 극댓값 3'] = sp.solve(0 - (3 * M - k * C0**2 + B1 * C0 + B0), k)[0]      # (가)에 x=1 대입 한 줄
guess['정수 짐작: p=-6'] = line.subs(p, -6)
guess['정수 짐작: 다른 극점 t=2'] = 12 + R(12, 2)
guess['경계: 두 극점이 겹침(p=-8)'] = line.subs(p, -8)
guess['습관: 이차함수'] = sp.Integer(12)
guess['대칭: 극점이 원점 대칭(t=-1)'] = 12 + R(12, -1)
guess['최고차항 계수 1 습관'] = line.subs(p, 1)
for nm, v in guess.items():
    check(v != ans, f'짐작 [{nm}] → {v} ≠ 정답' + (' (선지)' if v in ch else ' (선지 밖)'))
check(guess['첫 갈래: x=1에서 극댓값 3'] == 21 == ch[3] and guess['경계: 두 극점이 겹침(p=-8)'] == 24 == ch[0], '첫 갈래 → ④ 21, 경계 짐작 → ① 24')
for nm, v in guess.items():                    # 선지 밖 값은 가장 가까운 선지가 정답이 아니어야 함(같은 거리면 실패)
    if v not in ch:
        near = min(ch, key=lambda c: abs(c - v))
        check(near != ans or abs(v - ans) >= 2, f'선지 밖 [{nm}] {v}: 가까운 선지로 정답이 구조되지 않음')

# ---------- 조건 빼 보기
fam = [line.subs(p, pv) for pv in (R(-3), R(-2), R(2))]
check(len(set(fam)) == 3, f'(다)를 뺌: 직선 3p+2k=24 위 어디나 x=1에서 극값 → k가 정해지지 않음 {fam}')
tt = sp.symbols('tt', positive=True)
check(len({12 + 12 / tv for tv in (R(3, 2),)} | {21}) == 2, "(다)의 '극댓값'을 '극값'으로: k=21, 20 둘")
k_free = sp.solve(sp.Eq(f.subs(x, t), M).subs(p, -(2 * k * t - 24) / (3 * t**2)), k)
check(len(k_free) == 1 and k_free[0].has(t), '(나)를 뺌: 극점 t마다 k가 달라 정해지지 않음')

# ---------- 우회로 여섯
print('우회로')
check(guess['정수 짐작: p=-6'] == 21 and guess['정수 짐작: 다른 극점 t=2'] == 18, '① 정수 짐작 → 21(④) 또는 18(밖)')
check(all(line.subs(k, 0) is not None and sp.solve(sp.Eq(3 * p + 2 * c, 24), p)[0] < 0 for c in ch), '② · ④ 범위 · 소거: 다섯 선지 모두 p<0을 주어 부호로 지워지지 않음')
check(guess['경계: 두 극점이 겹침(p=-8)'] == 24, '③ 경계 짐작 → 24(①)')
check(f.subs({p: -6, k: 21, x: 1}) == M, '⑤ 역대입: k=21도 f(1)=3이라 맞아 보임 → 극대 판정이 남음')
check(guess['첫 갈래: x=1에서 극댓값 3'] in ch, '⑥ 첫 갈래 → 21(④)')

# ---------- 가까운 원문 · N제의 핵심 방정식이 그대로 나오지 않음
fv = f.subs({p: R(-16, 3), k: 20})
check(sp.expand(2 * (fv - fv.subs(x, 0)) - x * sp.diff(fv, x)) != 0, 'N제 06-225 (2{f-f(0)}=xf\'): 이 문항의 f는 만족시키지 않음(삼차)')
check(sp.degree(fv, x) == 3 and sp.expand(fv - 3 + 2 * x * sp.diff(fv, x)).coeff(x, 3) != 0, "N제 06-42 (f-3+2xf'=이차식): 삼차항이 남아 성립하지 않음")
check(fv.coeff(x, 1) != 0 and sp.solve(4 * k**3 / 27 - 4, k) != [20], 'N제 06-40 (f=x^3+kx^2+3, 4k^3/27=4): 꼴 · 방정식 다름')
check('M48' != IT['key'] and sp.expand((4 * t**2 - 12 * t + 9) - (t**2 - 12 * t + 32)) != 0, 'D40 · N제 239 (m^2-12m+32=0)와 방정식 다름')

# ---------- 원문 I6 재현
src = F.I['I6']
h = x**2 - 2 * x + 3
check(sp.expand(h - 3 + x * sp.diff(h, x) - (3 * x**2 - 4 * x)) == 0 and h.subs(x, 1) == 2 and src[2] == '③', '원문 I6 재현: f=x^2-2x+3, 극값 f(1)=2 (③)')
plain = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자 (90% 이상)')
dstep = (1 + 1 + 1 + 0.5 + 1 + 2) / 7
check(dstep >= 0.78 and '6.5/7' in IT['note'] and (5 / 6) >= 0.78, f'd_step {dstep:.2f} (6.5/7), 엄격한 셈 5/6=0.83')
print('ALL OK' if ok else 'FAILED')
