from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_list_algorithms():
    res = client.get("/api/algorithms")
    assert res.status_code == 200
    algos = res.json()
    assert len(algos) == 5
    ids = [a["id"] for a in algos]
    assert ids == [
        "fizzbuzz",
        "bubble_sort",
        "binary_search",
        "recursion_factorial",
        "bracket_stack",
    ]


def test_fizzbuzz_correct_and_buggy():
    res_ok = client.post("/api/simulate", json={"algorithm_id": "fizzbuzz", "params": {"n": 15}, "buggy_mode": False})
    assert res_ok.status_code == 200
    data_ok = res_ok.json()
    assert data_ok["stats"]["fizzbuzz_count"] == 1
    assert data_ok["stats"]["bug_hits"] == 0

    res_bug = client.post("/api/simulate", json={"algorithm_id": "fizzbuzz", "params": {"n": 15}, "buggy_mode": True})
    assert res_bug.status_code == 200
    data_bug = res_bug.json()
    assert data_bug["stats"]["fizzbuzz_count"] == 0
    assert data_bug["stats"]["bug_hits"] == 1


def test_bubble_sort_correct_and_buggy():
    res_ok = client.post("/api/simulate", json={"algorithm_id": "bubble_sort", "params": {"array": [5, 3, 8, 4, 2]}, "buggy_mode": False})
    assert res_ok.status_code == 200
    assert res_ok.json()["stats"]["is_sorted_correctly"] is True

    res_bug = client.post("/api/simulate", json={"algorithm_id": "bubble_sort", "params": {"array": [5, 3, 8, 4, 2]}, "buggy_mode": True})
    assert res_bug.status_code == 200
    assert res_bug.json()["stats"]["is_sorted_correctly"] is False


def test_binary_search_correct_and_buggy():
    res_ok = client.post(
        "/api/simulate",
        json={"algorithm_id": "binary_search", "params": {"array": [2, 5, 8, 12, 16, 23, 38], "target": 23}, "buggy_mode": False},
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["stats"]["found_index"] == 5

    res_bug = client.post(
        "/api/simulate",
        json={"algorithm_id": "binary_search", "params": {"array": [2, 5, 8, 12, 16, 23, 38], "target": 39}, "buggy_mode": True},
    )
    assert res_bug.status_code == 200
    assert res_bug.json()["stats"]["infinite_loop"] is True


def test_recursion_factorial_correct_and_buggy():
    res_ok = client.post("/api/simulate", json={"algorithm_id": "recursion_factorial", "params": {"n": 4}, "buggy_mode": False})
    assert res_ok.status_code == 200
    assert res_ok.json()["stats"]["final_result"] == 24

    res_bug = client.post("/api/simulate", json={"algorithm_id": "recursion_factorial", "params": {"n": 4}, "buggy_mode": True})
    assert res_bug.status_code == 200
    assert res_bug.json()["stats"]["overflow"] is True


def test_bracket_stack_correct_and_buggy():
    res_ok = client.post("/api/simulate", json={"algorithm_id": "bracket_stack", "params": {"expression": "({[]})"}, "buggy_mode": False})
    assert res_ok.status_code == 200
    assert res_ok.json()["stats"]["is_valid"] is True

    res_bad = client.post("/api/simulate", json={"algorithm_id": "bracket_stack", "params": {"expression": "([)]"}, "buggy_mode": False})
    assert res_bad.status_code == 200
    assert res_bad.json()["stats"]["is_valid"] is False

    res_bug = client.post("/api/simulate", json={"algorithm_id": "bracket_stack", "params": {"expression": "([)]"}, "buggy_mode": True})
    assert res_bug.status_code == 200
    assert res_bug.json()["stats"]["is_valid"] is True
    assert res_bug.json()["stats"]["ground_truth"] is False
