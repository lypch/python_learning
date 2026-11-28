from fastapi import FastAPI, Request, Form, HTTPException, status, Depends
from typing import Annotated
from .auth import extract_client_credentials, REGISTERED_CLIENTS, issue_opaque_token, require_scopes, verify_token
import secrets

app = FastAPI()

@app.post('/oauth/token')
async def getToken(
    request: Request,
    grant_type: Annotated[str, Form()],
    client_id: Annotated[str | None, Form()],
    client_secret: Annotated[str | None, Form()],
    scope: Annotated[str | None, Form()] = None,
):
    if grant_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="unsupported grant type"
        ) 

    # 从请求头中提取出数据来 client_id 和 client_secret
    # 这里这样做的原因是因为有可能client_id 和 client_secret 不是通过请求参数过来
    cid, csecret = extract_client_credentials(request, client_id, client_secret)

    # 通过 cid 来获取数据
    client = REGISTERED_CLIENTS.get(cid or "")

    if not client or not csecret or not secrets.compare_digest(csecret, client.get("secret","")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid client",
            headers={"WWW-Authenticate": "Basic"}
        )

    allowed_scopes = set(client["scopes"])
    requested_scopes = set(scope.split()) if scope else allowed_scopes
    if not requested_scopes.issubset(allowed_scopes):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid_scope",
        )

    access_token, expires_in = issue_opaque_token(
        client_id=cid or "",
        scopes=sorted(requested_scopes),
    )

    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "scope": " ".join(sorted(requested_scopes)),
    }

@app.post("/api/webhook", dependencies=[Depends(require_scopes("push:write"))])
async def receive_webhook(token_info: Annotated[dict, Depends(verify_token)]):
    return {"status": "received", "client": token_info["client_id"]}    