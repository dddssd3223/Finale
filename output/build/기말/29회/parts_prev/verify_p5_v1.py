# -*- coding: utf-8 -*-
# 29회 17번 후보 A17 (D45 변형) 검증 · author='claude'
# 정답 · 전수(기호 + 격자) · sol 대조 · 선지 · 조건별 값 · 오답 경로 · 조건 빼 보기 · 우회로 여섯 · 원문 D45 재현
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
R = sp.Rational
x, al, be, s, u, v = sp.symbols('x alpha beta s u v', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


P, Q, M = 0, 12, 5                 # 본문: (가)의 끝, (나)의 끝, 묻는 자리

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'D45' and IT['level'] == '최상' and IT['ans'] == 5, 'cand A17 · key D45 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'-24|높이|극대|극소|등호|3u|alpha', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '접선', '최댓값', '오직', '합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and full.count('최솟값') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check(f"f'({M})" in IT['body'] and f'ge{P}' in full.replace(' ', '') and f'le{Q}' in full.replace(' ', ''), '본문 수치 0 · 12 · 5')

# ---------- (2) 극값과 같은 높이의 점
f = sp.integrate(sp.expand(3 * (x - al) * (x - be)), x)          # 상수항 0 (조건은 상수항과 무관)
sA, sB = (3 * al - be) / 2, (3 * be - al) / 2
check(sp.expand(f - f.subs(x, be) - (x - be)**2 * (x - sA)) == 0, 'f(x)-f(β)=(x-β)^2(x-(3α-β)/2)')
check(sp.expand(f - f.subs(x, al) - (x - al)**2 * (x - sB)) == 0, 'f(x)-f(α)=(x-α)^2(x-(3β-α)/2)')
check(sp.factor(f.subs(x, P) - f.subs(x, be) + be**2 * sA) == 0, 'f(0)-f(β)=-β^2(3α-β)/2')
check(sp.factor(f.subs(x, Q) - f.subs(x, al) - (Q - al)**2 * (Q - sB)) == 0, 'f(12)-f(α)=(12-α)^2(12-(3β-α)/2)')

# ---------- 조건을 뜻 그대로 검사하는 함수 (유리수 격자)
def fv(a, b, t):
    return t**3 - Fr(3, 2) * (a + b) * t**2 + 3 * a * b * t


def condA(a, b, p=Fr(P)):           # x>=p 에서 f(x)>=f(p): 최솟값 후보는 끝 p와 p보다 큰 극점
    return all(fv(a, b, c) >= fv(a, b, p) for c in (a, b) if c > p)


def condB(a, b, q=Fr(Q)):           # x<=q 에서 f(x)<=f(q)
    return all(fv(a, b, c) <= fv(a, b, q) for c in (a, b) if c < q)


def dM(a, b, m=Fr(M)):
    return 3 * (m - a) * (m - b)


# 뜻 그대로의 검사가 맞는지 조밀한 표본으로 대조
def bruteA(a, b, p=Fr(P)):
    return all(fv(a, b, p + Fr(i, 8)) >= fv(a, b, p) for i in range(0, 600))


def bruteB(a, b, q=Fr(Q)):
    return all(fv(a, b, q - Fr(i, 8)) <= fv(a, b, q) for i in range(0, 600))


smp = [(Fr(i, 2), Fr(j, 2)) for i in range(-12, 30, 3) for j in range(-12, 40, 3) if i < j]
check(all(condA(a, b) == bruteA(a, b) and condB(a, b) == bruteB(a, b) for a, b in smp), f'조건 검사 함수 = 표본 직접 비교 ({len(smp)}쌍)')

G = [Fr(n, 6) for n in range(-120, 241)]        # -20..40, 간격 1/6
pairs = [(a, b) for a in G for b in G if a < b]
check(all(condA(a, b) == (b <= P or 3 * a - b >= 2 * P) for a, b in pairs), f'(가) ⇔ β≤0 또는 3α≥β (격자 {len(pairs)}쌍)')
check(all(condB(a, b) == (a >= Q or 3 * b - a <= 2 * Q) for a, b in pairs), '(나) ⇔ α≥12 또는 3β-α≤24')
both = [(a, b) for a, b in pairs if condA(a, b) and condB(a, b)]
mn = min(dM(a, b) for a, b in both)
arg = [(a, b) for a, b in both if dM(a, b) == mn]
check(mn == -24 and arg == [(Fr(3), Fr(9))], f'격자 전수: f\'(5)의 최솟값 {mn}, 극점 {arg} 하나')
check(all(dM(a, b) >= 0 for a, b in both if not (a < M < b)), 'α<5<β가 아니면 f\'(5)≥0 (극값 없는 경우도 f\'≥0)')

# ---------- (5) 기호 최적화
g1, g2 = u * (14 - u) / 3, u * (10 - 3 * u)
check(sp.solve(sp.Eq((14 - u) / 3, 10 - 3 * u), u) == [2], '두 제약의 경계가 바뀌는 자리 u=2')
check(sp.solve(sp.diff(g1, u), u) == [7] and sp.solve(sp.diff(g2, u), u) == [R(5, 3)], 'u(14-u)/3은 u<7에서 증가, u(10-3u)는 u>5/3에서 감소')
check(g1.subs(u, 2) == 8 and g2.subs(u, 2) == 8, 'uv의 최댓값 8 (u=2, v=4)')
ans = -3 * 8
fa = sp.expand(x * (x - 9)**2)
check(sp.expand(sp.diff(fa, x) - 3 * (x - 3) * (x - 9)) == 0 and fa.subs(x, 0) == fa.subs(x, 9) == 0 and fa.subs(x, 3) == fa.subs(x, 12) == 108, "f=x(x-9)^2: f'=3(x-3)(x-9), f(0)=f(9)=0, f(3)=f(12)=108")
check(sp.diff(fa, x).subs(x, M) == ans == -24, f"f'(5)={ans}")
# 연속 범위에서 다시: 두 제약 영역의 꼭짓점과 변 위 임계점
cands = [(R(2), R(4)), (R(5, 3), R(5)), (R(7), R(7, 3))]
feas = [(a, b) for a, b in cands if 3 * a + b <= 10 and a + 3 * b <= 14]
check(feas == [(2, 4)], '한 제약만의 최적점 (5/3,5) · (7,7/3)은 다른 제약에 어긋나고 (2,4)만 영역 안')

# ---------- 선지
ch = [R(c) for c in IT['choices']]
check(ch == sorted(ch) and {ch[i + 1] - ch[i] for i in range(4)} == {1}, f'선지 오름차순 공차 1 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ⑤ = -24')
check(all(t in IT['sol'] for t in (r'\dfrac{3\alpha-\beta}{2}', r'\dfrac{3\beta-\alpha}{2}', r'3u+v\le10', r'u+3v\le14', 'x(x-9)^2', '-24')), 'sol의 식 대조')

# ---------- 조건별 값 · 오답 경로
onlyA = min(dM(a, b) for a, b in pairs if condA(a, b))
onlyB = min(dM(a, b) for a, b in pairs if condB(a, b))
check(onlyA == -25 and onlyB == -49, f'(가)만 {onlyA}, (나)만 {onlyB}')
wr = [R(w) for w in IT['wrongs']]
check(R(-25) in ch and R(-25) in wr and not condB(Fr(10, 3), Fr(10)), '오답 ④ -25: (가)만의 최적 극점 (10/3,10)은 (나)에 어긋남 · 선지에 있음')
check(-3 * 3 * 3 == -27 and R(-27) in ch and R(-27) in wr and 3 * 3 + 3 > 10, '오답 ② -27: 두 식을 더해 u=v=3 (3u+v=12>10) · 선지에 있음')
# 선지 밖 경로: 값이 선지 밖이고, 가장 가까운 선지로 옮겨도 정답 ⑤가 되지 않는지
sym = max(a * b for a in [Fr(n, 8) for n in range(1, 60)] for b in [Fr(n, 8) for n in range(1, 60)] if 2 * a + b <= 5 and a + 2 * b <= 7)
out = {'(나)만': R(-49), '대칭점으로 잘못 잡음': R(-3) * R(sym.numerator, sym.denominator)}
check(out['대칭점으로 잘못 잡음'] == R(-75, 8), '같은 높이의 점을 2α-β, 2β-α로 잡은 값 -75/8')
for nm, val in out.items():
    near = min(ch, key=lambda c: abs(c - val))
    check(val not in ch and (val < ch[0] or (val > ch[-1] and abs(val - ch[-1]) > 5)), f'선지 밖 경로 [{nm}] {val}: 선지에 없고 정답 선지 근처도 아님(가장 가까운 선지 {near}와의 차 {abs(near - val)})')
check(all(dM(a, b) > 0 for a, b in pairs if b <= P and condB(a, b)) and all(c < 0 for c in ch), "(가)를 'x=0에서 극소'(β≤0)로만 읽으면 f'(5)>0: 음수 선지 어느 것도 못 고름")

# ---------- 조건 빼 보기 (ABLATION 17)
print('ABLATION 17')
check(onlyB != ans, f'(가)를 뺌: {onlyB} (답이 달라짐)')
check(onlyA != ans and onlyA == ch[3], f'(나)를 뺌: {onlyA} (④로 바뀜)')


def best(p, q, m=Fr(M)):
    ap, bp = m - p, q - m                       # 3u+v<=2ap, u+3v<=2bp
    c = [(Fr(3 * ap - bp, 4), Fr(3 * bp - ap, 4)), (Fr(ap, 3), ap), (bp, Fr(bp, 3))]
    return -3 * max(a * b for a, b in c if a > 0 and b > 0 and 3 * a + b <= 2 * ap and a + 3 * b <= 2 * bp)


check(best(Fr(0), Fr(12)) == -24, '일반식 재현 (0,12) → -24')
check(best(Fr(0), Fr(14)) == -25, '(나)의 12를 14로: (나)가 걸리지 않아 -25')
check(best(Fr(1), Fr(12)) == -16 and min(dM(a, b) for a, b in pairs if condA(a, b, Fr(1)) and condB(a, b)) == -16, '(가)의 0을 1로: -16 (격자 전수와 일치)')
check(Fr(5) * 3 / 5 + 5 == 8 and Fr(5) * 5 / 3 + 5 == Fr(40, 3) and 8 < Q < Fr(40, 3), '두 등호가 함께 걸리는 q의 범위 8<q<40/3 안에 12')

# ---------- 우회로 여섯
print('우회로')
ints = [(a, b) for a, b in both if a.denominator == 1 and b.denominator == 1 and a < M < b]
check(len(ints) > 5, f'① 정수 짐작: 조건에 맞는 정수 극점 쌍이 {len(ints)}개라 넣어 보기로는 안 정해짐 (두 등호 가정은 정답에 닿음: 약점)')
check(sp.solve([3 * al - be, 3 * be - al - 24], [al, be]) == {al: 3, be: 9}, '① 두 등호 가정 → (3, 9) (약점으로 기록)')
check(sum(1 for c in ch if c >= -27) == 4, '② 범위 논법: u+v≤6에서 f\'(5)≥-27, 선지 넷이 남음')
check(M not in (P, Q, Fr(P + Q, 2)) and not {3, 9} & {P, Q, M}, '③ 묻는 자리 5 · 정답 극점 3, 9는 조건의 수 · 중점이 아님')
check(all(onlyB < c < 0 for c in ch) and sum(1 for c in ch if c >= onlyA) == 2, '④ 선지 소거: 다섯 모두 음수 · (나)만의 한계 안, (가)만의 한계로도 둘이 남음')
check(len([1 for a, b in pairs if dM(a, b) == -24]) > 10, "⑤ 역대입: f'(5)=-24인 극점 쌍이 여럿이라 함수가 정해지지 않음")
check(all(dM(a, b) >= 0 for a, b in both if b <= P or a >= Q), '⑥ 첫 갈래(극소가 끝 왼쪽 · 극대가 끝 오른쪽): f\'(5)≥0, 선지에 없음')

# ---------- 원문 D45 재현
src = F.I['D45']
fo = x**3 - 3 * x**2 - 24 * x - 26
check(fo.subs(x, -2) == 2 and sp.expand(sp.diff(fo, x) - 3 * (x - 4) * (x + 2)) == 0 and str(fo.subs(x, 8)) == src[2] == '102', '원문 D45 재현: f(8)=102')
check(F.D['D45'][1] == 'Level Up', '원문은 Level Up')
plain = lambda t: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', t))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자 (90% 이상)')
dstep = (1 + 0.5 + 1 + 1 + 4) / 8
check(dstep >= 0.78 and '7.5/8' in IT['note'], f'd_step {dstep:.2f} ≥ 0.78')
print('ALL OK' if ok else 'FAILED')
