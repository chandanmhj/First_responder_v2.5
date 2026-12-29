"""Regression checks for V2.5 condition routing, directions and progress."""
from app.services.scenarios.composer import compose
from app.services.conversation.chat_service import _plan, ARRIVED_RE


def test_matches_across_views(client):
    for text, condition in (("chest pain", "heart_attack"), ("stroke", "stroke"), ("snake bite", "snake_bite"),
                            ("burns", "burns"), ("low blood sugar", "low_blood_sugar"),
                            ("baby is choking", "choking_infant"), ("I’m choking", "choking_self"),
                            ("unresponsive but breathing normally", "unresponsive_unknown_cause"),
                            ("fell from a bike", "road_bike_helmet"), ("bike crash and not breathing", "road_not_breathing_bike")):
        coords = {"lat": 12.92, "lon": 77.60}
        data = client.post("/api/chat", data={"message":text, **coords}).json()
        assert data["scenario"] and data["scenario"]["condition"] == condition, (text,data["scenario"])
        prompt = next(m for m in data["messages"] if m["type"] == "hospital_prompt")
        listing = client.get("/api/hospitals/nearby", params={"condition":condition, **coords}).json()
        assert prompt["hospital"]["name"] == listing["results"][0]["name"]
        assert prompt["maps_url"].startswith(listing["results"][0]["directions_url"])


def test_continue(client):
    start = client.post("/api/chat", data={"message":"my father has chest pain"}).json()
    sid = start["session_id"]
    for text, index in [("next", 1), ("done", 2), ("ok", 2), ("I called 108", 2), ("next step", 3)]:
        reply = client.post("/api/chat", data={"session_id":sid, "message":text}).json()
        assert reply["scenario"]["index"] == index
        assert start["incident_id"] == reply["incident_id"]
        assert "call 108" not in str(reply["messages"]).lower()


def test_handover_signal():
    assert ARRIVED_RE.fullmatch("The ambulance has arrived!")
    for text in ("Has the ambulance arrived?", "no help arrived", "if the ambulance arrived", "help arrived?"):
        assert not ARRIVED_RE.fullmatch(text)


def test_plans(store):
    for cid, cond in store.conditions.items():
        for loc in cond.valid_locations:
            for role, self_help in [("common",False), ("common",True), ("responder",False)]:
                raw = compose(store, cid, loc, role, self_help)
                cards, opening = _plan(raw, True)
                assert cards or not raw
                assert all(c["index"] == i and c["total"] == len(cards) for i,c in enumerate(cards))
                assert all("ask them to confirm" not in c["text"] for c in cards)
                if cid in {"heart_attack", "cardiac_arrest_adult", "cardiac_arrest_child_infant", "stroke"}:
                    assert opening
                    assert all("call 108" not in c["text"].lower() for c in cards), (cid,loc,role)
