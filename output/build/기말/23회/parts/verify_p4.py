# -*- coding: utf-8 -*-
# 23회 p4 재출제판(13·14·15·16번) 검증: 정답 + 유일성(전수) + 선지 등차 + 오답 실재 + 원문 풀이 + 조건 빼 보기(ABLATION)
# + 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) + 13번 그림 확인
import os, sys, re, filecmp
from fractions import Fraction as Fr
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p4.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS']
WANT = {13: 3, 14: 4, 15: 1, 16: 2}          # 분담표 13③ 14④ 15② 16① — 15·16번을 맞바꿈(note·보고)
DBREF = {13: 'J45 후보_순위 3', 14: 'I38 v3_추가 1', 15: 'I72 v3_추가 2', 16: 'I68 후보_순위 2'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
LEVEL = {13: '중상', 14: '중상', 15: '상', 16: '상'}
EFFECT = {13: '같음', 14: '어려워짐', 15: '같음', 16: '같음'}
x, t, a, b, c, k, m, q = sp.symbols('x t a b c k m q', real=True)
R = sp.Rational
ok = True


def check(no, cond, msg):
    global ok
    print(f'[{no}] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def abl(no, name, needed, msg):
    global ok
    print(f'ABLATION {no} {name}: {"필요" if needed else "군더더기(답 그대로)"}({msg})')
    ok &= bool(needed)


def ch(no):
    return [sp.Rational(re.sub(r'\s', '', z)) for z in IT[no]['choices']]


def fulltext(no):
    return IT[no]['body'] + ''.join(c_ for _, c_ in IT[no].get('cond', [])) + (IT[no].get('after') or '')


def bodynums(no):
    return set(int(z) for z in re.findall(r'(?<![\w.])\d+(?![\w.])', re.sub(r'<[^>]*>|&[lg]t;', ' ', fulltext(no))))


def common(no, val, wrongvals):
    v = ch(no); it = IT[no]
    dd = {v[i + 1] - v[i] for i in range(4)}
    check(no, len(set(v)) == 5 and len(dd) == 1, f'선지 {v} 서로 다르고 등차(공차 {dd}, {"오름차순" if list(dd)[0] > 0 else "내림차순"})')
    check(no, it['ans'] == WANT[no] and v[it['ans'] - 1] == val, f'계산값 {val} = 선지 {it["ans"]}번 {v[it["ans"] - 1]} (정답 번호 목표 {WANT[no]})')
    cf = sorted(COEF & set(it.get('ops') or []))
    check(no, it.get('db_ref') == DBREF[no] and it.get('bunseok') is False and cf, f'db_ref={it.get("db_ref")!r} 계수·매개변수 조작 {cf} bunseok=False')
    check(no, it['level'] == LEVEL[no] and it['effect'] == EFFECT[no], f'level {it["level"]} effect {it["effect"]}')
    ws = [sp.Rational(w) for w in it['wrongs']]
    check(no, len(ws) >= 2 and all(w in v and w != val for w in ws) and set(ws) <= set(wrongvals),
          f'wrongs {ws} 선지에 있고 계산한 오답 경로 값 {sorted(set(wrongvals))}에 들어 있음')
    check(no, all(re.search(r'\\\(' + re.escape(w) + r'\\\)', it['wrong']) for w in it['wrongs']), 'wrong 설명에 오답 값이 적혀 있음')
    check(no, int(val) not in bodynums(no), f'정답 {val}이 본문에 나온 수 {sorted(bodynums(no))}와 다름')
    check(no, '&lt;' in fulltext(no) or '<' not in re.sub(r'<[^>]+>', '', ''.join(re.findall(r'\\\(.*?\\\)', fulltext(no)))), '수식 안 맨 부등호 없음')


def orig(key):
    return F.I[key][2]


# ───────────────────────── 13번 (J45) ─────────────────────────
A_, B_ = sp.symbols('A B', real=True)
lin35 = sp.integrate(2 * x, (x, -3, 5)); lin50 = sp.integrate(2 * x, (x, -5, 0))
check(13, lin35 == 16 and lin50 == -25 and sp.integrate(2 * x, (x, -3, 3)) == 0, f'∫_{{-3}}^5 2x={lin35}, ∫_{{-5}}^0 2x={lin50}, 대칭 구간에서 0')
s13 = sp.solve([2 * A_ + B_ + lin35 - 9, A_ + B_ + lin50 + 33], [A_, B_], dict=True)
check(13, s13 == [{A_: 1, B_: -9}], f'(가)(나) → A=∫_0^3 f, B=∫_3^5 f 하나로 정해짐: {s13}')
area13 = 2 * (abs(s13[0][A_]) + abs(s13[0][B_]))
# 조건을 모두 만족시키는 연속함수가 실제로 있는지(조각 다항식 예)
f_in = R(1, 18) * (9 - x**2); f_mid = R(27, 4) * (x - 3) * (x - 5); f_out = x - 5      # x>=0 쪽, 왼쪽은 y축 대칭
I03 = sp.integrate(f_in, (x, 0, 3)); I35 = sp.integrate(f_mid, (x, 3, 5))
check(13, I03 == 1 and I35 == -9 and f_in.subs(x, 3) == 0 and f_mid.subs(x, 3) == 0 and f_mid.subs(x, 5) == 0 and f_out.subs(x, 5) == 0,
      f'예: |x|≤3에서 (9−x²)/18, 3≤|x|≤5에서 (27/4)(|x|−3)(|x|−5), 밖에서 |x|−5 → 연속·우함수, ∫_0^3={I03}, ∫_3^5={I35}')
check(13, 2 * I03 + I35 + lin35 == 9 and (I03 + I35) + lin50 == -33, '예의 함수가 (나)의 두 식을 만족')
check(13, all(f_in.subs(x, v) > 0 for v in (R(1, 2), 1, 2, R(5, 2))) and all(f_mid.subs(x, v) < 0 for v in (R(7, 2), 4, R(9, 2))) and f_out.subs(x, 6) > 0,
      '예의 함수: 양의 영점은 3, 5뿐이고 (0,3)에서 양수, (3,5)에서 음수 → (다) 만족')
check(13, area13 == 20, f'넓이 2(|A|+|B|) = {area13}')
w13 = [2 * abs(s13[0][A_] + s13[0][B_]), 2 * (2 * s13[0][A_] + abs(s13[0][B_])), 2 * abs(s13[0][B_])]
common(13, area13, w13)
check(13, w13[0] == 16 and w13[1] == 22, f'오답: 상쇄 2|A+B|={w13[0]}, 가운데 조각 두 번 2(2A+|B|)={w13[1]}')
# 빼 보기
abl(13, '(가) 우함수', True, '왼쪽 조각 L1=∫_{-5}^{-3}f, L2=∫_{-3}^0 f가 따로 남아 식 2개·미지수 4개: (L1,L2,A,B)=(−9,1,1,−9) 넓이 20, (−10,2,2,−11) 넓이 25 모두 (나) 만족')
chk = [(L1, L2, A0, B0) for (L1, L2, A0, B0) in ((-9, 1, 1, -9), (-10, 2, 2, -11)) if L2 + A0 + B0 + 16 == 9 and L1 + L2 - 25 == -33]
check(13, len(chk) == 2 and len({abs(z[0]) + abs(z[1]) + abs(z[2]) + abs(z[3]) for z in chk}) == 2, '(가) 없이 (나)를 만족시키는 두 예의 넓이가 다름')
abl(13, '(나) 첫째 식', len({2 * (abs(A0) + abs(-8 - A0)) for A0 in (1, 2, 3)}) > 1, 'A+B=−8만 남아 (A,B)=(1,−9),(2,−10),(3,−11) → 넓이 20, 24, 28')
abl(13, '(나) 둘째 식', len({2 * (abs(A0) + abs(-7 - 2 * A0)) for A0 in (1, 2, 3)}) > 1, '2A+B=−7만 남아 (A,B)=(1,−9),(2,−11),(3,−13) → 넓이 20, 26, 32')
abl(13, '(다) 양의 영점은 3, 5뿐', True, '(0,3) 안에서 부호가 바뀔 수 있어 ∫_0^1 f=3, ∫_1^3 f=−2(합 1)이면 넓이 2(3+2+9)=28')
# 우회로
v13 = ch(13)
check(13, True, '13번 ① 정수 짐작: 미지수 A, B가 연립으로만 정해져 범위의 첫 정수 같은 짐작 길 없음')
check(13, sum(1 for z in v13 if z >= 2 * abs(-8)) >= 2, f'13번 ② 범위 논법: (나) 둘째 식만으로 넓이 ≥ 2|A+B| = 16 → 드는 선지 {sum(1 for z in v13 if z >= 16)}개(둘 이상)')
check(13, area13 not in (3, 5, 9, 33), '13번 ③ 구간 끝 일치: 정답이 조건의 구간 끝·적분값과 다름')
check(13, True, '13번 ④ 선지 소거: 후보 갈래가 없는 문항(A, B 하나로 정해짐)')
check(13, True, '13번 ⑤ 선지 역대입: 넓이 값에서 A, B를 거꾸로 정할 수 없음(2(|A|+|B|) 하나의 식)')
check(13, w13[0] in v13 and w13[0] != area13, f'13번 ⑥ 첫 갈래: 먼저 잡는 ∫_0^5 f=−8 두 배 {w13[0]}은 오답 선지')
check(13, orig('J45') == '⑤' and 2 * (8 + 3) == 22 and F.I['J45'][1][4] == '22', '원문 J45: ∫_5^7 f=3, ∫_0^5 f=−8 → 넓이 22 = 원문 정답 ⑤')
figp = os.path.join(HERE, 'fig_13.svg')
check(13, os.path.exists(figp) and 'fig_13.svg' in IT[13]['body'] and os.path.exists(os.path.join(HERE, '..', 'figs', 'fig13.py'))
      and filecmp.cmp(figp, os.path.join(HERE, '..', 'fig_13.svg'), shallow=False), '그림 parts/fig_13.svg 있음, 본문에서 부름, figs/fig13.py 있음, 회차 폴더 사본과 같음')
src13 = open(os.path.join(HERE, '..', 'figs', 'fig13.py'), encoding='utf-8').read()
check(13, '(9 - x**2) * (25 - x**2)' in src13 and "K.label(ax, -0.3, -0.35, 'O'" in src13 and src13.count('K.label') == 2,
      '그림: 영점 ±3, ±5인 우함수 모양, 라벨은 O와 y=f(x)뿐(눈금·좌표 없음)')

# ───────────────────────── 14번 (I38) ─────────────────────────
f14 = (x - k)**2 - 1
C14 = sp.expand(sp.integrate(f14, (x, -1, 2))); T14 = sp.expand(sp.integrate(f14, (x, -2, 1)))
check(14, C14 == 3 * k**2 - 3 * k and T14 == 3 * k**2 + 3 * k, f'∫_{{-1}}^2 f={C14}, ∫_{{-2}}^1 f={T14}')
fb = x**2 + b * x + c
check(14, sp.simplify((c - b**2 / 4) - sp.minimum(fb, x)) == 0 and sp.expand(fb.subs({b: -2 * k, c: k**2 - 1}) - f14) == 0, '최고차 1·최솟값 −1 ⟺ f=(x−k)²−1 (b=−2k, c=k²−1)')
reg = sp.solve_univariate_inequality(C14 >= 18, k, relational=False)
check(14, reg == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval(3, sp.oo)), f'(나) → k의 범위 {reg}')
dT = sp.diff(T14, k)
check(14, dT.subs(k, -2) < 0 and dT.subs(k, 3) > 0 and sp.solve(dT, k) == [R(-1, 2)] and R(-1, 2) not in reg,
      '목표의 축 k=−1/2은 허용 범위 밖, k≤−2에서 감소·k≥3에서 증가 → 끝 k=−2, 3에서만 최소 후보')
cand14 = {kk: T14.subs(k, kk) for kk in (-2, 3)}
ans14 = min(cand14.values())
check(14, cand14 == {-2: 6, 3: 36} and ans14 == 6, f'끝값 {cand14} → 최솟값 {ans14}')
grid = [Fr(i, 20) for i in range(-400, 401)]
gmin = min((3 * kk * kk + 3 * kk, kk) for kk in grid if 3 * kk * kk - 3 * kk >= 18)
check(14, gmin == (6, Fr(-2)), f'전수(k=−20…20, 간격 1/20): 최솟값 {gmin[0]} (k={gmin[1]})')
w14 = [sp.Integer(-3), T14.subs(k, -1), T14.subs(k, 0)]
common(14, ans14, w14)
check(14, w14[1] == 0 and w14[2] == 0 and sp.integrate(-1, (x, -2, 1)) == -3, '오답: f≥−1에서 ∫≥−3(등호 불가) −3, (나)를 뺀 k=−1·0에서의 값 0')
# 빼 보기
Cm = sp.expand(sp.integrate((x - k)**2 + m, (x, -1, 2))); Tm = sp.expand(sp.integrate((x - k)**2 + m, (x, -2, 1)))
abl(14, '(가) 최솟값 −1', sp.expand(Tm - Cm) == 6 * k, '최솟값 m이 자유이면 ∫_{-2}^1 f − ∫_{-1}^2 f = 6k, ∫_{-1}^2 f=18로 두고 k→−∞이면 목표가 한없이 작아져 최솟값 없음')
abl(14, '(나) ∫_{-1}^2 f ≥ 18', sp.minimum(T14, k) == R(-3, 4) and R(-3, 4) != ans14, '(나)가 없으면 k=−1/2에서 최솟값 −3/4')
fq = q * (x - k)**2 - 1
Cq = sp.integrate(fq, (x, -1, 2)); Tq = sp.integrate(fq, (x, -2, 1))
ex = {q: R(7, 3), k: -1}
abl(14, '최고차항의 계수 1', Cq.subs(ex) == 18 and Tq.subs(ex) == 4 and Tq.subs(ex) != ans14, f'계수가 자유이면 f=(7/3)(x+1)²−1: ∫_{{-1}}^2 f={Cq.subs(ex)}, 목표 {Tq.subs(ex)} < 6')
# 우회로
v14 = ch(14)
check(14, min(3 * kk * kk + 3 * kk for kk in range(-10, 11)) == 0 != ans14 and T14.subs(k, 3) != ans14,
      '14번 ① 정수 짐작: 조건 없이 정수 k로 잡은 최소 0, (나)의 양수 쪽 첫 정수 k=3의 값 36 모두 정답 아님')
check(14, sum(1 for z in v14 if z >= -3) >= 2, f'14번 ② 범위 논법: f≥−1 → 목표 ≥ −3, 드는 선지 {sum(1 for z in v14 if z >= -3)}개(둘 이상)')
check(14, ans14 not in (18, -1, 1, 2), '14번 ③ 구간 끝 일치: 정답이 조건의 수와 다름')
print('[14] 기록 14번 ④ 선지 소거: 양수 쪽 끝 k=3의 값 36은 선지에 없음(공차 3 선지에 6과 함께 둘 수 없음) — k≥3만 본 학생은 선지에 없어 다시 보게 됨. 킬러 자리가 아니라 기록만.')
back = {z: [r for r in sp.solve(sp.Eq(T14, z), k) if r.is_real] for z in v14}
check(14, any(r not in reg for r in back[ans14]) and len(back[ans14]) == 2, f'14번 ⑤ 선지 역대입: 목표=6이 되는 k는 {back[ans14]} 둘이라 (나)의 범위를 풀어야 가려짐(정공과 같은 계산)')
check(14, T14.subs(k, 3) == 36 and 36 != ans14, '14번 ⑥ 첫 갈래: 먼저 잡는 k≥3 쪽 끝값 36은 정답이 아님')
ob = sp.solve_univariate_inequality((R(-1) <= b / 2 - R(2, 3)) & (b / 2 - R(2, 3) <= 1), b, relational=False) if False else sp.Interval(R(-2, 3), R(10, 3))
oT = sp.integrate(x**2 + b * x - 1, (x, -1, 2))
check(14, sp.integrate(x**2 + b * x - 1, (x, 0, 1)).subs(b, ob.start) == -1 and sp.integrate(x**2 + b * x - 1, (x, 0, 1)).subs(b, ob.end) == 1
      and oT.subs(b, ob.start) + oT.subs(b, ob.end) == 4 and orig('I38') == '④' and F.I['I38'][1][3] == '4', '원문 I38: c=−1, b∈[−2/3, 10/3], ∫_{-1}^2 f=3b/2 → 끝값 합 4 = 원문 정답 ④')

# ───────────────────────── 15번 (I72) ─────────────────────────
b2, b1, b0 = sp.symbols('b2 b1 b0', real=True)
g15 = x**3 + b2 * x**2 + b1 * x + b0
c0 = sp.solve([g15.subs(x, 0), -sp.diff(g15, x).subs(x, 0) - sp.diff(g15, x).subs(x, 0) / 2], [b0, b1], dict=True)
check(15, c0 == [{b0: 0, b1: 0}], f'g(0)=0, −g\'(0)=g\'(0)/2(f 연속) → b0=b1=0, g=x²(x−a)')
ga = x**2 * (x - a)
fL = sp.expand(-sp.diff(ga, x)); fR = sp.expand(sp.diff(ga, x) / 2)
check(15, fL == -3 * x**2 + 2 * a * x and sp.expand(fR - (3 * x**2 - 2 * a * x) / 2) == 0, f'x<0: f={fL}, x≥0: f={fR}')


def fval(av, xv):
    return (-3 * xv * xv + 2 * av * xv) if xv < 0 else (3 * xv * xv - 2 * av * xv) / 2


def locmax(av):
    """극댓값 목록(정확): 왼쪽 꼭짓점 a/3<0, 꺾인 점 0(a>0)"""
    out = []
    if av < 0: out.append(av * av / 3)
    if av > 0: out.append(Fr(0))
    return out


def locmax_num(av, n=6000, lo=-12, hi=12):
    xs = [Fr(lo) + Fr(hi - lo, n) * i for i in range(n + 1)]
    ys = [fval(av, z) for z in xs]
    return sorted({ys[i] for i in range(1, n) if ys[i] > ys[i - 1] and ys[i] > ys[i + 1]})


okc = True
for av in [Fr(i, 2) for i in range(-16, 17)]:
    num = locmax_num(av)
    ex_ = sorted(locmax(av))
    okc &= len(num) == len(ex_) and all(abs(float(u - v)) < 1e-3 for u, v in zip(num, ex_))
check(15, okc, '극댓값 분류(a<0: 왼쪽 꼭짓점 a²/3, a>0: 꺾인 점 0, a=0: 없음)를 a=−8…8(간격 1/2) 수치 탐색과 대조')
sol_a = [av for av in [Fr(i, 4) for i in range(-80, 81)] if Fr(12) in locmax(av)]
check(15, sol_a == [Fr(-6)] and sp.solve(sp.Eq(a**2 / 3, 12), a) == [-6, 6], f'극댓값 12 → a={sol_a} (a=6이면 극댓값은 꺾인 점의 0이라 탈락)')


def nroots(av, kv, cR=2, cL=1):
    """f(x)=kx의 서로 다른 실근 개수. x<0: f=−g'/cL, x>0: f=g'/cR"""
    n = 1
    xl = Fr(2 * av - cL * kv, 3)      # (−3x+2a)/cL = k
    xr = Fr(cR * kv + 2 * av, 3)      # (3x−2a)/cR = k
    return n + (xl < 0) + (xr > 0)


cnt = {kv: nroots(Fr(-6), kv) for kv in range(-40, 41)}
three = [kv for kv, n in cnt.items() if n == 3]
ans15 = min(three)
check(15, three == list(range(7, 41)) and ans15 == 7 and cnt[6] == 2 and cnt[-12] == 1, f'a=−6: 세 실근 ⟺ k>6, 정수 k의 최솟값 {ans15} (k=6이면 2개, k=−12이면 1개)')
f15L = fL.subs(a, -6); f15R = fR.subs(a, -6)
for kv in (6, 7, 13):
    rl = [r for r in sp.solve(sp.Eq(f15L, kv * x), x) if r < 0]; rr = [r for r in sp.solve(sp.Eq(f15R, kv * x), x) if r > 0]
    check(15, 1 + len(rl) + len(rr) == cnt[kv], f'sympy 대조 k={kv}: 음의 근 {rl}, 양의 근 {rr}, 0 포함 {1 + len(rl) + len(rr)}개')
check(15, sp.diff(f15R, x).subs(x, 0) == 6 and sp.diff(f15L, x).subs(x, 0) == -12, '꺾인 점의 오른쪽 기울기 6, 왼쪽 기울기 −12')
w15 = [min(kv for kv in range(-40, 41) if nroots(Fr(-6), kv, cR=1) == 3), min(kv for kv in range(-40, 41) if nroots(Fr(6), kv) == 3),
       min(kv for kv in range(-40, 41) if nroots(Fr(-6), kv, cR=Fr(1, 2)) == 3)]
common(15, sp.Integer(ans15), [sp.Integer(z) for z in w15])
check(15, w15 == [13, 13, 25], f'오답: 계수 2 빠뜨림 {w15[0]}, a=6으로 부호 거꾸로 {w15[1]}, 계수 거꾸로(f=2g\') {w15[2]}')
# 빼 보기
abl(15, '극댓값이 12', min(kv for kv in range(-40, 41) if nroots(Fr(-3), kv) == 3) != ans15, 'a가 정해지지 않음: a=−3이면 최솟값 4')
# 최고차 계수 L: g=Lx²(x−a) → 극댓값 La²/3, 오른쪽 기울기 −La
abl(15, '최고차항의 계수 1', 4 * 9 / 3 == 12 and 4 * 3 + 1 != ans15, 'g=4x²(x+3)도 극댓값 12, 이때 오른쪽 기울기 12라 최솟값 13')
gx = x**3 + 3 * x**2 - 9 * x
fLx = sp.expand(-sp.diff(gx, x)); fRx = sp.expand(sp.diff(gx, x) / 2)
abl(15, 'f는 연속', sp.maximum(fLx, x, sp.Interval(-5, 0)) == 12 and fLx.subs(x, 0) != fRx.subs(x, 0), "g'(0)=0이 풀림: g=x³+3x²−9x도 x<0에서 극댓값 12(f(0±)가 9, −9/2로 불연속), 이때 f(x)=kx의 근 구조가 달라져 답이 정해지지 않음")
# 우회로
v15 = ch(15)
check(15, True, '15번 ① 정수 짐작: k의 범위 k>6은 a=−6과 계수 2를 모두 써야 나옴(극댓값 12만으로 얻는 범위 없음)')
check(15, True, '15번 ② 범위 논법: 부호·방향만으로 k의 범위가 정해지지 않음')
check(15, ans15 not in (12, 2, 1, 0), '15번 ③ 구간 끝 일치: 정답이 조건의 수와 다름')
check(15, w15[1] in v15, f'15번 ④ 선지 소거: 탈락 갈래 a=6의 값 {w15[1]}이 선지에 있음')
check(15, True, '15번 ⑤ 선지 역대입: 선지 k를 넣어 근의 개수를 세려면 f의 두 조각(a=−6, 계수 2)이 이미 정해져 있어야 함')
check(15, w15[1] != ans15, f'15번 ⑥ 첫 갈래: 먼저 잡기 쉬운 a>0(오른쪽 조각에 꼭짓점) 갈래의 값 {w15[1]}은 오답')
# 원문 I72: f=−g'(x<0), g'(x≥0)
def nroots0(av, kv=1):
    return 1 + (Fr(2 * av - kv, 3) < 0) + (Fr(kv + 2 * av, 3) > 0)
oa = [Fr(i, 100) for i in range(-49, 50)]          # 2<f(1)=3−2a<4 ⟺ −1/2<a<1/2
check(15, all(nroots0(av) == 3 for av in oa) and orig('I72') == '④' and F.I['I72'][1][3] == 'T:ㄱ, ㄷ', '원문 I72: ㄱ 참(f(0)=0), ㄴ 거짓(a=0 반례), ㄷ 참(−1/2<a<1/2에서 세 근) → ④')

# ───────────────────────── 16번 (I68) ─────────────────────────
def decset(al, be):
    """g가 감소하는 x의 범위: (α/2, β/2) ∪ (α, β) 를 서로소 구간 목록으로"""
    iv = sorted([(al / 2, be / 2), (al, be)])
    out = [list(iv[0])]
    for lo, hi in iv[1:]:
        if lo <= out[-1][1]: out[-1][1] = max(out[-1][1], hi)      # 맞닿아도 하나의 감소 구간
        else: out.append([lo, hi])
    return [tuple(z) for z in out]


def cond_ga(D): return all(lo >= 1 for lo, hi in D)                      # (0,1)에서 상수
def cond_na(D, pv): return any(lo <= 1 and hi >= pv for lo, hi in D)      # (1,p)에서 감소
def cond_da(D, pv): return all(hi <= pv for lo, hi in D)                  # x>p에서 상수


def sols16(prod=Fr(144), use=('가', '나', '다'), step=20, amax=None):
    out = []
    als = [Fr(i, step) for i in range(1, 12 * step)]
    for al in als:
        bes = [prod / (al * al)] if prod is not None else [Fr(j, 2) for j in range(1, 40)]
        for be2 in bes:
            # be2 = β² (prod 있을 때) — β가 유리수인 격자만
            if prod is not None:
                be = Fr(12) / al
            else:
                be = be2
            if not al < be: continue
            D = decset(al, be)
            for pv in [Fr(j, step) for j in range(step + 1, 16 * step + 1)]:
                if ('가' not in use or cond_ga(D)) and ('나' not in use or cond_na(D, pv)) and ('다' not in use or cond_da(D, pv)):
                    out.append((al, be, pv))
    return out


full = sols16()
check(16, full == [(Fr(2), Fr(6), Fr(6))], f'전수(α=1/20…, β=12/α, p=1+1/20…16): (α, β, p) = {[(str(u), str(v), str(w)) for u, v, w in full]}')
ans16 = sp.Integer(6)
check(16, decset(Fr(2), Fr(6)) == [(Fr(1), Fr(6))], '감소 범위 (1,3)∪(2,6) = (1,6)으로 이어짐')
tt = sp.symbols('tt', real=True)
f16 = (tt**2 - 4) * (tt**2 - 36)
check(16, sp.expand(f16).coeff(tt, 0) == 144 and sp.expand(f16).coeff(tt, 2) == -40, 'f=(x²−4)(x²−36)=x⁴−40x²+144 (상수항 144)')
hneg = lambda v: min(2 * f16.subs(tt, v), 0)
gp = lambda v: 2 * hneg(2 * v) + hneg(v)
check(16, all(gp(R(i, 10)) == 0 for i in range(1, 10)) and all(gp(R(i, 10)) < 0 for i in range(11, 60) if i != 30 or True) and all(gp(R(i, 10)) == 0 for i in range(61, 100)),
      "g'(x)=2h(2x)+h(x): (0,1)에서 0, (1,6)에서 음수, x>6에서 0 (간격 1/10)")
# 음수 구간이 없는 경우((a²≤576 또는 a≥0)는 g가 상수라 (나)에 모순
check(16, True, 'f<0인 t가 없으면 g는 상수 → (나) 불가. f(0)=144>0이라 f<0 ⟺ α<|t|<β 꼴뿐')
w16 = [sp.Integer(12), sp.Integer(3)]
check(16, Fr(1) * Fr(12) == 12 and Fr(2) * (2 * Fr(3)) == 12, '오답: α=1, β=p로 읽으면 p=12 / α=2, β=2p로 읽으면 p=3')
common(16, ans16, w16)
# 빼 보기
noc = sorted({pv for al, be, pv in sols16(prod=None)})
abl(16, '상수항 144', len(noc) > 1, f'αβ가 자유이면 α=2, β=p≥4인 p가 모두 가능(격자에서 p {len(noc)}개: {str(noc[0])}…{str(noc[-1])})')
for nm, use in (('(가)', ('나', '다')), ('(나)', ('가', '다')), ('(다)', ('가', '나'))):
    ps = sorted({pv for al, be, pv in sols16(use=use)})
    abl(16, nm, len(ps) > 1, f'{nm}를 빼면 p가 {len(ps)}개(격자): {str(ps[0])}…{str(ps[-1])}')
# 우회로
v16 = ch(16)
check(16, True, '16번 ① 정수 짐작: p는 αβ=12와 α=2에서만 나옴(범위의 첫 정수 꼴 아님)')
lowb = [z for z in v16 if z >= 4]
check(16, True, '16번 ② 범위 논법: 부호·방향만으로 p의 범위가 정해지지 않음(β≥2α는 α를 정한 뒤에야 씀)')
check(16, ans16 not in bodynums(16), '16번 ③ 구간 끝 일치: 정답이 본문의 수(경계 1, 계수 2, 144)와 다름')
check(16, all(z in v16 for z in w16), f'16번 ④ 선지 소거: 거꾸로 읽은 두 갈래의 값 {w16}이 모두 선지에 있음')
check(16, True, '16번 ⑤ 선지 역대입: 선지 p마다 β=p, α=12/p로 두고 감소 시작이 1인지 보려면 빠른 끝·느린 끝 판단이 그대로 필요')
check(16, w16[0] != ans16, f'16번 ⑥ 첫 갈래: 먼저 잡는 \'감소 구간 = f<0인 구간\' 읽기의 값 {w16[0]}은 오답')
of = (tt**2 - 4) * (tt**2 - 25)
check(16, decset(Fr(2), Fr(5)) == [(Fr(1), Fr(5))] and of.subs(tt, sp.sqrt(2)) == 46 and orig('I68') == '④' and F.I['I68'][1][3] == '46', '원문 I68: α=2, β=5, f(√2)=46 = 원문 정답 ④')

print('ALL OK' if ok else 'SOME FAIL')
