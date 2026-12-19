# 31회 17번 K2 설계 확인 (원문 I61 변형). 실행: python3 K2_설계_check.py
import sympy as sp
x,t,a,r=sp.symbols('x t a r',real=True)
ok=True
def chk(name,cond):
    global ok
    print(('OK  ' if cond else 'FAIL'),name); ok&=bool(cond)
f=lambda v:(v-3)*(v-5)*(16*v-a)
F=sp.integrate(f(t),(t,0,x))
g=x**2*sp.integrate(f(t),(t,0,x))-sp.integrate(t**2*f(t),(t,0,x))
chk("g'(x)=2x*F(x)",sp.expand(sp.diff(g,x)-2*x*F)==0)
F3=sp.expand(F.subs(x,3)); F5=sp.expand(F.subs(x,5))
chk("F(3)=252-18a",sp.expand(F3-(252-18*a))==0)
chk("F(5)=(500-50a)/3",sp.expand(F5-(500-50*a)/3)==0)
# 근 r=a/16 자리에서의 값: F(r)=-(4/3)r^2(r^2-16r+90) <0
Fr=sp.factor(F.subs(x,r).subs(a,16*r))
chk("F(r)=-(4/3)r^2(r^2-16r+90)",sp.expand(Fr+sp.Rational(4,3)*r**2*(r**2-16*r+90))==0)
chk("r^2-16r+90>0 (판별식<0)",sp.discriminant(r**2-16*r+90,r)<0)
# 전수: g'의 홀수 중복도 실근 수 (최고차 양수 5차: 1개→극소만, 3개 이상→극대 있음)
def has_max(av):
    P=sp.Poly(sp.expand((2*x*F).subs(a,av)),x)
    n=0
    for fac,m in P.sqf_list()[1]:
        if m%2==1: n+=fac.count_roots()
    return n>=3
bad=[]
vals=[sp.Rational(k,8) for k in range(1,8*130+1)]+[sp.Rational(k) for k in range(131,400)]
for av in vals:
    if has_max(av)!=(10<av<14): bad.append(av)
chk("양수 a 전수(1/8 간격 0<a<=130, 정수 ~399): 극댓값 있음 <=> 10<a<14",not bad)
chk("a=10, a=14 (접함) 극댓값 없음",not has_max(10) and not has_max(14))
chk("a=48, a=80 (중근) 극댓값 없음",not has_max(48) and not has_max(80))
ints=[n for n in range(1,400) if has_max(n)]
chk("극댓값을 갖는 정수 a = 11,12,13 → 최댓값 13 (정답 ④)",ints==[11,12,13])
# x<0: F>0 (근이 모두 양수), 0 근처 부호 불변
chk("x<0에서 f<0 (a>0)", all(f(sp.Rational(-k,3)).subs(a,av)<0 for k in range(1,30) for av in [1,13,50,100]))
# 짐작·습관 → 값 (모두 13이 아님)
G={}
G['원문 습관: 골 값 F(5)=0 경계']=sp.solve(F5,a)[0]                    # 10
G['습관으로 a>10만 얻고 가장 작은 정수']=11
G['봉우리 경계 등호 포함 F(3)>=0']=sp.solve(F3,a)[0]                   # 14
G['두 경계의 가운데(대칭)']=(sp.solve(F5,a)[0]+sp.solve(F3,a)[0])/2     # 12
G['원점을 극대로 셈 → 늘 극대 → 가장 큰 선지']=14
G['a를 근으로 읽음(원문 함수 대입): 5/8<a<7/8, 정수 없음']=None
G['첫 갈래: a/16이 가장 큰 근(a>80)만 봄 → 극대 없음, 경계']=80
G['근이 겹치는 자리 a=48 경계 짐작 → 47']=47
G['넓이 비교 int_3^5 f=0']=sp.solve(sp.integrate(f(t),(t,3,5)),a)[0]  # 64
G['F(3)=F(5)']=sp.solve(F3-F5,a)[0]                                    # 64
G['원문 식 F(a)>=0 그대로(근 a): a^2-16a+90<=0 해 없음']=None
for k,v in G.items(): print('   ',k,'->',v)
chk("짐작 값 11개 모두 13 아님",all(v!=13 for v in G.values()))
chk("선지 안 실제 경로 오답 >=2 (10,11,14)",{10,11,14}<=set(v for v in G.values() if v is not None))
print('ALL OK' if ok else 'SOME FAIL')
