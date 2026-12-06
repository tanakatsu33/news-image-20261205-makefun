// Offline image entry. Node 22; no packages or network required.
import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const picture = new URL('./entry.png', import.meta.url);
copyFileSync(picture, join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'));
const b = readFileSync(picture);
const problems: string[] = [];
if (b.length > 1048576) problems.push(`picture cap: ${b.length} bytes (max 1048576)`);
if (b.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a' || b.subarray(12, 16).toString() !== 'IHDR') {
  problems.push('picture: expected a PNG with an IHDR header');
} else {
  const w = b.readUInt32BE(16), h = b.readUInt32BE(20);
  if (w < 1 || h < 1 || w > 1024 || h > 1024) problems.push(`picture cap: ${w}x${h} (max 1024x1024)`);
}
for (const problem of problems) console.error(`main.ts: copied entry.png, but ${problem}`);
