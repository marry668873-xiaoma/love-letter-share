# 部署指南

> 从本地预览到公开链接的完整步骤，含踩坑记录。

## 目录

1. [本地预览](#1-本地预览)
2. [GitHub Pages 部署](#2-github-pages-部署)
3. [为什么不用 doubao.link](#3-为什么不用-doubao-link)
4. [版权与隐私](#4-版权与隐私)

---

## 1. 本地预览

用 `scripts/serve.py`（正确 MIME），**不要**用 `python3 -m http.server`：

```bash
python3 serve.py 8123 ./
# 浏览器打开 http://127.0.0.1:8123/
```

脚本支持两个参数：`端口` 和 `目录`。它把：
- `.m4a → audio/mp4`（否则音乐 ERR_ABORTED）
- `.mjs → text/javascript`（否则 ES module 拒绝执行）
- `.wasm → application/wasm`、`.task → application/octet-stream`（否则模型加载失败）

**存活探测**：用 `curl --max-time 6 http://127.0.0.1:8123/`，别让挂起的连接卡死单线程服务器。

---

## 2. GitHub Pages 部署

### 2.1 准备

- 一个 GitHub 账号（访客访问无需登录）。
- 本地 `git` 已初始化，代码全部提交。
- 若没有 `gh` CLI，可下载 `gh` 二进制，或用网页建仓库 + `git remote`。

### 2.2 步骤

```bash
# 1) 建公开仓库
gh repo create <repo-name> --public --source=. --push

# 2) 启用 Pages（main 分支根目录）
gh api --method POST repos/<owner>/<repo>/pages \
  -f "source[branch]=main" -f "source[path]=/"

# 3) 等待构建（约 60–90 秒），curl 验证
curl -s -o /dev/null -w "%{http_code}\n" https://<owner>.github.io/<repo>/
```

站点地址：`https://<owner>.github.io/<repo>/`。

### 2.3 push 401 的解决

`gh` 的 credential helper 在 `git push` 的 POST 阶段可能不带 Authorization 头（GET 能过、POST 401）。用 extraHeader 方式：

```bash
TOKEN=$(gh auth token)
git -c http.extraHeader="Authorization: Basic $(printf "%s:x-oauth-basic" "$TOKEN" | base64)" push origin main
```

### 2.4 缓存版本号

改 JS/CSS 后，把 HTML 里所有引用加版本号并递增（`main.js?v=25` → `?v=26`），否则访客浏览器缓存旧版。改完重新 push，GitHub Pages 自动重建。

### 2.5 终验清单

- `curl` 验证：`index.html`、各 `js/css`、`.mjs`、`.wasm`、`.task`、照片、音乐全部返回 200 且 MIME 正确。
- 浏览器打开线上链接：3D 场景初始化、ES module 动态加载成功、控制台零报错。
- 真实手势/摄像头仍需真机验证（自动化浏览器通常拿不到摄像头）。

---

## 3. 为什么不用 doubao.link

豆包 doubao.link（lark-cli `apps +deploy`）是「签名 URL + 302 重定向 CDN」机制，与本项目有 4 个致命冲突：

1. ES module 静态 `import` 相对路径丢失签名 → CDN 403。
2. `.mjs` 被返回 `binary/octet-stream` → 浏览器拒绝当 module 执行。
3. MediaPipe `FilesetResolver.forVisionTasks` 动态 fetch wasm 相对路径丢签名。
4. 模型 `.task` 动态 fetch 同理。

结果：页面只有静态标题+按钮，主程序不初始化。**结论**：这类项目必须用保持真实文件路径与正确 MIME 的标准静态托管（GitHub Pages / Netlify / Vercel / 对象存储静态网站）。

---

## 4. 版权与隐私

- **音乐版权**：使用指定歌曲前核查本地音源与授权状态；缺失时如实告知由用户提供，不用来源不明的录音。
- **照片隐私**：GitHub Pages 免费版仓库是公开的，照片公开可见，部署前**必须让用户知情并接受**。
- **访客隐私**：公众定制版里访客上传的照片只用 `URL.createObjectURL` 存本地内存，不上传、不写仓库，关闭页面即清除。
