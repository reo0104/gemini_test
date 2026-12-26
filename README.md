# LogicLens — みてわかる！プログラムの頭の中

プログラミングを知らない人でも「こういう概念があるんだ！」「普段のアプリの裏側ってこんな動きをしてるんだ！」と眺めて楽しめる、体験展示スタイルのWebアプリです（**Python / FastAPI** × **React / TypeScript**）。

## 収録した5つの体験テーマ（すべて「わざと失敗してみる実験」付き）

1. **🚧 関所チェックの順番ゲーム（FizzBuzz）** — ルールの順番を変えるだけで15番さんが手前で捕まるふしぎ
2. **🫧 背の順ならびかえ（バブルソート）** — となり同士の背くらべだけで全部キレイに整列！
3. **🔍 半分ずつ消すスピード数当て（二分探索）** — 辞書をど真ん中から開く超高速な探し方
4. **🪆 マトリョーシカお願いリレー（再帰）** — ちょっと小さい自分に仕事を頼むリレー計算
5. **🍽️ お皿タワーでカッコ合わせ（スタック）** — 最後に置いたものから取るルールでねじれを見抜く

※ 初期表示はコードや専門用語を省いた「ビジュアル＆たとえ話」主役の画面ですが、右上の「実際のPythonコードものぞく」ボタンからいつでも実行行ハイライトと変数ウォッチを展開できます。

## 起動方法

### かんたん起動（Windows PowerShell）

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

### 個別に起動する場合

#### 1. Python バックエンド (FastAPI)

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

### 2. React + TypeScript フロントエンド (Vite)

```powershell
cd frontend
npm.cmd run dev
```

ブラウザで `http://localhost:5173` を開くと利用できます。
