# 模型回答翻译工具

这个工具用于把研发给到的跑批 Excel 中的“模型回答”列抽取出来，交给豆包批量翻译，再把译文整理成可粘贴回 Excel 的翻译列。

## 适用流程

1. 把研发 Excel 放到 `../跑批结果/`。
2. 运行抽取脚本，生成：
   - `*_待翻译.csv`
   - `*_豆包待翻译.txt`
3. 把 `豆包批量翻译Prompt.md` 和 `*_豆包待翻译.txt` 内容一起发给豆包。
4. 将豆包返回结果保存为 `.txt`。
5. 运行回填脚本，生成可粘贴到 Excel 的 `translation_cn` 列。

## 抽取模型回答

在 `工具/` 目录运行：

```bash
python extract_model_outputs.py "../跑批结果/你的跑批结果.xlsx" --output-column "模型回答"
```

如果 Excel 里有 `case_id` 列：

```bash
python extract_model_outputs.py "../跑批结果/你的跑批结果.xlsx" --id-column "case_id" --output-column "模型回答"
```

如果工作表不是默认第一个表：

```bash
python extract_model_outputs.py "../跑批结果/你的跑批结果.xlsx" --sheet "Sheet1" --output-column "模型回答"
```

## 豆包翻译

打开：

```text
豆包批量翻译Prompt.md
```

把 Prompt 和生成的 `*_豆包待翻译.txt` 一起复制给豆包。

注意：豆包返回时必须保留类似 `[2|case_001]` 的编号行，这样后续才能按原 Excel 行号回填。

## 生成翻译列

把豆包返回结果保存成文本，例如：

```text
豆包返回译文.txt
```

然后运行：

```bash
python build_translation_column.py "豆包返回译文.txt"
```

输出文件会在 `翻译回填输出/`：

- `*_翻译列.csv`
- `*_翻译列.xlsx`

你可以把 `translation_cn` 这一列粘贴回原 Excel，或交给我继续合并到人评表。

## 关键约束

- 不要让豆包改编号行。
- 不要打乱顺序。
- 不要把翻译和人评混在同一步。
- 人评时保留葡萄牙语原文和中文译文两列。
