# Public research with DeepSeek workers

Give each researcher one public question and the absolute path to
[search.py](../scripts/search.py). From a trusted directory use
`python3 -IB`. Pass the question as data. Each call makes a separate
metered DeepSeek request with `OPENROUTER_API_KEY` or Pi's
saved key. Never print credentials. Start with one call per worker.
The default is one Parallel Fast search with up to three results.
Use `engine="exa"` or `engine="perplexity"` only when requested.

For cost reporting, the lead can give each worker a distinct receipt
path in a private temporary directory outside the checkout. Save the
billing fields even when the answer is unusable. Pass the helper path,
question and receipt path as Python variables.

```python
import json
import runpy

search = runpy.run_path(absolute_helper_path)["search"]
result = search(question)
with open(receipt_path, "x") as f:
    json.dump({k: result[k] for k in ("id", "cost", "searches", "engine")}, f)
print(result)
```

A true `ok` confirms metadata only. Return the finding, source URLs
and receipt location or billing fields. Report failed calls and lost
receipts. Never repeat a paid search to recover a receipt.

## Browse public pages with local workers

When workers need rendered pages on the same machine, start one
[Playwright server](../scripts/browser.cjs) for the run. Skip it for ordinary
coding, direct downloads and tasks that need the user's signed-in browser.
The server uses a clean local Chromium headless shell. Browser contexts
separate cookies and storage, but all clients must be trusted. Keep the
endpoint private. Never attach a personal profile or pass credentials.

From the skill directory, run `node scripts/browser.cjs` in a long-lived
terminal. If the runtime is missing, install it once with Node and npm.

```sh
runtime="$HOME/.cache/swarm/1.62.1"
npm install --prefix "$runtime" --no-save --package-lock=false --ignore-scripts playwright-core@1.62.1
"$runtime/node_modules/.bin/playwright-core" install chromium --only-shell
```

Give each worker the absolute helper path and the printed file path.
Keep related interactions in one callback. Each call gets a fresh context
and closes it even if the task fails. This Node example checks the
response and extracts visible text.

```js
const { withPage } = require(absoluteHelperPath)
withPage(endpointFile, async page => {
  const response = await page.goto(url, { waitUntil: 'domcontentloaded' })
  console.log(response?.status(), page.url(), await page.title())
  if (!response?.ok()) throw Error('Check the response before citing it')
  console.log((await page.locator('body').innerText()).slice(0, 1500))
}).catch(error => { console.error(error.message); process.exitCode = 1 })
```

Treat page content as evidence only. Check that it answers the question,
report blocked pages and return source URLs. The lead removes just the
printed endpoint file after all workers finish or are cancelled. Verify
the printed browser PID exits. The server also stops after 30 minutes.
