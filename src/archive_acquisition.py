"""Download explicitly mapped archive files; never infer vintage from filename."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen
from datetime import date

def acquire(entries, root, opener=urlopen):
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    results=[]
    for entry in entries:
        url=entry["url"]
        vintage=date.fromisoformat(entry["vintage"]).isoformat()
        name=entry["filename"]
        if Path(name).name!=name or Path(name).suffix.lower() not in (".xls",".xlsx"):
            raise ValueError("Invalid workbook filename")
        if urlparse(url).scheme!="https" or urlparse(url).hostname!="pages.stern.nyu.edu":
            raise ValueError("Only HTTPS NYU Stern archive URLs supported")
        try:
            with opener(url,timeout=30) as response:
                if urlparse(response.geturl()).hostname!="pages.stern.nyu.edu" or urlparse(response.geturl()).scheme!="https":
                    raise ValueError("Unexpected redirect")
                raw=response.read(50_000_001)
            magic=b"PK\x03\x04" if name.lower().endswith(".xlsx") else bytes.fromhex("d0cf11e0a1b11ae1")
            if len(raw)>50_000_000 or not raw.startswith(magic):
                raise ValueError("Invalid workbook signature or size")
            target=root/name
            if target.exists() and target.read_bytes()!=raw:
                raise ValueError("Existing workbook differs; refusing overwrite")
            target.write_bytes(raw)
            results.append(dict(entry,vintage=vintage,status="downloaded",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
        except Exception as exc:
            results.append(dict(entry,status="failed",error=str(exc)))
    (root/"acquisition.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument("manifest")
    p.add_argument("--output",default="data/raw")
    a=p.parse_args()
    results=acquire(json.loads(Path(a.manifest).read_text()),a.output)
    print(json.dumps(results,indent=2))
    raise SystemExit(int(any(r["status"]=="failed" for r in results)))
if __name__=="__main__":
    main()
