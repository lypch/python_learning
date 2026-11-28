import hashlib
import binascii

digest_bytes = hashlib.sha256(b"hello").digest()
print(digest_bytes.hex())
print(binascii.hexlify(digest_bytes))
