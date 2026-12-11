import hashlib, json, pathlib, subprocess, urllib.request, zipfile, io, re
manifest = json.loads(pathlib.Path("release-transfer.json").read_text())
root = pathlib.Path("release-assets")
root.mkdir(exist_ok=True)
repo = "Solarisky07/Astrona-Releases"
def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)
prepared = []
for item in manifest["releases"]:
    expected_names = set(item["files"])
    if not expected_names or any(not re.fullmatch(r"Astrona-[0-9.]+-(?:Setup[.]exe|android[.]apk)(?:[.]sha256)?", n) for n in expected_names):
        raise RuntimeError("Invalid asset names")
    with urllib.request.urlopen(item["archive_url"], timeout=120) as response:
        blob = response.read()
    if hashlib.sha256(blob).hexdigest() != item["archive_sha256"]:
        raise RuntimeError("Archive SHA-256 mismatch")
    folder = root / item["tag"]
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        if set(archive.namelist()) != expected_names:
            raise RuntimeError("Unexpected archive contents: " + str(archive.namelist()))
        for name in expected_names:
            (folder / name).write_bytes(archive.read(name))
    binary = next(folder.glob("*.apk" if item["tag"].startswith("android-") else "*.exe"))
    checksum = pathlib.Path(str(binary) + ".sha256").read_text().strip().split()
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    if checksum[0].lower() != digest or checksum[-1] != binary.name:
        raise RuntimeError("Installer SHA-256 mismatch")
    if binary.suffix == ".apk":
        if "unsigned" in binary.name:
            raise RuntimeError("Refusing unsigned APK")
        with zipfile.ZipFile(binary) as apk:
            for required in ["classes.dex", "AndroidManifest.xml", "assets/www/index.html", "assets/www/__astrona/bridge.js"]:
                if required not in apk.namelist():
                    raise RuntimeError("Missing APK component: " + required)
    elif binary.read_bytes()[:2] != b"MZ":
        raise RuntimeError("Invalid Windows installer")
    print(binary.name, binary.stat().st_size, "SHA256", digest, flush=True)
    notes = folder / "release-notes.md"
    notes.write_text(item["notes"] + "\n\nSHA-256: `" + digest + "`\n", encoding="utf-8")
    prepared.append((item, folder, binary, digest, notes))
# All inputs have passed validation before any public release is changed.
for item, folder, binary, digest, notes in prepared:
    existing = subprocess.run(["gh", "release", "view", item["tag"], "--repo", repo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if existing.returncode == 0:
        info = json.loads(gh("api", "repos/" + repo + "/releases/tags/" + item["tag"]))
        if not info["draft"]:
            raise RuntimeError("Release already published; refusing to overwrite")
    else:
        gh("release", "create", item["tag"], "--repo", repo, "--title", item["title"], "--notes-file", str(notes), "--draft", "--target", "main")
    gh("release", "upload", item["tag"], str(binary), str(binary) + ".sha256", "--repo", repo, "--clobber")
    gh("release", "edit", item["tag"], "--repo", repo, "--draft=false", "--latest=" + ("true" if item["tag"].startswith("v") else "false"))
    info = json.loads(gh("api", "repos/" + repo + "/releases/tags/" + item["tag"]))
    assets = {asset["name"]: asset for asset in info["assets"]}
    asset = assets[binary.name]
    if info["draft"] or asset["size"] != binary.stat().st_size or asset.get("digest") != "sha256:" + digest:
        raise RuntimeError("Public release asset verification failed")
    print("Verified public release", info["html_url"], flush=True)
