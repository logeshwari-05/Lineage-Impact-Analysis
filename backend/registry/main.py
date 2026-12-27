
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import yaml
import shutil

app = FastAPI(title="Data Contract Registry")

CONTRACT_DIR = Path("contracts")
VERSION_DIR = CONTRACT_DIR / "versions"
VERSION_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
def home():
    return {"message": "Data Contract Registry is running"}


@app.post("/contracts/upload")
async def upload_contract(file: UploadFile = File(...)):
    if not file.filename.endswith((".yaml", ".yml")):
        raise HTTPException(400, "Only YAML files allowed")

    content = await file.read()

    try:
        data = yaml.safe_load(content)
        name = data["contract"]["name"]
        version = int(data["contract"]["version"])
        if not isinstance(data.get("columns"), dict):
            raise ValueError("Missing columns")
    except Exception as e:
        raise HTTPException(400, f"Invalid contract: {e}")

    folder = VERSION_DIR / name
    folder.mkdir(parents=True, exist_ok=True)

    target = folder / f"v{version}.yaml"

    if target.exists():
        raise HTTPException(409, "Version already exists")

    target.write_bytes(content)

    return {
        "message": "Contract uploaded",
        "name": name,
        "version": version
    }


@app.get("/contracts/{name}/active")
def get_active_contract(name: str):
    folder = VERSION_DIR / name

    if not folder.exists():
        raise HTTPException(404, "Contract not found")

    files = list(folder.glob("v*.yaml"))

    if not files:
        raise HTTPException(404, "No versions found")

    latest = max(files, key=lambda f: int(f.stem[1:]))

    return yaml.safe_load(latest.read_text())


@app.get("/contracts/{name}/versions")
def get_versions(name: str):
    folder = VERSION_DIR / name

    if not folder.exists():
        raise HTTPException(404, "Contract not found")

    return {
        "name": name,
        "versions": sorted(
            [f.stem for f in folder.glob("v*.yaml")]
        )
    }
