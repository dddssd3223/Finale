# -*- coding: utf-8 -*-
# A18 재출제 1판 (23회 18번 후보, 원문 J43, db_ref 'J43 킬러 설계A') 검증
# 원문 값 · 후보 p(조건마다 따로) · 후보별 판정 · 증거 f · 정답 유일 · 선지 등차
# · 우회로 여섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입 · 첫 갈래) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); P = sp.Symbol('p', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'J43' and it['ans'] == 3 and it['db_ref'] == 'J43 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert [c[0] for c in it['cond']] == ['가', '나', '다'] and len(it['wrongs']) >= 2
assert "판='J43-F1'" in it['note'] and '예상 체감' in it['note'] and '겹침 점검' in it['note'] and 'd_step' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래', '후보표', '17번 대조'):
    assert w_ in it['note'], w_
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '최솟값', '최댓값', '역함수', '대칭', '넓이', 'dy', '보기', '경우', '이러한'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?')
head = ''.join(l for l in open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0])
for w_ in ('p=1', 'p=3', '15', '직사각형'):
    assert w_ not in head, w_                      # 머리 주석에 풀이 없음

# ---------- 원문 J43 ----------
go1, go2 = 8 - x/3, 24 - 3*x                        # y=x 대칭인 g의 한 예(0<=x<=6, 6<=x<=8)
assert go1.subs(x, 0) == 8 and go1.subs(x, 6) == 6 and go2.subs(x, 6) == 6 and go2.subs(x, 8) == 0
assert sp.integrate(go1, (x, 0, 6)) - sp.integrate(go2, (x, 6, 8)) == 36 and F.I['J43'][2] == '36'
print('원문 J43: f 소거 후 ∫0^6 g - ∫6^8 g = 36 OK')

# ---------- 변형 ----------
B, K, A0 = 5, -3, -9
g = -R(3, 2)*(x**2 - 4*x + 5)
assert r'g(x)=-\dfrac32(x^2-4x+5)' in it['body'] and r'[0,\ 5]' in it['body'] and r'\int_0^5|f(x)-g(x)|\,dx' in it['body']
assert r'f(0)=-9' in it['cond'][0][1] and r'f(p)=-3' in it['cond'][0][1] and '증가' in it['cond'][0][1]
assert '에서만 만난다' in it['cond'][1][1] and r'F(0)+F(5)=2F(p)' in it['cond'][2][1]
Gam = sp.integrate(g, x)                             # ∫0^x g
Gp = sp.expand(2*Gam.subs(x, P) - Gam.subs(x, B))   # 부호 (-,+)일 때 f를 지운 식 ∫0^p g - ∫p^5 g

# 부호: f(0) < g(0), f(5) > f(p) = -3 > g(5) → (0,p)에서 f<g, (p,5)에서 f>g (두 후보 공통)
assert A0 < g.subs(x, 0) == -R(15, 2) and g.subs(x, B) == -15 < K

# 조건마다 따로 적용한 후보표
cand = sorted(sp.solve(sp.Eq(g, K), x))                                   # (나)의 f(p)=g(p) + (가)의 f(p)=-3
assert cand == [1, 3] and sp.expand(g - K + R(3, 2)*(x - 1)*(x - 3)) == 0
c_sign = [q for q in cand if Gp.subs(P, q) > 0]                           # 소거 식 양수(g로 끼우기): 둘 다 통과
c_end = [q for q in cand if A0 < g.subs(x, 0) and g.subs(x, B) < K]       # 끝값 비교: 둘 다 통과
c_inc = [q for q in cand if K*q > K*(B - q)]                              # 증가 + (다): ∫0^p f < Kp, ∫p^5 f > K(5-p)
c_naive = [q for q in cand if q > B - q]                                  # 부호를 놓친 짐작(왼쪽 구간이 더 길어야)
assert c_sign == [1, 3] and c_end == [1, 3] and c_inc == [1] and c_naive == [3]
print('후보표: (나)+f(p)=-3 → p=1,3 | +소거 식 양수 → 1,3 (버리지 못함) | +끝값 비교 → 1,3 (버리지 못함) | +증가·(다) → 1 | 짐작 p>5/2 → 3 (오답)')
for q in cand:
    print(f'  p={q}: 소거 식 {Gp.subs(P, q)}, ∫0^p g={Gam.subs(x, q)}, ∫p^5 g={Gam.subs(x, B) - Gam.subs(x, q)}, 직사각형 비교 {K*q} > {K*(B - q)} : {K*q > K*(B - q)}')

def check_f(pieces, q, inc=True, a0=A0, sgnL=-1):
    """pieces: [(식, a, b)] 이어 붙인 f. 연속 · f(0) · f(q)=g(q) · (증가) · 부호 · (다)를 확인하고 ∫|f-g|를 돌려준다."""
    for (e1, a1, b1), (e2, a2, b2) in zip(pieces, pieces[1:]):
        assert b1 == a2 and sp.simplify(e1.subs(x, b1) - e2.subs(x, a2)) == 0
    assert pieces[0][1] == 0 and pieces[-1][2] == B
    if a0 is not None: assert pieces[0][0].subs(x, 0) == a0
    tot = 0; IL = 0; IR = 0
    for e, a, b in pieces:
        for i in range(1, 200):
            t = a + (b - a)*R(i, 200)
            d = e.subs(x, t) - g.subs(x, t)
            if t < q: assert sp.sign(d) == sgnL, (t, d)
            elif t > q: assert d > 0, (t, d)
            if inc: assert sp.diff(e, x).subs(x, t) > 0, (t,)
        if inc: assert sp.diff(e, x).subs(x, a) >= 0 and sp.diff(e, x).subs(x, b) >= 0
        sg = sgnL if b <= q else 1
        tot += sg*sp.integrate(e - g, (x, a, b))
        if b <= q: IL += sp.integrate(e, (x, a, b))
        else: IR += sp.integrate(e, (x, a, b))
    assert all(b <= q or a >= q for _, a, b in pieces)
    ev = [e for e, a, b in pieces if a <= q <= b][0]
    assert ev.subs(x, q) == g.subs(x, q)
    assert IL == IR, (IL, IR)                         # (다) F(p)-F(0)=F(5)-F(p)
    return sp.nsimplify(tot), IL

# 정답 p=1의 증거 f (sol의 예)
f1 = [(g - R(3, 2)*(1 - x)**2, 0, 1), (g + R(1, 8)*(x - 1), 1, 2), (R(1, 8)*(x - 13), 2, 5)]
v1, I1 = check_f(f1, 1)
assert v1 == 15 == Gp.subs(P, 1) and I1 == -R(11, 2) and f1[0][0].subs(x, 1) == K
assert r'-\dfrac{11}2' in it['sol'] and r'\dfrac18(x-13)' in it['sol']
print('p=1 증거 f: 조건 모두 만족, ∫0^1 f = ∫1^5 f =', I1, ', ∫|f-g| =', v1)

# p=3은 불가능: 증가 → ∫0^3 f < 3K = -9, ∫3^5 f > 2K = -6
assert K*3 < K*2
# 일반식: 증가하는 f, f(p)=k<0, (다) ⇒ k*p > k*(5-p) ⇒ p < 5/2
assert sp.solve_univariate_inequality(K*P > K*(B - P), P, relational=False) == sp.Interval.open(-sp.oo, R(5, 2))

ans_val = Gp.subs(P, 1)
ch = [sp.Integer(c) for c in it['choices']]
assert ans_val == 15 and ch[it['ans'] - 1] == ans_val and it['ans'] == 3
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 4
assert Gam.subs(x, 1) == -5 and Gam.subs(x, B) - Gam.subs(x, 1) == -20
print('정답 유일: p = 1 → 값', ans_val, '→ 선지', it['ans'])

# 오답 실재
assert Gp.subs(P, 3) == 7 and '7' in it['wrongs'] and it['choices'].index('7') == 0        # p=3 (짐작)
assert Gp.subs(P, 2) == 11 and '11' in it['wrongs'] and it['choices'].index('11') == 1     # 꼭짓점 x=2
assert sp.solve(sp.diff(g, x), x) == [2]
for w_ in it['wrongs']:
    assert w_ in it['choices'] and w_ != it['choices'][it['ans'] - 1]
assert all(s_ in it['wrong'] for s_ in ('① \\(7\\)', '② \\(11\\)', '④ \\(19\\)', '⑤ \\(23\\)'))
body_nums = {R(3, 2), 4, 5, 0, -9, -3, 2}
assert ans_val not in body_nums                                                           # 정답이 본문 수와 다름
print('갈래: p=3(구간이 긴 쪽 짐작) → ① 7 / p=1 정답 ③ 15 / ② 11 꼭짓점 x=2 / ④⑤ 채움')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 후보 1, 3 모두 정수. 짐작 p=3은 오답.
assert c_naive == [3] and Gp.subs(P, 3) != ans_val
# ② 범위 논법: f(p)=-3 없이 증가·(다)만 → g(p)<0이므로 0<p<5/2. 그 범위의 소거 식 값에 선지가 둘 이상.
assert sp.diff(Gp, P) == sp.expand(2*g.subs(x, P)) and sp.solve(g, x) == []               # g<0 항상 → 소거 식은 p에 대해 감소
lo, hi = Gp.subs(P, R(5, 2)), Gp.subs(P, 0)
assert lo == R(75, 8) and hi == 25
left = [c for c in ch if lo < c < hi]
assert len(left) >= 2 and left == [11, 15, 19, 23]
# f가 실제로 있는 p(0<p<=2): ∫0^p g > ∫p^2 g + 3*g(2) ⇔ 2Γ(p) > Γ(2) - 9/2
real_ok = [R(i, 100) for i in range(1, 200) if 2*Gam.subs(x, R(i, 100)) > Gam.subs(x, 2) + 3*g.subs(x, 2)]
vals = [Gp.subs(P, q) for q in real_ok]
left2 = [c for c in ch if min(vals) < c < max(vals)]
assert len(left2) >= 2 and 1 in real_ok and 3 not in real_ok
print('  범위 논법: 0<p<5/2에서 값', lo, '~', hi, '남는 선지', left, '| f가 있는 p ≤', float(max(real_ok)), '남는 선지', left2)
# ③ 구간 끝 일치: 경계 p=5/2의 값은 선지에 없음
assert lo not in ch
# ④ 선지 소거: 후보 둘의 값이 모두 선지에
assert all(Gp.subs(P, q) in ch for q in cand)
# ⑤ 선지 역대입: 선지 값 v에서 p를 구하려면 삼차방정식
assert sp.degree(Gp, P) == 3
# ⑥ 첫 갈래: 짐작으로 먼저 고르는 p=3은 오답
assert Gp.subs(P, c_naive[0]) == ch[0]
print('우회로: 정수 짐작 p=3 오답 / 범위 논법은 선지 둘 이상 남음 / 경계 값 75/8 선지 없음 / 후보 값 둘 다 선지 / 역대입은 삼차방정식 / 첫 갈래 p=3 오답')

# ---------- 조건 빼 보기 ----------
# (가)의 증가를 빼면 p=3에도 f가 있다
f3 = [(g - R(1, 2)*(3 - x), 0, 3), (g + R(57, 16)*(x - 3)*(5 - x), 3, 5)]
v3, I3 = check_f(f3, 3, inc=False)
assert v3 == 7 and sp.diff(f3[1][0], x).subs(x, R(9, 2)) < 0
print('ABLATION 18 (가)의 증가: 필요(빼면 p=3에도 f가 존재 → 값 7과 15 둘)')
# (가)의 f(0)=-9를 빼면 왼쪽 부호가 정해지지 않는다: p=1, (0,1)에서 f>g인 증가함수
f1b = [(g + (1 - x), 0, 1), (g + R(1, 4)*(x - 1), 1, 2), (-R(5, 4) + R(1, 4)*(x - 2), 2, 5)]
v1b, I1b = check_f(f1b, 1, a0=None, sgnL=1)
assert v1b == 16 != ans_val
print('ABLATION 18 (가)의 f(0)=-9: 필요(빼면 p=1에서 왼쪽 f>g인 f도 가능 → 값', v1b, ')')
# (가)의 f(p)=-3을 빼면 p가 정해지지 않는다: p=1/2
q_ = R(1, 2); t_ = sp.Symbol('t')
m_ = (g.subs(x, 0) - A0)/q_**2
fl = g - m_*(q_ - x)**2
fm = g + t_*(x - q_); fr = g.subs(x, 2) + t_*(2 - q_) + t_*(x - 2)
tv = sp.solve(sp.Eq(sp.integrate(fl, (x, 0, q_)), sp.integrate(fm, (x, q_, 2)) + sp.integrate(fr, (x, 2, B))), t_)[0]
assert tv > 0
fh = [(fl, 0, q_), (fm.subs(t_, tv), q_, 2), (fr.subs(t_, tv), 2, B)]
vh, Ih = check_f(fh, q_)
assert vh == Gp.subs(P, q_) == R(151, 8) != ans_val
print('ABLATION 18 (가)의 f(p)=-3: 필요(빼면 p가 정해지지 않음, p=1/2에도 f가 존재 → 값', vh, ')')
# (나)를 빼면 부호 구간이 없다: p=1 증거 f에서 오른쪽 한 조각을 g 아래로 내려도 (가)(다)는 유지될 수 있으나 값이 달라짐 → 소거 불가
# (다)를 빼면: p=1, 같은 왼쪽 조각에 오른쪽 조각만 바꾸면 값이 달라진다
f1c = [(g - R(3, 2)*(1 - x)**2, 0, 1), (g + R(1, 4)*(x - 1), 1, 2), (-R(5, 4) + R(1, 4)*(x - 2), 2, 5)]
tot_c = sum((-1 if b <= 1 else 1)*sp.integrate(e - g, (x, a, b)) for e, a, b in f1c)
assert tot_c != ans_val and sp.integrate(f1c[0][0], (x, 0, 1)) != sum(sp.integrate(e, (x, a, b)) for e, a, b in f1c[1:])
print('ABLATION 18 (다): 필요(빼면 값이 f에 따라 달라짐: 예', tot_c, ')')
# (나)를 빼면: 만나는 점이 p가 아니어도 되므로 f(p)=g(p)를 쓸 수 없고 부호 구간도 없다 → p·값 모두 정해지지 않음
#   예: p=2, f는 x=1에서만 g와 만나는 위 증거 f1c 꼴(f(2)≠g(2))이어도 (가)의 형식 조건은 맞출 수 있다
assert f1[1][0].subs(x, 2) != g.subs(x, 2)
print('ABLATION 18 (나): 필요(빼면 f(p)=g(p)도 부호 구간도 없어 p와 값이 정해지지 않음)')
print('ALL OK')
