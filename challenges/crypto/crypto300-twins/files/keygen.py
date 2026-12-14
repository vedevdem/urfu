# Генератор ключа, которым зашифровали флаг (нужен pycryptodome: pip install pycryptodome)
from Crypto.Util.number import bytes_to_long, getPrime, isPrime


def next_prime(x):
    x += 1
    while not isPrime(x):
        x += 1
    return x


p = getPrime(512)
q = next_prime(p)  # искать второе простое долго — возьмём соседнее
n = p * q
e = 65537
m = bytes_to_long(open("flag.txt", "rb").read().strip())
c = pow(m, e, n)
print(f"n = {n}\ne = {e}\nc = {c}")
