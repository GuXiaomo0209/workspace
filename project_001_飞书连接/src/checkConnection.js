import { FeishuClient } from "./feishuClient.js";

try {
  const client = new FeishuClient();
  await client.getTenantAccessToken();
  console.log("Feishu connection check passed.");
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
