# Notes - DNS, CDN, Load Balancers, Application Layer

- DNS chain resolver -> root -> TLD -> authoritative; TTL caching; lower TTL before moves.
- DNS steering and Anycast; a DNS failure hides a healthy system.
- CDN push vs pull; versioned names beat purging.
- Load balancer algorithms, health checks, L4 vs L7, reverse proxy, redundancy.
- Stateless tier: sessions in a shared store, any server any request.
- Web vs application layer scale separately; monolith first, services when teams demand.
- Learners: work through our Confluence pages and this portfolio lab together.
