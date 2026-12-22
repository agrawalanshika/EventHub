from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import httpx
import numpy as np

from app.core.config import settings

LOCAL = "all-MiniLM-L6-v2"
CACHE = Path(__file__).resolve().parents[2] / ".models" / "minilm"
BASE = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/"
FILES = {
    "model.onnx": (
        "onnx/model_quint8_avx2.onnx",
        "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
    ),
    "tokenizer.json": (
        "tokenizer.json",
        "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    ),
}


def verify(download=False):
    for name, (remote, digest) in FILES.items():
        path = CACHE / name
        if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
            continue
        if not download:
            raise ValueError(
                "Missing or invalid MiniLM files. Run python -m app.rag setup"
            )
        CACHE.mkdir(parents=True, exist_ok=True)
        response = httpx.get(BASE + remote, follow_redirects=True, timeout=120)
        response.raise_for_status()
        if sha256(response.content).hexdigest() != digest:
            raise ValueError("Invalid encoder checksum")
        path.write_bytes(response.content)


@lru_cache(maxsize=1)
def encoder():
    import onnxruntime as rt
    from tokenizers import Tokenizer

    verify()
    tokenizer = Tokenizer.from_file(str(CACHE / "tokenizer.json"))
    tokenizer.no_truncation()
    tokenizer.enable_padding()
    options = rt.SessionOptions()
    options.intra_op_num_threads = 2
    return tokenizer, rt.InferenceSession(
        str(CACHE / "model.onnx"),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )


def local_vectors(texts):
    tokenizer, model = encoder()
    tokens = tokenizer.encode_batch(texts)
    ids = np.asarray([item.ids for item in tokens], dtype=np.int64)
    if any(len(item.ids) > 256 for item in tokens):
        raise ValueError("Text exceeds encoder token limit")
    mask = np.asarray([item.attention_mask for item in tokens], dtype=np.int64)
    hidden = model.run(
        None,
        {
            "input_ids": ids,
            "attention_mask": mask,
            "token_type_ids": np.zeros_like(ids),
        },
    )[0]
    weights = np.expand_dims(mask, axis=-1)
    return (np.asarray(hidden, dtype=np.float32) * weights).sum(axis=1) / weights.sum(
        axis=1
    )


class Embedder:
    def __init__(self):
        self.model = settings.embedding_model
        self.dimensions = settings.embedding_dimensions
        if self.model == LOCAL:
            if self.dimensions != 384:
                raise ValueError("MiniLM requires 384 dimensions")
        elif self.model in {"text-embedding-3-small", "text-embedding-3-large"}:
            if self.dimensions not in {384, 1536}:
                raise ValueError("Expected 384 or 1536 dimensions")
            if not settings.openai_api_key.get_secret_value():
                raise ValueError("Missing OPENAI_API_KEY")
            if not settings.openai_base_url.startswith("https://"):
                raise ValueError("HTTPS required")
        else:
            raise ValueError("Unsupported EMBEDDING_MODEL")

    def encode(self, texts: list[str]) -> list[list[float]]:
        output = []
        for i in range(0, len(texts), 16):
            batch = texts[i : i + 16]
            if self.model == LOCAL:
                vectors = local_vectors(batch)
            else:
                response = httpx.post(
                    settings.openai_base_url.rstrip("/") + "/embeddings",
                    timeout=30,
                    headers={
                        "Authorization": "Bearer "
                        + settings.openai_api_key.get_secret_value()
                    },
                    json={
                        "model": self.model,
                        "dimensions": self.dimensions,
                        "input": batch,
                    },
                )
                response.raise_for_status()
                records = sorted(
                    response.json()["data"], key=lambda item: item["index"]
                )
                if [item["index"] for item in records] != list(range(len(batch))):
                    raise ValueError("Incomplete embedding results")
                vectors = np.asarray(
                    [item["embedding"] for item in records], dtype=np.float32
                )
            if (
                vectors.shape != (len(batch), self.dimensions)
                or not np.isfinite(vectors).all()
            ):
                raise ValueError("Invalid embedding shape or values")
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            if (norms == 0).any():
                raise ValueError("Empty embedding")
            output.extend((vectors / norms).tolist())
        return output
