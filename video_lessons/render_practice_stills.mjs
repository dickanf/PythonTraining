import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [lemo, folder, count] = process.argv.slice(2);
const { openDemo, closeServer } = await import(
  pathToFileURL(path.join(lemo, 'core', 'render', 'page.mjs'))
);
const { browser, page } = await openDemo(folder, { w: 1280, h: 720, gl: false });

try {
  for (let scene = 0; scene < Number(count); scene++) {
    await page.evaluate(index => window.render(index), scene);
    await page.screenshot({ path: path.join(folder, scene + '.png') });
  }
} finally {
  await browser.close();
  closeServer();
}
