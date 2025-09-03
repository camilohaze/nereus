
from fastapi import Request
from fastapi.responses import JSONResponse
import uuid
def problem_response(status: int, title: str, detail: str, instance: str|None=None, type_url: str="about:blank"):
    return JSONResponse(status_code=status, content={
        "type": type_url,
        "title": title,
        "status": status,
        "detail": detail,
        "instance": instance or ("/" + uuid.uuid4().hex)
    })
def add_problem_handlers(app):
    @app.exception_handler(422)
    async def _validation_handler(request: Request, exc):
        return problem_response(400, "validation_error", str(exc))
    @app.exception_handler(404)
    async def _nf_handler(request: Request, exc):
        return problem_response(404, "not_found", "resource not found", instance=str(request.url))
    @app.exception_handler(500)
    async def _ise_handler(request: Request, exc):
        return problem_response(500, "internal_error", "unexpected error")
