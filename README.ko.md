# FashionTrash

> 유용한 플러그인 및 소형 도구 모음 (주로 AI와 함께 제작).

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <strong>한국어</strong>
</p>

---

## 주요 프로젝트: Antigravity 모델 할당량 모니터 플러그인 (`model_quota_agy/`)

**Google Antigravity**에서 각 모델 그룹(Gemini, Claude / GPT)의 **5시간 한도** 및 **주간 한도** 잔여량과 초기화 카운트다운을 실시간으로 확인할 수 있는 경량 로컬 플러그인 2종입니다. 공식 CLI 명령어 `agy usage --json`만 사용합니다.

> 상세 가이드: [English](./model_quota_agy/README.md) · [简体中文](./model_quota_agy/README.zh-CN.md) · [日本語](./model_quota_agy/README.ja.md) · [**한국어**](./model_quota_agy/README.ko.md)

| 플러그인 | 경로 | 형태 | 추천 대상 |
| :--- | :--- | :--- | :--- |
| **Model Quota Panel** | [`model_quota_agy/model-quota-panel`](./model_quota_agy/model-quota-panel) | Antigravity 네이티브 MCP App (우측 보조 패널 `+` & 좌측 사이드바) | Antigravity UI 내부에서 모든 모델 할당량을 확인하려는 분 (라이트/다크 테마 자동 연동, 단일 파일 번들로 `npm install` 불필요) |
| **Model Quota Orb** | [`model_quota_agy/model-quota-orb`](./model_quota_agy/model-quota-orb) | 데스크톱 항상 위 듀얼 링 플로팅 오브 위젯 + Skill | 탭을 열지 않고 한눈에 잔여량을 보려는 분 (마우스 호버 시 정확한 `%`와 초기화 남은 시간 표시, 클릭 시 전체 모델 상세 패널 확장) |

### 빠른 설치

**사전 요구 사항**: 공식 [Antigravity CLI (`agy` v1.5.22+)](https://antigravity.google/docs/getting-started)를 설치하고 계정에 로그인하여 터미널에서 `agy usage --json`이 정상 출력되는지 확인하세요.

```bash
git clone https://github.com/Akomnenin/FashionTrash.git

# 옵션 1: Antigravity UI 사이드 패널 버전 설치 (Node.js 18+ 필요)
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel

# 옵션 2: 데스크톱 플로팅 오브 버전 설치 (Python 3.10+ 및 Pillow 필요)
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

> **Git 없이 설치하기**: [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases)에서 `.zip` 파일을 받아 `~/.gemini/config/plugins/`(Windows: `%USERPROFILE%\.gemini\config\plugins\`)에 압축 해제하면 자동 인식됩니다.

### 개인정보 보호 및 보안
- **100% 로컬 실행** — 계정 정보나 사용량을 외부 서버로 전송하지 않습니다.
- 공식 문서화된 `agy usage --json` 명령만 호출하며, 비공개 내부 API 탐색이나 토큰 탈취를 하지 않습니다.
- 두 플러그인 모두 공식 `agy plugin validate --strict` 검증을 오류 0·경고 0으로 통과했습니다.
