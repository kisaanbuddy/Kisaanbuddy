"""Local empty-state preview using real Mandi routes and an isolated memory DB.

Run from backend: python -m tests.mandi_preview
No seeded prices, real accounts, refresh worker or production DB connections.
"""
from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.mandi_prices import router
from db.session import Base, get_db

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


def preview_db():
    with Session() as db:
        yield db


app = FastAPI(title="Isolated Mandi empty-state preview")
app.include_router(router, prefix="/api/mandi")
app.dependency_overrides[get_db] = preview_db


if __name__ == "__main__":
    # Read-only localhost adapter, so QA needs no additional server dependency.
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                response = client.get(self.path)
                self.send_response(response.status_code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(response.content)))
                self.end_headers()
                self.wfile.write(response.content)

        print("Isolated empty Mandi preview: http://127.0.0.1:8765", flush=True)
        HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
