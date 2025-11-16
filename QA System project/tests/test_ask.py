from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_ask_structure():
    # If startup fails (e.g. no external API), we still accept 503.
    response = client.get("/ask", params={"question": "What is Layla doing in London?"})
    assert response.status_code in (200, 503)
    if response.status_code == 200:
        data = response.json()
        assert "answer" in data
        assert isinstance(data["answer"], str)
