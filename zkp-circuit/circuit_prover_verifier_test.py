import pickle
import sys
import timeit

from circuit_prover_verifier import ProverVerifier
from circuit_utils import plot_circuit

w_dim = [1, 2, 100, 1000]

# benchmark
def benchmark():
  num = 10
  ## latency: prover. csv: w_dim, latency(s)
  latency = []
  for d in w_dim:
    l = timeit.timeit('pv.prover()', f'from circuit_prover_verifier import ProverVerifier; pv = ProverVerifier({d})', number=num)
    latency.append(l/num)

  with open('result/latency-prover.csv','w') as f:
    f.write('w_dim,latency(s)\n')
    for i in range(len(latency)):
      f.write(f'{w_dim[i]},{latency[i]}\n')
    f.flush()

  ## latency verifier. csv: w_dim, latency(s)
  latency = []
  for d in w_dim:
    l = timeit.timeit('pv.verifier(proof)', f'from circuit_prover_verifier import ProverVerifier; pv = ProverVerifier({d}); proof = pv.prover()', number=num)
    latency.append(l/num)

  with open('result/latency-verifier.csv','w') as f:
    f.write('w_dim,latency(s)\n')
    for i in range(len(latency)):
      f.write(f'{w_dim[i]},{latency[i]}\n')
    f.flush()

# test
def test():
  for d in w_dim:
    pv = ProverVerifier(d)
    plot_circuit(pv.circuit, d)

    # benchmark for pv.prover() and pv.verifier()
    proof = pv.prover()
    with open(f'result/{pv.w_dim}-proof.plk', 'wb') as f:
      pickle.dump(proof, f)

    res = pv.verifier(proof)

    assert res == True
    if res:
      print(f"All checks passed. for w_dim = {d}")
    else:
      print(f"Not all checks passed. for w_dim = {d}")

if __name__ == '__main__':
  # benchmark()
  # test()
  if len(sys.argv) > 1:
    choice = int(sys.argv[1])
    if choice == 1:
      print('test')
      test()
    elif choice == 2:
      print('benchmark')
      benchmark()
