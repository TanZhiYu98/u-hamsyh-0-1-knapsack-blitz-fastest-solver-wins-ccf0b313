from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import process_time_ns


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import run


def measure(source, output, label):
    samples = []
    for _ in range(5):
        start = process_time_ns()
        run(source, output)
        samples.append((process_time_ns() - start) / 1_000_000)
    print(f"{label}: {median(samples):.3f} ms (min {min(samples):.3f}, max {max(samples):.3f})")


def benchmark(source):
    inputs = sorted(source.glob("*.in"))
    if not inputs:
        raise SystemExit(f"No .in files in {source}")
    with TemporaryDirectory(dir=ROOT) as directory:
        temp = Path(directory)
        output = temp / "output"
        output.mkdir()
        for file in inputs:
            single = temp / file.stem
            single.mkdir()
            (single / file.name).symlink_to(file)
            measure(single, output, file.name)
        measure(source, output, "total")


if __name__ == "__main__":
    benchmark(Path(sys.argv[1]).resolve())
