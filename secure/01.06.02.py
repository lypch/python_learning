import hashlib
import hmac
import binascii

secret = 'abcdefg'
body  = '{"amount":100}'
tampered = '{"amount":900}'


tag: bytes = hmac.new(
    secret.encode(), 
    body.encode(), 
    digestmod=hashlib.sha256
).digest()


excepted: bytes = hmac.new(
    secret.encode(),
    body.encode(),
    hashlib.sha256
).digest()



def verify(body: bytes, tag: bytes) -> bool: 
    excepted: bytes = hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).digest()

    return hmac.compare_digest(tag, excepted)


print(verify(body.encode(), tag))       # True
print(verify(tampered.encode(), tag))   # False


# 这次消息分成 b"he" 和 b"llo" 两段。先用密钥和第一段创建 HMAC-SHA256 对象，再把第二段加到同一个对象，最后取出十六进制标签。
secret1 = b'123456'
message1 = b'hel'
message2 = b'lo'
message3 = b'hello'

digest1 = hmac.new(secret1, message1, hashlib.sha256)
digest1.update(message2)

digest2 = hmac.new(key=secret1, msg=message3, digestmod=hashlib.sha256)

print(digest1.hexdigest())
print(digest2.hexdigest())

