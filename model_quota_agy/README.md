# Antigravity Model Quota Plugins (`model_quota_agy`)

<p align="center">
  <strong>English</strong> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.ko.md">한국어</a>
</p>

Two independent, 100% local plugins for **Google Antigravity** to track your real-time **5-hour** and **weekly** model quotas and reset countdowns via the official `agy usage --json` CLI command.

---

## 1. Choose Your Plugin

| Feature | `model-quota-panel` (In-UI MCP App) | `model-quota-orb` (Desktop Floating Orb) |
| :--- | :--- | :--- |
| **Where it lives** | Inside Antigravity UI (Right Side Pane `+` tab & Left Sidebar) | Floating always-on-top orb on your desktop (draggable anywhere, e.g., bottom-left corner) |
| **At-a-glance graphic** | KPI cards + per-group progress bars | 4× anti-aliased dual-ring orb (outer = 5h limit, inner = weekly limit) |
| **Hover / Click** | Interactive dashboard with light/dark theme sync | Hover = exact 1-decimal `%` + live 1s countdown; Click = expand all models; Right-click = menu |
| **Runtime requirement** | Node.js 18+ (zero `npm install`, pre-bundled) | Python 3.10+ with `tkinter` & `Pillow` |
| **Official CLI dependency** | `agy` v1.5.22+ (`agy usage --json`) | `agy` v1.5.22+ (`agy usage --json`) |

---

## 2. Step-by-Step Installation

### Step 0: Install & Sign In to `agy` CLI (Required for Both)

- **Windows (PowerShell)**:
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```
- **macOS / Linux**:
  ```bash
  curl -fsSL https://antigravity.google/cli/install.sh | bash
  ```

Open a new terminal, sign in by running `agy`, and verify:
```bash
agy usage --json
```
*(Note: `agy usage` works with Google account sign-in plans and is unavailable for raw Gemini API key mode.)*

### Option A: Install `model-quota-panel` (In-UI Side Pane & Sidebar)

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel
```

- **Manual alternative (no Git)**: Download `model-quota-panel-v1.0.0.zip` from [Releases](https://github.com/Akomnenin/FashionTrash/releases) and extract the `model-quota-panel` folder into `~/.gemini/config/plugins/` (Windows: `%USERPROFILE%\.gemini\config\plugins\`).
- **How to open**: Click **`+`** at the top of the right auxiliary pane → **Model Quota**, or click **Model Quota** in the left sidebar.

### Option B: Install `model-quota-orb` (Desktop Always-on-Top Floating Orb)

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

- **Manual alternative (no Git)**: Download `model-quota-orb-v1.0.0.zip` from [Releases](https://github.com/Akomnenin/FashionTrash/releases), install `Pillow` (`pip install Pillow`), and either extract into `~/.gemini/config/plugins/model-quota-orb/` or run `python scripts/launch_widget.py` directly.
- **How to use**:
  - Ask Antigravity *"Launch the floating Model Quota Orb widget"* (or run `python scripts/launch_widget.py`).
  - **Drag** with left mouse button to place it (position is saved automatically).
  - **Hover** to inspect exact remaining `%` and live ticking reset countdown.
  - **Left-click** to expand all model groups, switch pinned model group, adjust auto-refresh (`Off / 2m / 5m / 10m`, default `5m`), or refresh immediately.
  - **Right-click** for quick menu (Refresh / Pin Group / Always on Top / Exit).

---

## 3. Remote Verification & Troubleshooting

Validate either plugin directly from GitHub before installing:
```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-panel --strict
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-orb --strict
```

- **Custom `agy` path**: Set environment variable `AGY_BIN=/path/to/agy` if `agy` is installed in a non-standard directory.
- **Refresh etiquette**: Countdowns tick locally every second with zero network calls. Keep auto-refresh gentle (`5m` default) to stay friendly to rate limits.
