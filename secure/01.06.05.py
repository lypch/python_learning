import hashlib
import hmac
import binascii

key = b"demo-key"
body = b"order=001"

# 模拟一个收到的16进制字符表示的标签
received_hex = hmac.new(key,body, "sha256").hexdigest()

expected_raw: bytes = hmac.new(key,body, "sha256").digest()

received_raw: bytes = binascii.unhexlify(received_hex)

matches: bool = hmac.compare_digest(received_raw, expected_raw)

print(matches)



