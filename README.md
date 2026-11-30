# 科研杂谈

[阅读科研杂谈](https://dgl-codes.github.io/research-notes/)

## 更新文章

在 [Wiki](https://github.com/DGL-codes/research-notes/wiki) 中新增或编辑 Markdown 页面，网站会自动重新发布。`Home`、`_Sidebar` 和 `LICENSE` 不计入文章目录。

如果通过 Git 批量更新 Wiki 后网站未刷新，可在 [Actions](https://github.com/DGL-codes/research-notes/actions/workflows/pages.yml) 中点击 **Run workflow** 手动发布。

## 本地预览

```bash
git clone https://github.com/DGL-codes/research-notes.wiki.git wiki
python3 -m venv .venv
.venv/bin/pip install -r website/requirements.txt
.venv/bin/python website/build.py wiki _site
python3 -m http.server 8000 --directory _site
```

在浏览器打开 http://localhost:8000。

## 许可

本仓库采用 [MIT License](LICENSE)。转载或分发时，请保留版权声明和许可声明。
