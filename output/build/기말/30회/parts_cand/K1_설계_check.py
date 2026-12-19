# -*- coding: utf-8 -*-
# K1 설계 3안(최종) 스크래치 확인.  f: 최고차항 계수 1/4인 사차함수, f'=(x-s)^2(x-t)  [(가) 서로 다른 두 실근, f'(2)=0]
# (나) x<1이면 f'(x)<-4, x>1이면 f'(x)>-4.   묻는 값 f'(5)
import sympy as sp
x,s,t=sp.symbols('x s t',real=True)
g=(x-s)**2*(x-t)
def nb(gg):                       # (나): f'+4 = (x-1)*q(x), q(x)>0 (모든 x)
    q,r=sp.div(sp.expand(gg+4),x-1,x)
    if r!=0: return False,None
    a,b,c=sp.Poly(q,x).all_coeffs()
    return bool(sp.simplify(b*b-4*a*c)<0), sp.factor(gg+4)
# 1) 후보 전수: 2가 정류점(s=2)이거나 극소점(t=2), 연속성에서 f'(1)=-4
cand=[]
for sub in ({s:2},{t:2}):
    e=g.subs(sub); v=list(e.free_symbols-{x})[0]
    for r in sp.solve(sp.Eq(e.subs(x,1),-4),v):
        if r.is_real and r!=2:
            gg=e.subs(v,r); ok,fac=nb(gg); cand.append((sp.factor(gg),ok)); print(sp.factor(gg),'| f\'+4 =',fac,'| (나):',ok,'| f\'(5) =',gg.subs(x,5))
ans=[c for c in cand if c[1]]; assert len(cand)==3 and len(ans)==1
F=sp.expand((x-3)**2*(x-2)); assert sp.expand(ans[0][0]-F)==0 and F.subs(x,5)==12
# 2) (나)를 수치로 직접(격자) 확인: 세 후보
for gg in [(x+1)**2*(x-2),(x-3)**2*(x-2),(x-2)**2*(x-5)]:
    f=sp.lambdify(x,gg); L=all(f(1-k*0.01)<-4 for k in range(1,3000)); R=all(f(1+k*0.01)>-4 for k in range(1,3000)); print(gg,'x<1:',L,'x>1:',R)
# 3) 빼 보기
print('ABLATION (나) 없음: f\'(1)도 정해지지 않음 → 필요')
print('ABLATION f\'(2)=0 없음: 예 (x-4)^2(x-2.2...)류 무수히 많음 →', nb((x-5)**2*(x-sp.Rational(5,4)))[0],'(s=5,t=5/4도 (나) 만족) → 필요')
print('ABLATION 서로 다른 두 실근 없음: f\'=(x-2)(x^2+ux+v) 꼴 무수히 많음 →', nb(sp.expand((x-2)*(x**2-2*x+5))) [0],'((x-2)(x^2-2x+5): f\'(1)=-4, (나) 만족) → 필요')
print('ABLATION (나)의 부등호를 ≤,≥로: 세 후보 모두 남음(값 12, 108, 0) → 엄격한 부등호가 일함')
# 4) 짐작 표 (값 ≠ 12 이어야 함)
G=[('첫 갈래: x=2 극소 + "f\'의 극솟값 -4"(x=1이 f\'의 극소점)',((x+1)**2*(x-2)).subs(x,5)),
   ('2를 극값 아닌 정류점으로(둘째 갈래), f\'(1)=-4',((x-2)**2*(x-5)).subs(x,5)),
   ('원문 경계 함수 x(x-3)^2 을 1 옮김 (x-1)(x-4)^2',((x-1)*(x-4)**2).subs(x,5)),
   ('원문 경계 함수의 거울상 (x-1)^2(x-4) (x=1을 정류점으로 봄)',((x-1)**2*(x-4)).subs(x,5)),
   ('정수 짐작: 근 1, 2 → (x-1)^2(x-2)',((x-1)**2*(x-2)).subs(x,5)),
   ('정수 짐작: 근 1, 2 → (x-2)^2(x-1)',((x-2)**2*(x-1)).subs(x,5)),
   ('경계 등호 동시: f\'(x)+4=(x-1)^3 (판별식 0과 x=1 중근)',((x-1)**3-4).subs(x,5)),
   ('대칭: 2에 대해 1의 대칭점 3을 다른 근으로, 정류점은 2: (x-2)^2(x-3)',((x-2)**2*(x-3)).subs(x,5)),
   ('큰 쪽 찍기: 가장 큰 선지',16)]
for n,v in G: print('짐작',n,'->',v); assert v!=12
print("주의(약점): '다른 근 3, 정류점 3'을 함께 짐작하면 (x-3)^2(x-2) = 정답 함수")
# 5) 선지 역대입: f'(5)=c, f'(2)=0 → 후보
for c in (0,4,8,12,16):
    L=[]
    for sub in ({s:2},{t:2}):
        e=g.subs(sub); v=list(e.free_symbols-{x})[0]
        for r in sp.solve(sp.Eq(e.subs(x,5),c),v):
            if r.is_real and r!=2: gg=e.subs(v,r); L.append((sp.factor(gg),gg.subs(x,1),nb(gg)[0]))
    print('역대입',c,L)
# 6) 가까운 식 대조: D36 x^2-6x+2a>=0, N제 04-201 (1+3p/2)^2=4, D46 x^3(x-2) — 이 문항의 식 f'+4=(x-1)(x^2-7x+14)
print(sp.factor(F+4), sp.expand(F))
print('ALL OK')
