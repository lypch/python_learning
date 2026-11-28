from abc import ABC, abstractmethod
import hashlib
from datetime import datetime, timezone, timedelta
import secrets
from fastapi import Request, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import base64
from typing import Annotated
import redis.asyncio as redis
import json

TOKEN_EXPIRE_SECONDS=30

bearer_scheme = HTTPBearer(auto_error=True)

# 模拟客户端注册表（生产环境存数据库，secret 存哈希）
REGISTERED_CLIENTS = {
    "client_erp_01": {
        "secret": "replace-with-strong-secret",
        "scopes": ["order:push"],
    }
}

def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode('utf-8')).hexdigest()


class BaseTokenStore(ABC):
    @abstractmethod
    async def save(self, *, raw_token: str, client_id: str, scopes: list[str], ttl: int) -> None: ...

    @abstractmethod
    async def get(self, *, raw_token: str) -> dict | None: ...

    @abstractmethod
    async def revoke(self, *, raw_token: str) -> None: ...


class TokenStore(BaseTokenStore):
    def __init__(self):
        self._data: dict[str, dict] = {}

    # 生成令牌前，必须先调用这个方法落库，然后把再把令牌返回给申请者
    # 注意，注意保存的时候采用了hash算法，不是直接raw数据保存
    async def save(self, *, raw_token: str, client_id: str, scopes: list[str], ttl: int) -> None:
        token_key = hash_token(raw_token)
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl)
        self._data[token_key]= {
            "client_id": client_id,
            "scopes": scopes,
            "expires_at": expires_at,
        }

    async def get(self, *, raw_token: str) -> dict | None:
        token_key = hash_token(raw_token=raw_token)
        record = self._data.get(token_key)
        if not record:
            return None

        # 检查临牌是否已经失效
        if datetime.now(timezone.utc) >= record.get('expires_at', 0):
            self._data.pop(token_key)
            return None

        return record

    async def revoke(self, *, raw_token: str) -> None:
        self._data.pop(hash_token(raw_token=raw_token), None)


class RedisTokenStore(BaseTokenStore):
    """兼容 Redis 与 Microsoft Garnet 的异步令牌存储实现"""

    def __init__(self, redist_client: redis.Redis, key_prefix: str = "oauth:token:"):
        self._redist_client = redist_client
        self._key_prefix = key_prefix
        self._client_prefix = "oauth:client_token:"

    def _make_key(self, raw_token: str) -> str:
        return f"{self._key_prefix}{hash_token(raw_token)}"

    def _make_client_key(self, client_id: str) -> str:
        return f"{self._client_prefix}{client_id}"

    async def save(self, *, raw_token: str, client_id: str, scopes: list[str], ttl: int) -> None:
        new_token_key = self._make_key(raw_token)
        client_key = self._make_client_key(client_id)
        payload = json.dumps({"client_id": client_id, "scopes": scopes})

        # 1. 先查出这个客户端上一次签发的旧令牌 Key
        old_token_key = await self._redist_client.get(client_key)

        # 2. 用 pipeline 打包执行，减少网络往返次数
        async with self._redist_client.pipeline(transaction=True) as pipe:
            if old_token_key:
                # 直接立刻作废旧令牌
                pipe.delete(old_token_key)
                # 【进阶推荐】如果怕并发误杀，把上面那行换成下面这行（给旧令牌留 60 秒缓冲期）：
                # pipe.expire(old_token_key, 60)

            # 写入新令牌
            pipe.set(new_token_key, payload, ex=ttl)
            # 更新反向索引，指向新令牌
            pipe.set(client_key, new_token_key, ex=ttl)
            await pipe.execute()


    async def get(self, *, raw_token: str) -> dict | None:
        key = self._make_key(raw_token)
        raw_data = await self._redist_client.get(key)
        if raw_data is None:
            return None
        return json.loads(raw_data)

    async def revoke(self, *, raw_token: str) -> None:
        key = self._make_key(raw_token)
        await self._redist_client.delete(key)


token_store: BaseTokenStore = TokenStore()

# 生成一个raw_token 
async def issue_opaque_token(client_id: str, scopes: list[str]) -> tuple[str, int]:
    raw_token = secrets.token_urlsafe(32)
    await token_store.save(raw_token=raw_token, client_id=client_id, scopes=[], ttl=TOKEN_EXPIRE_SECONDS)
    return raw_token, TOKEN_EXPIRE_SECONDS



def extract_client_credentials(request: Request, form_client_id: str | None, from_client_secret: str | None) -> tuple[str | None, str | None]:
    auth_header = request.headers.get("Authorization", "")

    if auth_header.startswith("Basic "):
        try: 
            decoded = base64.b64decode(auth_header[6:]).decode('utf-8')
            cid, csecret = decoded.split(":",1)
            return cid, csecret
        except Exception:
            return None, None
    return form_client_id, from_client_secret


# 验证token，送 stock 中获取数据
# 这个函数最后会在路由函数中被依赖。最后把request头的 Authenticate: Bearer xxxxxx 的 xxxxxx 注入到 credentials 中
# bearer_scheme 就是一个函数，返回 xxxxxx 内容
async def verify_token(
        credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]
) -> dict:
    record = await token_store.get(raw_token=credentials.credentials)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={ "WWW-Authenticate": 'Bearer error="invalid_token"'}
        )
    return record



def require_scopes(*required_scopes: str):
    async def _check(record: Annotated[dict, Depends(verify_token)]) -> dict:
        # 如果传递的数据是一个字符串，且是scopes的子集，则返回record。特别要注意，空集是任何结合的子集
        if not set(required_scopes).issubset(set(record["scopes"])):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient scope"
            )
        return record

    return _check


