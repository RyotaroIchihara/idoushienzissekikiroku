"""FastAPIアプリケーションのメインエントリーポイント"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import engine, Base
from app.routers import offices, supporters, clients, support_records, reports

# データベーステーブルを作成
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="障害福祉サービス実績記録管理システム",
    description="移動支援・行動援護の支援実績を記録・管理するAPI",
    version="1.0.0",
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# APIルーターを登録
app.include_router(offices.router, prefix="/api/offices", tags=["事業所"])
app.include_router(supporters.router, prefix="/api/supporters", tags=["支援者"])
app.include_router(clients.router, prefix="/api/clients", tags=["利用者"])
app.include_router(support_records.router, prefix="/api/support-records", tags=["支援記録"])
app.include_router(reports.router, prefix="/api/reports", tags=["レポート"])

# 静的ファイルを配信
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """フロントエンドのトップページを返す"""
    return FileResponse("static/index.html")


@app.get("/masters/{page}", include_in_schema=False)
async def masters_page(page: str):
    """マスタ管理画面を返す"""
    return FileResponse(f"static/masters/{page}")


@app.get("/records/{page}", include_in_schema=False)
async def records_page(page: str):
    """支援記録画面を返す"""
    return FileResponse(f"static/records/{page}")


@app.get("/reports/{page}", include_in_schema=False)
async def reports_page(page: str):
    """レポート画面を返す"""
    return FileResponse(f"static/reports/{page}")
