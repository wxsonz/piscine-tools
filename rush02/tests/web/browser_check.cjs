// browser_check.cjs: headless chromium on real reports (web/CONTRACT.md).
//   node browser_check.cjs <playwright-core dir> <chromium> <base url>
// Prints one JSON line: {errors: [...], facts: {...}}.
const [pw_dir, chrome, base] = process.argv.slice(2);
const { chromium } = require(pw_dir);

async function open_page(browser, path, errors)
{
	const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });

	page.on("console", function (m)
	{
		if (m.type() === "error")
			errors.push(path + ": " + m.text());
	});
	page.on("pageerror", function (e)
	{
		errors.push(path + ": page error: " + e.message);
	});
	await page.goto(base + path);
	await page.waitForSelector("#notice", { timeout: 15000 });
	return page;
}

async function check_dash(browser, errors)
{
	const page = await open_page(browser, "/", errors);

	await page.waitForSelector(".trow[data-team] .r-part", { timeout: 15000 });
	const facts = await page.evaluate(function ()
	{
		const rows = {};

		for (const row of document.querySelectorAll(".trow[data-team]"))
		{
			rows[row.dataset.team] = {
				parts: row.querySelectorAll(".r-part").length,
				stamp: row.querySelector(".r-stamp").textContent.trim()
			};
		}
		return {rows: rows, text: document.body.innerText};
	});
	await page.close();
	return facts;
}

async function check_team(browser, errors, name)
{
	const page = await open_page(browser, "/team/" + name, errors);

	await page.waitForSelector(".gate", { timeout: 15000 });
	await page.waitForSelector("#source .graphwrap", { state: "attached", timeout: 15000 });
	const facts = await page.evaluate(function ()
	{
		return {
			gates: document.querySelectorAll(".gate").length,
			parts: document.querySelectorAll("article.part").length,
			groups: document.querySelectorAll("details.group").length,
			picked: (document.querySelector(".say-pick") || {}).value || "",
			say_groups: document.querySelectorAll(".say-group").length,
			diff: Array.from(document.querySelectorAll(".say-word.diff")).map(
				function (el)
				{
					return el.textContent;
				}),
			text: document.body.innerText,
			all_text: document.body.textContent
		};
	});
	if (facts.picked)
	{
		await page.click(".say-group[data-gi=\"0\"]");
		facts.spot = await page.evaluate(function ()
		{
			return {
				active: document.querySelectorAll(".say-group.active").length,
				words: document.querySelectorAll(".say-word.spot").length
			};
		});
		await page.click(".say-play");
		await page.waitForTimeout(120);
		await page.click(".say-play");
		await page.click("[data-deck=\"runs\"]");
		await page.evaluate(function ()
		{
			document.querySelector("[data-show=\"numbers-37\"]").click();
		});
		facts.shown = await page.evaluate(function ()
		{
			return Array.from(document.querySelectorAll(".say-digits")).map(
				function (el)
				{
					return el.textContent;
				});
		});
	}
	await page.close();
	return facts;
}

async function check_library(browser, errors)
{
	const page = await open_page(browser, "/library", errors);
	const facts = {titles: 0, tag: "", empty: 0, ratings: 0};

	await page.waitForSelector(".lib-item", { timeout: 15000 });
	const count = await page.$$eval(".lib-item", function (els)
	{
		return els.length;
	});
	for (let i = 0; i < count; i++)
	{
		await page.evaluate(function (k)
		{
			document.querySelectorAll(".lib-item")[k].click();
		}, i);
		await page.click(".demo-bar [data-act=\"next\"]");
		await page.click(".demo-bar [data-act=\"end\"]");
		facts.titles++;
		facts.ratings += await page.$$eval("#lib-ratings .rt-card", function (els)
		{
			return els.length === 3 ? 1 : 0;
		});
		facts.empty += await page.$$eval("#lib-demo .empty", function (els)
		{
			return els.length;
		});
	}
	facts.tag = await page.textContent(".demo-preset-tag");
	await page.click("#mode-compare");
	facts.cmp_ratings = await page.$$eval("#compare-view .rt-card", function (els)
	{
		return els.length;
	});
	await page.click("#cmp-end");
	await page.waitForTimeout(300);
	facts.vs = await page.textContent("#vs-l-done");
	await page.close();
	return facts;
}

(async function ()
{
	const browser = await chromium.launch({ executablePath: chrome,
		args: ["--no-sandbox", "--disable-extensions"] });
	const errors = [];
	const facts = {};

	try
	{
		facts.dash = await check_dash(browser, errors);
		facts.b1 = await check_team(browser, errors, "b1");
		facts.d1 = await check_team(browser, errors, "d1");
		facts.library = await check_library(browser, errors);
	}
	catch (e)
	{
		errors.push("failure: " + e.message.split("\n")[0]);
	}
	await browser.close();
	console.log(JSON.stringify({ errors: errors, facts: facts }));
})();
