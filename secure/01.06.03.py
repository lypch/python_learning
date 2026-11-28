import binascii
import hmac


# 从16进制的摘要，返回到bytes的值的方式
key = b"demo-key"
message = b"hello"

received_hex = hmac.new(key, message, "sha256").hexdigest()
expected_raw = hmac.new(key, message, "sha256").digest()


print(received_hex, expected_raw)

received_raw = binascii.unhexlify(received_hex)

matches: bool = hmac.compare_digest(received_raw, expected_raw)
print(matches)



