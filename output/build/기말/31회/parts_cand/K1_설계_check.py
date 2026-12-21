# 31회 17번 K1 설계 확인(스크래치, 2판: 관문 G17_K1 최소 수정안 반영). 원문 J47.
import sympy as sp, numpy as np
x=sp.symbols('x',real=True); R=sp.Rational
# --- 1) 존재: 0<=x<=4에서 f=-x+h, h=-4(x/4)^n(1-x/4), n=(-3+sqrt65)/2, x>=4에서 f=-4 (홀함수로 넓힘)
n=(-3+sp.sqrt(65))/2
h=-4*(x/4)**n*(1-x/4); f1=-x+h
assert f1.subs(x,4)==-4 and sp.simplify(sp.diff(f1,x).subs(x,4))==0      # x=4에서 미분가능(f'(4)=0)
assert sp.simplify(sp.integrate(h,(x,0,4))+1)==0                        # 한쪽 넓이 1, 전체 2
H1=sp.lambdify(x,h); D1=sp.lambdify(x,sp.diff(f1,x)); xs=np.linspace(1e-6,4-1e-6,400001)
assert (D1(xs)<=1e-9).all(), "f'<=0 깨짐"
assert (H1(xs)<0).all(), '(0,4)에서 직선 아래가 아님'
I04=sp.simplify(sp.integrate(f1,(x,0,4))); assert I04==-9
I45=sp.integrate(-4,(x,4,5)); I56=sp.integrate(-4,(x,5,6)); assert I45==I56   # 등식(홀함수로 줄인 꼴)
ans=-(I04+I45); print('정답', ans); assert ans==13
# --- 2) 짐작 표
T=8; S=2
cand={'정답(아래,반)':T+R(S,2)+4,'위쪽(원문 그림·꺾인 이음)':T-R(S,2)+4,'아래,반 안 나눔':T+S+4,'위,반 안 나눔':T-S+4,
 '넓이 조건 안 씀·가운데':T+4,'x=4에서 멈춤(아래)':T+R(S,2),'x=4에서 멈춤(위)':T-R(S,2),
 'x=6까지(아래)':T+R(S,2)+8,'x=6까지(위)':T-R(S,2)+8,
 '4~5를 직선 따라(아래)':T+R(S,2)+R(9,2),'4~5를 직선 따라(위)':T-R(S,2)+R(9,2),'양쪽 더함':2*(T+R(S,2)+4),
 '원문 수 대입(3, 2)':R(9,2)+1,'넓이 2를 그대로':S,'삼각형만':T}
ch=[10,11,12,13,14]
for k,v in cand.items(): print(f'{k:24s} {str(v):6s} 선지:{ch.index(v)+1 if v in ch else "밖"}')
assert [k for k,v in cand.items() if v==13]==['정답(아래,반)']
assert sum(1 for k,v in cand.items() if v in ch and v!=13)>=4
assert 13 not in (3,4,-4,5,-5,6,2)
# 묻는 자리를 x=6으로 하면(정답 17) '위쪽 + 4~6을 직선 따라' 7+10=17이 정답과 겹친다 -> x=5로 둠
assert (T-R(S,2))+sp.integrate(x,(x,4,6))==17
# --- 3) 조건 빼 보기
# 미분가능을 빼면(연속만): g=-x+(3/32)x(4-x) (0<=x<=4), -4 (x>=4). 감소, 교점 0,±4, 넓이 2, 등식 성립, x=4에서 꺾임
g=-x+R(3,32)*x*(4-x)
assert sp.integrate(g+x,(x,0,4))==1 and g.subs(x,4)==-4
assert sp.diff(g,x).subs(x,0)<0 and sp.diff(g,x).subs(x,4)<0            # g'는 일차식 -> [0,4]에서 음수
assert sp.diff(g,x).subs(x,4)!=0                                        # 왼쪽 미분계수 -11/8 != 0 (오른쪽 0)
vg=-(sp.integrate(g,(x,0,4))+I45); print('ABLATION 미분가능: 필요(꺾인 함수 값', vg, ')'); assert vg==11
# 등식을 빼면: x>=4에서도 g를 그대로 이은 함수(미분가능, 직선 위쪽→x>4 아래쪽, 교점 셋)
vg2=-sp.integrate(g,(x,0,5)); print('ABLATION 등식: 필요(값', vg2, ', 등식', sp.integrate(g,(x,4,5))==sp.integrate(g,(x,5,6)),')'); assert vg2!=13
print("ABLATION f(4): 필요(높이 미정) / 넓이 2: 필요 / (나): 필요(부호 일정) / 홀함수: 필요 / f'<=0: 필요(끼우기)")
# --- 4) 가까운 문항의 핵심식
I_=sp.symbols('I',real=True)
print('N제277 2|9/2-I|=5:', sp.solve(sp.Eq(2*sp.Abs(R(9,2)-I_),5),I_), '(둘 다 답) / 이 문항 2|8-I|=2:', sp.solve(sp.Eq(2*sp.Abs(8-I_),2),I_), '중 9만')
print('ALL OK')
