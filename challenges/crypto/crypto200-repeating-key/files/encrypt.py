# Шифратор, которым зашифровали флаг. Ключ, конечно, убрали.
from itertools import cycle

KEY = b"?????"  # 5 байт, держим в секрете


def xor(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ k for b, k in zip(data, cycle(key)))


flag = open("flag.txt", "rb").read().strip()
print(xor(flag, KEY).hex())
