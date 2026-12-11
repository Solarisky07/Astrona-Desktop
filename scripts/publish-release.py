import hashlib, json, pathlib, subprocess, urllib.request, zipfile, io, re
manifest = json.loads(pathlib.Path("release-transfer.json").read_text())
root = pathlib.Path("release-assets")
root.mkdir(exist_ok=True)
repo = "Solarisky07/Astrona-Releases"
def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)
prepared = []
for item in manifest["releases"]:
    tag = item["tag"]
    match = re.fullmatch(r"(android-)?v([0-9]+[.][0-9]+[.][0-9]+)", tag)
    if not match:
        raise RuntimeError("Invalid release tag")
    version = match.group(2)
    android = bool(match.group(1))
    expected_names = set(item["files"])
    names = [f"Astrona-{version}-android.apk"] if android else [f"Astrona-{version}-Setup.exe", f"Astrona-{version}-win-x64-portable.zip"]
    required_names = set(names + [name + ".sha256" for name in names])
    if expected_names != required_names:
        raise RuntimeError("Missing or invalid release asset names")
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
    hashes = {}
    for name in names:
        file = folder / name
        checksum = pathlib.Path(str(file) + ".sha256").read_text().strip().split()
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        if len(checksum) != 2 or checksum[0].lower() != digest or checksum[-1] != name:
            raise RuntimeError("SHA-256 mismatch: " + name)
        hashes[name] = digest
    binary = folder / names[0]
    digest = hashes[binary.name]
    if not android:
        portable = folder / names[1]
        with zipfile.ZipFile(portable) as archive:
            members = {n.replace(chr(92), "/") for n in archive.namelist()}
            if not {"Astrona.exe", "resources/app.asar"}.issubset(members):
                raise RuntimeError("Portable archive missing executable or app bundle")
        if binary.stat().st_size < 10 * 1024 * 1024:
            raise RuntimeError("Incomplete Windows installer")
        print(portable.name, portable.stat().st_size, "SHA256", hashes[portable.name], flush=True)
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
    notes.write_text(item["notes"] + "\n\n" + "\n".join(f"- {name}: SHA-256 `{value}`" for name, value in hashes.items()) + "\n", encoding="utf-8")
    prepared.append((item, folder, expected_names, notes))
# All inputs have passed validation before any public release is changed.
for item, folder, expected_names, notes in prepared:
    existing = subprocess.run(["gh", "release", "view", item["tag"], "--repo", repo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if existing.returncode == 0:
        info = json.loads(gh("api", "repos/" + repo + "/releases/tags/" + item["tag"]))
        if not info["draft"]:
            raise RuntimeError("Release already published; refusing to overwrite")
    else:
        gh("release", "create", item["tag"], "--repo", repo, "--title", item["title"], "--notes-file", str(notes), "--draft", "--target", "main")
    gh("release", "upload", item["tag"], *[str(folder / name) for name in sorted(expected_names)], "--repo", repo, "--clobber")
    gh("release", "edit", item["tag"], "--repo", repo, "--draft=false", "--latest=" + ("true" if item["tag"].startswith("v") else "false"))
    info = json.loads(gh("api", "repos/" + repo + "/releases/tags/" + item["tag"]))
    assets = {asset["name"]: asset for asset in info["assets"]}
    if info["draft"] or not expected_names.issubset(assets):
        raise RuntimeError("Public release incomplete")
    for name in expected_names:
        file = folder / name
        asset = assets[name]
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        if asset["size"] != file.stat().st_size or asset.get("digest") != "sha256:" + digest:
            raise RuntimeError("Public release asset verification failed: " + name)
    print("Verified public release", info["html_url"], flush=True)
