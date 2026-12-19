"""Package clean CI builds. Each invocation writes to a separate candidate directory."""
import argparse
import hashlib
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))["workspace"]["package"]["version"]
ICON = ROOT / "crates/app/assets"
LOGO = ROOT / "assets/branding/apollo-logo.png"


def run(*command, **kwargs):
    subprocess.run([str(x) for x in command], check=True, **kwargs)


def legal(destination, inventory):
    destination.mkdir(parents=True, exist_ok=True)
    for name in ["LICENSE", "NOTICE", "THIRD-PARTY.md"]:
        shutil.copyfile(ROOT / name, destination / name)
    for name in ["SBOM.cdx.json", "THIRD-PARTY-NOTICES.txt"]:
        shutil.copyfile(inventory / name, destination / name)
    if (inventory / "MPL-SOURCES.zip").is_file():
        shutil.copyfile(inventory / "MPL-SOURCES.zip", destination / "MPL-SOURCES.zip")


def archive(directory, output):
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as file:
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                member = zipfile.ZipInfo(path.relative_to(directory).as_posix(), (2000,1,1,0,0,0))
                member.compress_type = zipfile.ZIP_DEFLATED
                file.writestr(member, path.read_bytes())


def windows(stage, out, binary, inventory):
    payload = stage / "Apollo"
    legal(payload, inventory)
    for src, dest in [("apollo.exe","Apollo.exe"), ("apollo-home.exe","ApolloHome.exe")]:
        shutil.copyfile(binary / src, payload / dest)
    archive(payload, out / f"Apollo-{VERSION}-windows-x64.zip")
    installer = out / f"Apollo-{VERSION}-windows-x64-setup.exe"
    script = stage / "installer.nsi"
    # NSIS removes only files installed by this package.
    include = "\n".join(f'File "{p}"' for p in sorted(payload.iterdir()))
    remove = "\n".join(f'Delete "$INSTDIR\\{p.name}"' for p in sorted(payload.iterdir()))
    script.write_text((ROOT/"tools/installer.nsi.in").read_text().replace("@FILES@",include)
                      .replace("@DELETE@",remove).replace("@OUT@",str(installer)).replace("@ICON@",str(ICON/"apollo.ico"))
                      .replace("@VERSION@",VERSION),
                      encoding="utf-8-sig")
    run(os.environ.get("MAKENSIS","makensis"), "-V2" if os.name!="nt" else "/V2", script)


def linux(stage, out, binary, inventory):
    app = stage / "AppDir"
    usr = app/"usr"
    legal(usr/"share/doc/apollo", inventory)
    (usr/"bin").mkdir(parents=True)
    shutil.copy2(binary/"apollo", usr/"bin/apollo")
    icon = usr/"share/icons/hicolor/256x256/apps/apollo.png"
    icon.parent.mkdir(parents=True)
    run("convert",LOGO,"-resize","256x256",icon)
    desktop = usr/"share/applications/apollo.desktop"
    desktop.parent.mkdir(parents=True)
    desktop.write_text("[Desktop Entry]\nType=Application\nName=Apollo\nExec=apollo %f\nIcon=apollo\nCategories=Office;WordProcessor;\n")
    deb = stage/"deb"
    shutil.copytree(usr,deb/"usr")
    (deb/"DEBIAN").mkdir()
    (stage/"debian").mkdir()
    (stage/"debian/control").write_text("Source: apollo\nSection: editors\nPriority: optional\nMaintainer: Apollo Contributors <maintainers@example.invalid>\n\nPackage: apollo\nArchitecture: any\nDescription: Local document editor\n")
    shlibs = subprocess.check_output(["dpkg-shlibdeps","-O","-e"+str(usr/"bin/apollo")],cwd=stage,text=True).strip()
    dependencies = next(line.split("=",1)[1] for line in shlibs.splitlines() if line.startswith("shlibs:Depends="))
    (deb/"DEBIAN/control").write_text(f"Package: apollo\nVersion: {VERSION}\nArchitecture: amd64\nMaintainer: Apollo Contributors <maintainers@example.invalid>\nDepends: {dependencies}\nDescription: Offline Rust document editor\n")
    run("dpkg-deb","--root-owner-group","--build",deb,out/f"Apollo-{VERSION}-linux-amd64.deb")
    appimage = out/f"Apollo-{VERSION}-linux-x86_64.AppImage"
    run(os.environ["LINUXDEPLOY"],"--appdir",app,"-e",usr/"bin/apollo","-d",desktop,"-i",icon,"--output","appimage",
        env={**os.environ,"APPIMAGE_EXTRACT_AND_RUN":"1","OUTPUT":str(appimage),"ARCH":"x86_64"},cwd=stage)
    if not appimage.is_file():
        raise RuntimeError("AppImage builder did not produce the requested artifact")


def macos(stage, out, binary, inventory):
    app = stage/"Apollo.app"
    contents = app/"Contents"
    resources = contents/"Resources"
    legal(resources/"Licenses",inventory)
    executables = contents/"MacOS"
    executables.mkdir()
    shutil.copy2(binary/"apollo",executables/"Apollo")
    icons = stage/"Apollo.iconset"
    icons.mkdir()
    for size in [16,32,128,256,512]:
        for scale in (1,2):
            pixels = str(size*scale)
            run("sips","-z",pixels,pixels,LOGO,"--out",icons/f"icon_{size}x{size}{'@2x' if scale==2 else ''}.png",
                stdout=subprocess.DEVNULL)
    run("iconutil","--convert","icns",icons,"--output",resources/"Apollo.icns")
    with (contents/"Info.plist").open("wb") as file:
        plistlib.dump({"CFBundleExecutable":"Apollo","CFBundleIdentifier":"org.apollo.editor","CFBundleName":"Apollo",
            "CFBundleVersion":VERSION,"CFBundleShortVersionString":VERSION,"CFBundleIconFile":"Apollo.icns",
            "CFBundlePackageType":"APPL","NSHighResolutionCapable":True},file)
    identity = os.environ.get("APOLLO_MAC_APP_IDENTITY")
    run("codesign","--force","--sign",identity or "-",*(["--timestamp","--options","runtime"] if identity else []),app)
    run("codesign","--verify","--deep","--strict",app)
    run("ditto","-c","-k","--keepParent",app,out/f"Apollo-{VERSION}-macOS.app.zip")
    pkg = out/f"Apollo-{VERSION}-macOS.pkg"
    signature = os.environ.get("APOLLO_MAC_INSTALLER_IDENTITY")
    run("pkgbuild","--component",app,"--install-location","/Applications","--version",VERSION,
        "--identifier","org.apollo.editor",*(["--sign",signature] if signature else []),pkg)
    if profile := os.environ.get("APOLLO_NOTARY_PROFILE"):
        run("xcrun","notarytool","submit",pkg,"--keychain-profile",profile,"--wait")
        run("xcrun","stapler","staple",pkg)


def checksums(out):
    files = sorted(p for p in out.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    lines = []
    for path in files:
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream,"sha256").hexdigest()
        lines.append(f"{digest}  {path.name}\n")
    (out/"SHA256SUMS.txt").write_bytes("".join(lines).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=["windows","linux","macos","web","source"])
    parser.add_argument("output",type=Path)
    parser.add_argument("--binary",type=Path)
    parser.add_argument("--inventory",type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        parser.error("choose an empty output directory")
    if args.platform != "source" and (not args.binary or not args.inventory):
        parser.error("binary and inventory paths are required")
    with tempfile.TemporaryDirectory(prefix="apollo-pack-") as temp:
        stage = Path(temp)
        if args.platform == "source":
            run("git","archive","--format=zip",f"--prefix=Apollo-{VERSION}/",f"--output={out/f'Apollo-{VERSION}-source.zip'}","HEAD",cwd=ROOT)
            if args.inventory:
                shutil.copyfile(args.inventory/"SBOM.cdx.json",out/"SBOM.cdx.json")
        elif args.platform == "web":
            legal(stage,args.inventory)
            shutil.copyfile(args.binary/"Apollo.html",stage/"Apollo.html")
            archive(stage,out/f"Apollo-{VERSION}-web.zip")
        else:
            {"windows":windows,"linux":linux,"macos":macos}[args.platform](stage,out,args.binary.resolve(),args.inventory.resolve())
    checksums(out)
