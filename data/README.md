# 知识库文档目录

将 **`.txt`** 或 **`.md`** 文件放在此目录（支持子文件夹），然后运行建库脚本。

## 添加新内容

1. 新建或复制文档到 `data/`，例如：
   - `changzheng_xiangjiang.md` — 湘江战役、长征
   - `zhonghuaminzu_gongtongti.md` — 铸牢中华民族共同体意识示范区
2. 在项目根目录执行：

```powershell
.\.venv\Scripts\python.exe scripts\ingest.py --recreate
```

3. 重启或刷新 Streamlit 问答页面。

## 写作建议

- 一篇文档一个主题，用小标题分段（##、###）
- 关键事实写清楚：时间、地点、人物、意义
- 文末可加「可检索问答示例」，列出常见问法与答案要点
- 单段不宜过长；系统会按约 500 字自动切块

## 更新已有文档

- **只改了文字**：重新运行 `ingest.py --recreate`
- **只新增文件**：也可 `--recreate`（推荐），避免旧碎片残留

## 暂不支持

- PDF、Word（需先转为 `.txt` / `.md`）
