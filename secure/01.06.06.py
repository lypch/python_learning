import binascii
import hmac

received_hex = b"00FF"
excepted_raw = b'\x00\xff'

received_raw = binascii.unhexlify(received_hex)

matches = hmac.compare_digest(received_raw, excepted_raw)
print(matches)