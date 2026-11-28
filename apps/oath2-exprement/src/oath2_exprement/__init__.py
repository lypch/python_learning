from .auth import hash_token, token_store
import uvicorn

def main() -> None:
    uvicorn.run("oath2_exprement.main:app", host="127.0.0.1", port=8000, reload=True)

