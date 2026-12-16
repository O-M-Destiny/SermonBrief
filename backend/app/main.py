from fastapi import FastAPI

app = FastAPI(title="SermonBrief")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# docker compose up --build
