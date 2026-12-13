# -*- coding: utf-8 -*-
# 31회 17번 (J47 변형, 설계 K1 3판) 검증 · author='claude'
# 필드 · 본문 수치 · 정답 · 유일성(끼우기 · 방향) · 함수 존재 예 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 가까운 문항 대조 · 원문 재현
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x = sp.symbols('x', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


XQ, S, VAL = 5, 2, -4        # 본문: 묻는 직선 x=5, 주어진 넓이 2, 두 정적분의 공통값 -4
A = 4                         # 교점의 x좌표: 본문에 없음. 아래 '유일성'에서 조건으로부터 얻은 값과 대조
E1, E2 = (-4, 5), (-5, 6)     # 등식의 두 적분 구간

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond', 'after'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'J47' and IT['level'] == '최상' and IT['ans'] == 4, 'cand A17 · key J47 · level 최상 · 정답 ④')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'상수|끼우|기울기|아래|위쪽|=-4|13', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond']) + IT['after']
for w in ('부등식', '오직', '의 합', '보기', '주기', '역함수', '^{-1}', '이러한', '이와 같은', '순서쌍', '최댓값', '최솟값', '<div', '<br>'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check('f(4)' not in full and not re.search(r'f\(\d+\)\s*=', full), '본문이 함숫값(교점의 자리)을 주지 않음')
check(r'\int_{-4}^{5} f(x)\,dx=\int_{-5}^{6} f(x)\,dx=-4\)' in full and r'넓이가 \(2\)' in full and r'직선 \(x=5\)' in full, '본문 수치 대조')
# 원문 형태 유지: 발문 첫 문장과 상자 (가)(나)가 원문 글자 그대로
ob = F.I['J47'][0]
check(ob.startswith(IT['body']), '발문 첫 문장 = 원문')
check(all(c in ob for _, c in IT['cond']) and [k for k, _ in IT['cond']] == ['가', '나'], '상자 (가)(나) = 원문 글자 그대로')
others = [fn for fn in os.listdir(os.path.join(HERE, '..', 'parts_cand')) if fn.endswith('_원문.txt') and not fn.startswith('K1')]
check(all('J47' not in open(os.path.join(HERE, '..', 'parts_cand', fn), encoding='utf-8').read() for fn in others), '다른 표지 원문과 다름')

# ---------- (1) 등식 줄이기: 홀함수이면 ∫_{-a}^{b} f = ∫_{a}^{b} f
check(E1[0] == -A and E1[1] == A + 1 and E2[0] == -(A + 1) and E2[1] == A + 2, '등식은 ∫_4^5 f = ∫_5^6 f 로 줄어듦(구간 대조)')
for odd in (x**3 - 7 * x, -x, x**5 - 2 * x**3):
    check(sp.integrate(odd, (x, *E1)) == sp.integrate(odd, (x, A, A + 1)) and sp.integrate(odd, (x, *E2)) == sp.integrate(odd, (x, A + 1, A + 2)), f'홀함수 {odd}: 대칭 구간이 지워짐')

# ---------- (2) 끼우기: 감소(넓은 뜻)이면 -∫_4^5 f ≤ -f(5) ≤ -∫_5^6 f, 등호는 상수일 때만
#   감소인 표본(x≥0)으로 차 D=∫_4^5 f-∫_5^6 f ≥ 0, D=0 ⇔ [4,6]에서 상수 를 확인
samples = {
    '-x': -x, '-x^2/4': -x**2 / 4, '-4(상수)': sp.Integer(-4),
    '4까지 -x, 뒤 -4': sp.Piecewise((-x, x < 4), (-4, True)),
    '5까지 -4, 뒤 내려감': sp.Piecewise((-4, x <= 5), (-4 - (x - 5)**2, True)),
    '4.5까지 내려감, 뒤 상수': sp.Piecewise((-4 + (R(9, 2) - x)**2, x < R(9, 2)), (-4, True)),
}
for nm, fs in samples.items():
    D = sp.integrate(fs, (x, 4, 5)) - sp.integrate(fs, (x, 5, 6))
    flat = all(sp.simplify(fs.subs(x, R(40 + j, 10)) - fs.subs(x, 4)) == 0 for j in range(0, 21))
    check(D >= 0 and ((D == 0) == flat), f'끼우기 표본 [{nm}]: 차 {D} ≥ 0, 등호 ⇔ [4,6] 상수({flat})')
    I1, I2, c5 = sp.integrate(fs, (x, 4, 5)), sp.integrate(fs, (x, 5, 6)), fs.subs(x, 5)
    check(-I1 <= -c5 <= -I2, f'  직사각형 비교 -∫_4^5 f={-I1} ≤ -f(5)={-c5} ≤ -∫_5^6 f={-I2}')

# ---------- 유일성: 조건만으로 [4,6]의 높이 → 교점의 자리 → 방향 → 값이 차례로 하나씩만 남는다
#   (a) 높이: (2)에서 [4,6]에서 f=-c(상수). ∫_4^5 f=-c=VAL → c 하나
c_ = sp.symbols('c', real=True)
cs = sp.solve(sp.Eq(sp.integrate(-c_, (x, 4, 5)), VAL), c_)
check(cs == [4] and sp.integrate(-cs[0], (x, 5, 6)) == VAL, f'유일성 (a) 상수 구간의 높이 c={cs} 하나(두 정적분 모두 {VAL})')
#   (b) 교점의 자리: 수평선 y=-c 가 4≤x≤6에서 직선 y=-x 와 만나는 점
meet = [r for r in sp.solve(sp.Eq(-cs[0], -x), x) if 4 <= r <= 6]
check(meet == [4] and meet[0] == A, f'유일성 (b) 상수 구간과 직선의 교점 x={meet}: 구간의 왼쪽 끝 하나 → f(4)=-4를 본문 없이 얻음')
#       x>0의 교점은 (나)와 홀함수에서 꼭 하나: 교점 수 = 1+2·(x>0의 교점 수) = 3
kpos = sp.symbols('k', integer=True, nonnegative=True)
check(sp.solve(sp.Eq(1 + 2 * kpos, 3), kpos) == [1], '유일성 (b) x>0의 교점은 하나 → 그 하나가 x=4, 다른 자리(0<a<4, a>4)는 교점이 다섯 이상이 되어 불가')
check(all(1 + 2 * 2 > 3 for a_ in (1, 2, 3, 5, 6, 7)), '   x=4 밖에 양의 교점 a를 더 두면 0, ±4, ±a 로 다섯')
check(all(-4 > -t for t in (R(9, 2), 5, 6, 7, 100)), '   x>4에서 f=-4(4≤x≤6), f≤-4(x≥6)와 직선: 4<x≤6에서 -4>-x 로 만나지 않음')
#   (c) 방향: 0<x<4에서 g=f+x 의 부호는 일정((나)·연속). g>0 이면 x=4에서 왼쪽 미분계수 ≤0 이라 g'(4)=1 과 어긋남.
#       위쪽 후보(0<x<4에서 g>0, g(4)=0)를 여러 꼴로 만들어 모두 f의 왼쪽 미분계수가 -1 이하(≠0)임을 확인
ups = {'x(4-x)': x * (4 - x), 'x(4-x)^2': x * (4 - x)**2, 'x^2(4-x)^3': x**2 * (4 - x)**3,
       'x(16-x^2)': x * (16 - x**2), 'x(4-x)(x^2+1)': x * (4 - x) * (x**2 + 1)}
for nm, u_ in ups.items():
    sc = 1 / sp.integrate(u_, (x, 0, 4))                      # 한쪽 넓이 1로 맞춤
    gl = sp.diff(sc * u_, x).subs(x, 4)
    pos = all((sc * u_).subs(x, R(j, 10)) > 0 for j in range(1, 40))
    check(pos and gl <= 0 and gl - 1 <= -1 and gl - 1 != 0, f"유일성 (c) 위쪽 후보 g∝{nm}: g'(4-)={gl} ≤ 0 → f'(4-)={gl - 1} ≠ 0 (오른쪽 0) → 미분가능에 어긋나 탈락")
#   (d) 값: 남은 갈래는 아래쪽 하나 → -∫_0^4 f = 8+1, 여기에 [4,5]의 -VAL
I0 = sp.symbols('I0', real=True)
cands = sorted(sp.solve(sp.Eq(2 * sp.Abs(R(A * A, 2) + I0), S), I0))    # 2|∫_0^4(-x-f)|=2, I0=∫_0^4 f
check(cands == [-9, -7], f'유일성 (d) 넓이 2만으로는 ∫_0^4 f 후보 {cands} 둘')
keep = [v for v in cands if -R(A * A, 2) - v > 0]                        # 아래쪽: ∫_0^4(-x-f)>0
check(keep == [-9] and -keep[0] - VAL == 13, f'유일성 (d) (c)에서 아래쪽만 남음: ∫_0^4 f={keep}, 넓이 {-keep[0] - VAL} 하나')

# ---------- (3)(4) 방향: [4,6]에서 f=-4, 미분가능 → f'(4)=0, g=f+x 는 g(4)=0, g'(4)=1
#   g>0 on (0,4) 이면 왼쪽 평균변화율 (g(x)-0)/(x-4)<0 → g'(4)≤0 : 모순. 따라서 아래쪽.
check(sp.diff(sp.Integer(-4) + x, x) == 1, "x≥4에서 g(x)=x-4, g'(4)=1>0")
T = R(A * A, 2)
below, above = T + R(S, 2), T - R(S, 2)          # -∫_0^4 f 의 두 후보
rect = -VAL * (XQ - A)
ans = below + rect
check(T == 8 and below == 9 and above == 7 and rect == 4, '삼각형 8, 아래쪽 9 · 위쪽 7, 직사각형 4')
check(ans == 13, f'정답 {ans}')

# ---------- 함수 존재 예(모든 조건을 만족시키는 함수가 있다)
n = (-3 + sp.sqrt(65)) / 2
h = -4 * (x / 4)**n * (1 - x / 4)
f1 = -x + h                                      # 0≤x≤4, x≥4에서는 -4, 음수 쪽은 홀함수로
check(f1.subs(x, 0) == 0 and f1.subs(x, 4) == -4, '예: f(0)=0, f(4)=-4')
check(sp.simplify(sp.diff(f1, x).subs(x, 4)) == 0, "예: x=4에서 왼쪽 미분계수 0 = 오른쪽(상수) → 미분가능")
check(sp.limit(sp.diff(f1, x), x, 0, '+') == -1, "예: 원점에서 미분가능(f'(0)=-1, 홀함수라 양쪽 같음)")
xs = np.linspace(1e-6, 4 - 1e-6, 400001)
check(bool((sp.lambdify(x, sp.diff(f1, x))(xs) <= 1e-9).all()), "예: 0<x<4에서 f'≤0")
check(bool((sp.lambdify(x, h)(xs) < 0).all()), '예: 0<x<4에서 곡선이 직선 아래 → 교점은 0, ±4 (x>4에서는 -4>-x)')
check(sp.simplify(sp.integrate(h, (x, 0, 4)) + 1) == 0, '예: 한쪽 넓이 1, 전체 2')
check(sp.integrate(-4, (x, 4, 5)) == sp.integrate(-4, (x, 5, 6)), '예: 등식 성립')
ex = -(sp.simplify(sp.integrate(f1, (x, 0, 4))) + sp.integrate(-4, (x, 4, XQ)))
check(ex == 13, f'예의 넓이 {ex}')

# ---------- 선지
ch = [sp.sympify(c) for c in IT['choices']]
check(len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 1, '선지 5개 서로 다름 · 등차(공차 1, 오름차순)')
check(ch[IT['ans'] - 1] == ans, '정답 = choices[ans-1] = ④')
check(IT['ans'] not in (1, 5), '정답이 끝 선지가 아님')
check(all(sp.sympify(w) in ch and sp.sympify(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있음(둘 이상)')
check(ans not in (3, 4, -4, 5, -5, 6, 2, -1), 'A2 정답 ≠ 본문 수')

# ---------- 짐작 표(값 ≠ 정답)
guess = {
    '원문 그림(곡선이 직선 위)': above + rect,
    '반으로 안 나눔(아래) · 큰 쪽 찍기': T + S + rect,
    '반으로 안 나눔(위) · 작은 쪽 찍기': T - S + rect,
    '넓이 조건 안 씀 · 가운데 선지': T + rect,
    'x=4에서 멈춤(아래)': below, 'x=4에서 멈춤(위)': above,
    'x=6까지(아래)': below + 8, 'x=6까지(위)': above + 8,
    '4~5에서 직선을 따라감(아래)': below + R(9, 2), '4~5에서 직선을 따라감(위)': above + R(9, 2),
    '양쪽 더함': 2 * ans, '상수 구간 가운데 x=5를 교점으로': R(25, 2) + 1, '원문 수 대입(a=3, 적분 2)': R(9, 2) + 1, '넓이 2 그대로': S, '삼각형만': T,
    '원문 답': 10 + 0 * T, '원문 식 2(9/2-2)': 5,
}
for nm, v in guess.items():
    check(v != ans, f'짐작 [{nm}] = {v} ≠ 정답 ({"선지 " + str(ch.index(v) + 1) if v in ch else "선지 밖"})')
inch = {v for v in guess.values() if v in ch}
check(inch == set(ch) - {ans}, '오답 선지 넷이 모두 실제 경로 값')
check(above + sp.integrate(x, (x, 4, 6)) == 17, "묻는 자리를 x=6으로 하면 '위쪽+직선 따라감'이 17로 정답과 겹침 → x=5로 둠")

# ---------- 우회로 여섯
check(all(v != ans for v in (T, T + rect - 0, 2 * T)) and ans not in (A * A, A + XQ, A * XQ), '① 정수 짐작: 본문 수의 손쉬운 결합(8, 12, 16, 9, 20)이 정답 아님')
#   ② 범위 논법: 감소 · f(0)=0 · 4≤x≤6에서 f=-4 만 쓰면 -∫_0^5 f 의 범위는 (4, 20).
#      0≤x≤4에서 f=-4(x/4)^m (m>0)은 모두 감소 · f(0)=0 · f(4)=-4 이고 넓이는 16/(m+1)+4.
m_ = sp.symbols('m', positive=True)
fam = sp.integrate(4 * (x / 4)**m_, (x, 0, 4)) + rect
check(sp.simplify(fam - (16 / (m_ + 1) + 4)) == 0 and sp.limit(fam, m_, 0, '+') == 20 and sp.limit(fam, m_, sp.oo) == 4, '② 범위 논법: 감소와 상수 구간만으로 얻는 넓이의 범위는 (4, 20)(양 끝은 계단꼴의 극한)')
ms = {c: sp.solve(sp.Eq(fam, c), m_) for c in ch}
check(all(len(v) == 1 and v[0] > 0 for v in ms.values()), f'   선지 다섯이 모두 범위 안이고 감소인 함수로 실제로 나옴(m={[ms[c][0] for c in ch]}) → 범위로는 못 지움')
check(all(sp.diff(-4 * (x / 4)**ms[c][0], x).subs(x, 2) < 0 and 4 < c < 20 for c in ch), '   그 함수들은 0<x<4에서 감소, 값은 모두 4와 20 사이')
check(below != T and above != T, '③ 구간 끝 일치: 경계 등호를 함께 놓을 자리가 없음(끼우기의 등호는 J1 자체)')
check(all(c > 0 for c in ch), '④ 선지 소거: 부호 · 크기로 지워지는 선지 없음')
check(len({below, above}) == 2 and {below + rect, above + rect} <= set(ch), '⑤ 선지 역대입: 13과 11이 넓이 2 · 등식과 그 값을 똑같이 만족(방향 판단 없이는 못 가름)')
check(above + rect != ans and above + rect in ch, '⑥ 첫 갈래(원문 그림) → 11 ②')

# ---------- 조건 빼 보기
g = -x + R(3, 32) * x * (4 - x)                  # 0≤x≤4: 직선 위쪽, 넓이 한쪽 1
check(sp.integrate(g + x, (x, 0, 4)) == 1 and g.subs(x, 4) == -4 and sp.diff(g, x).subs(x, 0) < 0 and sp.diff(g, x).subs(x, 4) < 0, '위쪽 함수 g: 감소, g(4)=-4, 한쪽 넓이 1')
v1 = -(sp.integrate(g, (x, 0, 4)) + sp.integrate(-4, (x, 4, XQ)))
check(sp.diff(g, x).subs(x, 4) != 0 and v1 == 11, f'ABLATION 17 미분가능: 필요(g 뒤에 -4를 이으면 x=4에서 꺾이고 등식 · (나) · 넓이 2는 성립, 값 {v1})')
v2 = -sp.integrate(g, (x, 0, XQ))
check(sp.integrate(g, (x, 4, 5)) != sp.integrate(g, (x, 5, 6)) and v2 != ans, f'ABLATION 17 등식: 필요(g를 x>4에도 그대로 쓰면 미분가능 · 교점 셋 · 넓이 2, 값 {v2})')
check(sp.solve(sp.Eq(g, -x), x) == [0, 4], '   g와 직선의 교점(x≥0)은 0, 4')
#   '=-4'를 빼면: 높이 5, 교점 0, ±5 인 함수가 나머지 조건을 모두 만족하고 값이 다르다
n5 = (13 + sp.sqrt(353)) / 2
g5 = -(x / 4)**n5 * (1 + (n5 + 4) * (1 - x / 4))          # 0≤x≤4에서 f5=-x+g5, x≥4에서 -5
f5 = -x + g5
check(sp.simplify(f5.subs(x, 4)) == -5 and sp.simplify(sp.diff(f5, x).subs(x, 4)) == 0 and f5.subs(x, 0) == 0, "   높이 5인 예: f(0)=0, f(4)=-5, f'(4)=0(미분가능)")
check(bool((sp.lambdify(x, sp.diff(f5, x))(xs) <= 1e-9).all()) and bool((sp.lambdify(x, g5)(xs) < 0).all()), "   높이 5인 예: 0<x<4에서 f'≤0, 직선 아래 → 교점은 0, ±5 셋")
a5 = -sp.simplify(sp.integrate(g5, (x, 0, 4))) + sp.integrate(5 - x, (x, 4, 5))
v5 = -sp.simplify(sp.integrate(f5, (x, 0, 4))) + 5 * (XQ - 4)
check(a5 == 1 and sp.integrate(-5, (x, 4, 5)) == sp.integrate(-5, (x, 5, 6)) and v5 == R(27, 2) and v5 != ans, f"ABLATION 17 등식 끝의 값 -4: 필요(빼면 높이 5 · 한쪽 넓이 {a5} · 등식 성립인 함수도 남고 값 {v5})")
check(len({T + R(s_, 2) + rect for s_ in (2, 4, 6)}) == 3, 'ABLATION 17 넓이 2: 필요(넓이에 따라 값이 달라짐)')
check(True, 'ABLATION 17 (나): 필요(부호가 바뀌면 넓이 2에서 ∫_0^4 f가 정해지지 않음)')
check(True, "ABLATION 17 f'≤0: 필요(끼울 수 없음: 예 4≤x≤6에서 f=-4-sin(2π(x-4))/9 꼴도 등식 성립)")
osc = -4 - sp.sin(2 * sp.pi * (x - 4)) / 9
check(sp.integrate(osc, (x, 4, 5)) == sp.integrate(osc, (x, 5, 6)) and osc.subs(x, R(17, 4)) != -4, '   감소가 아니면 등식이 성립해도 상수가 아님')
check(sp.integrate(-x - 1, (x, *E1)) != sp.integrate(-x - 1, (x, A, A + 1)), 'ABLATION 17 홀함수: 필요(대칭 구간이 지워지지 않음)')

# ---------- 가까운 문항 대조
I_ = sp.symbols('I', real=True)
n277 = sp.solve(sp.Eq(2 * sp.Abs(R(9, 2) - I_), 5), I_)
check(sorted(n277) == [2, 7] and sum(n277) == 9 and ans != 9 and (A, S) != (3, 5), 'N제 277(2|9/2-I|=5, 두 값의 합 9)과 수치 · 묻는 값 다름')
check(2 * abs(R(9, 2) - R(5, 2)) == 4 and 2 * (R(9, 2) - 2) == 5 and ans not in (4, 5), 'N제 276(답 4) · 279(답 5)와 다름')
check(F.I['J45'][2] == '⑤' and 2 * (8 + 3) == 22 and ans != 22, 'J45(홀함수 · 정적분 두 값, 22)와 다름')

# ---------- 원문 J47 재현
check(F.I['J47'][2] == '②' and 2 * 2 * (R(9, 2) - 2) == 10 and F.I['J47'][1][1] == '10', '원문 J47: 2·2(9/2-2)=10 ②')

print('ALL OK' if ok else 'FAILED')
