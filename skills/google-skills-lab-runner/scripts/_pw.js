// Resolve playwright-core from any plausible install location.
// Override with: PLAYWRIGHT_CORE_DIR=/path/to/node_modules
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

function expand(p) {
  return p && p.startsWith('~') ? path.join(process.env.HOME || '', p.slice(1)) : p;
}

function candidateDirs() {
  const dirs = [];
  if (process.env.PLAYWRIGHT_CORE_DIR) dirs.push(expand(process.env.PLAYWRIGHT_CORE_DIR));
  // bundled node_modules next to this script, then parent
  dirs.push(path.join(__dirname, 'node_modules'));
  dirs.push(path.join(__dirname, '..', 'node_modules'));
  // current working directory (common: workspace .workbuddy/browser)
  dirs.push(path.join(process.cwd(), 'node_modules'));

  const home = process.env.HOME || '';
  // other user skills that bundle node_modules
  try {
    const base = path.join(home, '.workbuddy', 'skills');
    for (const d of fs.readdirSync(base)) dirs.push(path.join(base, d, 'node_modules'));
  } catch (e) {}

  // session workspaces: ~/WorkBuddy/<session>/.workbuddy/browser/node_modules
  try {
    const base = path.join(home, 'WorkBuddy');
    for (const d of fs.readdirSync(base)) {
      dirs.push(path.join(base, d, '.workbuddy', 'browser', 'node_modules'));
    }
  } catch (e) {}

  try {
    const g = execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim();
    if (g) dirs.push(g);
  } catch (e) {}

  return dirs;
}

function load() {
  for (const dir of candidateDirs()) {
    const pkg = path.join(dir, 'playwright-core');
    if (fs.existsSync(path.join(pkg, 'package.json'))) {
      try { return require(pkg); } catch (e) {}
    }
  }
  try { return require('playwright-core'); } catch (e) {}
  throw new Error(
    'playwright-core not found. Run `npm i playwright-core` in the skill scripts dir, ' +
    'or set PLAYWRIGHT_CORE_DIR to a node_modules directory that contains it.'
  );
}

module.exports = load();
