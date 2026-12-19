# -*- coding: utf-8 -*-
# 16회 서답형2 (J66 후보_순위 4 학교식, 답만 3단계) 검증 · author='claude'
import sympy as sp, os, sys, re
t, a = sp.symbols('t a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def V(sgn=1, p=2, k=5):
    return sgn * t * (t - p) * (t - a) * (t - k * a)


def turns(v, a0):
    """출발한 후(t>0) 운동 방향을 바꾸는 시각 = v의 양수인 영점 가운데 겹친 횟수가 홀수인 것"""
    rts = sp.roots(sp.Poly(sp.expand(v.subs(a, a0)), t))
    assert sum(rts.values()) == 4 and all(r.is_real for r in rts)
    out = sorted(r for r, m in rts.items() if r > 0 and m % 2 == 1)
    w = sp.expand(v.subs(a, a0))                      # 부호를 직접 넣어 다시 확인
    pos = sorted(r for r in rts if r > 0)
    pts = [pos[0] / 2] + [(pos[i] + pos[i + 1]) / 2 for i in range(len(pos) - 1)] + [pos[-1] + 1] if pos else []
    sg = [sp.sign(w.subs(t, q)) for q in pts]
    chk = [pos[i] for i in range(len(pos)) if sg[i] != sg[i + 1]]
    assert chk == out, (a0, chk, out)
    return out


def allowed(v, grid):
    """운동 방향을 한 번만 바꾸는 a(a≥0): 양수인 영점이 서로 다르면 세 번이므로 겹치는 a(판별식 0)만 후보"""
    q = sp.Poly(sp.cancel(v / t), t)
    cands = sorted(set(r for r in sp.solve(sp.discriminant(q, t), a) if r >= 0) | set(r for r in sp.solve(q.eval(0), a) if r >= 0))
    for g in grid:                                    # 후보 밖의 a는 한 번이 아님(격자 전수)
        assert (len(turns(v, g)) == 1) == (g in cands and len(turns(v, g)) == 1)
        if g not in cands: assert len(turns(v, g)) == 3, g
    return [c for c in cands if len(turns(v, c)) == 1]


def disp(v, a0, q=2):
    return sp.integrate(v.subs(a, a0), (t, 0, q))


def parse(sv):
    m = re.search(r'\\\((.*?)\\\)', sv).group(1)
    m2 = re.fullmatch(r'(-?)\\d?frac\{(\d+)\}\{(\d+)\}', m)
    return (-1 if m2[1] else 1) * R(int(m2[2]), int(m2[3])) if m2 else sp.Integer(m)


GRID = [R(i, 20) for i in range(0, 241)]             # 0, 1/20, …, 12
v = V()
# ---- (1) a=2
assert sp.factor(v.subs(a, 2)) == t * (t - 2) ** 2 * (t - 10)
T1 = turns(v, 2); assert T1 == [10]
A1 = T1[0]
# ---- (2) 허용되는 a 전수
al = allowed(v, GRID)
assert al == [0, R(2, 5), 2], al
assert [turns(v, c) for c in al] == [[2], [R(2, 5)], [10]]
A2 = len(al)
# ---- (3) 위치의 변화량
Fa = sp.expand(sp.integrate(v, (t, 0, 2)))
assert Fa == -R(20, 3) * a ** 2 + 8 * a - R(8, 5)
vals = [disp(v, c) for c in al]
assert vals == [-R(8, 5), R(8, 15), -R(184, 15)] and vals == [Fa.subs(a, c) for c in al]
A3 = max(vals); assert vals.count(A3) == 1 and al[vals.index(A3)] == R(2, 5)
# sol에 적은 전개식·fast의 부호 판단
assert sp.expand(v.subs(a, R(2, 5))) == t ** 4 - R(22, 5) * t ** 3 + R(28, 5) * t ** 2 - R(8, 5) * t
assert sp.expand(v.subs(a, 2)) == t ** 4 - 14 * t ** 3 + 44 * t ** 2 - 40 * t
assert R(32, 5) - R(88, 5) + R(224, 15) - R(16, 5) == R(8, 15) and R(32, 5) - 56 + R(352, 3) - 80 == -R(184, 15)
for c in (0, 2):
    assert all(v.subs({a: c, t: R(i, 50)}) <= 0 for i in range(0, 101))
got = [parse(s) for s in S2['ans']]
assert got == [A1, A2, A3], (got, A1, A2, A3)
assert (A1, A2, A3) == (10, 3, R(8, 15))
print('S2 답', A1, A2, A3, '· 허용되는 a', al)
# 답이 본문·소문항에 나온 수와 다르고 서로 다름
assert len({A1, A2, A3}) == 3 and not ({A1, A2, A3} & {0, 2, 5})
# 배점 합 10, 판단 자리 (2)가 가장 큼
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs'])
# 본문 점검
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(s for s, _ in S2['subs'])
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt
assert '<br>' not in txt and '<div' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note'): assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', S2[fld]), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for s, _ in S2['subs']: assert not re.search(r'[<>]', s)

# ---- wrong에 적은 값 계산
W = S2['wrong']
assert v.subs({a: 2, t: 2}) == 0 and 2 not in T1                               # (1) 멈추는 시각 2
assert len([c for c in al if c != 0]) == 2 and len([c for c in al if c != R(2, 5)]) == 2   # (2) 하나를 놓침
vx = sp.solve(sp.diff(Fa, a), a); assert vx == [R(3, 5)] and Fa.subs(a, R(3, 5)) == R(4, 5) and len(turns(v, R(3, 5))) == 3
assert max(disp(v, 0), disp(v, 2)) == -R(8, 5)                                 # a=2/5를 놓침
vm = V(sgn=-1); assert max(disp(vm, c) for c in al) == R(184, 15) == disp(vm, 2)   # 부호 -
for wv in (r'\(2\)', r'\(1\)', r'\(\dfrac45\)', r'\(-\dfrac85\)', r'\(\dfrac{184}{15}\)'):
    assert wv in W, wv
assert A1 != 2 and A2 not in (1, 2) and A3 not in (R(4, 5), -R(8, 5), R(184, 15))

# ---- 원문 J66 직접 풀이: -t(t-1)(t-a)(t-2a), 허용 a=0, 1/2, 1, 최댓값 4/15 (정답 ③)
vo = V(sgn=-1, p=1, k=2)
ao = allowed(vo, GRID); assert ao == [0, R(1, 2), 1]
assert max(disp(vo, c) for c in ao) == R(4, 15) == disp(vo, 1)
assert F.I['J66'][2] == '③' and F.I['J66'][1][2] == r'\dfrac4{15}'
print('원문 J66 답 4/15 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# a≥0: 음수 a는 양수인 영점이 2뿐이라 모두 한 번
assert all(turns(v, -R(i, 4)) == [2] for i in range(1, 40))
abl('a≥0', '필요((2): 빼면 음수 a가 모두 방향을 한 번만 바꿔 개수가 정해지지 않음. (3)의 값은 그대로)')
# '출발한 후'(t=0 제외): a=0에서 t=0의 영점을 세면 한 번이 아님 → 개수 2
assert sp.roots(sp.Poly(sp.expand(v.subs(a, 0)), t)) == {0: 3, 2: 1}
abl('출발한 후(t>0)', '필요((2): t=0의 영점까지 세면 a=0이 빠져 2개)')
# '한 번만'
assert all(len(turns(v, g)) in (1, 3) for g in GRID)
abl('한 번만', '필요((2)·(3): 세 번이면 a가 끝없이 많고, 두 번인 a는 없음)')
# 앞의 부호 +
assert turns(vm, 2) == [10] and allowed(vm, GRID) == al
abl('속도식의 부호 +', '필요((3): 원문처럼 -이면 최댓값이 184/15, 최대인 a도 2로 바뀜. (1)·(2)는 그대로)')
# 고정된 영점 2
v1 = V(p=1); a1 = allowed(v1, GRID)
assert a1 == [0, R(1, 5), 1] and turns(v1, 2) == [1, 2, 10]
abl('고정된 영점 2', f'필요(1이면 허용 a={a1}, (1)의 a=2에서는 세 번 바꿔 물음이 성립하지 않음)')
# 배율 5
v2 = V(k=2); a2 = allowed(v2, GRID)
assert a2 == [0, 1, 2] and turns(v2, 2) == [4] and max(disp(v2, c) for c in a2) == -R(4, 15)
abl('배율 5a', f'필요(2a이면 (1) 4, 허용 a={a2}, (3) -4/15)')
# 적분 구간 [0,2]
assert max(disp(v, c, 1) for c in al) == R(1, 6)
abl('시각 t=2', '필요((3): t=1에서의 위치이면 1/6)')
abl('원점을 출발', '필요((3): 출발 위치가 0이라 t=2에서의 위치가 정적분 값과 같음. 빼면 위치가 정해지지 않음)')
# (1)의 a=2
assert turns(v, R(2, 5)) == [R(2, 5)] and turns(v, 1) == [1, 2, 5]
abl('(1)의 a=2', '필요((1): a=2/5이면 2/5, a=1이면 세 시각)')
# '최댓값'
assert min(vals) == -R(184, 15)
abl('최댓값(최솟값이 아님)', '필요((3): 최솟값이면 -184/15)')
print('ALL OK')
