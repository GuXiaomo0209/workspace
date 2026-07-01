const DEFAULT_BASE_URL = "https://open.feishu.cn/open-apis";

export class FeishuClient {
  constructor({
    appId = process.env.FEISHU_APP_ID,
    appSecret = process.env.FEISHU_APP_SECRET,
    baseUrl = process.env.FEISHU_BASE_URL || DEFAULT_BASE_URL,
  } = {}) {
    if (!appId || !appSecret) {
      throw new Error("Missing FEISHU_APP_ID or FEISHU_APP_SECRET.");
    }

    this.appId = appId;
    this.appSecret = appSecret;
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.tenantAccessToken = null;
  }

  async getTenantAccessToken() {
    const response = await fetch(`${this.baseUrl}/auth/v3/tenant_access_token/internal`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json; charset=utf-8",
      },
      body: JSON.stringify({
        app_id: this.appId,
        app_secret: this.appSecret,
      }),
    });

    const data = await response.json();

    if (!response.ok || data.code !== 0) {
      throw new Error(`Failed to get tenant access token: ${JSON.stringify(data)}`);
    }

    this.tenantAccessToken = data.tenant_access_token;
    return this.tenantAccessToken;
  }

  async request(path, options = {}) {
    const token = this.tenantAccessToken || await this.getTenantAccessToken();
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        Authorization: `Bearer ${token}`,
        ...options.headers,
      },
    });

    const data = await response.json();

    if (!response.ok || data.code !== 0) {
      throw new Error(`Feishu API request failed: ${JSON.stringify(data)}`);
    }

    return data;
  }
}
