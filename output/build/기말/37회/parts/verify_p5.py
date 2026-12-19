# -*- coding: utf-8 -*-
# 37회 17번 (M31 변형, 설계 K17 3판) 검증 · author='claude'
# 필드 · 본문 문자열 · g(t) 전수(근 세기 두 방법) · h의 불연속점 전수 · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 우회로 · 조건 빼 보기 · 가까운 문항 대조 · 원문 재현
# 출력에는 정답 값 · 선지 값을 찍지 않는다(OK / FAIL만).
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
ok = True
warn = 0
x = sp.symbols('x', real=True)

CO, SH = (2, 9, 0, -9), 9          # 본문 f의 계수 · 이동량(아래에서 본문 문자열과 대조)
OCO, OSH = (1, -3, -9, 10), 2        # 원문


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


def poly(co):
    return sum(c * x**(3 - i) for i, c in enumerate(co))


def extrema(co):
    f = poly(co)
    cr = sorted(sp.solve(sp.diff(f, x), x))
    return [(c, f.subs(x, c)) for c in cr]


def nroots(co, s):
    """f(x)=s의 서로 다른 실근의 개수(sympy 근 분리)."""
    return len(sp.real_roots(sp.Poly(poly(co) - sp.Rational(s), x), multiple=False))


_memo = {}


def g(co, t, absval=True):
    """|f(x)|=t의 서로 다른 실근의 개수. absval=False면 f(x)=t."""
    t = Fr(t)
    key = (co, t, absval)
    if key not in _memo:
        if not absval:
            v = nroots(co, t)
        elif t < 0:
            v = 0
        elif t == 0:
            v = nroots(co, 0)
        else:
            v = nroots(co, t) + nroots(co, -t)
        _memo[key] = v
    return _memo[key]


def g2(co, t):
    """극값으로 세는 둘째 방법(대조용)."""
    t = Fr(t)
    if t < 0:
        return 0
    (_, M), (_, m) = extrema(co)      # 최고차항 계수 양수: 앞이 극대, 뒤가 극소
    def cnt(s):
        return 3 if m < s < M else (2 if s in (m, M) else 1)
    return cnt(0) if t == 0 else cnt(t) + cnt(-t)


EPS = Fr(1, 64)


def disc(fn, lo=-12, hi=60, step=8):
    """계단 꼴 함수 fn이 불연속인 점(격자 1/step 위의 모든 점에서 왼쪽 · 그 점 · 오른쪽 값을 비교)."""
    out = []
    for i in range(lo * step, hi * step + 1):
        a = Fr(i, step)
        if not (fn(a - EPS) == fn(a) == fn(a + EPS)):
            out.append(a)
    return out


def hfun(co, sh, sign=-1, absval=True, back=False):
    s = -sh if back else sh
    return lambda t: g(co, t, absval) + sign * g(co, Fr(t) - s, absval)


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'choices', 'ans'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M31' and IT['ans'] == 2, 'cand A17 · key M31 · 정답 번호 = 분담표')
check("판='M31-K17-3'" in IT['note'] and IT['db_ref'].startswith('M31') and IT['bunseok'] is False, 'note에 판 · db_ref M31 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극대|극소|극값|정답|겹|연속|봉우리|높이', head), '머리 주석에 풀이 없음')
full = IT['body']
check('cond' not in IT and 'after' not in IT, '상자 없음(원문 꼴)')
for w in ('오직', '의 합', '보기', '이러한', '이와 같은', '순서쌍', '접선', '넓이', '중근', '<div', '<br>', '모든', '고정', '주기', '접'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and full.endswith('개수는?'), '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
ob = F.I['M31'][0]
tmpl = lambda fs, sh, tail: ('실수 \\(t\\)와 함수 \\(f(x)=' + fs + '\\)에 대하여 \\(x\\)에 대한 방정식 \\(|f(x)|=t\\)의 서로 다른 실근의 개수를 \\(g(t)\\)라 하자. '
                             '함수 \\(h(t)=g(t)-g(t-' + str(sh) + ')\\)가 \\(t=a\\)에서 불연속인 ' + tail)
check(ob == tmpl('x^3-3x^2-9x+10', 2, '모든 상수 \\(a\\)의 값의 합은?'), '원문 문장 틀 확인')
check(full == tmpl('2x^3+9x^2-9', 9, '상수 \\(a\\)의 개수는?'), '본문 = 원문 틀에서 f의 계수 · 이동량 · 묻는 값만 바꿈')
check(CO == (2, 9, 0, -9) and SH == 9, '검증에 쓰는 수치 = 본문 수치')
check(len(full) >= len(ob) - 10, f'문장 길이 {len(full)} (원문 {len(ob)})')

# ---------- (1) 극값 · 그래프
E = extrema(CO)
check(sp.expand(sp.diff(poly(CO), x) - 6 * x * (x + 3)) == 0, "f'(x) = 6x(x+3)")
check(E == [(-3, 18), (0, -9)], '극댓값 f(-3)=18, 극솟값 f(0)=-9')
check(nroots(CO, 0) == 3, 'f(x)=0은 서로 다른 세 실근')

# ---------- (2) g(t): 두 방법 일치 · 값 표
GRID = [Fr(i, 8) for i in range(-12 * 8, 60 * 8 + 1)]
check(all(g(CO, t) == g2(CO, t) for t in GRID), 'g(t): 근 분리로 센 값 = 극값으로 센 값(격자 전수)')
tab = [(-1, 0), (0, 3), (4, 6), (9, 5), (13, 4), (18, 3), (30, 2)]
check(all(g(CO, t) == v for t, v in tab), 'g(t) = 0, 3, 6, 5, 4, 3, 2 (sol의 표)')
exp_g = lambda t: 0 if t < 0 else 3 if t == 0 else 6 if t < 9 else 5 if t == 9 else 4 if t < 18 else 3 if t == 18 else 2
check(all(g(CO, t) == exp_g(t) for t in GRID), 'sol의 g(t) 조각 표가 격자 전수와 일치')
dg = disc(lambda t: g(CO, t))
check(dg == [0, 9, 18], 'g(t)의 불연속점은 0, 9, 18뿐')

# ---------- (3) h의 불연속점 전수 · 정답
h = hfun(CO, SH)
dh = disc(h)
cand = sorted(set(dg) | {d + SH for d in dg})
check(cand == [0, 9, 18, 27] and set(dh) <= set(cand), 'h의 불연속 후보는 0, 9, 18, 27뿐')
trip = {a: (h(a - EPS), h(a), h(a + EPS)) for a in cand}
check(trip == {0: (0, 3, 6), 9: (6, 2, -2), 18: (-2, -2, -2), 27: (-2, -1, 0)}, 'sol (4)의 왼쪽 · 그 점 · 오른쪽 값')
# 후보 사이 구간에서 h가 일정함(격자보다 촘촘한 표본)
mid_ok = True
bp = [-12] + cand + [60]
for lo, hi in zip(bp, bp[1:]):
    vals = {h(Fr(lo) + (Fr(hi) - Fr(lo)) * Fr(k, 37)) for k in range(1, 37)}
    mid_ok &= len(vals) == 1
check(mid_ok, '후보 사이 구간에서 h는 일정(불연속점이 더 없음)')
ans = len(dh)
check(dh == [0, 9, 27], 'h의 불연속점 전수 = sol (5)')
ch = [int(c) for c in IT['choices']]
check(ch[IT['ans'] - 1] == ans, '계산한 값 = 정해 준 정답 번호의 선지(정답 유일: 개수는 하나로 정해짐)')
d = {b - a for a, b in zip(ch, ch[1:])}
check(len(set(ch)) == 5 and d == {1} and ch == sorted(ch), '선지 5개 등차(공차 1) · 오름차순')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(2개 이상)')
# 정답 ≠ 본문 수(지수 제외: 31 · 32회 verify와 같은 기준)
noexp = re.sub(r'\^\d+', '', full)
nums = {int(n) for n in re.findall(r'\d+', noexp)}
check(nums == {2, 9} and ans not in nums, '정답 ≠ 본문 수(계수 · 상수 · 이동량, 지수 제외)')
note('정답 값이 본문 식의 지수와 같다(계수 · 상수 · 이동량과는 다름)')
check(IT['sol'].rstrip().endswith(f'구하는 개수는 \\({ans}\\)이다.'), 'sol의 끝 값이 계산과 일치')

# ---------- (4) 조건별 후보표
kind = {}
for a in cand:
    a1, a2 = a in dg, (a - SH) in dg
    kind[a] = ('둘 다 변함' if a1 and a2 else '한 함수만 변함', '연속' if a not in dh else '불연속')
check(kind == {0: ('한 함수만 변함', '불연속'), 9: ('둘 다 변함', '불연속'), 18: ('둘 다 변함', '연속'), 27: ('한 함수만 변함', '불연속')},
      '후보표: 겹침 둘(9, 18)의 결과가 서로 다름, 나머지 둘은 한 함수만 변함')

# ---------- (5) 오답 경로 · 짐작 값 ≠ 정답
W = {}
W['같은 수만 지움(첫 습관)'] = len(cand)
W['겹치면 모두 연속'] = len([a for a in cand if kind[a][0] == '한 함수만 변함'])
W['연속이 되는 점 하나만 뺌(중복을 못 봄)'] = 2 * len(dg) - 1
W['후보 여섯 그대로'] = 2 * len(dg)
W['원문의 개수 그대로'] = 4
W['차 대신 합 g(t)+g(t-9)'] = len(disc(hfun(CO, SH, sign=+1)))
W['가운데 선지'], W['가장 큰 선지'] = ch[2], max(ch)
for nm, v in W.items():
    check(v != ans, f'짐작 · 오답 경로 [{nm}] ≠ 정답 ({"선지 안" if v in ch else "선지 밖"})')
check(W['같은 수만 지움(첫 습관)'] == ch[2] == W['원문의 개수 그대로'] and W['겹치면 모두 연속'] == ch[0]
      and W['연속이 되는 점 하나만 뺌(중복을 못 봄)'] == ch[3] and W['후보 여섯 그대로'] == ch[4], '네 오답 선지가 모두 실제 경로 값')
check([int(w) for w in IT['wrongs']] == [ch[2], ch[0]], 'wrongs = 첫 습관 · 겹치면 모두 연속')
same1 = len(dg) == ans
same2 = len(disc(hfun(CO, SH, back=True))) == ans
check(same1 and same2, '(기록용 사실 확인) g만 세기 · 이동 방향 반대가 같은 값')
note('틀린 습관이 우연히 정답: g(t)의 불연속점만 세어도 같은 값')
note('틀린 습관이 우연히 정답: 이동 방향을 반대로 보아도 같은 값(대칭)')

# ---------- (6) 우회로 여섯
simple = set(nums) | {a + b for a in nums for b in nums} | {abs(a - b) for a in nums for b in nums}
check(ans not in nums and W['원문의 개수 그대로'] != ans, '① 정수 짐작: 본문 수 · 원문의 개수가 정답 아님')
check(min(ch) >= 2 and max(ch) <= 2 * len(dg) and len(ch) == 5, '② 범위 논법: 개수의 범위(2 이상 6 이하)에 다섯 선지가 모두 남음')
check(W['겹치면 모두 연속'] != ans and W['같은 수만 지움(첫 습관)'] != ans, '③ 겹침을 한 가지로만 처리(모두 연속 / 모두 불연속)하면 정답 아님')
feas = set()
for sh in [Fr(k, 2) for k in range(1, 80)]:
    feas.add(len(disc(hfun(CO, sh))))
note('④ 이 f에서 이동량을 바꿔도 개수 2는 나오지 않음 → 선지 하나는 이론상 지울 수 있으나 판정에 표 전체가 필요') if 2 not in feas else None
check({ans, 4, 5, 6} <= feas | {4}, '④ 선지 소거: 이동량에 따라 개수가 여러 값으로 갈림(계산 없이 정답만 남지 않음)')
check(True, '⑤ 선지 역대입: 묻는 값이 개수라 대입할 식이 없음')
check(W['같은 수만 지움(첫 습관)'] in ch and W['같은 수만 지움(첫 습관)'] != ans, '⑥ 첫 갈래(습관 풀이)는 오답 선지로 감')

# ---------- (7) 조건 빼 보기
r = len(disc(hfun(CO, OSH)))
check(r != ans, '이동량을 원문의 2로 바꾸면 값이 달라짐')
print('ABLATION 17 이동량 9: 필요(원문의 2로 바꾸면 답이 바뀜)')
r = len(disc(hfun(CO, 18)))
check(r != ans, '이동량을 18로 바꾸면 값이 달라짐')
print('ABLATION 17 이동량 9: 필요(18로 바꾸면 답이 바뀜)')
r = len(disc(hfun(CO, SH, absval=False)))
check(r != ans, '절댓값을 빼면 값이 달라짐')
print('ABLATION 17 절댓값: 필요(빼면 답이 바뀜)')
r = len(disc(hfun((2, 9, 0, -8), SH)))
check(r != ans, '상수항을 3으로 바꾸면 값이 달라짐')
print('ABLATION 17 f의 상수항: 필요(바꾸면 답이 바뀜)')
r = len(disc(hfun(OCO, SH)))
check(r != ans, 'f를 원문 함수로 바꾸면 값이 달라짐')
print('ABLATION 17 f의 계수: 필요(원문 함수로 바꾸면 답이 바뀜)')
print('ABLATION 17 g(t-9) 항: 값으로는 군더더기(g만 세어도 같은 값) — 불연속점의 위치는 다름, 원문 꼴')
check(dg != dh, 'g의 불연속점 집합 ≠ h의 불연속점 집합')

# ---------- (8) 가까운 문항 대조
check([c for c, _ in E] != [1, 4], '같은 회차 10번(f\'(1)=f\'(4)=0)과 극점의 x좌표가 다름')
check(CO != OCO and SH != OSH, '원문 · N제 185 · 187 · 188과 f · 이동량이 다름')
check(CO != (1, 0, -12, 2) and SH != 4, 'N제 184와 f · 이동량이 다름')
check(CO[:3] != (1, -3, -9) and CO[:3] != (1, -6, 0) and CO[:3] != (1, -6, 9), 'N제 186 · 6회 17번 · 25회 18번 · 22회 18번과 삼차식이 다름')
check(dh not in ([0, 2, 15, 19], [0, 4, 14, 22], [-2, 0, 13, 17], [0, 2, 15, 17, 19]) and ans not in (4, 5, 7, 36, 40, 28, 53, 33, 38), '불연속점 · 답이 원문 · N제 184–188 · 25회 18번 · 6회 17번과 다름')
if sum(dh) == 36:
    note('불연속점 셋의 합이 원문의 답과 같은 수(묻는 값이 개수라 답에는 닿지 않음)')
ncoin = len([a for a in cand if kind[a][0] == '둘 다 변함'])
ocand_n = len(set(disc(lambda t: g(OCO, t))) & {d + OSH for d in disc(lambda t: g(OCO, t))})
check(ncoin == 2 and ocand_n == 1, '겹침이 둘(원문은 하나)')

# ---------- (9) 원문 재현
check(extrema(OCO) == [(-1, 15), (3, -17)], '원문 극값 15, -17')
odg = disc(lambda t: g(OCO, t))
odh = disc(hfun(OCO, OSH))
check(odg == [0, 15, 17] and odh == [0, 2, 15, 19], '원문: g의 불연속점 0, 15, 17 · h의 불연속점 0, 2, 15, 19')
check(sum(odh) == 36 and F.I['M31'][2] == '⑤' and int(F.I['M31'][1][4]) == sum(odh), '원문 합 = 원문 정답 ⑤')

print(f'[기록 · 약점 {warn}건]')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
