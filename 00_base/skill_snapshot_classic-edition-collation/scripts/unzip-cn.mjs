#!/usr/bin/env node
// 中文名 ZIP 解包：自动处理「未置 UTF-8 标志位」的 Windows 中文 zip。
// 用法：node unzip-cn.mjs <zip> [输出目录]
//   依次尝试 UTF-8 → GBK 解码文件名，并报告实际采用哪种编码。
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const EOCD_SIG = 0x06054b50, CD_SIG = 0x02014b50, LFH_SIG = 0x04034b50;

function findEOCD(buf) {
  const min = Math.max(0, buf.length - 66000);
  for (let i = buf.length - 22; i >= min; i--) {
    if (buf.readUInt32LE(i) === EOCD_SIG) return i;
  }
  throw new Error('未找到 EOCD：不是有效 ZIP，或文件尾部有附加数据');
}

function decodeName(raw, isUtf8Flag) {
  if (isUtf8Flag) return { name: raw.toString('utf8'), enc: 'utf8(flag)' };
  try {
    const s = new TextDecoder('utf-8', { fatal: true }).decode(raw);
    return { name: s, enc: 'utf8(推断)' };
  } catch {
    try {
      const s = new TextDecoder('gbk', { fatal: true }).decode(raw);
      return { name: s, enc: 'gbk' };
    } catch {
      return { name: raw.toString('latin1'), enc: 'latin1(兜底)' };
    }
  }
}

function countFiles(dir) {
  let n = 0;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) n += countFiles(p); else n++;
  }
  return n;
}

export async function unzip(zipPath, outDir) {
  const buf = fs.readFileSync(zipPath);
  // zip split archive（zip -s 分卷 cat 拼接后）：各片以 PK\x07\x08 开头，
  // 中央目录偏移是【片内相对偏移】，手写解析易错 → 委托原生 unzip（它有 re-compensate 逻辑）
  if (buf.readUInt32LE(0) === 0x08074b50) {
    const { spawnSync } = await import('node:child_process');
    // 原生 unzip 对 split archive 是「尽力而为」：会打 warning 且退出码非 0，
    // 但文件其实已解出 → 不看退出码，改判实际产出。
    const r = spawnSync('unzip', ['-o', '-qq', zipPath, '-d', outDir], { stdio: 'pipe' });
    const n = countFiles(outDir);
    if (n === 0) {
      throw new Error('原生 unzip 未产出任何文件：' + String(r.stderr || '').slice(0, 300));
    }
    return { files: n, dirs: 0, encodings: ['split-archive(原生unzip)'] };
  }
  const eocd = findEOCD(buf);
  const total = buf.readUInt16LE(eocd + 10);
  let off = buf.readUInt32LE(eocd + 16);
  if (buf.readUInt32LE(off) !== CD_SIG) {
    throw new Error('中央目录偏移异常（疑为 zip split archive，请用原生 unzip）');
  }
  const used = new Set();
  let files = 0, dirs = 0;

  for (let i = 0; i < total; i++) {
    if (buf.readUInt32LE(off) !== CD_SIG) throw new Error(`中央目录项 ${i} 签名异常 @${off}`);
    const flags = buf.readUInt16LE(off + 8);
    const method = buf.readUInt16LE(off + 10);
    const csize = buf.readUInt32LE(off + 20);
    const usize = buf.readUInt32LE(off + 24);
    const fnLen = buf.readUInt16LE(off + 28);
    const exLen = buf.readUInt16LE(off + 30);
    const cmLen = buf.readUInt16LE(off + 32);
    const lho = buf.readUInt32LE(off + 42);
    const rawName = buf.subarray(off + 46, off + 46 + fnLen);
    const { name, enc } = decodeName(rawName, (flags & 0x800) !== 0);
    used.add(enc);

    // 防目录穿越
    const safe = name.replace(/\\/g, '/').replace(/^(\.\.[\/\\])+/, '');
    const dest = path.join(outDir, safe);
    if (safe.endsWith('/')) {
      fs.mkdirSync(dest, { recursive: true }); dirs++;
    } else {
      fs.mkdirSync(path.dirname(dest), { recursive: true });
      const lh = lho;
      if (buf.readUInt32LE(lh) !== LFH_SIG) throw new Error(`本地头签名异常：${name}`);
      const lfn = buf.readUInt16LE(lh + 26), lex = buf.readUInt16LE(lh + 28);
      const dataStart = lh + 30 + lfn + lex;
      const raw = buf.subarray(dataStart, dataStart + csize);
      let data;
      if (method === 0) data = Buffer.from(raw);
      else if (method === 8) data = zlib.inflateRawSync(raw);
      else throw new Error(`不支持的压缩方式 ${method}：${name}`);
      if (usize && data.length !== usize) {
        throw new Error(`解压长度不符：${name} 期望 ${usize} 实得 ${data.length}`);
      }
      fs.writeFileSync(dest, data); files++;
    }
    off += 46 + fnLen + exLen + cmLen;
  }
  return { files, dirs, encodings: [...used] };
}

if (process.argv[1] && process.argv[1].endsWith('unzip-cn.mjs')) {
  const [zip, out = './unpacked'] = process.argv.slice(2);
  if (!zip || zip === '--help' || zip === '-h') {
    console.log('用法: node unzip-cn.mjs <zip> [输出目录]');
    console.log('  自动处理未置 UTF-8 标志位的中文 zip（依次尝试 UTF-8 → GBK），');
    console.log('  并自动识别 zip split archive（PK\\x07\\x08 开头）而委托原生 unzip。');
    process.exit(zip ? 0 : 2);
  }
  fs.mkdirSync(out, { recursive: true });
  const r = await unzip(zip, out);
  console.log(`✔ 解出 ${r.files} 个文件 / ${r.dirs} 个目录 → ${out}`);
  console.log(`  文件名编码: ${r.encodings.join(', ')}`);
}
