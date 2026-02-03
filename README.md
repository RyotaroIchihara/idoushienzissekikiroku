# 障害福祉サービス実績記録管理システム

障害福祉サービス（移動支援・行動援護）の支援実績を記録・管理し、月次報告書を生成するWebアプリケーションです。

## 機能

- **サービス実施記録表**: 個別の支援ごとに詳細を記録
- **月次報告書**: 各支援者ごとの月間支援実績の一覧と集計
- **マスタ管理**: 事業所・支援者・利用者の情報管理
- **Excelエクスポート**: 各種帳票のExcel出力

## 技術スタック

- **Backend**: FastAPI + Pydantic + SQLAlchemy
- **Database**: PostgreSQL
- **Frontend**: HTML + Tailwind CSS + Vanilla JavaScript
- **API Doc**: Swagger UI（自動生成）

## セットアップ

### Docker Composeを使用する場合（推奨）

このコマンドだけで、PostgreSQLとバックエンドが自動的に起動します。

```bash
# コンテナを起動（DB + バックエンドが自動起動）
docker-compose up -d

# アプリケーションにアクセス
# フロントエンド: http://localhost:8000
# API ドキュメント: http://localhost:8000/docs
```

### ローカル開発環境（バックエンドをDocker外で動かしたい場合）

デバッグやコード変更時のホットリロードを高速化したい場合は、DBだけDockerで起動し、バックエンドはローカルのPython環境で動かすことができます。

```bash
# PostgreSQLのみ起動（Docker）
docker-compose up -d db

# Python仮想環境を作成
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存パッケージをインストール
pip install -r requirements.txt

# 環境変数を設定
export DATABASE_URL="postgresql://shougai_user:shougai_pass@localhost:5433/shougai_db"

# アプリケーションを起動
uvicorn app.main:app --reload
```

## API ドキュメント

アプリケーション起動後、以下のURLでSwagger UIにアクセスできます：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## ディレクトリ構成

```
shougaizissekikiroku/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPIアプリケーション
│   │   ├── database.py          # DB接続設定
│   │   ├── models/              # SQLAlchemyモデル
│   │   ├── schemas/             # Pydanticスキーマ
│   │   ├── routers/             # APIルーター
│   │   └── services/            # ビジネスロジック
│   └── requirements.txt
├── frontend/
│   ├── index.html               # ダッシュボード
│   ├── masters/                 # マスタ管理画面
│   ├── records/                 # 支援記録画面
│   ├── reports/                 # レポート画面
│   ├── css/                     # スタイルシート
│   └── js/                      # JavaScript
├── docker-compose.yml
└── README.md
```
