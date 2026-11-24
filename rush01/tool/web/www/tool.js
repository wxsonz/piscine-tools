/* tool.js: what is rush01 in the shared pages (teamweb/CONTRACT.md "TOOL"):
   its parts, words, the 3D view and the preset demos. Loaded first. */

"use strict";

const TOOL_BROKEN_SHOWN = 4;

function tool_run_output(run)
{
	if (run.grid)
		return `grid ${run.grid.length}x${run.grid.length}`;
	return "unparsed output";
}

/* the clues a grid breaks, the first few */
function tool_run_why(run)
{
	if (!run.broken.length)
		return "";
	const shown = run.broken.slice(0, TOOL_BROKEN_SHOWN).map(function (b)
	{
		return `${b.side} ${b.index + 1}: want ${b.want}, seen ${b.seen}`;
	});
	if (run.broken.length > TOOL_BROKEN_SHOWN)
		shown.push("…");
	return `<div class="broken">${page_esc(shown.join(" · "))}</div>`;
}

function tool_timing_text(t)
{
	if (t.slow4_over_ok4 === null || t.slow4_over_ok4 === undefined)
		return "";
	return ` · slow4 / ok4 = ${t.slow4_over_ok4}x`;
}

function tool_bonus_word(bonus)
{
	if (!bonus || !bonus.largest_n)
		return "";
	return `${bonus.largest_n}x${bonus.largest_n}`;
}

function tool_bonus_gate(judge)
{
	const bo = judge.bonus;
	const gate = {title: "Bonus", goto: "group:bonusN", state: "na",
		text: "not run: re-run"};

	if (bo && bo.largest_n)
	{
		gate.state = bo.counted ? "ok" : "na";
		gate.text = "up to " + tool_bonus_word(bo)
			+ (bo.counted ? "" : " · not counted");
	}
	else if (bo)
		gate.text = Object.keys(bo.sizes).length ? "5x5 fails" : bo.note;
	return gate;
}

function tool_bonus_html(b)
{
	if (!b || !Object.keys(b.sizes).length)
		return "";
	const sizes = Object.entries(b.sizes).map(function (kv)
	{
		return `${kv[0]}x${kv[0]} ${kv[1]}`;
	}).join(" · ");
	return `<p class="diag ${b.counted && b.largest_n ? "ok" : "na"}">Bonus: `
		+ (b.largest_n ? "up to " + tool_bonus_word(b) : "none")
		+ (b.note ? ` · ${page_esc(b.note)}` : "")
		+ `</p><p class="hint">${page_esc(sizes)}</p>`;
}

function tool_view_state()
{
	return {flat: false, rx: SKY_VIEWS.iso[0], rz: SKY_VIEWS.iso[1], lift: 0,
		size: 0, hover_clue: -1, pin_clue: -1, dragging: false, dragged: false};
}

function tool_view_reset(view)
{
	view.hover_clue = -1;
	view.pin_clue = -1;
}

const TOOL = {
	rules: {
		word: "sheet",
		long: "eval sheet",
		title: "Eval sheet: details",
		group: "evalsheet",
		group_title: "Eliminatory tests (sheet)",
		test_word: "eliminatory",
		gate: "Eliminatory",
		ok_text: "sheet OK",
		fail_text: "STOP eliminatory",
		fail_key: "eliminatory",
		fail_state: "stop",
		fail_note: ": no points",
		crash_word: "Crash (sheet)",
		runs_note: "Eliminatory = the eval sheet's tests. Every other group is "
			+ "our own bank: extra checks, harder than the sheet, to ask "
			+ "about, not points."
	},
	group_title: function (group)
	{
		return group;
	},
	title: "Rush01",
	key: "rush01",
	parts: ["parse", "data", "solve", "print"],
	part_label: {parse: "Parse", data: "Data", solve: "Solve", print: "Print"},
	build_text: "builds with -Wall -Wextra -Werror",
	allowed_text: "write, malloc, free",
	nothing_to_explain: "nothing to explain: no wrong grid and no Error on a "
		+ "valid puzzle",
	mistake_word: "misreading",
	run_output: tool_run_output,
	run_why: tool_run_why,
	can_show: function (run)
	{
		return Boolean(sky_clues_from_argv(run.argv));
	},
	show_word: "3D",
	show_mount: function (box, runs)
	{
		return sky_mount(box, runs);
	},
	show_run: function (view, run_id)
	{
		sky_show(view, run_id);
	},
	project_facts: function ()
	{
		return [];
	},
	timing_text: tool_timing_text,
	bonus_word: tool_bonus_word,
	bonus_gate: tool_bonus_gate,
	bonus_html: tool_bonus_html,
	demo: {
		first: "solve_bt_clue_line",
		compare_part: "solve",
		left: "solve_bt_unique",
		right: "solve_bt_clue_line",
		sample: "asym",
		sample_word: "puzzle",
		done_word: "SOLVED",
		view_state: tool_view_state,
		view_reset: tool_view_reset,
		draw: {
			solve: function (state, rec, stage, step)
			{
				demo_draw_solve(state, rec, stage, step);
			},
			parse: function (state, rec, stage, step)
			{
				demo_draw_parse(state, rec, stage, step);
			},
			data: function (state, rec, stage, step)
			{
				demo_draw_data(state, rec, stage, step);
			},
			print: function (state, rec, stage, step)
			{
				demo_draw_print(state, rec, stage, step);
			}
		},
		stats: function (rec)
		{
			return demo_stats_html(rec);
		}
	}
};
