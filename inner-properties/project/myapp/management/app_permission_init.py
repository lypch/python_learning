print(f"module: {__name__}")
print(f"file: {__file__}")


from pathlib import Path

current_file = Path(__file__).resolve()

print(f"current_file: {current_file}")

current_dir = current_file.parent

print(f"curernt_dir: {current_dir}")

config_file = current_file / "permission.json"

print(f"config_file: {config_file}")