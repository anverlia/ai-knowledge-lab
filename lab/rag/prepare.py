"""Fetch the exact public inputs. Usage: python prepare.py CACHE"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENC = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/"
QA = "https://huggingface.co/Xenova/distilbert-base-cased-distilled-squad/resolve/bdbb0a5e9c617c3c7ea9f3cbaf2be3ad871bcd7d/"
MULTI = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/"
GEN = "https://huggingface.co/Xenova/flan-t5-small/resolve/311454e83bc784267fd7eef5940ee854144abbec/"
RERANK = "https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/resolve/233902d25c440f23af6f7d6e94d2946bac0bee0a/"
URLS = {
    "dev-v2.0.json": "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json",
    "encoder.json": ENC + "tokenizer.json",
    "encoder.onnx": ENC + "onnx/model_quint8_avx2.onnx",
    "reader.json": QA + "tokenizer.json",
    "reader.onnx": QA + "onnx/model_quantized.onnx",
    "multi.json": MULTI + "tokenizer.json",
    "multi.onnx": MULTI + "onnx/model_quantized.onnx",
    "gen.json": GEN + "tokenizer.json",
    "gen-encoder.onnx": GEN + "onnx/encoder_model_quantized.onnx",
    "gen-decoder.onnx": GEN + "onnx/decoder_model_quantized.onnx",
    "reranker.json": RERANK + "tokenizer.json",
    "reranker.onnx": RERANK + "onnx/model_quint8_avx2.onnx",
}

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def main():
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    lock = HERE / "inputs.sha256.json"
    expected = json.loads(lock.read_text()) if lock.exists() else {}
    for name, url in URLS.items():
        dest = cache / name
        if not dest.exists():
            stage = dest.with_suffix(dest.suffix + ".part")
            with urllib.request.urlopen(url, timeout=90) as source, stage.open("wb") as sink:
                while block := source.read(1024 * 1024):
                    sink.write(block)
            if expected and digest(stage) != expected[name]:
                raise ValueError("Downloaded file checksum mismatch: " + name)
            stage.replace(dest)
        checksum = digest(dest)
        if expected and expected[name] != checksum:
            raise ValueError("Cached file checksum mismatch: " + name)
        print(name, checksum, flush=True)

if __name__ == "__main__":
    main()
