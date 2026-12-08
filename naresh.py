#!/usr/bin/env python3
"""Build tool for Naresh RenderDragon.

  python naresh.py setup [--apk FILE]                   get the compiler (downloaded) and the game materials (from the apk) ready
                         [--shaderc PATH] [--vanilla DIR]   ... or give them yourself
  python naresh.py check                                look for mistakes in the project files
  python naresh.py build [-p android]                   compile the materials only
  python naresh.py pack  [-p android]                   compile everything and make the .mcpack (no subpacks)

It needs Python 3.11 or newer and the lazurite package (pip install -r requirements.txt).
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python older than 3.11
    tomllib = None

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "shaders"
VANILLA = ROOT / "vanilla"
TOOLS = ROOT / "tools"
BUILD = ROOT / "build"
PLATFORMS = ("android", "ios", "windows", "all")


def fail(text):
    print("error: " + text)
    sys.exit(1)


def load_pack():
    if tomllib is None:
        fail("Python 3.11 or newer is needed to read pack.toml")
    with open(ROOT / "pack.toml", "rb") as f:
        return tomllib.load(f)


def find_shaderc(given):
    names = ["shaderc.exe", "shaderc"]
    candidates = [Path(given)] if given else [TOOLS / n for n in names]
    for c in candidates:
        if c.is_file():
            return c
    found = shutil.which("shaderc")
    if found:
        return Path(found)
    fail("shaderc was not found. Run: python naresh.py setup")


def compiler_env():
    """Environment for lazurite. On Termux shaderc needs libc++_shared.so, so it is
    copied next to the tools and that folder is added to LD_LIBRARY_PATH."""
    env = os.environ.copy()
    prefix = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"))
    lib = prefix / "lib" / "libc++_shared.so"
    if lib.is_file():
        TOOLS.mkdir(exist_ok=True)
        local = TOOLS / "libc++_shared.so"
        if not local.is_file():
            shutil.copy2(lib, local)
        old = env.get("LD_LIBRARY_PATH")
        env["LD_LIBRARY_PATH"] = str(TOOLS) + (":" + old if old else "")
    return env


def run_lazurite(args):
    cmd = [sys.executable, "-m", "lazurite"] + args
    print("$ " + " ".join(str(a) for a in cmd))
    result = subprocess.run(cmd, cwd=ROOT, env=compiler_env())
    if result.returncode != 0:
        fail("lazurite stopped with code %d" % result.returncode)


def material_names():
    return sorted(p.name for p in PROJECT.iterdir() if p.is_dir())


# setup

# GitHub repositories that publish the shaderc compiler for the game (tried in this order)
SHADERC_REPOS = ["veka0/bgfx-mcbe", "devendrn/bgfx-mcbe"]
GAME_PACKAGES = ["com.mojang.minecraftpe", "com.mojang.minecraftpe.preview"]
MATERIAL_RE = re.compile(r"assets/renderer/materials/([^/]+\.material\.bin)$")


def http_get(url, timeout=120):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "naresh-renderdragon-setup", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def host_words():
    """words that a shaderc download for this computer has in its name"""
    machine = platform.machine().lower()
    arch = ("aarch64", "arm64") if machine in ("aarch64", "arm64", "armv8l") else ("x86_64", "x64", "amd64")
    if "com.termux" in os.environ.get("PREFIX", "") or "ANDROID_ROOT" in os.environ:
        return ("android",), arch
    if sys.platform.startswith("win"):
        return ("windows", "win"), arch
    if sys.platform == "darwin":
        return ("macos", "mac", "darwin", "osx"), arch
    return ("linux",), arch


def pick_shaderc_asset(assets):
    oses, arches = host_words()
    best, best_score = None, 0
    for a in assets:
        name = a["name"].lower()
        if "shaderc" not in name or name.endswith((".sha256", ".sha1", ".md5", ".txt", ".sig")):
            continue
        score = 0
        if any(w in name for w in oses):
            score += 4
        if any(w in name for w in arches):
            score += 2
        if score > best_score:
            best, best_score = a, score
    return best if best_score >= 4 else None


def pick_program(names):
    """the file of the compiler inside an archive: the name has shaderc in it, or it is the only real file"""
    skip = (".txt", ".md", ".json", ".sha256", ".sha1", ".md5", ".sig", ".license", ".h", ".so")
    files = [n for n in names if not n.endswith("/") and not Path(n).name.startswith(".") and not n.lower().endswith(skip)]
    named = [n for n in files if "shaderc" in Path(n).name.lower()]
    if named:
        # a plain name (shaderc, shaderc.exe) comes first, then the shortest one
        named.sort(key=lambda n: (Path(n).name.lower() not in ("shaderc", "shaderc.exe"), len(Path(n).name)))
        return named[0]
    if len(files) == 1:
        return files[0]
    return None


def save_shaderc(name, data):
    """data is the downloaded file, it can be the program itself or an archive that holds it"""
    import io
    import tarfile
    TOOLS.mkdir(exist_ok=True)
    exe = "shaderc.exe" if sys.platform.startswith("win") else "shaderc"
    dst = TOOLS / exe
    low = name.lower()
    blob = None
    listing = []
    if low.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            listing = z.namelist()
            pick = pick_program(listing)
            if pick:
                blob = z.read(pick)
    elif low.endswith((".tar.gz", ".tgz", ".tar.xz", ".tar")):
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            members = {m.name: m for m in t.getmembers() if m.isfile()}
            listing = list(members)
            pick = pick_program(listing)
            if pick:
                blob = t.extractfile(members[pick]).read()
    else:
        blob = data
    if blob is None:
        fail("could not find the compiler in %s. It holds: %s" % (name, ", ".join(listing) or "nothing"))
    dst.write_bytes(blob)
    dst.chmod(dst.stat().st_mode | 0o111)
    print("shaderc is in %s" % dst)


def download_shaderc(url=None):
    import json as _json
    if url:
        print("downloading " + url)
        save_shaderc(url.split("?")[0].rsplit("/", 1)[-1], http_get(url))
        return
    errors = []
    for repo in SHADERC_REPOS:
        try:
            print("looking for shaderc in github.com/" + repo)
            releases = _json.loads(http_get("https://api.github.com/repos/%s/releases?per_page=10" % repo))
        except Exception as e:  # network or missing repository
            errors.append("%s: %s" % (repo, e))
            continue
        for rel in releases:
            asset = pick_shaderc_asset(rel.get("assets", []))
            if asset:
                print("downloading " + asset["name"])
                save_shaderc(asset["name"], http_get(asset["browser_download_url"]))
                return
        errors.append("%s: no shaderc file for this device in the releases" % repo)
    fail("could not download shaderc automatically:\n  " + "\n  ".join(errors) +
         "\nGet a shaderc file for your device yourself and run:\n"
         "  python naresh.py setup --shaderc /path/to/shaderc\n"
         "or, if you have the download link:\n"
         "  python naresh.py setup --shaderc-url LINK")


def materials_from_zip(zf, out, depth=0):
    """copy assets/renderer/materials/*.material.bin out of an apk (or a zip that holds apks)"""
    import io
    count = 0
    for n in zf.namelist():
        m = MATERIAL_RE.search(n)
        if m:
            (out / m.group(1)).write_bytes(zf.read(n))
            count += 1
    if count == 0 and depth < 2:
        for n in zf.namelist():
            if n.lower().endswith(".apk"):
                with zipfile.ZipFile(io.BytesIO(zf.read(n))) as inner:
                    count += materials_from_zip(inner, out, depth + 1)
                if count:
                    break
    return count


def find_installed_apks():
    """paths of the installed game, only works when the system lets this program read them"""
    paths = []
    for pkg in GAME_PACKAGES:
        for cmd in (["pm", "path", pkg], ["cmd", "package", "path", pkg]):
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            except (OSError, subprocess.SubprocessError):
                continue
            for line in res.stdout.splitlines():
                if line.startswith("package:"):
                    p = Path(line[len("package:"):].strip())
                    if p.is_file() and os.access(p, os.R_OK):
                        paths.append(p)
            if paths:
                return paths
    return paths


def import_materials(src):
    VANILLA.mkdir(exist_ok=True)
    bins = sorted(src.glob("*.material.bin"))
    jsons = sorted(src.glob("*.material.json"))
    if bins:
        # compact json copies of the game materials, used as the merge source
        run_lazurite(["serialize"] + [str(b) for b in bins] + ["-o", str(VANILLA)])
    for j in jsons:
        shutil.copy2(j, VANILLA / j.name)
    if not bins and not jsons:
        fail("no *.material.bin or *.material.json files in %s" % src)
    print("%d materials are in vanilla/" % len(list(VANILLA.glob("*.material.json"))))


def materials_from_apk(apks):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        total = 0
        for apk in apks:
            apk = Path(apk)
            if not apk.is_file():
                fail("%s is not a file" % apk)
            with zipfile.ZipFile(apk) as z:
                total += materials_from_zip(z, out)
            if total:
                break
        if total == 0:
            fail("no assets/renderer/materials/*.material.bin found in %s. "
                 "Use the apk of Minecraft (the base apk, or the .apks/.xapk that holds it)." % ", ".join(str(a) for a in apks))
        print("%d material files taken from the apk" % total)
        import_materials(out)


# public repositories that hold the material files of the game (tried in this order)
MATERIAL_REPOS = ["veka0/mcbe-shader-codebase"]
MATERIAL_FILE_RE = re.compile(r"\.material\.(bin|json)$")


def github_json(url):
    import json as _json
    return _json.loads(http_get(url))


def list_material_files(repo, ref, path="materials", depth=0):
    """(path, download_url) of every *.material.bin / *.material.json under path"""
    url = "https://api.github.com/repos/%s/contents/%s" % (repo, path)
    if ref:
        url += "?ref=" + ref
    found = []
    for e in github_json(url):
        if e["type"] == "file" and MATERIAL_FILE_RE.search(e["name"]) and e.get("download_url"):
            found.append((e["path"], e["download_url"]))
        elif e["type"] == "dir" and depth < 2:
            found += list_material_files(repo, ref, e["path"], depth + 1)
    return found


def download_materials():
    import tempfile
    errors = []
    for repo in MATERIAL_REPOS:
        refs = [None, "release/obfuscated", "main"]
        for ref in refs:
            try:
                print("looking for the game materials in github.com/%s %s" % (repo, ref or ""))
                files = list_material_files(repo, ref)
            except Exception as e:
                errors.append("%s %s: %s" % (repo, ref or "", e))
                continue
            if not files:
                errors.append("%s %s: no material files found" % (repo, ref or ""))
                continue
            # one file for every material name, a path with "android" in it is preferred
            chosen = {}
            for path, url in files:
                name = path.rsplit("/", 1)[-1]
                if name not in chosen or ("android" in path.lower() and "android" not in chosen[name][0].lower()):
                    chosen[name] = (path, url)
            with tempfile.TemporaryDirectory() as tmp:
                for name, (path, url) in sorted(chosen.items()):
                    (Path(tmp) / name).write_bytes(http_get(url))
                print("%d material files downloaded" % len(chosen))
                import_materials(Path(tmp))
            return True
    print("could not download the game materials: " + "; ".join(errors))
    return False


def cmd_setup(args):
    did = False

    # shaderc
    if args.shaderc:
        src = Path(args.shaderc)
        if not src.is_file():
            fail("%s is not a file" % src)
        TOOLS.mkdir(exist_ok=True)
        dst = TOOLS / src.name
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
        dst.chmod(dst.stat().st_mode | 0o111)
        print("shaderc copied to %s" % dst)
        did = True
    elif args.shaderc_url:
        download_shaderc(args.shaderc_url)
        did = True
    else:
        have = [TOOLS / n for n in ("shaderc", "shaderc.exe") if (TOOLS / n).is_file()] or shutil.which("shaderc")
        if have:
            print("shaderc is already there")
        else:
            download_shaderc()
            did = True

    # game materials
    if args.vanilla:
        src = Path(args.vanilla)
        if not src.is_dir():
            fail("%s is not a folder" % src)
        import_materials(src)
        did = True
    elif args.apk:
        materials_from_apk(args.apk)
        did = True
    elif not any(VANILLA.glob("*.material.json")):
        if download_materials():
            return
        apks = find_installed_apks()
        if apks:
            print("using the installed game: " + ", ".join(str(a) for a in apks))
            materials_from_apk(apks)
            did = True
        else:
            fail("the game materials are still missing and could not be downloaded.\n"
                 "Give the apk of Minecraft:\n"
                 "  python naresh.py setup --apk /path/to/minecraft.apk\n"
                 "(save the apk with an apk extractor app, on Termux run termux-setup-storage first and use\n"
                 " ~/storage/downloads/minecraft.apk), or give a folder with the material.bin files:\n"
                 "  python naresh.py setup --vanilla /path/to/folder")
    else:
        print("game materials are already in vanilla/")

    if not did:
        print("setup is complete, nothing to do")


# check

def parse_varying(path):
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(?:centroid\s+)?\w+\s+(\w+)\s*:\s*\w+", line)
        if m:
            names.add(m.group(1))
    return names


def cmd_check(args):
    problems = []
    pack = load_pack()
    names = material_names()
    for name in names:
        d = PROJECT / name
        for f in ("vertex.sc", "fragment.sc", "varying.def.sc", "config.json"):
            if not (d / f).is_file():
                problems.append("%s: %s is missing" % (name, f))
        for f in ("config.json", "material.json"):
            p = d / f
            if p.is_file():
                try:
                    json.loads(p.read_text(encoding="utf-8"))
                except ValueError as e:
                    problems.append("%s/%s is not valid json: %s" % (name, f, e))
        if (d / "varying.def.sc").is_file():
            known = parse_varying(d / "varying.def.sc")
            for stage in ("vertex.sc", "fragment.sc"):
                if not (d / stage).is_file():
                    continue
                for line in (d / stage).read_text(encoding="utf-8").splitlines():
                    s = line.strip()
                    if s.startswith("$input") or s.startswith("$output"):
                        for var in s.split(None, 1)[1].split(","):
                            var = var.strip()
                            if var and var not in known:
                                problems.append("%s/%s: %s is not in varying.def.sc" % (name, stage, var))
    project = json.loads((PROJECT / "project.json").read_text(encoding="utf-8"))
    listed = set(project["base_profile"]["include_patterns"])
    if listed != set(names):
        problems.append("project.json include_patterns does not match the material folders")
    if problems:
        for p in problems:
            print("problem: " + p)
        sys.exit(1)
    print("%d materials, no problems found" % len(names))
    if not any(VANILLA.glob("*.material.json")):
        print("note: vanilla/ is empty, run setup --vanilla before building")


# build

def compile_materials(platform, out_dir, shaderc, define=None, only=None):
    """Compile into out_dir. Returns the list of material names that were written."""
    out_dir.mkdir(parents=True, exist_ok=True)
    # lazurite runs in the repo folder, so the paths here are relative to it
    project = PROJECT.relative_to(ROOT).as_posix()
    cmd = ["build", project, "--shaderc", str(shaderc), "-p", platform, "-o", str(out_dir)]
    if define:
        cmd += ["-d", define]
    if only:
        cmd += ["-m"] + ["%s/%s" % (project, m) for m in only]
    run_lazurite(cmd)
    wanted = only or material_names()
    written = [m for m in wanted if (out_dir / (m + ".material.bin")).is_file()]
    if only and len(written) != len(only):
        # the material filter did not match, compile all and keep what is needed
        print("material filter gave no result, compiling all materials instead")
        everything = out_dir.parent / (out_dir.name + "_all")
        compile_materials(platform, everything, shaderc, define, None)
        for m in only:
            src = everything / (m + ".material.bin")
            if not src.is_file():
                fail("%s was not compiled" % m)
            shutil.copy2(src, out_dir / src.name)
        shutil.rmtree(everything)
        written = list(only)
    missing = [m for m in wanted if m not in written]
    if missing:
        fail("not compiled: " + ", ".join(missing))
    return written


def need_vanilla():
    if not any(VANILLA.glob("*.material.json")):
        fail("vanilla/ is empty. Run: python naresh.py setup --apk <minecraft.apk>")


def cmd_build(args):
    need_vanilla()
    shaderc = find_shaderc(args.shaderc)
    out = BUILD / "materials" / args.profile
    if out.exists():
        shutil.rmtree(out)
    compile_materials(args.profile, out, shaderc, args.define)
    print("materials are in %s" % out)


# pack

def make_manifest(pack):
    info = pack["pack"]
    return {
        "format_version": 2,
        "header": {
            "name": info["name"],
            "description": info["description"],
            "uuid": info["uuid"],
            "version": info["version"],
            "min_engine_version": info["min_engine_version"],
        },
        "modules": [{
            "type": "resources",
            "uuid": info["module_uuid"],
            "version": info["version"],
        }],
        "metadata": {"authors": info["authors"], "url": info.get("url", "")},
    }


def cmd_pack(args):
    need_vanilla()
    pack = load_pack()
    shaderc = find_shaderc(args.shaderc)
    info = pack["pack"]

    folder = BUILD / "pack"
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)

    # assets and notices
    for item in (ROOT / "assets").iterdir():
        if item.is_dir():
            shutil.copytree(item, folder / item.name)
        else:
            shutil.copy2(item, folder / item.name)
    shutil.copy2(ROOT / "NOTICE.md", folder / "NOTICE.txt")
    shutil.copy2(ROOT / "LICENSE-ESBE", folder / "LICENSE-ESBE.txt")

    # main pack
    print("main pack")
    compile_materials(args.profile, folder / "renderer" / "materials", shaderc)

    (folder / "manifest.json").write_text(json.dumps(make_manifest(pack), indent=2), encoding="utf-8")

    version = ".".join(str(v) for v in info["version"])
    out_name = "%s-%s-%s.mcpack" % (info["name"].replace(" ", "-"), version, args.profile)
    out_path = Path(args.output) if args.output else BUILD / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            name = p.relative_to(folder).as_posix()
            if p.is_dir():
                z.write(p, name + "/")  # keeps empty folders
            else:
                z.write(p, name)
    print("pack written: %s" % out_path)


def main():
    parser = argparse.ArgumentParser(description="Naresh RenderDragon build tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("setup", help="copy shaderc and the game materials into the project")
    p.add_argument("--shaderc", help="path of the shaderc compiler (without it, setup downloads one)")
    p.add_argument("--shaderc-url", help="download link of a shaderc file or archive")
    p.add_argument("--apk", nargs="+", help="apk of Minecraft (or .apks/.xapk), the game materials are taken from it")
    p.add_argument("--vanilla", help="folder with the game *.material.bin (or *.material.json) files")
    p.set_defaults(func=cmd_setup)

    p = sub.add_parser("check", help="look for mistakes in the project files")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("build", help="compile the materials")
    p.add_argument("-p", "--profile", default="android", choices=PLATFORMS)
    p.add_argument("-d", "--define", help="extra macro, for example QUALITY_LOW")
    p.add_argument("--shaderc", help="path of the shaderc compiler")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("pack", help="make the .mcpack")
    p.add_argument("-p", "--profile", default="android", choices=PLATFORMS)
    p.add_argument("-o", "--output", help="output file")
    p.add_argument("--shaderc", help="path of the shaderc compiler")
    p.set_defaults(func=cmd_pack)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
