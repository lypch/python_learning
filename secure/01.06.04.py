import binascii

# 这里是把Bytes的字符转成 16 进制表示的Bytes序列。
# 例如：下面是16进制的两个字符
raw = b"\x00\xff"

#这里是变成了 b'00ff' 用4个16进制字符表示。
hex_bytes: bytes = binascii.hexlify(raw)

print(hex_bytes)

