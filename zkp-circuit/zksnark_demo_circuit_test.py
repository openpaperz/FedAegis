def gaussian_circuit_code(n, k):
  rvar = [f"r{i}" for i in range(n)]
  avar = [f"a{i}" for i in range(k)]

  code = f"""
def circuit({",".join(rvar)}, {",".join(avar)}, k, L, w, miu, g_co):
  r_sum = {"+".join(rvar)}

  {f"{chr(10)}  ".join([f"r_ext{i} = r_sum+{i}" for i in range(k)])}
  {f"{chr(10)}  ".join([f"u{i} = r_ext{i}+a{i}" for i in range(k)])}
  u = {"+".join([f"u{i}" for i in range(k)])} - k * L / 2 # Div '/' is '//', since L is odd, k should be even.
  g = u * g_co + miu # gaussian distribution for w

  return g + w
"""
  print(code)
  return code

if __name__ == "__main__":
  gaussian_circuit_code(3,4)