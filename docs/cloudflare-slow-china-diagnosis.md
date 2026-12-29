# Cloudflare 大陆访问慢的 5 项免费排查清单

在花钱切换商业优化线路之前，先把以下 5 个零成本项排查完，往往能直接排除一半配置失误。

## 1. 先确认瓶颈在“边缘节点”还是“源站回源”

用浏览器的 Network 面板或 `curl` 查看 `cf-cache-status` 响应头：
- `HIT`：直接由 Cloudflare 边缘返回，若依然很慢，说明瓶颈在**用户到 Cloudflare 边缘节点的跨境链路**。
- `DYNAMIC` 或 `MISS`：请求穿过了 Cloudflare 回源，若耗时很长，要同时排查源站机房到 Cloudflare 回源节点的网络延迟与后端数据库查询耗时。

## 2. 给静态资源补齐 Cache-Control 与 Cache Rules

Cloudflare 默认只缓存常见静态后缀（JS/CSS/图片等），不缓存 HTML。如果站点以资讯、文档、落地页为主，可以在 Cloudflare **Cache Rules** 里为非登录态页面配置适当的边缘缓存 TTL，减少跨境回源次数。

## 3. 开启 HTTP/3 (QUIC) 与 0-RTT

在 **Speed → Optimization / Network** 中开启 HTTP/3 与 Brotli 压缩。在晚高峰存在轻度丢包的移动/联通网络下，QUIC 相比传统 TCP 有助于缓解队头阻塞。

## 4. 检查源站 SSL 模式与 Keep-Alive

- SSL/TLS 模式建议使用 **Full (strict)**，并确保源站开启 TLS 1.3 与 HTTP Keep-Alive。
- 避免在源站重复做不必要的 301/302 跳转（例如 `http -> https -> www` 连跳两次，每次跨海握手都要多花几百毫秒）。

## 5. 晚高峰分时段量化实测

不要只凭白天的一次打开速度做判断。建议在 **20:30–22:30** 用 [scripts/cf_vs_cdn_bench.py](../scripts/cf_vs_cdn_bench.py) 连续跑 10–20 轮，记录 P95 延迟与超时率。若 `HIT` 静态资源 P95 依然长期超过 1.5s–2s 或出现明显丢包，就属于跨境路由固有瓶颈，需要换用带大陆 BGP/CN2 优化线路的免备案方案。
