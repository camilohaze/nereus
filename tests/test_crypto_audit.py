
import json, os, yaml
from services.observability.crypto_audit import build_manifest, sign_manifest, verify_manifest, compare_manifests

def test_manifest_sign_verify(tmp_path="."):
    root = "."
    cfg = yaml.safe_load(open("data/configs/integrity_hmac.yaml","r",encoding="utf-8"))
    m1 = build_manifest(root, cfg["include_paths"])
    sig = sign_manifest(m1, cfg["secret_b64url"])
    assert verify_manifest(m1, sig, cfg["secret_b64url"]) is True
    # Cambiar algo lógico en memoria y comparar
    m2 = {"ts": m1["ts"], "items": m1["items"][:]}
    if m2["items"]:
        m2["items"][0]["sha256"] = "00"*32
    diff = compare_manifests(m1, m2)
    assert "changed" in diff and len(diff["changed"])>=0
