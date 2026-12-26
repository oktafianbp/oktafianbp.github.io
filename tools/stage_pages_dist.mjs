/**
 * Portable zero-dependency Cloudflare Pages public asset stager.
 * Copies only public static web assets + Cloudflare Pages routing files (_headers, _routes.json)
 * into _pages_dist/, excluding repo/CI/test/build-time files while keeping functions/ at repo root.
 *
 * Usage:
 *   node tools/stage_pages_dist.mjs          # Build _pages_dist/ for Cloudflare Pages
 *   node tools/stage_pages_dist.mjs --check  # Self-test staging parity and remove _pages_dist/
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, "..");
const DIST = path.join(ROOT, "_pages_dist");
const CHECK_MODE = process.argv.includes("--check");

const EXCLUDED_DIRS = new Set([
  ".git",
  ".github",
  "_pages_dist",
  "tests",
  "tools",
  "functions",
  "notebooks",
  "node_modules",
  "__pycache__",
  ".wrangler",
]);

const EXCLUDED_EXACT = new Set([
  "data/claims.json",
  "data/case_studies_id.json",
  "data/node_contract.json",
  "data/portfolio_content.json",
  "data/vendor_sri.json",
  "scripts/vendor/LICENSE-animejs.txt",
  "README.md",
  "CONTRIBUTING.md",
  "CODE_OF_CONDUCT.md",
  "PRIVACY.md",
  "SECURITY.md",
  "LICENSE",
  "CITATION.cff",
  "ROADMAP.md",
  "lighthouserc.json",
  "wrangler.jsonc",
  ".editorconfig",
  ".gitattributes",
  ".gitignore",
  ".lycheeignore",
]);

function isExcluded(relPosix, isDir) {
  const parts = relPosix.split("/");
  if (parts.some((p) => EXCLUDED_DIRS.has(p))) return true;
  if (isDir) return false;
  if (EXCLUDED_EXACT.has(relPosix)) return true;
  if (relPosix.startsWith("scripts/") && relPosix.endsWith(".py")) return true;
  if (relPosix.endsWith(".pyc")) return true;
  return false;
}

function stageTree(srcDir, dstDir, relBase = "") {
  let count = 0;
  fs.mkdirSync(dstDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    const relPosix = relBase ? `${relBase}/${entry.name}` : entry.name;
    const isDir = entry.isDirectory();
    if (isExcluded(relPosix, isDir)) continue;
    const srcPath = path.join(srcDir, entry.name);
    const dstPath = path.join(dstDir, entry.name);
    if (isDir) {
      count += stageTree(srcPath, dstPath, relPosix);
    } else if (entry.isFile()) {
      fs.copyFileSync(srcPath, dstPath);
      count += 1;
    }
  }
  return count;
}

fs.rmSync(DIST, { recursive: true, force: true });
const stagedCount = stageTree(ROOT, DIST);

const REQUIRED_STAGED = [
  "_headers",
  "_routes.json",
  "7b9e4c1a8d2f6e30b5a4c7d9e1f2a3b4.txt",
  "googlefd3723141e0e262f.html",
  ".well-known/agent-card.json",
  ".well-known/security.txt",
  "robots.txt",
  "sitemap.xml",
  "sw.js",
  "manifest.webmanifest",
  "speculation.json",
  "404.html",
  "index.html",
  "id/index.html",
  "skills/index.html",
  "id/skills/index.html",
  "about/index.html",
  "id/about/index.html",
  "data/verification_ledger.json",
  "data/search_index.json",
];

const FORBIDDEN_STAGED = [
  "scripts/ci_gate.py",
  "scripts/update_snapshot.py",
  "scripts/vendor/LICENSE-animejs.txt",
  "tests/playwright_break_ui.py",
  "tools/stage_pages_dist.mjs",
  "functions/_middleware.js",
  "data/portfolio_content.json",
  "data/claims.json",
  "README.md",
  "PRIVACY.md",
  "SECURITY.md",
  "wrangler.jsonc",
];

const missing = REQUIRED_STAGED.filter((p) => !fs.existsSync(path.join(DIST, p)));
const leaked = FORBIDDEN_STAGED.filter((p) => fs.existsSync(path.join(DIST, p)));

if (CHECK_MODE) {
  fs.rmSync(DIST, { recursive: true, force: true });
}

if (missing.length || leaked.length) {
  console.error("STAGE_PAGES_DIST_FAIL", { missing, leaked });
  process.exit(1);
}

console.log(
  `STAGE_PAGES_DIST_OK: staged=${stagedCount} files | required=${REQUIRED_STAGED.length}/${REQUIRED_STAGED.length} | leaked=0 | cleaned=${CHECK_MODE}`
);
