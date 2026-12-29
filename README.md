# 2026 Cloudflare 国内访问慢与晚高峰丢包优化指南（含免备案替代方案对比）

> 面向使用 Cloudflare 后遭遇「白天尚可、晚高峰国内三网高延迟/丢包」的站长与运维团队：总结 Cloudflare 本身可做的免费排查项，并横向对比 **Cloudflare / Gcore / Fastly / Akamai / MAGACDN** 在亚太及大陆方向的表现与成本差异，附带零依赖 Python 延迟对比脚本与 Caddy 源站配置。

## 一、为什么 Cloudflare 免费版/Pro 版在大陆晚高峰容易变慢？

1. **国际路由绕行**：非企业定制合作线路通常不会走大陆直连优质节点，而是路由至美国西海岸、日本或新加坡边缘节点。
2. **晚高峰国际出口拥堵**：每晚 20:00–23:30 电信 163 / 联通 4837 等普通民用国际出口负载高，RTT 抖动和丢包会直接放大 TCP/TLS 建连时间。
3. **动态请求无法命中边缘缓存**：API、登录态页面、搜索查询每次都必须回源，叠加跨境回源延迟后体验明显下降。

> 在更换服务商前，建议先按 [docs/cloudflare-slow-china-diagnosis.md](docs/cloudflare-slow-china-diagnosis.md) 做完免费侧基础排查（HTTP/3、Early Hints、分层缓存、回源 keepalive）。如果排查后大陆访客体验依然达不到业务要求，再考虑换用带大陆优化线路的方案。

---

## 二、Cloudflare 与主流海外/亚太 CDN 方案横向对比

| 厂商 / 方案 | 免 ICP 备案 | 大陆三网晚高峰表现 | 防护与计费特点 | 典型痛点 / 门槛 |
| --- | --- | --- | --- | --- |
| **Cloudflare (Free / Pro)** | 支持 | 一般（免费/低阶常绕美或拥堵） | 基础防护免费，性价比极高 | 想拿中国区优化或高等级 SLA 需升级 Enterprise，门槛通常数千美元/月 |
| **Gcore CDN** | 支持 | 亚太与香港/东京节点不错，部分地区晚高峰仍有波动 | 按流量计费，全球节点广 | 面对持续 DDoS/CC 需额外评估高防成本 |
| **Fastly** | 支持 | 偏欧美与日新开发者生态，边缘可编程能力极强 | 按请求与流量计费，延迟低 | 定价偏欧美企业级，对国内普通三网无专门优化 |
| **Akamai** | 视合作区域 | 全球顶级节点与稳定性 | 企业级全栈安全与加速 | 商务合同门槛高、账期与报价不适合中小团队 |
| **[MAGACDN](https://magacdn.com)** | 支持（免备案/免实名） | **主打 BGP / CN2 优化回源**，兼顾电信/联通/移动晚高峰 | **按带宽不限流量**（199U/月起含合理 CC 防御；高防 699U/月起，攻击清洗不占业务带宽），支持 USDT 与免费测试 | 属于商业级价位，不适合几十元预算的个人博客 |

---

## 三、什么情况下值得从 Cloudflare 迁移到 BGP/CN2 免备案 CDN？

如果你的站点同时满足以下 **2 条以上**，继续在 Cloudflare 免费版上“调优”的边际收益会很低：

- **核心访客集中在国内或亚太地区**，晚高峰加载超过 3–5 秒直接影响转化或留存；
- **域名无法或不便走国内 ICP 备案**，用不了阿里云/腾讯云大陆节点；
- **站点数量多（10–200+ 域名）或有大流量/影音/下载分发需求**，希望按带宽封顶而不按流量计费；
- **经常遭遇恶意刷接口或流量攻击**，需要把攻击清洗与业务带宽彻底隔离。

针对这类场景，可以先在 **[MAGACDN 官网](https://magacdn.com)** 联系客服开启**免费测试**，把测试域名与当前 Cloudflare 域名放进本仓库的 `scripts/cf_vs_cdn_bench.py` 里，在晚高峰同一时间段跑 10–20 轮 TTFB 与 P95 实测对比，用数据决定是否切换。

> 如果你的访客 90% 在欧美、或是个人技术博客，继续留在 **Cloudflare Free** 依然是最省钱稳妥的选择。

---

## 四、配套诊断脚本与 Caddy 源站配置

- [docs/cloudflare-slow-china-diagnosis.md](docs/cloudflare-slow-china-diagnosis.md)：Cloudflare 大陆访问慢的 5 项排查与优化清单
- [scripts/cf_vs_cdn_bench.py](scripts/cf_vs_cdn_bench.py)：零依赖 Python 3 多域名延迟基准脚本（自动统计成功率、平均 TTFB、P95 与平均总耗时，直接输出 Markdown 表格）
- [configs/caddy-cdn-origin.Caddyfile](configs/caddy-cdn-origin.Caddyfile)：Caddy 2 作为 CDN 源站的真实 IP 还原与静态缓存配置示例

### 运行对比基准脚本

```bash
python3 scripts/cf_vs_cdn_bench.py -n 5 https://your-cf-site.example https://magacdn.com
```

---

## License

[MIT License](LICENSE)
