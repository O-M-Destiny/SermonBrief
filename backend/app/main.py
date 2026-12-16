"""Entry point of the SermonBrief API."""

from fastapi import FastAPI

app = FastAPI(title="SermonBrief")


@app.get("/health")
def health() -> dict[str, str]:
    """Tell the caller the API is running."""
    return {"status": "ok"}


if __name__ == "__main__":
    # Test: call health() directly, without starting the server.
    result = health()
    print("health() ->", result)
    assert result == {"status": "ok"}, "health() returned the wrong value"
    print("PASS: health")
