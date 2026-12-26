# LogicLens — プログラミング思考の見える化スタジオ

プログラミング初心者がつまずきやすい5つの定番ロジックを、**Python（FastAPI）のステップ実行トレースエンジン** と **React + TypeScript（Vite）のインタラクティブな視覚化UI** で学べるWebアプリです。

## 収録アルゴリズム（すべて「よくあるミス体験モード」付き）

1. **FizzBuzz** — `if / elif` の順番の罠（3の倍数を先に書くと15がFizzになるバグを可視化）
2. **バブルソート** — 二重ループ `i` / `j` の役割と「一時変数なしで上書き交換してしまうバグ」
3. **二分探索** — `left` / `mid` / `right` ポインタと `left = mid` による無限ループの罠
4. **再帰関数（階乗）** — コールスタックが積まれて折り返す動きと、ベースケース忘れによる `RecursionError`
5. **スタック（括弧チェック）** — LIFO構造で入れ子を検証＆「個数カウントだけではダメな理由」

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
