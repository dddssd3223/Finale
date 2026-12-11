# -*- coding: utf-8 -*-
# 17번 후보 A17 (J48 변형) 3판 검증 · author='claude'
# 정답 · 유일성(기호 유도 + 근 격자 수치 전수) · sol 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 · 원문 J48 확인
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
x = sp.symbols('x', real=True)
m, d = sp.symbols('m d', positive=True)
al_, be_, ga_ = sp.symbols('alpha beta gamma', real=True)
R = sp.Rational
ok = True
S1V, S2V = R(1, 9), 9          # 본문의 넓이 값


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['key'] == 'J48' and IT['db_ref'] == 'J48 후보_순위 1' and IT['bunseok'] is False, "cand='A17', key J48, db_ref 'J48 후보_순위 1'")
check('core' not in IT and 'axis' not in IT and 'd_step' not in IT, '학교식: core · axis · d_step 없음')
check(any(o in IT['ops'] for o in ('OP11', 'OP12', 'OP28', 'OP38', 'OP51')), f"계수 조작(●) ops {IT['ops']}")
head = ''.join(l for l in SRC.splitlines(True)[:6] if l.startswith('#'))
check(not re.search(r'대칭|중점|\\int|d\^2|m\^2|\b14\b|20/3|sqrt|배치', head), '머리 주석에 풀이(대칭 · 식 · 답) 없음')
body = IT['body']
txt_body = body.split('<div')[0]
check(body.count('?') == 1 and '보기' not in body and '오직' not in body and r'\sum' not in body and '합' not in body
      and '개수' not in body and '|' not in txt_body and '최댓값' not in body and '최솟값' not in body and '차' not in txt_body.replace('삼차', '').replace('최고차', ''),
      '묻는 값 하나 · 보기 · 오직 · 합 · 개수 · 절댓값 · 최대최소 · 넓이의 차 없음')
check('<br>' not in body and '\n' not in body.strip(), '본문에 <br> · 들여쓴 줄 없음')
check('<img src="fig_17.svg"' in body and os.path.exists(os.path.join(HERE, 'fig_17.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_17.svg')),
      '그림 fig_17.svg (parts · 회차 폴더)')
check(r'최고차항의 계수가 \(1\)' in body and '그림과 같이' in body and r'\(x\)축 및 \(y\)축으로 둘러싸인' in body and '왼쪽 부분' in body and '오른쪽 부분' in body
      and r'S_1=\dfrac{1}{9}' in body and r'S_2=S_3=9' in body and r"f'(0)" in body, "본문: 계수 1, 그림 배치, S1=1/9, S2=S3=9, 묻는 값 f'(0)")
txt = re.sub(r'<[^>]*>|&[lg]t;|S_\d', ' ', body)
bnums = set(int(s + dg) for s, dg in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))
figsrc = open(os.path.join(HERE, '..', 'figs', 'fig17.py'), encoding='utf-8').read()
labs = re.findall(r"K\.(?:label|sub|rich)\(ax,[^,]+,[^,]+,\s*('[^']*'(?:,\s*'[^']*')?)", figsrc)
check(labs and all(not re.search(r'\d', l.split(',')[0]) for l in labs) and 'K.tex' not in figsrc, f'그림 글자는 {labs}뿐(수치 · 좌표 없음, K.tex 없음)')
fR = float(re.search(r'^D, RR, S = [\d.]+, ([\d.]+),', figsrc, re.M).group(1))

# ---------- 기호 유도
f3 = (x - al_)*(x - be_)*(x - ga_)
I_ag = sp.factor(sp.integrate(f3, (x, al_, ga_)))
cc = (al_ + ga_)/2
check(sp.simplify(sp.integrate((x - al_)*(x - ga_)*(x - cc), (x, al_, ga_))) == 0, 'sol 유도: (x−α)(x−γ)(x−c)의 α…γ 정적분 = 0 (c 중점)')
check(sp.simplify(sp.integrate((x - al_)*(x - ga_), (x, al_, ga_)) + (ga_ - al_)**3/6) == 0, 'sol 유도: ∫α^γ (x−α)(x−γ)dx = −(γ−α)³/6')
check(sp.simplify(I_ag + (ga_ - al_)**3*(cc - be_)/6) == 0, '∫α^γ f = −(γ−α)³(c−β)/6 → S2=S3 ⇔ β=c')
fs = (x - m)**3 - d**2*(x - m)
check(sp.expand(fs - (x - (m - d))*(x - m)*(x - (m + d))) == 0, 'f=(x−m)³−d²(x−m)')
S2s = sp.integrate(fs, (x, m - d, m)); S3s = -sp.integrate(fs, (x, m, m + d))
check(sp.simplify(S2s - d**4/4) == 0 and sp.simplify(S3s - d**4/4) == 0, 'S2 = S3 = d⁴/4')
S1s = -sp.integrate(fs, (x, 0, m - d))
check(sp.simplify(S1s - (m**2 - d**2)**2/4) == 0, 'S1 = −∫0^α f = (m²−d²)²/4 (α=m−d>0일 때)')
uu = sp.symbols('u')
check(sp.simplify(-sp.integrate(uu**3 - 6*uu, (uu, -m, -d)).subs(d, sp.sqrt(6)) - (m**2 - 6)**2/4) == 0, 'sol (3): −∫_{−m}^{−d}(x³−6x)dx = (m²−6)²/4')
check(sp.expand(fs - (x**3 - 3*m*x**2 + (3*m**2 - d**2)*x - m**3 + m*d**2)) == 0, '전개식, f\'(0)=3m²−d²')
D2 = [s**2 for s in sp.solve(sp.Eq(d**4/4, S2V), d)]
check(D2 == [6], f'S2=9 → d²={D2}')
M2 = sorted(sp.solve(sp.Eq((sp.Symbol('t') - 6)**2/4, S1V), sp.Symbol('t')))
check(M2 == [R(16, 3), R(20, 3)], f'S1 식 → m² = {M2} (둘 다 양수)')
good = [t for t in M2 if t > 6]
check(good == [R(20, 3)], 'α=m−d>0 ⇔ m²>6 → m²=20/3 하나')
mv = sp.sqrt(R(20, 3)); dv = sp.sqrt(6)
Ff = sp.expand(fs.subs({m: mv, d: dv}))
ANS = sp.diff(Ff, x).subs(x, 0)
check(ANS == 14 and not mv.is_rational, f"f'(0)={ANS}, 가운데 근 m=√(20/3) (무리수)")
check(sp.simplify(S1s.subs({m: mv, d: dv}) - S1V) == 0 and sp.simplify(S2s.subs(d, dv) - 9) == 0 and (mv - dv) > 0, 'S1=1/9, S2=S3=9, α=m−d>0')
check(sp.diff(sp.expand(-Ff.subs(x, -x)), x).subs(x, 0) == ANS, "거울상 −f(−x)도 f'(0) 같음")
true_r = float((mv - dv)/dv); habit_r = float(sp.sqrt(R(2, 3))/dv)
check(true_r + 0.05 < fR < habit_r - 0.05, f'그림 중립: (y축 조각 폭)/(반폭)={fR} — 실제 {true_r:.3f}와 습관 경로 {habit_r:.3f} 사이')

# ---------- 근 배치 · 수치 전수 (그림 배치: 0<α<β<γ)
# 탈락 해 m²=16/3: α<0이라 y축이 왼쪽 부분을 자름 → 그림 배치 아님, S1 식 불성립
mb = sp.sqrt(R(16, 3))
check(float(mb - dv) < 0, f'm²=16/3: α=m−d={float(mb - dv):.3f}<0 (y축이 S2의 부분을 자름)')
best = []
g = np.arange(0.02, 7.0001, 0.02)
for i, a1 in enumerate(g):
    rest = g[i + 1:]
    for b1 in rest:
        cs = rest[rest > b1]
        if len(cs) == 0:
            continue
        # S2, S3 (닫힌 꼴, 정확)
        P = np.poly1d(np.poly([a1, b1, 0.0]))   # 자리 맞춤용
        for c1 in cs:
            Q = np.poly1d(np.poly([a1, b1, c1])).integ()
            s2 = Q(b1) - Q(a1)
            if abs(s2 - 9) > 0.3:
                continue
            s3 = Q(b1) - Q(c1); s1 = Q(0) - Q(a1)
            if abs(s3 - 9) < 0.3 and abs(s1 - 1/9) < 0.03:
                best.append((round(a1, 2), round(b1, 2), round(c1, 2)))
tr = (float(mv - dv), float(mv), float(mv + dv))
check(best and all(abs(b[0] - tr[0]) < 0.05 and abs(b[1] - tr[1]) < 0.08 and abs(b[2] - tr[2]) < 0.08 for b in best),
      f'근 격자 전수(0<α<β<γ≤7, 0.02 간격): 근처 해 {best[:3]}… 모두 ({tr[0]:.3f}, {tr[1]:.3f}, {tr[2]:.3f}) 근처')

# ---------- sol 대조
S = IT['sol']
for tok, msg in [(r'x-\beta=(x-c)+(c-\beta)', '유도 한 줄'), (r'-\dfrac{(\gamma-\alpha)^3(c-\beta)}{6}', '∫α^γ f 식'), (r'\beta=c=\dfrac{\alpha+\gamma}{2}', '중점'),
                 (r'f(x)=(x-m)^3-d^2(x-m)', '대칭 꼴'), (r'\dfrac{d^4}{4}=9', 'S2'), (r'd^2=6', 'd²=6'),
                 (r'\dfrac{(m^2-6)^2}{4}', 'S1 식'), (r'm^2=\dfrac{20}{3}', 'm²=20/3'), (r'm^2=\dfrac{16}{3}', '탈락 해'), (r'\alpha=m-d&gt;0', '배치 확인'),
                 (r"f'(0)=3m^2-d^2=20-6=14", '답 14'), (r'x^3-3mx^2+(3m^2-d^2)x-m^3+md^2', '전개')]:
    check(tok in S, f'sol 대조: {msg}')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(dd == {4}, f'선지 {ch} 오름차순 공차 4')
check(ch[IT['ans'] - 1] == ANS and ch.count(ANS) == 1, f"정답 {'①②③④⑤'[IT['ans'] - 1]}")
check(IT['ans'] == 2, '정답 ② (분담표 목표)')
check(ANS not in bnums, f'정답이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로
vv = lambda m2: 3*m2 - 6
w1 = vv(R(16, 3))                                       # 배치 확인 놓침
ah = [t for t in sp.solve(sp.Eq(sp.Symbol('a', positive=True)**4/4, S1V), sp.Symbol('a', positive=True))]
w5 = sp.simplify(vv((dv + ah[0])**2))                    # S1을 대칭 조각 α⁴/4로 봄
check(w1 == 10 and ah == [sp.sqrt(6)/3] and w5 == 26, f'오답: 배치 확인 놓침 {w1}, S1=α⁴/4 (α={ah}) {w5}')
check(sp.simplify(S1s.subs({m: dv + ah[0], d: dv})) != S1V, f'⑤ 경로의 실제 S1 = {sp.simplify(S1s.subs({m: dv + ah[0], d: dv}))} ≠ 1/9')
check([ch.index(sp.Integer(w)) + 1 for w in (10, 26)] == [1, 5], '오답 10 · 26이 선지 ①⑤')
check(sorted(int(w) for w in IT['wrongs']) == [10, 26] and all(w in IT['choices'] for w in IT['wrongs']), f"wrongs {IT['wrongs']} = 실제 경로 값, 선지 안")
W = IT['wrong']
check(all(f"{'①②③④⑤'[IT['choices'].index(w)]} \\({w}\\)" in W for w in IT['wrongs']), 'wrong 근거에 선지 번호와 값')
off = {'첫 정수 m=3': vv(9), '1/4 빠뜨림 +': vv(6 + R(1, 3)), '1/4 빠뜨림 −': vv(6 - R(1, 3))}
check(all(v_ not in ch for v_ in off.values()), f'선지 밖 경로 {off}')


# ---------- 조건 빼 보기
def ablation(name, res, why):
    global ok
    if res == 'undef':
        msg = f'필요(정해지지 않음; {why})'
    elif res == ANS:
        msg = f'군더더기(답 그대로; {why})'
        ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {res}; {why})'
    print(f'ABLATION 17 {name}: {msg}')


fam = sorted({vv(t) for t in (7, 8, 9)})
check(len(fam) == 3, f"S1=1/9 삭제: m²>6이 자유, f'(0) {fam}")
ablation('S1=1/9 삭제', 'undef', f"m이 정해지지 않음 f'(0)={fam}")


def num_solve(eqs, vars_, x0):
    try:
        s_ = sp.nsolve(eqs, vars_, x0)
        return [float(t) for t in s_]
    except Exception:
        return None


sols = []
for gv in (6, R(13, 2), 7):
    r_ = num_solve([(-sp.integrate(f3, (x, 0, al_))).subs(ga_, gv) - S1V, (-sp.integrate(f3, (x, be_, ga_))).subs(ga_, gv) - 9], [al_, be_], [0.2, 3.5])
    if r_ and 0 < r_[0] < r_[1] < float(gv):
        sols.append((float(gv), round(r_[0], 3), round(r_[1], 3), round(float(sp.diff(f3.subs({al_: r_[0], be_: r_[1], ga_: gv}), x).subs(x, 0)), 3)))
check(len({s_[3] for s_ in sols}) >= 2, f"S2=9 삭제(S1=1/9, S3=9만): f'(0)가 여럿 {sols}")
ablation('S2=9 삭제', 'undef', f'대칭이 정해지지 않음 {sols[:2]}')
sols3 = []
for a0 in (R(1, 10), R(3, 20), R(1, 5)):
    r_ = num_solve([(-sp.integrate(f3, (x, 0, al_))).subs(al_, a0) - S1V, sp.integrate(f3, (x, al_, be_)).subs(al_, a0) - 9], [be_, ga_], [2.6, 5.0])
    if r_ and float(a0) < r_[0] < r_[1]:
        sols3.append((float(a0), round(r_[0], 3), round(r_[1], 3), round(float(sp.diff(f3.subs({al_: a0, be_: r_[0], ga_: r_[1]}), x).subs(x, 0)), 3)))
check(len({s_[3] for s_ in sols3}) >= 2, f"S3=9 삭제(S1=1/9, S2=9만): f'(0)가 여럿 {sols3}")
ablation('S3=9 삭제', 'undef', f'대칭이 정해지지 않음 {sols3[:2]}')
kk = sp.symbols('k', positive=True)
d2k = sp.sqrt(36/kk); m2k = d2k + sp.Rational(2, 3)/sp.sqrt(kk); fpk = sp.simplify(kk*(3*m2k - d2k))
check(sp.simplify(fpk.subs(kk, 1)) == 14 and sp.simplify(fpk.subs(kk, 4)) != 14, f"계수 k: f'(0)={fpk}")
ablation('최고차항의 계수 1 삭제', 'undef', f"계수 k면 f'(0)={fpk}")
ablation("'그림과 같이'(배치) 삭제", 'undef', 'm²=16/3(α<0, y축이 왼쪽 부분을 자름)도 후보로 남아 10과 14')

# ---------- 우회로 여섯
# ① 정수 짐작: 조건 일부(S2=S3=9)로 얻는 범위 m>√6의 첫 정수, 선지 역산 m의 유리수 여부
mi = int(sp.floor(dv)) + 1
vint = vv(mi**2)
check(vint != ANS and vint not in ch, f"우회 ① 정수 짐작(1): S2=S3=9만으로 m>√6, 첫 정수 m={mi} → f'(0)={vint} (정답 아님 · 선지 밖)")
revm2 = {int(c): R(int(c) + 6, 3) for c in ch}
ratm = [c for c, t in revm2.items() if sp.sqrt(t).is_rational]
check(ratm == [], f'우회 ① 정수 짐작(2): 선지 역산 m² {revm2} — m이 유리수인 선지 {ratm} 없음')
check(not mv.is_rational and not (mv - dv).is_rational, '가운데 근 m, 가장 작은 근 α 모두 무리수')
lo = 2*6
rem = [c for c in ch if c > lo]
check(len(rem) >= 2 and rem != [ANS], f"우회 ② 범위 논법: m>d에서 f'(0)>2d²=12, 남는 선지 {rem}")
two = [vv(t) for t in (7, 8)]
check(len(set(two)) == 2, f"우회 ③ 구간 끝 일치: x=0은 S1의 경계지만 S1 값 없이 f'(0)가 정해지지 않음 {two}")
check(10 in ch and 26 in ch, '우회 ④ 선지 소거: 탈락 해(배치 확인)의 값 10과 습관 경로 26이 선지에')
gen = x**3 + sp.Symbol('b')*x**2 + sp.Symbol('c')*x + sp.Symbol('e')
check(sp.diff(gen, x).subs(x, 0).free_symbols == {sp.Symbol('c')}, "⑤-(a) f'(0)=v는 미정계수 셋 중 c 하나만 정함")
conf = {c: ('m<d (y축이 왼쪽 부분을 자름)' if t < 6 else 'm>d (그림 배치)') for c, t in revm2.items()}
print('    ⑤ 역산표 {v: (m², 배치, S1)}:', {c: (str(t), conf[c], str(sp.nsimplify((t - 6)**2/4))) for c, t in revm2.items()})
check(len(set(conf.values())) == 2, '⑤-(b) 선지 역산 m²가 두 배치에 걸쳐 한 배치에 몰리지 않음')
check([c for c, t in revm2.items() if t > 6 and (t - 6)**2/4 == S1V] == [14], '⑤-(c) 그림 배치에서 S1=1/9인 선지는 14 하나 — 가리려면 S1 식(정공 (3))이 필요')
check(sp.simplify(S1s.subs({m: dv + ah[0], d: dv})) != S1V and R(16, 3) < 6, '우회 ⑥ 첫 갈래: 습관(S1=α⁴/4)과 작은 해 m²=16/3은 모두 오답')

# ---------- 원문 J48 확인
o = F.I['J48']
oans = o[1]['①②③④⑤'.index(o[2])]
a = sp.symbols('a', real=True)
fo = (x - 1)*(x - 5)*(x - a)
ao = 6 + 3*sp.sqrt(2)
S1o = -sp.integrate(fo, (x, 0, 1)); S2o = sp.integrate(fo, (x, 1, 5)); S3o = -sp.integrate(fo, (x, 5, a))
eq = sp.simplify((2*S1o + 2*S3o - 2*(S2o + a**2)).subs(a, ao))
fo6 = sp.simplify(fo.subs({a: ao, x: 6}))
check(eq == 0 and fo6 == -15*sp.sqrt(2) and o[2] == '②' and oans.replace(' ', '') == r'-15\sqrt2',
      f"원문 J48: a=6+3√2에서 2S1, S2+a², 2S3 등차, f(6)={fo6} (원문 정답 {o[2]} {oans})")

print('ALL OK' if ok else 'SOME FAIL')
