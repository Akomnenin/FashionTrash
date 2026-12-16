# Antigravity 모델 할당량 모니터 플러그인 모음 (`model_quota_agy`)

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <strong>한국어</strong>
</p>

**Google Antigravity**의 모델별 **5시간 한도** 및 **주간 한도** 잔여량과 초기화 카운트다운을 실시간으로 보여주는 100% 로컬 플러그인 2종입니다. 공식 CLI 명령 `agy usage --json`만 사용합니다.

---

## 1. 두 플러그인 비교

| 항목 | `model-quota-panel` (UI 내장 패널형) | `model-quota-orb` (데스크톱 플로팅 오브형) |
| :--- | :--- | :--- |
| **표시 위치** | Antigravity UI 내부 (우측 보조 패널 `+` & 좌측 사이드바) | 데스크톱 항상 위 원하는 위치 (좌측 하단 등 자유 배치) |
| **그래픽 형태** | 요약 KPI 카드 + 모델 그룹별 진행 바 (테마 자동 동기화) | 4배 안티앨리어싱 듀얼 링 오브 (바깥 링 5시간, 안쪽 링 주간) |
| **상호작용** | 패널 내 즉시 새로고침 및 저빈도 자동 갱신 | **호버** 시 정확한 `%`와 1초 단위 초기화 남은 시간, **클릭** 시 전체 모델 상세 패널 확장, **우클릭** 메뉴 |
| **실행 환경** | Node.js 18+ (단일 파일 사전 번들, `npm install` 불필요) | Python 3.10+ (`tkinter`) 및 `Pillow` |
| **공식 CLI 필수** | `agy` v1.5.22+ (`agy usage --json`) | `agy` v1.5.22+ (`agy usage --json`) |

---

## 2. 설치 및 사용 방법

### 0단계: 공식 `agy` CLI 설치 및 로그인 (공통 필수)

- **Windows (PowerShell)**:
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```
- **macOS / Linux**:
  ```bash
  curl -fsSL https://antigravity.google/cli/install.sh | bash
  ```

새 터미널에서 `agy`를 실행해 Google 계정으로 로그인한 뒤 아래 명령이 정상 출력되는지 확인하세요:
```bash
agy usage --json
```
> 참고: `agy usage`는 계정 플랜에서 동작하며, 순수 Gemini API 키 모드에서는 지원되지 않습니다.

### 옵션 A: `model-quota-panel` 설치 (Antigravity UI 사이드 패널형)

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel
```

- **Git 없이 설치**: [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases)에서 `model-quota-panel-v1.0.0.zip`을 받아 `model-quota-panel` 폴더를 `~/.gemini/config/plugins/`(Windows: `%USERPROFILE%\.gemini\config\plugins\`)에 압축 해제합니다.
- **열기 방법**: 우측 보조 패널 상단 **`+`** → **Model Quota**, 또는 좌측 사이드바의 **Model Quota** 클릭.

### 옵션 B: `model-quota-orb` 설치 (데스크톱 항상 위 플로팅 오브형)

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

- **Git 없이 설치**: [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases)에서 `model-quota-orb-v1.0.0.zip`을 받아 `pip install Pillow` 실행 후 `~/.gemini/config/plugins/model-quota-orb/`에 넣거나 `python scripts/launch_widget.py`를 바로 실행합니다.
- **사용법**:
  - Antigravity 채팅에서 *"Model Quota Orb 위젯 실행해줘"* 요청(또는 `python scripts/launch_widget.py` 실행).
  - **드래그**: 원하는 화면 위치로 이동(좌표 자동 저장).
  - **호버**: 소수점 첫째 자리까지의 정확한 잔여 `%`와 매초 갱신되는 초기화 카운트다운 표시.
  - **좌클릭**: 모든 모델 그룹 상세 패널 열기 (대표 모델 전환, 수동 새로고침, 자동 갱신 `끄기 / 2분 / 5분 / 10분`).
  - **우클릭**: 빠른 메뉴 (즉시 새로고침 / 대표 모델 그룹 전환 / 항상 위 전환 / 종료).

---

## 3. 설치 전 원격 검증 및 참고 사항

```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-panel --strict
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-orb --strict
```

- **`agy` 경로 수동 지정**: `agy`가 기본 경로나 `PATH`에 없으면 환경 변수 `AGY_BIN`으로 경로를 지정할 수 있습니다.
- **네트워크 호출 최소화**: 카운트다운은 로컬에서 매초 갱신되며 추가 요청을 보내지 않습니다. 자동 갱신은 기본 5분 간격을 권장합니다.
