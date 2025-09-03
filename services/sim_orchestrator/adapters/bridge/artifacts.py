
import pathlib, json, time, zipfile, hashlib, os, io, hmac, base64, secrets
from .settings import SETTINGS
from .metrics import add_artifacts_bytes
import os
try:
    import boto3
except Exception:
    boto3=None
try:
    import zstandard as zstd
except Exception:
    zstd = None
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:
    AESGCM = None

def _hmac_sign(data: bytes, key: str) -> str:
    import hmac, hashlib
    return hmac.new(key.encode('utf-8'), data, hashlib.sha256).hexdigest()

class ArtifactStore:
    def __init__(self, base_dir: str, compress: bool=True):
        self.base = pathlib.Path(base_dir); self.base.mkdir(parents=True, exist_ok=True)
        self.compress = compress
        self.sign_key = os.getenv("ARTIFACT_SIGN_SECRET")
        self.compress_format = os.getenv("ARTIFACT_COMPRESS_FORMAT","zip").lower()
        self.encrypt_key = os.getenv("ARTIFACT_ENCRYPT_SECRET")  # hex 32 bytes
        self.presign_secret = os.getenv("ARTIFACT_PRESIGN_SECRET","presign-default")
        self.presign_ttl = int(os.getenv("ARTIFACT_PRESIGN_TTL","300"))
    def job_dir(self, job_id: str) -> str:
        p=self.base / job_id; p.mkdir(parents=True, exist_ok=True); return str(p)
    def list(self, job_id: str):
        p=self.base / job_id
        if not p.exists(): return []
        return sorted([str(x.name) for x in p.iterdir() if x.is_file()])
    def _manifest(self, job_id: str):
        p=self.base / job_id; man = {"files": [], "sha256": {}}
        total_bytes = 0
        for f in p.iterdir():
            if f.is_file():
                man["files"].append(f.name)
                data = f.read_bytes()
            man["sha256"][f.name] = hashlib.sha256(data).hexdigest()
            total_bytes += len(data)
        (p/"manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
        if self.sign_key:
            sig = _hmac_sign((p/"manifest.json").read_bytes(), self.sign_key)
            (p/"manifest.sig").write_text(sig, encoding="utf-8")
        add_artifacts_bytes(total_bytes)
        return man
    def _encrypt_file(self, path: pathlib.Path):
        if not self.encrypt_key or AESGCM is None: return
        key = bytes.fromhex(self.encrypt_key)
        aes = AESGCM(key)
        nonce = secrets.token_bytes(12)
        data = path.read_bytes()
        enc = aes.encrypt(nonce, data, None)
        path.write_bytes(nonce+enc)
    def finalize(self, job_id: str):
        p=self.base / job_id
        for f in p.iterdir():
            if f.is_file() and not f.name.endswith((".zip",".zst",".sig")) and f.name != "manifest.json":
                self._encrypt_file(f)
        self._manifest(job_id)
        zpath = None
        if self.compress and self.compress_format!="none":
            if self.compress_format=="zip" or zstd is None and self.compress_format=="zstd":
                zpath = p.with_suffix(".zip")
                with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                    for f in p.iterdir():
                        if f.is_file(): z.write(f, f.name)
            elif self.compress_format=="zstd" and zstd is not None:
                zpath = p.with_suffix(".tar.zst")
                import tarfile, io
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w") as tar:
                    for f in p.iterdir():
                        if f.is_file(): tar.add(f, arcname=f.name)
                cctx = zstd.ZstdCompressor(level=10)
                (p.with_suffix(".tar.zst")).write_bytes(cctx.compress(buf.getvalue()))
        return str(zpath) if zpath else None
    def presign(self, job_id: str, filename: str, now: int | None = None) -> str:
        now = now or int(time.time())
        exp = now + self.presign_ttl
        data = f"{job_id}:{filename}:{exp}".encode("utf-8")
        sig = hmac.new(self.presign_secret.encode("utf-8"), data, hashlib.sha256).hexdigest()
        token = base64.urlsafe_b64encode(f"{exp}.{sig}".encode("utf-8")).decode("utf-8")
        return token
    def verify_presign(self, job_id: str, filename: str, token: str) -> bool:
        try:
            raw = base64.urlsafe_b64decode(token.encode("utf-8")).decode("utf-8")
            exp_s, sig = raw.split(".",1); exp = int(exp_s)
        except Exception:
            return False
        if int(time.time()) > exp: return False
        data = f"{job_id}:{filename}:{exp}".encode("utf-8")
        vsig = hmac.new(self.presign_secret.encode("utf-8"), data, hashlib.sha256).hexdigest()
        return hmac.compare_digest(vsig, sig)

def write_route_preview(dirpath: str, waypoints):
    import json, pathlib
    coords = [[wp.y_nm, wp.x_nm] for wp in waypoints]
    obj = {"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"LineString","coordinates":[[lon,lat] for (lat,lon) in coords]}}]}
    p=pathlib.Path(dirpath)/"route_preview.geojson"; p.write_text(json.dumps(obj), encoding="utf-8"); return str(p)


class S3ArtifactStore(ArtifactStore):
    def __init__(self, base_dir: str, compress: bool=True):
        super().__init__(base_dir, compress)
        self.s3_bucket = os.getenv("S3_BUCKET")
        self.s3_prefix = os.getenv("S3_PREFIX","artifacts/")
        self.s3 = boto3.client("s3") if boto3 else None

    def upload_dir(self, job_id: str):
        if not self.s3 or not self.s3_bucket: return
        p = pathlib.Path(self.job_dir(job_id))
        for f in p.iterdir():
            if f.is_file():
                key = f"{self.s3_prefix}{job_id}/{f.name}"
                self.s3.upload_file(str(f), self.s3_bucket, key)

    def finalize(self, job_id: str):
        z = super().finalize(job_id)
        self.upload_dir(job_id)
        return z

    def presign(self, job_id: str, filename: str, now: int | None = None) -> str:
        # keep local presign for compatibility; S3 presign occurs on download
        return super().presign(job_id, filename, now)

    def s3_url(self, job_id: str, filename: str, expires=300):
        if not self.s3 or not self.s3_bucket: return None
        key = f"{self.s3_prefix}{job_id}/{filename}"
        return self.s3.generate_presigned_url('get_object', Params={'Bucket': self.s3_bucket, 'Key': key}, ExpiresIn=expires)
