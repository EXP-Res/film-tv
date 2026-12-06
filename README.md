# classic-film-tv

按系列整理经典电影、剧集和动画，支持全站搜索片名、篇章、语言、字幕和视频格式。

## 本地预览

在仓库根目录运行 `python -m http.server 8000 --bind 127.0.0.1`，打开 `http://127.0.0.1:8000/`。

## 更新目录

- 在 `res/data.xlsx` 中编辑影视条目。`index` 工作表维护各系列的封面、概要和标签，各分类工作表维护对应的影视卡片。分类页编号沿用工作表顺序。
- 在 `res/README.md` 中调整站点名称、下载提示和 SEO 配置。模板位于 `templates/`，样式与交互位于 `docs/css/` 和 `docs/js/`。
- 使用 Python 3.10 或更新版本。运行 `python -m pip install -r py/requirements.txt` 安装依赖，再运行 `python py/generate_html.py`。生成的首页、`sections/`、`search-index.json`、`sitemap.xml` 和 `robots.txt` 一并纳入版本管理。提交到 `res` 分支时，GitHub Actions 也会执行生成。
