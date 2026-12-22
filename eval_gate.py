"""Eval gate: edge shortcuts that break safety must be rejected."""
import sys
sys.path.insert(0, "src")
from sd_edge.core import DnsCache, PullCdn, LoadBalancer, StatelessTier, versioned_name
def dead_pool():
    lb = LoadBalancer(["a"]); lb.mark_unhealthy("a"); return lb.round_robin()
def forged():
    return StatelessTier(["w1", "w2"]).add_to_cart("forged-token", "x", server="w1")
ATTACKS = [
    ("negative DNS TTL", lambda: DnsCache().put("a.example", "203.0.113.1", -5)),
    ("empty DNS answer", lambda: DnsCache().put("", "", 60)),
    ("CDN invents missing file", lambda: PullCdn({}).get("/nope.png")),
    ("asset version zero", lambda: versioned_name("logo.png", 0)),
    ("load balancer with no servers", lambda: LoadBalancer([])),
    ("route to dead pool", dead_pool),
    ("unknown server marked unhealthy", lambda: LoadBalancer(["a"]).mark_unhealthy("ghost")),
    ("forged session token", forged),
    ("empty client ip hash", lambda: LoadBalancer(["a"]).ip_hash("")),
]
fails = 0
for name, fn in ATTACKS:
    try:
        fn(); print(f"FAIL (accepted): {name}"); fails += 1
    except (TypeError, ValueError, KeyError):
        print(f"PASS (rejected): {name}")
assert LoadBalancer(["a", "b"]).round_robin() == "a"
print("PASS (honest routing accepted)")
print("GATE:", "PASS" if fails == 0 else f"FAIL {fails}")
sys.exit(1 if fails else 0)
