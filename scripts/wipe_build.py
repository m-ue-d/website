from pathlib import Path
import shutil

project_root = Path(__file__).resolve().parent.parent
BUILD_FOLDERS = ["build_native", "build_wasm"]


def wipe_build(folders=BUILD_FOLDERS):
    for folder_name in folders:
        folder = project_root / folder_name
        print(f"Clearing: {folder}")

        if folder.exists():
            for item in folder.iterdir():
                if item.is_dir() and not item.is_symlink():
                    shutil.rmtree(item)
                else:
                    item.unlink()
        else:
            folder.mkdir(parents=True)

    print("Build folders cleared.")


if __name__ == "__main__":
    wipe_build()
