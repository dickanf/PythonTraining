import * as W from './engine/wb.js';
import { mulberry } from '/core/lib.js';

export async function build() {
  await W.loadFont('tech', 'fonts/EMSTech.json');
  const response = await fetch('./board.json');
  if (!response.ok) throw new Error('Missing whiteboard panel plan.');
  const { title, panels, lessonUrl, mindMap } = await response.json();
  const timeline = new W.Timeline();
  const dark = new W.Pen('black', W.INK.black, { park: [2100, 1150] });
  const blue = new W.Pen('blue', W.INK.blue, { park: [2100, 1150] });
  const orange = new W.Pen('orange', W.INK.orange, { park: [2100, 1150] });
  const width = 1950;
  const draw = (pen, shapes, start, stop) => timeline.draw(pen, shapes, start, { by: stop });
  function write(pen, line, x, y, size, start, stop) {
    const h = Math.min(size, width / (line.trim().length * .78));
    const indentation = (line.length - line.trimStart().length) * h * .55;
    draw(pen, W.text(line.trimStart(), x + indentation, y, { h, w: h * .11 }), start, stop);
  }

  const keys = [];
  const sequence = mindMap ? [[mindMap.heading, [], mindMap], ...panels] : panels;
  sequence.forEach(([heading, lines, map], index) => {
    const x = 520 + index * 2460;
    const t = index * 12;
    const focus = x + 980;
    keys.push([t, focus - 70, 1600, .67], [t + 9.6, focus + 45, 1675, .64]);
    if (index === 0) write(dark, title, x, 1070, 150, .15, 2.35);
    write(dark, heading, x, 1380, 134, t + 2.4, t + 4.4);
    draw(blue, W.line(x, 1450, x + 1820, 1450, { w: 12 }), t + 4.4, t + 4.85);
    lines.forEach((line, row) => {
      const start = t + 4.9 + row * 1.44;
      const result = row === lines.length - 1;
      write(result ? orange : blue, line, x + 32, 1710 + row * 237, 124, start, start + 1.35);
    });
    if (map) {
      write(dark, map.center, x + 300, 1690, 125, t + 4.9, t + 6.05);
      map.branches.forEach((branch, index) => {
        const left = x + 105 + index * 590;
        const start = t + 6.1 + index * 1.08;
        draw(blue, W.line(x + 930, 1725, left + 205, 1915, { w: 11 }), start, start + .41);
        write(orange, branch, left, 2060, 118, start + .42, start + 1.02);
      });
    }
    if (index < sequence.length - 1) {
      draw(blue, W.arrow(x + 1900, 1500, x + 2460 - 90, 1500, { w: 14, head: 56 }),
        t + 9.7, t + 11.85);
    }
  });
  const dur = sequence.length * 12 + 3;
  const overviewCenter = 3950 + (sequence.length - 3) * 1230;
  const overviewScale = .72 / sequence.length;
  keys.push([dur - 1, overviewCenter, 1620, overviewScale + .002],
    [dur, overviewCenter, 1600, overviewScale]);
  const camera = new W.Camera(keys);
  const random = mulberry(601);
  const boardWidth = 8000 + Math.max(0, sequence.length - 3) * 2460;
  const ghosts = Array.from({ length: 26 }, () => {
    const x = random() * (boardWidth - 400) + 100;
    const y = random() * 4120 + 100;
    return W.line(x, y, x + 90 + random() * 140, y + random() * 40,
      { w: 8, alpha: .045, color: '#8aa0c8' });
  });
  const board = new W.Board(timeline, { W: boardWidth, ghosts });
  board.objs.push({ draw(ctx, time, view) {
    for (const pen of [dark, blue, orange]) {
      W.drawMarker(ctx, pen, W.penPose(pen, time, camera), view, time);
    }
  }});
  return { dur, ev: timeline.ev, render(ctx, time) {
    board.render(ctx, time, camera);
    if (lessonUrl && time >= dur - 5) {
      ctx.save();
      ctx.globalAlpha = Math.min(1, (time - (dur - 5)) * 2);
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, ctx.canvas.width, 84);
      ctx.fillStyle = '#17374e';
      ctx.font = '32px Consolas, monospace';
      ctx.textAlign = 'center';
      ctx.fillText(lessonUrl, ctx.canvas.width / 2, 54);
      ctx.restore();
    }
  } };
}
