import triton, triton._C.libtriton as lib,hashlib,os,sys,runpy
assert os.path.samefile(lib.__file__,os.environ['TRITON_LIB'])
print("loaded",triton.__file__,lib.__file__,hashlib.sha256(open(lib.__file__,"rb").read()).hexdigest(),flush=True)
sys.argv=sys.argv[1:]
if sys.argv[0]=="pytest":
 import pytest
 raise SystemExit(pytest.main(sys.argv[1:]))
else:runpy.run_path(sys.argv[0],run_name="__main__")
