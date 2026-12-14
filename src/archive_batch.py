"""Batch normalize explicitly mapped local workbooks; validate before publishing."""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from src.archive_normalizer import normalize
from src.research_library import library, KINDS

def batch(entries, raw, root):
    raw,root=Path(raw),Path(root)
    root.mkdir(parents=True,exist_ok=True)
    results=[]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)
        for kind in KINDS:
            if (root/kind).exists():
                shutil.copytree(root/kind,stage/kind)
        outputs=[]
        for entry in entries:
            filename=entry["filename"]
            name=entry["output"]
            kind=entry["kind"]
            if kind not in KINDS or Path(filename).name!=filename or Path(name).name!=name or not name.endswith(".csv"):
                raise ValueError("Invalid batch mapping")
            target=stage/kind/name
            if target.exists(): raise ValueError("Output already exists: "+name)
            data,manifest=normalize(raw/filename,**{k:v for k,v in entry.items() if k not in ("filename","output")})
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(data,encoding="utf-8")
            sidecar=target.with_suffix(".csv.manifest.json")
            sidecar.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
            outputs.extend([target,sidecar])
            results.append(dict(manifest,output=str(target.relative_to(stage))))
        for kind in KINDS: library(kind,stage)
        for target in outputs:
            dest=root/target.relative_to(stage)
            dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.exists(): raise ValueError("Destination already exists")
        for target in outputs:
            shutil.copyfile(target,root/target.relative_to(stage))
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument("manifest")
    p.add_argument("--raw",default="data/raw")
    p.add_argument("--output",default="data/research")
    a=p.parse_args()
    print(json.dumps(batch(json.loads(Path(a.manifest).read_text()),a.raw,a.output),indent=2))
if __name__=="__main__":
    main()
