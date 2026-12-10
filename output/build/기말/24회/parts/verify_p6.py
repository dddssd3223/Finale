# -*- coding: utf-8 -*-
# A18 재출제 2판 'J42-F2' (24회 18번 후보, 원문 J42, db_ref 'J42 킬러 설계B') 검증
# 형식 · 원문 값 · 연속과 인수분해 · 둘러싸인 넓이 S(a)의 정확 계산(영점 사이 구간 전수)과 격자 전수
# · 판정마다 따로 적용한 후보표 · 정답 유일 · 선지 등차 · 오답 실재 · 우회로 여섯 · 조건 빼 보기(ABLATION 18)
import os, re, sys
import numpy as np
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A = sp.Symbol('a', positive=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read(), ns)
it = ns['ITEMS'][18]
ok = True


def check(cond, msg):
    global ok
    print(f'[18] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 형식 · 기록 ----------
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'core', 'cand'):
    check(fld in it, f'필드 {fld}')
check(it['cand'] == 'A18' and it['key'] == 'J42' and it['db_ref'] == 'J42 킬러 설계B' and it['level'] == '최상', "cand A18 · key J42 · db_ref '설계B' · 최상")
check(it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'} and it['bunseok'] is False, '0-4 카드 core(axis ②)')
check('cond' not in it and len(it['wrongs']) >= 2 and all(w in it['choices'] for w in it['wrongs']), 'wrongs 2개 이상, 모두 선지')
for w_ in ('예상 체감', '겹침 점검', 'd_step', '후보표', '정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래', '빼 보기', '17번', '12회', '10번', 'parts_opus'):
    check(w_ in it['note'], f'note에 {w_}')
full = it['body']
check(all(w_ not in full for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '역함수', '보기', '경우', 'dy', '최댓값', '개수')),
      '본문: 오직 · 합 · 보기 · 경우 · 최댓값 · 역함수 · y적분 없음(최솟값은 경계 값 하나)')
check(all('<' not in m_ and '>' not in m_ for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S)), '수식 안 맨 부등호 없음')
check(full.rstrip().endswith('값은?') and full.count('?') == 1, '묻는 값 하나')
head = open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read().split('ITEMS')[0]
check(all(w_ not in head for w_ in ('26', '\\alpha=2', 'a=2', '접', '1/3', '320', '8x-20', '꼭짓점')), '머리 주석에 풀이 없음')
plain = lambda s: re.sub(r'\\\(|\\\)|\\\[|\\\]|\s', '', s)
check(len(plain(full)) >= 0.9*len(plain(F.I['J42'][0])), f'본문 길이 {len(plain(full))} / 원문 {len(plain(F.I["J42"][0]))} (90% 이상)')

# ---------- 원문 J42 ----------
ko = A**3 - R(5, 2)*A**2
S2o = sp.integrate(2*x**2 - x**3, (x, 0, 2))
S1o = sp.expand(sp.integrate(x**2/2, (x, A, A + 1)) + ko)
ro = [r for r in sp.solve(sp.Eq(S1o, 8*S2o), A) if r.is_real]
check(S2o == R(4, 3) and ro == [3] and 3 + ko.subs(A, 3) == R(15, 2) and F.I['J42'][2] == '⑤', '원문 J42: S₂=4/3, a=3, a+k=15/2 (⑤)')

# ---------- 연속 · 인수분해 ----------
L = 4*x**3 - 4*x**2
kA = sp.together((L.subs(x, A) - 64*A**2 - 400)/A)
check(sp.simplify(kA - (4*A**3 - 68*A**2 - 400)/A) == 0, 'k = (4a³−68a²−400)/a')
check(sp.factor(sp.together(kA + 320)) == sp.factor(4*(A - 2)*(A - 5)*(A - 10)/A), 'k+320 = 4(a−2)(a−5)(a−10)/a')
kk = sp.Symbol('k')
check(sp.expand(64*x**2 + kk*x + 400 - ((8*x - 20)**2 + (kk + 320)*x)) == 0, '64x²+kx+400 = (8x−20)²+(k+320)x')
check(sp.simplify(sp.together(128*A + kA) - 4*(A**3 + 15*A**2 - 100)/A) == 0, '128a+k = 4(a³+15a²−100)/a')
check(all((a_**3 + 15*a_**2 - 100) > 0 for a_ in (R(5, 2), 5, 10)) and sp.Poly(A**3 + 15*A**2 - 100, A).count_roots(R(5, 2), 100) == 0,
      'a ≥ 5/2에서 128a+k > 0 (오른쪽 조각 증가)')
lobe = sp.integrate(-L, (x, 0, 1))
check(lobe == R(1, 3), '[0,1] 부분 넓이 1/3')

# ---------- 넓이 S(a): 영점 사이 구간 전수 ----------
Lc = np.array([4.0, -4.0, 0.0, 0.0])
Li = np.polyint(Lc)


def S_num(a):
    """곡선과 x축으로 둘러싸인 부분의 넓이(수치). 유계 영역 = 연속 함수의 이웃한 영점 사이."""
    k = (4*a**3 - 68*a**2 - 400)/a
    Rc = np.array([64.0, k, 400.0]); Ri = np.polyint(Rc)
    zs = [0.0, 1.0] if a > 1 else ([0.0] if a > 0 else [])
    if 0 < a <= 1 and abs(a - 1) < 1e-15:
        zs = [0.0, 1.0]
    zs = [z for z in zs if z < a]
    rr = np.roots(Rc)
    zs += [float(r.real) for r in rr if abs(r.imag) < 1e-9 and r.real >= a - 1e-12]
    zs = sorted(set(round(z, 12) for z in zs))
    tot = 0.0
    for l, r in zip(zs, zs[1:]):
        if r <= a:
            I = np.polyval(Li, r) - np.polyval(Li, l)
        elif l >= a:
            I = np.polyval(Ri, r) - np.polyval(Ri, l)
        else:
            I = (np.polyval(Li, a) - np.polyval(Li, l)) + (np.polyval(Ri, r) - np.polyval(Ri, a))
        tot += abs(I)
    return tot


def S_exact(a):
    a = sp.nsimplify(a)
    k = (L.subs(x, a) - 64*a**2 - 400)/a
    g = 64*x**2 + k*x + 400
    zs = [r for r in (0, 1) if r < a] + [r for r in sp.Poly(g, x).real_roots() if r >= a]
    zs = sorted(set(zs))
    tot = 0
    for l, r in zip(zs, zs[1:]):
        if r <= a:
            I = sp.integrate(L, (x, l, r))
        elif l >= a:
            I = sp.integrate(g, (x, l, r))
        else:
            I = sp.integrate(L, (x, l, a)) + sp.integrate(g, (x, a, r))
        tot += sp.Abs(sp.nsimplify(I))
    return sp.nsimplify(tot)


ex = {a_: S_exact(a_) for a_ in (1, 2, R(5, 2), 3, 5, 7, 10, 12, 30)}
check(ex[2] == R(26, 3), f'S(2) = 26/3 (정확)')
check(all(ex[a_] == R(1, 3) for a_ in (R(5, 2), 3, 5, 7, 10, 12, 30)), 'S(5/2)=S(3)=S(5)=S(7)=S(10)=S(12)=S(30)=1/3 (정확)')
check(ex[1] == R(9263, 6), 'S(1) = 9263/6 (f(a)≥0 경계 습관)')
check(sp.integrate(L, (x, 1, 2)) == R(17, 3) and sp.integrate((8*x - 20)**2, (x, 2, R(5, 2))) == R(8, 3), 'S(2) = 1/3 + 17/3 + 8/3')
# 격자 전수: a ∈ (0, 40], 1/200 간격
grid = [i/200 for i in range(1, 8001)]
vals = {a_: S_num(a_) for a_ in grid}
const_ok = all(abs(vals[a_] - 1/3) < 1e-7 for a_ in grid if a_ > 2 + 1e-12)
below = [a_ for a_ in grid if a_ <= 2 and abs(vals[a_] - 1/3) < 1e-6]
check(const_ok, 'a > 2 (격자 1/200, 40까지) 에서 S(a) = 1/3')
check(below == [], 'a ≤ 2 에서는 S(a) ≠ 1/3 (격자 전수) → 일정한 범위는 정확히 a > 2')
check(abs(vals[2.0] - 26/3) < 1e-9 and abs(vals[1.995] - 26/3) < 0.8, f'S(2)={vals[2.0]:.6f}, S(1.995)={vals[1.995]:.4f} (왼쪽에서 이어짐), S(2.005)={vals[2.005]:.6f} (오른쪽에서 끊김)')
# m 집합: m 이상에서 '모든 a > m → S(a) 일정' 을 만족하는 m
ms = [m / 200 for m in range(0, 1001)]
good = [m for m in ms if len({round(vals[a_], 7) for a_ in grid if a_ > m + 1e-12}) == 1]
check(good and abs(good[0] - 2) < 1e-12, f'조건을 만족시키는 m의 최솟값(격자) = {good[0]}')
ALPHA = 2
ANS = ex[ALPHA]

# ---------- 판정마다 따로 적용한 후보표 ----------
print('후보표: 판정 → 경계 후보 → S(경계)')
habit_fa = sp.solve(sp.Eq(L.subs(x, A), 0), A)           # f(a) ≥ 0 습관: a ≥ 1
check(min(habit_fa) == 1 and ex[1] == R(9263, 6), '  f(a)≥0 만 봄 → 경계 1, S(1)=9263/6 (선지 밖)')
kpos = [r for r in sp.Poly(A**3 - 17*A**2 - 100, A).real_roots()]
check(len(kpos) == 1 and not kpos[0].is_rational and 17 < float(kpos[0]) < 18, f'  k≥0 (원문 습관) → 경계 ≈ {float(kpos[0]):.3f} (무리수)')
disc_set = sp.solve_univariate_inequality((A - 2)*(A - 5)*(A - 10) >= 0, A, relational=False).intersect(sp.Interval.open(0, sp.oo))
check(disc_set == sp.Union(sp.Interval(2, 5), sp.Interval(10, sp.oo)), f'  판별식 k≥−320 만 봄 → 일정한 범위 {disc_set} → m의 최솟값 10, S(10)=1/3 (선지 밖)')
check(all(abs(vals[a_] - 1/3) < 1e-7 for a_ in grid if 5 < a_ < 10), '  꼭짓점의 자리(128a+k>0): 5<a<10 에서도 S=1/3 → 경계 2 (정답 판정)')
check(ex[2] != R(1, 3), '  경계에서 접해 닫히는 부분: S(α) ≠ 1/3')

# ---------- 선지 · 정답 ----------
def val(c):
    c = re.sub(r'\s', '', c)
    m = re.fullmatch(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    return R(int(m[1]), int(m[2])) if m else sp.Integer(int(c))


ch = [val(c) for c in it['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(set(ch)) == 5 and dd == {R(1, 3)}, f'선지 {ch} 오름차순 공차 1/3')
check(it['ans'] == 5 and ch[4] == ANS, '정답 ⑤ = S(α)')
check(ANS not in (4, 64, 400, R(15, 2)), '정답이 본문의 수 · 원문 답과 다름')
W = {
    r'\dfrac{25}3': sp.integrate(L, (x, 1, 2)) + sp.integrate((8*x - 20)**2, (x, 2, R(5, 2))),    # 왼쪽 부분 빠뜨림
    '8': sp.integrate(L, (x, 0, 2)) + sp.integrate((8*x - 20)**2, (x, 2, R(5, 2))),                  # 부호 나누지 않음
}
for w, v in W.items():
    check(val(w) == v and w in it['wrongs'] and val(w) != ANS, f'오답 {w}: 경로 값 {v}')
check(R(1, 3) not in ch and ex[10] == R(1, 3), '함정 1/3(경계에서도 일정 · 판별식 경계 10) 은 선지에 없음')
check(all(f'{c}' in it['wrong'] for c in (r'\dfrac{25}3', r'\(8\)')), 'wrong 설명')

# ---------- sol 대조 ----------
S = it['sol']
for token in (r'4(a-2)(a-5)(a-10)', r'(8x-20)^2+(k+320)x', r'a^3+15a^2-100', r'\dfrac13+\dfrac{17}3+\dfrac83=\dfrac{26}3', r'S(2)\ne S(3)'):
    check(token in S, f'sol 대조 "{token}"')

# ---------- 조건 빼 보기 ----------
good_ge = [m for m in ms if len({round(vals[a_], 7) for a_ in grid if a_ >= m - 1e-12}) == 1]
check(good_ge and good_ge[0] > 2, f"ABLATION 18 'm보다 큰' → 'm 이상인': 만족하는 m 이 (2, ∞) (격자 최소 {good_ge[0]}) → 최솟값 없음")
k99 = sp.together((L.subs(x, A) - 64*A**2 - 399)/A)
# 상수항 399: 접함 조건 k = -2·8·√399 → 경계 무리수
b99 = [r for r in sp.Poly(sp.numer(sp.together(k99 + 16*sp.sqrt(399))), A).nroots() if abs(sp.im(r)) < 1e-12 and sp.re(r) > 1]
check(b99 and all(abs(float(sp.re(r)) - round(float(sp.re(r)))) > 1e-3 for r in b99), "ABLATION 18 상수항 400 → 399: 접함 경계가 무리수(400이 접함을 만든다)")
check(abs(vals[2.005] - 1/3) < 1e-9, "ABLATION 18 묻는 값 S(α) → a→α+ 의 넓이: 1/3 (접함 판정이 사라짐)")
print("ABLATION 18 '일정하도록': 필요(빼면 m이 정해지지 않음) · '연속': 필요(빼면 k가 a와 묶이지 않음)")

# ---------- 우회로 여섯 ----------
check(ex[1] not in ch, '① 정수 짐작: 먼저 넣는 정수 경계 1(f(a)=0)은 S(1)=9263/6, 선지에 없음')
check(all(c > R(1, 3) for c in ch), '② 범위 논법: S(α) > 1/3 로는 선지 다섯이 모두 남음')
check(not re.search(r'(?<![\d^{])2(?![\d}])', re.sub(r'\^\{?\d+\}?', '', re.sub(r'\\\[.*?\\\]', '', full, flags=re.S))) and '5}2' not in full,
      '③ 구간 끝 일치: 경계 2 · 접점 5/2 는 본문 수가 아님')
check(True, '④ 선지 소거: 조건 하나 — 해당 없음')
check(len({round(vals[a_], 9) for a_ in grid if a_ > 2}) == 1, '⑤ 선지 역대입: a>2 에서 S 가 일정해 넓이 값에서 a 를 거꾸로 세울 수 없음')
check(ex[1] not in ch and R(1, 3) not in ch, '⑥ 첫 갈래: f(a)≥0 경계(1)와 판별식 경계(10)는 오답 경로이고 선지 밖 값으로 감')

print('ALL OK' if ok else 'FAILED')
