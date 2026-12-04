import * as W from './engine/wb.js';
import { mulberry } from '/core/lib.js';

export async function build() {
  await W.loadFont('tech', 'fonts/EMSTech.json');
  const tl = new W.Timeline();
  const black = new W.Pen('black', W.INK.black, { park: [2120, 1200] });
  const blue = new W.Pen('blue', W.INK.blue, { park: [2120, 1200] });
  const orange = new W.Pen('orange', W.INK.orange, { park: [2120, 1200] });
  const draw = (pen, shapes, start, end) => tl.draw(pen, shapes, start, { by: end });
  const write = (line, x, y, h, start, end, pen = black) =>
    draw(pen, W.text(line, x, y, { h, w: h * .105 }), start, end);

  write('What will it print?', 550, 1220, 230, .2, 4.0);
  write('total = 0', 550, 1640, 165, 5.3, 7.0);
  write('for number in range(1, 4):', 550, 1950, 137, 7.0, 10.4);
  write('total = total + number', 915, 2260, 140, 10.4, 12.7);
  write('print(total)', 915, 2570, 156, 12.7, 14.5);

  write('number', 4650, 1120, 175, 15.4, 16.35);
  write('total', 5820, 1120, 175, 16.35, 17.15);
  draw(black, [
    W.line(4510, 1220, 6750, 1220, { w: 13 }),
    W.line(5620, 960, 5620, 2620, { w: 13 }),
  ], 17.2, 18.2);
  write('1', 5000, 1530, 205, 18.3, 19.25, blue);
  write('1', 6090, 1530, 205, 19.25, 20.5, blue);
  write('2', 5000, 1960, 205, 22.5, 23.4, blue);
  write('3', 6090, 1960, 205, 24.0, 25.2, blue);
  write('3', 5000, 2390, 205, 28.1, 29.3, blue);
  write('?', 6090, 2390, 205, 30.4, 31.4, blue);
  draw(blue, W.arrow(6250, 2290, 6550, 2290, { w: 13, head: 48 }), 33.6, 34.75);
  write('6', 6700, 2390, 205, 35.3, 36.5, orange);
  write('Output', 4650, 2960, 180, 37.1, 38.4);
  write('1, 3, 6', 5760, 2960, 195, 38.4, 39.5, orange);
  draw(orange, W.line(5730, 3020, 6730, 3020, { w: 18 }), 39.5, 40.4);
  write('Your turn: try range(1, 5)', 550, 3140, 165, 43.5, 47.4);

  const camera = new W.Camera([
    [0, 2200, 1060, .52], [4.7, 2200, 1060, .52], [7, 2240, 1810, .46],
    [14.45, 2240, 1810, .46], [16.05, 5630, 1570, .62], [33.8, 5770, 1800, .62],
    [36.5, 5680, 1790, .59], [40.9, 3850, 2020, .251], [50, 3790, 2030, .246],
  ]);
  const random = mulberry(601);
  const ghosts = Array.from({ length: 28 }, () => {
    const x = random() * 7650 + 100;
    const y = random() * 4230 + 100;
    return W.line(x, y, x + 140 + random() * 210, y + random() * 55, {
      w: 9, alpha: .065, color: '#8aa0c8',
    });
  });
  const board = new W.Board(tl, { ghosts });
  board.objs.push({ draw(ctx, time, view) {
    for (const pen of [black, blue, orange]) {
      W.drawMarker(ctx, pen, W.penPose(pen, time, camera), view, time);
    }
  }});
  return { dur: 50, ev: tl.ev, render: (ctx, time) => board.render(ctx, time, camera) };
}
