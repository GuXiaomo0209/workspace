# project001

用途：连接飞书开放平台，为后续读取或写入飞书数据提供基础入口。

## 当前假设

- 使用飞书自建应用连接。
- 凭证通过环境变量提供，不写入代码仓库。
- 第一阶段只建立连接能力，不预设具体业务流程。

## 目录

- `src/feishuClient.js`：飞书开放平台基础请求客户端。
- `.env.example`：本地环境变量示例。
- `docs/connection-plan.md`：接入链路和待确认事项。

## 本地配置

复制 `.env.example` 为 `.env`，填入飞书自建应用的凭证：

```text
FEISHU_APP_ID=
FEISHU_APP_SECRET=
```

## 运行

```bash
npm install
npm run check
```

`npm run check` 会尝试获取飞书 tenant access token，用于确认应用凭证是否可用。
