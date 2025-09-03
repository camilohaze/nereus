from services.observability.selfcheck import snapshot as _self_snapshot
from locust import HttpUser, task, between

class ApiUser(HttpUser):
    wait_time = between(1,3)

    @task
    def health(*args, **kwargs):
        """Health unificado: delega a selfcheck.snapshot()"""
        try:
            return _self_snapshot()
        except Exception:
            return {"ok": False, "reason": "selfcheck_error"}


    @task
    def energy_summary(self):
        self.client.get("/api/energy/summary")