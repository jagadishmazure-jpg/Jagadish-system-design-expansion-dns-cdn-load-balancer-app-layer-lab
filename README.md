# DNS, CDN, Load Balancers and the Application Layer Lab

By Aventure Cloud

A small, offline, standard-library-only Python lab. No cloud resources are
created and nothing here needs a network connection. Learners work through
our Confluence pages and this portfolio lab together, from basic to expert.

## Run it

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q
```

## Demo output (real run)

```text
DNS at t=0: 203.0.113.10
DNS at t=61 (TTL expired): None
CDN first: {'content': 'img-bytes', 'source': 'origin (first pull)'} | second: {'content': 'img-bytes', 'source': 'edge'} | origin fetches: 1
versioned asset: logo.v8.png
round robin: ['a', 'b', 'c', 'a', 'b', 'c']
least connections: b | power of two: b
cart via a different server: ['course']
```

## Eval gate output (real run)

```text
PASS (rejected): negative DNS TTL
PASS (rejected): empty DNS answer
PASS (rejected): CDN invents missing file
PASS (rejected): asset version zero
PASS (rejected): load balancer with no servers
PASS (rejected): route to dead pool
PASS (rejected): unknown server marked unhealthy
PASS (rejected): forged session token
PASS (rejected): empty client ip hash
PASS (honest routing accepted)
GATE: PASS
```

## Test output (real run)

```text
   Building jagadish-system-design-expansion-dns-cdn-load-balancer-app-layer-lab @ file:///home/hatch/workspace/github-scaffolds/Jagadish-system-design-expansion-dns-cdn-load-balancer-app-layer-lab
      Built jagadish-system-design-expansion-dns-cdn-load-balancer-app-layer-lab @ file:///home/hatch/workspace/github-scaffolds/Jagadish-system-design-expansion-dns-cdn-load-balancer-app-layer-lab
Installed 1 package in 1ms
....                                                                     [100%]
4 passed in 0.02s
```

## Honest limits

In-memory teaching models with a fake clock. Real DNS/CDN/LB behaviour includes propagation variance, TLS, connection draining, and provider-specific health checks. No cloud resources are created.
