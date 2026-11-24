/* demo_play.js: the shared step player of the preset demos, and the modal of
   the team page. Each tool brings demos_gen.js (steps) and its drawings
   (TOOL.demo.draw). Always labelled as a preset (AGENTS.md rule 1). */

"use strict";

const DEMO_SPEEDS_MS = [650, 260, 90, 25];
const DEMO_PRESET_BANNER = "How this approach works (preset), not their code";
const DEMO_OP_LABEL = {
	place: "PLACE",
	prefill: "DEDUCE",
	prune: "PRUNE",
	reject: "REJECT",
	backtrack: "UNDO",
	check: "CHECK",
	store: "STORE",
	skip: "SKIP",
	buffer: "BUFFER",
	flush: "FLUSH",
	emit: "WRITE",
	done: TOOL.demo.done_word,
	cap: "CAPPED",
	error: "ERROR"
};

/* Mount a self-contained preset demo player inside root.
   opts: {demo_id, entry, puzzle_id, show_puzzle_pick, compact}. */
function demo_mount(root, opts)
{
	const state = {
		root: root,
		demo_id: opts.demo_id,
		entry: opts.entry || null,
		puzzle_id: opts.puzzle_id || DEMO_PUZZLES[0].id,
		rec: null,
		idx: 0,
		prev_idx: -1,
		prev_step: null,
		timer: null,
		speed_i: 1,
		view: TOOL.demo.view_state(),
		compact: Boolean(opts.compact)
	};

	/* 1. shell: truth banner, controls, color-coded timeline, stage, caption */
	let pick_html = "";
	if (opts.show_puzzle_pick !== false)
	{
		pick_html = "<label class=\"demo-picklab\">" + TOOL.demo.sample_word + " <select class=\"demo-pick\">"
			+ DEMO_PUZZLES.map(function (p)
			{
				const sel = p.id === state.puzzle_id ? " selected" : "";
				return `<option value="${page_esc(p.id)}"${sel}>`
					+ `${page_esc(p.label)}</option>`;
			}).join("") + "</select></label>";
	}
	root.innerHTML = `<div class="demo-wrap${state.compact ? " compact" : ""}">`
		+ `<p class="demo-preset-tag">${DEMO_PRESET_BANNER}</p>`
		+ "<div class=\"demo-bar\">"
		+ "<button class=\"btn small\" type=\"button\" data-act=\"reset\" title=\"reset\">&#8634;</button>"
		+ "<button class=\"btn small\" type=\"button\" data-act=\"prev\" title=\"step back\">&#9664;</button>"
		+ "<button class=\"btn small go\" type=\"button\" data-act=\"play\">&#9654; Play</button>"
		+ "<button class=\"btn small\" type=\"button\" data-act=\"next\" title=\"step forward\">&#9654;|</button>"
		+ "<button class=\"btn small\" type=\"button\" data-act=\"end\" title=\"jump to end\">&#9197;</button>"
		+ "<button class=\"btn small\" type=\"button\" data-act=\"speed\">1x</button>"
		+ "<span class=\"sp\"></span>"
		+ pick_html
		+ "<span class=\"demo-count\"></span></div>"
		+ "<div class=\"demo-scrub\" role=\"slider\" tabindex=\"0\" "
		+ "aria-label=\"step timeline\" title=\"click or drag to scrub steps\">"
		+ "<div class=\"demo-scrub-rail\"></div>"
		+ "<div class=\"demo-scrub-head\"></div></div>"
		+ "<div class=\"demo-stage\"></div>"
		+ "<p class=\"demo-caption\"></p>"
		+ "<div class=\"demo-stats\"></div></div>";
	/* 2. wire controls + interactive scrubber */
	root.querySelector(".demo-bar").addEventListener("click", function (ev)
	{
		const btn = ev.target.closest("[data-act]");
		if (!btn)
			return;
		demo_control(state, btn.dataset.act);
	});
	demo_wire_scrub(state, root.querySelector(".demo-scrub"));
	const pick = root.querySelector(".demo-pick");
	if (pick)
	{
		pick.onchange = function ()
		{
			demo_stop(state);
			state.puzzle_id = pick.value;
			demo_load(state);
		};
	}
	/* 3. generate steps and draw step 0 */
	demo_load(state);
	return state;
}

function demo_wire_scrub(state, scrub)
{
	function jump(client_x)
	{
		if (!state.rec || !state.rec.steps.length)
			return;
		const rect = scrub.getBoundingClientRect();
		const frac = Math.max(0, Math.min(1,
			(client_x - rect.left) / Math.max(1, rect.width)));
		const target = Math.round(frac * (state.rec.steps.length - 1));

		if (target !== state.idx)
		{
			state.prev_idx = state.idx;
			state.prev_step = state.rec.steps[state.idx] || null;
			state.idx = target;
			demo_draw(state);
		}
	}

	scrub.addEventListener("pointerdown", function (ev)
	{
		demo_stop(state);
		jump(ev.clientX);
		function move(e)
		{
			jump(e.clientX);
		}
		function up()
		{
			window.removeEventListener("pointermove", move);
			window.removeEventListener("pointerup", up);
			window.removeEventListener("pointercancel", up);
		}
		window.addEventListener("pointermove", move);
		window.addEventListener("pointerup", up);
		window.addEventListener("pointercancel", up);
	});
	scrub.addEventListener("keydown", function (ev)
	{
		if (ev.key === "ArrowRight")
		{
			ev.preventDefault();
			demo_control(state, "next");
		}
		else if (ev.key === "ArrowLeft")
		{
			ev.preventDefault();
			demo_control(state, "prev");
		}
	});
}

/* Paint one CSS linear-gradient representing every step's operation color. */
function demo_paint_scrub(state)
{
	const rail = state.root.querySelector(".demo-scrub-rail");
	const rec = state.rec;

	if (!rail || !rec || !rec.steps.length)
		return;
	const n = rec.steps.length;
	const stops = [];
	let run_col = null;
	let run_start = 0;

	function op_color(op)
	{
		if (op === "prefill" || op === "buffer")
			return "var(--gold-hi)";
		if (op === "prune" || op === "reject" || op === "error" || op === "cap")
			return "var(--orange)";
		if (op === "backtrack")
			return "color-mix(in srgb, var(--orange) 52%, var(--card))";
		if (op === "place" || op === "store" || op === "emit" || op === "flush"
			|| op === "done")
			return "var(--teal)";
		return "color-mix(in srgb, var(--body) 40%, transparent)";
	}
	for (let i = 0; i <= n; i++)
	{
		const col = i < n ? op_color(rec.steps[i].op) : null;
		if (col !== run_col)
		{
			if (run_col !== null)
			{
				const a = (100 * run_start / n).toFixed(2);
				const b = (100 * i / n).toFixed(2);
				stops.push(`${run_col} ${a}% ${b}%`);
			}
			run_col = col;
			run_start = i;
		}
	}
	rail.style.background = `linear-gradient(to right, ${stops.join(", ")})`;
}

function demo_load(state)
{
	demo_stop(state);
	state.rec = demo_run(state.demo_id, state.puzzle_id);
	state.idx = 0;
	state.prev_idx = -1;
	state.prev_step = null;
	TOOL.demo.view_reset(state.view);
	if (!state.rec || !state.rec.steps.length)
	{
		state.root.querySelector(".demo-stage").innerHTML =
			"<p class=\"empty\">No preset demo for this entry.</p>";
		return;
	}
	demo_paint_scrub(state);
	demo_draw(state);
}

function demo_stop(state)
{
	if (state.timer)
	{
		clearInterval(state.timer);
		state.timer = null;
	}
	const btn = state.root.querySelector("[data-act=\"play\"]");
	if (btn)
		btn.innerHTML = "&#9654; Play";
}

function demo_step_to(state, next_idx)
{
	state.prev_idx = state.idx;
	state.prev_step = state.rec.steps[state.idx] || null;
	state.idx = next_idx;
	demo_draw(state);
}

function demo_control(state, act)
{
	if (!state.rec)
		return;
	const last = state.rec.steps.length - 1;

	if (act === "reset")
	{
		demo_stop(state);
		state.prev_idx = -1;
		state.prev_step = null;
		state.idx = 0;
		demo_draw(state);
	}
	else if (act === "prev")
	{
		demo_stop(state);
		if (state.idx > 0)
			demo_step_to(state, state.idx - 1);
	}
	else if (act === "next")
	{
		demo_stop(state);
		if (state.idx < last)
			demo_step_to(state, state.idx + 1);
	}
	else if (act === "end")
	{
		demo_stop(state);
		demo_step_to(state, last);
	}
	else if (act === "speed")
	{
		const labels = ["0.5x", "1x", "3x", "10x"];
		state.speed_i = (state.speed_i + 1) % DEMO_SPEEDS_MS.length;
		state.root.querySelector("[data-act=\"speed\"]").textContent =
			labels[state.speed_i];
		if (state.timer)
		{
			demo_stop(state);
			demo_control(state, "play");
		}
	}
	else if (act === "play")
	{
		if (state.timer)
		{
			demo_stop(state);
			return;
		}
		if (state.idx >= last)
		{
			state.prev_idx = -1;
			state.prev_step = null;
			state.idx = 0;
		}
		state.root.querySelector("[data-act=\"play\"]").innerHTML = "&#9646;&#9646; Pause";
		state.timer = setInterval(function ()
		{
			if (state.idx >= last)
			{
				demo_stop(state);
				return;
			}
			demo_step_to(state, state.idx + 1);
		}, DEMO_SPEEDS_MS[state.speed_i]);
	}
}

/* Draw the current step using the shared renderer for rec.kind. */
function demo_draw(state)
{
	const rec = state.rec;
	const step = rec.steps[state.idx];
	const stage = state.root.querySelector(".demo-stage");
	const cap = state.root.querySelector(".demo-caption");
	const stats = state.root.querySelector(".demo-stats");
	const scrub = state.root.querySelector(".demo-scrub");
	const head = state.root.querySelector(".demo-scrub-head");
	const total_note = rec.total > rec.steps.length
		? ` (${rec.total} total)` : "";
	const op = step.op || "check";
	const pill = DEMO_OP_LABEL[op] || op.toUpperCase();

	/* 1. step counter, scrubber playhead, and operation caption */
	state.root.querySelector(".demo-count").textContent =
		`step ${state.idx + 1}/${rec.steps.length}${total_note}`;
	if (head && scrub)
	{
		const pct = rec.steps.length > 1
			? (100 * state.idx / (rec.steps.length - 1)) : 100;
		head.style.left = pct.toFixed(2) + "%";
		scrub.setAttribute("aria-valuemin", "1");
		scrub.setAttribute("aria-valuemax", String(rec.steps.length));
		scrub.setAttribute("aria-valuenow", String(state.idx + 1));
	}
	cap.className = "demo-caption op-" + op;
	cap.innerHTML = `<span class="demo-op-pill op-${page_esc(op)}">`
		+ `${page_esc(pill)}</span> ${page_esc(step.text || "")}`;
	/* 2. part-specific stage */
	TOOL.demo.draw[rec.kind](state, rec, stage, step);
	/* 3. truth stats strip */
	stats.innerHTML = TOOL.demo.stats(rec);
}

/* ---- 3-axis approach rating strip (complexity / effectiveness / impl) --- */

const DEMO_RATING_AXES = [
	{key: "complexity", title: "Complexity"},
	{key: "effectiveness", title: "Effectiveness"},
	{key: "implementation", title: "Implementation"}
];

function demo_rating_tone(score)
{
	if (score >= 4)
		return "ok";
	if (score === 3)
		return "mid";
	return "low";
}

function demo_ratings_html(rating, compact)
{
	if (!rating)
		return "";
	return DEMO_RATING_AXES.map(function (axis, idx)
	{
		const item = rating[axis.key];

		if (!item)
			return "";
		const score = Math.max(0, Math.min(5, Number(item.score) || 0));
		const tone = demo_rating_tone(score);
		let pips = "";

		for (let i = 0; i < 5; i++)
		{
			const on = i < score ? " on" : "";
			pips += `<i class="rt-pip${on}" style="--p:${i}"></i>`;
		}
		const why = !compact && item.why
			? `<p class="rt-why">${page_esc(item.why)}</p>` : "";
		return `<div class="rt-card ${tone}" style="--d:${idx}" `
			+ `title="${page_esc(item.why || "")}">`
			+ `<div class="rt-top"><span class="rt-name">${axis.title}</span>`
			+ `<span class="rt-num">${score}/5</span></div>`
			+ `<div class="rt-pips" aria-label="${axis.title} ${score} out of 5">${pips}</div>`
			+ `<span class="rt-tag">${page_esc(item.label || "")}</span>`
			+ `${why}</div>`;
	}).join("");
}

/* ---- Modal helper for /team/<name> "show how it works" button ------------ */

function demo_open_modal(entry, demo_id)
{
	let dlg = document.getElementById("demo-modal");

	/* 1. create modal overlay once */
	if (!dlg)
	{
		dlg = document.createElement("div");
		dlg.id = "demo-modal";
		dlg.className = "demo-modal";
		dlg.innerHTML = "<div class=\"card demo-modal-card\">"
			+ "<span class=\"tape c\"></span>"
			+ "<div class=\"demo-modal-head\"><div>"
			+ "<p class=\"lab\" id=\"dm-part\"></p>"
			+ "<h3 id=\"dm-title\"></h3>"
			+ "<p class=\"explain\" id=\"dm-explain\"></p></div>"
			+ "<div class=\"tools\">"
			+ "<a class=\"btn small\" id=\"dm-lib\" href=\"/library\">library</a>"
			+ "<button class=\"btn small\" id=\"dm-close\" type=\"button\">close</button>"
			+ "</div></div><div class=\"lib-ratings compact\" id=\"dm-ratings\" hidden></div>"
			+ "<div id=\"dm-body\"></div></div>";
		document.body.appendChild(dlg);
		dlg.addEventListener("click", function (ev)
		{
			if (ev.target === dlg || ev.target.id === "dm-close")
				demo_close_modal();
		});
		document.addEventListener("keydown", function (ev)
		{
			if (ev.key === "Escape" && !dlg.hidden)
				demo_close_modal();
		});
	}
	/* 2. stop any previous playback and mount the requested preset */
	if (dlg._state)
		demo_stop(dlg._state);
	const key = String(demo_id || (entry && entry.demo) || "").replace(".", "_");
	dlg.querySelector("#dm-part").textContent = entry
		? (entry.part.toUpperCase() + (entry.tier !== null && entry.tier !== undefined
			? ` · TIER ${entry.tier}` : "")) : "PRESET DEMO";
	dlg.querySelector("#dm-title").textContent = entry ? entry.name : key;
	dlg.querySelector("#dm-explain").textContent = entry ? entry.explain : "";
	const rbox = dlg.querySelector("#dm-ratings");
	const rhtml = entry && entry.rating ? demo_ratings_html(entry.rating, true) : "";
	rbox.hidden = !rhtml;
	rbox.innerHTML = rhtml;
	dlg.querySelector("#dm-lib").href = "/library#" + encodeURIComponent(key);
	dlg.hidden = false;
	dlg._state = demo_mount(dlg.querySelector("#dm-body"), {
		demo_id: key,
		entry: entry,
		show_puzzle_pick: true
	});
}

function demo_close_modal()
{
	const dlg = document.getElementById("demo-modal");

	if (!dlg)
		return;
	if (dlg._state)
		demo_stop(dlg._state);
	dlg.hidden = true;
}
