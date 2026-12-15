import argparse
import os
import shutil
import subprocess
from pathlib import Path

from wipe_build import wipe_build
from generate_sources import generate_sources

project_root = Path(__file__).resolve().parent.parent
os.chdir(project_root)

emsdk_root = Path(os.environ.get("EMSDK", r"C:\emsdk"))
native_build_dir = project_root / "build_native"
wasm_build_dir = project_root / "build_wasm"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build native and/or WebAssembly targets."
    )
    parser.add_argument(
        "-c",
        "--config",
        default="Debug",
        help="CMake build type / config (e.g., Debug, Release, RelWithDebInfo, MinSizeRel). Default: Debug",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Wipe build directories before building.",
    )
    parser.add_argument(
        "--native",
        action="store_true",
        help="Build only the native target.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Build only the WebAssembly target.",
    )
    return parser.parse_args()

def normalize_config(raw: str) -> str:
    presets = {
        "debug": "Debug",
        "release": "Release",
        "relwithdebinfo": "RelWithDebInfo",
        "minsizerel": "MinSizeRel",
    }
    return presets.get(raw.strip().lower(), raw.strip())


def load_emsdk_env(sdk_dir: Path) -> dict[str, str]:
    env = os.environ.copy()

    if shutil.which("emcmake", path=env.get("PATH")) or shutil.which(
        "emcmake.bat", path=env.get("PATH")
    ):
        return env

    local_bat = project_root / "emsdk" / "upstream" / "emscripten" / "emcmake.bat"
    if local_bat.exists():
        env["PATH"] = f"{local_bat.parent};{env.get('PATH', '')}"
        return env

    env_bat = sdk_dir / "emsdk_env.bat"
    if not env_bat.exists():
        raise FileNotFoundError(
            f"'emcmake' not found in PATH and '{env_bat}' does not exist. "
            "Install and activate Emscripten in C:\\emsdk first."
        )

    result = subprocess.run(
        f'"{env_bat}" && set',
        shell=True,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        details = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(
            f"'{env_bat}' exited with code {result.returncode}.\n{details}"
        )

    for line in result.stdout.splitlines():
        if "=" in line and not line.startswith(" "):
            key, value = line.split("=", 1)
            if key.isidentifier() or key.replace("_", "").isalnum():
                env[key] = value

    emscripten_bin = sdk_dir / "upstream" / "emscripten"
    if emscripten_bin.is_dir():
        current_path = env.get("PATH", "")
        if str(emscripten_bin).lower() not in current_path.lower():
            env["PATH"] = f"{sdk_dir};{emscripten_bin};{current_path}"

    if not (
        shutil.which("emcmake", path=env.get("PATH"))
        or shutil.which("emcmake.bat", path=env.get("PATH"))
    ):
        raise RuntimeError(
            f"Loaded '{env_bat}', but 'emcmake' was still not found on PATH. "
            f"Expected '{emscripten_bin / 'emcmake.bat'}'."
        )

    return env


def require_ninja(env: dict[str, str]) -> str:
    ninja_exe = shutil.which("ninja", path=env.get("PATH")) or shutil.which(
        "ninja.exe", path=env.get("PATH")
    )
    if not ninja_exe:
        raise RuntimeError(
            "Ninja was not found on PATH, which is required for the WebAssembly build.\n"
            "How to install Ninja on Windows:\n"
            "  1. WinGet:  winget install -e --id Ninja-build.Ninja\n"
            "  2. Scoop:   scoop install ninja\n"
            "  3. Manual:  Download ninja-win.zip from https://github.com/ninja-build/ninja/releases "
            "and add the folder containing ninja.exe to PATH.\n"
            "Then restart your terminal and run the build again."
        )
    return ninja_exe


def main() -> None:
    # generate_sources()

    args = parse_args()
    config = normalize_config(args.config)

    build_native = args.native or not args.web
    build_web = args.web or not args.native

    if args.clean:
        wipe_build()

    print(f"Starting [Build] (config={config})...")

    if build_native:
        native_commands = [
            ["cmake", "-B", str(native_build_dir), f"-DCMAKE_BUILD_TYPE={config}"],
            ["cmake", "--build", str(native_build_dir), "--config", config, "-j"],
        ]
        for command in native_commands:
            print(f"Running: {' '.join(command)}")
            subprocess.run(command, check=True)

    if build_web:
        wasm_env = load_emsdk_env(emsdk_root)
        require_ninja(wasm_env)

        emcmake_cmd = (
            shutil.which("emcmake", path=wasm_env.get("PATH"))
            or shutil.which("emcmake.bat", path=wasm_env.get("PATH"))
            or "emcmake"
        )

        wasm_commands = [
            [
                emcmake_cmd,
                "cmake",
                "-G",
                "Ninja",
                "-B",
                str(wasm_build_dir),
                f"-DCMAKE_BUILD_TYPE={config}",
            ],
            ["cmake", "--build", str(wasm_build_dir), "--config", config, "-j"],
        ]
        for command in wasm_commands:
            print(f"Running: {' '.join(command)}")
            subprocess.run(command, env=wasm_env, check=True)

    print("...[Build] Done")


if __name__ == "__main__":
    main()