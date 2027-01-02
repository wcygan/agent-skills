const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require(path.join(os.homedir(), '.cache/swarm/1.62.1/node_modules/playwright-core'));

async function serve() {
  const server = await chromium.launchServer({ host: '127.0.0.1', headless: true });
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'swarm-'));
  const file = path.join(dir, 'endpoint');
  const stop = () => server.close().catch(() => server.kill());
  const watch = setInterval(() => {
    if (!fs.existsSync(file)) stop();
  }, 1000);
  const deadline = setTimeout(stop, 30 * 60 * 1000);
  server.once('close', () => {
    clearInterval(watch);
    clearTimeout(deadline);
    fs.rmSync(file, { force: true });
    fs.rmdirSync(dir);
  });
  process.once('SIGINT', stop);
  process.once('SIGTERM', stop);
  fs.writeFileSync(file, server.wsEndpoint(), { mode: 0o600 });
  console.log(JSON.stringify({ file, pid: server.process().pid }));
}

async function withPage(file, work) {
  const browser = await chromium.connect(fs.readFileSync(file, 'utf8'), { timeout: 10000 });
  try {
    const context = await browser.newContext({ acceptDownloads: false });
    try {
      const page = await context.newPage();
      page.setDefaultTimeout(20000);
      return await work(page);
    } finally {
      await context.close();
    }
  } finally {
    // On a connected client close() disconnects only this client.
    await browser.close();
  }
}

module.exports = { withPage };
if (require.main === module) serve().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
