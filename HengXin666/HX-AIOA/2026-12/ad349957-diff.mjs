// node diff.mjs a.png b.png out.png : 同视口同数据两张图逐像素比 (pixelmatch threshold 0.1), 打印差异像素数, 占比, 差异块的外接框
import { readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import pixelmatch from "pixelmatch";
const [a, b, out] = process.argv.slice(2);
const A = PNG.sync.read(readFileSync(a)), B = PNG.sync.read(readFileSync(b));
if (A.width !== B.width || A.height !== B.height) { console.log(`尺寸不同 ${A.width}x${A.height} vs ${B.width}x${B.height}`); process.exit(2); }
const D = new PNG({ width: A.width, height: A.height });
const n = pixelmatch(A.data, B.data, D.data, A.width, A.height, { threshold: 0.1, alpha: 0.25 });
writeFileSync(out, PNG.sync.write(D));
// 差异块: 按 40px 格子聚合
const G = 40, cells = new Set();
for (let y = 0; y < A.height; y++) for (let x = 0; x < A.width; x++) { const i = (y * A.width + x) * 4; if (D.data[i] === 255 && D.data[i + 1] === 0) cells.add(`${Math.floor(x / G)},${Math.floor(y / G)}`); }
const rows = {}; for (const c of cells) { const [x, y] = c.split(",").map(Number); (rows[y] ??= []).push(x); }
const bands = Object.entries(rows).map(([y, xs]) => `y${y * G}-${y * G + G}: x${Math.min(...xs) * G}-${Math.max(...xs) * G + G}`);
console.log(JSON.stringify({ diffPixels: n, ratio: +(n / (A.width * A.height) * 100).toFixed(3) + "%", bands: bands.slice(0, 40) }));
