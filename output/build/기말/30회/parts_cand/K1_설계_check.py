# K1 설계 2안 확인 (스크래치). f의 최고차항 계수 1/4, f'=(x-s)^2(x-t) [(가)]
# (나) x>=1에서 f'(x)>=f'(1), f'(1)=-4   (다) [1,3]에서 감소   묻는 값: f가 극소인 x (=t)
import sympy as sp, itertools
x,s,t=sp.symbols('x s t',real=True)
g=(x-s)**2*(x-t)
def conds(s0,t0):
    gg=sp.lambdify(x,g.subs({s:s0,t:t0}))
    v1=gg(1.0)
    xs=[1+k*0.01 for k in range(0,1500)]
    na=all(gg(u)>=v1-1e-9 for u in xs)            # (나) 부등식(먼 쪽은 증가라 15까지면 충분)
    da=all(gg(1+k*0.01)<=1e-9 for k in range(0,201))  # (다)
    return na,da
# 1) f'(1)=-4 곡선 위 전수: s를 매개로 t=1+4/(1-s)^2
sols=[]
for k in range(-4000,4001):
    s0=k/200
    if abs(s0-1)<1e-9: continue
    t0=1+4/(1-s0)**2
    if abs(s0-t0)<1e-9: continue
    na,da=conds(s0,t0)
    if na and da: sols.append((s0,t0))
print('(가)(나)(다) 격자 해:',sols); assert sols==[(2.0,5.0)]
# 2) 정확한 풀이 경로: t-s=3, 1=s-1
S=sp.solve([sp.Eq(g.subs(x,1),-4),sp.Eq(t-s,3)],[s,t]); print('t-s=3 & f\'(1)=-4:',S)
# 3) 조건별 후보 / 빼 보기
na_only=[(k/200,1+4/(1-k/200)**2) for k in range(-4000,4001) if abs(k/200-1)>1e-9 and conds(k/200,1+4/(1-k/200)**2)[0]]
ts=sorted(set(round(b,2) for a,b in na_only)); print('(다) 빼면 t 범위:',ts[0],'~',ts[-1],'개수',len(ts))
da_only=[(k/200,1+4/(1-k/200)**2) for k in range(-4000,4001) if abs(k/200-1)>1e-9 and conds(k/200,1+4/(1-k/200)**2)[1]]
ts=sorted(set(round(b,2) for a,b in da_only)); print('(나) 부등식 빼면 t 범위:',ts[0],'~',ts[-1],'개수',len(ts))
# (가) 빼면: f'=(x-1)^2(x-1+c)-4, c=-2 도 (나)(다) 만족
h=lambda u,c:(u-1)**2*(u-1+c)-4
print('(가) 빼면 c=-2:', all(h(1+k*0.01,-2)>=-4-1e-9 for k in range(1500)) , all(h(1+k*0.01,-2)<=0 for k in range(201)))
# 4) 짐작 표
G={'첫 갈래: x=1이 f\'의 극소점(f\'=(x+1)^2(x-2))':2,'f\'이 극소인 x를 답함(x=4)':4,'구간 끝 등호 t=3':3,'정류점이 구간 끝 s=3, t=s+3':6,
   '원문 경계 함수 x(x-3)^2 을 1만큼 옮김 (x-1)(x-4)^2 → 극소 x=1':1,'대칭: [1,3]의 가운데 2':2,'큰 쪽 찍기':6,'(나)를 f\'의 극솟값 -4로만 읽고 방향 반대(s>t) → 무리수':None}
for k,v in G.items():
    print('짐작',k,'->',v, '정답과 다름' if v!=5 else '!!정답'); assert v!=5
# 선지 역대입: t=T 에서 (가)(나)(다) 가능한 s
for T in range(2,7):
    ok=[]
    for s0 in sp.solve(sp.Eq(g.subs({t:T,x:1}),-4),s):
        s0=float(s0); na,da=conds(s0,T); ok.append((round(s0,3),na,da))
    print('역대입 t=',T,ok)
# 첫 갈래 후보가 (가)(나)는 만족하고 (다)만 어김
print('첫 갈래 (s,t)=(-1,2):',conds(-1,2))
# 가까운 식 대조: D36 a>=9/2 (x^2-6x+2a>=0), D47 꼭짓점, 29회14 — 이 문항 f'=(x-2)^2(x-5)=x^3-9x^2+24x-20
print(sp.expand(g.subs({s:2,t:5})))
print('OK')
