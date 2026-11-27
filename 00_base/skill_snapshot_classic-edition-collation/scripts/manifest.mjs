#!/usr/bin/env node
// SHA256 清单：生成 / 校验。清单格式为 Markdown 表格，便于人读也便于脚本读。
// 用法：
//   node manifest.mjs gen  <目录> [输出文件]
//   node manifest.mjs check <目录> <清单文件>
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

function walk(dir, base = dir, acc = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, base, acc);
    else if (e.isFile()) acc.push(path.relative(base, p).split(path.sep).join('/'));
  }
  return acc;
}

function sha256(f) {
  return crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
}

function parseTable(text) {
  const rows = [];
  for (const line of text.split(/\r?\n/)) {
    if (!line.trim().startsWith('|')) continue;
    const c = line.split('|').slice(1, -1).map(s => s.trim().replace(/^`|`$/g, ''));
    if (c.length >= 3 && /^[0-9a-f]{64}$/.test(c[2])) rows.push({ file: c[0], bytes: c[1].replace(/,/g, ''), sha: c[2] });
  }
  return rows;
}

const [cmd, ...rest] = process.argv.slice(2);
if (cmd === 'gen') {
  const [dir, out] = rest;
  if (!dir) { console.error('用法: node manifest.mjs gen <目录> [输出文件]'); process.exit(2); }
  const files = walk(dir);
  const lines = ['| 文件 | 字节 | SHA256 |', '|---|---:|---|'];
  for (const f of files) {
    const fp = path.join(dir, f);
    lines.push(`| \`${f}\` | ${fs.statSync(fp).size.toLocaleString('en-US')} | \`${sha256(fp)}\` |`);
  }
  const text = lines.join('\n') + '\n';
  if (out) { fs.writeFileSync(out, text); console.log(`✔ 清单已写 ${out}（${files.length} 项）`); }
  else process.stdout.write(text);
} else if (cmd === 'check') {
  const [dir, mf] = rest;
  if (!dir || !mf) { console.error('用法: node manifest.mjs check <目录> <清单文件>'); process.exit(2); }
  const rows = parseTable(fs.readFileSync(mf, 'utf8'));
  let ok = 0, bad = 0, miss = 0;
  for (const r of rows) {
    const fp = path.join(dir, r.file);
    if (!fs.existsSync(fp)) { console.log(`  ✘ 缺失: ${r.file}`); miss++; continue; }
    const b = fs.statSync(fp).size;
    if (String(b) !== String(r.bytes)) { console.log(`  ✘ 字节不符: ${r.file} (${b} ≠ ${r.bytes})`); bad++; continue; }
    if (sha256(fp) !== r.sha) { console.log(`  ✘ SHA256 不符: ${r.file}`); bad++; continue; }
    ok++;
  }
  console.log(`✔ 一致 ${ok} · 不符 ${bad} · 缺失 ${miss}（共 ${rows.length} 项）`);
  process.exit(bad + miss ? 1 : 0);
} else {
  console.error('用法: node manifest.mjs <gen|check> ...'); process.exit(2);
}
