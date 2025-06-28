from .user import router as user_router
from .server import router as server_router
from .directory import router as dir_router
from .tmp import router as tmp_router

routers = [user_router, server_router, dir_router, tmp_router]
