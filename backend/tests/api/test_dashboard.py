def test_get_dashboard_returns_empty_sections_with_no_data(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    body = resp.json()
    assert body["today"] == []
    assert body["upcoming_meetings"] == []
    assert body["needs_reply"] == []
    assert body["agent_activity"] == []


def test_me_reports_demo_mode(client):
    resp = client.get("/me")
    assert resp.status_code == 200
    body = resp.json()
    assert body["demo_mode"] is True
    assert body["email"]
