# -*- coding: utf-8 -*-
# 37회 17번 (M31 변형, 설계 K17 4판: 구조 변경) 검증 · author='claude'
# 필드 · 본문 문자열 · g(t)(근 분리 / 극값 두 방법) · k 전수(격자 + 겹침 방정식) · 정답 · 선지 · 오답 경로 · 우회로 · 조건 빼 보기 · 가까운 문항 대조 · 원문 재현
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
x, ks = sp.symbols('x k', real=True)

BASE, SH, CNT, PT = (1, -6, 9), 2, 3, 5      # f = x^3-6x^2+9x+k · 이동량 · 개수 조건 · 묻는 점
OCO, OSH = (1, -3, -9, 10), 2


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def note(msg):
    global warn
    warn += 1
    print(f'[17] [기록 · 약점] {msg}')


def poly(co):
    return sum(sp.nsimplify(c) * x**(3 - i) for i, c in enumerate(co))


def extrema(co):
    f = poly(co)
    return [(c, f.subs(x, c)) for c in sorted(sp.solve(sp.diff(f, x), x))]


def nroots(co, s):
    return len(sp.real_roots(sp.Poly(poly(co) - sp.nsimplify(s), x), multiple=False))


def g_root(co, t, absval=True):
    t = Fr(t)
    if not absval:
        return nroots(co, t)
    if t < 0:
        return 0
    return nroots(co, 0) if t == 0 else nroots(co, t) + nroots(co, -t)


_ex = {}


def ext2(co):
    if co not in _ex:
        (_, M), (_, m) = extrema(co)
        _ex[co] = (Fr(int(M.p), int(M.q)), Fr(int(m.p), int(m.q)))
    return _ex[co]


def g(co, t, absval=True):
    """극값으로 센다(빠름). g_root와 같은지는 아래에서 대조."""
    t = Fr(t)
    M, m = ext2(co)
    cnt = lambda s: 3 if m < s < M else (2 if s in (m, M) else 1)
    if not absval:
        return cnt(t)
    if t < 0:
        return 0
    return cnt(0) if t == 0 else cnt(t) + cnt(-t)


EPS = Fr(1, 1000)


def hfun(co, sh, absval=True):
    return lambda t: g(co, t, absval) - g(co, Fr(t) - sh, absval)


def hdisc(co, sh, absval=True):
    """h의 불연속점: 후보(g가 변할 수 있는 점과 그것을 옮긴 점)에서 왼쪽 · 그 점 · 오른쪽 값을 비교."""
    M, m = ext2(co)
    base = {Fr(0), abs(M), abs(m)} if absval else {M, m}
    h = hfun(co, sh, absval)
    return sorted(a for a in base | {b + sh for b in base} if not (h(a - EPS) == h(a) == h(a + EPS)))


def co_k(k, base=BASE):
    return tuple(base) + (Fr(k),)


def count(k, sh=SH, base=BASE, absval=True):
    return len(hdisc(co_k(k, base), sh, absval))


# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'choices', 'ans'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'M31' and IT['ans'] == 2, 'cand A17 · key M31 · 정답 번호 = 분담표')
check("판='M31-K17-4'" in IT['note'] and IT['db_ref'].startswith('M31') and IT['bunseok'] is False, 'note에 판 · db_ref M31 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
check(len(set(IT['vtype']) & {'함수 교체', '조건 변경', '구하는 대상 변경', '구조 변경'}) >= 3 and IT['effect'] == '어려워짐', '학교식 조작 셋 이상 · 어려워짐')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극대|극소|극값|정답|겹|높이|같', head), '머리 주석에 풀이 없음')
full = IT['body']
for w in ('오직', '의 합', '보기', '이러한', '이와 같은', '순서쌍', '접선', '넓이', '중근', '<div', '<br>', '모든', '고정', '주기', '정수', '정적분', 'kx'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and '\\(f(5)\\)의 값은?' in full, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' · '>' 없음")
ob = F.I['M31'][0]
check('|f(x)|=t\\)의 서로 다른 실근의 개수를 \\(g(t)\\)라' in ob and 'g(t)-g(t-2)' in ob and '불연속' in ob, '원문 핵심 소재 확인')
check(full == ('음수인 상수 \\(k\\)에 대하여 삼차함수 \\(f(x)=x^3-6x^2+9x+k\\)가 있다. 방정식 \\(|f(x)|=t\\)의 서로 다른 실근의 개수를 \\(g(t)\\)라 할 때, '
               '함수 \\(g(t)-g(t-2)\\)가 불연속이 되는 실수 \\(t\\)의 개수는 \\(3\\)이다. \\(f(5)\\)의 값은? (단, \\(t\\)는 실수이다.)'), '본문 문자열 = 검증한 설정')
check('|f(x)|=t\\)의 서로 다른 실근의 개수를 \\(g(t)\\)라' in full and 'g(t)-g(t-2)' in full and '불연속' in full, '핵심 소재(실근 개수 함수 · 그 차의 불연속)는 남김')
check(len(full) >= len(ob) - 25, f'문장 길이 {len(full)} (원문 {len(ob)})')

# ---------- (1) 극값
fk = poly(BASE) + ks
check(sp.expand(sp.diff(fk, x) - 3 * (x - 1) * (x - 3)) == 0, "f'(x) = 3(x-1)(x-3)")
check(sp.expand(fk.subs(x, 1) - (ks + 4)) == 0 and fk.subs(x, 3) == ks, '극댓값 k+4, 극솟값 k')
check(sp.expand(fk.subs(x, PT) - (20 + ks)) == 0, 'f(5) = 20+k')

# ---------- (2) g: 두 방법 대조
samp_k = [Fr(i, 2) for i in range(-16, 13)]
samp_t = [Fr(i, 2) for i in range(-2, 22)]
check(all(g(co_k(k), t) == g_root(co_k(k), t) for k in samp_k for t in samp_t), 'g(t): 극값으로 센 값 = 근 분리로 센 값(k · t 표본 전수)')

# ---------- (3) k 전수: 격자 + 겹침 방정식
KGRID = [Fr(i, 24) for i in range(-40 * 24, 40 * 24 + 1)]
sol_grid = [k for k in KGRID if count(k) == CNT]
check([k for k in sol_grid if k < 0] == sol_grid and len(sol_grid) == 1, '음수 조건: 조건에 맞는 k는 음수 하나뿐(음수 조건이 답을 바꾸지 않고 갈래만 줄임)')
check(len(sol_grid) == 1, '격자 전수(-40≤k≤40, 간격 1/24): 개수 조건에 맞는 k는 하나')
k0 = sol_grid[0]
p, q = ks + 4, ks
eqs = [p, q, p - q, p + q] + [e - SH for e in (p, q, -p, -q, p - q, q - p, p + q, -p - q)]
crit = sorted({Fr(int(r.p), int(r.q)) for e in eqs for r in sp.solve(e, ks)})
bp = [Fr(-50)] + crit + [Fr(50)]
mids = [(a + b) / 2 for a, b in zip(bp, bp[1:])]
check(all(count(k) == 6 for k in mids), '겹침 · 특수 구성이 아닌 k(구간마다 표본)에서는 개수가 6')
check([k for k in crit if count(k) == CNT] == [k0], '겹침 · 특수 구성의 k 전부에서 세면 조건에 맞는 k는 하나(격자와 같은 값)')
check(k0 + 4 == -k0 == SH, '답에서 두 높이가 같고 이동량과 같음')
co0 = co_k(k0)
h0 = hfun(co0, SH)
d0 = hdisc(co0, SH)
check([g(co0, t) for t in (-1, 0, 1, 2, 5)] == [0, 3, 6, 4, 2], 'sol (5)의 g 표')
check({a: (h0(a - EPS), h0(a), h0(a + EPS)) for a in d0} == {0: (0, 3, 6), 2: (6, 1, -4), 4: (-4, -2, 0)}, 'sol (5)의 왼쪽 · 그 점 · 오른쪽 값')
allpts = [Fr(i, 16) for i in range(-3 * 16, 9 * 16 + 1)]
check(sorted(a for a in allpts if not (h0(a - EPS) == h0(a) == h0(a + EPS))) == d0, '답의 k에서 불연속점을 촘촘한 격자로 다시 셈')
check(not any({abs(k + 4), abs(k)} == {Fr(2), Fr(4)} for k in KGRID + crit), 'sol (3): 두 높이가 2, 4인 k는 없음')
ans = int(poly(co0).subs(x, PT))
ch = [int(c) for c in IT['choices']]
check(ch[IT['ans'] - 1] == ans, '계산한 값 = 정해 준 정답 번호의 선지')
d = {b - a for a, b in zip(ch, ch[1:])}
check(len(set(ch)) == 5 and len(d) == 1 and ch == sorted(ch), '선지 5개 등차 · 오름차순')
note('선지 공차 2(오답이 되는 k가 2 간격)')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']) and len(IT['wrongs']) >= 2, 'wrongs가 선지에 있고 정답 아님(2개 이상)')
nums = {int(n) for n in re.findall(r'\d+', re.sub(r'\^\d+', '', full))}
check(nums == {6, 9, 2, 3, 5} and ans not in nums, '정답 ≠ 본문 수(지수 제외)')
check(f'f(5)=125-150+45-2={ans}' in IT['sol'], 'sol의 끝 값이 계산과 일치')

# ---------- (4) 조건별 후보표
two = [k for k in crit if len({Fr(0), abs(k + 4), abs(k)}) == 2]
eqsh = [k for k in crit if SH in (abs(k + 4), abs(k))]
check(two == [-4, -2, 0] and eqsh == [-6, -2, 2], '후보표: g의 불연속점이 둘인 k / 한 높이가 이동량과 같은 k')
check([count(k) for k in (-4, 0)] == [4, 4] and [count(k) for k in (-6, 2)] == [4, 4] and hdisc(co_k(2), SH) == [0, 4, 6, 8], '탈락 갈래의 개수(한 극값 0 → 4, 한 높이만 이동량 → 겹친 점에서 연속이 되어 4)')

# ---------- (5) 오답 경로
val = lambda k: 20 + Fr(k)
W = {
    '한 극값이 0 (극솟값)': val(0), '한 극값이 0 (극댓값)': val(-4), '한 높이 = 이동량': val(2), '높이 1:2': val(4),
    '원문 기제: 높이 차 = 이동량 (1)': val(-1), '원문 기제: 높이 차 = 이동량 (2)': val(-3),
    '원문 상수 10 그대로': val(10), 'k = 이동량': val(SH), 'k = 개수 조건의 수': val(CNT),
    '가운데 선지': Fr(ch[2]), '가장 큰 선지': Fr(max(ch)),
}
for nm, v in W.items():
    check(v != ans, f'짐작 · 오답 경로 [{nm}] ≠ 정답 ({"선지 안" if v in ch else "선지 밖"})')
check([W['한 극값이 0 (극댓값)'], W['한 극값이 0 (극솟값)'], W['한 높이 = 이동량'], W['높이 1:2']] == [ch[0], ch[2], ch[3], ch[4]], '네 오답 선지가 모두 실제 경로 값')
check([int(w) for w in IT['wrongs']] == [ch[2], ch[3]], 'wrongs = 한 극값 0 · 한 높이 = 이동량')
check(count(4) == 6 and count(-1) == 4 and count(-3) == 4, 'wrong에 적은 개수(높이 1:2 → 6, 원문 기제 → 4)')

# ---------- (6) 우회로 여섯
kch = [Fr(v - 20) for v in ch]
check(all(count(k) != CNT for k in (0, 1, 2, 3, SH, CNT, 10)), '① 정수 짐작: 본문 수 · 0 · 원문 상수를 k로 두면 조건에 맞지 않음')
check(len({count(k) for k in kch}) >= 3, '② 범위 논법: 선지의 k마다 개수가 갈려 범위만으로 남지 않음')
check(all(count(k) != CNT for k in eqsh + two if k != k0), '③ 등호 하나만 맞춤(높이 = 이동량, 또는 불연속점 둘)으로는 조건에 맞지 않는 k가 섞임')
check(all(k in crit or count(k) == 6 for k in kch) and sum(k in crit for k in kch) >= 4, '④ 선지 소거: 선지의 k 넷 이상이 겹침 · 특수 구성의 k라 계산 없이 지워지지 않음')
inv = [i + 1 for i, k in enumerate(kch) if count(k) == CNT]
check(inv == [IT['ans']], '⑤ 선지 역대입: 가능(선지마다 표를 새로 만들어야 함) — 정답 하나만 남음')
note('선지 역대입이 가능하다(선지마다 g 표를 새로 만드는 수고)')
osteps = [k for k in crit if abs(abs(k + 4) - abs(k)) == SH and k not in (0, -4)]
check(osteps == [-3, -1] and all(count(k) != CNT for k in osteps) and all(val(k) not in ch for k in osteps),
      '⑥ 원문 M31 풀이 순서(높이 차 = 이동량에서 겹쳐 연속) 적용: 조건에 맞지 않고 값이 선지 밖')
check(36 != ans and len(hdisc(OCO, OSH)) != CNT, '⑥ 원문 답 · 원문 함수 그대로는 정답에 닿지 않음')

# ---------- (7) 조건 빼 보기
check(len({count(k) for k in crit + mids}) >= 3, '개수 조건을 빼면 k가 정해지지 않음')
print('ABLATION 17 개수 조건: 필요(빼면 k가 정해지지 않음)')
check(len([k for k in crit if count(k) == 4]) >= 2, '개수를 4로 바꾸면 k가 여럿')
print('ABLATION 17 개수 조건의 수: 필요(4로 바꾸면 k가 여럿)')
s4 = [k for k in [Fr(i, 2) for i in range(-40, 41)] if count(k, sh=4) == CNT]
check(len(s4) >= 2, '이동량을 4로 바꾸면 k가 여럿')
print('ABLATION 17 이동량: 필요(4로 바꾸면 k가 여럿)')
na = [k for k in [Fr(i, 4) for i in range(-80, 81)] if count(k, absval=False) == CNT]
check(na == [], '절댓값을 빼면 조건에 맞는 k가 없음')
print('ABLATION 17 절댓값: 필요(빼면 조건에 맞는 k가 없음)')
ob2 = [k for k in [Fr(i, 4) for i in range(-200, 201)] if count(k, base=OCO[:3]) == CNT]
check(k0 not in ob2, 'f의 계수를 원문 삼차식으로 바꾸면 k가 달라짐')
print('ABLATION 17 f의 계수: 필요(바꾸면 답이 바뀜)')

# ---------- (8) 가까운 문항 대조
check(BASE != OCO[:3] and BASE != (1, -6, 0) and BASE != (1, 0, -12), '원문 · N제 184–188 · 6회 17번 · 25회 18번과 삼차식이 다름')
check(CNT != 4, 'N제 186 · 188 · 25회 18번의 개수 조건(4)과 다름')
check(ans not in (36, 40, 28, 33, 53, 38, 7, 5) and k0 not in (10, 11, 12, 8), '답 · k가 원문 · N제 184–188 · 6회 · 22회 · 25회와 다름')
note("'두 높이가 같아 g의 불연속점이 줄어듦'은 N제 186의 한 갈래 · 2025 기말 18과 닿는다")
note("'두 높이가 같다'를 먼저 짐작해 확인하면 빨리 끝난다(확인에는 겹치는 점의 값 비교가 필요)")

# ---------- (9) 원문 재현
check(extrema(OCO) == [(-1, 15), (3, -17)], '원문 극값 15, -17')
odh = hdisc(OCO, OSH)
check(odh == [0, 2, 15, 19], '원문: 불연속점 0, 2, 15, 19')
check(sum(odh) == 36 and F.I['M31'][2] == '⑤' and int(F.I['M31'][1][4]) == 36, '원문 합 = 원문 정답 ⑤')

print(f'[기록 · 약점 {warn}건]')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
