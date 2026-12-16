# Antigravity モデルクォータ監視プラグイン集（`model_quota_agy`）

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <strong>日本語</strong> ·
  <a href="./README.ko.md">한국어</a>
</p>

**Google Antigravity** のモデルクォータ（**5 時間上限**・**週間上限**）とリセットまでのカウントダウンをリアルタイムで表示する、完全ローカル動作の 2 種類のプラグインです。データ取得には公式コマンド `agy usage --json` のみを使用します。

---

## 1. プラグインの比較と選び方

| 項目 | `model-quota-panel`（UI 内蔵パネル版） | `model-quota-orb`（デスクトップ浮動オーブ版） |
| :--- | :--- | :--- |
| **表示場所** | Antigravity UI 内（右サイドパネル `+`・左サイドバー） | デスクトップ最前面の好きな位置（左下などに配置可能） |
| **ビジュアル** | KPI カード + グループ別プログレスバー（テーマ自動同期） | 4 倍アンチエイリアス二重リング（外輪：5 時間、内輪：週間） |
| **操作** | パネル内で手動更新・低頻度自動更新を切替 | **ホバー**で正確な `%` と 1 秒刻み残時間表示、**左クリック**で全モデル展開、**右クリック**でメニュー |
| **動作要件** | Node.js 18+（単一ファイル同梱済み、`npm install` 不要） | Python 3.10+（`tkinter`）および `Pillow` |
| **公式 CLI 要件** | `agy` v1.5.22 以上（`agy usage --json`） | `agy` v1.5.22 以上（`agy usage --json`） |

---

## 2. インストールと使い方

### ステップ 0：公式 `agy` CLI の導入とログイン（共通前提）

- **Windows（PowerShell）**：
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```
- **macOS / Linux**：
  ```bash
  curl -fsSL https://antigravity.google/cli/install.sh | bash
  ```

新しいターミナルを開いて `agy` でサインインし、次が成功することを確認してください：
```bash
agy usage --json
```
> ※ `agy usage` はアカウントプラン向け機能です（純粋な Gemini API キー運用時は利用不可）。

### 方法 A：`model-quota-panel`（Antigravity UI 内サイドパネル版）

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel
```

- **Git なし**：[GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) から `model-quota-panel-v1.0.0.zip` をダウンロードし、`model-quota-panel` フォルダを `~/.gemini/config/plugins/`（Windows は `%USERPROFILE%\.gemini\config\plugins\`）へ展開します。
- **開き方**：右サイドパネル上部の **`+`** → **Model Quota**、または左サイドバーの **Model Quota** をクリックします。

### 方法 B：`model-quota-orb`（デスクトップ常駐フローティングオーブ版）

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

- **Git なし**：[GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) から `model-quota-orb-v1.0.0.zip` を取得し、`pip install Pillow` のうえ `~/.gemini/config/plugins/model-quota-orb/` に配置するか、`python scripts/launch_widget.py` を直接実行します。
- **操作方法**：
  - Antigravity で「Model Quota Orb を起動して」と依頼（または `python scripts/launch_widget.py` を実行）。
  - **ドラッグ**：任意の場所へ移動（座標を自動保存）。
  - **ホバー**：小数第 1 位までの正確な残量 `%` と毎秒更新のリセット残時間を表示。
  - **左クリック**：全モデルグループの詳細パネルを展開（表示対象グループの切替・手動更新・自動更新間隔 `OFF / 2分 / 5分 / 10分`）。
  - **右クリック**：コンテキストメニュー（即時更新 / 主表示グループ切替 / 最前面固定 / 終了）。

---

## 3. 検証コマンドとトラブルシューティング

```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-panel --strict
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-orb --strict
```

- **`agy` パス指定**：標準外にインストールしている場合は環境変数 `AGY_BIN` で実行ファイルパスを指定できます。
- **通信頻度**：カウントダウンはローカルで毎秒更新され、追加通信を行いません。自動更新はデフォルトの 5 分間隔を推奨します。
