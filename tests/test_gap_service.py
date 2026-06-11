from backend.services.gap_service import GapService

def test_analyze_identifies_weak_topics():
    svc = GapService()
    results = [
        {"topic": "Math", "score": 0.4},
        {"topic": "Science", "score": 0.9},
        {"topic": "History", "score": 0.3},
    ]
    gaps = svc.analyze(results)
    assert "Math" in gaps["weak_topics"]
    assert "History" in gaps["weak_topics"]
    assert "Science" not in gaps["weak_topics"]
    assert "Science" in gaps["strong_topics"]

def test_analyze_all_strong():
    svc = GapService()
    results = [{"topic": "Physics", "score": 0.95}]
    gaps = svc.analyze(results)
    assert gaps["weak_count"] == 0
    assert gaps["total"] == 1
