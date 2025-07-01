import uvicorn
from starlette.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from routers import routers
from config import settings

app = FastAPI(
    title="SSO",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        f"http://localhost:{settings.main_service_port}",
        "https://s1mple-log.duckdns.org/"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in routers:
    app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
