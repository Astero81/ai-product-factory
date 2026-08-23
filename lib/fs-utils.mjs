import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

export function hashFile(file) {
  return crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex");
}

export function hashText(text) {
  return crypto.createHash("sha256").update(text, "utf8").digest("hex");
}

export function listTree(root) {
  const out = [];
  const walk = (dir) => {
    for (const e of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const p = path.join(dir, e.name);
      if (e.isDirectory()) walk(p);
      else out.push(path.relative(root, p).split(path.sep).join("/"));
    }
  };
  if (fs.existsSync(root)) walk(root);
  return out;
}

export function ensureDir(p) {
  fs.mkdirSync(p, { recursive: true });
}

export function copyTree(src, dst) {
  ensureDir(path.dirname(dst));
  fs.cpSync(src, dst, { recursive: true, force: true });
}

export function backupFile(file) {
  if (!fs.existsSync(file)) return null;
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const backup = `${file}.apf-backup-${stamp}`;
  fs.copyFileSync(file, backup);
  return backup;
}

export function writeJson(file, data) {
  ensureDir(path.dirname(file));
  fs.writeFileSync(file, JSON.stringify(data, null, 2) + "\n", "utf8");
}

export function readJson(file, fallback = null) {
  try { return JSON.parse(fs.readFileSync(file, "utf8")); }
  catch { return fallback; }
}

export function replaceManagedBlock(original, begin, end, block) {
  const start = original.indexOf(begin);
  const finish = original.indexOf(end);
  if (start >= 0 && finish >= start) {
    const after = finish + end.length;
    return original.slice(0, start) + block + original.slice(after);
  }
  const sep = original.length && !original.endsWith("\n") ? "\n\n" : "\n";
  return original + sep + block + "\n";
}
