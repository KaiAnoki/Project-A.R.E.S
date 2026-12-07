from fastapi.testclient import TestClient

from app.core import memory
from app.db import schema
from app.main import app


def test_browser_assets_validation_and_persistent_tool_workflow(monkeypatch, tmp_path):
    """Catch template/static API incompatibility and lost chat-tool persistence."""
    monkeypatch.setattr(schema, "DB_PATH", tmp_path / "workflow.db")
    memory._invalidate_corpus_cache()
    with TestClient(app) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert '<html' in page.text.lower()
        assert client.get("/static/app.js").status_code == 200
        assert client.post("/chat", json={"message": "   "}).status_code == 422
        assert client.post("/chat", json={}).status_code == 422
        for message in ["remember Release reviews need a checklist", "add task Review the release checklist"]:
            response = client.post("/chat", json={"message": message})
            assert response.status_code == 200
            assert response.json()["mode"] == "tool"
    with TestClient(app) as client:
        recalled = client.post("/chat", json={"message": "recall release reviews"})
        tasks = client.post("/chat", json={"message": "list tasks"})
        assert "Release reviews need a checklist" in recalled.text
        assert "Review the release checklist" in tasks.text
