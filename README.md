# CourtPulse: 테니스 동호회 매니저 (PWA)

서버 없이 `index.html` 하나로 동작하는 테니스 클럽 운영 앱입니다. 데이터는 기기의 브라우저(localStorage)에 저장되고, 설치형 PWA라 오프라인에서도 열립니다.

## 탭 구성

| 탭 | 기능 |
|---|---|
| 대진표 | 카톡 명단 파싱 → 한울방식 대진 (참석자를 최대 8명씩 조로 나누고, 조 안에서 파트너를 바꿔가며 전원 4경기), 코트 순서 배정, 스코어 입력과 조별 개인 순위(승점 승2·무1 → 득실 → 득점), 카톡 복사, 전적 반영 |
| 전적·랭킹 | 복식 ELO(팀 평균, 기대승률, K24·배치 12경기 K48, NTRP 1.0=250점, 게임차 보정, 게스트 경기 50% 반영), 회원/게스트 랭킹, 레이팅 추이, 파트너 궁합, 상대 전적, 직접 입력(게스트·단식·친선) |
| 텐션 측정 | 마이크 FFT로 스트링 진동수 측정. 헤드 크기·패턴·재질·굵기 보정 모델과 기준점(캘리브레이션) 방식 손실률 `1 − (f/f₀)²`, 측정 기록, 교체 알림, 측정 가이드 |
| 정산·회비 | 코트비·시합구비 1인 정산(100원 올림), 월 회비 납부 체크, 출석 집계, 미납 안내 복사 |
| 회원·설정 | 회원 관리, 클럽 이름, JSON 백업/복원, 초기화 |

## 실행

```bash
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 엽니다. 마이크는 HTTPS나 localhost에서만 켜집니다.

## 배포 (무료)

GitHub Pages에 이 폴더를 그대로 올리면 HTTPS 주소가 생깁니다. 안드로이드 크롬에서 접속한 뒤 "홈 화면에 추가"를 누르면 앱처럼 설치됩니다.

플레이스토어 등록은 이 PWA를 TWA로 감싸서 합니다 (Bubblewrap 또는 PWABuilder 사용, 개발자 등록비 $25 1회).

## Webhook 페이로드

전적을 반영할 때 `schema: "courtpulse.event.v1"` 형식의 JSON을 설정한 URL로 POST합니다. 담기는 내용은 선수, 경기(조, 코트, 순서, 스코어), 조별 순위입니다. 받는 서버는 CORS를 허용해야 합니다.

## 안드로이드 APK 빌드 (Capacitor)

웹앱을 Capacitor로 감싼 네이티브 앱입니다. 웹 자산을 APK 안에 넣기 때문에 호스팅 없이도 동작합니다.

필요한 것: Node 22, JDK 21, Android SDK 36 (`ANDROID_HOME` 환경변수 설정). Capacitor 8 기반이고, `npm run sync`가 아이콘·권한·버전·서명 설정(`scripts/android_customize.py`)까지 자동 적용합니다.

```bash
npm install
```

```bash
npm run apk
```

결과물은 `android/app/build/outputs/apk/debug/app-debug.apk`에 생깁니다.

- `index.html`을 수정한 뒤에는 `npm run sync`를 실행해야 `android/`에 반영됩니다.
- 마이크 권한(`RECORD_AUDIO`)은 텐션 측정 버튼을 처음 누를 때 요청됩니다.
- 스토어용 AAB는 `npm run aab`로 빌드합니다. 출시 절차는 [RELEASE.md](RELEASE.md)를 보세요.
