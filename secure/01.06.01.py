import hashlib
import binascii

body: bytes = b'{"amount": 100}'
tampered: bytes = b'{"amount": 900}'

original_hash = hashlib.sha256(body).digest()
forged_hash = hashlib.sha256(tampered).digest()


# hexdigest 就是通过 binascii 的 hexlify 实现的
# 所以下面的代码输出结果是一致的
print(binascii.hexlify(hashlib.sha256(body).digest()))
print(hashlib.sha256(body).hexdigest())


# 
data = binascii.unhexlify('d966b277e8317db59b077107cbb42d727f5f344e6dcd131f511c16bee9f6837c')



print(
    hashlib.sha256(tampered).digest()
    == forged_hash
)
# 以上说明服务器只是验证摘要信息是不够的，没有办法判断数据完整性，是否被串改

