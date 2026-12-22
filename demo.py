import sys
sys.path.insert(0, "src")
import random
from sd_edge.core import DnsCache, PullCdn, LoadBalancer, StatelessTier, versioned_name
now = [0]; dns = DnsCache(clock=lambda: now[0])
dns.put("app.example", "203.0.113.10", ttl_seconds=60)
print("DNS at t=0:", dns.resolve("app.example"))
now[0] = 61; print("DNS at t=61 (TTL expired):", dns.resolve("app.example"))
cdn = PullCdn({"/logo.png": "img-bytes"})
print("CDN first:", cdn.get("/logo.png"), "| second:", cdn.get("/logo.png"),
      "| origin fetches:", cdn.origin_fetches)
print("versioned asset:", versioned_name("logo.png", 8))
lb = LoadBalancer(["a", "b", "c"])
print("round robin:", [lb.round_robin() for _ in range(6)])
lb.inflight.update({"a": 9, "b": 1, "c": 5})
print("least connections:", lb.least_connections(),
      "| power of two:", lb.power_of_two(rng=random.Random(7)))
tier = StatelessTier(["web-1", "web-2", "web-3"])
token = tier.login("learner", server="web-1")
print("cart via a different server:", tier.add_to_cart(token, "course", server="web-3"))
