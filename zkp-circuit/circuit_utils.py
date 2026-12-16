from hashlib import sha224
from math import sqrt
from random import SystemRandom
from mpyc.finfields import GF
import numpy as np
import verifiable_mpc.ac20.circuit_sat_cb as cs
import verifiable_mpc.ac20.circuit_builder as cb
from mpyc.fingroups import EllipticCurve

import matplotlib.pyplot as plt
import networkx as nx

import utils

prng = SystemRandom()

PIVOT = cs.PivotChoice.compressed

# unused
def build_circuit(n=3, input_b=1, input_c=2):

  group = EllipticCurve('secp256k1', 'projective')
  group.is_additive = False
  group.is_multiplicative = True

  circuit = cb.Circuit()
  # For integers, ensure enough (30 bit) headroom vs SecInt.p
  b = cb.CircuitVar(1, circuit, "b")
  c = cb.CircuitVar(2, circuit, "c")

  d = c + c + c * c + c * c * 1 + 1 + b
  e = d*d + c**n + 10
  f = d*c + e
  f.label_output("f")
  g = f != 100
  g.label_output("g")
  h = g >= 10  # Note: comparison only works for integers
  h.label_output("h")

  x = circuit.initial_inputs()
  # Check if resulting commitment vector is of appropriate length.
  check, padding, g_length = cs.check_input_length_power_of_2(x, circuit)
  # Add unused variables to pad the length of the commitment vector to power of 2 minus 1.
  unused = [cb.CircuitVar(0, circuit, "unused_"+str(i)) for i in range(padding)]
  x = circuit.initial_inputs()

  return circuit, g_length, group, x

def build_circuit_gaussain(input_w: np.ndarray):
  group = EllipticCurve('secp256k1', 'projective')
  group.is_additive = False
  group.is_multiplicative = True

  L = group.order
  gf = GF(modulus=L)
  miu, std = 0, 1
  circuit = cb.Circuit()

  for w in np.array([utils.float_to_int(j) for j in input_w]):
    circuit = draw_gaussian(miu, std, L, gf, circuit, int(w))

  x = circuit.initial_inputs()
  # Check if resulting commitment vector is of appropriate length.
  check, padding, g_length = cs.check_input_length_power_of_2(x, circuit)
  # Add unused variables to pad the length of the commitment vector to power of 2 minus 1.
  unused = [cb.CircuitVar(0, circuit, "unused_"+str(i)) for i in range(padding)]
  x = circuit.initial_inputs()

  return circuit, g_length, group, x

def draw_gaussian(miu, std, L, gf, circuit, w, n=3, k=3):

  # public uniform sampling
  r = [prng.randrange(0, L) for _ in range(n)] # expand r to n random numbers
  r = [cb.CircuitVar(gf(r[i]), circuit, f"r{i}") for i in range(n)]
  r_sum = sum(r)

  # private uniform sampling
  ## expand r to k random numbers via pseudo random generator
  r_ext = list(map(lambda x: int(sha224(x.encode()).hexdigest(), 16), sha224(str(r_sum).encode()).hexdigest()[:k]))
  r = [cb.CircuitVar(gf(r_ext[i]), circuit, f"r_ext{i}") for i in range(k)]
  ## draw a random vector a uniformly
  a = [prng.randrange(0, L) for _ in range(k)]
  a = [cb.CircuitVar(gf(a[i]), circuit, f"a{i}") for i in range(k)]
  ## compute u_i = a_i + r_i
  u = list(map(lambda x: x[0] + x[1], zip(a, r)))

  ## sum u
  ## and transform into Gaussian distributed numbers through the central limit theorem method
  u_sum = sum(u) - k * L // 2

  g_co = round(std * sqrt(12) / (L * sqrt(k)) * L) # amplified by * L, as an integer
  g_co = gf(g_co)
  g = u_sum * g_co + miu # gaussian distribution for w

  w = cb.CircuitVar(gf(w), circuit, "w") # initial value of w
  wg = g + w
  wg.label_output("wg")

  return circuit

def generators(g_length, group):
  return cs.create_generators(g_length, PIVOT, group)

def generate_proof(generators, circuit, group, x):
  gf = GF(modulus=group.order)

  proof = cs.circuit_sat_prover(generators, circuit, x, gf, PIVOT)
  return proof

def verify_proof(generators, circuit, group, proof):
  gf = GF(modulus=group.order)

  verification = cs.circuit_sat_verifier(proof, generators, circuit, gf, PIVOT)

  return verification

#TODO:
def save_out_gate(circuit, gate, level=0):
  ret = [{
    "level": level,
    "in": [i.name if isinstance(i, cb.CircuitVar) else i for i in gate.inputs],
    "out": gate.output.name if isinstance(gate.output, cb.CircuitVar) else gate.output,
    "op": gate.op,
    "index": gate.index
    }]
  for child in circuit.children(gate):
    ret += save_out_gate(circuit, child, level + 1)
  return ret
def save_circuit(circuit):
  # Maybe: Use list returned by this method for print_circuit (DRY)
  ret = []
  for gate in circuit.out_gates():
      ret += save_out_gate(circuit, gate)
  return ret

def plot_circuit(circuit, w_dim):
  circ_lst = save_circuit(circuit)
  notflat = [[
    ((i["in"][0], i["level"]), (i["op"], i["index"], i["level"])),
    ((i["in"][1], i["level"]), (i["op"], i["index"], i["level"])),
    ((i["op"], i["index"], i["level"]), (i["out"], i["level"]-1)),
    ] for i in circ_lst]

  edges = [j for sub in notflat for j in sub]

  G = nx.MultiDiGraph()
  G.add_edges_from(edges)

  pos = nx.nx_agraph.graphviz_layout(G, prog="dot", args="")
  plt.figure(figsize=(20, 10))
  nx.draw(G, pos, node_size=20, alpha=0.5, node_color="blue", with_labels=True)
  plt.axis("equal")
  plt.savefig(f'result/{w_dim}-zkp-circuit.png')

if __name__ == "__main__":
  build_circuit_gaussain(np.array([1.2, 1.3]))