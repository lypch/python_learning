from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, HTTPException, status, Depends
from typing import Annotated
from .auth import RedisTokenStore, extract_client_credentials, REGISTERED_CLIENTS, issue_opaque_token, require_scopes, verify_token
import secrets
import redis.asyncio as redis

app = FastAPI()

REDIS_URL = ""

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. 启动阶段：创建连接池与客户端
    # from_url 内部会自动维护一个 ConnectionPool
    redis_client = redis.from_url(
        REDIS_URL,
        decode_responses=True,       # 自动把 bytes 解码成 str，省去手动 .decode()
        max_connections=20,          # 限制单 worker 最大连接数，防打爆服务端
        socket_connect_timeout=2.0,  # 连接超时（秒），避免 Garnet 挂掉时接口无限卡死
        socket_timeout=2.0,          # 读写超时（秒）
    )

    # 2. 启动自检（Fail-Fast）：连不上或密码错误直接阻止启动，不要等收到请求才报错
    await redis_client.ping()

    # 3. 实例化具体子类，但对外只暴露 BaseTokenStore 接口
    app.state.token_store = RedisTokenStore(redist_client=redis_client)

    yield  # 应用正常运行期间停在这里

    # 4. 关闭阶段：优雅释放连接池（redis-py 5.x 必须用 aclose，close 已废弃）
    await redis_client.aclose()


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

    access_token, expires_in = await issue_opaque_token(
        client_id=cid or "",
        scopes=sorted(requested_scopes),
    )

    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "scope": " ".join(sorted(requested_scopes)),
    }

@app.post("/api/webhook")
async def receive_webhook(token_info: Annotated[dict, Depends(require_scopes("order:push"))]):
    return {"status": "received", "client": token_info["client_id"]}    