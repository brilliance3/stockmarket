# ChartVision Forecast (MVP)

주가 차트 이미지 기반 데이터 추출·분석·예측 시각화 웹앱 MVP입니다.

## 구현 범위

- 차트 이미지 업로드 (PNG/JPG/JPEG/WEBP, 최대 10MB)
- 이미지 품질 검사
- 차트 영역 탐지(OpenCV)
- 라인 기반 가격 시계열 복원
- 추세/변동성/지지선/저항선 분석
- 3개월/6개월/1년 예측 + 신뢰도 산출
- 결과 시각화(복원 차트 + 예측 밴드)
- 투자 유의문구 표시

## 참조 자료 반영

`REF-Stock_Market_Analysis_and_Prediction_.ipynb`의 핵심 흐름(이동평균, 수익률 기반 변동성, 시계열 예측 파이프라인)을
이미지 기반 추출 시나리오에 맞게 MVP 형태로 재구성했습니다.

## 실행 방법

### 1) Backend 실행

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend 실행

```bash
cd frontend
npm install
npm run dev
```

브라우저에서 `http://localhost:5173` 접속 후 차트 이미지를 업로드하면 됩니다.

## Vercel 배포(즉시 확인용)

현재 저장소는 Vercel에서 바로 동작하도록 구성되어 있습니다.

- 프론트엔드: `frontend/` Vite 빌드 결과를 정적 배포
- API: `api/analyze.js` (Vercel Edge Function)

배포:

```bash
npm i -g vercel
vercel
```

프로덕션 배포:

```bash
vercel --prod
```

참고:

- Vercel 배포 기본값은 **데모 분석 API**입니다(업로드/결과 화면 즉시 확인 목적).
- 정밀 OpenCV/OCR 분석을 사용하려면 Python 백엔드를 Cloud Run 등으로 배포 후,
  `frontend`에 `VITE_API_BASE_URL` 환경변수로 해당 백엔드 URL을 설정하세요.

## API

- `POST /api/analyze`
  - `image`: 파일(필수)
  - `symbol`: 종목명(선택)
  - `mode`: `basic|advanced`
  - `save_result`: `true|false`

## 다음 고도화 추천

- OCR 엔진(EasyOCR/Tesseract) 실제 연결
- 캔들 OHLC 복원
- 외부 주가 API 보정
- 분석 이력 저장/조회
