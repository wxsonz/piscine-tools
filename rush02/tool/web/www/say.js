/* say.js: the "what they say" view (web/CONTRACT.md B2): one run's number in
   groups of three, the words wanted, the words printed, the first difference
   marked, with interactive group spotlight and step-by-step walk animation.
   A preset of nothing: it shows the team's real output. */

"use strict";

const SAY_WORD_CAP = 60;
const SAY_LIST_CAP = 400;
const SAY_WALK_MS = 460;

function say_words(text)
{
	return text.split(/\s+/).filter(function (w)
	{
		return w !== "";
	});
}

function say_short(word)
{
	if (word.length <= SAY_WORD_CAP)
		return word;
	return word.slice(0, SAY_WORD_CAP) + `… (${word.length})`;
}

/* the index of the first word that differs, or -1 */
function say_first_difference(want, got)
{
	const n = Math.max(want.length, got.length);

	for (let i = 0; i < n; i++)
	{
		if (want[i] !== got[i])
			return i;
	}
	return -1;
}

/* map each 3-digit group to its word range [start, end) in the wanted list */
function say_group_ranges(parts)
{
	const ranges = [];
	let cur = 0;

	for (let i = 0; i < parts.length; i++)
	{
		const p = parts[i];
		const count = (p.words ? p.words.length : 0) + (p.scale ? 1 : 0);

		ranges.push({start: cur, end: cur + count, silent: count === 0});
		cur += count;
	}
	return ranges;
}

/* got/wanted words as html: matched prefix, first difference, the rest */
function say_row_html(words, at, cls, word_group)
{
	if (!words.length)
		return "<span class=\"say-none\">nothing</span>";
	return words.slice(0, SAY_LIST_CAP).map(function (word, i)
	{
		let mark = "";

		if (at >= 0 && i === at)
			mark = " " + cls;
		else if (at < 0 || i < at)
			mark = " match";
		const gi = word_group && word_group[i] !== undefined
			? ` data-gi="${word_group[i]}"` : "";
		return `<span class="say-word${mark}" data-wi="${i}"${gi}>`
			+ `${page_esc(say_short(word))}</span>`;
	}).join(" ");
}

function say_diff_group(parts, ranges, at)
{
	if (at < 0)
		return -1;
	for (let i = 0; i < ranges.length; i++)
	{
		const r = ranges[i];

		if (at >= r.start && at < r.end)
			return i;
		if (r.silent && at === r.start && i < parts.length - 1)
			return i;
	}
	return ranges.length - 1;
}

function say_group_html(part, i, total, range, at, diff_gi, verdict)
{
	const after = total - 1 - i;
	const digits = part.digits.split("").map(function (d)
	{
		return `<span class="say-digit${d === "0" ? " zero" : ""}">${d}</span>`;
	}).join("");
	const places = part.digits.length === 3
		? "<div class=\"say-places\"><span>H</span><span>T</span><span>O</span></div>" : "";
	const missing = part.words === null || part.scale === null;
	const silent = !missing && range.silent;
	const has_diff = i === diff_gi;
	const is_ok = !missing && !silent && (verdict === "pass"
		|| (at >= 0 && range.end <= at));
	let cls = "say-group";

	if (missing)
		cls += " is-missing";
	else if (has_diff)
		cls += " is-diff";
	else if (silent)
		cls += " is-skip";
	else if (is_ok)
		cls += " is-match";

	const tag = after === 0 ? "×1" : `×10^${after * 3}`;
	const words = part.words === null ? "<i>no word in the dictionary</i>"
		: (silent ? "<i class=\"say-skip-lbl\">silent (skipped)</i>"
			: page_esc(part.words.map(say_short).join(" ")));
	const scale = part.scale === null ? "<i>no scale word</i>"
		: page_esc(say_short(part.scale));
	return `<button type="button" class="${cls}" data-gi="${i}" `
		+ `data-w0="${range.start}" data-w1="${range.end}" style="--d:${i}">`
		+ `<span class="say-gtag">${tag}</span>`
		+ `<div class="say-digits">${digits}</div>${places}`
		+ `<div class="say-words">${words}</div>`
		+ `<div class="say-scale">${scale}</div></button>`;
}

function say_default_callout(run, want, got, at)
{
	if (at >= 0)
	{
		const w = want[at] !== undefined ? `"${say_short(want[at])}"` : "(end)";
		const g = got[at] !== undefined ? `"${say_short(got[at])}"` : "(nothing)";

		return `<span class="say-co-bad">first mismatch at word #${at + 1}:</span> `
			+ `wanted <code>${page_esc(w)}</code> · printed <code>${page_esc(g)}</code>`;
	}
	if (run.verdict === "pass")
	{
		return `<span class="say-co-ok">all ${want.length} word(s) match</span> `
			+ "· hover or click a group to spotlight its words";
	}
	return "hover or click a group to spotlight its words";
}

function say_html(run, parts)
{
	const want = run.text === null ? [] : say_words(run.text);
	const got = say_words(run.stdout);
	const at = run.text === null ? -1 : say_first_difference(want, got);
	const ranges = say_group_ranges(parts);
	const word_group = [];
	const cls = {pass: "ok", fail: "bad", info: "na"}[run.verdict];

	for (let i = 0; i < ranges.length; i++)
	{
		for (let w = ranges[i].start; w < ranges[i].end; w++)
			word_group[w] = i;
	}
	const diff_gi = say_diff_group(parts, ranges, at);
	const groups_html = parts.map(function (part, i)
	{
		return say_group_html(part, i, parts.length, ranges[i], at, diff_gi,
			run.verdict);
	}).join("");
	let out = `<div class="say-groups">${groups_html}</div>`
		+ `<p class="say-callout">${say_default_callout(run, want, got, at)}</p>`
		+ "<div class=\"say-compare\">";

	/* 1. the words wanted, when there are any */
	if (run.text === null)
	{
		out += "<p class=\"say-line\" data-row=\"want\"><b>wanted</b> "
			+ (run.expect === "dicterr" ? "Dict Error" : "(not settled)") + "</p>";
	}
	else
	{
		out += "<p class=\"say-line\" data-row=\"want\"><b>wanted</b> "
			+ say_row_html(want, at, "want", word_group) + "</p>";
	}
	/* 2. the words printed */
	out += "<p class=\"say-line\" data-row=\"got\"><b>printed</b> "
		+ say_row_html(got, at, "diff", word_group) + "</p></div>";
	/* 3. the verdict, in the run's words */
	const why = run.reasons.concat(run.notes).join(" · ");
	out += `<p class="say-verdict"><span class="st ${cls}">${page_esc(run.verdict)}</span> `
		+ page_esc(why) + "</p>";
	return out;
}

function say_stop_walk(view)
{
	if (view.timer)
	{
		clearInterval(view.timer);
		view.timer = null;
	}
	view.walk_i = -1;
	const btn = view.root.querySelector(".say-play");
	if (btn)
		btn.innerHTML = "&#9654; Walk";
}

function say_apply_focus(view, gi)
{
	const body = view.root.querySelector(".say-body");
	const run = view.runs.find(function (r)
	{
		return r.id === view.run_id;
	});

	if (!body || !run)
		return;
	const parts = view.say[view.run_id] || [];
	const ranges = say_group_ranges(parts);
	const want = run.text === null ? [] : say_words(run.text);
	const got = say_words(run.stdout);
	const at = run.text === null ? -1 : say_first_difference(want, got);
	const groups = body.querySelectorAll(".say-group");
	const words = body.querySelectorAll(".say-word");
	const callout = body.querySelector(".say-callout");

	if (gi < 0 || gi >= parts.length)
	{
		for (const el of groups)
			el.classList.remove("active", "dim");
		for (const el of words)
			el.classList.remove("spot", "dim");
		if (callout)
			callout.innerHTML = say_default_callout(run, want, got, at);
		return;
	}
	const r = ranges[gi];
	const p = parts[gi];

	for (const el of groups)
	{
		const k = Number(el.dataset.gi);
		el.classList.toggle("active", k === gi);
		el.classList.toggle("dim", k !== gi);
	}
	for (const el of words)
	{
		const wi = Number(el.dataset.wi);
		const hit = r.silent ? (wi === at && at === r.start)
			: (wi >= r.start && wi < r.end);
		el.classList.toggle("spot", hit);
		el.classList.toggle("dim", !hit);
	}
	if (callout)
	{
		const gwords = p.words ? p.words.concat(p.scale ? [p.scale] : []) : [];
		if (p.words === null || p.scale === null)
			callout.innerHTML = `<b>group ${gi + 1} (${page_esc(p.digits)})</b>: missing word in dictionary`;
		else if (r.silent)
		{
			const extra = at === r.start && got[at] !== undefined
				? ` · <span class="say-co-bad">team printed "${page_esc(say_short(got[at]))}" here</span>`
				: "";
			callout.innerHTML = `<b>group ${gi + 1} (${page_esc(p.digits)})</b>: all zeros → skipped, no scale word${extra}`;
		}
		else
		{
			const says = gwords.map(say_short).join(" ");
			callout.innerHTML = `<b>group ${gi + 1} (${page_esc(p.digits)})</b> → `
				+ `<code>${page_esc(says)}</code>`;
		}
	}
}

function say_start_walk(view)
{
	const parts = view.say[view.run_id] || [];

	if (view.timer)
	{
		say_stop_walk(view);
		say_apply_focus(view, view.pin);
		return;
	}
	if (!parts.length)
		return;
	const btn = view.root.querySelector(".say-play");
	if (btn)
		btn.innerHTML = "&#9632; Stop";
	view.pin = -1;
	view.walk_i = 0;
	say_apply_focus(view, 0);
	view.timer = setInterval(function ()
	{
		view.walk_i++;
		if (view.walk_i >= parts.length)
		{
			say_stop_walk(view);
			say_apply_focus(view, -1);
			return;
		}
		say_apply_focus(view, view.walk_i);
	}, SAY_WALK_MS);
}

function say_wire_body(view)
{
	const body = view.root.querySelector(".say-body");

	body.addEventListener("mouseover", function (ev)
	{
		if (view.timer)
			return;
		const g = ev.target.closest(".say-group[data-gi]");
		const gi = g ? Number(g.dataset.gi) : -1;
		if (gi >= 0)
			say_apply_focus(view, gi);
	});
	body.addEventListener("mouseleave", function ()
	{
		if (view.timer)
			return;
		say_apply_focus(view, view.pin);
	});
	body.addEventListener("click", function (ev)
	{
		const g = ev.target.closest(".say-group[data-gi]");
		if (!g)
			return;
		say_stop_walk(view);
		const gi = Number(g.dataset.gi);
		view.pin = view.pin === gi ? -1 : gi;
		say_apply_focus(view, view.pin);
	});
}

function say_mount(root, runs, say)
{
	const shown = runs.filter(function (r)
	{
		return Boolean(r.number);
	});
	const view = {root: root, runs: shown, say: say || {}, run_id: "",
		pin: -1, walk_i: -1, timer: null};

	if (!shown.length)
	{
		root.innerHTML = "<p class=\"empty\">No runs to show: the turn-in does "
			+ "not build.</p>";
		return view;
	}
	root.innerHTML = "<div class=\"say-bar\"><label>run <select class=\"say-pick\">"
		+ shown.map(function (r)
		{
			const mark = r.verdict === "fail" ? "✗ " : "";

			return `<option value="${page_esc(r.id)}">${mark}${page_esc(r.id)} · `
				+ `${page_esc(say_short(r.number))}</option>`;
		}).join("") + "</select></label>"
		+ "<button class=\"btn small say-play\" type=\"button\" "
		+ "title=\"step through the groups left to right\">&#9654; Walk</button>"
		+ "</div><div class=\"say-body\"></div>";
	root.querySelector(".say-pick").onchange = function (ev)
	{
		say_show(view, ev.target.value);
	};
	root.querySelector(".say-play").onclick = function ()
	{
		say_start_walk(view);
	};
	say_wire_body(view);
	/* the first failing run, else the first */
	const first = shown.find(function (r)
	{
		return r.verdict === "fail";
	}) || shown[0];
	say_show(view, first.id);
	return view;
}

function say_show(view, run_id)
{
	const run = view.runs.find(function (r)
	{
		return r.id === run_id;
	});

	if (!run)
		return;
	say_stop_walk(view);
	view.run_id = run_id;
	view.pin = -1;
	view.root.querySelector(".say-pick").value = run_id;
	view.root.querySelector(".say-body").innerHTML =
		say_html(run, view.say[run_id] || []);
}

if (typeof module === "object" && module.exports)
{
	module.exports = {say_words: say_words,
		say_first_difference: say_first_difference};
}
