from fastapi import FastAPI


app = FastAPI()


@app.get("/")
def home():
    return {
        "message": "Hello from CodePilot"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }