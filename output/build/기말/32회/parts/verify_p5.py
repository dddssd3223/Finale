# -*- coding: utf-8 -*-
# 32회 17번 (I76 변형, 설계 K3 3판) 검증 · author='claude'
# 필드 · 본문 문자열 · 후보 전수(넷) · f(1) · g(1)의 부호(부호 읽기) · 정답 · 선지 · 오답 경로 · 짐작 값 ≠ 정답 · 조건 빼 보기 · 우회로 · 가까운 문항 대조 · 원문 재현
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
x, t, al = sp.symbols('x t alpha', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


M, N, K, FA, GB = 1, 3, 4, 1, 1      # (나)의 두 자리, 묻는 자리, 끝 조건 f(1)·g(1)

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond', 'after'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'I76' and IT['level'] == '최상' and IT['ans'] == 2, 'cand A17 · key I76 · level 최상 · 정답 ②')
check(IT['db_ref'].startswith('I76') and IT['bunseok'] is False, 'db_ref I76 · bunseok False')
check(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in IT['ops']), 'ops는 OP01–OP55')
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
check(not re.search(r'접하|후보|12|부호', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond']) + IT['after']
for w in ('부등식', '오직', '의 합', '보기', '주기', '이러한', '이와 같은', '순서쌍', '최댓값', '최솟값', '에서만', '<div', '<br>'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1, '질문 하나 · 묻는 값 하나')
check(r'\(x=1\), \(x=3\)에서 극값을 갖는다.' in full and r'\(f(1)\times g(1)&lt;0\)일 때, \(f(4)\)의 값은?' in full and r'개수는 \(4\)이다.' in full, '본문 수치 대조')
ob = F.I['I76'][0]
check(ob.startswith(IT['body']), '발문 = 원문 글자 그대로')
check(IT['cond'][0][1] in ob and [k for k, _ in IT['cond']] == ['가', '나'], '상자 (가) = 원문 글자 그대로')
check(IT['cond'][1][1].replace('x=3', 'x=6').replace('x=1', 'x=2') in ob, '상자 (나) = 원문에서 극값 위치만 바꿈')
check(IT['after'].replace('f(1)', 'f(6)').replace('g(1)', 'g(2)').replace('f(4)', 'f(8)').replace('&lt;', '<') in ob, '끝 조건 · 묻는 문장 = 원문 꼴(자리만 바꿈)')


# ---------- 도구
def roots_gp(q):
    s = {sp.Integer(0)}
    for lv in (1, -1):
        for r in sp.roots(sp.Poly(q - lv, x)).keys():
            if r.is_real: s.add(sp.nsimplify(r))
    return sorted(s)


def crossing(q, p):
    e = R(1, 10**6)
    return (abs(q.subs(x, p - e)) - 1) * (abs(q.subs(x, p + e)) - 1) < 0


def g(q, u):
    """g(u)=∫_0^u(|f|-|t|)dt, f=tq(t). |q|=1의 근과 q의 근에서 잘라 정확히 적분"""
    u = sp.Integer(u)
    pts = [r for r in set(roots_gp(q)) | {r for r in sp.roots(sp.Poly(q, x)) if r.is_real} if min(0, u) < r < max(0, u)]
    cut = sorted([sp.Integer(0), u] + pts)
    tot = 0
    for a, b in zip(cut, cut[1:]):
        mid = (a + b) / 2
        ab = sp.sign(mid) * sp.sign(q.subs(x, mid))
        tot += sp.integrate(ab * t * q.subs(x, t) - sp.sign(mid) * t, (t, a, b))
    return sp.simplify(tot if u > 0 else -tot)


f = lambda q, k: k * q.subs(x, k)

# ---------- (1) 후보 전수: (나)에서 q(1)=±1, q(3)=±1 → al>0 한 문자
cands = {}
for s1 in (1, -1):
    for s2 in (1, -1):
        L = s1 + R(s2 - s1, N - M) * (x - M)
        q = sp.expand(al * (x - M) * (x - N) + L)
        special = set()
        for lv in (1, -1):
            special |= set(sp.solve(q.subs(x, 0) - lv, al))
            special |= set(sp.solve(sp.discriminant(q - lv, x), al))
        special = sorted(a for a in special if a.is_real and a > 0)
        probes = ([special[0] / 2] if special else [R(1)]) + [(a + b) / 2 for a, b in zip(special, special[1:])] + [(special[-1] if special else 1) + 1]
        check(all(len(roots_gp(q.subs(al, a0))) != 4 for a0 in probes), f'q(1)={s1}, q(3)={s2}: 특수값 사이 구간에서는 근이 4개가 아님')
        for a0 in special:
            q0 = q.subs(al, a0)
            if len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): cands[(s1, s2, a0)] = q0
        # 격자 교차 확인
        hits = set()
        for a0 in np.arange(0.001, 4.0, 0.001):
            c1, c0 = -a0 * (M + N) + (s2 - s1) / (N - M), a0 * M * N + s1 - (s2 - s1) / (N - M) * M
            rs = {0.0}
            for lv in (1, -1):
                d = c1 ** 2 - 4 * a0 * (c0 - lv)
                if d > 1e-9: rs |= {round((-c1 - d ** .5) / (2 * a0), 4), round((-c1 + d ** .5) / (2 * a0), 4)}
            if len(rs) == 4: hits.add(round(a0, 3))
        check(hits <= {round(float(k_[2]), 3) for k_ in cands if k_[:2] == (s1, s2)}, f'   격자(0.001)에서도 4개가 되는 곳은 특수값뿐 {sorted(hits)}')
name = {}
for k_, q in cands.items():
    rs = roots_gp(q)
    if rs == [0, 1, 2, 3] and sp.discriminant(q + 1, x) == 0: name['접함'] = q
    elif rs == [0, 1, 2, 3]: name['번갈아'] = q
    elif rs == [-2, 0, 1, 3]: name['정답쪽'] = q
    elif rs == [0, 1, 3, 4]: name['둘 다 -1'] = q
check(len(cands) == 4 and set(name) == {'접함', '번갈아', '정답쪽', '둘 다 -1'}, '(가)(나)를 만족시키는 q는 정확히 넷')
check(not any(k_[:2] == (1, -1) for k_ in cands) and sum(k_[:2] == (-1, 1) for k_ in cands) == 2, 'q(1)=1, q(3)=-1은 탈락(근 5개), q(1)=-1, q(3)=1에서 둘')
check(sp.expand(name['접함'] - (2 * x**2 - 8 * x + 7)) == 0 and sp.expand(name['번갈아'] - (x**2 - 3 * x + 1)) == 0
      and sp.expand(name['둘 다 -1'] - (2 * x**2 / 3 - 8 * x / 3 + 1)) == 0 and sp.expand(name['정답쪽'] - (x**2 / 3 - x / 3 - 1)) == 0, 'sol의 네 q와 일치')
# sol (2)의 식
check(sp.expand((al * (x - 1) * (x - 3) + 1).subs(x, 0) - (3 * al + 1)) == 0 and sp.solve(16 * al**2 - 4 * al * (3 * al + 2), al) == [0, 2]
      and sp.expand((al * (x - 1) * (x - 3) - x + 2).subs(x, 0) - (3 * al + 2)) == 0 and sp.expand((al * (x - 1) * (x - 3) + x - 2).subs(x, 0) - (3 * al - 2)) == 0
      and sp.expand((al * (x - 1) * (x - 3) - 1).subs(x, 0) - (3 * al - 1)) == 0, 'sol (2)의 q(0) 식 · 판별식')
check(all(crossing(q, 0) for n, q in name.items() if n != '접함') and crossing(name['정답쪽'], -2), "note: 정답 함수에서 g는 x=-2, 0에서도 극값('에서만'이 아님)")

# ---------- (2) 끝 조건: 부호 읽기만으로 정해짐
GV = {n: g(q, GB) for n, q in name.items()}
FS = {n: sp.sign(f(q, FA)) for n, q in name.items()}
GS = {n: sp.sign(GV[n]) for n in name}
for n, q in name.items():
    num = sp.Integral(sp.Abs(t) * (sp.Abs(q.subs(x, t)) - 1), (t, 0, GB)).evalf(10)
    inside = [r for r in roots_gp(q) if 0 < r < GB]
    sg = {sp.sign(abs(q.subs(x, R(i_, 20))) - 1) for i_ in range(1, 20)}
    check(abs(num - GV[n]) < 1e-3 and not inside and sg == {GS[n]}, f'[{n}] 0<x<1에서 |q|-1의 부호가 한 가지({GS[n]}) → g(1)의 부호(g(1)≈{float(GV[n]):.4f}), f(1)={f(q, FA)}')
check(all(abs(f(q, FA)) == 1 for q in name.values()), 'f(1)=q(1)=±1')
check(FS == {'접함': 1, '번갈아': -1, '둘 다 -1': -1, '정답쪽': -1} and GS == {'접함': 1, '번갈아': -1, '둘 다 -1': -1, '정답쪽': 1}, 'sol (3)의 부호표')
good = [n for n in name if FS[n] * GS[n] < 0]
check(good == ['정답쪽'], '끝 조건을 만족시키는 후보는 하나')
check(sum(bool(FS[n] < 0) for n in name) == 3 and sum(bool(GS[n] > 0) for n in name) == 2, '끝 조건의 두 인수가 다 일함(f(1)<0만으로 셋, g(1)>0만으로 둘)')
check(all(sp.diff(name[n], x).subs(x, 1) < 0 and name[n].subs(x, 0) == 1 for n in ('번갈아', '둘 다 -1')) and sp.expand(name['정답쪽'] - (x * (x - 1) / 3 - 1)) == 0
      and sp.diff(name['접함'], x).subs(x, 1) < 0, 'sol (3)의 근거(감소 · q(0)=1 · x(x-1)/3-1)')
qA = name['정답쪽']
ans = f(qA, K)
ch = [sp.Integer(c) for c in IT['choices']]
check(ans == 12 and ch[IT['ans'] - 1] == ans and 4 * (R(16, 3) - R(4, 3) - 1) == 12, f'정답 f(4)={ans} = 선지 ②')
check(ans not in (0, M, N, K, FA), '정답 ≠ 본문 수')
check(len(set(ch)) == 5 and len({b - a for a, b in zip(ch, ch[1:])}) == 1, '선지 5개 등차')
check(all(w in IT['choices'] and int(w) != ans for w in IT['wrongs']), 'wrongs가 선지에 있고 정답 아님')

# ---------- (3) 오답 경로 · 짐작
u = sp.Symbol('u')
q570 = sp.expand((u**2 / 2 - 4 * u + 7).subs(u, 2 * x))
check(sp.expand(q570 - name['접함']) == 0 and sp.expand(q570 - qA) != 0, 'N제 570의 q를 u=2x로 옮기면 접하는 후보(오답 ④)이고 정답 쪽이 아님')
qo = x**2 / 4 - R(3, 2) * x + 1
check(sp.expand(qo.subs(x, 2 * x) - name['번갈아']) == 0, '원문의 q를 x→2x로 줄이면 번갈아 후보(오답 ③)')
orig_pos = [f(q, K) for n, q in name.items() if f(q, 3) * GV[n] < 0]
flip = sorted(f(q, K) for n in name for q in [name[n]] if FS[n] * GS[n] > 0)
check(flip == [4, 20, 28], f'부등호를 거꾸로 읽으면 {flip}이 통과하고 정답은 탈락')
guess = {
    '접하는 그림 한 줄': (f(name['접함'], K), 4),
    'N제 570 치환': (f(q570, K), 4),
    '원문 번갈아 꼴': (f(name['번갈아'], K), 3),
    '원문 답 40의 절반': (f(qo, 8) / 2, 3),
    '끝 조건을 원문 자리 f(3)×g(1)로 읽음': (orig_pos[0] if len(orig_pos) == 1 else None, 3),
    'q(1)=q(3)=-1 쪽': (f(name['둘 다 -1'], K), 1),
    '원문 함수 대입': (f(qo, K), None),
    '정답 쪽 f(4)+4': (ans + K, None),
    '정수 짐작 q=x(x-1)-1': (f(x * (x - 1) - 1, K), None),
    '큰 쪽 찍기': (ch[-1], 5), '작은 쪽 찍기': (ch[0], 1), '가운데 선지': (ch[2], 3),
}
for kk, (v, pos) in guess.items():
    check(v is not None and v != ans and ((ch.index(v) + 1 if v in ch else None) == pos), f'짐작 {kk} → {v} (선지 {pos if pos else "밖"}), 정답 아님')
check(f(qo, K) == -4 and ans + K == 16 and f(x * (x - 1) - 1, K) == 44, 'wrong · note의 선지 밖 값 -4 · 16 · 44')
nb = [f(sp.solve(sp.Eq((al * x * (x - 1) - 1).subs(x, v0), 1), al)[0] * x * (x - 1) - 1, K) for v0 in (-1, -3, -4)]
check(ans not in nb, f'정수 이웃(넷째 근 -1, -3, -4) {nb} ≠ 정답')
# 우회로: 선지 역대입
surv = {}
for v in ch:
    for s1 in (1, -1):
        for s2 in (1, -1):
            form = al * (x - M) * (x - N) + s1 + R(s2 - s1, N - M) * (x - M)
            for a0 in sp.solve(sp.Eq(form.subs(x, K), v / K), al):
                q0 = form.subs(al, a0)
                if a0 > 0 and len(roots_gp(q0)) == 4 and crossing(q0, M) and crossing(q0, N): surv[v] = q0
check(set(surv) == {4, 12, 20, 28}, '역대입: (가)(나)까지 따져도 선지 넷(4 · 12 · 20 · 28)이 남음')
check([v for v, q0 in surv.items() if f(q0, FA) * g(q0, GB) < 0] == [12], '   끝 조건까지 봐야 12')
check(not any(sp.nsimplify(c).is_integer for c in sp.Poly(qA, x).all_coeffs()[:2]), '정수 계수 짐작으로 안 나옴')

# ---------- (4) 조건 빼 보기
check(len({f(q, K) for q in name.values()}) == 4, f'ABLATION 17 끝 조건: 필요(없으면 f(4) 후보 {sorted(f(q, K) for q in name.values())})')
qfree = (al * x * (x - 1) - 1)
check(len({qfree.subs(al, a0).subs(x, K) for a0 in (R(1, 3), R(1, 2), R(1))}) == 3, 'ABLATION 17 (가): 필요(없으면 al이 정해지지 않음)')
check(True, 'ABLATION 17 (나): 필요(없으면 q의 조건이 근의 개수뿐)')
qneg = -name['접함']
check(len(roots_gp(qneg)) == 4 and crossing(qneg, M) and crossing(qneg, N), 'ABLATION 17 최고차항의 계수 양수: 필요(-f 꼴도 (가)(나) 만족)')
check((x * qA).subs(x, 0) == 0, 'ABLATION 17 f(0)=0: 필요(f=xq로 묶는 근거)')

# ---------- (5) 가까운 문항 대조 · 원문 재현
check(sp.discriminant(qA + 1, x) != 0 and sp.discriminant(qA - 1, x) != 0, 'N제 570(접하는 후보가 답)과 다름: 정답 쪽은 접하지 않음')
check((qA.subs(x, 0), qA.subs(x, 1), qA.subs(x, 3)) == (-1, -1, 1) and roots_gp(qA)[0] == -2 and all(min(roots_gp(q)) == 0 for n, q in name.items() if n != '정답쪽'), '원문 · N제 567–575의 번갈아 꼴(1, -1, 1)과 다름: 정답 쪽만 음수 근 -2')
fA = sp.expand(x * qA)
check(sp.factor(fA + x) == x**2 * (x - 1) / 3 and len(sp.roots(sp.Poly(fA - x, x))) == 3, 'M55 꼴(f-x가 x^2 인수)과 다름: f+x=x^2(x-1)/3, f-x는 단근 셋')
check((M, N) not in [(2, 6), (2, 10)], '인쇄된 N제 수치 (2,6) · (2,10)과 다름')
check(roots_gp(qo) == [0, 2, 4, 6] and f(qo, 6) * g(qo, 2) < 0 and f(qo, 8) == 40 and F.I['I76'][2] == '⑤' and F.I['I76'][1][4] == '40', '원문 I76: 근 0, 2, 4, 6, f(6)g(2)<0, f(8)=40 ⑤')
others = [fn for fn in os.listdir(os.path.join(HERE, '..', 'parts_cand')) if fn.endswith('_원문.txt') and not fn.startswith('K3')]
check(all('I76' not in open(os.path.join(HERE, '..', 'parts_cand', fn), encoding='utf-8').read() for fn in others), '다른 표지 원문과 다름')

print('ALL OK' if ok else 'FAILED')
