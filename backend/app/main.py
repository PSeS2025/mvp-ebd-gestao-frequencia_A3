from fastapi import FastAPI

app = FastAPI(title="MVP EBD API")


@app.get("/health")
def health_check():
    return {"status": "ok"}