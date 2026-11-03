"""Export an allowlisted public source snapshot for repository publication."""
import base64
import json
from pathlib import Path
import sys
import zipfile
from development_paths import build_tools_dir

ROOT = Path(__file__).resolve().parents[1]

LIBRARY_FILES = (
    "libs/LibStub/LibStub.lua",
    "libs/CallbackHandler-1.0/CallbackHandler-1.0.lua",
    "libs/CallbackHandler-1.0/LICENSE.txt",
    "libs/LibSharedMedia-3.0/LibSharedMedia-3.0.lua",
    "libs/LibSharedMedia-3.0/LICENSE.txt",
    "libs/README.md",
)


def entries():
    files = list(ROOT.glob("*.lua")) + [ROOT / name for name in ("Settings.xml", "MPlusLogs.toc", "LICENSE", "CODE-SIGNING.md", ".gitignore", "realm-slugs.json", "Start-Companion.vbs", "AGENTS.md", "CHANGELOG.md", "CHANGELOG.ru.md")]
    for directory, patterns in {"Locales": ["*.lua", "*.json", "README.md"], "tools": ["*.py", "*.pyw", "*.ps1", "requirements.txt", "oauth_client.json"],
        "Locales/Tutorial": ["deDE.lua", "esES.lua", "esMX.lua", "frFR.lua", "itIT.lua", "koKR.lua", "ptBR.lua", "zhCN.lua", "zhTW.lua"],
        "tools/assets": ["*.png", "*.ico", "*.svg", "*.wav"], "assets": ["*.tga"], "assets/dungeons": ["*.tga", "README.md"],
        "docs": ["tutorial.md"], "tools/companion_locales": ["*.json", "README.md"], "tests": ["*.py"], "packaging": ["*"], ".github/workflows": ["*.yml"]}.items():
        for pattern in patterns:
            files.extend((ROOT / directory).glob(pattern))
    files.extend([ROOT / "experiments/wcl-points-and-damage.json"])
    # Do not recursively glob a library directory: local media packs, caches or
    # private diagnostic files are not public addon sources.
    files.extend(ROOT / name for name in LIBRARY_FILES if (ROOT / name).is_file())
    for directory in ("v1", "published-v1"):
        for pattern in ("*.lua", "*.py", "README.md"):
            files.extend((ROOT / "tests/compatibility" / directory).glob(pattern))
    result = []
    for path in sorted(set(files)):
        if not path.is_file():
            raise ValueError(f"Missing source file: {path}")
        name = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() in {".png", ".ico", ".tga", ".wav"}:
            result.append({"path": name, "encoding": "base64", "content": base64.b64encode(path.read_bytes()).decode()})
        else:
            result.append({"path": name, "encoding": "utf-8", "content": path.read_text(encoding="utf-8-sig")})
    result.append({"path": "README.md", "encoding": "utf-8", "content": (ROOT / "packaging/README-public.md").read_text(encoding="utf-8")})
    return result


if __name__ == "__main__":
    data = entries()
    if sys.argv[1:] == ["--snapshot"]:
        output = build_tools_dir(ROOT) / "source-snapshot.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(data, ensure_ascii=True), encoding="utf-8")
        with zipfile.ZipFile(ROOT / "release-output/MPlusLogs-0.5.0-source.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for entry in data:
                content = base64.b64decode(entry["content"]) if entry["encoding"] == "base64" else entry["content"].encode()
                archive.writestr(entry["path"], content)
        print(len(data))
    else:
        snapshot = json.loads((build_tools_dir(ROOT) / "source-snapshot.json").read_text())
        index = int(sys.argv[1])
        print(json.dumps(snapshot[index:index+1], ensure_ascii=False))
