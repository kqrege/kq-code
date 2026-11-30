from pathlib import Path

def read_text(root, name):
    root = Path(root).resolve()
    name = Path(name)
    if name.is_absolute():
        raise ValueError('absolute path')
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError('path outside root')
    return path.read_text(encoding='utf-8')
