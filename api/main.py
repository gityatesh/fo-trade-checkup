import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

#app is the whole api, everything gets attached to it later
app = FastAPI(title = "F&O trade checkup api")


# '''we are allowing our site to call our api
# our site runs at localhost:3000
# our api runs at localhost:8000'''
ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins = ALLOWED_ORIGINS,
    allow_methods = ["GET", "POST"],
    allow_headers = ["Content-Type"],
)


# '''our 1st address'''
@app.get("/health")
def health() -> dict[str, str]:
    #testing. showing user the api is working
    return {"status":"ok", "message":"i am running"}
