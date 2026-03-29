# EasyTransfer 服务器部署指南

## 方式一：本地测试

```bash
# 安装依赖
pip install aiohttp

# 启动服务器
cd server
python server.py
```

服务器默认运行在 `http://localhost:8080`

---

## 方式二：部署到免费云服务

### Railway（推荐）

1. 注册 [Railway.app](https://railway.app)
2. 创建新项目，选择 "Empty Project"
3. 点击 "New" -> "GitHub Repo" 或手动部署
4. 上传本目录的 `server/` 文件夹
5. Railway 会自动检测 Python 并启动
6. 获取分配的域名，如 `https://xxx.railway.app`

### Render

1. 注册 [Render.com](https://render.com)
2. 创建 "Web Service"
3. 连接到你的 GitHub 仓库或上传 server 文件
4. 设置：
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python server.py`
5. 完成后获取 URL

### Fly.io

1. 安装 flyctl
2. 在 server 目录执行 `fly init`
3. 修改 `fly.toml` 设置端口
4. 执行 `fly deploy`

---

## 服务器 API

- `GET /` - 服务器状态
- `GET /health` - 健康检查
- `WS /ws` - WebSocket 端点

---

## 客户端连接

将服务器地址填入客户端：
- 本地测试: `ws://localhost:8080`
- 云端部署: `ws://your-railway-domain.railway.app`

---

## 安全注意

- 服务器仅做数据中继，不存储任何文件
- 连接基于房间号，无认证
- 如需安全传输，建议在内网环境使用
