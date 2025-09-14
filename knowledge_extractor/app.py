from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from routes import dashboard

app = FastAPI(root_path="/apis/v1")
app.add_middleware(SessionMiddleware, secret_key="some-random-string")


allow_all = ['*']
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_all,
    allow_credentials=True,
    allow_methods=allow_all,
    allow_headers=allow_all
)

app.include_router(dashboard.router)


@app.get("/")
async def root():
    return {"message": "Hello !"}