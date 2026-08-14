# Deploy Pipeline

Self-hosted, Netlify-style deploy pipeline. Static hosting, preview/production deploys, plugin ecosystem, and edge functions — all free, all on your own box.

## Architecture

```
deploy-pipeline/
├── Caddyfile                    # Caddy web server config
├── deploy.sh                    # Main deploy script
├── edge_worker.js               # Cloudflare Worker (optional edge)
├── plugins/
│   ├── minify/
│   │   ├── pre_build.py         # Minify HTML/CSS/JS before deploy
│   │   └── post_deploy.py       # Optional post-deploy hook
│   └── notify/
│       └── post_deploy.py       # Telegram/Discord notification
├── scripts/
│   ├── agent.cjs                # Management interface
│   └── knowledge/patterns.json  # Project knowledge
└── sites/                       # Your actual sites (gitignored)
    ├── mysite/
    │   ├── production/          # Live site
    │   └── previews/
    │       └── feature-x/       # Preview deployment
```

## Quick Start

### 1. Install Caddy

```bash
# Debian/Ubuntu/WSL
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update && sudo apt install caddy
```

### 2. Configure Caddyfile

Edit `Caddyfile` with your actual domain.

### 3. Run Caddy

```bash
sudo caddy run --config Caddyfile
```

### 4. Deploy a Site

```bash
# Preview (current branch)
./deploy.sh preview mysite

# Production
./deploy.sh production mysite

# List previews
./deploy.sh list mysite
```

## Plugin Ecosystem

Drop Python scripts in `plugins/<name>/`:

- `pre_build.py` — runs before deploy (minify, build, test)
- `post_deploy.py` — runs after deploy (notify, invalidate cache)

No registry, no billing — just a convention.

### Example Plugins

- **minify** — minifies HTML/CSS/JS in `./src`
- **notify** — sends Telegram/Discord notification on deploy

## Edge Functions (Optional)

For genuinely fast, globally-distributed edge logic, deploy `edge_worker.js` to Cloudflare Workers free tier:

```bash
npm install -g wrangler
wrangler login
wrangler deploy
```

Free tier: 100k requests/day, no credit card required.

## Management

```bash
node scripts/agent.cjs status    # Project health
node scripts/agent.cjs analyze   # Deep analysis
node scripts/agent.cjs improve   # Suggestions
```

## License

MIT
