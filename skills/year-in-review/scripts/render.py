"""Render a standalone illustrated book from selected JSON fields. Python 3.10+."""
import argparse
import base64
import json
from html import escape
from pathlib import Path
from string import Template

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def field(record, key):
    if not isinstance(record, dict) or not isinstance(record.get(key), str) or not record[key].strip():
        raise ValueError(f"需要非空文本字段 {key}")
    return escape(record[key].strip())


def picture(record, root, seed):
    if "image" in record:
        rel = field(record, "image")
        path = Path(record["image"])
        if path.is_absolute() or path.drive or path.root or ".." in path.parts:
            raise ValueError("请用输入目录内的相对图片路径")
        src = (root / path).resolve(strict=True)
        if not src.is_relative_to(root) or not src.is_file() or src.stat().st_size > 12 * 1024**2:
            raise ValueError("图片须在输入目录内且每幅不超过 12 MiB")
        data = src.read_bytes()
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "png"
        elif data.startswith(b"\xff\xd8\xff"):
            mime = "jpeg"
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            mime = "webp"
        else:
            raise ValueError("请使用 PNG、JPEG 或 WebP")
        encoded = base64.b64encode(data).decode("ascii")
        return f'<img alt="{field(record, "title")}" src="data:image/{mime};base64,{encoded}">'
    # A different sun and crest for each page, drawn locally.
    x, y = ((294, 147), (140, 178), (253, 120), (343, 207))[seed % 4]
    crest = 185 + (seed * 37) % 80
    waves = "".join(
        f'<path d="M55 {339+i*7} q60 {-17+i} 130 0 t125 0 t135 0" />'
        for i in range(12)
    )
    return f'''<svg viewBox="0 0 500 500" aria-hidden="true">
    <defs><clipPath id="view{seed}"><circle cx="250" cy="250" r="216"/></clipPath></defs>
    <circle cx="250" cy="250" r="225" fill="none" stroke="currentColor"/>
    <g clip-path="url(#view{seed})">
    <circle cx="{x}" cy="{y}" r="107" fill="var(--sun)"/>
    <path fill="none" stroke="var(--paper)" stroke-width="5" d="M40 159h259m-115 13h190"/>
    <path fill="currentColor" d="M12 275L129 {crest}l63 49 43-23 42 31 99-62 125 98v137H12z"/>
    <path fill="var(--paper)" d="m12 332 180-58 99 42 82-68 125 38v196H12z"/>
    <path fill="currentColor" d="M0 300l166 19 43-17 110 12 181-45v256H0z"/>
    <g fill="none" stroke="var(--paper)" stroke-width="2.4">{waves}</g>
    <path fill="var(--sun)" d="M240 322h75l-11 10h-51zM279 257v60h-39z"/>
    <path fill="var(--paper)" d="M283 269v48h26z"/>
    <g fill="none" stroke="currentColor" stroke-width="4"><path d="M82 125q16-3 23 9q10-16 26-15m-17-16q11-3 16 5q7-10 18-10"/></g>
    </g></svg>'''


def render(raw, root, public=False):
    if not isinstance(raw, dict) or not isinstance(raw.get("chapters"), list):
        raise ValueError("需要 chapters 数组")
    meta = raw.get("public") if public else raw
    title, year, intro, ending = [field(meta, k) for k in ("title", "year", "intro", "ending")]
    sections, labels = [], []

    def page(tag, name, text, obj, label):
        i = len(sections)
        note = f'<aside>{field(obj, "note")}</aside>' if obj.get("note") else ""
        paragraphs = "".join(f"<p>{p}</p>" for p in text.splitlines() if p.strip())
        art = picture(obj, root, i)
        sections.append(f'''<section id="p{i}" aria-label="{label}">
        <div><em>{tag}</em><h1>{name}</h1>{paragraphs}{note}</div>
        <figure>{art}</figure></section>''')
        labels.append(f'<a href="#p{i}"><i>{i+1:02}</i>{label}</a>')

    page(year, title, intro, meta, "封面")
    for item in raw["chapters"]:
        if not isinstance(item, dict):
            raise ValueError("每一章都应是对象")
        if public and "public" not in item:
            continue
        r = item["public"] if public else item
        tag, name, text = [field(r, k) for k in ("when", "title", "text")]
        page(tag, name, text, r, name)
    if len(sections) == 1:
        raise ValueError("没有符合当前阅读范围的章节")
    page(year, "写在最后", ending, {}, "尾声")
    tpl = Template((ASSETS / "book.html").read_text(encoding="utf-8"))
    return tpl.substitute(title=title, year=year, pages="\n".join(sections), links="".join(labels))


def main():
    p = argparse.ArgumentParser(description="从选定文本生成单文件年鉴")
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--audience", choices=["private", "public"], default="private")
    a = p.parse_args()
    if a.output.suffix.lower() != ".html":
        p.error("输出扩展名须为 .html")
    try:
        raw = json.loads(a.input.read_text(encoding="utf-8-sig"))
        result = render(raw, a.input.resolve().parent, a.audience == "public")
        a.output.parent.mkdir(parents=True, exist_ok=True)
        with a.output.open("x", encoding="utf-8") as f:
            f.write(result)
    except FileExistsError:
        p.error("目标已存在，请指定新的输出文件名")
    except (ValueError, OSError) as e:
        p.error(str(e))
    print(f"已生成 {a.output}，范围 {a.audience}，未上传。")


if __name__ == "__main__":
    main()
