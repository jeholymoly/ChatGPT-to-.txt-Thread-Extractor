const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

async function scrapeThread(url) {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  try {
    console.log(`🌐 Loading: ${url}`);
    await page.goto(url, { waitUntil: 'networkidle' });

    // Scroll to load more messages
    await page.evaluate(async () => {
      for (let i = 0; i < 10; i++) {
        window.scrollBy(0, document.body.scrollHeight);
        await new Promise(r => setTimeout(r, 500));
      }
    });

    const messages = await page.$$eval('[data-message-author-role]', nodes =>
      nodes.map(node => ({
        role: node.getAttribute('data-message-author-role'),
        text: node.innerText.trim()
      }))
    );

    if (!messages || messages.length === 0) {
      console.error(`❌ Failed to scrape: No messages found for ${url}`);
      return;
    }

    const title = await page.title();
    console.log(`🧠 Thread title: ${title}`);
    console.log(`💬 Messages extracted: ${messages.length}`);

    const sanitize = str =>
      str.toLowerCase().replace(/[^a-z0-9]+/gi, '_').replace(/^_+|_+$/g, '');

    const safeName = sanitize(title);
    const outputDir = path.join(__dirname, '..', 'output', 'json');
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    const outputPath = path.join(outputDir, `${safeName}.json`);
    const output = { title, messages };
    fs.writeFileSync(outputPath, JSON.stringify(output, null, 2), 'utf-8');
    console.log(`✅ Saved thread to ${outputPath}`);
  } catch (err) {
    console.error(`❌ Failed to scrape ${url}: ${err.message || err}`);
  } finally {
    await browser.close();
  }
}

const url = process.argv[2];
if (!url) {
  console.error('❌ Please provide a ChatGPT thread URL.');
  process.exit(1);
}

scrapeThread(url);
