import * as W from './engine/wb.js';
import { mulberry } from '/core/lib.js';

export async function build() {
  await W.loadFont('tech', 'fonts/EMSTech.json');
  const tl = new W.Timeline();
  const black = new W.Pen('black', W.INK.black, { park: [2100, 1200] });
  const blue = new W.Pen('blue', W.INK.blue, { park: [2100, 1200] });
  const orange = new W.Pen('orange', W.INK.orange, { park: [2100, 1200] });
  const draw = (pen, shapes, start, end) => tl.draw(pen, shapes, start, { by: end });
  const text = (value, x, y, h, start, end, pen = black) =>
    draw(pen, W.text(value, x, y, { h, w: h * .105 }), start, end);
  const arrow = (x0, y0, x1, y1, start, end, opts = {}) =>
    draw(blue, W.arrow(x0, y0, x1, y1, { w: 12, head: 38, ...opts }), start, end);

  text('50', 3000, 900, 280, 0, 1.6);
  text('Too high!', 3580, 900, 190, 1.7, 3.9, blue);

  text('Start a round', 460, 735, 150, 5.6, 7.5);
  text('Player opens the game', 460, 1040, 105, 7.5, 9.1);
  text('Game picks 1 to 100', 460, 1270, 105, 9.1, 10.5);
  text('Timer starts', 460, 1500, 105, 10.5, 11.9, blue);

  text('25', 3000, 1240, 260, 14, 16);
  text('Too low!', 3580, 1240, 190, 17, 19.7, blue);
  text('Submit guess', 3020, 1860, 112, 21.4, 23.1);
  text('Get hint', 4330, 1860, 112, 23.1, 24.5);
  arrow(3990, 1800, 4280, 1800, 24.5, 25.3);
  arrow(4720, 1950, 3260, 1950, 25.4, 27.8, { curve: [3895, 2430] });

  text('37', 5870, 900, 250, 30, 32.1);
  text('Correct!', 6400, 900, 180, 32.1, 33.6, orange);
  text('8.52 seconds', 5870, 1260, 135, 33.7, 35.4, blue);
  text('3 attempts', 5870, 1520, 135, 35.4, 37.7);
  draw(black, W.rect(5680, 550, 1820, 1140, { w: 12 }), 37.7, 38.7);

  text('Guessing game process design', 900, 2900, 195, 39.2, 41.4);
  const activities = [['Launch'], ['Start', 'round'], ['Submit', 'guesses'], ['Complete', 'round'], ['Check', 'record'], ['Continue', 'or exit']];
  activities.forEach((lines, index) => {
    const x = 650 + index * 1150;
    const start = 41.5 + index * 1.19;
    draw(black, W.rect(x, 3170, 925, 535, { w: 12 }), start, start + .3);
    lines.forEach((line, row) => text(line, x + 75, 3410 + row * 158, 122, start + .3 + row * .34, start + .64 + row * .34));
    if (index < activities.length - 1) arrow(x + 950, 3435, x + 1115, 3435, start + .98, start + 1.18);
  });

  const cam = new W.Camera([
    [0, 3880, 795, .83], [4.4, 3880, 795, .83], [6, 1390, 1120, .8],
    [12, 1390, 1120, .8], [14, 3890, 1040, .82], [20, 3890, 1040, .82],
    [22, 3980, 1910, .82], [28, 3980, 1910, .82], [30, 6570, 1100, .8],
    [38.7, 6570, 1100, .8], [42, 4000, 2160, .25], [51, 4000, 2160, .25]
  ]);
  const rng = mulberry(212);
  const ghosts = Array.from({length: 38}, () =>
    W.line(200 + rng() * 7550, 150 + rng() * 4200, 300 + rng() * 7450, 200 + rng() * 4100,
      { w: 7, alpha: .035, color: '#8aa0c8' }));
  const board = new W.Board(tl, { ghosts });
  board.objs.push({ draw(ctx, t, camera) {
    for (const pen of [black, blue, orange]) W.drawMarker(ctx, pen, W.penPose(pen, t, cam), camera, t);
  }});
  return { dur: 51, ev: tl.ev, render: (ctx, t) => board.render(ctx, t, cam) };
}
