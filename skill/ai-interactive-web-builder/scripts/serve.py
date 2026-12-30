#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地预览服务器：为 3D 手势互动网页项目提供正确的 MIME 类型。

为什么不能直接用 `python3 -m http.server`：
  - .m4a 默认返回 audio/mp4a-latm，浏览器会 ERR_ABORTED，音乐/音效加载失败；
  - .mjs 在部分环境返回错误类型，浏览器拒绝当作 ES module 执行；
  - .wasm / .task（MediaPipe 模型）需要正确的 MIME 才能加载。

用法：
  python3 serve.py [端口] [目录]
  例：python3 serve.py 8123 ./         # 服务当前目录
  例：python3 serve.py 8123 handcard   # 服务 handcard 目录

然后浏览器打开 http://127.0.0.1:8123/
"""
import http.server
import socketserver
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
DIRECTORY = sys.argv[2] if len(sys.argv) > 2 else "."


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map)
    extensions_map.update({
        # 音频 / 视频
        ".m4a": "audio/mp4",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".aac": "audio/aac",
        ".ogg": "audio/ogg",
        ".mp4": "video/mp4",
        ".webm": "video/webm",
        # ES 模块与 WebAssembly
        ".mjs": "text/javascript",
        ".js": "text/javascript",
        ".wasm": "application/wasm",
        # MediaPipe 模型
        ".task": "application/octet-stream",
        # 常用
        ".json": "application/json",
        ".css": "text/css",
        ".html": "text/html; charset=utf-8",
        ".glb": "model/gltf-binary",
        ".gltf": "model/gltf+json",
    })

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        # 开发期禁用缓存，避免改完代码浏览器还读旧版
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # 静默访问日志


if __name__ == "__main__":
    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        print(f"Serving {DIRECTORY} at http://127.0.0.1:{PORT}/")
        httpd.serve_forever()
