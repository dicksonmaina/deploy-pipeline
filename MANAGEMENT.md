# Deploy Pipeline Management

## Philosophy
This project provides self-hosted, free deployment infrastructure. No billing, no SaaS dependencies — runs on your own box.

## Architecture
- **Caddy** — Static web server with auto-HTTPS, gzip, caching
- **deploy.sh** — Preview/production deploy pipeline
- **Plugins** — Python hooks for pre/post deploy actions
- **Edge Worker** — Cloudflare Workers for edge functions (optional)

## Commands
- `./deploy.sh preview <site>` — Deploy current branch as preview
- `./deploy.sh production <site>` — Deploy to production
- `./deploy.sh list <site>` — List active previews
- `node scripts/agent.cjs status` — Project health
- `node scripts/agent.cjs analyze` — Deep analysis

## CI/CD
- GitHub Actions validates on every push
- Weekly dependency checks
- Auto-deployment ready

## Security
- No secrets in code
- .env gitignored
- Preview deploys can be gated with basic auth

## Growth
Add plugins by dropping Python scripts in `plugins/<name>/`:
- `pre_build.py` — runs before deploy
- `post_deploy.py` — runs after deploy

## License
MIT
