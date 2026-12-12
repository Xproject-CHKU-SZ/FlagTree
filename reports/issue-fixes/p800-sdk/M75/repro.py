"""Standalone M75 repro. Run only inside the selected single-P800 test process."""
import argparse
import ctypes
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

CASES = ["qk_4097", "pv_4097", "qk_2048", "qk_4097_dense", "qk_4097_single",
         "qk_512_historic", "pv_512_historic_half", "qk_4096", "qk_4095", "qk_4097_double",
         "qk_2049", "qk_8193", "pv_8193"]
SDK = {
    "libxpu_blas.so": "8b77a853c0225d538bdf387dee3b8e84fa68320b95bd641a0fa03491baba15e6",
    "libxpujitc.so": "c3a6355f5d3c98cca4a55e9828b0bd1a7739d823d00ac41d6f27e7fcfde817d8",
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            h.update(block)
    return h.hexdigest()


def enable_adapter(folder):
    if platform.machine() != "x86_64" or sys.platform != "linux" or "torch" in sys.modules:
        raise RuntimeError("Expected a fresh Linux x86-64 process")
    sdk = Path(sys.prefix) / "lib/python3.10/site-packages/torch_xmlir"
    for filename, expected in SDK.items():
        if digest(sdk / filename) != expected:
            raise RuntimeError(f"Unverified SDK binary {filename}")
    source = Path(__file__).with_name("adapter.cc")
    so = folder / "adapter.so"
    crypto = ctypes.util.find_library("crypto")
    if not crypto:
        raise RuntimeError("Missing libcrypto")
    link = crypto if os.path.isabs(crypto) else "-l:" + crypto
    subprocess.run(["g++", "-std=c++17", "-fPIC", "-shared", "-O2", str(source),
                    "-ldl", link, "-o", str(so)], check=True)
    return ctypes.CDLL(str(so), mode=ctypes.RTLD_GLOBAL)


def headwise(a, b):
    import torch
    return torch.stack([torch.mm(x, y) for x, y in zip(a.unbind(), b.unbind())])


def run(case, mode, folder):
    os.environ.update(XBLAS_JITC_CACHE_ENABLE="0", XBLAS_JITC_CACHE_PATH=str(folder),
                      TMPDIR=str(folder))
    if mode == "repair":
        adapter = enable_adapter(folder)
    import torch
    torch.set_grad_enabled(False)
    torch.set_num_threads(1)
    if torch.cuda.device_count() != 1:
        raise RuntimeError("Expose one reserved P800")
    if mode == "repair":
        sdk = Path(sys.prefix) / "lib/python3.10/site-packages/torch_xmlir"
        libs = {Path(line.split()[-1]).resolve() for line in Path("/proc/self/maps").read_text().splitlines()
                if Path(line.split()[-1]).name in SDK}
        if libs != {(sdk / n).resolve() for n in SDK}:
            raise RuntimeError("Unexpected loaded SDK path")

    op, width = case.split("_")[:2]
    width = int(width)
    batch = 1 if "_single" in case else 2 if "_double" in case else 4
    m, k = (512, 64) if "_historic" in case else (17, 16)
    dtype = torch.float16 if "_half" in case else torch.float32
    shapes = ((batch, m, k if op == "qk" else width), (batch, width, k))
    rng = torch.Generator().manual_seed(20261212)
    a, b = [torch.randn(s, generator=rng).to(dtype).cuda() for s in shapes]
    if op == "qk":
        b = b.transpose(-1, -2)
    if "_dense" in case:
        b = b.contiguous()
    x, z = a.cpu(), b.cpu()
    record = dict(name=case, torch=torch.__version__, mode=mode, operands=[
        dict(shape=list(t.shape), stride=list(t.stride()), dtype=str(t.dtype)) for t in (a, b)])

    def save(phase):
        record["status"] = phase
        if os.getenv("M75_RECEIPT"):
            Path(case + ".partial").write_text(json.dumps(record))
        print(json.dumps(record), flush=True)

    save("headwise_mm" if mode == "headwise" else "torch.bmm")
    fn = headwise if mode == "headwise" else torch.bmm
    y = fn(a, b).cpu()
    again = fn(a, b).cpu()
    torch.cuda.synchronize()
    save("compare")
    fp32 = headwise(a.float(), b.float()).cpu()
    fp64 = torch.bmm(x.double(), z.double())
    tol = 0.003 if dtype == torch.float16 else 0.0003

    def errors(value, ref):
        diff = (value.double() - ref.double()).abs()
        return dict(bad=int((~(diff <= tol * (1 + ref.double().abs()))).sum()), maxabs=float(diff.max()))

    record.update(out=list(y.shape), elements=y.numel(), fp64=errors(y, fp64), eager=errors(y, fp32),
                  eager_vs_fp64=errors(fp32, fp64), equal_mm=torch.equal(y, headwise(a, b).cpu()),
                  repeated=torch.equal(again, y), inputs=torch.equal(a.cpu(), x) and torch.equal(b.cpu(), z))
    ok = (y.shape == fp32.shape and y.dtype == dtype and record["repeated"] and record["inputs"]
          and not record["eager"]["bad"] and not record["fp64"]["bad"])
    save("pass" if ok else "wrong")
    return int(not ok)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--mode", choices=["original", "repair", "headwise"], default="original")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="m75-") as temp:
        sys.exit(run(args.case, args.mode, Path(temp)))

