import numpy as np
import hmac
from hashlib import sha256
from functools import reduce
from klefki.curves.secp256k1 import (
    EllipticCurveGroupSecp256k1 as ECG,
    FiniteFieldSecp256k1 as F,
    FiniteFieldCyclicSecp256k1 as CF
)
from klefki.algebra.utils import randfield, encode, decode
from klefki.blockchain.bitcoin.address import gen_address
from klefki.blockchain.bitcoin.public import encode_pubkey
from klefki.utils import to_sha256int, int_to_byte
from klefki.zkp.pedersen import PedersonCommitment

N, G = ECG.N, ECG.G
pk = randfield(CF)
vk = F(to_sha256int(str(pk.value)))
H = ECG.lift_x(vk) # H should be independent with G, not equal to G@(public knowledge); and each time creating a proof, H should be different.
# H = G**vk
## generate vector pederson commitment
def map2curve(x: CF):
  return G @ x
secret = "sec"
Gs = list(map(map2curve,
              (map(lambda x: int(x, 16),
                  (map(lambda x: sha256(x.encode()).hexdigest(), sha256(secret.encode()).hexdigest()))))))

def vgm(a: [CF]) -> [ECG]:
  return reduce(lambda x,y: x+y,
                list(map(lambda a: a[0] @ a[1], zip(Gs, a))))

def Cv(r: CF, a: [CF]):
  return (H@r + vgm(a))

v = [randfield(CF) for _ in range(64)]
r = randfield(CF)
res = Cv(r, v)
v1 = [randfield(CF) for _ in range(64)]
r1 = randfield(CF)
res1 = Cv(r1, v1)
assert (res + res1) == Cv(r+r1, list(map(lambda x: x[0] + x[1], zip(v, v1))))



# expands r to random numbers (r1, ..., rk)
def prg(r, k):
  # np.random.seed(r)
  return np.random.uniform(k)

def proto1(n_party, L=1.0):
  # party Pi generates its own random number ri uniformly
  r = np.random.uniform(0, L, n_party)
  # r = np.random.randint(0, L, n_party)
  # commitment Ci of ri

  return r.sum() % L

def zkp_generate(u):
  return 0

def proto2(n_party, k=10, L=1.0):
  a = np.random.uniform(0, L, k)
  # print(a)
  # vector commitment C of a
  N, G = ECG.N, ECG.G
  # print(N, G)

  # generate r with proto1()
  r = proto1(n_party, L)

  # expand r to vector of dim=k
  r = prg(r, k)

  # compute u = a + r mod L
  u = (a + r) % L

  # generate zkp on u
  zkp = zkp_generate(u)

  return u, zkp

def uniform2gaussian(u: np.ndarray, L=1.0):
  miu = u.mean()
  std = u.std()
  # x = miu + std * np.sqrt(12) * (u - L/2).sum() / (L * np.sqrt(len(u)))
  x = np.random.normal(miu, std, len(u))
  return np.round(x)

# u, zkp = proto2(10)
# print(u)
# x = uniform2gaussian(u)
# print(x)

pk = randfield(CF)
vk = CF(to_sha256int(str(pk.value)))
h = gen_address
PK = (pk, vk, h)

G = ECG.G
H = G ** vk
ak = randfield(CF)
com = PedersonCommitment(G, H, pk, ak)
c, d = com.C, com.D
# print(c, d) # c = G**pk+H**ak, d = (pk,ak)
alpha = CF(to_sha256int(gen_address(c)))
print(alpha)
m = randfield(CF) # challenge
S = PedersonCommitment(G, H, vk, alpha)
r1 = randfield(CF)
r2 = randfield(CF)
a = S.commit(r1, r2) # G**r1 + H**r2
z = S.challenge(m) # (r1*m+vk, r2*m+alpha)
print(S.proof()) # G**z1+H**z2 == (G**vk+H**alpha)*(a**m), '**' is multiply in ECG
(a, m, z)

mac = hmac.new(str(ak.value).encode(), encode_pubkey(a).encode(), digestmod="sha256").hexdigest()
C = (c, a, mac)
D = (m, d, z)

# verify (c, m, vk)
alpha = CF(to_sha256int(gen_address(c)))
S1 = PedersonCommitment(G, H, vk, alpha)
r1 = randfield(CF)
r2 = randfield(CF)
S1.commit(r1, r2)
S1.challenge(m)
res = S1.proof()
print(res)


## vecotr pederson commitment


## NIZK
# from klefki.zkp.schnorr import NIZKSchnoor
# nizk = NIZKSchnoor.proof(42)
# print(nizk)
# print(NIZKSchnoor.verify(*nizk))
