# Amazon VOC Analysis Skill

这是一个用于 Amazon Review / VOC 分析的 Codex Skill。它可以把评论、Excel/CSV/JSON review 数据，整理成中文咨询式 VOC Word 报告，覆盖购买驱动、满意驱动、抱怨驱动、产品机会、人群定位、价格带、Listing 与 A+ 页面方向。

## 安装

```bash
mkdir -p ~/.codex/skills
cp -R amazon-voc-analysis ~/.codex/skills/
```

安装后，在 Codex 中可以这样触发：

```text
用 amazon-voc-analysis 分析这些 review，并输出中文 Word VOC Report
```

## 输入

- Review 文本
- Excel / CSV / JSON review 文件
- ASIN 或类目 review 数据包

## 默认输出

- 中文 Word 版本完整 VOC Report
- 中间 Markdown / CSV 文件默认仅作为内部过程文件使用

## 目录

```text
amazon-voc-analysis/
  SKILL.md
  agents/
  references/
  scripts/
  assets/sample_data/
```

