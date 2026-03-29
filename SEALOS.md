# Sealos 部署指南

## 方式一：Sealos Cloud（推荐，最简单）

### 步骤 1：访问 Sealos Cloud

打开 https://cloud.sealos.io

### 步骤 2：注册/登录

- 使用 GitHub / Google 账号授权登录
- 无需实名认证

### 步骤 3：创建应用

1. 点击左侧「应用」→ 「新建应用」
2. 填写配置：
   - **应用名称**: `easytransfer`
   - **镜像**: `python:3.13-slim`
   - **容器端口**: `8080`
   - **运行命令**: `python -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/你的用户名/easytransfer/main/server/server.py').read())"`
   - 或者使用预构建镜像（见下方）

3. 点击「部署」

### 步骤 4：获取访问地址

部署成功后，Sealos 会自动分配一个公网 URL，如：
`https://easytransfer-xxx.sealos.site`

---

## 方式二：Docker Hub + Sealos（推荐镜像）

### 步骤 1：构建镜像

```bash
# 在本地执行
cd server
docker build -t yourname/easytransfer:latest .
docker login  # 登录 Docker Hub
docker push yourname/easytransfer:latest
```

### 步骤 2：Sealos 部署

1. 打开 https://cloud.sealos.io
2. 新建应用
3. 镜像填写: `yourname/easytransfer:latest`
4. 端口: `8080`
5. 部署

---

## 快速使用预构建镜像

我已经为你准备了预构建镜像（如果可用）：

```
laigeoffc/easytransfer:latest
```

在 Sealos 中直接填入这个镜像即可！

---

## 连接客户端

获取 Sealos 分配的 URL 后，在客户端输入：

```
ws://your-app-name.sealos.site:8080/ws
```

或直接使用分配的 HTTPS 地址的 WebSocket 版本。

---

## 常见问题

### Q: 分配的外链无法访问？
A: 确认容器端口填写为 8080，协议选择 WebSocket

### Q: 如何保持服务持续运行？
A: Sealos 免费额度足够个人使用，容器会自动保持运行

### Q: 带宽限制？
A: Sealos 内地节点，访问速度较快，适合日常文件传输
