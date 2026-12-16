import timeit
import os
import shutil
from zksnark import ZkSnarks

n_a = [3, 6, 9, 12]
k_a = [2, 4, 8, 16]

w_dim_vec = [1, 2, 4, 8, 16, 100, 1000]

def test():
  zk = ZkSnarks()
  proof = zk.test_prover()
  zk.test_verifier(proof)

num = 10
def do_benchmark(n, k, w_dim, is_prover):
  common_setup = f'from zksnark import ZkSnarks; zk = ZkSnarks(n={n},k={k},w_dim={w_dim})'

  if is_prover:
    stmt, setup = 'zk.prover()', f'{common_setup}'
  else:
    stmt, setup = 'zk.verifier(proof)', f'{common_setup}; proof = zk.prover()'

  l = timeit.timeit(stmt, setup=setup, number=num)

  return l/num

def write_csv(pv, nk, arr, latency):
  # write into common directory zks_result
  out_dir = 'zks_result'
  os.makedirs(out_dir, exist_ok=True)
  with open(os.path.join(out_dir, f'latency-{pv}-{nk}.csv'),'w') as f:
    f.write(f'{nk},latency(s)\n')
    for i in range(len(latency)):
      f.write(f'{arr[i]},{latency[i]}\n')
    f.flush()

def benchmark(w_dim = 100):
  ## latency: prover. csv: w_dim, latency(s)
  k = 4
  latency = []
  for n in n_a:
    t = do_benchmark(n, k, w_dim, True)
    latency.append(t)
  write_csv("prover", "n", n_a, latency)

  ## latency verifier. csv: w_dim, latency(s)
  latency = []
  for n in n_a:
    t = do_benchmark(n, k, w_dim, False)
    latency.append(t)
  write_csv("verifier", "n", n_a, latency)

  ### prover
  n = 3
  latency = []
  vlatency = []
  for k in k_a:
    t = do_benchmark(n, k, w_dim, True)
    latency.append(t)

    ## latency verifier.
    t = do_benchmark(n, k, w_dim, False)
    vlatency.append(t)
  write_csv("prover", "k", k_a, latency)
  write_csv("verifier","k", k_a, vlatency)

  # rename results directory to include w_dim suffix; overwrite if exists
  src = 'zks_result'
  dst = f'zks_result.w{w_dim}'
  try:
    if os.path.exists(dst):
      shutil.rmtree(dst)
    os.replace(src, dst)
  except Exception as e:
    # best-effort: keep files if rename fails
    pass

if __name__ == '__main__':
  # test()
  for w_dim in w_dim_vec:
    benchmark(w_dim)