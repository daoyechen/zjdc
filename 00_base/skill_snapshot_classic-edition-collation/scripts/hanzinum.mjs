#!/usr/bin/env node
// 中文数字 → 阿拉伯数字。用于解析原书自报计数（如「論十三首」「證六條」「方八首」）。
//
// 坑：不能按字符长度分派。「二十一」是 21 不是 201，「一百二十」是 120 不是 20，
// 「四百六十二」是 462。本实现按「数字位 + 单位位」扫描，与汉字数字的实际规则一致。
//
// 用法：node hanzinum.mjs "二十一" "一百二十" ...
const DIGITS = { 零: 0, 〇: 0, 一: 1, 二: 2, 两: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };
const UNITS = { 十: 10, 百: 100, 千: 1000, 万: 10000, 亿: 100000000 };

export function cn2num(s) {
  if (s === null || s === undefined) return null;
  s = String(s).trim();
  if (!s) return null;
  if (/^\d+$/.test(s)) return parseInt(s, 10);

  let total = 0, section = 0, number = 0, seen = false;
  for (const ch of s) {
    if (ch in DIGITS) { number = DIGITS[ch]; seen = true; continue; }
    if (ch in UNITS) {
      const unit = UNITS[ch];
      if (unit >= 10000) {
        section = (section + number) * unit;
        total += section; section = 0;
      } else {
        if (number === 0 && unit === 10) number = 1;   // 句首「十」= 十几
        section += number * unit;
      }
      number = 0; seen = true; continue;
    }
    return null; // 非法字符
  }
  if (!seen) return null;
  return total + section + number;
}

const CASES = {
  一: 1, 二: 2, 九: 9, 十: 10, 十一: 11, 十九: 19, 二十: 20, 二十一: 21, 三十: 30,
  四十二: 42, 九十九: 99, 一百: 100, 一百零一: 101, 一百二十: 120, 一百三十八: 138,
  三百: 300, 三百六十五: 365, 四百六十二: 462, 九百九十九: 999,
};
let fail = 0;
for (const [k, v] of Object.entries(CASES)) {
  const g = cn2num(k);
  if (g !== v) { console.error(`  ✘ ${k} → ${g}，应为 ${v}`); fail++; }
}
if (fail) { console.error(`✘ 自检失败 ${fail} 项`); process.exit(1); }
console.log(`✔ 中文数字自检通过（${Object.keys(CASES).length} 例）`);

if (process.argv[1] && process.argv[1].endsWith('hanzinum.mjs')) {
  for (const a of process.argv.slice(2)) console.log(`  ${a} = ${cn2num(a)}`);
}
