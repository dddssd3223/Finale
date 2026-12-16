# -*- coding: utf-8 -*-
"""학생 손풀이 스캔(한 쪽 한 문항) → 쪽별 채점·분석 JSON → 종합 리포트.
사용: python3 analyze.py <scan.pdf> <out_dir> [쪽범위 예: 1-2]  (쪽범위를 주면 그 쪽만 돌리고 종합 리포트는 건너뜀)
- 결과(out_dir)는 학생 손글씨가 담긴 개인 자료라 커밋하지 않는다.
- MY_CLAUDE_API_KEY 환경변수 필요(ANTHROPIC_API_KEY는 클라우드 세션에서 걸러짐).
"""
import os, sys, re, json, base64, difflib, concurrent.futures as cf
import pymupdf, anthropic

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '부교재_기말'))
import items_final as W

MODEL = 'claude-opus-5-5'
# 클라우드 세션은 ANTHROPIC_API_KEY를 걸러 내므로 다른 이름(MY_CLAUDE_API_KEY)으로 받는다
client = anthropic.Anthropic(api_key=os.environ.get('MY_CLAUDE_API_KEY') or os.environ.get('ANTHROPIC_API_KEY'),
                             base_url='https://api.anthropic.com', max_retries=4)

def plain(h):
    h = re.sub(r'<[^>]+>', ' ', h).replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', h).strip()

DB = {k: plain(W.I[k][0]) for k in W.I}
def norm(s): return re.sub(r'[^0-9a-zA-Z가-힣]', '', s)
NDB = {k: norm(v)[:120] for k, v in DB.items()}

OUTK = set('D33 D34 D37 D39 D41 D49 D50 D51 D52 D57 D58 D60 D63 D65 D67 D68 M65'.split())
ORDER = sorted([k for k in W.I if k not in OUTK], key=lambda k: ('DMIJ'.index(k[0]), int(k[1:])))
def cands(txt, n=None, top=3):
    t = norm(txt)[:120]
    pool = ORDER[max(0, n - 7):n + 5] if n else list(W.I)
    return sorted(pool, key=lambda k: -difflib.SequenceMatcher(None, t, NDB[k]).ratio())[:top]

def call(content, effort='high', max_tokens=16000, system=None):
    kw = dict(model=MODEL, max_tokens=max_tokens, messages=[{'role': 'user', 'content': content}],
              thinking={'type': 'adaptive'}, output_config={'effort': effort}, timeout=1500)
    if system: kw['system'] = system
    try:
        r = client.beta.messages.create(betas=['server-side-fallback-2026-07-01'], fallbacks='default', **kw)
    except anthropic.BadRequestError:
        r = client.messages.create(**kw)
    if r.stop_reason == 'refusal':
        raise RuntimeError('refusal')
    return ''.join(b.text for b in r.content if b.type == 'text'), r.usage

def img_block(png):
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.standard_b64encode(png).decode()}}

TAGS = ['조건 해석 누락', '근거 서술 누락', '부호 실수', '경계(등호·열린/닫힌) 실수', '계산 실수', '묻는 값 착각',
        '적분상수 미결정', '경우 누락', '그래프 개형 오판', '검산 누락', '부등식 범위 표기 오류', '기타']

SYS = ('너는 한국 고2 미적분Ⅰ 학교 내신(서술형 채점 포함) 전문 채점자다. 학생이 손으로 쓴 풀이 스캔 한 쪽을 받는다. '
       '정답과 출제 의도 메모를 참고하되, 학생 풀이를 한 줄씩 따라가며 실제로 쓴 내용만 평가한다. 칭찬은 짧게, 지적은 구체적으로(어느 줄, 무엇이, 왜). '
       '서술형이라면 감점될 근거 누락도 짚는다. 반드시 JSON 하나만 출력한다.')

def analyze_page(i, jpg, out):
    p = os.path.join(out, f'p{i:03d}.json')
    if os.path.exists(p):
        return json.load(open(p))
    # 1단계: 인쇄된 문제 본문 앞부분 읽기 → DB 매칭
    t, _ = call([img_block(jpg), {'type': 'text', 'text': '첫 줄에 이 쪽 맨 아래 상자 속 쪽 번호(예: 17/265의 17)만, 둘째 줄부터 위쪽에 인쇄된 수학 문제 본문의 처음 두 줄을 그대로 옮겨 적어라. 다른 말 없이.'}], effort='low', max_tokens=2000)
    mm = re.match(r'\s*(\d+)', t); n = int(mm.group(1)) if mm else None
    cs = cands(t.split('\n', 1)[-1], n)
    def blk(k):
        body, ch, ans, src = W.I[k]; memo = W.D[k][2] if len(W.D[k]) > 2 else ''
        chs = '' if not ch else ' / '.join(f'{"①②③④⑤"[j]} {c[2:] if c.startswith("T:") else c}' for j, c in enumerate(ch))
        return f'[후보 {k}]\n문제: {plain(body)}\n선지: {chs or "단답형"}\n정답: {ans}\n출제 의도 메모: {memo}'
    key = cs[0]; sc = n or 0
    prompt = '스캔에 인쇄된 문제와 같은 후보를 골라 key에 적어라(없으면 mismatch=true).\n\n' + '\n\n'.join(blk(k) for k in cs) + f"""

아래 JSON 형식으로만 답하라.
{{"key":"후보 중 하나","mismatch":false,"student_answer":"","correct":true,
"verdict":"정답·풀이 완전 | 정답·근거 부족 | 정답·풀이 오류(우연) | 오답",
"errors":[{{"where":"어느 줄/단계","what":"무엇이 틀렸나","fix":"올바른 서술"}}],
"missing_reasons":["서술형이면 써야 하는데 빠진 근거"],
"easier_solution":"학생 풀이보다 확실히 짧거나 안전한 풀이가 있으면 3~5줄, 없으면 빈 문자열",
"variant_points":["이 문항이 학교 시험에서 변형될 때 바뀌기 쉬운 조건과 그때 주의할 점 1~3개"],
"tags":[{json.dumps(TAGS, ensure_ascii=False)} 중 해당하는 것만],
"one_line":"이 문항에서 학생이 기억할 한 줄"}}"""
    txt, u = call([img_block(jpg), {'type': 'text', 'text': prompt}], system=SYS)
    m = re.search(r'\{.*\}', txt, re.S)
    try:
        d = json.loads(m.group(0))
    except Exception:
        d = {'key': key, 'parse_error': True, 'raw': txt}
    d['key'] = re.sub(r'^\s*후보\s*', '', str(d.get('key', key))).strip()
    d['page'] = i; d['printed_no'] = n; d['cands'] = cs
    d['usage'] = {'in': u.input_tokens, 'out': u.output_tokens}
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
    return d

def main(pdf, out, rng=None):
    os.makedirs(out, exist_ok=True)
    doc = pymupdf.open(pdf)
    pages = [(i + 1, doc[i].get_pixmap(dpi=130).tobytes('jpeg', jpg_quality=80)) for i in range(doc.page_count)]
    if rng:
        a, b = (int(x) for x in rng.split('-'))
        pages = [(i, j) for i, j in pages if a <= i <= b]
    res = []
    with cf.ThreadPoolExecutor(6) as ex:
        fs = {ex.submit(analyze_page, i, j, out): i for i, j in pages}
        for f in cf.as_completed(fs):
            try:
                d = f.result(); res.append(d)
                print(f"p{d['page']:03d} {d.get('key')} {d.get('verdict','?')}", flush=True)
            except Exception as e:
                print('ERR page', fs[f], repr(e)[:200], flush=True)
    res.sort(key=lambda d: d['page'])
    tin = sum(d.get('usage', {}).get('in', 0) for d in res); tout = sum(d.get('usage', {}).get('out', 0) for d in res)
    print(f'pages {len(res)}  tokens in {tin} out {tout}  ≈ ${tin*4e-6+tout*2e-5:.2f}')
    if rng:
        return
    # 종합
    slim = [{k: d.get(k) for k in ('page', 'key', 'verdict', 'errors', 'missing_reasons', 'easier_solution', 'variant_points', 'tags', 'one_line')} for d in res]
    rep, _ = call([{'type': 'text', 'text':
        '아래는 한 학생이 부교재 원문 문항을 손으로 푼 풀이의 문항별 채점 결과(JSON)다. 시험은 4일 뒤 학교 내신(미적분Ⅰ, 서술형 포함)이다. '
        '마크다운으로 다음을 작성하라: 1) 한눈에 보는 결과(정답률, 판정별 개수) 2) 반복되는 실수 유형 Top 5~10 — 유형마다 해당 문항 키, 실제 실수 예, 시험장에서 쓸 교정 규칙 한 줄 '
        '3) 서술형 감점 위험 체크리스트 4) 알아두면 이득인 더 쉬운 풀이 모음(문항 키별) 5) 변형 대비 포인트(단원별로 묶어서) 6) 다시 풀어야 할 문항 목록(우선순위순). '
        '군더더기 없이, 학생이 바로 쓸 수 있게.\n\n' + json.dumps(slim, ensure_ascii=False)}], max_tokens=32000)
    open(os.path.join(out, 'REPORT.md'), 'w').write(rep)
    print('REPORT written')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
