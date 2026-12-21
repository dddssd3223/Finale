# -*- coding: utf-8 -*-
"""학교 출제 예측 순위 + 회차 분담 초안 (front.md 0-8, 1절 출처 배치)
점수 = 라이브 빈도(전국 학교 기출 횟수) + 최근(2024–25) 가중 + 번호 자리 적합(라이브 출제 번호 중앙값과의 거리)
       + 작년 2025 기말 연계 원문 가산(원문 재사용 습관, 다른 축으로) — 분석집 가산은 2026-11-07부터 끔(분석집 중지)
사용: python3 predict.py rank                              # 원문 예측 점수표
      python3 predict.py plan <회차번호> [사용한 키 쉼표목록]  # 분담 초안(JSON): 자리·원문·예비 원문·학교식/예상밖 배정·DB 추천
      (옛 형식 plan <회차번호> <학교형|복습형> [키]도 받는다. 유형은 무시 — 2026-11-07부터 회차 유형 없음, front.md 4절)
제약 (기말 자리 규칙, front.md 1절): 평가원 5 · EBS 8 · Level Up 5 · 자체 2(4번 기본형·서답형1), 단원 D5 M5 I5 J5 ↔ D4 M5 I6 J5 회차마다 번갈아,
      1–4번 J 허용(2026-11-07 사용자 확정, 같은 단원 2개까지), 원본 난도 자리별 범위(16번 6–8), 그림 원문은 9번 이후 1–3개(1–8번 제외).
      예상밖 자리: 5–16번 중 4–6개(시험 직전 12회부터 4개), 나머지는 학교식(DB 후보_순위 1–2)."""
import sys, os, json, math, collections, itertools, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '부교재_기말')); import items_final as F
L = json.load(open(os.path.join(HERE, 'livestats.json')))
STUDY = set(json.load(open(os.path.join(HERE, 'study_keys.json'))))
# 자리: (번호, 출처, 원본 난도 범위) — 2학기 중간 출처 배치(확정·유력·유동) 그대로
# 기말 자리 (2026-11-07): 2025 기말(작년 2학기 기말) 연계 자리 + 2026 2학기 중간을 겹침. 9·16 평가원, 11·13 Level Up, 서답1 자체, 서답2 연계 단계화는
# 세 시험 공통으로 고정. 6·10·14·15는 2025 기말에서 EBS(10 J20, 14 J23, 15 D16) → 10·14는 EBS, 15는 평가원 유지(중간 대표기출). 4번은 기본형 자체.
SLOTS = [(1, 'E|평', (1, 3)), (2, 'E|평', (1, 3)), (3, 'E|평', (2, 3)), (4, '자체', (1, 3)), (5, 'E', (3, 5)), (6, 'E', (3, 5)), (7, 'LU', (4, 5)), (8, 'E', (4, 5)),
         (9, '평', (4, 6)), (10, 'E', (4, 5)), (11, 'LU', (4, 6)), (12, '평', (4, 6)), (13, 'LU', (5, 6)), (14, 'E', (4, 6)), (15, '평', (5, 6)),
         (16, '평', (6, 8)), (17, 'LU', (5, 7)), (18, 'LU', (5, 9)), ('S1', '자체', (1, 4)), ('S2', '평', (5, 7))]
QUOTA = dict(D=5, M=5, I=5, J=5)       # 부교재 비율 D64 M68 I76 J72에 맞춤(J4면 J 원문 14개가 14회까지 남음, 2026-11-07 점검)
QUOTA_ALT = dict(D=4, M=5, I=6, J=5)   # 2025 기말 단원(D4 M5 I6 J5) — 짝수 회차에 씀
Y25 = {'M23', 'J60', 'J20', 'M26', 'I31', 'D40', 'J23', 'D16', 'I66', 'M32'}   # 작년 2025 기말 연계 원문(원문 재사용: 근거 중간)
DBP = os.path.join(HERE, 'db', 'variation_db.json')
DB = json.load(open(DBP)) if os.path.exists(DBP) else {}
def band(no):
    if not isinstance(no, int): return '서답형'
    return '1–4' if no <= 4 else '5–8' if no <= 8 else '9–12' if no <= 12 else '13–16' if no <= 16 else '17–18'
def unexpected_slots(rno):
    """예상밖 자리: 5–16번 중 5개(12회부터 4개). 회차 번호로 돌려 자리마다 고르게. 9–16번에 더 많이(2025 기말은 9–16이 가장 짙었다)."""
    import random
    pool = [6, 7, 9, 10, 11, 12, 13, 14, 15, 16]
    n = 5 if rno <= 24 else 4 if rno <= 36 else 2      # 실전 동형 4개, 적중 2개
    r = random.Random(rno); out = set(r.sample([x for x in pool if x >= 9], n - 1)) | {r.choice([6, 7])}
    return sorted(out)
def db_hint(k, no, mode):
    e = DB.get(k)
    if not e: return {}
    b = band(no)
    if mode == '학교식':
        top = [c for c in e.get('후보_순위', []) if b in str(c.get('번호대', '')) or b == '서답형'][:2] or e.get('후보_순위', [])[:2]
        fx = [x for x in e.get('최종검토_정정', []) if str(x.get('칸', '')).startswith('후보_순위') and not isinstance(x.get('고친_값'), list)]
        return {'추천': [f"{c.get('순위')}. {c.get('출처')}" for c in top], **({'순위_정정': [str(x['고친_값'])[:160] for x in fx]} if fx else {})}
    pts = [f"예상밖 {i+1}" for i, x in enumerate(e.get('예상밖_포인트', []))] + [f"v3_추가 {i+1}" for i, x in enumerate(e.get('v3_추가_예상', []))] + [f"결합 {i+1}" for i, x in enumerate(e.get('결합_후보', []))]
    return {'추천': pts[:4]}
HARD = (15, 16, 17, 18, 'S2')
# 커리큘럼 (2026-11-11 사용자: 60회 유지, 4회 응시 66점 → "중간 대비" 난도·개념 복습 반영해 다시 분배)
# (첫 회, 끝 회, 단계, 날짜, 난도 지수 범위) — 날짜는 시험일 12/24 기준
# 2026-12-01 사용자 승인: 시험일 12/21(월), 17–40회로 줄임. 17–24 실력(설계 킬러), 25–36 실전 동형(학교 실제 무게), 37–40 적중(12/17 적중 모델로 원문 확정)
PHASES = [(5, 14, '1 단원 집중', ('11-12', '11-22'), (22, 26)),
          (15, 16, '2 전범위', ('11-23', '11-30'), (24, 28)),
          (17, 24, '3 실력', ('12-02', '12-08'), (26, 30)),
          (25, 36, '4 실전 동형', ('12-09', '12-17'), (25, 27)),
          (37, 40, '5 적중', ('12-17', '12-20'), (24, 27))]
FINAL_IDX = {}
KILLER_TO = 24                                                            # 설계 킬러(17·18)는 24회까지. 25회부터 17·18은 학교 실제 무게(학교식)
FOCUS = {5: 'D', 6: 'D', 7: 'M', 8: 'M', 9: 'I', 10: 'I', 11: 'J', 12: 'J'}   # 부교재 재풀이 순서(04→05→06→07)를 따라감
WRONG_ROUNDS = (14, 36, 40)                                       # 단계 끝: 그 단계 오답 원문을 다른 변형으로 다시
EXCLUDE = {f'D{n}' for n in (33, 34, 37, 39, 41, 49, 50, 51, 52, 57, 58, 60, 63, 65, 67, 68)} | {'M65'}   # M65: 2026-11-26, D67: 2026-11-28 사용자 추가(범위 밖)   # 2026-11-23 사용자: 도함수의 활용(1) 시험 범위에서 빠짐 → 8회부터 출제 안 함
RESERVE_FROM = 37                                                         # 원문마다 학교식 1순위 후보는 4·5단계(실전 동형·파이널)용으로 남김
def phase(r):
    for p in PHASES:
        if p[0] <= r <= p[1]: return p
    return None
def idx_range(r):
    if r in FINAL_IDX: return FINAL_IDX[r]
    p = phase(r); return p[4] if p else None
def round_date(r):
    import datetime as _dt
    p = phase(r)
    if not p: return None
    a, b = (_dt.date(2026, int(x[:2]), int(x[3:])) for x in p[3]); n = p[1] - p[0]
    return (a + (b - a) * (r - p[0]) / max(n, 1)).isoformat()
def quota_for(rno):
    u = FOCUS.get(rno)
    if not u: return dict(QUOTA_ALT if rno % 2 == 0 else QUOTA)
    q = {x: 3 for x in 'DMIJ'}; q[u] = 11; q[[x for x in 'DMIJ' if x != u][rno % 3]] = 3; return q
def tier(k):
    """원문별 총 출제 상한: 예측 점수 상위 70개 6번, 다음 140개 4번, 하위 70개 2번 (적중률 차등, 합 1,120 ≈ 56회 × 20)"""
    global _TIER
    try: return _TIER[k]
    except NameError:
        rows = sorted(F.I, key=lambda x: -score(x)); _TIER = {x: (6 if i < 70 else 4 if i < 210 else 2) for i, x in enumerate(rows)}
        return _TIER[k]   # 고난도 자리: 분담표에 예비 원문 2개를 같이 적는다(독립 검토 2번 탈락 → 교체)

def src(k):
    t = F.D[k][1]
    return 'LU' if t == 'Level Up' else '평' if t == '평가원 기출' else 'E'

def has_fig(k): return 'fig' in F.I[k][0]

# 소재 (1회 지적: 수직선 운동 4문항 겹침). 원문 본문 키워드로 분류, 한 회 상한
import re as _re
TOPIC_LIMIT = {'수직선 운동': 2, '넓이': 2, '적분함수': 2, '평행이동·주기': 2, '접선': 2, '실근·교점 개수': 2}   # 2026-12-10 사용자: 같은 소재 2개까지   # 넓이 4: 단원 쿼터 J5(2026-11-07)에 맞춤
def topics(k):
    if k not in F.I: return set()   # 외부 문항(EXT, 2026-12-11)
    t = F.I[k][0]; out = set()
    if '수직선 위를 움직이는' in t or '속도' in t: out.add('수직선 운동')
    if '넓이' in t: out.add('넓이')
    if _re.search(r'\\int_\{?[^}]{0,6}\}?\^\{?x|\\int_x', t): out.add('적분함수')
    if _re.search(r'[fg]\(x[+-]\d\)', t): out.add('평행이동·주기')
    if '접선' in t: out.add('접선')
    if '실근' in t or '만나는 점의 개수' in t or '교점' in t: out.add('실근·교점 개수')
    return out

def score(k, slot=None):
    l = L.get(k, {}); n = l.get('n', 0); yr = l.get('years', {})
    s = math.log1p(n) + 0.4 * math.log1p(yr.get('2024', 0) + yr.get('2025', 0)) + (0.5 if k in Y25 else 0)
    if slot is not None and isinstance(slot, int) and n:
        s -= abs(l.get('median', slot) - slot) / 8
    return s

def rank():
    rows = sorted(F.I, key=lambda k: -score(k))
    for k in rows[:60]:
        l = L.get(k, {})
        print(f"{k:4} 점수 {score(k):.2f} 라이브 {l.get('n', 0):2} (최근 {l.get('years', {}).get('2024', 0) + l.get('years', {}).get('2025', 0)}) 자리중앙 {l.get('median', '-')} 서술 {l.get('seo', 0)} {src(k)} 난도 {F.D[k][0]} {'그림' if has_fig(k) else ''} {'작년기말' if k in Y25 else ''}")

def cap(rno, k=None):
    """원문 한 개를 몇 번까지 쓸 수 있나 (2026-11-11 분배): 5–14회 1번, 15–34회 2번, 35–46회 4번, 47–56회 5번, 57–60회 6번.
    원문마다 tier(k)(예측 점수 상위 6 · 중간 4 · 하위 2)를 넘지 않음."""
    b = 1 if rno <= 14 else 2 if rno <= 24 else 3 if rno <= 36 else 4
    return min(b, tier(k)) if k else b

def plan(rno, used=(), recent=()):
    UC = collections.Counter(used); recent = set(recent)
    used = {k for k, c in UC.items() if c >= cap(rno, k)} | recent; quota = quota_for(rno); pick = {}; reuse = set()
    ux0 = unexpected_slots(rno); ph3 = 35 <= rno <= 46
    def topic_ok(k):
        cnt = collections.Counter(tp for v in pick.values() for tp in topics(v))
        return all(cnt[tp] + 1 <= TOPIC_LIMIT[tp] for tp in topics(k))
    order = [s for s in SLOTS if s[0] in (17, 18, 'S2', 15, 16)] + [s for s in SLOTS if s[0] not in (17, 18, 'S2', 15, 16)]
    def cands(no, sv, rng, need_fig=None, loose=False, anyunit=False):
        out = []
        for k in F.I:
            if k in EXCLUDE or k in used or k in pick.values(): continue
            u = k[0]
            if quota[u] <= 0 and not anyunit: continue
            if isinstance(no, int) and no <= 4 and sum(1 for n2, v in pick.items() if isinstance(n2, int) and n2 <= 4 and v[0] == u) >= 2: continue   # 1–4번 같은 단원 2개까지
            if sv == '자체':
                if src(k) not in ('E', '평'): continue          # 자체 기본형: 가장 가까운 EBS·평가원 기본 원문 표시
            elif src(k) not in sv.split('|'): continue         # 1–3번은 EBS·평가원 기본 계산(LIVE 1–5번 단골 I49–I56 등)
            if not (rng[0] <= F.D[k][0] <= rng[1]): continue
            if isinstance(no, int) and no <= 8 and has_fig(k): continue          # 1–8번 그림 없음
            if need_fig is not None and has_fig(k) != need_fig: continue
            if not loose and not topic_ok(k): continue                              # 소재 겹침 상한(마지막 대체에서만 풂)
            sc = score(k, no if isinstance(no, int) else 20) - 1.5 * UC.get(k, 0) + (3 if rno > 8 and not UC.get(k) else 0)   # 덜 쓴 원문 먼저, 9회부터 미노출 원문 크게 우대
            if no == 'S1': sc += math.log1p(L.get(k, {}).get('seo', 0))       # 서술형 출제 이력
            if 5 <= rno <= 14 and no in (1, 2, 3, 5, 6, 7, 8) and DB.get(k, {}).get('분석집_변형'): sc += 2   # 1단계 앞번호: 분석집_변형이 있는 원문 우대
            out.append((sc, k))
        return sorted(out, reverse=True)
    backup = {}
    for no, sv, rng in order:
        c = cands(no, sv, rng)
        if not c: c = cands(no, sv, (rng[0] - 1, rng[1] + 1))
        if not c: c = cands(no, sv, (rng[0] - 2, rng[1] + 2))
        if not c and sv in ('평', 'LU'): c = cands(no, 'LU' if sv == '평' else '평', rng)    # 고난도 출처끼리 바꿈
        if not c:                                                                             # 미사용 원문이 바닥나면 재출제(다른 후보로, front 3절)
            saved = set(used); used.clear(); used |= recent | {x for x, n in UC.items() if n > cap(rno, x)}; c = cands(no, sv, (rng[0] - 1, rng[1] + 1)); used.clear(); used |= saved
            if c: reuse.add(no)
        if not c: c = cands(no, sv, (rng[0] - 2, rng[1] + 2), loose=True)                  # 단원 쿼터가 남은 쪽만 남았을 때
        if not c: c = cands(no, sv, (rng[0] - 1, rng[1] + 1), anyunit=True)              # 단원 집중 회차: 그 자리에 맞는 원문이 집중 단원에 없으면 다른 단원
        if not c: c = cands(no, sv, (rng[0] - 2, rng[1] + 2), loose=True, anyunit=True)
        if not c:   # 마지막: 출제 상한을 넘더라도 최근 3회에 안 쓴 원문 재출제
            saved = set(used); used.clear(); used |= recent; c = cands(no, sv, (rng[0] - 1, rng[1] + 1), loose=True, anyunit=True); used.clear(); used |= saved
            if c: reuse.add(no)
        if not c: raise SystemExit(f'{no}번 자리 후보 없음 — 출처 {sv}, 난도 {rng}, 단원 쿼터 {quota}')
        k = c[0][1]; pick[no] = k; quota[k[0]] = max(0, quota[k[0]] - 1)
        if no in HARD: backup[no] = [x for _, x in c[1:8]]          # 독립 검토 2번 탈락 시 바꿀 예비 원문(5번 개선)
    # 그림 2–3개를 9번 이후로 (모자라면 같은 출처·단원 쿼터 안에서 그림 원문으로 교체)
    figs = [n for n, k in pick.items() if has_fig(k)]
    for no, sv, rng in sorted(SLOTS, key=lambda s: -score(pick[s[0]]) if s[0] not in (17, 18, 'S2') else 99):
        if len(figs) >= 1: break
        if not isinstance(no, int) or no < 9 or no in (17, 18) or has_fig(pick[no]): continue
        old = pick[no]; quota[old[0]] += 1; pick.pop(no)
        c = cands(no, sv, (rng[0] - 1, rng[1] + 1), need_fig=True)
        if c: pick[no] = c[0][1]; quota[c[0][1][0]] -= 1; figs.append(no)
        else: pick[no] = old; quota[old[0]] -= 1
    used_now = set(pick.values()); bk = {}
    for n in HARD:                                                     # 자리끼리 겹치지 않게 2개씩
        bk[n] = [b for b in backup.get(n, []) if b not in used_now][:2]; used_now |= set(bk[n])
    ux = ux0
    def mode(n): return ('킬러(설계A·B)' if rno <= KILLER_TO else '학교식') if n in (17, 18) else '예상밖' if n in ux else '학교식'
    def kinfo(k):
        kv = (DB.get(k, {}).get('킬러') or {}).get('검산', {})
        return {t: (kv.get('설계' + t, {}).get('판정'), (kv.get('설계' + t, {}).get('수정_적용') or {}).get('확정답')) for t in 'AB'} if kv else None
    return {str(n): dict(key=k, src=src(k), level=F.D[k][0], live=L.get(k, {}).get('n', 0), score=round(score(k), 2), fig=has_fig(k), y25=k in Y25, topics=sorted(topics(k)),
                         mode=mode(n), **({'재출제': True} if n in reuse else {}), **({} if n in (17, 18) else db_hint(k, n, mode(n))), **({'killer': kinfo(k)} if n in (17, 18) else {}),
                         **({'backup': bk[n]} if n in HARD else {}))
            for n, k in sorted(pick.items(), key=lambda z: 19 if z[0] == 'S1' else 20 if z[0] == 'S2' else z[0])}

ORDER_SCHOOL = ['후보_순위']
def canon(ref):
    """'K 후보_순위 n'이 가리키는 실제 변형(학교식_예상·예상밖·v3_추가·결합·킬러·GEN/LIVE id)으로 바꿔 같은 변형을 두 번 쓰지 않게 한다."""
    m = re.match(r'(\w+) 후보_순위 (\d+)', ref)
    if not m: return ref
    k, n = m.group(1), int(m.group(2))
    for c in DB.get(k, {}).get('후보_순위', []):
        if c.get('순위') == n:
            src = str(c.get('출처', ''))
            mm = re.search(r'(학교식_예상|예상밖|v3_추가|결합)\s*(\d+)', src)
            if mm: return f'{k} {mm.group(1)} {mm.group(2)}'
            mm = re.search(r'킬러\s*설계\s*([AB])', src)
            if mm: return f'{k} 킬러 설계{mm.group(1)}'
            ids = re.findall(r'(?:GEN|LIVE)\d-\d\d-\d+', src)
            return f'{k} id ' + ','.join(sorted(ids)) if ids else ref
    return ref

def _printed_nje():
    """인쇄된 N제에 실린 DB 변형(2026-11-23): nje_pool 가운데 다시 쓰기에서 버리지 않은 것 + 분석집_변형. 모고에 다시 내지 않는다."""
    pp, rp = os.path.join(HERE, 'nje_pool.json'), os.path.join(HERE, 'db', 'nje_rewrite.json')
    if not os.path.exists(pp): return set()
    rw = json.load(open(rp)) if os.path.exists(rp) else {}
    return {r for v in json.load(open(pp)).values() for r in v if r.split()[1] == '분석집_변형' or (r in rw and not rw[r].get('drop'))}
NJE = _printed_nje()

def next_ref(k, mode, taken, rno=0, band='mid'):
    """원문 k에서 아직 안 쓴 DB 후보 하나. 학교식: 후보_순위 차례, 예상밖: 예상밖 → v3_추가 → 결합, 킬러: 설계A → 설계B."""
    e = DB.get(k, {})
    if mode.startswith('킬러'):   # 검산 통과·주의 없는 설계 먼저, 같으면 설계A(구조 변경) 먼저
        kv = (e.get('킬러') or {}).get('검산', {})
        def bad(t):
            v = kv.get('설계' + t, {}); fx = v.get('수정_적용') or {}
            return (v.get('판정') != '통과') + ('주의' in str(fx.get('수정', '')))
        opts = sorted([f'{k} 킬러 설계A', f'{k} 킬러 설계B'], key=lambda o: (bad(o[-1]), o[-1])) if e.get('킬러') else []
    elif mode == '학교식':
        # 2026-11-07 사용자 지적(3회): 학교식 = 숫자 교체 + 학교 조작 1–2개. 순수 숫자 교체(숫자만·가벼운)는 1–4번·서답형 자리에서만 먼저 쓴다.
        R = [(f"{k} 후보_순위 {c.get('순위', i + 1)}", c) for i, c in enumerate(e.get('후보_순위', []))]
        plain = lambda c: bool(re.match(r'\s*(숫자만|가벼운)', str(c.get('출처', ''))))
        if rno >= RESERVE_FROM: R = sorted(R, key=lambda z: not plain(z[1]))     # 적중: 원문에 가까운 숫자 변형 먼저
        else: R = sorted(R, key=lambda z: plain(z[1]))                           # 17–36: 숫자만 바꾼 변형은 뒤로
        opts = [o for o, _ in R] + [f'{k} 학교식_예상 {i + 1}' for i in range(len(e.get('학교식_예상', [])))]
        rsv = f'{k} 후보_순위 1'
        if rno < RESERVE_FROM and rsv in opts: opts = [o for o in opts if o != rsv] + [rsv]      # 실전용으로 남김(없을 때만 씀)
        elif rno >= RESERVE_FROM and rsv in opts: opts = [rsv] + [o for o in opts if o != rsv]
    else:   # 예상밖 자리: 예상밖·점검표(v3)·결합을 번갈아(점검표 조작이 두 회차마다 나오게, front 3절)
        A = [[f'{k} 예상밖 {i + 1}' for i in range(len(e.get('예상밖_포인트', [])))], [f'{k} v3_추가 {i + 1}' for i in range(len(e.get('v3_추가_예상', [])))], [f'{k} 결합 {i + 1}' for i in range(len(e.get('결합_후보', [])))] + [f'{k} 조작_보강 {i + 1}' for i in range(len(e.get('조작_보강', [])))]]
        A = A[rno % 3:] + A[:rno % 3]                                   # 회차마다 시작 종류를 돌림
        rot = [x for t in itertools.zip_longest(*A) for x in t if x]
        # 품질 순: ① 후보_순위가 이름을 든 예상밖·v3·결합(학교 습관 근거로 매긴 순서) ② 나머지 ③ 최종 검토가 결합 불성립·범위 문제로 지적한 것은 맨 뒤
        ranked = []
        for c in e.get('후보_순위', []):
            m = re.search(r'(예상밖|v3_추가|결합)\s*(\d+)', str(c.get('출처', '')))
            if m: ranked.append(f'{k} {m.group(1)} {m.group(2)}')
        flagged = set()
        for x in e.get('최종검토_정정', []):
            if re.search(r'결합|범위', str(x.get('종류', ''))):
                m = re.search(r'결합_후보\[(\d+)\]', str(x.get('칸', '')))
                if m: flagged.add(f'{k} 결합 {int(m.group(1)) + 1}')
        opts = [o for o in ranked if o in rot] + [o for o in rot if o not in ranked and o not in flagged] + [o for o in rot if o in flagged and o not in ranked]
    pr = re.match(r'\s*(예상밖|v3_추가|결합|학교식_예상)\s*(\d+)', str(e.get('출제_우선', '')))   # DB가 지정한 '출제 우선' 변형을 먼저(2026-12-01)
    if pr and rno < RESERVE_FROM:
        po = f'{k} {pr.group(1)} {pr.group(2)}'
        if po in opts or (mode != '학교식' and pr.group(1) != '학교식_예상') or (mode == '학교식' and pr.group(1) == '학교식_예상'): opts = [po] + [o for o in opts if o != po]
    for o in opts:
        if o not in taken and canon(o) not in taken and o not in NJE: return o
    fresh = [o for o in opts if o not in NJE]                           # 다 썼으면 모고에서 쓴 것을 다시(N제에 실린 것은 안 씀)
    if fresh: return fresh[0] + ' (다시)'
    alt = [f"{k} 후보_순위 {c.get('순위', i + 1)}" for i, c in enumerate(e.get('후보_순위', []))]
    alt = [o for o in alt if o not in taken and o not in NJE]
    return alt[0] if alt else f'{k} 자체'

def schedule(r0, r1, used=(), taken0=()):
    """r0–r1회 회차표: 회차마다 자리·원문·mode·db_ref. 같은 원문은 3회 안에 다시 안 씀. 원문 재사용은 cap()까지, 매번 다른 후보."""
    used = list(used); taken = set(taken0) | {canon(t) for t in taken0}; hist = []; out = {}
    for r in range(r0, r1 + 1):
        recent = {k for h in hist[-3:] for k in h}
        j = plan(r, used, recent); row = {}
        for n, v in j.items():
            e = DB.get(v['key'], {}); ref = None
            if n in ('4', 'S1'): ref = f"자체 (가장 가까운 {v['key']})"   # 자체 자리: 4번 기본형·서답형1 — 원문은 가장 가까운 유형 표시
            elif 5 <= r <= 14 and n in ('1', '2', '3', '5', '6', '7', '8'):   # 1단계: 부교재 재풀이와 맞춰 분석집_변형(분석집이 실은 변형)을 앞번호에
                ref = next((f"{v['key']} 분석집_변형 {i + 1}" for i in range(len(e.get('분석집_변형') or [])) if f"{v['key']} 분석집_변형 {i + 1}" not in taken), None)
                if ref: v = {**v, 'mode': '분석집_변형'}
            if not ref: ref = next_ref(v['key'], v['mode'], taken, r, 'front' if (n in ('1', '2', '3', 'S2')) else 'mid')
            taken |= {ref, canon(ref)}
            ov = []   # 겹쳐 쓰기(front 2절): 5–16번은 같은 원문의 조작_보강에서 번호대 맞는 장치 1–2개를 얹을 후보로
            if n.isdigit() and 5 <= int(n) <= 16:
                cand = [(i, x) for i, x in enumerate(DB.get(v['key'], {}).get('조작_보강', []))]
                cand.sort(key=lambda z: band(int(n)) not in str(z[1].get('번호대', '')))
                ov = [f"{v['key']} 조작_보강 {i + 1}" for i, _ in cand if f"{v['key']} 조작_보강 {i + 1}" not in taken][:2]
                if len(ov) < 2:   # 조작_보강이 모자라면 같은 원문 변형_목록에서 조건을 바꾸는 GEN·LIVE 장치(학교_적합 상·중)
                    used_ids = set(re.findall(r'(?:GEN|LIVE)\d-\d\d-\d+', canon(ref)))
                    for x in DB.get(v['key'], {}).get('변형_목록', []):
                        ids = [i for i in x.get('ids', []) if i not in used_ids]
                        if ids and str(x.get('학교_적합', ''))[:1] in '상중' and len(ov) < 2: ov.append(f"{v['key']} 변형 {ids[0]} ({x.get('조작', '')})")
                taken |= set(ov[:1])
            row[n] = dict(key=v['key'], src=v['src'], level=v['level'], mode=v['mode'], db_ref=ref, **({'겹칠': ov} if ov else {}), **({'재출제': True} if v.get('재출제') else {}), **({'횟수': used.count(v['key']) + 1}))
        used += [v['key'] for v in j.values()]; hist.append([v['key'] for v in j.values()]); out[str(r)] = row
    return out

if __name__ == '__main__' and sys.argv[1] == 'schedule':
    a = sys.argv[2:]; used = a[2].split(',') if len(a) > 2 else []
    taken0 = []
    if len(a) <= 2:   # 사용 키를 안 주면 이미 만든 회차(1–4회) content3에서 원문 키·db_ref를 읽는다
        import importlib.util
        for rd in sorted(os.listdir(os.path.join(HERE, '..'))):
            m = re.fullmatch(r'(\d+)회', rd)
            if not m or int(m.group(1)) >= int(a[0]): continue
            cp = os.path.join(HERE, '..', rd, 'content3.py')
            if not os.path.exists(cp): continue
            cwd = os.getcwd(); os.chdir(os.path.dirname(cp)); sys.path.insert(0, os.path.dirname(cp))
            try:
                spec = importlib.util.spec_from_file_location(f'c{rd}', cp); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
                its = list(getattr(c, 'ITEMS', {}).values()) + list(getattr(c, 'SITEMS', {}).values())
                used += [it['key'] for it in its if it.get('key') in F.I]; taken0 += [str(it.get('db_ref', '')) for it in its if it.get('db_ref')]
            except Exception as ex: print('건너뜀', rd, ex)
            finally: os.chdir(cwd); sys.path.pop(0)
        print('이미 만든 회차 원문', len(used), '개')
    taken0 += sorted(NJE)   # 인쇄된 N제 변형은 회차표에 안 넣음
    S = schedule(int(a[0]), int(a[1]), used, taken0)
    json.dump(S, open(os.path.join(HERE, 'schedule.json'), 'w'), ensure_ascii=False, indent=1)
    CUR = {r: dict(단계=phase(int(r))[2], 날짜=round_date(int(r)), 난도_지수=idx_range(int(r)), 단원_집중=FOCUS.get(int(r)), 오답_재출제=int(r) in WRONG_ROUNDS) for r in S}
    json.dump(CUR, open(os.path.join(HERE, 'curriculum.json'), 'w'), ensure_ascii=False, indent=1)
    C = collections.Counter(used + [v['key'] for row in S.values() for v in row.values()])
    print('회차', len(S), '자리', sum(len(r) for r in S.values()), '원문 노출 횟수 분포', dict(sorted(collections.Counter(C[k] for k in F.I).items())), '미노출', sorted(set(F.I) - set(C) - EXCLUDE), '범위 밖', sorted(EXCLUDE, key=lambda k: int(k[1:])))
    print('db_ref 종류', dict(collections.Counter(v['db_ref'].split()[1] for row in S.values() for v in row.values())), '(다시)', sum('(다시)' in v['db_ref'] for row in S.values() for v in row.values()))
    sys.exit(0)

if __name__ == '__main__':
    if sys.argv[1] == 'rank': rank()
    else:
        a = sys.argv[2:]
        rno = int(a[0]); a = a[1:]
        if a and a[0] in ('학교형', '복습형'): a = a[1:]          # 옛 형식(유형 무시)
        P = plan(rno, a[0].split(',') if a and a[0] else ())
        print(json.dumps(P, ensure_ascii=False, indent=1))
        print('단원', collections.Counter(v['key'][0] for v in P.values()), '출처', collections.Counter(v['src'] for v in P.values()), '그림', [n for n, v in P.items() if v['fig']])
        print('소재', dict(collections.Counter(tp for v in P.values() for tp in v['topics'])), '상한', TOPIC_LIMIT)
