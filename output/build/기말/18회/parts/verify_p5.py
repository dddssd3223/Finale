# -*- coding: utf-8 -*-
# 17번 후보 A17 (J40 1판: A(2k), B(k), v1=3t²-22t+24-k, v2=-4t+16,
#  P가 처음으로 방향을 바꾸는 순간 = 두 번째로 만나는 순간, 그 순간 P의 위치) 검증 · author='claude'
import sympy as sp, os
t, k, s = sp.symbols('t k s', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
v1 = 3*t**2 - 22*t + 24 - k; v2 = -4*t + 16
x1 = 2*k + sp.integrate(v1, (t, 0, t)); x2 = k + sp.integrate(v2, (t, 0, t))
D = sp.expand(x1 - x2)
assert sp.expand(D - (t - 1)*(t**2 - 8*t - k)) == 0
print('x1-x2 =', sp.factor(D))

def turns(kv):      # P가 방향을 바꾸는 시각(양수, 부호가 바뀌는 근)을 작은 것부터
    rs = sorted(r for r, m in sp.roots(v1.subs(k, kv), t).items() if r.is_real and r > 0 and m % 2 == 1)
    return rs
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
assert cand == [(5, 1), (-15, 3), (-16, 4)]
pos = {}
for kv, sv in cand:
    pos[sv] = x2.subs({k: kv, t: sv}); assert sp.simplify(x1.subs({k: kv, t: sv}) - pos[sv]) == 0
    print(f'k={kv}, s={sv}: 방향 전환 {turns(kv)}, 만남 {meets(kv)}, 위치 {pos[sv]}, '
          f'처음으로 {turns(kv)[0] == sv}, 두 번째로 {len(meets(kv)) > 1 and meets(kv)[1] == sv}')
good = [(kv, sv) for kv, sv in cand if check(kv, sv)]
assert good == [(-15, 3)]
ANS = pos[3]; assert ANS == 15
assert meets(-15) == [1, 3, 5] and turns(-15) == [3, R(13, 3)]
ch = [sp.Integer(c) for c in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 1
assert len(set(ch)) == 5 and len({ch[i+1] - ch[i] for i in range(4)}) == 1 and ch[1] > ch[0]
assert all(w in IT['choices'] for w in IT['wrongs'])
assert pos[1] == 19 and pos[4] == 16 and all(p in ch for p in pos.values())
# 탈락 이유가 서로 다름
assert check(5, 1, need_second=False) and not check(5, 1, need_first=False)      # s=1: '두 번째로'에서만 탈락
assert check(-16, 4, need_first=False) and not check(-16, 4, need_second=False)  # s=4: '처음으로'에서만 탈락
# v1이 부호를 바꾸지 않는 근(완전제곱)인 k는 후보가 아님
kd = sp.solve(sp.discriminant(v1, t), k)[0]; assert kd not in [c[0] for c in cand]
# 답 갈래에서 판정이 판별식·횟수에 기대지 않음: 세 만남이 모두 서로 다른 근
assert sp.factor(D.subs(k, -15)) == (t - 5)*(t - 3)*(t - 1)

# 원문 J40: D=(t-1)(t²-4t+k), 한 번만 만나는 자연수 k의 최솟값 5
Do = (t - 1)*(t**2 - 4*t + k)
def nmeet(kv): return len({r for r in sp.roots(Do.subs(k, kv), t) if r.is_real and r > 0})
assert [nmeet(j) for j in range(1, 8)] == [3, 3, 2, 2, 1, 1, 1]; print('원문 답 5 확인')

# 조건 빼 보기
a1 = sorted(pos[sv] for kv, sv in cand if check(kv, sv, need_first=False)); assert a1 == [15, 16]
print("ABLATION 17 '처음으로': 필요(s=4, 위치 16도 남음)")
a2 = sorted(pos[sv] for kv, sv in cand if check(kv, sv, need_second=False)); assert a2 == [15, 19]
print("ABLATION 17 '두 번째로': 필요(s=1, 위치 19도 남음)")
# '방향을 바꾸는 순간'을 빼면: 두 번째로 만나는 순간의 위치는 k에 따라 달라짐
p0 = [x2.subs({k: kv, t: meets(kv)[1]}) for kv in (-15, -12, -7)]; assert len(set(p0)) == 3
print("ABLATION 17 '방향을 바꾸는 순간': 필요(k가 정해지지 않음)")
# 출발점의 k를 빼면(A(0), B(0)) 인수 t-1이 사라짐
D0 = sp.expand(sp.integrate(v1 - v2, (t, 0, t))); assert sp.rem(D0, t - 1, t) != 0
print('ABLATION 17 출발점 A(2k), B(k): 필요(인수 t-1이 사라져 후보가 달라짐)')
print('ALL OK')
