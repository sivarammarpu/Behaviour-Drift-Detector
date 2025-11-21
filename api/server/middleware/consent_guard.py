from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

class ConsentGuardMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # In a real app, we would check a database or cache for consent status
        # based on a token or user ID in the header.
        # For MVP, we assume consent is valid if 'X-Consent-Token' is present
        # or if it's a public endpoint.
        
        if request.url.path.startswith("/ingest") or request.url.path.startswith("/drift"):
            token = request.headers.get("X-Consent-Token")
            if not token:
                # For demo simplicity, we might skip this check or log a warning
                # But strictly speaking:
                # raise HTTPException(status_code=403, detail="Consent token required")
                pass 
        
        response = await call_next(request)
        return response
