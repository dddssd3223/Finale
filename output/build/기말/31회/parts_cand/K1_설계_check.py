# 31회 17번 K1 설계 확인(스크래치). 원문 J47.
import sympy as sp
x=sp.symbols('x',real=True)
R=sp.Rational
# --- 1) 조건을 모두 만족시키는 함수가 실제로 있는가 (x>=0 쪽, 홀함수로 넓힘)
# [0,3]: f=-x+h, h=-(x/3)^12*(1+b(3-x)+c(3-x)^2), [3,inf): f=-4
n=(9+sp.sqrt(193))/2                      # h=-(x/3)^n(1+(1+n/3)(3-x)): h(3)=-1, h'(3)=1, ∫_0^3 h=-1/2
h=-(x/3)**n*(1+(1+n/3)*(3-x)); f1=-x+h
assert sp.simplify(sp.diff(h,x).subs(x,3)-1)==0 and sp.simplify(sp.integrate(h,(x,0,3))+R(1,2))==0
assert f1.subs(x,3)==-4 and sp.simplify(sp.diff(f1,x).subs(x,3))==0
import numpy as np
F1=sp.lambdify(x,f1); H1=sp.lambdify(x,h); D1=sp.lambdify(x,sp.diff(f1,x)); xs=np.linspace(1e-6,3,200001)
assert (D1(xs)<=1e-9).all(), "f'<=0 깨짐"
assert (H1(xs)<0).all(), '(0,3)에서 직선 아래가 아님'
# [3,5]에서 f=-4 (그 뒤도 -4로 두면 x>4에서 f>-x)
I03=sp.simplify(sp.integrate(f1,(x,0,3))); assert I03==-5
I34=sp.integrate(-4,(x,3,4)); I45=sp.integrate(-4,(x,4,5))
assert I34==I45==-4                          # 등식 조건(홀함수로 양쪽을 지운 꼴)
lobe=-R(9,2)-I03+sp.integrate(-x+4,(x,3,4)); assert lobe==1   # 한쪽 1, 전체 2
ans=-(I03+I34+I45); print('정답', ans); assert ans==13
# --- 2) 유일성: 조건에서 꼴이 강제됨(기호 증명은 설계안 본문). 수치로 다시:
#   ∫_3^4 f >= f(4) >= ∫_4^5 f (감소) 이고 등식이므로 [3,5]에서 f=f(4)=-4
#   -> (3,4)에서 f+x<0 -> (나)로 (0,4) 전체에서 아래 -> ∫_0^4 f=-(8+1), ∫_4^5 f=-4
T=R(16,2); S=2
cand={'정답(아래,반)':T+R(S,2)+4,'위쪽(원문 그림)':T-R(S,2)+4,'아래,반 안 나눔':T+S+4,'위,반 안 나눔':T-S+4,
 '넓이 조건 안 씀':T+4,'x=4에서 멈춤(아래)':T+R(S,2),'x=4에서 멈춤(위)':T-R(S,2),
 '4~5를 직선 따라(아래)':T+R(S,2)+R(9,2),'4~5를 직선 따라(위)':T-R(S,2)+R(9,2),'양쪽 더함':2*(T+R(S,2)+4),
 '원문 수 대입(3, 2)':R(9,2)+1,'넓이 2를 그대로 답':S,'삼각형만':T}
ch=[10,11,12,13,14]
for k,v in cand.items(): print(f'{k:22s} {str(v):6s} 선지:{ch.index(v)+1 if v in ch else "밖"}')
assert [k for k,v in cand.items() if v==13]==['정답(아래,반)']
assert sum(1 for k,v in cand.items() if v in ch and v!=13)>=4
assert 13 not in (3,4,-4,5,-3,2)
# --- 3) 조건 빼 보기
# 등식 조건을 빼면: 직선 위쪽 함수도 가능 f=-x+(3/32)x(4-x) (x>=0), 모든 x>0에서 f'<0, 교점 0,±4, 넓이 2
g=-x+R(3,32)*x*(4-x)
assert sp.integrate(g+x,(x,0,4))==1 and sp.diff(g,x).subs(x,0)<0   # g'는 x>0에서 감소하는 일차식이라 g'<0
assert sp.diff(g,x).subs(x,0)<0 and g.subs(x,4)==-4
print('ABLATION 등식: 필요(위쪽 함수 값', -sp.integrate(g,(x,0,5)), ', 등식은', sp.integrate(g,(x,4,5))==sp.integrate(g,(x,3,4)),')')
# f(4)=-4를 빼면 상수 높이가 정해지지 않음, 넓이 2를 빼면 ∫_0^4 f가 정해지지 않음, (나)를 빼면 (0,3)에서 부호가 바뀔 수 있음
print('ABLATION f(4): 필요(높이 미정) / 넓이 2: 필요 / (나): 필요(부호 일정) / 홀함수: 필요(등식 줄이기·넓이 반) / f\'<=0: 필요(끼우기)')
# --- 4) 가까운 문항의 핵심식이 그대로 나오지 않음
I_=sp.symbols('I',real=True); print('N제277 식 2|9/2-I|=5 의 해', sp.solve(sp.Eq(2*sp.Abs(R(9,2)-I_),5),I_), '(둘 다 답) / 이 문항 2|8-I|=2 의 해', sp.solve(sp.Eq(2*sp.Abs(8-I_),2),I_),'중 9만(상수 구간이 가름)')
print('ALL OK')
