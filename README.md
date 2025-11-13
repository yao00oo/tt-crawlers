# Social Metrics Aggregator

一个极简的 FastAPI + yt-dlp 应用，可以批量抓取 TikTok、YouTube（含 Shorts）以及 Instagram 视频的播放量、评论量、转发/分享量等基础指标。

## 使用方式

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 启动服务：
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
3. 浏览器打开 `http://localhost:8000`，在文本框中粘贴一个或多个链接（每行一个），然后点击“获取数据”。

后端使用 yt-dlp 直接解析视频页面，无需额外 API Key。抓取结果会区分成功与失败的链接并展示错误原因。
