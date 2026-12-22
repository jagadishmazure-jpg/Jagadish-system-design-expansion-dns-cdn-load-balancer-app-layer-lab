import random
import pytest
from sd_edge.core import DnsCache, PullCdn, LoadBalancer, StatelessTier, versioned_name

def test_dns_ttl():
    now = [0]; c = DnsCache(clock=lambda: now[0])
    c.put("app.example", "203.0.113.10", ttl_seconds=60)
    assert c.resolve("app.example") == "203.0.113.10"
    now[0] = 61
    assert c.resolve("app.example") is None

def test_cdn_pull():
    cdn = PullCdn({"/logo.png": "img"})
    assert cdn.get("/logo.png")["source"].startswith("origin")
    assert cdn.get("/logo.png")["source"] == "edge"
    assert cdn.origin_fetches == 1
    with pytest.raises(KeyError): cdn.get("/missing.png")

def test_versioned_and_lb():
    assert versioned_name("logo.png", 8) == "logo.v8.png"
    lb = LoadBalancer(["a", "b", "c"])
    assert [lb.round_robin() for _ in range(3)] == ["a", "b", "c"]
    lb.mark_unhealthy("b")
    assert "b" not in [lb.round_robin() for _ in range(6)]
    lb.inflight.update({"a": 9, "c": 5})
    assert lb.least_connections() == "c"
    assert lb.power_of_two(rng=random.Random(7)) in ("a", "c")
    assert lb.ip_hash("198.51.100.7") == lb.ip_hash("198.51.100.7")

def test_dead_pool_and_stateless():
    lb = LoadBalancer(["a"]); lb.mark_unhealthy("a")
    with pytest.raises(ValueError): lb.round_robin()
    tier = StatelessTier(["web-1", "web-2", "web-3"])
    token = tier.login("learner", server="web-1")
    assert tier.add_to_cart(token, "course", server="web-3") == ["course"]
    with pytest.raises(ValueError): tier.add_to_cart("forged", "x", server="web-2")
