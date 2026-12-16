# FashionTrash

> 便利なプラグインや小さなツール集（主に AI との共作）。

<p align="center">
  <a href="./README.md">English</a> ·
  <a href="./README.zh-CN.md">简体中文</a> ·
  <strong>日本語</strong> ·
  <a href="./README.ko.md">한국어</a>
</p>

---

## 注目プロジェクト：Antigravity モデルクォータ監視プラグイン（`model_quota_agy/`）

**Google Antigravity** 向けの軽量・完全ローカル動作のクォータ監視プラグイン 2 種です。公式 CLI コマンド `agy usage --json` のみを使用し、各モデルグループ（Gemini / Claude・GPT）の **5 時間上限**・**週間上限** の残量とリセットまでのカウントダウンをリアルタイム表示します。

> 詳細ガイド：[English](./model_quota_agy/README.md) · [简体中文](./model_quota_agy/README.zh-CN.md) · [**日本語**](./model_quota_agy/README.ja.md) · [한국어](./model_quota_agy/README.ko.md)

| プラグイン | パス | 形式 | おすすめ用途 |
| :--- | :--- | :--- | :--- |
| **Model Quota Panel** | [`model_quota_agy/model-quota-panel`](./model_quota_agy/model-quota-panel) | Antigravity ネイティブ MCP App（右サイドパネル `+`・左サイドバー） | Antigravity UI 内で全モデル残量を確認したい方（ライト/ダークテーマ自動追従、単一ファイル事前バンドル済みで `npm install` 不要） |
| **Model Quota Orb** | [`model_quota_agy/model-quota-orb`](./model_quota_agy/model-quota-orb) | デスクトップ最前面デュアルリング・フローティングオーブ + Skill | タブを切り替えずに一目で残量を確認したい方（ホバーで正確な `%` とリセット残時間を表示、クリックで全モデル詳細を展開） |

### クイックインストール

**前提条件**：公式 [Antigravity CLI（`agy` v1.5.22 以上）](https://antigravity.google/docs/getting-started) をインストール・サインインし、ターミナルで `agy usage --json` が正常に動作することを確認してください。

```bash
git clone https://github.com/Akomnenin/FashionTrash.git

# 案 1：Antigravity UI 内サイドパネル版をインストール（Node.js 18+ が必要）
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel

# 案 2：デスクトップ常駐フローティングオーブ版をインストール（Python 3.10+・Pillow が必要）
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

> **Git を使わない場合**：[GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) から各 `.zip` をダウンロードし、`~/.gemini/config/plugins/`（Windows は `%USERPROFILE%\.gemini\config\plugins\`）に展開するだけで自動認識されます。

### プライバシーと安全性
- **100% ローカル実行**。認証情報や使用量を外部サーバーへ送信しません。
- 公式コマンド `agy usage --json` のみを使用し、非公開ポート探索やトークン抽出は一切行いません。
- 両プラグインとも公式検証 `agy plugin validate --strict` をエラー 0・警告 0 で通過しています。
