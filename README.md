# LogicLens — みてわかる！プログラムの頭の中

プログラミングを知らない人でも「こういう概念があるんだ」「普段使っているアプリの裏側ってこんな動きをしてるんだ」と視覚的に楽しめる、**ステップ実行ビジュアライザーWebアプリ**です。

**本番公開URL**: https://logic-lens-three.vercel.app

---

## 収録アルゴリズム（全5テーマ・すべて「失敗実験モード」付き）

初期表示ではコードや専門用語を抑え、「正式名称・一言定義・日常のたとえ話・実生活での使い道・アニメーション」を主役にしています。右上の **「実際のPythonコードものぞく」** ボタンから、実行行ハイライトと変数ウォッチをいつでも展開できます。

| # | アルゴリズム名 | 分類 | 正しい動きで学べること | 失敗実験モードで体験できること |
| :-: | :--- | :--- | :--- | :--- |
| 1 | 🚧 **FizzBuzz（フィズバズ）** | 条件分岐（`if / elif`） | 上から順に条件を評価するルールと剰余 | `3の倍数` を先に書いて `15` が `Fizz` になる罠 |
| 2 | 🫧 **バブルソート** | 並び替え（ソート） | 二重ループ（`i` / `j`）と右端から確定していく様子 | 一時変数なしで上書き代入し、元の値が消失する罠 |
| 3 | 🔍 **二分探索（にぶんたんさく）** | 高速検索（探索） | `left` / `mid` / `right` で候補を半分ずつ削る高速性 | `left = mid`（`+1`忘れ）による無限ループ検知 |
| 4 | 🪆 **再帰関数（さいきかんすう）** | 関数の自己呼び出し | コールスタックの往路（積み上げ）と復路（戻り計算） | ベースケース忘れによるスタックオーバーフロー |
| 5 | 🍽️ **スタック（Stack）** | データ構造（LIFO） | 後入れ先出しで括弧の入れ子構造を検証する仕組み | 開閉の「個数」だけ数えて `([)]` に騙される罠 |

---

## システムアーキテクチャ

データベースを持たない **ステートレスなモノレポ構成**（`frontend/` + `backend/`）を採用し、本番環境では **Vercel Services (Beta)** を使って単一ドメイン配下にフロントエンドと Python API を統合デプロイしています。

```mermaid
flowchart LR
    Browser["ブラウザ (PC / スマホ)"]

    subgraph Vercel["Vercel (logic-lens-three.vercel.app)"]
        Router["Top-level Rewrites (vercel.json)"]
        FE["frontend サービス<br/>React + TypeScript (Vite 静的配信)"]
        BE["backend サービス<br/>Python FastAPI (Serverless Function)"]
    end

    Browser -->|"GET / (画面・アセット)"| Router
    Browser -->|"GET /api/algorithms<br/>POST /api/simulate"| Router
    Router -->|"/api/(.*)"| BE
    Router -->|"/(.*)"| FE
```

* **ローカル開発時**: `frontend/vite.config.ts` のプロキシ設定により `/api/*` を `http://127.0.0.1:8000`（Uvicorn）へ転送するため、フロントエンドコードは本番・開発ともに相対パス `/api` だけを意識すれば動作します。
* **本番デプロイ時**: `vercel.json` の `services` 定義により、`frontend`（Vite ビルド成果物）と `backend`（FastAPI `main:app`）が独立してビルドされ、同一デプロイとしてアトミックに公開されます。

---

## 設計のポイント

### 1. バックエンド駆動の「スナップショット・トレース設計」
アルゴリズムの実行ロジックはフロントエンドに持たせず、**Python バックエンド側で全ステップのスナップショット（`list[TraceStep]`）を一括生成して返す設計**にしています。

* **メリット**:
  * シークバーによる任意のコマへのジャンプ、1ステップ戻る、再生速度変更（ゆっくり〜超はやい）がフロントエンド側でラグなく即座に行える
  * 実際の Python コードと同一言語（Python）でトレースを生成できるため、コード行番号・変数変化・バグ再現の整合性を保ちやすい
  * 入力値のバリデーション（配列長や上限値のサニタイズ、無限ループ・再帰上限の安全な強制停止）をサーバー側で一元管理できる

### 2. 共通インターフェースとプラグイン可能なアルゴリズム登録
各アルゴリズムは `backend/algorithms/<name>.py` に独立モジュールとして配置し、以下の2つをエクスポートして `backend/algorithms/__init__.py` の `REGISTRY` に登録するだけで API へ自動公開されます。

* `META: AlgorithmMeta` — 正式名称、分類、たとえ話、実生活での活用例、正しいコード／バグ版コード、デフォルト入力値
* `simulate(params, buggy_mode) -> (steps, stats, clean_params)` — 全ステップの `TraceStep` 配列と統計値を生成

### 3. `TraceStep` データモデル
1コマごとにフロントエンドが必要とする情報を1つの構造体（`backend/models.py`）にまとめています。

* `line`: 実行中の Python コード行番号（1-indexed）
* `phase`: 状態種別（`init` / `loop` / `check` / `match` / `swap` / `push` / `return` / `bug` / `done` 等）
* `title` / `explanation`: 一般向けのかみ砕いた見出しと解説文
* `expression` / `friendly_expr` / `expression_result`: コード表記の条件式、日本語に言い換えた質問文、真偽値
* `variables` / `changed_vars`: 現在の変数スナップショットと、直前ステップから変化した変数名リスト
* `visual`: 各ビジュアライザー専用の描画データ（比較中インデックス、スタック配列、条件ゲート状態など）

---

## 技術スタック・使用ライブラリ

### Backend（`backend/`）
| ライブラリ / 技術 | バージョン | 役割・選定理由 |
| :--- | :--- | :--- |
| **Python** | 3.12 | トレースエンジン本体（表示コードと実行言語を統一） |
| **FastAPI** | `0.115.6` | 軽量かつ高速な ASGI Web フレームワーク。Vercel Python Runtime でゼロ設定動作 |
| **Pydantic** | `2.10.4` | リクエスト／レスポンスおよび `AlgorithmMeta` / `TraceStep` の厳密な型バリデーション |
| **Uvicorn** | `0.34.0` (`standard`) | ローカル開発用の ASGI サーバー |
| **pytest** | `8.3.4` | バックエンドAPI・全アルゴリズム（正常系／バグ再現系）の自動テスト |
| **httpx** | `0.28.1` | FastAPI `TestClient` 実行用の HTTP クライアント |

### Frontend（`frontend/`）
| ライブラリ / 技術 | バージョン | 役割・選定理由 |
| :--- | :--- | :--- |
| **React** | `^18.3.1` | コンポーネントベースのUI構築・再生タイマーやステップ状態管理 |
| **TypeScript** | `~5.6.2` | `strict: true` による API レスポンスおよびコンポーネント Props の型安全性確保 |
| **Vite** | `^6.0.5` | 高速な開発サーバー（`/api` プロキシ含む）と軽量プロダクションビルド |
| **lucide-react** | `^0.469.0` | 再生コントロール・モード切替・解説カード用の統一された軽量SVGアイコン |
| **Vanilla CSS** | — | CSS 変数によるデザインシステム構築・アニメーション・モバイルレスポンシブ対応（外部CSSフレームワーク非依存で軽量バンドルを維持） |

### Deploy / Infrastructure
| サービス / 設定 | 役割 |
| :--- | :--- |
| **Vercel Services (Beta)** | `vercel.json` で Vite フロントエンドと FastAPI バックエンドを1プロジェクトに統合ホスティング |
| **Vercel CLI** | `vercel deploy --prod` による本番デプロイおよびログ確認 |

---

## ディレクトリ構成

```text
.
├── vercel.json                       # Vercel Services（frontend / backend）とルーティング定義
├── .vercelignore                     # デプロイ時の除外対象（.venv / node_modules 等）
├── start.ps1                         # Windows向けワンコマンド起動スクリプト
├── backend/
│   ├── main.py                       # FastAPI エントリポイント（/api/health, /api/algorithms, /api/simulate）
│   ├── models.py                     # Pydantic スキーマ定義（AlgorithmMeta, TraceStep 等）
│   ├── requirements.txt              # Python 依存パッケージ
│   ├── test_api.py                   # pytest によるAPI統合テスト（全7件）
│   └── algorithms/
│       ├── __init__.py               # アルゴリズムレジストリ（REGISTRY / ORDERED_IDS）
│       ├── fizzbuzz.py               # FizzBuzz トレース生成
│       ├── bubble_sort.py            # バブルソート トレース生成
│       ├── binary_search.py          # 二分探索 トレース生成
│       ├── recursion_factorial.py    # 再帰（階乗）トレース生成
│       └── bracket_stack.py          # スタック（括弧チェック）トレース生成
└── frontend/
    ├── vite.config.ts                # Vite 設定（ローカル開発時の /api -> :8000 プロキシ）
    ├── package.json                  # Node 依存パッケージ・ビルドスクリプト
    └── src/
        ├── App.tsx                   # 全体レイアウト・再生制御・キーボード操作・コードパネル切替
        ├── api.ts                    # バックエンドAPIクライアント
        ├── types.ts                  # バックエンドモデルと対応する TypeScript 型定義
        ├── index.css                 # デザインシステム・アニメーション・スマホ対応CSS
        └── components/
            ├── CodeViewer.tsx        # Python 実行行ハイライト表示
            ├── VariableWatch.tsx     # 変化ハイライト付き変数ウォッチ＆実行ログ
            ├── PlaybackControls.tsx  # 再生・コマ送り・速度切替・シークバー
            ├── InputPanel.tsx        # 入力カスタマイズ＆プリセット実験パネル
            └── visualizers/          # 各アルゴリズム専用の視覚化コンポーネント群
                ├── FizzBuzzVisualizer.tsx
                ├── BubbleSortVisualizer.tsx
                ├── BinarySearchVisualizer.tsx
                ├── RecursionVisualizer.tsx
                └── BracketStackVisualizer.tsx
```

---

## API 仕様

| メソッド | エンドポイント | 説明 |
| :--- | :--- | :--- |
| `GET` | `/api/health` | ヘルスチェック（`{"status": "ok"}`） |
| `GET` | `/api/algorithms` | 登録済み全アルゴリズムのメタ情報（`AlgorithmMeta[]`）を返却 |
| `POST` | `/api/simulate` | 指定アルゴリズム・入力値・`buggy_mode` に基づき全ステップのトレース（`SimulateResponse`）を生成 |

**`POST /api/simulate` リクエスト例**:
```json
{
  "algorithm_id": "bubble_sort",
  "params": { "array": [5, 3, 8, 4, 2] },
  "buggy_mode": false
}
```

---

## ローカル開発・テスト・デプロイ

### 初回セットアップ

```powershell
# 1. Backend (Python 3.12+)
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt

# 2. Frontend (Node.js 20+)
cd frontend
npm.cmd install
```

### ローカル起動

```powershell
# かんたん起動（Windows PowerShell：Backend :8000 と Frontend :5173 を同時起動）
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

個別に起動する場合:
```powershell
# Terminal 1: Backend
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm.cmd run dev
```
起動後、`http://localhost:5173` でアクセスできます。

### テストとビルド検証

```powershell
# Backend 単体・APIテスト
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend 型チェック (tsc -b) & プロダクションビルド
cd frontend
npm.cmd run build
```

### Vercel 本番デプロイ

```powershell
vercel deploy --prod
```
