# -*- coding: utf-8 -*-
# p3.py (23회 9·10·11·12번, 재출제) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
# · 우회로 여섯 가지(① 정수 짐작 ② 범위 논법 ③ 구간 끝 일치 ④ 선지 소거 ⑤ 선지 역대입 ⑥ 첫 갈래 정답) 번호마다 · 이전 판(parts_opus)과 다른지
import os, re, sys
import sympy as sp
from sympy import symbols, Rational, diff, solve, expand, factor, Poly, sqrt

x = symbols('x', real=True)
t = symbols('t', real=True)
k = symbols('k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
# 분담표 목표는 9 ④ · 10 ① · 11 ⑤ · 12 ②. 11번은 오름차순 선지에서 ⑤가 될 수 없어(범위를 줄인 최댓값 < 습관 오답) 11·12번을 맞바꿈
WANT = {9: 4, 10: 1, 11: 2, 12: 5}
DBREF = {9: 'M16 후보_순위 3', 10: 'M45 후보_순위 2', 11: 'M7 후보_순위 2', 12: 'M29 후보_순위 2'}
KEYS = {9: 'M16', 10: 'M45', 11: 'M7', 12: 'M29'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [val(c) for c in IT[n_]['choices']]

def rroots(expr, var):
    return sp.real_roots(Poly(expr, var))

def gmin(expr, var):
    """최고차 계수가 양수인 짝수차 다항식의 실수 전체 최솟값과 최소점"""
    cr = sorted(set(rroots(diff(expr, var), var)))
    vals = [(sp.nsimplify(sp.simplify(expr.subs(var, r))), r) for r in cr]
    m = min(v for v, _ in vals)
    return m, [r for v, r in vals if sp.simplify(v - m) == 0]

def maxmin_on(expr, var, lo, hi):
    pts = [lo, hi] + [r for r in set(rroots(diff(expr, var), var)) if lo < r < hi]
    vs = [sp.nsimplify(expr.subs(var, p)) for p in pts]
    return max(vs), min(vs)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(COEF & set(it['ops']), f'{n_}번 ops에 계수·매개변수 자리 조작(OP11·12·28·38·51) 있음')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it and 'ㄱ' not in text(it) and '보기' not in text(it), f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = text(it)
    ok('<br' not in txt and '<div' not in txt and '<img' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문 수식에 맨 부등호 없음')
    ok('cond' not in it and not it.get('after'), f'{n_}번 상자 없음, 질문이 본문 끝')
    q = it['body']
    ok(q.count('?') == 1 and re.search(r'\?\s*(\(단,.*\))?\s*$', q) and '합은' not in q and '곱은' not in q, f'{n_}번 묻는 값 하나(여러 값의 합·곱 아님)')
    ok('cases' not in txt, f'{n_}번 조각함수 없음')
    ok(not re.search(r'척도|임의의 양수', txt), f'{n_}번 척도 문자 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 2, 4, 5], '9–12번 정답 번호 집합 {①②④⑤} = 분담표 집합(11·12번 자리만 맞바꿈)')
# 머리 주석에 풀이 없음(정답 값·매개변수·갈래 구조)
head = ''.join(l for l in open(os.path.join(HERE, 'p3.py')).read().splitlines(True)[:4] if l.startswith('#'))
ok(not re.search(r'정답|최솟값|최댓값|극[대소]|=\s*-?\d', head), 'p3.py 머리 주석에 풀이 없음')
# 소재·장치 배치
ok('넓이' in text(IT[11]) and not any('넓이' in text(IT[n_]) for n_ in (9, 10, 12)), '넓이 소재는 11번뿐(같은 쪽 넓이 하나)')
ok('접선' in text(IT[12]) and not any('접선' in text(IT[n_]) for n_ in (9, 10, 11)), '접선 소재는 12번뿐')
ok('개수' in IT[12]['body'] and not any(re.search(r'개수|실근|교점', text(IT[n_])) for n_ in (9, 10, 11)), '수평선·삼차함수 교점 개수 장치는 12번뿐')
ok(not any(re.search(r'\\int', text(IT[n_])) for n_ in IT), '적분함수(15번 소재) 없음')
ok('\\(x\\)축의 방향으로 \\(3\\)만큼' in text(IT[9]) and not re.search(r'축의 방향으로', text(IT[10])) and '-k\\le x\\le k' in text(IT[10]), '9번(x축 방향 이동, 모든 실수)과 10번(구간 끝에 놓인 k) 장치가 다름')
ok('√' not in text(IT[11]) and 'sqrt' not in text(IT[11]), '11번 √ 없음(다항함수만)')
# 이전 판(parts_opus/p3.py)과 설정·수치·묻는 값이 다름
po = os.path.join(HERE, '..', 'parts_opus', 'p3.py')
if os.path.exists(po):
    no = {}; exec(open(po).read(), no); OP = no['ITEMS']
    def fml(s_): return set(re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', s_, re.S))
    for n_ in IT:
        qa = IT[n_]['body'].rsplit('때,', 1)[-1] if '때,' in IT[n_]['body'] else IT[n_]['body'][-60:]
        qb = OP[n_]['body'].rsplit('때,', 1)[-1] if '때,' in OP[n_]['body'] else OP[n_]['body'][-60:]
        ok(IT[n_]['choices'] != OP[n_]['choices'] and IT[n_]['body'] != OP[n_]['body'], f'{n_}번 이전 판과 본문·선지가 다름')
        if n_ != 11:
            ok(re.sub(r'\s', '', qa) != re.sub(r'\s', '', qb), f'{n_}번 이전 판과 묻는 문장이 다름')
    ok('x^4-4x^2+4' not in IT[9]['body'] and 'x좌표' in re.sub(r'\\\(x\\\)', 'x', IT[9]['body']), '9번: 이전 판(우함수 (x²−2)², k의 최댓값) → 비대칭 사차·만나는 점의 x좌표')
    ok('최댓값' in IT[10]['body'] and '최솟값' in OP[10]['body'], '10번: 이전 판(k의 최솟값, 상수항 문자) → 구간 끝 k의 최댓값')
    ok('g(x)' not in IT[11]['body'] and 'g(x)' in OP[11]['body'], '11번: 이전 판(두 포물선) → 이차함수 하나와 대칭축')
    ok("f'" not in IT[12]['body'] and '자연수' in IT[12]['body'] and '개수는' not in IT[12]['body'], '12번: 이전 판(f′ 조건, 정수 a의 개수) → 곡선의 상수항 a, 자연수 a의 최솟값')

def chk(n_, v0, d0=1):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) == d0, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    body_nums = {Rational(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M16): f=x⁴−6x²+8x, g = x축 대칭 후 (3, k) 평행이동 = −f(x−3)+k, f≥g ⇔ f(x)+f(x−3)≥k
# =====================================================================
f9 = x**4 - 6 * x**2 + 8 * x
ok('x^4-6x^2+8x' in IT[9]['body'], '9번 본문 함수 = 검증 함수')
g9 = -f9.subs(x, x - 3) + k
u = symbols('u', real=True)
ok(sp.simplify(g9.subs(x, u + 3) - (-f9.subs(x, u) + k)) == 0, '9번 g(x)=−f(x−3)+k: 점 (u, f(u)) → (u, −f(u)) → (u+3, −f(u)+k)')
h9 = expand(f9 - g9 + k)            # f − g = h9 − k
ok(h9 == 2 * x**4 - 12 * x**3 + 42 * x**2 - 56 * x + 3, '9번 f(x)+f(x−3)=2x⁴−12x³+42x²−56x+3')
ok(expand(diff(h9, x) - 4 * (x - 1) * (2 * x**2 - 7 * x + 14)) == 0 and sp.discriminant(2 * x**2 - 7 * x + 14, x) < 0, "9번 h′=4(x−1)(2x²−7x+14), 이차 인수는 판별식<0 → 임계점 x=1 하나")
m9, at9 = gmin(h9, x)
ok(m9 == -21 and at9 == [1], f'9번 h의 최솟값 −21, 최소점 x=1 하나')
ok(expand(h9 + 21 - 2 * (x - 1)**2 * (x**2 - 4 * x + 12)) == 0 and sp.discriminant(x**2 - 4 * x + 12, x) < 0, '9번 k=−21일 때 f−g=2(x−1)²(x²−4x+12): 만나는 점은 x=1 하나')
# k의 최댓값 −21 전수: k=−21 성립, k>−21이면 x=1에서 깨짐, k<−21이면 만나는 점 없음
ok(all((h9 + 21).subs(x, Rational(i, 7)) >= 0 for i in range(-60, 61)) and (h9 + Rational(2099, 100)).subs(x, 1) < 0, '9번 k=−21에서 성립, k>−21이면 x=1에서 실패 → 최댓값 −21')
A9 = at9[0]
chk(9, A9)
# 오답
m9f, at9f = gmin(f9, x)
ok(expand(diff(f9, x) - 4 * (x - 1)**2 * (x + 2)) == 0 and m9f == -24 and at9f == [-2], "9번 f′=4(x−1)²(x+2): f의 최솟값 −24, 최소점 −2 (x=1은 극값 아님)")
ok(at9f == [-2] and val(IT[9]['wrongs'][0]) == -2, '9번 오답 −2: x축 방향 이동을 놓쳐 2f≥k → f의 최소점')
ok(gmin(expand(f9 + f9.subs(x, x + 3)), x)[1] == [-2], '9번 오답 −2(둘째 경로): 이동 방향을 반대로 보아 f(x)+f(x+3)의 최소점')
# 빼 보기
print('ABLATION 9 x축의 방향으로 3만큼: 필요(없으면 2f≥k, 만나는 점 x=−2)')
for pv in (1, 2, 4):
    ok(gmin(expand(f9 + f9.subs(x, x - pv)), x)[1] != [1], f'9번 이동량이 {pv}이면 최소점이 1이 아님')
print('ABLATION 9 x축에 대하여 대칭이동: 필요(없으면 f(x)−f(x−3)≥k, 좌변이 삼차라 최댓값 없음)')
ok(Poly(expand(f9 - f9.subs(x, x - 3)), x).degree() == 3, '9번 대칭이동이 없으면 차가 삼차(k의 최댓값 없음)')
print('ABLATION 9 k의 값이 최대일 때: 필요(k<−21이면 두 곡선이 만나지 않음 → 점이 정해지지 않음)')
ok(len(rroots(h9 + 22, x)) == 0, '9번 k=−22이면 f−g>0, 만나는 점 없음')
print('ABLATION 9 모든 실수 x에 대하여 f(x)≥g(x): 필요(없으면 k가 정해지지 않음)')
# 우회로 여섯 가지
v9 = CH(9)
#  ① 정수 짐작: 선지가 모두 정수 x. h를 세우지 않고 f′=0의 근(1, −2)만 보면 둘이 남고, f의 최소점(−2)을 고르는 짐작은 오답
ok({1, -2} <= set(v9) and at9f == [-2], '9번 ① 정수 짐작: f′=0의 근 1·−2가 모두 선지, f가 최소인 −2를 고르는 짐작은 오답')
#  ② 범위 논법: h′(0)=−56<0<h′(2)=32 → 최소점이 0과 2 사이라는 것만으로는 x=1이 정해지지 않음(선지는 정수라 1 하나가 남지만 이는 h′의 부호 계산 = 정공의 일부)
ok(diff(h9, x).subs(x, 0) < 0 < diff(h9, x).subs(x, 2), '9번 ② 범위 논법: h′(0)<0<h′(2)는 h를 세운 뒤에야 얻음(정공과 같은 계산)')
#  ③ 구간 끝 일치: 구간 조건 없음. 이동량 3은 선지에 없고 정답 1과 다름
ok(3 not in v9, '9번 ③ 구간 끝 일치 없음(정의역 전체, 이동량 3은 선지 밖)')
#  ④ 선지 소거: 갈래(이동 반영 1 / 원문 습관 2f≥k의 −2)의 값이 모두 선지에
ok(1 in v9 and -2 in v9, '9번 ④ 선지 소거: 두 갈래 값 1, −2가 모두 선지에')
#  ⑤ 선지 역대입: 선지 x마다 '두 곡선이 접하는가'(h′(x)=0)를 보려면 h′가 필요 — 정공과 같은 일
ok([xv for xv in v9 if diff(h9, x).subs(x, xv) == 0] == [1], '9번 ⑤ 선지 역대입: h′(x)=0인 선지는 1뿐, 판정에 h′가 필요(정공보다 싸지 않음)')
#  ⑥ 첫 갈래 정답 금지: 원문 습관(2f≥k, f의 최소점) −2는 오답
ok(at9f[0] != A9, '9번 ⑥ 첫 갈래(원문 습관 2f≥k) 값 −2는 오답')
# 원문: f=x⁴−3x³+x², 2f≥k → k≤2·min f = −8
fo16 = x**4 - 3 * x**3 + x**2
ok(2 * gmin(fo16, x)[0] == -8, '9번 원문 정답 k=−8 (②)')

# =====================================================================
# 10번 (M45): −k≤x≤k에서 −36 ≤ x³−27x+10 ≤ 36 → 양수 k의 최댓값
# =====================================================================
f10 = x**3 - 27 * x + 10
B10 = 36
ok('x^3-27x+10' in IT[10]['body'] and '-36\\le' in IT[10]['body'] and '\\le36' in IT[10]['body'], '10번 본문 함수·띠 = 검증 값')
ok(expand(diff(f10, x) - 3 * (x + 3) * (x - 3)) == 0 and f10.subs(x, -3) == 64 and f10.subs(x, 3) == -44, "10번 f′=3(x+3)(x−3), 극댓값 64(x=−3), 극솟값 −44(x=3): 둘 다 띠 밖")
def holds(kv):
    M_, m_ = maxmin_on(f10, x, -kv, kv)
    return M_ <= B10 and m_ >= -B10
grid = [Rational(i, 50) for i in range(1, 401)]            # 0<k≤8 전수 격자
good = [kv for kv in grid if holds(kv)]
ok(good == [kv for kv in grid if kv <= 1], '10번 부등식이 성립하는 k는 0<k≤1 (격자 전수, k≤8)')
ok(f10.subs(x, -1) == 36 and f10.subs(x, 2) == -36, '10번 f(−1)=36, f(2)=−36')
ok(expand(-(f10.subs(x, -k)) + 36 - (k - 1) * (k**2 + k - 26)) == 0 and expand(f10.subs(x, k) + 36 - (k - 2) * (k**2 + 2 * k - 23)) == 0, '10번 36−f(−k)=(k−1)(k²+k−26), f(k)+36=(k−2)(k²+2k−23)')
ok(all((kv**2 + kv - 26) < 0 and (kv**2 + 2 * kv - 23) < 0 for kv in [Rational(i, 10) for i in range(1, 30)]), '10번 0<k<3에서 k²+k−26<0, k²+2k−23<0')
A10 = max(good)
ok(A10 == 1 and not holds(Rational(101, 100)), '10번 k의 최댓값 1')
chk(10, A10)
# 오답 2: 오른쪽 끝만 봄
right_only = max(kv for kv in grid if kv < 3 and -B10 <= f10.subs(x, kv) <= B10)
ok(right_only == 2, '10번 오답 2: 오른쪽 끝 x=k의 값만 보면 k≤2')
# 빼 보기
print('ABLATION 10 −k≤x≤k(왼쪽 끝도 −k): 필요(구간이 0≤x≤k이면 최댓값 2)')
ok(max(kv for kv in grid if (lambda Mm: Mm[0] <= B10 and Mm[1] >= -B10)(maxmin_on(f10, x, 0, kv))) == 2, '10번 구간이 0≤x≤k이면 2')
print('ABLATION 10 위쪽 부등식(≤36): 필요(없으면 f(k)≥−36만 남아 최댓값 2)')
ok(max(kv for kv in grid if maxmin_on(f10, x, -kv, kv)[1] >= -B10) == 2, '10번 위쪽 부등식이 없으면 2')
print('ABLATION 10 아래쪽 부등식(−36≤): 답은 그대로 1 — 원문과 같은 꼴(원문도 위쪽 부등식을 빼면 15 그대로). 어느 끝이 먼저 걸리는지 가리는 판단의 재료이고 오답 2의 근거')
ok(max(kv for kv in grid if maxmin_on(f10, x, -kv, kv)[0] <= B10) == 1, '10번 아래쪽 부등식이 없어도 1(양쪽 띠는 원문 꼴 유지)')
print('ABLATION 10 띠의 값 36: 필요(35이면 근이 유리수가 아니고 값이 달라짐)')
ok(max(kv for kv in grid if (lambda Mm: Mm[0] <= 35 and Mm[1] >= -35)(maxmin_on(f10, x, -kv, kv))) < 1, '10번 띠가 ±35이면 최댓값이 1보다 작음')
# 우회로
v10 = CH(10)
#  ① 정수 짐작: 극값이 띠 밖이라는 것만으로 얻는 범위 0<k<3의 정수는 1, 2. 첫 정수 1이 정답과 같다 — 다만 '최댓값'을 묻는 문항이라 큰 쪽 2부터 확인하게 되고, 2는 f(−2)=56>36으로 탈락함을 계산해야 함
ok(f10.subs(x, -2) == 56 and holds(1) and not holds(2), '10번 ① 정수 짐작: 범위 안 정수 1·2 가운데 2는 f(−2)=56으로 탈락(왼쪽 끝 계산이 있어야 갈림) [기록: 첫 정수 1이 정답]')
#  ② 범위 논법: 극값 64>36 → k<3만으로는 선지 1, 2 두 개가 남음
ok([v for v in v10 if v < 3] == [1, 2], '10번 ② 범위 논법: k<3만으로는 선지 1·2가 남음(둘 이상)')
#  ③ 구간 끝 일치: 조건에 주어진 구간 끝 없음(k가 곧 구간 끝). 극점 3은 정답과 다름
ok(A10 != 3, '10번 ③ 구간 끝 일치 없음(극점 x=±3과 정답 1이 다름)')
#  ④ 선지 소거: 갈래(왼쪽 끝 조건 1 / 오른쪽 끝 조건 2)의 값이 모두 선지에
ok(1 in v10 and 2 in v10, '10번 ④ 선지 소거: 두 끝 조건의 값 1, 2가 모두 선지에')
#  ⑤ 선지 역대입: 선지 k마다 구간 [−k, k]에서 최댓값·최솟값(극점 포함 여부, 양 끝값)을 따져야 함 — 정공과 같은 판단(증감표·양 끝값)
ok([kv for kv in v10 if holds(kv)] == [1], '10번 ⑤ 선지 역대입: 성립하는 선지는 1뿐, 판정에 f(−k)·f(k)와 극값이 모두 필요')
#  ⑥ 첫 갈래 정답 금지: 오른쪽 끝(x=k)부터 보는 습관의 값 2는 오답
ok(right_only != A10, '10번 ⑥ 첫 갈래(오른쪽 끝만 봄) 값 2는 오답')
# 원문: [−2,2], 2x³+3x²−12x−8 → max|f|=15
fo45 = 2 * x**3 + 3 * x**2 - 12 * x - 8
Mo, mo = maxmin_on(fo45, x, -2, 2)
ok(max(abs(Mo), abs(mo)) == 15 and max(abs(mo), 0) == 15, '10번 원문 정답 15(위쪽 부등식을 빼도 15)')

# =====================================================================
# 11번 (M7): f=−(x+1)(x−7)/3, Q(t, f(t)) (3<t≤4), P = 수평선의 다른 교점, H = Q의 수선의 발, 사각형 POHQ
# =====================================================================
f11 = -Rational(1, 3) * (x + 1) * (x - 7)
ok('-\\dfrac13(x+1)(x-7)' in IT[11]['body'] and '3&lt;t\\le4' in IT[11]['body'], '11번 본문 함수·범위 = 검증 값')
tp = symbols('tp', real=True)
others = [r for r in solve(sp.Eq(f11, f11.subs(x, tp)), x) if sp.simplify(r - tp) != 0]
ok(others == [6 - tp], '11번 수평선의 다른 교점 P의 x좌표 6−t (대칭축 x=3)')
def shoelace(pts):
    s_ = 0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        s_ += x1 * y2 - x2 * y1
    return expand(s_) / 2
ft = f11.subs(x, t)
S11 = expand(shoelace([(6 - t, ft), (0, 0), (t, 0), (t, ft)]))   # P→O→H→Q (반시계, 부호 있는 넓이)
ok(all(S11.subs(t, Rational(3) + Rational(i, 100)) > 0 for i in range(1, 101)), '11번 꼭짓점 순서 P→O→H→Q로 넓이 양수(신발끈 공식)')
rng = [Rational(3) + Rational(i, 100) for i in range(1, 101)]      # 3<t≤4
ok(all(0 < 6 - tv < tv and ft.subs(t, tv) > 0 for tv in rng), '11번 3<t≤4에서 0<6−t<t, f(t)>0 (P는 O와 Q 사이, 볼록 사다리꼴)')
ok(expand(S11 + Rational(1, 2) * (t - 2) * (t + 1) * (t - 7)) == 0, '11번 S(t)=−(t−2)(t+1)(t−7)/2')
ok(expand(diff(S11, t) + Rational(1, 2) * (3 * t - 1) * (t - 5)) == 0 and all(diff(S11, t).subs(t, tv) > 0 for tv in rng), "11번 S′=−(3t−1)(t−5)/2>0 on (3,4] → 증가")
A11 = S11.subs(t, 4)
ok(A11 == 15 and max(S11.subs(t, tv) for tv in rng) == 15, '11번 최댓값 S(4)=15 (격자 전수)')
chk(11, A11)
ok(S11.subs(t, 5) == 18 and val(IT[11]['wrongs'][0]) == 18, '11번 오답 18: 범위를 보지 않고 극대 t=5')
# 빼 보기
print('ABLATION 11 3<t≤4: 필요(범위가 3<t<7 전체면 극대 t=5에서 18)')
ok(max(S11.subs(t, Rational(3) + Rational(i, 100)) for i in range(1, 400)) == 18, '11번 범위가 없으면 최댓값 18')
print('ABLATION 11 닫힌 끝(≤4): 필요(t<4이면 최댓값이 없음)')
print('ABLATION 11 Q에서 내린 수선의 발 H: 필요(P에서 내리면 넓이 식이 달라짐)')
S11b = expand(shoelace([(0, 0), (6 - t, 0), (t, ft), (6 - t, ft)]))
ok(S11b.subs(t, 4) != 15, '11번 수선의 발이 P 쪽이면 값이 달라짐')
print('ABLATION 11 함수의 계수 −1/3: 필요(−1이면 45)')
ok(expand(3 * S11).subs(t, 4) == 45, '11번 f=−(x+1)(x−7)이면 45')
# 우회로
v11 = CH(11)
#  ① 정수 짐작: 범위 안 정수는 닫힌 끝 t=4뿐이고 S(4)=15가 정답 — 다만 정수 임계점 t=5의 값 18(더 큼)도 선지에 있어 증감 판정 없이는 15를 고를 근거가 없음
ok(S11.subs(t, 4) == 15 and S11.subs(t, 5) == 18 and 18 in v11, '11번 ① 정수 짐작: 정수 t=4·5의 값 15·18이 모두 선지 — 범위·증감 판정이 있어야 갈림 [기록: 닫힌 끝이 정수]')
#  ② 범위 논법: PQ≤2, OH≤4, 높이 f(t)<f(3)=16/3 → S<16만으로는 선지 14·15가 남음
ok(f11.subs(x, 3) == Rational(16, 3) and [v for v in v11 if v < 16] == [14, 15], '11번 ② 범위 논법: S<(2+4)/2·16/3=16만으로는 선지 14·15가 남음(둘 이상)')
#  ③ 구간 끝 일치: 최대가 닫힌 끝에서 생기지만 끝값 15와 극댓값 18(더 큼)이 모두 선지 — S′의 부호 판정(이 문항의 판단)이 있어야 갈림
ok(15 in v11 and 18 in v11 and S11.subs(t, 5) > S11.subs(t, 4), '11번 ③ 구간 끝: 끝값 15와 극댓값 18이 모두 선지')
#  ④ 선지 소거: 갈래(끝값 15 / 극대 18) 값이 모두 선지에
ok(15 in v11 and 18 in v11, '11번 ④ 선지 소거: 두 갈래 값 15, 18이 모두 선지에')
#  ⑤ 선지 역대입: 선지 v마다 S(t)=v의 근을 찾아도 최대 판정이 따로 필요(14–18 모두 3<t<7에서 근을 가짐)
ok(all(any(3 < r < 7 for r in rroots(S11 - v, t)) for v in v11), '11번 ⑤ 선지 역대입: 14–18 모두 S(t)=v의 근이 3<t<7에 있어 근의 존재만으로는 정해지지 않음')
#  ⑥ 첫 갈래 정답 금지: S′=0을 먼저 푸는 습관 갈래 18은 오답
ok(S11.subs(t, 5) != A11, '11번 ⑥ 첫 갈래(S′=0인 t=5) 값 18은 오답')
# 원문: P(t,t), Q(2−t², t), S=t(4−t−2t²)/2, 최댓값 22/27
So = t * ((2 - t**2 - t) + (2 - t**2)) / 2
crit = [r for r in solve(diff(So, t), t) if 0 < r < 1]
ok(crit == [Rational(2, 3)] and So.subs(t, Rational(2, 3)) == Rational(22, 27), '11번 원문 정답 22/27 (②)')

# =====================================================================
# 12번 (M29): 점 (1, 0)에서 곡선 y=x³+3x²−x+a에 그은 접선 개수 g(a), g(a)=1인 자연수 a의 최솟값
# =====================================================================
a = symbols('a', real=True)
f12 = x**3 + 3 * x**2 - x + a
ok('x^3+3x^2-x+a' in IT[12]['body'] and '(1,\\ 0)' in IT[12]['body'], '12번 본문 곡선·점 = 검증 값')
eq12 = expand(f12.subs(x, t) + diff(f12, x).subs(x, t) * (1 - t))      # 접선이 (1, 0)을 지남 ⇔ eq12 = 0
H12 = solve(eq12, a)[0]
ok(expand(H12 - (2 * t**3 - 6 * t + 1)) == 0 and expand(diff(H12, t) - 6 * (t + 1) * (t - 1)) == 0, '12번 a=h(t)=2t³−6t+1, h′=6(t+1)(t−1)')
ok(H12.subs(t, -1) == 5 and H12.subs(t, 1) == -3, '12번 극댓값 5(t=−1), 극솟값 −3(t=1)')
def ntan(av):
    fa = f12.subs(a, av)
    rs = sorted(set(rroots(H12 - av, t)))
    lines = {(sp.nsimplify(diff(fa, x).subs(x, r)), sp.nsimplify(sp.simplify(fa.subs(x, r) - diff(fa, x).subs(x, r) * r))) for r in rs}
    assert all(sp.simplify(m_ * 1 + c_) == 0 for m_, c_ in lines)      # 모두 (1, 0)을 지남
    return len({(sp.N(m_, 12), sp.N(c_, 12)) for m_, c_ in lines})
cnt = {av: ntan(av) for av in range(-8, 13)}
ok(cnt[-3] == 2 and cnt[5] == 2 and all(cnt[av] == 3 for av in range(-2, 5)) and all(cnt[av] == 1 for av in list(range(-8, -3)) + list(range(6, 13))), '12번 g(a): 경계 −3·5에서 2, 사이 3, 밖 1 (정수 전수 −8…12)')
A12 = min(av for av in cnt if av >= 1 and cnt[av] == 1)
ok(A12 == 6 and [cnt[i] for i in range(1, 7)] == [3, 3, 3, 3, 2, 1], '12번 g(1)…g(6)=3,3,3,3,2,1 → 자연수 최솟값 6')
chk(12, A12)
# 오답
ok(min(av for av in range(1, 13) if cnt[av] <= 2) == 5, '12번 오답 5: 극댓값 높이 a=5(접선 2개)를 1개로 봄')
Hneg = -H12
exn = sorted(Hneg.subs(t, r) for r in solve(diff(Hneg, t), t))
ok(exn == [-5, 3] and min(av for av in range(1, 13) if av > exn[1]) == 4, '12번 오답 4: a의 부호를 뒤집어 a=−h(t)(극값 3, −5)로 두고 a>3의 자연수 최솟값')
ok({val(w) for w in IT[12]['wrongs']} == {5, 4}, '12번 wrongs = {5, 4}')
# 빼 보기
print('ABLATION 12 자연수 a: 필요(정수이면 a<−3에서 최솟값이 없음)')
ok(all(cnt[av] == 1 for av in range(-8, -3)), '12번 a<−3인 정수에서도 g(a)=1 → 정수로는 최솟값 없음')
print('ABLATION 12 g(a)=1: 필요(g(a)=2이면 5, g(a)=3이면 1)')
ok(min(av for av in range(1, 13) if cnt[av] == 2) == 5 and min(av for av in range(1, 13) if cnt[av] == 3) == 1, '12번 조건이 g(a)=2·3이면 5·1')
print('ABLATION 12 점의 x좌표 1: 필요(점 (2, 0)이면 극값 높이가 달라짐)')
eq12b = expand(f12.subs(x, t) + diff(f12, x).subs(x, t) * (2 - t)); H12b = solve(eq12b, a)[0]
ex12b = sorted(H12b.subs(t, r) for r in solve(diff(H12b, t), t))
ok(ex12b[1] != 5, f'12번 점 (2, 0)이면 극값 높이 {ex12b}')
print('ABLATION 12 곡선의 상수항 a: 필요(매개변수가 없으면 개수 함수가 정의되지 않음)')
# 우회로
v12 = CH(12)
#  ① 정수 짐작: 경계가 정수 5라 '포함 여부' 판단으로만 갈림 — 5, 6 모두 선지
ok({5, 6} <= set(v12), '12번 ① 정수 짐작: 경계 5와 그 다음 6이 모두 선지 — 접선 2개 판정으로만 갈림')
#  ② 범위 논법: 극댓값 5만 알면 a≥5 또는 a>5 — 선지 5·6 두 개가 남음
ok([v for v in v12 if v >= 5] == [5, 6], '12번 ② 범위 논법: 극댓값 높이 5만 알면 선지 5·6이 남음(둘 이상)')
#  ③ 구간 끝 일치: 점의 좌표(1, 0)·곡선 계수와 정답 6이 다름, 경계값 5는 오답
ok(A12 not in (1, 0, 3, 5), '12번 ③ 구간 끝 일치 없음(경계값 5는 오답 선지)')
#  ④ 선지 소거: 갈래(경계 제외 6 / 경계 포함 5 / 부호 뒤집음 4) 값이 모두 선지에
ok({4, 5, 6} <= set(v12), '12번 ④ 선지 소거: 세 갈래 값 6, 5, 4가 모두 선지에')
#  ⑤ 선지 역대입: 선지 a마다 접선 개수를 세려면 a=h(t)의 실근 개수 판정이 필요 — 정공과 같은 일
ok([av for av in v12 if cnt[int(av)] == 1] == [6], '12번 ⑤ 선지 역대입: g(a)=1인 선지는 6뿐, 판정에 h의 극값이 필요(정공보다 싸지 않음)')
#  ⑥ 첫 갈래 정답 금지: 극댓값을 그대로 답하는 첫 짐작 5, 원문 꼴(부호) 4 모두 오답
ok(5 != A12 and 4 != A12, '12번 ⑥ 첫 갈래(극댓값 5 그대로 · 원문 꼴 부호 4)는 정답이 아님')
# 원문: 점 (1, a), y=x³−x → a=−2t³+3t²−1, 극값 −1, 0 → 합 −1
fo29 = x**3 - x
Ho = expand(fo29.subs(x, t) + diff(fo29, x).subs(x, t) * (1 - t))
exo = sorted(Ho.subs(t, r) for r in solve(diff(Ho, t), t))
ok(Ho == -2 * t**3 + 3 * t**2 - 1 and exo == [-1, 0] and sum(exo) == -1, '12번 원문 정답 −1 (②)')

# 공차 1 선지 수
d1 = sum(1 for n_ in IT if (lambda v: v[1] - v[0])(CH(n_)) == 1)
ok(d1 == 4, f'9–12번 공차 1 선지 {d1}개, 모두 오름차순')
print(f'\n{len(OK)} checks')
print('ALL OK')
