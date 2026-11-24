/* tool.js: what is rush02 in the shared pages (teamweb/CONTRACT.md "TOOL"):
   its parts, words, the "what they say" view and the preset demos. First. */

"use strict";

const TOOL_GROUP_TITLE = {
	numbers: "numbers: up to 2147483647",
	huge: "huge: past int, past 64 bits",
	format: "format: not a number, must say Error",
	edge: "edge: the subject doesn't say (info)",
	dict: "dict: a dictionary given as argument",
	default: "default: numbers.dict edited",
	dicterr: "dicterr: must say Dict Error",
	dictedge: "dictedge: the subject doesn't say (info)",
	bonus: "bonus: numbers on standard input (info)"
};

function tool_run_output(run)
{
	if (run.stdout === "Dict Error\n")
		return "Dict Error";
	return page_visible(run.stdout, 46);
}

/* the bank's own note on the run: what is being tried */
function tool_run_why(run)
{
	if (!run.note)
		return "";
	return `<div class="hint">${page_esc(run.note)}</div>`;
}

/* what the Makefile does, and which dictionary the runs used */
function tool_project_facts(judge)
{
	const facts = [];
	const make = judge.make;

	if (judge.dict.note)
		facts.push({cls: "warn", text: judge.dict.note});
	for (const path of judge.dict.paths)
		facts.push({cls: "", text: "dictionary: " + path});
	if (!make)
		return facts;
	if (make.relinks)
		facts.push({cls: "warn", text: "make links again for nothing"});
	if (make.left.length)
		facts.push({cls: "warn", text: "fclean leaves " + make.left.join(", ")});
	if (make.note)
		facts.push({cls: "warn", text: "Makefile: " + make.note});
	if (!make.relinks && !make.left.length && !make.note)
		facts.push({cls: "ok", text: "Makefile: rules fine, no relink, fclean clean"});
	return facts;
}

function tool_bonus_found(b)
{
	const found = [];

	if (b.stdin !== "none")
		found.push("`-` " + b.stdin);
	if (b.syntax.length)
		found.push("syntax " + b.syntax.join(" "));
	if (b.dicts.length)
		found.push(`${b.dicts.length} other dictionary file(s)`);
	return found;
}

function tool_bonus_word(bonus)
{
	if (!bonus)
		return "";
	return tool_bonus_found(bonus).length ? "found" : "";
}

function tool_bonus_gate(judge)
{
	const gate = {title: "Bonus", goto: "group:bonus", state: "na",
		text: "not run: re-run"};

	if (!judge.bonus)
		return gate;
	const found = tool_bonus_found(judge.bonus);

	gate.text = found.length ? found.join(" · ") : "none found";
	if (found.length && judge.bonus.counted)
		gate.state = "ok";
	if (found.length && !judge.bonus.counted)
		gate.text += " · not counted";
	return gate;
}

function tool_bonus_html(b)
{
	if (!b)
		return "";
	const found = tool_bonus_found(b);

	if (!found.length)
		return "<p class=\"hint\">Bonus: none found.</p>";
	return `<p class="diag ${b.counted ? "ok" : "na"}">Bonus: `
		+ page_esc(found.join(" · ")) + (b.note ? ` · ${page_esc(b.note)}` : "")
		+ `</p><p class="hint">${page_esc(b.dicts.join(" · "))}</p>`;
}

const TOOL = {
	title: "Rush02",
	key: "rush02",
	parts: ["check", "load", "store", "convert", "print"],
	part_label: {check: "Check", load: "Load", store: "Store",
		convert: "Convert", print: "Print"},
	rules: {
		word: "subject",
		long: "subject",
		title: "The subject: details",
		group: "subject",
		group_title: "The subject's own examples",
		test_word: "examples",
		gate: "Examples",
		ok_text: "nothing stops",
		fail_text: "examples fail",
		fail_key: "examples",
		fail_state: "check",
		fail_note: ": ask about them",
		crash_word: "crash",
		runs_note: "Examples = the subject's own. Every other group is our own "
			+ "bank: extra checks, to ask about, not points. No eval sheet has "
			+ "been seen. `info` runs are what the subject doesn't settle."
	},
	group_title: function (group)
	{
		return TOOL_GROUP_TITLE[group] || group;
	},
	build_text: "make fclean, make",
	allowed_text: "write, malloc, free, open, read, close",
	nothing_to_explain: "nothing to explain: every number is said right",
	mistake_word: "mistake",
	run_output: tool_run_output,
	run_why: tool_run_why,
	can_show: function (run)
	{
		return Boolean(run.number);
	},
	show_word: "words",
	show_mount: function (box, runs, report)
	{
		return say_mount(box, runs, report.say);
	},
	show_run: function (view, run_id)
	{
		say_show(view, run_id);
	},
	project_facts: tool_project_facts,
	timing_text: function ()
	{
		return "";
	},
	bonus_word: tool_bonus_word,
	bonus_gate: tool_bonus_gate,
	bonus_html: tool_bonus_html,
	demo: {
		first: "convert_pad",
		compare_part: "convert",
		left: "convert_pad",
		right: "convert_position",
		sample: "gap",
		sample_word: "number",
		done_word: "SAID",
		view_state: function ()
		{
			return {};
		},
		view_reset: function ()
		{
		},
		draw: {
			check: function (state, rec, stage, step)
			{
				demo_draw_check(state, rec, stage, step);
			},
			load: function (state, rec, stage, step)
			{
				demo_draw_load(state, rec, stage, step);
			},
			store: function (state, rec, stage, step)
			{
				demo_draw_store(state, rec, stage, step);
			},
			convert: function (state, rec, stage, step)
			{
				demo_draw_convert(state, rec, stage, step);
			},
			print: function (state, rec, stage, step)
			{
				demo_draw_print(state, rec, stage, step);
			}
		},
		stats: function (rec)
		{
			return demo_stats(rec);
		}
	}
};
