from persmem3d.store import ProgressStore, ResultStore


def test_progress_store_round_trip(tmp_path):
    store = ProgressStore(tmp_path / "progress.json")
    assert store.load() == set()

    store.save(["b", "a", "a"])
    assert store.load() == {"a", "b"}


def test_result_store_round_trip(tmp_path):
    store = ResultStore(tmp_path / "results.json")
    value = {"b": {"value": 2}, "a": {"value": 1}}

    store.save(value)
    assert store.load() == value
