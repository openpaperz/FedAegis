from circuit_utils import build_circuit_gaussain, generators, generate_proof, plot_circuit, verify_proof

import pickle
import numpy as np

from mpyc.fingroups import EllipticCurve

import sys
sys.set_int_max_str_digits(0) # added in 3.11.0, 3.10.7, 3.9.14, and 3.8.14

class ProverVerifier:
  def __init__(self, w_dim=100) -> None:
    group = EllipticCurve('secp256k1', 'projective')
    group.is_additive = False
    group.is_multiplicative = True
    self.group = group

    self.w_dim = w_dim

    self.generators = None
    self.circuit, self.generators = self.public_generators()
    with open(f'result/{self.w_dim}-generators.plk', 'wb') as f:
      pickle.dump(self.generators, f)

  # for circuit inputs (of model weights)
  def random_weight(self):
    return np.random.uniform(size=(self.w_dim,))

  def public_generators(self):
    if self.generators is not None:
      return self.circuit, self.generators

    w = self.random_weight()
    circuit, g_length, _, _ = build_circuit_gaussain(w) #build_circuit()
    gs = generators(g_length, self.group)
    return circuit, gs

  def prover(self):
    w = self.random_weight()
    circuit, _, group, x = build_circuit_gaussain(w) #build_circuit()

    proof = generate_proof(self.generators, circuit, group, x)

    # with open('proof.plk', 'wb') as f:
    #   pickle.dump(proof, f)
    # message = pickle.dumps(proof)

    return proof

  def verifier(self, proof):
    # proof = pickle.loads(proof_message)

    # {'y1*y2=y3': True, 'L_wellformed_from_Cfgh_forms': True, 'pivot_verification': True}
    verification = verify_proof(self.generators, self.circuit, self.group, proof)
    return all(verification.values())


if __name__ == '__main__':
  pv = ProverVerifier(2)

  #TODO: benchmark for pv.prover() and pv.verifier()
  proof = pv.prover()

  if pv.verifier(proof):
    print("All checks passed.")
  else:
    print("Not all checks passed.")

  # with open(f'result/{pv.w_dim}-proof.plk', 'wb') as f:
  #   pickle.dump(proof, f)

  # plot the circuit structure for paper writing
  # plot_circuit(pv.circuit)
