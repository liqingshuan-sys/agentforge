"""File read/write tools (sandboxed to current directory)."""

from pathlib import Path

from agentforge.tool import tool

SAFE_ROOT = Path.cwd()


@tool
def read_file(path: str) -> str:
    """
    Read a text file and return its contents.
    Only files under the current working directory are allowed.
    """
    full = (SAFE_ROOT / path).resolve()
    if not str(full).startswith(str(SAFE_ROOT)):
        return "错误: 不允许访问当前目录以外的文件"
    if not full.exists() or not full.is_file():
        return f"错误: 文件不存在 — {path}"
    try:
        return full.read_text(encoding="utf-8")
    except Exception as e:
        return f"读取失败: {e}"


@tool
def write_file(path: str, content: str) -> str:
    """
    Write content to a text file.
    Only files under the current working directory are allowed.
    """
    full = (SAFE_ROOT / path).resolve()
    if not str(full).startswith(str(SAFE_ROOT)):
        return "错误: 不允许访问当前目录以外的文件"
    try:
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(content, encoding="utf-8")
        return f"已写入 {len(content)} 字符到 {path}"
    except Exception as e:
        return f"写入失败: {e}"
