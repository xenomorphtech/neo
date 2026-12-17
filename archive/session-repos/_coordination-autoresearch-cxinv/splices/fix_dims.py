import sys
p = sys.argv[1]
s = open(p).read()
old = "    model_dim = ((base_dim + HEAD_DIM - 1) // HEAD_DIM) * HEAD_DIM\n    num_heads = model_dim // HEAD_DIM"
new = "    model_dim = int(((base_dim + HEAD_DIM - 1) // HEAD_DIM) * HEAD_DIM)\n    num_heads = int(model_dim // HEAD_DIM)"
assert s.count(old) == 1
open(p, "w").write(s.replace(old, new))
print("ok")
