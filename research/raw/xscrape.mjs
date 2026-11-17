const task = await taskSpace(4);
const page = task.page("p1");
const queries = ["claude desktop theme github", "claude code theme mod", "claude code themes desktop app", "claude backdrop mod", "made a theme for claude", "\"theme-examples\" claude", "claude custom theme animated background", "claude desktop theme pack", "claude code desktop wallpaper"];
for (const q of queries) {
  const seen = new Map();
  try {
    await page.goto("https://x.com/search?q=" + encodeURIComponent(q + " since:2026-11-12") + "&f=top", { timeout: 45000 });
    await page.waitForTimeout(4000);
    for (let i = 0; i < 6; i++) {
      const rows = await page.evaluate(() => [...document.querySelectorAll('article')].map(a => ({
        user: a.querySelector('[data-testid="User-Name"]')?.innerText?.split('\n').slice(0,2).join(' '),
        url: [...a.querySelectorAll('a[href*="/status/"]')].map(x=>x.href).find(h=>/status\/\d+$/.test(h)),
        text: (a.querySelector('[data-testid="tweetText"]')?.innerText || '').replace(/\s+/g,' ').slice(0,280),
        links: [...a.querySelectorAll('[data-testid="tweetText"] a[href*="t.co"], [data-testid="card.wrapper"] a')].map(x=>x.innerText.replace(/\s|…/g,'')).filter(Boolean),
        likes: a.querySelector('[data-testid="like"]')?.innerText || '0',
      })));
      rows.forEach(r => r.url && seen.set(r.url, r));
      await page.evaluate(() => window.scrollBy(0, 2500));
      await page.waitForTimeout(2000);
    }
  } catch (e) { console.log("ERR", q, String(e).slice(0,200)); }
  console.log("@@" + JSON.stringify({ q, rows: [...seen.values()] }));
}
