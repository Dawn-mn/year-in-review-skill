# 时光年鉴 · Year in Review（动态）

一份中文 Codex 技能。把你选定的笔记、经历和作品编成一本能翻页的插画小书，生成的 HTML 可以离线阅读，也可以用浏览器打印成 PDF。可指定文件夹，去敏后生成回顾。实际使用会发现插图个性化还是不错滴

![虚构样例《把晚风印下来》](preview.png)

样例里，一次意外的套色偏移，变成一本手工印刷小刊。人物和情节均为虚构。

## 给 Codex 的一句话

> 用 $year-in-review 把我选定的笔记做成年度回顾。从一个有意思的细节开篇，保留没完成的尝试，月份不确定就按主题排。先给我离线私用版。

安装时，把 [skills/year-in-review](skills/year-in-review) 整个文件夹放到个人技能目录 `~/.agents/skills/` 下，保留 `year-in-review/SKILL.md` 这层结构。也可以让 Codex 从这个仓库安装。

```text
用 $skill-installer 从 https://github.com/Dawn-mn/year-in-review-skill 安装 skills/year-in-review。
```

## 不接模型，先试排版

准备 Python 3.10 或更新版本，在仓库根目录运行下面的命令。Windows 上也可以把 `python` 换成 `py`。

```sh
python skills/year-in-review/scripts/render.py skills/year-in-review/assets/example.json output/demo.html
```

打开 `output/demo.html`，点目录、用左右键或在手机上滑动。打印时选择“另存为 PDF”，开启背景图形并关闭浏览器页眉页脚。再次生成请换一个文件名，脚本会保留已有文件。

## 从自己的材料开始

Codex 负责挑选片段、核对时间和写作。Python 脚本只读取给定的 JSON 和明确指定的插图，生成一本单文件小书。它不联网，不自动扫描电脑，无需配置 API 密钥。可以用自选图片替换默认的山海版画。章节数量和次序由你决定。

- [字段说明](skills/year-in-review/assets/format.md) 解释标题、时间标签、备注及图片路径。
- [虚构样例](skills/year-in-review/assets/example.json) 演示同一件事的两种写法。
- [技能说明](skills/year-in-review/SKILL.md) 记录从资料到成稿的流程。

## 分享前的第二份稿子

```sh
python skills/year-in-review/scripts/render.py skills/year-in-review/assets/example.json output/share.html --audience public
```

分享模式只取 `public` 对象里的显示字段，没有公开副本的章节会被跳过。它不会替你识别公开文案中的真实姓名，也不会去掉照片元数据。请核对生成物再分享。个人笔记、输入 JSON 和私用版建议放在仓库以外。

网页不含统计或托管服务。生成文件不会自动发布。可运行 `python -m unittest discover -s tests` 检查公开字段筛选、特殊字符处理、图片路径和章节数量。
