# 브레히트 번역 실험 자료 안내

**[분석 보고서](report.html)** · [인쇄용 PDF](report.pdf) · [번역 대조](viewer.html) · [작품별 판정](results/poems.csv) · [오류 대장](results/errors.csv)

대조 화면은 인터넷 연결 없이 열린다. 작품과 번역 언어를 선택하면 독일어와 세 조건의 결과를 함께 읽을 수 있다. 하단 오류 표의 행 번호를 누르면 원문과 ②·③의 해당 응답이 강조된다. ①은 행의 통합·분리가 가능해 원문과 독립적으로 제시했다. 제목은 0행이다. ②·③의 여러 줄 답변은 모두 한 요청에 대응한다. 대조 화면의 링크로 나가는 독일어 원문 사이트는 인터넷이 필요하다.

## 무엇이 어디에 있나

| 자료 | 용도 |
|---|---|
| [report.md](report.md) · [protocol.md](protocol.md) | 결과와 대표 사례, 설계·프롬프트·점수 산정법 |
| [corpus_list.md](corpus_list.md) · [results/corpus.csv](results/corpus.csv) | 원래 목록 및 사용 판본의 URL·행수·체크섬 |
| texts/ · cache/ | 추출한 독일어 원문과 내려받은 판본. 23번의 링크에 적힌 2쪽은 인쇄면이며 PDF 파일에서는 4쪽 |
| raw/ | 요청·응답 JSON. 작품번호_언어_조건_행 번호 순. all은 전문, 000은 제목. 실패 로그와 미채택 응답은 별도 보관 |
| [translations/documents.csv](translations/documents.csv) | 30편 × 2언어. 각 행에서 독일어 전문과 세 번역을 비교 |
| [translations/lines.csv](translations/lines.csv) | 제목 포함 631행, ②·③의 원래 호출 단위별 대조 |
| [translations/calls.csv](translations/calls.csv) · [results/checks.csv](results/checks.csv) | 요청별 ID·모델·토큰·비용과 언어·형식 점검 |
| [results/poems.csv](results/poems.csv) | 언어·작품별 H1~H3, 점수와 오류 수. Y는 충족, N은 미충족, NA는 대상 없음 |
| [results/entities.csv](results/entities.csv) · [results/sentences.csv](results/sentences.csv) · [results/documents.csv](results/documents.csv) | 명칭별 판정, 문장·의미 단위 0~2점, 문서 네 항목 각각 0~2점 |
| [results/types.csv](results/types.csv) · [results/errors.csv](results/errors.csv) | 유형별 건수와 오류별 사유. 같은 문제 ID가 여러 줄이면 여러 조건에서 같은 문제가 생긴 것 |
| [review/types.tsv](review/types.tsv) · [review/ratings.txt](review/ratings.txt) | 첨부 이미지의 13개 유형과 판정 원자료. AI 보조 평가이며 독립 연구자 평정 전 단계 |

## 결과 다시 확인하기

이 폴더에서 Python 3.10 이상으로 실행한다. 아래 단계는 저장된 데이터만 읽고 표와 화면을 다시 만든다. 네트워크 요청과 비용은 없다.

~~~sh
python3 scripts/translate.py
python3 scripts/review.py
python3 scripts/analyze.py
python3 scripts/audit.py
python3 scripts/tables.py
python3 scripts/pages.py
python3 scripts/check.py
~~~

`python3 scripts/translate.py --run`은 인증된 유료 호출을 수행하는 명령이다. 이번 자료의 호출은 모두 완료되어 다시 실행할 필요가 없다. 키는 환경 변수 OPENROUTER_API_KEY 또는 이 폴더의 .env에서 읽고 결과에는 넣지 않는다. 원문을 다시 구축할 때에는 scripts/source.py에 fetch와 build를 순서대로 준다. PDF 추출은 Poppler의 pdftotext가 필요하다. 사이트가 변경되면 체크섬과 행 수를 대조하고 기존 실험 자료와 분리해야 한다.

## 평정과 재현 범위

review/units.txt에는 작품별로 각 의미 단위의 끝 행 번호를 기록했다. review/entities.tsv 행 순서가 개체 ID다. review/ratings.txt에서 @로 시작하는 행은 작품·언어·가린 순서 A/B/C의 점수와 메모다. 각 점수의 앞 네 자리는 문서 네 항목이고 뒤는 국소 점수다. 대시는 모두 2점이고 대괄호는 적힌 원문 행에 해당하는 단위만 감점한 표기다. 나머지 줄은 가림 문자, 원문 행 범위, 오류 코드, 이유다. 오류 코드 뒤의 +숫자는 개체 ID다. results/documents.csv에서 가림 문자와 실제 조건을 대조할 수 있다.

평가자를 바꾸거나 temperature 1에서 다시 생성하면 결과는 달라질 수 있다. 현재 평정은 저장된 응답의 체크섬에 연결돼 있다. 분석표를 새로 만들면 수치와 해석을 다시 확인한다. 보고서 본문과 PDF는 이 실험 회차를 대상으로 작성했다. PDF는 report.html을 열고 A4, 머리글·바닥글 없이 인쇄해 다시 만들 수 있다. 원문과 전체 번역이 포함된 로컬 대조 파일, 캐시, 인증 파일은 Git에 포함하지 않았다.
