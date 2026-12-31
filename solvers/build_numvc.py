"""Build Cai's NuMVC 1.1 with a wall-clock cutoff and witness output."""
import hashlib
import io
from pathlib import Path
import subprocess
import urllib.request
import zipfile

BUILD = Path(__file__).resolve().parents[1] / "build"
URL = "https://lcs.ios.ac.cn/~caisw/Code/NuMVC_v2015.8.zip"
SHA256 = "39147c6caafc94cd78687d7c7075a117def401b0bd07c6cb48fd98ad8003dd40"


def main():
    root = BUILD / "NuMVC_heap"
    root.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=60) as stream:
        data = stream.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("NuMVC archive changed")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in ("numvc.cpp", "numvc.h", "basic.h", "my_heap.h"):
            source = archive.read("NuMVC_heap/" + name).decode("latin1")
            source = source.replace("if(infile==NULL)", "if(!infile)")
            if name == "numvc.cpp":
                source = "#include <chrono>\nauto began = std::chrono::steady_clock::now();\n" + source
                source = source.replace("if(elap_time >= cutoff_time)",
                    "if(std::chrono::steady_clock::now()-began >= std::chrono::seconds(cutoff_time))")
                source = source.replace("//\t\t\tprint_solution();", "print_solution();")
            (root / name).write_text(source)
    subprocess.run(["g++", "-O3", "-march=native", "-std=c++17", "numvc.cpp",
                    "-o", BUILD / "numvc"], check=True, cwd=root)


if __name__ == "__main__":
    main()
