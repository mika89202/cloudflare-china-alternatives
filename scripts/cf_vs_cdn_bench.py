#!/usr/bin/env python3
"""
cf_vs_cdn_bench.py - 零依赖 Python 3 多域名延迟与稳定性对比脚本
用于在同一网络环境（尤其是晚高峰）量化对比 Cloudflare 与备选 CDN 线路的 TTFB 与 P95。

示例：
  python3 scripts/cf_vs_cdn_bench.py -n 5 https://example.com https://magacdn.com
"""

import argparse
import statistics
import time
import urllib.error
import urllib.request


def measure_once(url: str, timeout: float) -> tuple[bool, int, float, float]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; CDN-Bench/1.0)",
            "Accept": "*/*",
        },
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.getcode()
            resp.read(1)
            ttfb_ms = (time.perf_counter() - t0) * 1000.0
            resp.read()
            total_ms = (time.perf_counter() - t0) * 1000.0
            return True, status, ttfb_ms, total_ms
    except urllib.error.HTTPError as e:
        total_ms = (time.perf_counter() - t0) * 1000.0
        return True, e.code, total_ms, total_ms
    except Exception:
        total_ms = (time.perf_counter() - t0) * 1000.0
        return False, 0, total_ms, total_ms


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((p / 100.0) * (len(ordered) - 1)))))
    return ordered[idx]


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark TTFB and P95 latency across multiple CDN URLs.")
    parser.add_argument("urls", nargs="+", help="One or more target URLs to benchmark")
    parser.add_argument("-n", "--runs", type=int, default=5, help="Requests per URL (default: 5)")
    parser.add_argument("-t", "--timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    args = parser.parse_args()

    print("| Target URL | Success | Last Code | Avg TTFB (ms) | P95 TTFB (ms) | Avg Total (ms) |")
    print("| --- | --- | --- | --- | --- | --- |")

    for url in args.urls:
        ttfbs: list[float] = []
        totals: list[float] = []
        ok_count = 0
        last_code = 0

        for _ in range(args.runs):
            ok, code, ttfb, total = measure_once(url, args.timeout)
            last_code = code
            if ok:
                ok_count += 1
                ttfbs.append(ttfb)
                totals.append(total)

        avg_ttfb = f"{statistics.mean(ttfbs):.1f}" if ttfbs else "N/A"
        p95_ttfb = f"{percentile(ttfbs, 95):.1f}" if ttfbs else "N/A"
        avg_total = f"{statistics.mean(totals):.1f}" if totals else "N/A"
        print(f"| {url} | {ok_count}/{args.runs} | {last_code} | {avg_ttfb} | {p95_ttfb} | {avg_total} |")


if __name__ == "__main__":
    main()
