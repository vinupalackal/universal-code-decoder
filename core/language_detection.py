
import os
from typing import Optional

EXTENSION_MAP = {".py":"python",".c":"c",".cpp":"cpp",".rs":"rust",".js":"javascript",".ts":"typescript",".java":"java",".go":"go"}

def detect_language_heuristic(code: str, filename: Optional[str] = None) -> str:
    if filename:
        ext = os.path.splitext(filename)[1].lower()
        if ext in EXTENSION_MAP:
            return EXTENSION_MAP[ext]
    head = "\n".join(code.splitlines()[:40])
    if "fn main()" in head and "println!" in head:
        return "rust"
    if "#include" in head:
        return "c"
    if "package main" in head and "func main(" in head:
        return "go"
    if "public static void main" in head:
        return "java"
    if "def " in head and "import " in head:
        return "python"
    return "python"
