from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect, Query, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy import create_engine, Integer, String, Float, DateTime, func
from sqlalchemy.orm import sessionmaker, declarative_base, Mapped, mapped_column, Session
import os, json, anyio

# --- Config ---
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://db_user:db_password@db:port/db")
INGEST_API_KEY = os.getenv("INGEST_API_KEY", "devkey123")

# --- DB (sync SQLAlchemy) ---
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    future=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Metric(Base):
    __tablename__ = "metrics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    device_id: Mapped[str] = mapped_column(String(64), index=True)
    metric: Mapped[str] = mapped_column(String(64), index=True)
    value: Mapped[float] = mapped_column(Float)
    norm: Mapped[float] = mapped_column(Float, nullable=True)
    ts: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

Base.metadata.create_all(bind=engine)

# --- App ---
app = FastAPI(title="ESP32 IoT POC API (Docker/Postgres)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class IngestBody(BaseModel):
    device_id: str
    metric: str
    value: float
    norm: Optional[float] = None

# --- WS manager ---
class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []
    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)
    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)
    async def broadcast(self, message: str):
        survivors = []
        for ws in self.active:
            try:
                await ws.send_text(message)
                survivors.append(ws)
            except WebSocketDisconnect:
                pass
            except Exception:
                pass
        self.active = survivors

manager = ConnectionManager()

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.post("/ingest")
def ingest(
    body: IngestBody,
    x_api_key: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    if x_api_key != INGEST_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    row = Metric(device_id=body.device_id, metric=body.metric, value=body.value, norm=body.norm)
    db.add(row)
    db.commit()
    db.refresh(row)

    payload = {
        "id": row.id,
        "device_id": row.device_id,
        "metric": row.metric,
        "value": row.value,
        "norm": row.norm,
        "ts": row.ts.isoformat() if row.ts else None,
    }
    # schedule WS broadcast onto the running event loop (safe from sync endpoint)
    anyio.from_thread.run(manager.broadcast, json.dumps(payload))
    return {"status": "ok", "id": row.id}

@app.get("/metrics/latest")
def latest(metric: str = Query(...), limit: int = Query(200), db: Session = Depends(get_db)):
    q = db.query(Metric).filter(Metric.metric == metric).order_by(Metric.id.desc()).limit(limit)
    rows = list(reversed(q.all()))
    return [
        {
            "id": r.id,
            "device_id": r.device_id,
            "metric": r.metric,
            "value": r.value,
            "norm": r.norm,
            "ts": r.ts.isoformat() if r.ts else None,
        }
        for r in rows
    ]

@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # keepalive
    except Exception:
        pass
    finally:
        manager.disconnect(websocket)
