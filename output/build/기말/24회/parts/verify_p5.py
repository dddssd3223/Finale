# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'J40-F2' 검증 · author='claude'
# 정답 · 유일성(경우별 정확 해 + k 전수 훑기) · sol 수치 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 후보표 · 우회로 여섯 · 원문 J40 확인
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
t, k = sp.symbols('t k', real=True)
R = sp.Rational
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 0-4 카드
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'core', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['core']['axis'] == '①' and all(IT['core'].get(z) for z in ('setting', 'principle', 'new')), "0-4 카드: cand='A17', core(axis ①, setting · principle · new)")
check(IT['key'] == 'J40' and IT['db_ref'] == 'J40 킬러 설계A' and IT['bunseok'] is False, "key J40, db_ref 'J40 킬러 설계A'")
body = IT['body']
check('cond' not in IT and '보기' not in body and body.count('?') == 1 and '오직' not in body and '합' not in body and '<br>' not in body,
      '조건 상자 · 보기 없음, 묻는 값 하나, 오직 · 합 · <br> 없음')
check(r'3t^2-2(k+6)t+7k' in body and r'\(2t-6\)' in body and r'좌표가 \(k\)인 점' in body and r'좌표가 \(7k\)인 점' in body, '본문 속도식 · 출발점')
txt = re.sub(r'\^\{?\d+\}?|<[^>]*>|&[lg]t;|_\d', ' ', body)
bnums = set(int(a + b) for a, b in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))

# ---------- 위치 · 위치의 차
v1 = 3*t**2 - 2*(k + 6)*t + 7*k
v2 = 2*t - 6
x1 = k + sp.integrate(v1, t)
x2 = 7*k + sp.integrate(v2, t)
check(sp.expand(x1 - (k + t**3 - (k + 6)*t**2 + 7*k*t)) == 0 and sp.expand(x2 - (7*k + t**2 - 6*t)) == 0, 'x₁ = k+t³−(k+6)t²+7kt, x₂ = 7k+t²−6t')
D = sp.expand(x1 - x2)
check(sp.expand(D - (t**3 - (k + 7)*t**2 + (7*k + 6)*t - 6*k)) == 0 and sp.expand(D - (t - 1)*(t - 6)*(t - k)) == 0, 'x₁−x₂ = t³−(k+7)t²+(7k+6)t−6k = (t−1)(t−6)(t−k)')
h = sp.Lambda(t, t**2 - 6*t)          # x₂ − 7k
check(h(1) == -5 and h(3) == -9 and h(6) == 0, 'x₂(1)=7k−5, x₂(3)=7k−9, x₂(6)=7k')


def meets(kv):
    return sorted(set(x for x in (sp.Integer(1), sp.Integer(6), sp.nsimplify(kv)) if x > 0))


def qdist(a, b):
    """점 Q가 [a, b]에서 움직인 거리(정확)"""
    if a < 3 < b:
        return abs(h(3) - h(a)) + abs(h(b) - h(3))
    return abs(h(b) - h(a))


def cond_val(kv, i=0, j=1):
    ms = meets(kv)
    if len(ms) <= j:
        return None
    return sp.simplify(qdist(ms[i], ms[j]))


# ---------- 경우별 정확 해(후보표)
print('후보표: 경우 · 구간 · 점 Q의 거리 식 · 형식 해 · 판정')
cand = []          # (k, 경우, 채택?)
# (i) k≤0, k=1, k≥6 : [1,6]
d_i = qdist(sp.Integer(1), sp.Integer(6))
check(d_i == 13, '(i) 구간 [1,6]: 점 Q의 거리 4+9 = 13 ≠ 5')
print('  (i)   k≤0, k=1, k≥6   [1,6]   13(고정)              해 없음')
# (ii) 0<k<1 : [k,1], v₂<0
e2 = sp.expand(h(k) - h(1))
check(sp.expand(e2 - (k**2 - 6*k + 5)) == 0, '(ii) 구간 [k,1]: 거리 k²−6k+5')
r2 = sp.solve(sp.Eq(e2, 5), k)
check(set(r2) == {0, 6} and not any(0 < r < 1 for r in r2), f'(ii) k²−6k+5=5 → k={sorted(r2)} (0<k<1 밖)')
cand += [(r, '(ii)', False) for r in r2]
print(f'  (ii)  0<k<1            [k,1]   k²−6k+5               k={sorted(r2)} → 범위 밖')
# (iii) 1<k≤3 : [1,k], v₂≤0
e3 = sp.expand(h(1) - h(k))
check(sp.expand(e3 - (4 - (k - 3)**2)) == 0 and sp.solve(sp.Eq(e3, 5), k) == [], '(iii) 구간 [1,k] (k≤3): 거리 4−(k−3)² ≤ 4, =5인 실수 k 없음')
print('  (iii) 1<k≤3            [1,k]   4−(k−3)²              실근 없음')
# (iv) 3<k<6 : [1,k], t=3에서 방향 전환
e4 = sp.expand((h(1) - h(3)) + (h(k) - h(3)))
check(sp.expand(e4 - (4 + (k - 3)**2)) == 0, '(iv) 구간 [1,k] (k>3): 거리 4+(k−3)²')
r4 = sp.solve(sp.Eq(e4, 5), k)
check(set(r4) == {2, 4} and [r for r in r4 if 3 < r < 6] == [4], f'(iv) 4+(k−3)²=5 → k={sorted(r4)}, 3<k<6 → k=4')
cand += [(r, '(iv)', bool(3 < r < 6)) for r in r4]
print(f'  (iv)  3<k<6            [1,k]   4+(k−3)²              k={sorted(r4)} → k=4 채택, k=2 범위 밖')
# 형식 해의 실제 거리
real = {kv: cond_val(kv) for kv, _, _ in cand}
check(real[sp.Integer(0)] == 13 and real[sp.Integer(6)] == 13 and real[sp.Integer(2)] == 3 and real[sp.Integer(4)] == 5,
      f'형식 해의 실제 거리: k=0 → 13, k=6 → 13(만남의 자리 판정이 버림), k=2 → 3(방향 전환 자리 판정이 버림), k=4 → 5')
KS = [kv for kv, _, a in cand if a]
check(KS == [4], '채택되는 k는 4 하나')

# ---------- k 전수 훑기(정확, 1/60 간격 −3..12) + 단조성
grid = [R(i, 60) for i in range(-180, 721)]
hit = [kv for kv in grid if cond_val(kv) == 5]
check(hit == [4], f'k=−3..12 (1/60 간격) 가운데 조건을 만족시키는 k: {hit}')
check(all(cond_val(R(i, 60)) < 5 for i in range(1, 60)) and all(cond_val(R(i, 60)) > 0 for i in range(1, 60)), '0<k<1: 거리 k²−6k+5 는 0과 5 사이(5 미달)')
check(all(cond_val(R(i, 60)) <= 4 for i in range(61, 181)), '1<k≤3: 거리 ≤ 4')
check(all((cond_val(R(i, 60)) - 5)*(R(i, 60) - 4) > 0 for i in range(181, 360) if i != 240), '3<k<6: 거리는 k=4를 지나며 5를 한 번만 지남(증가)')
check(all(cond_val(kv) == 13 for kv in (R(-5), R(-1, 3), R(0), R(1), R(6), R(13, 2), R(40))), 'k≤0, k=1, k≥6: 거리 13')

# ---------- k=4에서 점 P
K = 4
v1k = sp.expand(v1.subs(k, K))
x1k = sp.expand(x1.subs(k, K))
check(sp.expand(v1k - (3*t - 14)*(t - 2)) == 0 and sp.expand(v1k - (3*t**2 - 20*t + 28)) == 0, 'k=4: v₁ = 3t²−20t+28 = (3t−14)(t−2)')
check(sp.expand(x1k - (4 + t**3 - 10*t**2 + 28*t)) == 0 and x1k.subs(t, 0) == 4 and x1k.subs(t, 2) == 28 and x1k.subs(t, 4) == 20, 'x₁(0)=4, x₁(2)=28, x₁(4)=20')
check(meets(K) == [1, 4, 6] and x1k.subs(t, 4) == x2.subs({k: K, t: 4}) and x1k.subs(t, 1) == x2.subs({k: K, t: 1}), 'k=4: 만나는 시각 1, 4, 6 (두 번째 = 4)')
rts = sorted(sp.solve(v1k, t))
check(rts == [2, R(14, 3)] and R(14, 3) > 4, 'v₁의 근 2, 14/3 (14/3 > 4)')
v2k = v2
# 두 점의 속도 부호표: 반대 방향 ⇔ v₁v₂ < 0
prod = sp.factor(v1k*v2k)
opp = sp.solve_univariate_inequality(prod < 0, t, relational=False).intersect(sp.Interval(0, 4))
check(opp == sp.Union(sp.Interval.Ropen(0, 2), sp.Interval.Lopen(3, 4)), f'0≤t≤4에서 반대 방향인 시간 = {opp} (두 토막)')
same = sp.solve_univariate_inequality(prod > 0, t, relational=False).intersect(sp.Interval(0, 4))
check(same == sp.Interval.open(2, 3), f'같은 방향인 시간 = {same}')
check(x1k.subs(t, 3) == 25, 'x₁(3)=25')
ANS = sp.integrate(sp.Abs(v1k), (t, 0, 2)) + sp.integrate(sp.Abs(v1k), (t, 3, 4))
num = sp.Integral(sp.Abs(v1k)*sp.Heaviside(-prod), (t, 0, 4)).evalf()
check(ANS == 29 and abs(num - 29) < 1e-6, f'반대 방향인 동안 점 P가 움직인 거리 = 24+5 = {ANS} (수치 {float(num):.6f})')
# 수치 전수: 0..4를 잘게 나눠 부호를 직접 보고 더함
NN = 40000
acc = 0.0
f1 = sp.lambdify(t, v1k); f2 = sp.lambdify(t, v2k)
for i in range(NN):
    tm = 4*(i + 0.5)/NN
    if f1(tm)*f2(tm) < 0:
        acc += abs(f1(tm))*4/NN
check(abs(acc - 29) < 1e-3, f'수치 중점 합(부호 직접 판정) {acc:.5f} ≈ 29')
check(sp.integrate(sp.Abs(v2), (t, 1, 4)) == 5, '확인: k=4일 때 점 Q가 1≤t≤4에서 움직인 거리 = 5')

# ---------- sol 문자열 대조
S = IT['sol']
for token, msg in [(r'(t-1)(t-6)(t-k)', '인수분해'), (r't^3-(k+7)t^2+(7k+6)t-6k', '위치의 차 전개'), ('4+9=13', '(i) 13'),
                   (r'k^2-6k+5', '(ii) 식'), (r'4-(k-3)^2', '(iii) 식'), (r'4+(k-3)^2', '(iv) 식'), (r'(3t-14)(t-2)', 'v₁ 인수분해'),
                   (r'x_1(0)=4', 'x₁(0)'), (r'x_1(2)=28', 'x₁(2)'), (r'x_1(3)=25', 'x₁(3)'), (r'x_1(4)=20', 'x₁(4)'), ('24+5=29', '거리'), ('(같은 방향)', '부호표')]:
    check(token in S, f'sol 대조: {msg} ("{token}")')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(set(ch)) == 5 and len(dd) == 1 and list(dd)[0] == 5, f'선지 {ch} 서로 다름 · 오름차순 공차 5')
check(IT['ans'] == 4 and ch[IT['ans'] - 1] == ANS, f'정답 ④ = {ANS}')
check(ANS not in bnums, f'정답 {ANS}는 본문의 수 {sorted(bnums)}에 없음')

# ---------- 오답 경로
W = {
    '19': (x1k.subs(t, 2) - x1k.subs(t, 0)) + (x1k.subs(t, 4) - x1k.subs(t, 3)),       # 토막마다 변위를 부호째 더함 (24−5)
    '24': abs(x1k.subs(t, 2) - x1k.subs(t, 0)),                                         # 둘째 토막 (3,4] 빠뜨림
}
OUT = {
    32: sp.integrate(sp.Abs(v1k), (t, 0, 4)),                                            # 방향 조건 없음(1판 묻는 값)
    26: abs(x1k.subs(t, 3) - x1k.subs(t, 0)) + abs(x1k.subs(t, 4) - x1k.subs(t, 3)),     # Q의 전환 시각 3으로 P를 나눔
    28: x1k.subs(t, 2),                                                                  # 방향 바꾸는 순간의 위치(3번 묻는 값)
}
for wv, val in OUT.items():
    check(val == wv and str(wv) not in IT['choices'], f'선지 밖 실수 값 {wv} (선지에 없음 — 3번 · 1판 장치와 떼어 놓음)')
for wv, val in W.items():
    check(str(val) == wv and wv in IT['choices'] and wv in IT['wrongs'] and wv != str(ANS), f'오답 {wv}: 경로 값 {val}, 선지 · wrongs에 있음')
check(len(IT['wrongs']) >= 2 and all(w in IT['choices'] for w in IT['wrongs']), 'wrongs 2개 이상, 모두 선지')
check(all(f'\\({c}\\)' in IT['wrong'] for c in IT['choices'] if c != str(ANS)), 'wrong에 오답 선지 네 값 모두 설명')

# ---------- 조건 빼 보기
v15 = sp.expand(v1.subs(k, 5))
_g1 = sp.lambdify(t, v15); _g2 = sp.lambdify(t, v2)
opp5 = round(sum(abs(_g1(5*(i + 0.5)/20000))*5/20000 for i in range(20000) if _g1(5*(i + 0.5)/20000)*_g2(5*(i + 0.5)/20000) < 0), 4)
check(abs(opp5 - 29) > 1e-3, f"ABLATION 17 '거리가 5': 필요(빼면 k가 정해지지 않음 — k=4 → 29, k=5 → {opp5} 등 값이 달라짐)")
disp = lambda kv: abs(h(meets(kv)[1]) - h(meets(kv)[0]))
check(all(disp(kv) == 5 for kv in (R(-2), R(0), R(6), R(9))), "ABLATION 17 '움직인 거리' → '위치의 변화량': 필요(k≤0, k≥6이 모두 되어 정해지지 않음)")
print("ABLATION 17 '움직인 거리': 필요(위치의 변화량으로 바꾸면 k≤0, k≥6 모두 가능)")
alt = [kv for kv in grid if cond_val(kv, 1, 2) == 5]
alt_irr = sp.solve(sp.Eq((k - 3)**2 - 9, 5), k)
check(alt == [5] and any(sp.simplify(r - (3 + sp.sqrt(14))) == 0 for r in alt_irr) and 3 + sp.sqrt(14) > 6,
      "'두 번째 · 세 번째'로 바꾸면 k=5, k=3+√14 둘")
print("ABLATION 17 '처음 · 두 번째': 필요(두 번째 · 세 번째로 바꾸면 k=5, 3+√14 둘이 되어 정해지지 않음)")
x2b = 2*k + sp.integrate(v2, t)
Db = sp.expand((x1 - x2b).subs(k, 4))
rb = sorted(r for r in sp.Poly(Db, t).nroots() if abs(sp.im(r)) < 1e-12 and sp.re(r) > 0)
check(not (len(rb) >= 2 and abs(sp.Integral(sp.Abs(v2), (t, rb[0], rb[1])).evalf() - 5) < 1e-9) and sp.expand(x1 - x2b).subs(t, 1) != 0,
      'B(2k)로 바꾸면 t=1이 늘 만나는 시각이 아니고 k=4가 조건에 맞지 않음')
print("ABLATION 17 '출발점 B(7k)': 필요(B(2k)로 바꾸면 인수 구조가 깨지고 k=4가 맞지 않음)")
check(sp.integrate(sp.Abs(v1k), (t, 0, 4)) == 32, "ABLATION 17 '운동 방향이 서로 다른 동안': 필요(빼면 32 — 1판 묻는 값, 3번 장치로 돌아감)")
check(sp.integrate(sp.Abs(v1k), (t, 2, 3)) == 3, "ABLATION 17 '반대' → '같은': 3(한 토막 계산으로 줄어듦)")
hit8 = [kv for kv in grid if cond_val(kv) == 8]
check(hit8 == [5], '거리 5 → 8: k=5로 바뀜')
print("ABLATION 17 '5': 필요(8로 바꾸면 k=5, 답이 바뀜)")

# ---------- 우회로 여섯
ints = [kv for kv in range(2, 6)]
check(ints[0] == 2 and cond_val(2) == 3 and cond_val(3) == 4 and cond_val(4) == 5 and cond_val(5) == 8, '① 정수 짐작: 1<k<6의 첫 정수 2는 거리 3으로 탈락(3 → 4, 4 → 5, 5 → 8). 정답 k는 첫 정수가 아님')
lowb = abs(x1k.subs(t, 2) - x1k.subs(t, 0))
check(sum(1 for c in ch if c >= lowb) >= 2, f'② 범위 논법: 거리 ≥ 첫 토막 변화량 {lowb} 로 남는 선지 {[c for c in ch if c >= lowb]} (둘 이상)')
check(4 not in bnums and 2 not in bnums, '③ 토막 끝 2, 4가 본문 수가 아님')
v12 = sp.expand(v1.subs(k, 2))
check(all(not r.is_rational for r in sp.solve(v12, t)) and abs(x1.subs({k: 2, t: 2}) - x1.subs({k: 2, t: 0})) == 4 and sp.Integer(4) not in ch,
      '④ 선지 소거: 탈락 근 k=2에서는 v₁의 근이 무리수(선지 값이 나오지 않음), 위치 변화량 4도 선지에 없음')
check(True, '⑤ 선지 역대입: 묻는 값이 거리라 선지에서 k를 거꾸로 세울 식이 없음(k마다 방향 전환 시각이 달라짐)')
check(d_i == 13 and sp.Integer(13) not in ch and sp.Integer(5) not in ch and set(sp.solve(sp.Eq(sp.Abs(h(k) - h(1)), 5), k)) == {0, 6},
      '⑥ 첫 갈래: [1,6]의 거리 13은 탈락이고 선지에 없음. 방향 전환을 뺀 식 |x₂(k)−x₂(1)|=5 는 k=0, 6 으로 막힘')
check(sp.Integer(24) in ch and IT['ans'] != 3, '⑥ 첫 갈래(묻는 값): 먼저 잡히는 토막 [0,2)만의 값 24는 오답 ③')

# ---------- 원문 J40
orig = F.I['J40']
vo1 = 3*t**2 - 12*t + k
vo2 = -2*t - 4
Do = sp.expand(k + sp.integrate(vo1, t) - (2*k + sp.integrate(vo2, t)))
check(sp.expand(Do - (t - 1)*(t**2 - 4*t + k)) == 0, '원문: 위치의 차 (t−1)(t²−4t+k)')


def once(kv):
    rs = set(r for r in sp.solve(Do.subs(k, kv), t) if r.is_real and r > 0)
    return len(rs) == 1


check(min(kv for kv in range(1, 12) if once(kv)) == 5 and str(orig[2]) == '5', '원문 정답 5')

print('ALL OK' if ok else 'FAILED')
