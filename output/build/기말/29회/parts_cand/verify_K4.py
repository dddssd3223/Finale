# -*- coding: utf-8 -*-
# 29회 17번 후보 K4 2판 (I6 변형) 검증 · author='claude'
# 정답 · 후보 전수 · sol 대조 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 여섯 · 가까운 원문 · N제 대조 · 원문 I6 재현
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K4.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, k, b, t = sp.symbols('x k b t', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def val(s):
    m = re.fullmatch(r'\\dfrac(\d)(\d)', s)
    return R(int(m.group(1)), int(m.group(2))) if m else R(s)


B1, B0, C0, C1, M = 24, -24, 1, 2, 7       # 본문: (가)의 일차항 계수 · 상수항, (나)의 극점 · 비교하는 점, (다)의 극댓값

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K4' and IT['key'] == 'I6' and IT['level'] == '최상' and IT['ans'] == 5, 'cand K4 · key I6 · level 최상 · 정답 ⑤')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'극소|극대|삼차|k=|b=|갈래|범위|이차항', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '접선', '최솟값', '최댓값', '오직', '의 합', '보기', '주기', '역함수', '이러한', '이와 같은', '개수', '순서쌍', '구간', '처음', '삼차'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")
check("xf'(x)=2f(x)+kx^3+24x-24" in full and r'\(x=1\)' in full and 'f(1)&lt;f(2)' in full and r'\(7\)' in full, '본문 수치 대조')
p3 = os.path.join(HERE, 'K3_원문.txt')
other = open(p3, encoding='utf-8').read().strip() if os.path.exists(p3) else ''
check(other != IT['key'], f"K3 원문({other or '없음'})과 다른 원문")

# ---------- (J1) (가)에서 함수의 꼴: 6차 이하 일반 다항식으로 계수 비교
cs = sp.symbols('c0:7')
g = sum(cs[i] * x**i for i in range(7))
eqs = sp.Poly(sp.expand(x * sp.diff(g, x) - 2 * g - k * x**3 - B1 * x - B0), x).all_coeffs()
sl = sp.solve(eqs, [cs[0], cs[1], cs[3], cs[4], cs[5], cs[6]], dict=True)
check(len(sl) == 1 and sl[0][cs[0]] == 12 and sl[0][cs[1]] == -24 and sl[0][cs[3]] == k and all(sl[0][c] == 0 for c in cs[4:]) and cs[2] not in sl[0],
      '(가): f=kx^3+bx^2-24x+12 (이차항 계수 b는 자유, 사차 이상 계수는 0)')
f = k * x**3 + b * x**2 - 24 * x + 12
fp = sp.diff(f, x)
check(sp.expand(x * fp - 2 * f - k * x**3 - B1 * x - B0) == 0, '(가) 항등식 성립(모든 k, b)')
habit = (k * x**3 - 24 * x + 12).subs(k, 8)
check(sp.diff(habit, x).subs(x, 1) == 0 and habit.subs(x, -1) == 28, '이차항을 놓친 습관 f=kx^3-24x+12: k=8, 극댓값 28 ≠ 7 (막힘)')


# ---------- 후보 전수
def info(kv, bv):
    """(극대점, 극댓값, 극소점, 극솟값) 목록: 부호 변화로 판정"""
    ff = f.subs({k: kv, b: bv})
    d = sp.diff(ff, x)
    mx, mn = [], []
    if d == 0 or sp.degree(d, x) < 1:
        return mx, mn, ff
    for z in sorted(set(sp.real_roots(sp.Poly(d, x)))):
        e = R(1, 1000)
        l, r_ = d.subs(x, z - e), d.subs(x, z + e)
        if l > 0 > r_:
            mx.append((z, ff.subs(x, z)))
        elif l < 0 < r_:
            mn.append((z, ff.subs(x, z)))
    return mx, mn, ff


def valid(kv, bv, need_cmp=True, need_max=True):
    mx, mn, ff = info(kv, bv)
    pts = [z for z, _ in mx + mn]
    if C0 not in pts:
        return False
    if need_cmp and not ff.subs(x, C0) < ff.subs(x, C1):
        return False
    if need_max:
        return [v for _, v in mx] == [M]
    return M in [v for _, v in mx + mn]


line = sp.solve(fp.subs(x, C0), b)[0]
check(sp.simplify(line - (24 - 3 * k) / 2) == 0, '(나): 3k+2b=24')
fb = f.subs({k: -8 / t, b: 12 + 12 / t})
check(sp.simplify(sp.diff(fb, x).subs(x, t)) == 0 and sp.simplify(sp.diff(fb, x).subs(x, 1)) == 0, "k=-8/t, b=12+12/t이면 f'(1)=f'(t)=0")
ft = sp.expand(sp.simplify(fb.subs(x, t)))
check(ft == 4 * t**2 - 12 * t + 12 and sp.factor(ft - M) == (2 * t - 1) * (2 * t - 5), 'f(t)=4t^2-12t+12, f(t)=7 ⇔ (2t-1)(2t-5)=0')
cand = {}
sA = sp.solve([fp.subs(x, C0), f.subs(x, C0) - M], [k, b], dict=True)[0]
cand['x=1에서 값 7'] = (sA[k], sA[b])
for tv in sp.solve(ft - M, t):
    cand[f't={tv}에서 값 7'] = (-8 / tv, 12 + 12 / tv)
cand['이차함수(k=0)'] = (sp.Integer(0), sp.Integer(12))
check(set(cand.values()) == {(sp.Integer(-14), sp.Integer(33)), (sp.Integer(-16), sp.Integer(36)), (R(-16, 5), R(84, 5)), (sp.Integer(0), sp.Integer(12))}, f'후보 전부 {cand}')
good = [c for c in cand.values() if valid(*c)]
check(good == [(R(-16, 5), R(84, 5))], f'조건을 모두 만족시키는 것은 하나 {good}')
mxv, mnv, fv = info(*good[0])
ans = mxv[0][0]
check(mxv == [(R(5, 2), 7)] and mnv == [(1, R(8, 5))] and fv.subs(x, 2) == R(28, 5), '정답 함수: x=1 극솟값 8/5, x=5/2 극댓값 7, f(2)=28/5')
mA = info(-14, 33)
check(mA[0] == [(1, 7)] and mA[2].subs(x, 2) == -16, 'x=1 극대 갈래(k=-14): 실제로 x=1에서 극댓값 7, f(2)=-16<f(1) → (나)의 대소가 버림')
mB = info(-16, 36)
check(mB[0] == [(1, 8)] and mB[1] == [(R(1, 2), 7)] and mB[2].subs(x, 2) == -20, '작은 근 갈래(k=-16): x=1/2은 극소(값 7), 극대는 x=1(값 8), f(2)=-20<f(1)')
check(info(0, 12)[0] == [], '이차함수 갈래: 극댓값 없음')
check(sp.expand((f.subs(x, C1) - f.subs(x, C0)).subs(b, line) - (R(5, 2) * k + 12)) == 0, 'f(2)-f(1)=5k/2+12 → (나)의 대소 ⇔ k>-24/5')
hits = [R(n, 20) for n in range(-600, 601) if n != 0 and valid(R(n, 20), line.subs(k, R(n, 20)))]
check(hits == [R(-16, 5)], f'직선 3k+2b=24 위 격자 전수(k=-30..30, 간격 1/20): {hits}')
check(info(-8, 24)[0] == [] and info(-8, 24)[1] == [], 'k=-8: 극값 없음')
# x=1의 종류: k>0 → 극소, k<-8 → 극대, -8<k<0 → 극소
kind = [C0 in [z for z, _ in info(kv, line.subs(k, kv))[1]] for kv in (R(3), R(-10), R(-3))]
check(kind == [True, False, True], 'x=1의 종류: k>0 극소, k<-8 극대, -8<k<0 극소')
check(all(not valid(R(n, 4), line.subs(k, R(n, 4)), need_max=False) or R(n, 4) > -8 for n in range(-120, 121) if n != 0), 'f(1)<f(2)이면 x=1은 극대일 수 없음(k<-8에서 성립하지 않음)')

# ---------- 선지
ch = [val(c) for c in IT['choices']]
check(ch == sorted(ch) and {ch[i + 1] - ch[i] for i in range(4)} == {R(1, 2)}, f'선지 오름차순 공차 1/2 {ch}')
check(ch[IT['ans'] - 1] == ans == R(5, 2), '정답 ⑤ = 5/2')
check(ans not in (B1, abs(B0), C0, C1, M), '정답 ≠ 본문 수')
check(all(s in IT['sol'] for s in ('3k+2b=24', '4t^2-12t+5=0', '(2t-1)(2t-5)=0', r'-\dfrac{16}{5}', r'\dfrac{84}{5}', r'\dfrac{28}{5}')), 'sol의 식 대조')
wr = [val(w) for w in IT['wrongs']]
check(len(wr) >= 2 and all(w in ch and w != ans for w in wr), 'wrongs 둘 이상, 선지에 있고 정답이 아님')
check(set(wr) == {mA[0][0][0], mB[1][0][0]}, '실제 경로 오답 둘: x=1 극대 갈래의 1, 작은 근 1/2')

# ---------- 짐작 값 ≠ 정답 (같으면 실패)
roots = sorted(sp.solve(ft - M, t))
guess = {
    '첫 갈래: x=1에서 극댓값 7': sp.Integer(C0),
    '첫 근(작은 근)': roots[0],
    '정수 짐작: 다른 극점 2': sp.Integer(2),
    '대칭: 두 근의 평균': sum(roots) / 2,
    '경계: 두 극점이 겹침': sp.Integer(1),
    '습관: 이차항 놓침(k=8)': sp.Integer(-1),
}
for nm, v in guess.items():
    check(v != ans, f'짐작 [{nm}] → {v} ≠ 정답' + (' (선지)' if v in ch else ' (선지 밖)'))
check(sum(v in ch for v in guess.values()) >= 5, '짐작 값 다섯 이상이 오답 선지에 있음')
check(fb.subs({t: 2, x: 2}) == 4 and ft.subs(t, R(3, 2)) == 3, '정수 짐작 t=2는 극댓값 4, 평균 3/2는 값 3 → 조건에 안 맞음')

# ---------- 조건 빼 보기
no_cmp = sorted(info(*c)[0][0][0] for c in cand.values() if valid(*c, need_cmp=False))
check(no_cmp == [1, R(5, 2)], f'f(1)<f(2)를 뺌: α가 둘 {no_cmp}')
any_ext = [c for c in cand.values() if valid(*c, need_max=False)]
check(any_ext == good, "'극댓값'을 '극값'으로 읽어도 f(1)<f(2)가 나머지를 버려 답은 그대로 → 버리는 근거는 낱말이 아니라 대소 조건")
fam = [info(kv, line.subs(k, kv))[0][0][0] for kv in (R(-4), R(-2), R(2)) if valid(kv, line.subs(k, kv), need_max=False) or True]
check(len(set(fam)) == 3, f'(다)를 뺌: 극대의 자리가 정해지지 않음 {fam}')

# ---------- 우회로 여섯
print('우회로')
check(guess['정수 짐작: 다른 극점 2'] in ch and guess['정수 짐작: 다른 극점 2'] != ans, '① 정수 짐작 → 2(④)')
check(len([c for c in ch if c > 1 or c < 0]) == 3, '② 범위 논법(α>1 또는 α<0): 선지 셋이 남음')
check(guess['대칭: 두 근의 평균'] == ch[2], '③ 대칭 짐작 → 3/2(③)')
check(all(c > 0 for c in ch), '④ 선지 소거: 다섯 모두 양수라 부호로 지워지지 않음')
check([c for c in ch if c != 1 and ft.subs(t, c) == M] == [R(1, 2), R(5, 2)], '⑤ 역대입: f(α)=7은 1/2과 5/2이 함께 맞아 판정이 남음')
check(guess['첫 갈래: x=1에서 극댓값 7'] == ch[1] and guess['첫 근(작은 근)'] == ch[0], '⑥ 첫 갈래 → 1(②), 작은 근 → 1/2(①)')

# ---------- 가까운 원문 · N제의 핵심 방정식이 그대로 나오지 않음
check(sp.expand(2 * (fv - fv.subs(x, 0)) - x * sp.diff(fv, x)) != 0, "N제 06-225 (2{f-f(0)}=xf'): 이 문항의 f는 만족시키지 않음(삼차항 · 일차항이 남음)")
check(sp.degree(sp.expand(fv - 3 + 2 * x * sp.diff(fv, x)), x) == 3, "N제 06-42 (f-3+2xf'=이차식): 삼차항이 남아 성립하지 않음")
check(fv.coeff(x, 1) != 0 and sp.expand((4 * t**2 - 12 * t + 5) - (4 * t**3 / 27 - 4)) != 0, 'N제 06-40 (f=x^3+kx^2+3, 4k^3/27=4): 꼴 · 방정식 다름')
check(sp.expand((4 * t**2 - 12 * t + 5) - (t**2 - 12 * t + 32)) != 0, 'D40 · N제 239 (m^2-12m+32=0)와 방정식 다름')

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
