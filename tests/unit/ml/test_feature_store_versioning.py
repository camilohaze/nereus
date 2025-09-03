
from libs.ml.feature_store import define_feature, get_definitions
def test_feature_store_versioning(tmp_path, monkeypatch):
    import libs.ml.feature_store as fs
    monkeypatch.setattr(fs, "ROOT", tmp_path/"features")
    monkeypatch.setattr(fs, "DEFS", tmp_path/"features"/"definitions.json")
    (tmp_path/"features").mkdir(parents=True, exist_ok=True)
    src = {"path": str(tmp_path/"features"/"data.csv"), "columns":["a"], "format":"csv"}
    (tmp_path/"features"/"data.csv").write_text("a\n1\n2\n", encoding="utf-8")
    define_feature("speed_profile", src, version="2.1.0")
    defs = get_definitions()
    assert defs["speed_profile"]["version"]=="2.1.0"
    assert "checksum" in defs["speed_profile"]
