from services.observability.selfcheck import snapshot as _self_snapshot

import os, time
import httpx
from .logging_setup import setup_logging
log = setup_logging()

class CircuitBreakerHTTP:
    def __init__(self, base_url: str, api_key: str|None, timeout=5.0):
        self.base=base_url.rstrip("/"); self.api_key=api_key; self.timeout=timeout
        self.fail=0; self.open_until=0.0
        cert_path = os.getenv("TLS_CLIENT_CERT"); key_path = os.getenv("TLS_CLIENT_KEY")
        ca_path   = os.getenv("TLS_CA_CERT")
        self.cert = (cert_path, key_path) if cert_path and key_path else None
        self.verify = ca_path if ca_path else True
    def _headers(self, extra=None):
        h={"X-API-Key": self.api_key} if self.api_key else {}
        if extra: h.update(extra)
        return h
    def _client(self):
        return httpx.Client(timeout=self.timeout, verify=self.verify, cert=self.cert)
    def _call(self, method: str, path: str, **kw):
        now = time.time()
        if now < self.open_until: raise RuntimeError("circuit open")
        try:
            with self._client() as c:
                r = c.request(method, f"{self.base}{path}", headers=self._headers(kw.pop("headers",None)), **kw)
                r.raise_for_status()
                self.fail=0; return r
        except Exception as e:
            self.fail+=1
            self.open_until = now + min(60, 2**self.fail)
            log.warning("backend_call_failed", extra={"failures": self.fail, "err": str(e)})
            raise
    def health(*args, **kwargs):
        """Health unificado: delega a selfcheck.snapshot()"""
        try:
            return _self_snapshot()
        except Exception:
            return {"ok": False, "reason": "selfcheck_error"}

    def start(self, payload: dict) -> str:
        headers = {"X-Request-ID": payload.get("request_id")} if payload.get("request_id") else None
        r=self._call("POST","/start", json=payload, headers=headers); return r.json().get("job_id") or payload.get("job_id")
    def status(self, job_id: str) -> dict:
        r=self._call("GET", f"/status/{job_id}"); return r.json()
    def cancel(self, job_id: str) -> bool:
        r=self._call("POST", f"/cancel/{job_id}"); return bool(r.json().get("ok"))