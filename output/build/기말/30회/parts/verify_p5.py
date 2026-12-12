# -*- coding: utf-8 -*-
# 30회 17번 (I73 변형, 설계 K2, 2판) 검증 · author='claude' · 1판 검증은 parts_prev/verify_p5_v1.py
# 정답 · 후보 전수 · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 가까운 원문 · N제 대조 · 원문 I73 재현
import os, sys, re
import sympy as sp
from fractions import Fraction as Fr
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, k, a, s = sp.symbols('x k a s', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


LO, HI, X0, V, XQ = -3, 3, -1, -3, 3      # 본문: 정적분 구간, (나)의 점과 곱의 값, 묻는 점

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'I73' and IT['level'] == '최상' and IT['ans'] == 4, 'cand A17 · key I73 · level 최상 · 정답 ④')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'k=|a=|m=|갈래|기울기|상쇄|기함수|대칭', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '만나', '교점', '수직선', '|', '넓이', '접선', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '극한', '극값', '극대', '극소', '증가', '감소'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check('f(x)=x^3+ax' in full and r'\int_{-3}^{3}g(x)\,dx=0' in full and "g(-1)g'(-1)=-3" in full and '최솟값이 존재' in full and r'\(g(3)\)' in full, '본문 수치 대조')
check(full.count(r'\int') == 1 and 'x}' not in full.split(r'\int')[1][:12], '정적분은 고정 구간 하나(적분으로 정의된 함수 아님)')
p1 = os.path.join(HERE, '..', 'parts_cand', 'K1_원문.txt')
other = open(p1, encoding='utf-8').read() if os.path.exists(p1) else ''
check('I73' not in other, 'K1 원문과 다른 원문')

# ---------- (1) 이음 조건
f = x**3 + a * x
m = sp.diff(f, x).subs(x, k)
n = sp.expand(f.subs(x, k) - m * k)
L = m * x + n
check(m == 3 * k**2 + a and n == -2 * k**3, '이음 조건: m=3k^2+a, n=-2k^3')
check(sp.expand(f - L - (x - k)**2 * (x + 2 * k)) == 0, 'f-(mx+n)=(x-k)^2(x+2k)')

# ---------- (2) (가): 이음점 자리 세 갈래
I_T = sp.integrate(f, (x, LO, HI))
I_mix = sp.integrate(L, (x, LO, k)) + sp.integrate(f, (x, k, HI))
I_line = sp.expand(sp.integrate(L, (x, LO, HI)))
check(I_T == 0, 'k≤-3: 정적분은 a와 무관하게 0')
check(sp.expand(I_mix + R(3, 4) * (k - 1) * (k + 3)**3) == 0 and a not in sp.expand(I_mix).free_symbols, '-3<k<3: 정적분 = -(3/4)(k-1)(k+3)^3 (a가 지워짐)')
check(sp.expand(sp.integrate(s**3 + 3 * k * s**2, (s, -k - 3, 0)) - R(3, 4) * (k - 1) * (k + 3)**3) == 0, 'sol의 치환 적분 ∫(s^3+3ks^2)ds=(3/4)(k-1)(k+3)^3')
check(I_line == -12 * k**3 and all(not (r >= 3) for r in sp.solve(I_line, k)), 'k≥3: 6n=-12k^3≠0')
mixroots = sorted(set(sp.solve(I_mix, k)))
check(mixroots == [-3, 1], f'사차식의 근 {mixroots} (구간 안의 것은 1)')

# ---------- (3)(4) (나) · (다)
NA_T = sp.Eq(f.subs(x, X0) * sp.diff(f, x).subs(x, X0), V)            # x=-1이 삼차 쪽
NA_L = lambda kk: sp.Eq(L.subs({x: X0, k: kk}) * m.subs(k, kk), V)    # x=-1이 직선 쪽
aT = sorted(sp.solve(NA_T, a))
aM = sorted(sp.solve(NA_L(1), a))
check(aT == [-4, 0] and aM == [-6, -2], f'(나): k≤-3이면 a={aT}, k=1이면 a={aM}')
check(sp.expand(NA_T.lhs - V + a**2 + 4 * a) == 0 and sp.expand(NA_L(1).lhs - V + a**2 + 8 * a + 12) == 0, '(나)의 이차식: a^2+4a=0, a^2+8a+12=0')
for av in aT:
    mT = sp.expand(m.subs(a, av))
    check(sp.solve_univariate_inequality(mT <= 0, k, relational=False).intersect(sp.Interval(-sp.oo, -3)) == sp.EmptySet and mT.subs(k, -3) == 27 + av >= 23,
          f'(다): k≤-3, a={av} 갈래는 m≥{27 + av}>0 → 탈락')
check(m.subs({k: 1, a: -2}) == 1, '(다): k=1, a=-2는 m=1>0 → 탈락')
check(m.subs({k: 1, a: -6}) == -3 and n.subs(k, 1) == -2, 'k=1, a=-6: m=-3≤0, n=-2')
check(all(m.subs({k: 1, a: av}) != 0 for av in aM), '경계 m=0인 후보 없음')
ans = f.subs({x: XQ, a: -6})
check(ans == 9, f'정답 g(3)={ans}')


# ---------- 후보 전수(수치): g를 직접 만들어 세 조건을 검사
def gval(xx, aa, kk):
    return (3 * kk * kk + aa) * xx - 2 * kk**3 if xx <= kk else xx**3 + aa * xx


def gder(xx, aa, kk):
    return 3 * kk * kk + aa if xx <= kk else 3 * xx * xx + aa


def integ(aa, kk):
    Fc = lambda t: t**4 / 4 + aa * t * t / 2
    Lc = lambda t: (3 * kk * kk + aa) * t * t / 2 - 2 * kk**3 * t
    lo, hi = Fr(LO), Fr(HI)
    if kk <= lo:
        return Fc(hi) - Fc(lo)
    if kk >= hi:
        return Lc(hi) - Lc(lo)
    return Lc(kk) - Lc(lo) + Fc(hi) - Fc(kk)


def has_min(aa, kk):
    """표본으로 직접 판정: 왼쪽 먼 곳의 값이 내려가는가"""
    far = [gval(Fr(-10**j), aa, kk) for j in (3, 4)]
    return not (far[1] < far[0])


def na(aa, kk):
    return gval(Fr(X0), aa, kk) * gder(Fr(X0), aa, kk) == V


check(all(has_min(Fr(p), Fr(q, 2)) == (3 * Fr(q, 2)**2 + p <= 0) for p in range(-40, 5) for q in range(-12, 13)), '최솟값 존재 ⇔ m≤0 (표본 판정과 일치)')
# (가)는 a와 무관하므로 k를 먼저 거른다: 격자와 기호 양쪽
kgrid = [Fr(kn, 10) for kn in range(-80, 81)]
kpass = [kk for kk in kgrid if integ(Fr(0), kk) == 0 and integ(Fr(-7), kk) == 0]
check(all(kk <= -3 or kk == 1 for kk in kpass) and Fr(1) in kpass and Fr(-5) in kpass, '(가) 격자 전수(k=-8..8, 간격 1/10): k≤-3 또는 k=1')
cands = []      # (가)(나)를 지난 후보: (갈래, a)
for av in aT:
    assert all(na(Fr(int(av)), kk) for kk in kgrid if kk <= -3)
    cands.append(('k≤-3', int(av)))
for av in aM:
    assert na(Fr(int(av)), Fr(1))
    cands.append(('k=1', int(av)))
alive = [(br, av) for br, av in cands if (has_min(Fr(av), Fr(1)) if br == 'k=1' else any(has_min(Fr(av), kk) for kk in kgrid if kk <= -3))]
check(len(cands) == 4 and alive == [('k=1', -6)], f'(가)(나) 후보 {cands} → (다) 뒤 {alive}')
# a 격자로도 확인(실수 a 전체는 위 이차식 둘이 덮음)
sols = [(kk, Fr(an, 2)) for kk in kpass for an in range(-80, 41) if na(Fr(an, 2), kk) and has_min(Fr(an, 2), kk)]
check(sols == [(Fr(1), Fr(-6))], f'격자 전수(k, a): {sols}')
check(integ(Fr(0), Fr(1)) == 0 and integ(Fr(-7), Fr(1)) == 0 and integ(Fr(5), Fr(-4)) == 0, '(가)는 a와 무관(k=1, k≤-3)')

# ---------- '(다)(나) 먼저' 순서의 후보표
mm = sp.symbols('mm', real=True)
lineq = sp.expand(mm * (-mm - 2 * k**3) - V)        # x=-1이 직선 쪽: m(-m+n)=-3
check(sp.expand(lineq + mm**2 + 2 * k**3 * mm - 3) == 0 and sp.Poly(-lineq, mm).all_coeffs()[-1] == -3,
      "(다)(나) 먼저 · x=-1이 직선 쪽: m^2+2k^3m-3=0, 두 근의 곱 -3 → m≤0인 근이 k마다 하나")
cub = [av for av in aT if sp.solve_univariate_inequality(3 * k**2 + av <= 0, k, relational=False).intersect(sp.Interval.open(-sp.oo, X0)) != sp.EmptySet]
cubside = sp.solve_univariate_inequality(3 * k**2 - 4 <= 0, k, relational=False).intersect(sp.Interval.open(-sp.oo, X0))
check(cub == [-4] and cubside == sp.Interval.Ropen(-2 / sp.sqrt(3), -1) and 2 / sp.sqrt(3) < 3, '(다)(나) 먼저 · x=-1이 삼차 쪽: a=-4, -2/√3≤k<-1')
check(all(not (r in cubside) for r in mixroots) and sorted(sp.solve(lineq.subs(k, 1), mm)) == [-3, 1], '(가)가 삼차 쪽을 버리고 k=1을 정함 → m^2+2m-3=0, m≤0에서 m=-3')
check('[다른 순서]' in IT['sol'] and 'm^2+2k^3m-3=0' in IT['sol'] and r'\dfrac{2}{\sqrt3}' in IT['sol'], "sol에 '(다)(나) 먼저' 순서")

# ---------- 선지
ch = [sp.Integer(c) for c in IT['choices']]
check(len(set(ch)) == 5 and {ch[i] - ch[i + 1] for i in range(4)} == {6}, f'선지 내림차순 공차 6 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ④ = 9')
check(ans not in (LO, HI, X0, V, XQ, 0, 1), '정답 ≠ 본문 수')
check(all(t in IT['sol'] for t in ('3k^2+a', '-2k^3', '(x-k)^2(x+2k)', r'\dfrac34(k-1)(k+3)^3', 'a^2+4a=0', 'a^2+8a+12=0', r'm=3k^2+a\ge23', '27-18=9')), 'sol의 식 대조')
g3 = lambda aa: 27 + 3 * aa

# ---------- 닫은 경로(review/A17.json 고칠점 1): -3<k<3만 두고 k=1 → (다) 없이
closed = [g3(av) for av in aM if g3(av) != ans]
check(len(aM) == 2 and len(closed) == 1 and closed[0] == 21, f'닫은 경로: k=1에서 (다) 없이는 a={aM} 둘 → 버려지는 값 {closed}')
check(closed[0] != ans and closed[0] in ch, '닫은 경로의 값 ≠ 정답, 선지에 있음(②)')
check(sum(g3(av) in ch for _, av in cands) == 4, '(가)(나)를 지난 후보 넷의 값이 모두 선지에 있음')

wr = [sp.Integer(w) for w in IT['wrongs']]
check(len(wr) >= 2 and all(w in ch and w != ans for w in wr) and set(wr) == {g3(av) for _, av in cands} - {ans}, f'실제 경로 오답 {wr}: 버려지는 후보 셋')

# ---------- 짐작 값 ≠ 정답 (같으면 실패)
neg = lambda eq, sl: [r for r in sp.solve(eq, a) if r.is_real and sl.subs(a, r) <= 0]
a_nsign = neg(sp.Eq((-(3 + a) + 2) * (3 + a), V), 3 + a)          # k=1, n=2
a_km1 = neg(NA_L(-1), 3 + a)                                       # k=-1
a_n0 = neg(sp.Eq(-(3 + a) * (3 + a), V), 3 + a)                    # k=1, n=0
a_k0 = neg(NA_L(0), a)                                             # k=0
a_k2 = neg(NA_L(2), 12 + a)                                        # k=2
check(a_nsign == [-4] and a_km1 == [-4] and len(a_n0) == len(a_k0) == len(a_k2) == 1, 'n 부호 실수 · k=-1은 a=-4 하나, n 빠뜨림 · k=0 · k=2도 (다)까지 쓰면 하나')
guess = {
    '닫은 경로: k=1, (다) 없이 a=-2': closed[0],
    '첫 갈래: 원점 대칭이라 g=f, a=-4': g3(-4),
    '첫 갈래: g=f, a=0': g3(0),
    '구간 끝 일치 k=-3 (a=-4)': g3(-4),
    '사차식의 근 k=-3을 택함 (a=0)': g3(0),
    'k=-1 대입': g3(a_km1[0]),
    'n 부호 실수(n=2)': g3(a_nsign[0]),
    'n을 빠뜨림(직선이 원점 지남)': sp.simplify(g3(a_n0[0])),
    '원점에서 이음 k=0': sp.simplify(g3(a_k0[0])),
    '정수 k=2': sp.simplify(g3(a_k2[0])),
    '대칭 g(3)=-g(-3)로 직선값 사용': -gval(Fr(-3), Fr(-6), Fr(1)),
}
for nm, v in guess.items():
    check(sp.simplify(v - ans) != 0, f'짐작 [{nm}] → {v} ≠ 정답' + (' (선지)' if v in ch else ' (선지 밖)'))
check(guess['k=-1 대입'] == 15 == ch[2] and na(Fr(-4), Fr(-1)) and has_min(Fr(-4), Fr(-1)) and integ(Fr(-4), Fr(-1)) == 12,
      'k=-1 대입 → 15(③): (나)(다) 통과, (가)의 값 12')
check(guess['사차식의 근 k=-3을 택함 (a=0)'] == 27 == ch[0] and guess['구간 끝 일치 k=-3 (a=-4)'] == 15 and 27 - 4 > 0, '사차식의 근 k=-3을 택함 → 27(①) 또는 15(③): m≥23>0이라 (다)에 어긋남')
check(sum(v in ch for v in guess.values()) >= 6, '짐작 값 여섯 이상이 오답 선지에 있음')

# ---------- 조건 빼 보기
print('ABLATION 17 (가): 필요((나)(다)만으로는 k≥-2/√3인 k마다 해가 있음)')
check(all(len(neg(NA_L(q), 3 * q * q + a)) == 1 for q in (0, 2, 3)) and na(Fr(-4), Fr(-11, 10)) and has_min(Fr(-4), Fr(-11, 10)), '(가)를 뺌: k=0, 2, 3, -1.1이 모두 (나)(다)를 통과')
print('ABLATION 17 (나): 필요(k=1, a≤-3인 모든 a)')
check(all(integ(Fr(q), Fr(1)) == 0 and has_min(Fr(q), Fr(1)) for q in (-3, -10, -30)), '(나)를 뺌: a가 정해지지 않음')
print('ABLATION 17 (다): 필요(g(3)이 27, 21, 15, 9 넷)')
check(sorted(g3(av) for _, av in cands) == [9, 15, 21, 27] and integ(Fr(-4), Fr(-4)) == 0 and na(Fr(-4), Fr(-4)) and na(Fr(-2), Fr(1)), '(다)를 뺌: 후보 넷이 (가)(나) 통과')

# ---------- 우회로 여섯
print('우회로')
check(guess['k=-1 대입'] in ch and guess['원점에서 이음 k=0'] not in ch and guess['정수 k=2'] not in ch, '① 정수 짐작: k=-1 → ③, k=0 → 선지 밖, k=2 → 선지 밖')
check(all((c - 27) / 3 <= 0 for c in ch), '② 범위 논법(a≤-3k^2): k를 모르면 선지가 지워지지 않음')
check({guess['구간 끝 일치 k=-3 (a=-4)'], guess['사차식의 근 k=-3을 택함 (a=0)']} == {ch[0], ch[2]}, '③ 구간 끝 일치 → ① · ③')
check(all(c > 0 for c in ch) and all(((c - 27) / 3).is_integer for c in ch), '④ 선지 소거: 모두 양수, a가 모두 정수')
check(sum(1 for _, av in cands if g3(av) in ch[:4]) == 4, '⑤ 역대입: ①–④가 모두 (가)(나)를 통과 → (다)가 있어야 갈림')
check({guess['첫 갈래: 원점 대칭이라 g=f, a=-4'], guess['첫 갈래: g=f, a=0']} == {ch[0], ch[2]}, '⑥ 첫 갈래 → ① 또는 ③')

# ---------- 가까운 원문 · N제의 핵심 방정식이 그대로 나오지 않음
p, b = sp.symbols('p b', real=True)
check(sp.degree(sp.Poly(sp.expand(I_mix), k)) == 4 and sp.Poly(sp.expand(I_mix), k).discriminant() == 0, 'I73 · N제 06-536–546(판별식 p^2≤6, g(1)=0): 여기는 k의 사차식 (k-1)(k+3)^3')
check(gval(Fr(1), Fr(-6), Fr(1)) != 0, 'I73의 g(1)=0은 성립하지 않음')
check(sp.expand(I_mix).has(a) is False and sp.expand(m - (-3 * k**2 + k)) != 0, 'I40 · N제 06-274–280(a=-3b^2+b, b의 삼차식)과 식 다름')
check(integ(Fr(-6), Fr(1)) == 0 and 'S(t)' not in full, 'J1 · N제 07-1–7(넓이 최댓값)과 묻는 것 다름')

# ---------- 원문 I73 재현
src = F.I['I73']
u = sp.symbols('u', real=True)
fo = u**3 + p * u**2 + 2 * u + 2
check(sp.discriminant(sp.diff(fo, u), u) == 4 * p**2 - 24 and src[2] == '②' and fo.subs({u: 1, p: -sp.sqrt(6)}) == 5 - sp.sqrt(6), '원문 I73 재현: p≥-√6, g(3)의 최솟값 5-√6 (②)')
plain = lambda t: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', t))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
print(f'[17] 기록 문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자')
dstep = (0.5 + 1 + 1 + 1 + 1) / 5
check(dstep >= 0.78 and '4.5/5' in IT['note'] and 4 / 5 >= 0.78, f'd_step {dstep:.2f} (4.5/5), 엄격한 셈 4/5=0.80')
print('ALL OK' if ok else 'FAILED')
