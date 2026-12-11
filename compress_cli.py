"""交互式 Huffman 压缩/解压命令行工具。

流程：
  1. 提示输入要压缩的文件路径，回车结束；
  2. 询问是否分别进行单/双字节压缩（y/n，不区分大小写）；
     - y：单字节和双字节各压缩一份；
     - n：进一步选择 1=单字节、2=双字节；
  3. 压缩文件与解压文件都放到原文件同目录下新创建的子文件夹中；
  4. 压缩完成后询问是否解压（y/n），解压结果也放进该子文件夹。
"""

import os
import sys

from huffman import decoder, encoder


def _read_path() -> str:
    while True:
        path = input("请输入要压缩的文件路径：").strip().strip('"')
        if not path:
            print("路径不能为空，请重新输入。\n")
            continue
        if not os.path.isfile(path):
            print(f"文件不存在：{path}，请重新输入。\n")
            continue
        return path


def _ask_yes_no(prompt: str) -> bool:
    while True:
        ans = input(prompt).strip().lower()
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False
        print("输入无效，请输入 y 或 n。\n")


def _read_bytes(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def _compress(input_path: str, out_dir: str, mode: str, max_len: int = 0) -> str:
    """压缩单个文件，返回输出文件路径。mode: 'byte' 或 'pair'。"""
    data = _read_bytes(input_path)
    width = 2 if mode == "pair" else 1
    res = encoder.encode(data, width=width, max_len=max_len)

    base = os.path.splitext(os.path.basename(input_path))[0]
    suffix = "pair" if mode == "pair" else "byte"
    out = os.path.join(out_dir, f"{base}_{suffix}.bin")
    with open(out, "wb") as f:
        f.write(res.blob)

    n = len(data)
    label = "双字节" if width == 2 else "单字节"
    print(f"\n[{label}压缩]")
    print(f"  输入文件 : {input_path}")
    print(f"  原始大小 : {n} 字节")
    print(f"  压缩大小 : {len(res.blob)} 字节")
    print(f"  压缩率   : {len(res.blob) / n * 100:.2f}%（占原大小）")
    print(f"  输出文件 : {out}")
    return out


def _decompress(compressed_path: str, out_dir: str, ext: str = "") -> str:
    """解压单个压缩文件，返回还原文件路径。ext 为原文件扩展名（含点，如 .doc）。"""
    blob = _read_bytes(compressed_path)
    data, _ = decoder.decode(blob)

    base = os.path.splitext(os.path.basename(compressed_path))[0]
    out = os.path.join(out_dir, f"{base}_restored{ext}")
    with open(out, "wb") as f:
        f.write(data)

    print(f"\n[解压]")
    print(f"  输入文件 : {compressed_path}")
    print(f"  还原大小 : {len(data)} 字节")
    print(f"  输出文件 : {out}")
    return out


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 50)
    print("Huffman 编码与无损压缩 · 交互式压缩/解压工具")
    print("=" * 50 + "\n")

    input_path = _read_path()

    # 在原文件同目录下另建一个输出子文件夹
    src_dir = os.path.dirname(os.path.abspath(input_path))
    base = os.path.splitext(os.path.basename(input_path))[0]
    out_dir = os.path.join(src_dir, f"{base}_huffman_output")
    os.makedirs(out_dir, exist_ok=True)
    print(f"\n输出文件夹 : {out_dir}")

    both = _ask_yes_no("\n是否分别进行单字节和双字节压缩？(y/n)：")

    compressed_files = []
    if both:
        compressed_files.append(_compress(input_path, out_dir, "byte"))
        compressed_files.append(_compress(input_path, out_dir, "pair", max_len=16))
    else:
        while True:
            choice = input("\n请选择压缩方式：\n  1、单字节压缩\n  2、双字节压缩\n请输入数字 (1/2)：").strip()
            if choice == "1":
                compressed_files.append(_compress(input_path, out_dir, "byte"))
                break
            if choice == "2":
                compressed_files.append(_compress(input_path, out_dir, "pair", max_len=16))
                break
            print("输入无效，请输入 1 或 2。")

    print("\n压缩完成。")

    # 询问是否解压
    if _ask_yes_no("\n是否解压刚才的压缩文件？(y/n)："):
        orig_ext = os.path.splitext(os.path.basename(input_path))[1]
        for cf in compressed_files:
            _decompress(cf, out_dir, orig_ext)
        print("\n解压完成。")

    print(f"\n全部完成，压缩与解压文件已保存到：{out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
