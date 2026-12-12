# -*- coding: utf-8 -*-
# 17번 후보 A17 (J40 2판: P 좌표 3k, Q 좌표 2k, v1=3t²-8t+12-k, v2=-10t+14,
#  P가 처음으로 방향을 바꿀 때 = 두 번째로 만날 때, 그때 P의 위치) 검증 · author='claude'
import sympy as sp, os
t, k, s = sp.symbols('t k s', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
v1 = 3*t**2 - 8*t + 12 - k; v2 = -10*t + 14
x1 = 3*k + sp.integrate(v1, (t, 0, t)); x2 = 2*k + sp.integrate(v2, (t, 0, t))
D = sp.expand(x1 - x2)
assert sp.expand(D - (t - 1)*(t**2 + 2*t - k)) == 0
print('x1-x2 =', sp.factor(D))

def turns(kv):      # P가 방향을 바꾸는 시각(양수, 부호가 바뀌는 근)을 작은 것부터
    return sorted(r for r, m in sp.roots(v1.subs(k, kv), t).items() if r.is_real and r > 0 and m % 2 == 1)
def meets(kv):      # 출발한 후 만나는 시각(양수, 서로 다른 것)을 작은 것부터
    return sorted({r for r in sp.roots(D.subs(k, kv), t) if r.is_real and r > 0}, key=lambda z: float(z))
def check(kv, sv, need_first=True, need_second=True):
    tr, ms = turns(kv), meets(kv)
    if sv not in tr or sv not in ms: return False
    if need_first and tr[0] != sv: return False
    if need_second and (len(ms) < 2 or ms[1] != sv): return False
    return True

# 후보 전수: v1(s)=0 이고 x1(s)=x2(s), s>0
cand = [(d[k], d[s]) for d in sp.solve([v1.subs(t, s), D.subs(t, s)], [k, s], dict=True) if d[s] > 0]
cand = sorted(cand, key=lambda z: z[1]); print('후보 (k, s):', cand)
assert cand == [(7, 1), (8, 2), (15, 3)]
pos = {}
for kv, sv in cand:
    pos[sv] = x2.subs({k: kv, t: sv}); assert sp.simplify(x1.subs({k: kv, t: sv}) - pos[sv]) == 0
    print(f'k={kv}, s={sv}: 방향 전환 {turns(kv)}, 만남 {meets(kv)}, 위치 {pos[sv]}, '
          f'처음으로 {turns(kv)[0] == sv}, 두 번째로 {len(meets(kv)) > 1 and meets(kv)[1] == sv}')
good = [(kv, sv) for kv, sv in cand if check(kv, sv)]
assert good == [(15, 3)]
ANS = pos[3]; assert ANS == 27
assert meets(15) == [1, 3] and turns(15) == [3]
assert turns(8) == [R(2, 3), 2] and meets(8) == [1, 2]
assert turns(7) == [1, R(5, 3)] and meets(7) == [1, -1 + 2*sp.sqrt(2)]
ch = [sp.Integer(c) for c in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 1
assert len(set(ch)) == 5 and {ch[i+1] - ch[i] for i in range(4)} == {-1}      # 내림차순 공차 1
assert all(w in IT['choices'] for w in IT['wrongs'])
assert pos[1] == 23 and pos[2] == 24 and all(p in ch for p in pos.values())
# 탈락 이유가 서로 다름
assert check(7, 1, need_second=False) and not check(7, 1, need_first=False)     # s=1: '두 번째로'에서만 탈락
assert check(8, 2, need_first=False) and not check(8, 2, need_second=False)     # s=2: '처음으로'에서만 탈락
# 1판 지름길 차단: 이차식에서 나온 후보 둘(2, 3) 가운데 정답은 큰 쪽
assert good[0][1] == max(sv for _, sv in cand)
# 세 갈래 어디에도 중근이 없음(판별식·중근 판정과 무관), v1이 완전제곱이 되는 k는 후보가 아님
for kv, _ in cand:
    assert all(m == 1 for m in sp.roots(D.subs(k, kv), t).values()) and all(m == 1 for m in sp.roots(v1.subs(k, kv), t).values())
# 정답·탈락 값이 본문의 수, k와 겹치지 않음
assert not ({27, 23, 24} & {3, 2, 8, 12, 10, 14, 15, 7, 5})

# 원문 J40: D=(t-1)(t²-4t+k), 한 번만 만나는 자연수 k의 최솟값 5
Do = (t - 1)*(t**2 - 4*t + k)
def nmeet(kv): return len({r for r in sp.roots(Do.subs(k, kv), t) if r.is_real and r > 0})
assert [nmeet(j) for j in range(1, 8)] == [3, 3, 2, 2, 1, 1, 1]; print('원문 답 5 확인')

# 조건 빼 보기
a1 = sorted(pos[sv] for kv, sv in cand if check(kv, sv, need_first=False)); assert a1 == [24, 27]
print("ABLATION 17 '처음으로': 필요(s=2, 위치 24도 남음)")
a2 = sorted(pos[sv] for kv, sv in cand if check(kv, sv, need_second=False)); assert a2 == [23, 27]
print("ABLATION 17 '두 번째로': 필요(s=1, 위치 23도 남음)")
p0 = [x2.subs({k: kv, t: meets(kv)[1]}) for kv in (15, 8, 35)]; assert len(set(p0)) == 3
print("ABLATION 17 '방향을 바꿀 때': 필요(k가 정해지지 않음)")
D0 = sp.expand(sp.integrate(v1 - v2, (t, 0, t))); assert sp.rem(D0, t - 1, t) != 0
print('ABLATION 17 출발점 좌표 3k, 2k: 필요(인수 t-1이 사라져 후보가 달라짐)')
print('ALL OK')
