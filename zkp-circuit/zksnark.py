import inspect
import pickle
from mpyc.finfields import GF
from mpyc.fingroups import EllipticCurve

import numpy as np
import verifiable_mpc.tools.code_to_r1cs as c2r
import verifiable_mpc.tools.code_to_qap as c2q
import verifiable_mpc.tools.qap_creator as qc
import verifiable_mpc.trinocchio.pynocchio as pynocchio

import pprint
from hashlib import sha224
from math import sqrt
from random import SystemRandom

import utils

prng = SystemRandom()

bn_curve = EllipticCurve('BN256', 'jacobian')
g1 = bn_curve.generator
bn_twist = EllipticCurve('BN256_twist', 'jacobian')
g2 = bn_twist.generator
bn_curve.is_additive = True
bn_curve.is_multiplicative = False
bn_twist.is_additive = True
bn_twist.is_multiplicative = False

def gaussian_circuit_code(n, k, w_dim=1):
  rvar = [f"r{i}" for i in range(n)]
  avar = [f"a{i}" for i in range(k)]
  wvar = [f"w{i}" for i in range(w_dim)]

  # Reorder the parameters: public parameters first, then private parameters.
  # w is a vector with elements w0, w1, ..., w_{w_dim-1}.
  code = f"""
def circuit(k, L, miu, g_co, {"" if n == 0 else ",".join(rvar) + ","} {"" if k == 0 else ",".join(avar) + ","} {",".join(wvar)}):
  r_sum = {"+".join(rvar)}

  {f"{chr(10)}  ".join([f"r_ext{i} = r_sum+{i}" for i in range(k)])}
  {f"{chr(10)}  ".join([f"u{i} = r_ext{i}+a{i}" for i in range(k)])}
  u = {"+".join([f"u{i}" for i in range(k)])} - k * L / 2 # Div '/' is '//', since L is odd, k should be even.
  g = u * g_co + miu # gaussian distribution for w

  # Add noise to each component of w.
  {f"{chr(10)}  ".join([f"out{i} = g + w{i}" for i in range(w_dim)])}
  
  # Return the noisy output directly if there is only one; otherwise return their sum.
  return {" + ".join([f"out{i}" for i in range(w_dim)]) if w_dim > 1 else "out0"}
"""
  print(code)
  return code

def get_code_input(gf, L, miu, std, w, n=3, k=4, w_dim=1):
  code = gaussian_circuit_code(n, k, w_dim)

  # public uniform sampling
  r = [prng.randrange(0, L) for _ in range(n)] # expand r to n random numbers

  ## private: draw a random vector a uniformly
  a = [prng.randrange(0, L) for _ in range(k)]

  g_co = round(std * sqrt(12) / (L * sqrt(k)) * L) # amplified by * L, as an integer
  # Reorder the inputs: public parameters first, then private parameters.
  # w is an array or list.
  w_values = [gf(wi) for wi in w] if hasattr(w, '__iter__') else [gf(w)]
  input_vars = [k, L, miu, g_co, *r, *a, *w_values]

  return code, input_vars

def test(gf, L, miu, std, w):
  code, input_vars = get_code_input(gf, L, miu, std, w)

  inputs, body = c2r.extract_inputs_and_body(c2r.parse(code))
  flatcode = c2r.flatten_body(body)
  varnames = c2r.get_var_placement(inputs, flatcode)
  m = len(varnames) - 1 # Note: `~one` is not included in count
  d = len(flatcode)

  print(f"QAP created. Size: {m}, degree {d}.")
  print(flatcode)
  print(varnames)

  witness = c2r.assign_variables(inputs, input_vars, flatcode)
  print(witness)

  out = witness[len(input_vars)+1]
  print(out)

def main(gf, L, miu, std, w):
  pp = pprint.PrettyPrinter(indent=4)

  # Set inputs
  code, inputs = get_code_input(gf, L, miu, std, w)

  #     inputs = [gf(3), gf(2)]
  #     code = """
  # def qeval(x, y):
  #     z = x**3 + 2*y**2
  #     return z + x + 5
  # """

  # QAP creation step
  qap = c2q.QAP(code, gf)
  print(f"QAP created. Size: {qap.m}, degree {qap.d}.")
  
  # Monkey patch indices_io to contain only public input indices.
  public_input_indices = [1, 2, 3, 4]  # k, L, miu, g_co
  qap.indices_io = public_input_indices + [qap.out_ix]  # Public inputs + output.
  
  # Recalculate indices_mid (all non-I/O indices).
  all_indices = set(range(1, qap.m + 1))
  io_indices = set(qap.indices_io)
  qap.indices_mid = sorted(all_indices - io_indices)
  
  print(f"Public indices: {public_input_indices}, Output index: {qap.out_ix}")
  print(f"IO indices: {qap.indices_io}")
  print(f"Mid indices count: {len(qap.indices_mid)}")

  # Trusted Party's KeyGen step
  td = pynocchio.Trapdoor(L)
  gen = pynocchio.Generators(td, g1, g2)
  evalkey = pynocchio.generate_evalkey(td, qap, gen)
  verikey = pynocchio.generate_verikey(td, qap, gen)
  print("Trusted setup completed.")

  # Prover's steps
  c = qap.calculate_witness(inputs)
  p = pynocchio.compute_p_poly(qap, c)
  h, r = p / qap.t
  assert r == qc.Poly(
    [0] * qap.d
  ), "Remainder of p(x)/t(x) for given witness is not 0"
  deltas = pynocchio.SampleDeltas(L)
  # Create zero knowledge variant of h poly
  h_zk = h + pynocchio.compute_h_zk_terms(qap, c, deltas)
  h = h_zk
  # Compute proof
  proof = pynocchio.compute_proof(qap, c, h, evalkey, deltas)
  print("Proof computed.")

  # Verifier's step
  # Create an array with the same length as the original witness, populated only with public values.
  # verify accesses values through qap.indices_io, so preserve the index correspondence.
  public_c = [gf(0)] * len(c)  # Initialize an array of sufficient length.
  public_c[0] = c[0]  # ~one
  public_c[1] = c[1]  # k
  public_c[2] = c[2]  # L
  public_c[3] = c[3]  # miu
  public_c[4] = c[4]  # g_co
  public_c[qap.out_ix] = c[qap.out_ix]  # g + w
  
  print(f"\nVerifier only knows public values at indices: [0, 1, 2, 3, 4, {qap.out_ix}]")
  print(f"Private values (r, a, w) at indices 5-{qap.out_ix-1} are hidden in the proof.")
  
  verifications = pynocchio.verify(qap, verikey, proof, public_c)
  if all(verifications.values()):
    print("All checks passed.")
  else:
    print("Not all checks passed.")
  pp.pprint(verifications)


class ZkSnarks:
  def __init__(self, w_dim=1, n=3, k=4) -> None:
    self.w_dim = w_dim

    # define elliptic curve
    bn_curve = EllipticCurve('BN256', 'jacobian')
    g1 = bn_curve.generator
    bn_twist = EllipticCurve('BN256_twist', 'jacobian')
    g2 = bn_twist.generator
    bn_curve.is_additive = True
    bn_curve.is_multiplicative = False
    bn_twist.is_additive = True
    bn_twist.is_multiplicative = False

    self.L = L = bn_curve.order
    self.gf = GF(modulus=L)
    self.gf.is_signed = False

    self.n, self.k = n, k
    code = gaussian_circuit_code(self.n, self.k, self.w_dim)

    # QAP creation step
    self.qap = qap = c2q.QAP(code, self.gf)
    print(f"QAP created. Size: {qap.m}, degree {qap.d}.")
    
    # Monkey patch indices_io to contain only public input indices.
    # c[0] = ~one
    # c[1] = k, c[2] = L, c[3] = miu, c[4] = g_co (public parameters).
    # c[5..n+4] = r0, r1, r2, ... (private).
    # c[n+5..n+k+4] = a0, a1, a2, a3, ... (private).
    # c[n+k+5..n+k+4+w_dim] = w0, w1, ..., w_{w_dim-1} (private vector).
    # c[out_ix] = output (the sum of all g + w[i], or a single value; public).
    public_input_indices = [1, 2, 3, 4]  # Indices of k, L, miu, and g_co.
    qap.indices_io = public_input_indices + [qap.out_ix]  # Public inputs + output.
    
    # Recalculate indices_mid (all non-I/O indices).
    all_indices = set(range(1, qap.m + 1))
    io_indices = set(qap.indices_io)
    qap.indices_mid = sorted(all_indices - io_indices)
    
    print(f"Public indices: {public_input_indices}, Output index: {qap.out_ix}")
    print(f"IO indices: {qap.indices_io}")
    print(f"Mid indices count: {len(qap.indices_mid)}")

    # Trusted Party's KeyGen step
    td = pynocchio.Trapdoor(L)
    gen = pynocchio.Generators(td, g1, g2)
    self.evalkey = pynocchio.generate_evalkey(td, qap, gen)
    self.verikey = pynocchio.generate_verikey(td, qap, gen)
    print("Trusted setup completed.")

  def get_inputs(self):
    L, n, k = self.L, self.n, self.k
    gf = self.gf
    miu, std = 0, 1

    # public uniform sampling
    r = [prng.randrange(0, L) for _ in range(n)] # expand r to n random numbers

    ## private: draw a random vector a uniformly
    a = [prng.randrange(0, L) for _ in range(k)]

    g_co = round(std * sqrt(12) / (L * sqrt(k)) * L) # amplified by * L, as an integer

    # w is a vector.
    w_values = self.random_weight()  # shape: (w_dim,)
    w_ints = [int(utils.float_to_int(wi)) for wi in w_values]
    # Reorder the inputs: public parameters first, then private parameters.
    input_vars = [k, L, miu, g_co, *r, *a, *[gf(wi) for wi in w_ints]]

    return input_vars

  def random_weight(self):
    return np.random.uniform(size=(self.w_dim,))

  def prover(self):
    # L = self.L
    # qap, evalkey = self.qap, self.evalkey

    inputs = self.get_inputs()

    # Prover's steps
    self.c = c = self.qap.calculate_witness(inputs)
    p = pynocchio.compute_p_poly(self.qap, c)
    h, r = p / self.qap.t
    assert r == qc.Poly(
      [0] * self.qap.d
    ), "Remainder of p(x)/t(x) for given witness is not 0"
    deltas = pynocchio.SampleDeltas(self.L)
    # Create zero knowledge variant of h poly
    h_zk = h + pynocchio.compute_h_zk_terms(self.qap, c, deltas)
    h = h_zk
    # Compute proof
    proof = pynocchio.compute_proof(self.qap, c, h, self.evalkey, deltas)
    return proof
  def test_prover(self):
    proof = self.prover()
    # print(proof)

    with open('proof.plk', 'wb') as f:
      pickle.dump(proof, f)

    print("Proof computed.")
    return proof

  def verifier(self, proof):
    qap, verikey = self.qap, self.verikey
    c = self.c
    gf = self.gf

    # Verifier's step
    # Create an array with the same length as the original witness, populated only with public values.
    public_c = [gf(0)] * len(c)  # Initialize an array of sufficient length.
    public_c[0] = c[0]  # ~one
    public_c[1] = c[1]  # k
    public_c[2] = c[2]  # L
    public_c[3] = c[3]  # miu
    public_c[4] = c[4]  # g_co
    public_c[qap.out_ix] = c[qap.out_ix]  # g + w
    
    # print(f"Verifier only knows public values at indices: [0, 1, 2, 3, 4, {qap.out_ix}]")
    # print(f"Private values (r, a, w) at indices 5-{qap.out_ix-1} are hidden in the proof.")
    
    verifications = pynocchio.verify(qap, verikey, proof, public_c)
    return verifications
  def test_verifier(self, proof):
    pp = pprint.PrettyPrinter(indent=4)

    verifications = self.verifier(proof)
    if all(verifications.values()):
      print("All checks passed.")
    else:
      print("Not all checks passed.")
    pp.pprint(verifications)

if __name__ == "__main__":

  L = bn_curve.order

  gf = GF(modulus=L)
  gf.is_signed = False

  miu, std = 0, 1
  w = int(utils.float_to_int(1.1))

  # test(gf, L, miu, std, w)
  # main(gf, L, miu, std, w)
  
  # Use the ZkSnarks class.
  print("=" * 60)
  print("Testing with ZkSnarks class")
  print("=" * 60)
  zk = ZkSnarks(w_dim=4, n=3, k=4)
  proof = zk.test_prover()
  zk.test_verifier(proof)
