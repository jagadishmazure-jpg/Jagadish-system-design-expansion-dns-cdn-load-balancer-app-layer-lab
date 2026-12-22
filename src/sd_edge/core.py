"""DNS TTL cache, CDN pull cache, load-balancer algorithms, stateless sessions."""
import hashlib, random

class DnsCache:
    def __init__(self, clock=lambda: 0):
        self.clock = clock; self.entries = {}
    def put(self, name, address, ttl_seconds):
        if not name or not address:
            raise ValueError("name and address are required")
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)) or ttl_seconds < 0:
            raise ValueError("ttl_seconds must be >= 0")
        self.entries[name] = (address, self.clock() + ttl_seconds)
    def resolve(self, name):
        hit = self.entries.get(name)
        if hit is None:
            return None
        address, expires = hit
        if self.clock() >= expires:
            del self.entries[name]; return None
        return address

class PullCdn:
    def __init__(self, origin):
        if not isinstance(origin, dict):
            raise TypeError("origin must be a dict of path -> content")
        self.origin = origin; self.edge = {}; self.origin_fetches = 0
    def get(self, path):
        if path in self.edge:
            return {"content": self.edge[path], "source": "edge"}
        if path not in self.origin:
            raise KeyError(f"origin has no {path!r}")
        self.origin_fetches += 1; self.edge[path] = self.origin[path]
        return {"content": self.edge[path], "source": "origin (first pull)"}
    def purge(self, path):
        self.edge.pop(path, None)

def versioned_name(name, version):
    if not name or "." not in name:
        raise ValueError("name must look like file.ext")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ValueError("version must be a positive int")
    stem, ext = name.rsplit(".", 1)
    return f"{stem}.v{version}.{ext}"

class LoadBalancer:
    def __init__(self, servers):
        if not servers:
            raise ValueError("need at least one server")
        self.servers = list(servers)
        self.healthy = {s: True for s in self.servers}
        self.inflight = {s: 0 for s in self.servers}
        self._rr = 0
    def _pool(self):
        pool = [s for s in self.servers if self.healthy[s]]
        if not pool:
            raise ValueError("no healthy servers")
        return pool
    def mark_unhealthy(self, server):
        if server not in self.healthy:
            raise ValueError(f"unknown server {server!r}")
        self.healthy[server] = False
    def round_robin(self):
        pool = self._pool(); pick = pool[self._rr % len(pool)]; self._rr += 1
        return pick
    def least_connections(self):
        return min(self._pool(), key=lambda s: self.inflight[s])
    def power_of_two(self, rng=None):
        pool = self._pool(); rng = rng or random.Random()
        picks = rng.sample(pool, k=min(2, len(pool)))
        return min(picks, key=lambda s: self.inflight[s])
    def ip_hash(self, client_ip):
        if not client_ip:
            raise ValueError("client_ip is required")
        pool = self._pool()
        digest = int(hashlib.sha256(client_ip.encode()).hexdigest(), 16)
        return pool[digest % len(pool)]

class StatelessTier:
    """Any server can serve any request: session lives in a shared store."""
    def __init__(self, servers):
        if len(servers) < 2:
            raise ValueError("stateless tier demo needs at least two servers")
        self.servers = list(servers); self.shared_sessions = {}
    def login(self, user, server):
        if server not in self.servers:
            raise ValueError(f"unknown server {server!r}")
        token = hashlib.sha256(f"{user}-session".encode()).hexdigest()[:12]
        self.shared_sessions[token] = {"user": user, "cart": []}
        return token
    def add_to_cart(self, token, item, server):
        if server not in self.servers:
            raise ValueError(f"unknown server {server!r}")
        if token not in self.shared_sessions:
            raise ValueError("unknown session token")
        self.shared_sessions[token]["cart"].append(item)
        return list(self.shared_sessions[token]["cart"])
