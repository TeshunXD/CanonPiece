import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';
import { fileURLToPath } from 'node:url';
import { berries, number } from './util.js';
import { bounty, progress } from './levels.js';

const asset = (name) => fileURLToPath(new URL(`../assets/${name}`, import.meta.url));
GlobalFonts.registerFromPath(asset('zilla-slab-700.woff2'), 'Zilla Slab');
GlobalFonts.registerFromPath(asset('source-sans-3.woff2'), 'Source Sans 3');
const serif = '"Zilla Slab", "Noto Sans CJK JP", serif';
const sans = '"Source Sans 3", "Noto Sans CJK JP", sans-serif';

const ink = '#201c15', mute = '#5f5543', rule = '#c4b593', paper = '#ebe1c9', red = '#a82c1b';

/** Writes one line, shrinking it and then cutting it so that it fits. */
function line(ctx, text, x, y, { size, max, min = size * 0.55, font = sans, color = ink, align = 'left', weight = '' }) {
  ctx.fillStyle = color;
  ctx.textAlign = align;
  const set = () => { ctx.font = `${weight} ${size}px ${font}`; };
  set();
  while (ctx.measureText(text).width > max && size > min) { size -= 2; set(); }
  const letters = [...text];
  while (ctx.measureText(text).width > max && letters.length > 1) { letters.pop(); text = `${letters.join('')}…`; }
  ctx.fillText(text, x, y);
}

function sheet(ctx, width, height) {
  ctx.fillStyle = paper;
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = ink;
  ctx.lineWidth = 6;
  ctx.strokeRect(17, 17, width - 34, height - 34);
  ctx.lineWidth = 1.5;
  ctx.strokeRect(27, 27, width - 54, height - 54);
}

async function picture(ctx, url, x, y, size) {
  ctx.fillStyle = rule;
  ctx.fillRect(x, y, size, size);
  const image = await loadImage(url).catch(() => null); // a missing avatar leaves a plain square
  if (image) ctx.drawImage(image, x, y, size, size);
  ctx.strokeStyle = ink;
  ctx.lineWidth = 4;
  ctx.strokeRect(x, y, size, size);
}

/** A wanted poster: the member's bounty, level and rank. */
export async function wantedPoster({ name, avatar, xp, rank, messages }) {
  const canvas = createCanvas(600, 850);
  const ctx = canvas.getContext('2d');
  const { level, into, needed } = progress(xp);
  sheet(ctx, 600, 850);
  line(ctx, 'WANTED', 300, 134, { size: 122, max: 510, font: serif, align: 'center' });
  await picture(ctx, avatar, 110, 164, 380);
  line(ctx, name.toUpperCase(), 300, 614, { size: 60, max: 500, font: serif, align: 'center' });
  line(ctx, berries(bounty(xp)), 300, 682, { size: 60, max: 500, font: serif, align: 'center', color: red });
  ctx.fillStyle = rule;
  ctx.fillRect(60, 712, 480, 14);
  ctx.fillStyle = red;
  ctx.fillRect(60, 712, 480 * (into / needed), 14);
  line(ctx, `Level ${level}`, 60, 762, { size: 30, max: 200, font: serif });
  line(ctx, `${number(into)} / ${number(needed)} XP`, 540, 762, { size: 26, max: 270, color: mute, align: 'right' });
  line(ctx, `Rank #${rank}`, 60, 800, { size: 26, max: 200, color: mute });
  line(ctx, `${number(messages)} message${messages === 1 ? '' : 's'}`, 540, 800, { size: 26, max: 270, color: mute, align: 'right' });
  return canvas.encode('png');
}

export async function welcomeCard({ name, avatar, server, count }) {
  const canvas = createCanvas(1000, 340);
  const ctx = canvas.getContext('2d');
  sheet(ctx, 1000, 340);
  await picture(ctx, avatar, 58, 58, 224);
  line(ctx, 'Welcome aboard', 322, 112, { size: 34, max: 600, color: red, font: serif });
  line(ctx, name, 322, 186, { size: 76, max: 610, font: serif });
  line(ctx, `Crew member #${number(count)} of ${server}`, 322, 246, { size: 32, max: 610, color: mute });
  return canvas.encode('png');
}
