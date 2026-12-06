## 说明

修改下面的变量后，运行 `python py/generate_html.py` 重新生成站点。


### html 页面标题和提示

> 影响 `index.html`, `sections/*`

```
SITE_TITLE=九〇后的精选影视 - 导航主页

INDEX_TITLE=📺 九〇后的精选影视 📺

HEADER_EXPLANATION=本站所有资源下载均需 <a target="_blank" href="https://www.7-zip.org/">7-Zip</a> 工具解压<br/>如遇解压密码错误，可加 QQ 群 209442520 处理
```



### SEO 配置

> 首页标题与摘要取自下方配置，分类页摘要根据工作表中的作品生成。`SEO_DOMAIN` 同时用于规范网址、分享图、`sitemap.xml` 和 `robots.txt`。
> 目前没有影视条目的分类页会标记为 `noindex`，填入条目后重新生成即可进入站点地图。


```
SEO_TITLE=经典电影、剧集与动画目录｜九〇后的精选影视

SEO_DESCRIPTION=按系列浏览经典电影、剧集与动画，收录世界奇妙物语、哈利波特、数码暴龙等作品。可搜索片名和篇章，查看简介、语言、字幕、视频格式与下载信息。

SEO_AUTHOR=Classic Film & TV

SEO_DOMAIN=https://exp-res.github.io/film-tv/

SEO_IMAGE=./docs/movies.webp

SEO_LOCALE=zh_CN
```

