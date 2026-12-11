# -*- coding: utf-8 -*-
# 29회 17번 후보 K1 (I33 변형) 검증 · author='claude'
import os, sys, re
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5_K1.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
x = sp.symbols('x', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K1' and IT['key'] == 'I33' and IT['ans'] == 5, 'cand K1 · key I33 · 정답 ⑤')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('부등식', '실근', '교점', r'\int', '|', '넓이', '접선', '최댓값', '최솟값', '오직', '의 합', '개수', '구간', '이러한'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나')


def holds(f):                                   # (가)를 뜻 그대로: 다항식 항등
    Fx = sp.integrate(f, x)
    return sp.expand(3 * (Fx - Fx.subs(x, 1)) - (x - 1) * (f + f.subs(x, 1)**2)) == 0


# 전수: 차수 4 이하 일반 다항식에서 (가)·(나)의 해
cs = sp.symbols('c0:5', real=True)
f = sum(c * x**i for i, c in enumerate(cs))
Fx = sp.integrate(f, x)
eqs = sp.Poly(sp.expand(3 * (Fx - Fx.subs(x, 1)) - (x - 1) * (f + f.subs(x, 1)**2)), x).all_coeffs() + [f.subs(x, 0) + 2]
sols = sp.solve(eqs, cs, dict=True)
fs = sorted({sp.expand(f.subs(s)) for s in sols}, key=str)
check(set(fs) == {sp.expand(-2 * (x - 1)**2), sp.expand(-4 * (x - 1)**2 + 2)}, f'(가)·(나)의 해(차수 4 이하 전수): {fs}')
check(all(holds(g) for g in fs), '두 함수 모두 (가)를 직접 만족')


def F_has_ext(g):                               # F'=g의 부호가 바뀌는 실근이 있는가
    return any(sp.Poly(g, x).eval(r - sp.Rational(1, 100)) * sp.Poly(g, x).eval(r + sp.Rational(1, 100)) < 0 for r in sp.real_roots(sp.Poly(g, x)))


f1, f2 = sp.expand(-2 * (x - 1)**2), sp.expand(-4 * (x - 1)**2 + 2)
check(not F_has_ext(f1) and F_has_ext(f2), '(다): -2(x-1)^2은 극값 없음, -4(x-1)^2+2는 극값 있음')
ans = f1.subs(x, 3)
ch = [sp.Rational(c) for c in IT['choices']]
check(ch == sorted(ch) and {ch[i + 1] - ch[i] for i in range(4)} == {2} and ch[IT['ans'] - 1] == ans == -8, f'선지 공차 2 · 정답 ⑤ = {ans}')
# 짐작 값 ≠ 정답 (같으면 실패)
guess = {'f(1)로 나눔(f(1)=2만)': f2.subs(x, 3), "F'(1)≠0이면 극값 없음으로 읽음": f2.subs(x, 3)}
for nm, g in guess.items():
    check(g != ans and g in ch, f'짐작 [{nm}] 값 {g} ≠ 정답, 선지 {ch.index(g) + 1}번')
check(f1.subs(x, 0) == f1.subs(x, 2) == f2.subs(x, 0) == f2.subs(x, 2), '대칭 짐작 f(0)=f(2)는 두 갈래를 가르지 못함')
print('     [기록] f(1)=0만 본 풀이자는 (다) 없이 정답에 닿음 — 약점(막지 못함)')
print('ABLATION 17')
check(len({g.subs(x, 3) for g in fs}) == 2, '(다)를 뺌: 값이 둘')
a = sp.symbols('a')
check(holds(a * (x - 1)**2) and holds(a * (x - 1)**2 + 2), '(나)를 뺌: a가 정해지지 않음')
src = F.I['I33']
check(src[2] == '④' and src[1][3] == '28' and (3 * 2 - 8) * (3 * (-2) - 8) == 28, '원문 I33 재현: 곱 28 (④)')
plain = lambda t: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', t))
mine = plain(IT['body'] + ''.join(c for _, c in IT['cond']))
check(len(mine) >= 0.9 * len(plain(src[0])), f'문장 길이: 원문 {len(plain(src[0]))}자, 변형 {len(mine)}자')
print('     [기록] d_step 4.5/7=0.64 < 0.78, 예상 체감 6.0–6.5: 킬러 기준 미달(출제자 기록)')
print('ALL OK' if ok else 'FAILED')
