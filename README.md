# FashionTrash

> Some plugins, utilities, and odds and ends — mostly crafted with AI.
> 一些实用插件与小工具｜AI ツール・プラグイン集｜AI 도구 및 플러그인 모음

<p align="center">
  <strong>English</strong> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.ko.md">한국어</a>
</p>

---

## Featured: Antigravity Model Quota Plugins (`model_quota_agy/`)

Two lightweight, 100% local plugins for **Google Antigravity** to monitor your remaining **5-hour** and **weekly** model quotas (Gemini, Claude, GPT groups) with live reset countdowns — built exclusively on the official Antigravity CLI (`agy usage --json`).

> Full 4-language guide: [`model_quota_agy/README.md`](./model_quota_agy/README.md) · [简体中文](./model_quota_agy/README.zh-CN.md) · [日本語](./model_quota_agy/README.ja.md) · [한국어](./model_quota_agy/README.ko.md)

| Plugin | Path | Form Factor | Best For |
| :--- | :--- | :--- | :--- |
| **Model Quota Panel** | [`model_quota_agy/model-quota-panel`](./model_quota_agy/model-quota-panel) | Native Antigravity MCP App (Side Pane `+` tab & Left Sidebar) | Checking all model quotas inside Antigravity with automatic light/dark theme sync (pre-bundled single-file Node server, zero `npm install`) |
| **Model Quota Orb** | [`model_quota_agy/model-quota-orb`](./model_quota_agy/model-quota-orb) | Always-on-top Desktop Floating Dual-Ring Orb Widget + Antigravity Skill | Glancing at remaining quota anytime without switching tabs; hover for exact `%` & live reset countdown; click to expand all models |

### Quick Install

**Prerequisites**: Install and sign in to the official [Antigravity CLI (`agy` v1.5.22+)](https://antigravity.google/docs/getting-started) so `agy usage --json` works in your terminal.

```bash
git clone https://github.com/Akomnenin/FashionTrash.git

# Option 1: Install in-UI Side Pane / Sidebar MCP App (requires Node.js 18+)
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel

# Option 2: Install Desktop Floating Orb plugin (requires Python 3.10+ & Pillow)
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

> **No Git?** Download `model-quota-panel-v1.0.0.zip` or `model-quota-orb-v1.0.0.zip` from [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases), unzip into `~/.gemini/config/plugins/` (Windows: `%USERPROFILE%\.gemini\config\plugins\`), and Antigravity discovers it automatically.

### Privacy & Compliance
- Runs **100% locally** on your machine.
- Uses **only** the official documented `agy usage --json` command — no undocumented internal API probing or credential extraction.
- Never sends your usage data or credentials to any third-party server.
- Both plugins pass `agy plugin validate --strict` with zero errors and zero warnings.

---

Keywords: Google Antigravity plugin, Antigravity model quota monitor, agy usage, MCP App, floating quota orb, 模型额度监控, 额度悬浮球, モデルクォータ監視, 모델 할당량 모니터.
