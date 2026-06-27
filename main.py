from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.database import init_db
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from routers.activity_router import router as activity_router
from routers.predict_router import router as predict_router
from routers.simulator_router import router as simulator_router
from routers.advisor_router import router as advisor_router
from routers.interview_router import router as interview_router
from fastapi.staticfiles import StaticFiles      # ← add
from fastapi.responses import FileResponse       # ← add
import os  


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — connect Motor + register Beanie documents
    client = await init_db()
    yield
    # Shutdown — close the Mongo connection cleanly
    client.close()


app = FastAPI(title="CarbonSense API", lifespan=lifespan)

# CORS — adjust origins for your React dev server / production domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,   # needed so the refresh_token cookie is sent
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(activity_router)
app.include_router(predict_router)
app.include_router(simulator_router)
app.include_router(advisor_router)
app.include_router(interview_router)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "carbonsense"}

# if os.path.exists("dist"):
#     app.mount("/assets", StaticFiles(directory="dist/assets"), name="assets")

#     @app.get("/{full_path:path}")
#     async def serve_spa(full_path: str):
#         return FileResponse("dist/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
