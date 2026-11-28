import hashlib
from datetime import datetime, timezone, timedelta
import secrets
from fastapi import Request, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import base64
from typing import Annotated

TOKEN_EXPIRE_SECONDS=30

bearer_scheme = HTTPBearer(auto_error=True)

# 模拟客户端注册表（生产环境存数据库，secret 存哈希）
REGISTERED_CLIENTS = {
    "client_erp_01": {
        "secret": "replace-with-strong-secret",
        "scopes": ["push:write", "orders:read"],
    }
}

def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode('utf-8')).hexdigest()


class TokenStore:
    def __init__(self):
        self._data: dict[str, dict] = {}

    # 生成令牌前，必须先调用这个方法落库，然后把再把令牌返回给申请者
    # 注意，注意保存的时候采用了hash算法，不是直接raw数据保存
    def save(self, *, raw_token: str, client_id: str, scopes: list[str], ttl: int) -> None:
        token_key = hash_token(raw_token)
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl)
        self._data[token_key]= {
            "client_id": client_id,
            "scopes": scopes,
            "expires_at": expires_at,
        }

    def get(self, *, raw_token: str) -> dict | None:
        token_key = hash_token(raw_token=raw_token)
        record = self._data.get(token_key)
        if not record:
            return None

        # 检查临牌是否已经失效
        if datetime.now(timezone.utc) >= record.get('expires_at', 0):
            self._data.pop(token_key)
            return None

        return record

    def revoke(self, raw_token: str) -> None:
        self._data.pop(hash_token(raw_token=raw_token), None)


token_store = TokenStore()

# 生成一个raw_token 
def issue_opaque_token(client_id: str, scopes: list[str]) -> tuple[str, int]:
    raw_token = secrets.token_urlsafe(32)
    token_store.save(raw_token=raw_token, client_id=client_id, scopes=[], ttl=TOKEN_EXPIRE_SECONDS)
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
def verify_token(
        credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]
) -> dict:
    record = token_store.get(raw_token=credentials.credentials)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={ "WWW-Authenticate": 'Bearer error="invalid_token"'}
        )
    return record



def require_scopes(*required_scopes: str):
    def _check(record: Annotated[dict, Depends(verify_token)]) -> dict:
        # 如果传递的数据是一个字符串，且是scopes的子集，则返回record。特别要注意，空集是任何结合的子集
        if not set(required_scopes).issubset(set(record["scopes"])):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient scope"
            )
        return record

    return _check


