#!/usr/bin/env node

/**
 * Deploy Pipeline Agent
 * 
 * Usage: node scripts/agent.cjs <command>
 * Commands:
 *   status    - Show project status
 *   analyze   - Deep analysis
 *   improve   - Suggestions
 *   sites     - List managed sites
 *   previews  - List active previews
 */

const { execSync } = require('child_process')
const fs = require('fs')
const path = require('path')

const PROJECT_ROOT = path.resolve(__dirname, '..')

function run(cmd, opts = {}) {
  try { return execSync(cmd, { cwd: PROJECT_ROOT, encoding: 'utf8', stdio: 'pipe', ...opts }).trim() }
  catch (e) { return null }
}

function status() {
  console.log('=== Deploy Pipeline Status ===\n')
  
  const git = run('git status --short')
  const branch = run('git branch --show-current')
  const commit = run('git log -1 --oneline')
  
  console.log('Git branch:', branch || 'none')
  console.log('Last commit:', commit || 'none')
  console.log('Changes:', git ? git.split('\n').length : 0)
  
  const caddyExists = run('which caddy') || run('where caddy')
  console.log('Caddy installed:', caddyExists ? 'yes' : 'no')
  
  const sitesDir = '/var/www/sites'
  if (fs.existsSync(sitesDir)) {
    const sites = fs.readdirSync(sitesDir)
    console.log('Managed sites:', sites.length)
    sites.forEach(site => {
      const sitePath = path.join(sitesDir, site)
      const hasProduction = fs.existsSync(path.join(sitePath, 'production'))
      const previews = fs.existsSync(path.join(sitePath, 'previews')) 
        ? fs.readdirSync(path.join(sitePath, 'previews')).length 
        : 0
      console.log(`  - ${site}: production=${hasProduction ? 'yes' : 'no'}, previews=${previews}`)
    })
  } else {
    console.log('Managed sites: none (directory not created)')
  }
}

function analyze() {
  console.log('=== Deploy Pipeline Analysis ===\n')
  
  const issues = []
  
  const caddyfile = path.join(PROJECT_ROOT, 'Caddyfile')
  if (!fs.existsSync(caddyfile)) {
    issues.push({ priority: 'high', issue: 'Missing Caddyfile', fix: 'Create Caddyfile with site config' })
  }
  
  const deploySh = path.join(PROJECT_ROOT, 'deploy.sh')
  if (!fs.existsSync(deploySh)) {
    issues.push({ priority: 'high', issue: 'Missing deploy.sh', fix: 'Create deploy.sh script' })
  }
  
  const pluginsDir = path.join(PROJECT_ROOT, 'plugins')
  if (!fs.existsSync(pluginsDir)) {
    issues.push({ priority: 'medium', issue: 'No plugins directory', fix: 'Create plugins/ with pre_build.py/post_deploy.py hooks' })
  }
  
  const edgeWorker = path.join(PROJECT_ROOT, 'edge_worker.js')
  if (!fs.existsSync(edgeWorker)) {
    issues.push({ priority: 'low', issue: 'No edge worker', fix: 'Create edge_worker.js for Cloudflare Workers' })
  }
  
  console.log(`Issues found: ${issues.length}\n`)
  issues.forEach((issue, i) => {
    console.log(`${i + 1}. [${issue.priority.toUpperCase()}] ${issue.issue}`)
    console.log(`   Fix: ${issue.fix}\n`)
  })
}

function improve() {
  console.log('=== Improvement Suggestions ===\n')
  
  const suggestions = [
    { priority: 'high', action: 'Add SSL certificate automation', reason: 'Caddy auto-handles Let\'s Encrypt, but verify it\'s configured' },
    { priority: 'high', action: 'Add deployment rollback', reason: 'Ability to rollback to previous production deploy' },
    { priority: 'medium', action: 'Add build caching', reason: 'Cache built assets to speed up deploys' },
    { priority: 'medium', action: 'Add health checks', reason: 'Verify deployed sites are responding' },
    { priority: 'medium', action: 'Add deployment logs', reason: 'Track deploy history with timestamps' },
    { priority: 'low', action: 'Add multi-site support', reason: 'Manage multiple sites from one config' },
    { priority: 'low', action: 'Add WebSocket support', reason: 'Enable real-time features via Caddy' },
  ]
  
  suggestions.forEach((s, i) => {
    console.log(`${i + 1}. [${s.priority.toUpperCase()}] ${s.action}`)
    console.log(`   Reason: ${s.reason}\n`)
  })
}

function sites() {
  const sitesDir = '/var/www/sites'
  if (!fs.existsSync(sitesDir)) {
    console.log('No sites directory found at /var/www/sites')
    return
  }
  
  const sites = fs.readdirSync(sitesDir)
  console.log('Managed Sites\n')
  sites.forEach(site => {
    const sitePath = path.join(sitesDir, site)
    const hasProduction = fs.existsSync(path.join(sitePath, 'production'))
    const previews = fs.existsSync(path.join(sitePath, 'previews')) 
      ? fs.readdirSync(path.join(sitePath, 'previews')) 
      : []
    
    console.log(`📁 ${site}`)
    console.log(`   Production: ${hasProduction ? '✅' : '❌'}`)
    console.log(`   Previews: ${previews.length}`)
    if (previews.length > 0) {
      previews.forEach(p => console.log(`     - ${p}`))
    }
    console.log('')
  })
}

function previews() {
  const sitesDir = '/var/www/sites'
  if (!fs.existsSync(sitesDir)) {
    console.log('No sites directory found')
    return
  }
  
  const sites = fs.readdirSync(sitesDir)
  console.log('All Active Previews\n')
  
  let totalPreviews = 0
  sites.forEach(site => {
    const previewsDir = path.join(sitesDir, site, 'previews')
    if (fs.existsSync(previewsDir)) {
      const previews = fs.readdirSync(previewsDir)
      previews.forEach(preview => {
        totalPreviews++
        console.log(`📄 ${site}/${preview}`)
      })
    }
  })
  
  console.log(`\nTotal: ${totalPreviews} preview(s)`)
}

const cmd = process.argv[2]
if (cmd === 'status') status()
else if (cmd === 'analyze') analyze()
else if (cmd === 'improve') improve()
else if (cmd === 'sites') sites()
else if (cmd === 'previews') previews()
else {
  console.log('Usage: node scripts/agent.cjs <command>')
  console.log('Commands: status, analyze, improve, sites, previews')
  process.exit(1)
}
