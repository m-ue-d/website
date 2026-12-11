import argparse
import os
import subprocess
import webbrowser
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
os.chdir(project_root)

native_build_dir = project_root / "build_native"
wasm_build_dir = project_root / "build_wasm"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run.py",
        description=(
            "Run the compiled native desktop game or serve the WebAssembly build locally."
        ),
        epilog=(
            "Target flags:\n"
            "  --native       Run the native desktop executable (default if neither flag is set)\n"
            "  --web          Start a local HTTP server and open the WebAssembly build in a browser\n\n"
            "Examples:\n"
            "  python3 .\\scripts\\run.py\n"
            "  python3 .\\scripts\\run.py --native\n"
            "  python3 .\\scripts\\run.py --native --config Release\n"
            "  python3 .\\scripts\\run.py --web\n"
            "  python3 .\\scripts\\run.py --web --port 8000"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--native",
        action="store_true",
        help="Run the native desktop build.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Serve the WebAssembly build over HTTP and open it in a browser.",
    )
    parser.add_argument(
        "-c",
        "--config",
        default="Debug",
        help=(
            "Build configuration used when locating multi-config native binaries "
            "(e.g., Debug, Release, RelWithDebInfo, MinSizeRel). Default: Debug."
        ),
    )
    parser.add_argument(
        "-p",
        "--port",
        type=int,
        default=8080,
        help="Local HTTP server port for --web. Default: 8080.",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open the browser when running --web.",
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


def run_native(config: str) -> None:
    exe_name = "game.exe" if os.name == "nt" else "game"
    candidates = [
        native_build_dir / config / exe_name,
        native_build_dir / exe_name,
    ]
    game_exe = next((p for p in candidates if p.exists()), None)

    if not game_exe:
        raise FileNotFoundError(
            f"Native binary not found in '{native_build_dir}' for config '{config}'.\n"
            f"Build it first with: python3 .\\scripts\\build.py --native --config {config}"
        )

    print(f"Launching native build ({config}): {game_exe}")
    subprocess.run([str(game_exe)], check=True)


def run_web(port: int, open_browser: bool) -> None:
    if not wasm_build_dir.exists():
        raise FileNotFoundError(
            f"WebAssembly build directory '{wasm_build_dir}' not found.\n"
            "Build it first with: python3 .\\scripts\\build.py --web"
        )

    html_files = sorted(wasm_build_dir.glob("*.html"))
    if not html_files:
        raise FileNotFoundError(
            f"No .html entry file found in '{wasm_build_dir}'.\n"
            "Build the WebAssembly target first with: python3 .\\scripts\\build.py --web"
        )

    entry_name = html_files[0].name
    url = f"http://localhost:{port}/{entry_name}"

    print(f"Serving '{wasm_build_dir}' at {url} (Press Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)

    subprocess.run(
        ["python", "-m", "http.server", str(port), "-d", str(wasm_build_dir)],
        check=True,
    )


def main() -> None:
    args = parse_args()

    if args.native and args.web:
        raise ValueError("Choose either --native or --web (or neither to default to --native).")

    config = normalize_config(args.config)

    if args.web:
        run_web(port=args.port, open_browser=not args.no_browser)
    else:
        run_native(config=config)


if __name__ == "__main__":
    main()