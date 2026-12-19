"""Collect manifest lengths and architecture KV estimates without pulling weights."""
import argparse
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gguf_kv

ROOT = Path(__file__).resolve().parents[1]


def manifest_size(tag):
    layers = gguf_kv.manifest(tag)[1]["layers"]
    if not layers or any(type(layer["size"]) is not int or layer["size"] <= 0 for layer in layers):
        raise ValueError(f"Invalid layers: {tag}")
    return sum(layer["size"] for layer in layers)


def files(repo):
    with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true", timeout=60) as response:
        return json.load(response)["siblings"]


def file_size(name, siblings):
    quant = name.split(":")[1].split()[0]
    pattern = re.compile(rf"-{re.escape(quant)}(?:-(\d+)-of-(\d+))?\.gguf$", re.I)
    parts = [(match, item["size"]) for item in siblings if (match := pattern.search(item["rfilename"]))]
    count = len(parts)
    if (not count or any(int(match[2] or 1) != count for match, _ in parts)
            or {int(match[1] or 1) for match, _ in parts} != set(range(1, count + 1))):
        raise ValueError(f"Missing or ambiguous GGUF shards: {name}")
    return sum(size for _, size in parts)


def sizes(data, pool):
    tags = {tag: tag for model in data["models"] for tag in model["tags"]}
    downloads = {}
    for build in data["variants"]:
        if build["install"] == "download + Modelfile":
            downloads[build["name"]] = build["name"].split(":")[0]
        else:
            tags[build["name"]] = build["install"]
    result = dict(zip(tags, pool.map(manifest_size, tags.values())))
    repos = {repo: files(repo) for repo in sorted(set(downloads.values()))}
    result.update({name: file_size(name, repos[repo]) for name, repo in downloads.items()})
    return result


def profiles(data, pool):
    refs = {model["name"]: next(tag for tag, info in model["tags"].items() if info["format"] == "gguf")
            for model in data["models"]}
    return dict(zip(refs, pool.map(gguf_kv.profile, refs.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new candidate snapshot for review")
    args = parser.parse_args()
    data = json.loads((ROOT / "candidates.json").read_text())
    with ThreadPoolExecutor(6) as pool:
        weights = sizes(data, pool)
        caches = profiles(data, pool)
    for model in data["models"] + data["variants"]:
        if "base" not in model:
            model["kv_bytes"] = caches[model["name"]]
        for tag, info in model["tags"].items():
            info["weight_bytes"] = weights[tag]
            info.pop("size_gb", None)
            info.pop("kv64k_gb", None)
    data["kv_note"] = data["kv_note"].replace("kv64k_gb: f16 K+V at 65536 tokens",
        "weight_bytes: manifest layer sum or download shard sum. kv_bytes: f16 K+V by context length")
    with args.output.open("x") as output:
        json.dump(data, output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
