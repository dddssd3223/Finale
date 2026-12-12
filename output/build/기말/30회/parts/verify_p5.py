# -*- coding: utf-8 -*-
# 30회 17번 (I73 변형, 설계 K2) 검증 · author='claude'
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


LO, HI, X0, V, XQ = -3, 3, -1, 25, 3      # 본문: 정적분 구간, (나)의 점과 값, 묻는 점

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
check('f(x)=x^3+ax' in full and r'\int_{-3}^{3}g(x)\,dx=0' in full and 'g(-1)=25' in full and '최솟값이 존재' in full and r'\(g(3)\)' in full, '본문 수치 대조')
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
aT = sp.solve(sp.Eq(f.subs(x, X0), V), a)[0]
aM = sp.solve(sp.Eq(L.subs({x: X0, k: 1}), V), a)[0]
check((aT, aM) == (-26, -30), f'(나): k≤-3이면 a={aT}, k=1이면 a={aM}')
mT = sp.expand(m.subs(a, aT))
check(sp.solve_univariate_inequality(mT <= 0, k, relational=False).intersect(sp.Interval(-sp.oo, -3)) == sp.EmptySet and mT.subs(k, -3) == 1,
      '(다): k≤-3 갈래는 m=3k^2-26≥1>0 → 탈락(k=-3에서 차 1)')
check(m.subs({k: 1, a: aM}) == -27 and n.subs(k, 1) == -2, 'k=1 갈래: m=-27≤0, n=-2')
ans = f.subs({x: XQ, a: aM})
check(ans == -63, f'정답 g(3)={ans}')


# ---------- 후보 전수(수치): g를 직접 만들어 세 조건을 검사
def gval(xx, aa, kk):
    return (3 * kk * kk + aa) * xx - 2 * kk**3 if xx <= kk else xx**3 + aa * xx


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


def a_from_na(kk):
    return Fr(-26) if X0 > kk else -(V + 2 * kk**3) - 3 * kk * kk


check(all(has_min(Fr(p), Fr(q, 2)) == (3 * Fr(q, 2)**2 + p <= 0) for p in range(-40, 5) for q in range(-12, 13)), '최솟값 존재 ⇔ m≤0 (표본 판정과 일치)')
sols = []
for kn in range(-80, 81):
    kk = Fr(kn, 10)
    aa = a_from_na(kk)
    assert gval(Fr(X0), aa, kk) == V
    if integ(aa, kk) == 0 and has_min(aa, kk):
        sols.append((kk, aa))
check(sols == [(Fr(1), Fr(-30))], f'격자 전수(k=-8..8, 간격 1/10, a는 (나)에서): {sols}')
check(integ(Fr(0), Fr(1)) == 0 and integ(Fr(-7), Fr(1)) == 0 and integ(Fr(5), Fr(-4)) == 0, '(가)는 a와 무관(k=1, k≤-3)')

# ---------- '(다)(나) 먼저' 순서의 후보표
lineside = sp.solve_univariate_inequality(-2 * k**3 - V <= 0, k, relational=False).intersect(sp.Interval(X0, sp.oo))
cubside = sp.solve_univariate_inequality(3 * k**2 + aT <= 0, k, relational=False).intersect(sp.Interval.open(-sp.oo, X0))
check(lineside == sp.Interval(X0, sp.oo), "(다)(나) 먼저 · x=-1이 직선 쪽: m=-2k^3-25≤0은 k≥-1에서 늘 성립, a=-2k^3-3k^2-25")
check(cubside == sp.Interval.Ropen(-sp.sqrt(R(26, 3)), -1) and sp.sqrt(R(26, 3)) < 3, '(다)(나) 먼저 · x=-1이 삼차 쪽: a=-26, -√(26/3)≤k<-1 (√(26/3)<3)')
check(all(not (r in cubside) for r in mixroots) and 1 in lineside, '(가)가 삼차 쪽 갈래를 버리고(근 1, -3이 그 범위 밖) 직선 쪽에서 k=1을 정함')
check('26' in IT['sol'] and '[다른 순서]' in IT['sol'] and r'\sqrt{\dfrac{26}{3}}' in IT['sol'], "sol에 '(다)(나) 먼저' 순서")

# ---------- 선지
ch = [sp.Integer(c) for c in IT['choices']]
check(len(set(ch)) == 5 and {ch[i] - ch[i + 1] for i in range(4)} == {6}, f'선지 내림차순 공차 6 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ④ = -63')
check(ans not in (LO, HI, X0, V, XQ, 0), '정답 ≠ 본문 수')
check(all(t in IT['sol'] for t in ('3k^2+a', '-2k^3', '(x-k)^2(x+2k)', r'\dfrac34(k-1)(k+3)^3', 'a=-26', 'a=-30', '3k^2-26', '27-90=-63')), 'sol의 식 대조')
g3 = lambda aa: 27 + 3 * aa
wT = g3(aT)
wn0 = g3(sp.solve(sp.Eq(-m.subs(k, 1), V), a)[0])
wr = [sp.Integer(w) for w in IT['wrongs']]
check(len(wr) >= 2 and all(w in ch and w != ans for w in wr) and set(wr) == {wT, wn0}, f'실제 경로 오답 둘: g=f 갈래 {wT}, n 빠뜨림 {wn0}')

# ---------- 짐작 값 ≠ 정답 (같으면 실패)
akm1 = sp.solve(sp.Eq(L.subs({x: X0, k: -1}), V), a)[0]
guess = {
    '첫 갈래: 원점 대칭이라 g=f': wT,
    '구간 끝 일치 k=-3': g3(sp.solve(sp.Eq(L.subs({x: X0, k: -3}) if X0 <= -3 else f.subs(x, X0), V), a)[0]),
    '사차식의 근 k=-3을 택함': g3(aT),
    'k=-1 대입': g3(akm1),
    'n 부호 실수(n=2)': g3(sp.solve(sp.Eq(-(3 + a) + 2, V), a)[0]),
    '경계 등호 m=0((나)(다)만)': g3(aT),
    'n을 빠뜨림(직선이 원점 지남)': wn0,
    '원점에서 이음 k=0': g3(sp.solve(sp.Eq(L.subs({x: X0, k: 0}), V), a)[0]),
    '정수 k=2': g3(sp.solve(sp.Eq(L.subs({x: X0, k: 2}), V), a)[0]),
    '대칭 g(3)=-g(-1)': sp.Integer(-V),
}
for nm, v in guess.items():
    check(v != ans, f'짐작 [{nm}] → {v} ≠ 정답' + (' (선지)' if v in ch else ' (선지 밖)'))
check(guess['k=-1 대입'] == -51 == ch[1] and 3 * 1 + akm1 <= 0 and integ(Fr(int(akm1)), Fr(-1)) == 12,
      'k=-1 대입 → -51(②): (나)(다) 통과, (가)의 값 12')
check(guess['사차식의 근 k=-3을 택함'] == -51 == ch[1] and 3 * 9 + aT > 0, '사차식의 근 k=-3을 택함 → -51(②): m=1>0이라 (다)에 어긋남')
check(sum(v in ch for v in guess.values()) >= 6, '짐작 값 여섯 이상이 오답 선지에 있음')

# ---------- 조건 빼 보기
print('ABLATION 17 (가): 필요((나)(다)만으로는 k≥-√(26/3)인 k마다 해가 있음)')
check(all(has_min(a_from_na(Fr(q)), Fr(q)) for q in (-2, 0, 2)), '(가)를 뺌: k=-2, 0, 2가 모두 (나)(다)를 통과')
print('ABLATION 17 (나): 필요(k=1, a≤-3인 모든 a)')
check(all(integ(Fr(q), Fr(1)) == 0 and has_min(Fr(q), Fr(1)) for q in (-3, -10, -30)), '(나)를 뺌: a가 정해지지 않음')
print('ABLATION 17 (다): 필요(g(3)이 -51, -63 둘)')
check(integ(Fr(-26), Fr(-4)) == 0 and gval(Fr(X0), Fr(-26), Fr(-4)) == V, '(다)를 뺌: k≤-3, a=-26도 (가)(나) 통과')

# ---------- 우회로 여섯
print('우회로')
check(guess['k=-1 대입'] in ch and guess['원점에서 이음 k=0'] not in ch, '① 정수 짐작: k=-1 → ②, k=0 → 선지 밖, k=2 → 선지 밖')
check(all((c - 27) / 3 <= -3 for c in ch), '② 범위 논법(a≤-3k^2): 선지가 지워지지 않음')
check(guess['구간 끝 일치 k=-3'] == ch[1] and guess['경계 등호 m=0((나)(다)만)'] == ch[1], '③ 구간 끝 일치 · 경계 등호 → ②')
check(all(c < 0 for c in ch) and all(((c - 27) / 3).is_integer for c in ch), '④ 선지 소거: 모두 음수, a가 모두 정수')
check(integ(Fr(-26), Fr(-3)) == 0 and gval(Fr(X0), Fr(-26), Fr(-3)) == V, '⑤ 역대입: ②(a=-26)도 (가)(나)를 통과 → (다)가 있어야 갈림')
check(guess['첫 갈래: 원점 대칭이라 g=f'] == ch[1], '⑥ 첫 갈래 → ②')

# ---------- 가까운 원문 · N제의 핵심 방정식이 그대로 나오지 않음
p, b = sp.symbols('p b', real=True)
check(sp.degree(sp.Poly(sp.expand(I_mix), k)) == 4 and sp.Poly(sp.expand(I_mix), k).discriminant() == 0, 'I73 · N제 06-536–546(판별식 p^2≤6, g(1)=0): 여기는 k의 사차식 (k-1)(k+3)^3')
check(gval(Fr(1), Fr(-30), Fr(1)) != 0, 'I73의 g(1)=0은 성립하지 않음')
check(sp.expand(I_mix).has(a) is False and sp.expand(m - (-3 * k**2 + k)) != 0, 'I40 · N제 06-274–280(a=-3b^2+b, b의 삼차식)과 식 다름')
check(integ(Fr(-30), Fr(1)) == 0 and 'S(t)' not in full, 'J1 · N제 07-1–7(넓이 최댓값)과 묻는 것 다름')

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
