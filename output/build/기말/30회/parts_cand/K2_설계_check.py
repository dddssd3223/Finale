# -*- coding: utf-8 -*-
# 30회 17번 K2 설계안 확인(스크래치): 정답·유일성·짐작 값. 본문 파일 아님.
import sympy as sp
x,k,a=sp.symbols('x k a',real=True)
f=x**3+a*x
m=sp.diff(f,x).subs(x,k)            # 이음 조건: m=f'(k)
n=sp.expand(f.subs(x,k)-m*k)        # mk+n=f(k)
L=m*x+n
assert n==-2*k**3
# (가) 정적분: 이음점 자리 세 갈래
I_T=sp.integrate(f,(x,-3,3))                                   # k<=-3
I_mix=sp.factor(sp.integrate(L,(x,-3,k))+sp.integrate(f,(x,k,3)))  # -3<k<3
I_line=sp.expand(sp.integrate(L,(x,-3,3)))                     # k>=3
print('T:',I_T,'| mix:',I_mix,'| line:',I_line)
assert I_T==0 and sp.simplify(I_mix+sp.Rational(3,4)*(k-1)*(k+3)**3)==0 and I_line==-12*k**3
assert sp.factor(f-L)==(x-k)**2*(x+2*k) or sp.simplify(f-L-(x-k)**2*(x+2*k))==0
cands=[]
# 갈래 mix: k=1
for kk in sp.solve(I_mix,k):
    if -3<kk<3:
        # (나) g(-1)=7: -1<=k 이면 직선, 아니면 삼차
        expr=(L if -1<=kk else f).subs({x:-1,k:kk})
        for aa in sp.solve(sp.Eq(expr,7),a):
            cands.append(('mix',kk,aa))
# 갈래 line: k>=3
assert all(not (r>=3) for r in sp.solve(I_line,k))
# 갈래 T: k<=-3 → -1>k → f(-1)=7
aT=sp.solve(sp.Eq(f.subs(x,-1),7),a)[0]
print('후보:',cands,'| T 갈래 a =',aT)
# (다) 최솟값 존재 ⇔ m<=0 (왼쪽 직선이 내려가지 않음; 오른쪽은 +∞)
def has_min(aa,kk):
    return (3*kk**2+aa)<=0
ok=[c for c in cands if has_min(c[2],c[1])]
assert ok==[('mix',1,-12)]
kT=sp.symbols('kT',real=True)
assert sp.solve_univariate_inequality((3*kT**2+aT<=0),kT,relational=False).intersect(sp.Interval(-sp.oo,-3))==sp.EmptySet
ans=f.subs({x:3,a:-12}); print('정답 g(3) =',ans); assert ans==-9
# 수치 전수: (a,k) 격자에서 세 조건 직접 검사
import itertools
from fractions import Fraction as Fr
def g(xx,aa,kk):
    return (3*kk*kk+aa)*xx-2*kk**3 if xx<=kk else xx**3+aa*xx
def integ(aa,kk):
    F=lambda t:t**4/4+aa*t*t/2
    mm=3*kk*kk+aa; nn=-2*kk**3
    Lp=lambda t:mm*t*t/2+nn*t
    if kk<=-3: return F(Fr(3))-F(Fr(-3))
    if kk>=3: return Lp(Fr(3))-Lp(Fr(-3))
    return Lp(kk)-Lp(Fr(-3))+F(Fr(3))-F(kk)
sols=[]
for kn in range(-60,61):
    kk=Fr(kn,10)
    if integ(Fr(0),kk)!=0 and integ(Fr(-5),kk)!=0: continue   # a와 무관함도 확인
    # (나)에서 a
    if -1<=kk: aa=-(7+2*kk**3)-3*kk*kk    # -(3k^2+a)-2k^3=7
    else: aa=Fr(-8)
    assert integ(aa,kk)==0
    if 3*kk*kk+aa<=0: sols.append((kk,aa))
print('격자 해:',sols); assert sols==[(Fr(1),Fr(-12))]
# 짐작 표
def g3(aa): return 27+3*aa
T=g3(-8)                                  # g=f(기함수라 0) / 끝 일치 k=-3 / 사차식의 근 -3
sign=g3(sp.solve(sp.Eq(-(3+a)+2,7),a)[0]) # n 부호 실수(k=-1 거울상)
n0=g3(sp.solve(sp.Eq(-(3+a),7),a)[0])     # 직선이 원점을 지난다고 봄(n=0)
k0=g3(sp.solve(sp.Eq(-a,7),a)[0])         # 원점에서 이음(k=0)
k32=g3(sp.solve(sp.Eq((L.subs({k:sp.Rational(3,2),x:-1})),7),a)[0])  # 교점이 -3이라 봄(k=3/2)
kline=g3(sp.solve(sp.Eq(L.subs({k:0,x:-1}),7),a)[0])  # 전부 직선 식 6n=0 → k=0
km1=g3(sp.solve(sp.Eq(L.subs({k:-1,x:-1}),7),a)[0])
k2=g3(sp.solve(sp.Eq(L.subs({k:2,x:-1}),7),a)[0])
tab={'g=f(기함수)·첫 갈래·끝 일치(k=-3)':T,'n 부호 실수/거울상 k=-1':sign,'직선이 원점 지남(n=0)':n0,'원점에서 이음 k=0':k0,
     '교점을 -3으로(k=3/2)':k32,'전부 직선 식(6n=0)':kline,'k=-1 대입':km1,'정수 k=2 대입':k2,'g(3)=-g(-1) 대칭':-7,'f(1) 오독':1-12}
for kq,v in tab.items(): print(' 짐작',kq,'→',v); assert v!=ans
choices=[9,3,-3,-9,-15]; assert choices[3]==ans and len(set(choices))==5 and all(choices[i]-choices[i+1]==6 for i in range(4))
assert T in choices and n0 in choices and sign in choices
# 역대입: 선지 3(a=-8)도 (가)(나)를 만족 → (다)가 있어야 갈림
assert integ(Fr(-8),Fr(-4))==0
# 조건 빼 보기
print('ABLATION (가): 필요((나)(다)만으로는 k가 정해지지 않음: 예 k=0,a=-7 / k=1/2,a=-8)')
print('ABLATION (나): 필요(k=1, a<=-3인 모든 a)')
print('ABLATION (다): 필요(T 갈래 a=-8, g(3)=3도 남음)')
# 가까운 원문·N제 핵심 방정식이 나오지 않음
p=sp.symbols('p')
assert sp.simplify(I_mix-(p**2-6))!=0            # I73: 판별식 p^2<=6
b=sp.symbols('b')
assert sp.degree(sp.Poly(sp.expand(I_mix),k))==4  # I40: b의 삼차식, 여기는 a가 지워진 k의 사차식 (k-1)(k+3)^3
print('ALL OK')
