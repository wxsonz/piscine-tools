/* demos_gen.js: pure step generators, one per catalog entry (web/CONTRACT.md
   B4). No DOM; exported for node tests. Every preset shows how an approach
   works in general: never a trace of student code. */

"use strict";

const DEMO_STEP_CAP = 200;
const DEMO_UINT32 = 4294967296n;
const DEMO_PUZZLES = [
	{id: "gap", label: "1000042 (an empty group)", number: "1000042"},
	{id: "plain", label: "342", number: "342"},
	{id: "teens", label: "13015 (teens)", number: "13015"},
	{id: "zero", label: "0", number: "0"},
	{id: "huge", label: "4294967338 (past unsigned int)", number: "4294967338"}
];
const DEMO_WORDS = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four",
	5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
	11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
	16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen",
	20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty",
	70: "seventy", 80: "eighty", 90: "ninety", 100: "hundred",
	1000: "thousand", 1000000: "million", 1000000000: "billion"};
const DEMO_FILE = "20: twenty\n0: zero\n\n100: hundred\n13: thirteen\n";

/* ---- small pure helpers ------------------------------------------------- */

function demo_groups(number)
{
	const full = number.padStart(Math.ceil(number.length / 3) * 3, "0");
	const out = [];

	for (let i = 0; i < full.length; i += 3)
		out.push(full.slice(i, i + 3));
	return out;
}

/* the keys of one group of three, with the digit positions each key uses */
function demo_group_key_parts(group)
{
	const parts = [];

	if (group[0] !== "0")
	{
		parts.push({key: group[0], span: [0, 0]});
		parts.push({key: "100", span: [0, 0]});
	}
	if (group[1] === "1")
	{
		parts.push({key: group.slice(1), span: [1, 2]});
		return parts;
	}
	if (group[1] !== "0")
		parts.push({key: group[1] + "0", span: [1, 1]});
	if (group[2] !== "0")
		parts.push({key: group[2], span: [2, 2]});
	return parts;
}

/* the keys of one group of three, in the order they are said */
function demo_group_keys(group)
{
	return demo_group_key_parts(group).map(function (p)
	{
		return p.key;
	});
}

/* every key a number needs, with its group: [{key, group}] */
function demo_keys(number)
{
	const groups = demo_groups(number);
	const out = [];

	if (/^0+$/.test(number))
		return [{key: "0", group: 0}];
	groups.forEach(function (group, i)
	{
		const after = groups.length - 1 - i;

		for (const key of demo_group_keys(group))
			out.push({key: key, group: i});
		if (after && group !== "000")
			out.push({key: "1" + "000".repeat(after), group: i});
	});
	return out;
}

function demo_said(number)
{
	return demo_keys(number).map(function (k)
	{
		return DEMO_WORDS[k.key];
	}).join(" ");
}

function demo_make_rec(kind)
{
	return {kind: kind, steps: [], total: 0, capped: false, solved: false,
		stats: {}};
}

function demo_push(rec, step)
{
	rec.total++;
	if (rec.steps.length < DEMO_STEP_CAP)
		rec.steps.push(step);
}

/* the last step; the steps left out are counted, never hidden */
function demo_finish(rec, step, solved)
{
	const hidden = rec.total - rec.steps.length;

	rec.total++;
	rec.solved = solved;
	rec.capped = hidden > 0;
	step.op = solved ? "done" : "error";
	if (hidden > 0)
		step.text = `… ${hidden} steps not shown. ` + step.text;
	rec.steps.push(step);
	return rec;
}

/* ---- check --------------------------------------------------------------- */

function demo_check_digits(sample)
{
	const rec = demo_make_rec("check");
	const s = sample.number;

	for (let i = 0; i < s.length; i++)
	{
		demo_push(rec, {op: "check", mode: "digits", chars: s, at: i,
			text: `'${s[i]}' is between '0' and '9': go on`});
	}
	return demo_finish(rec, {mode: "digits", chars: s, at: s.length,
		text: "every character is a digit: a number, however long"}, true);
}

function demo_check_atoi(sample)
{
	const rec = demo_make_rec("check");
	const s = sample.number;
	let n = 0n;
	let wrapped = false;

	for (let i = 0; i < s.length; i++)
	{
		const prev = n;
		const exact = n * 10n + BigInt(s[i]);
		const over = exact >= DEMO_UINT32;

		n = exact % DEMO_UINT32;
		wrapped = wrapped || over;
		const pct = over ? 115 : Math.min(100, Number((n * 100n) / DEMO_UINT32));
		demo_push(rec, {op: over ? "reject" : "store", mode: "atoi",
			chars: s, at: i, value: String(n), exact: String(exact),
			prev_val: String(prev), digit_ch: s[i], wrapped: wrapped,
			overflow_here: over, pct: pct,
			text: over
				? `n * 10 + ${s[i]} = ${exact}: past unsigned int, n wraps to ${n}`
				: `n = ${prev} * 10 + ${s[i]} = ${n}`});
	}
	const end_pct = wrapped ? 115 : Math.min(100, Number((n * 100n) / DEMO_UINT32));
	return demo_finish(rec, {mode: "atoi", chars: s, at: s.length,
		value: String(n), exact: s, wrapped: wrapped, overflow_here: false,
		pct: end_pct, text: wrapped ? `n is ${n}, the number was ${s}`
			: `n is ${n}`}, !wrapped);
}

/* ---- load ---------------------------------------------------------------- */

function demo_load_byte()
{
	const rec = demo_make_rec("load");

	for (let i = 0; i < DEMO_FILE.length; i++)
	{
		demo_push(rec, {op: "store", mode: "byte", file: DEMO_FILE,
			pos: i, len: 1, piece: DEMO_FILE[i],
			got: DEMO_FILE.slice(0, i + 1), reads: i + 1,
			text: `read(fd, &c, 1) gives 1 byte (${i + 1}/${DEMO_FILE.length})`});
	}
	rec.stats.reads = DEMO_FILE.length + 1;
	return demo_finish(rec, {mode: "byte", file: DEMO_FILE,
		pos: DEMO_FILE.length, len: 0, piece: "", got: DEMO_FILE,
		reads: rec.stats.reads,
		text: "read gives 0: the end of the file"}, true);
}

function demo_load_grow()
{
	const rec = demo_make_rec("load");
	const size = 16;
	let reads = 0;

	for (let i = 0; i < DEMO_FILE.length; i += size)
	{
		const piece = DEMO_FILE.slice(i, i + size);
		const next_len = Math.min(DEMO_FILE.length, i + size);

		reads++;
		demo_push(rec, {op: "buffer", mode: "grow", file: DEMO_FILE,
			pos: i, len: piece.length, piece: piece,
			got: DEMO_FILE.slice(0, i), reads: reads,
			alloc: i, freed: 0, chunk_cap: size,
			text: `read(fd, buf, ${size}) gives ${piece.length} bytes`});
		demo_push(rec, {op: "store", mode: "grow", file: DEMO_FILE,
			pos: next_len, len: 0, piece: piece,
			got: DEMO_FILE.slice(0, next_len), reads: reads,
			alloc: next_len, freed: i, chunk_cap: size,
			text: i ? `malloc(${next_len + 1}), copy ${i} + ${piece.length} bytes, free old ${i + 1}B`
				: `malloc(${next_len + 1}), copy ${piece.length} bytes`});
	}
	rec.stats.reads = reads + 1;
	return demo_finish(rec, {mode: "grow", file: DEMO_FILE,
		pos: DEMO_FILE.length, len: 0, piece: "", got: DEMO_FILE,
		reads: reads + 1, alloc: DEMO_FILE.length, freed: 0, chunk_cap: size,
		text: "read gives 0: the end of the file"}, true);
}

function demo_load_big()
{
	const rec = demo_make_rec("load");

	demo_push(rec, {op: "check", mode: "big", file: DEMO_FILE,
		pos: 0, len: 0, piece: "", got: "", reads: 0, cap: 4096,
		text: "a buffer of 4096 bytes, whatever the file's size"});
	demo_push(rec, {op: "store", mode: "big", file: DEMO_FILE,
		pos: 0, len: DEMO_FILE.length, piece: DEMO_FILE, got: DEMO_FILE,
		reads: 1, cap: 4096,
		text: `read(fd, buf, 4096) gives ${DEMO_FILE.length} bytes`});
	rec.stats.reads = 1;
	return demo_finish(rec, {mode: "big", file: DEMO_FILE,
		pos: DEMO_FILE.length, len: 0, piece: "", got: DEMO_FILE,
		reads: 1, cap: 4096,
		text: "done in one read; a file over 4096 bytes would be cut"}, true);
}

function demo_load_count()
{
	const rec = demo_make_rec("load");

	demo_push(rec, {op: "check", mode: "count", file: DEMO_FILE,
		pos: 0, len: DEMO_FILE.length, piece: DEMO_FILE, got: "",
		reads: 1, pass: 1, counted: DEMO_FILE.length,
		text: `first pass: ${DEMO_FILE.length} bytes counted, nothing kept`});
	demo_push(rec, {op: "buffer", mode: "count", file: DEMO_FILE,
		pos: 0, len: 0, piece: "", got: "",
		reads: 1, pass: 1, counted: DEMO_FILE.length, alloc: DEMO_FILE.length + 1,
		text: `malloc(${DEMO_FILE.length} + 1), the file is opened again`});
	demo_push(rec, {op: "store", mode: "count", file: DEMO_FILE,
		pos: 0, len: DEMO_FILE.length, piece: DEMO_FILE, got: DEMO_FILE,
		reads: 2, pass: 2, counted: DEMO_FILE.length, alloc: DEMO_FILE.length + 1,
		text: "second pass: read into memory of exactly that size"});
	rec.stats.reads = 2;
	return demo_finish(rec, {mode: "count", file: DEMO_FILE,
		pos: DEMO_FILE.length, len: 0, piece: "", got: DEMO_FILE,
		reads: 2, pass: 2, counted: DEMO_FILE.length, alloc: DEMO_FILE.length + 1,
		text: "the text is kept, no byte too many"}, true);
}

function demo_load_code()
{
	const rec = demo_make_rec("load");

	demo_push(rec, {op: "reject", mode: "code", file: DEMO_FILE,
		pos: 0, len: 0, piece: "", got: "words[2] = \"twenty\";",
		reads: 0, bypassed: true, text: "the words are hardcoded in C"});
	rec.stats.reads = 0;
	return demo_finish(rec, {mode: "code", file: DEMO_FILE,
		pos: 0, len: 0, piece: "", got: "words[2] = \"twenty\";",
		reads: 0, bypassed: true,
		text: "numbers.dict is never read: editing it changes nothing"}, false);
}

/* ---- store --------------------------------------------------------------- */

function demo_file_rows()
{
	return DEMO_FILE.split("\n").filter(Boolean).map(function (line)
	{
		return {key: line.split(": ")[0], word: line.split(": ")[1]};
	});
}

/* look for 100 by walking the rows, whatever holds them */
function demo_store_walk(layout, words)
{
	const rec = demo_make_rec("store");
	const rows = demo_file_rows();
	const kept = [];

	for (const row of rows)
	{
		if (layout === "list")
			kept.unshift(row);
		else
			kept.push(row);
		demo_push(rec, {op: "store", phase: "build", layout: layout,
			rows: kept.slice(), at: kept.indexOf(row), target: "100",
			found: -1, text: `${words.put} ${row.key}`});
	}
	let found_idx = -1;
	for (let i = 0; i < kept.length; i++)
	{
		const same = kept[i].key === "100";

		if (same)
			found_idx = i;
		demo_push(rec, {op: same ? "place" : "check", phase: "lookup",
			layout: layout, rows: kept, at: i, target: "100",
			found: same ? i : -1,
			text: `look for 100: ${words.look} ${kept[i].key}`
				+ (same ? ": found" : ": no, next")});
		if (same)
		{
			rec.stats.looks = i + 1;
			break;
		}
	}
	return demo_finish(rec, {phase: "done", layout: layout, rows: kept,
		at: found_idx, target: "100", found: found_idx,
		text: `found after ${rec.stats.looks} of ${kept.length}: hundred`}, true);
}

function demo_store_list()
{
	return demo_store_walk("list", {put: "a new node in front:",
		look: "this node's key is"});
}

function demo_store_array()
{
	return demo_store_walk("array", {put: "the next place of the array:",
		look: "this entry's key is"});
}

function demo_store_parallel()
{
	return demo_store_walk("parallel", {put: "keys[i] and words[i]:",
		look: "keys[i] is"});
}

function demo_store_lines()
{
	return demo_store_walk("lines", {put: "a line of the file:",
		look: "this line starts with"});
}

function demo_store_raw()
{
	return demo_store_walk("raw", {put: "the text goes on with",
		look: "the line here starts with"});
}

function demo_store_slots()
{
	const rec = demo_make_rec("store");
	const slot_meta = {
		20: {label: "tens[2]", kind: "tens", idx: 2},
		0: {label: "ones[0]", kind: "ones", idx: 0},
		100: {label: "scale[2]", kind: "scale", idx: 2},
		13: {label: "teens[3]", kind: "teens", idx: 3}
	};
	const kept = [];

	for (const row of demo_file_rows())
	{
		const m = slot_meta[row.key];

		kept.push({key: m.label, raw_key: row.key, word: row.word,
			kind: m.kind, idx: m.idx});
		demo_push(rec, {op: "store", phase: "build", layout: "slots",
			rows: kept.slice(), at: kept.length - 1, target: "100", found: -1,
			jump: `${row.key} → ${m.label}`,
			text: `${row.key} has the shape of ${m.label}`});
	}
	demo_push(rec, {op: "place", phase: "lookup", layout: "slots",
		rows: kept, at: 2, target: "100", found: 2,
		jump: "100 (1 + two 0s) → scale[2]",
		text: "100 is a 1 and two zeros: scale[2], nothing is searched"});
	rec.stats.looks = 1;
	return demo_finish(rec, {phase: "done", layout: "slots", rows: kept,
		at: 2, target: "100", found: 2, jump: "scale[2] = \"hundred\"",
		text: "found in one step: hundred"}, true);
}

/* ---- convert -------------------------------------------------------------- */

function demo_step(groups, at, said, text, more)
{
	return Object.assign({op: "place", groups: groups, at: at, digit: -1,
		said: said.slice(), text: text}, more || {});
}

/* say every group's words, then its scale: what pad, groups, divide, rec share */
function demo_say_groups(rec, number, groups, extra_fn)
{
	const said = [];
	const mk = extra_fn || function ()
	{
		return {};
	};

	if (/^0+$/.test(number))
	{
		said.push("zero");
		demo_push(rec, demo_step(groups, 0, said, "only zeros: the word of 0",
			Object.assign({digit_span: [0, groups[0].length - 1],
				lookup: {key: "0", word: "zero", is_scale: false}}, mk(0))));
		return said;
	}
	groups.forEach(function (group, i)
	{
		const after = groups.length - 1 - i;
		const full = group.padStart(3, "0");
		const shift = 3 - group.length;

		if (full === "000")
		{
			demo_push(rec, demo_step(groups, i, said,
				"000: nothing to say, no scale word either",
				Object.assign({op: "skip", digit_span: [0, group.length - 1]},
					mk(i))));
			return;
		}
		for (const part of demo_group_key_parts(full))
		{
			const s0 = Math.max(0, part.span[0] - shift);
			const s1 = Math.max(s0, part.span[1] - shift);

			said.push(DEMO_WORDS[part.key]);
			demo_push(rec, demo_step(groups, i, said,
				`${part.key}: ${DEMO_WORDS[part.key]}`,
				Object.assign({digit_span: [s0, s1],
					lookup: {key: part.key, word: DEMO_WORDS[part.key],
						is_scale: false}}, mk(i))));
		}
		if (after)
		{
			const key = "1" + "000".repeat(after);

			said.push(DEMO_WORDS[key]);
			demo_push(rec, demo_step(groups, i, said,
				`${after} group(s) after it: ${DEMO_WORDS[key]}`,
				Object.assign({digit_span: [0, group.length - 1],
					lookup: {key: key, word: DEMO_WORDS[key], is_scale: true}},
				mk(i))));
		}
	});
	return said;
}

function demo_end(rec, groups, said, number, more)
{
	const right = said.join(" ") === demo_said(number);

	return demo_finish(rec, demo_step(groups, -1, said,
		right ? "done" : `this is not ${number}`, more), right);
}

function demo_convert_pad(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const groups = demo_groups(number);
	const zeros = groups.length * 3 - number.length;

	demo_push(rec, demo_step([number], -1, [],
		`${number.length} digits: ${zeros} zero(s) to put in front`,
		{op: "check", mode: "pad", need_pad: zeros}));
	demo_push(rec, demo_step(groups, -1, [],
		"now every group has exactly three digits",
		{op: "prefill", mode: "pad", pad: zeros, pad_drop: zeros}));
	const said = demo_say_groups(rec, number, groups, function ()
	{
		return {mode: "pad", pad: zeros};
	});
	return demo_end(rec, groups, said, number, {mode: "pad", pad: zeros});
}

function demo_convert_groups(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const first = (number.length - 1) % 3 + 1;
	const groups = [number.slice(0, first)];

	for (let i = first; i < number.length; i += 3)
		groups.push(number.slice(i, i + 3));
	const cut_info = {len: number.length, first: first};
	demo_push(rec, demo_step([number], -1, [],
		`${number.length} digits: first group size = (${number.length} - 1) % 3 + 1 = ${first}`,
		{op: "check", mode: "groups", cut_info: cut_info}));
	demo_push(rec, demo_step(groups, -1, [],
		`sliced without padding: [${groups.join(" | ")}]`,
		{op: "prefill", mode: "groups", cut_info: cut_info}));
	const said = demo_say_groups(rec, number, groups, function ()
	{
		return {mode: "groups", cut_info: cut_info};
	});
	return demo_end(rec, groups, said, number, {mode: "groups", cut_info: cut_info});
}

function demo_convert_recursive(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const groups = demo_groups(number);

	function make_frames(depth, active_i, spoken_up_to)
	{
		const frames = [];

		for (let k = 0; k <= depth; k++)
		{
			frames.push({
				group: groups[k],
				rest: groups.slice(k + 1).join(""),
				active: k === active_i,
				done: k < spoken_up_to
			});
		}
		return frames;
	}

	groups.forEach(function (group, i)
	{
		demo_push(rec, demo_step(groups, i, [],
			`call ${i + 1}: handles ${group}, then calls itself on `
			+ (groups.slice(i + 1).join("") || "nothing: base case"),
			{op: "check", mode: "recursive",
				frames: make_frames(i, i, 0)}));
	});
	const said = demo_say_groups(rec, number, groups, function (i)
	{
		return {mode: "recursive",
			frames: make_frames(groups.length - 1, i, i)};
	});
	return demo_end(rec, groups, said, number, {mode: "recursive",
		frames: make_frames(groups.length - 1, -1, groups.length)});
}

function demo_convert_position(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const groups = demo_groups(number);
	const full = groups.join("");
	const start = full.length - number.length;
	const said = [];

	if (/^0+$/.test(number))
	{
		const zsaid = demo_say_groups(rec, number, groups, function ()
		{
			return {mode: "position", raw: number, raw_at: 0,
				pos_info: {left: 0, mod3: 0, place: "ones", after: 0, ch: "0"}};
		});
		return demo_end(rec, groups, zsaid, number, {mode: "position",
			raw: number, raw_at: -1});
	}
	for (let i = start; i < full.length; i++)
	{
		const left = full.length - 1 - i;
		const place = ["ones", "tens", "hundreds"][left % 3];
		const keys = demo_place_words(groups[Math.floor(i / 3)], left);

		keys.forEach(function (key)
		{
			said.push(DEMO_WORDS[key]);
		});
		const last_k = keys.length ? keys[keys.length - 1] : null;
		demo_push(rec, demo_step(groups, Math.floor(i / 3), said,
			`'${full[i]}': ${left} digit(s) after it, ${left} % 3 = ${left % 3} (${place})`
			+ (keys.length ? ` → ${keys.map(function (k)
			{
				return DEMO_WORDS[k];
			}).join(" ")}` : " → quiet"),
			{op: keys.length ? "place" : "skip", mode: "position",
				digit: i % 3, raw: number, raw_at: i - start,
				pos_info: {left: left, mod3: left % 3, place: place,
					after: Math.floor(left / 3), ch: full[i]},
				lookup: last_k ? {key: keys.join(" + "),
					word: keys.map(function (k)
					{
						return DEMO_WORDS[k];
					}).join(" "), is_scale: false} : null}));
	}
	return demo_end(rec, groups, said, number, {mode: "position",
		raw: number, raw_at: -1});
}

/* the keys said when the digit with `left` digits after it is reached */
function demo_place_words(group, left)
{
	const after = Math.floor(left / 3);
	const keys = [];

	if (left % 3 === 2 && group[0] !== "0")
		keys.push(group[0], "100");
	if (left % 3 === 1 && group[1] > "1")
		keys.push(group[1] + "0");
	if (left % 3 === 1 && group[1] === "1")
		keys.push(group.slice(1));
	if (left % 3 === 0 && group[1] !== "1" && group[2] !== "0")
		keys.push(group[2]);
	if (left % 3 === 0 && after && group !== "000")
		keys.push("1" + "000".repeat(after));
	return keys;
}

function demo_convert_divide(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const n = BigInt(number) % DEMO_UINT32;
	const groups = demo_groups(String(n));
	const same = String(n) === number;
	const extracted = [];

	demo_push(rec, demo_step([number], -1, [], same ? `fits in unsigned int: n = ${n}`
		: `past unsigned int: ${number} wraps to ${n}`,
	{op: same ? "check" : "reject", mode: "divide",
		div_info: {n: String(n), exact: number, wrapped: !same, expr: "",
			extracted: []}}));
	groups.forEach(function (group, i)
	{
		const size = "1" + "000".repeat(groups.length - 1 - i);
		const expr = `${n} / ${size} % 1000 = ${Number(group)}`;

		extracted.push({divisor: size, val: Number(group)});
		demo_push(rec, demo_step(groups, i, [], expr,
			{op: "check", mode: "divide",
				div_info: {n: String(n), exact: number, wrapped: !same,
					expr: expr, extracted: extracted.slice()}}));
	});
	const said = demo_say_groups(rec, String(n), groups, function ()
	{
		return {mode: "divide",
			div_info: {n: String(n), exact: number, wrapped: !same,
				expr: "", extracted: extracted.slice()}};
	});
	return demo_end(rec, groups, said, number, {mode: "divide",
		div_info: {n: String(n), exact: number, wrapped: !same,
			expr: "", extracted: extracted.slice()}});
}

function demo_convert_greedy(sample)
{
	const rec = demo_make_rec("convert");
	const number = sample.number;
	const start = BigInt(number) % DEMO_UINT32;
	const wrapped = String(start) !== number;
	const said = [];
	const keys = Object.keys(DEMO_WORDS).map(BigInt).sort(function (a, b)
	{
		return a < b ? 1 : -1;
	});

	if (wrapped)
	{
		demo_push(rec, demo_step([number], -1, [],
			`past unsigned int: ${number} wraps to ${start}`,
			{op: "reject", mode: "greedy",
				greedy: {n: String(start), exact: number, wrapped: true,
					key: null, word: "", quot: null, rem: null, stack: []}}));
	}
	demo_greedy(rec, start, keys, said, [], number, wrapped);
	return demo_end(rec, [number], said, number, {mode: "greedy",
		greedy: {n: String(start), exact: number, wrapped: wrapped,
			key: null, word: "", quot: null, rem: null, stack: []}});
}

function demo_greedy(rec, n, keys, said, stack, exact, wrapped)
{
	const key = keys.find(function (k)
	{
		return k <= n;
	});
	const next_stack = stack.concat([String(n)]);
	const quot = key >= 100n ? String(n / key) : null;
	const rem = key !== 0n && n % key !== 0n ? String(n % key) : null;

	demo_push(rec, demo_step([String(n)], 0, said,
		`biggest key ≤ ${n} is ${key} (${DEMO_WORDS[key]})`,
		{op: "check", mode: "greedy",
			greedy: {n: String(n), exact: exact, wrapped: wrapped,
				key: String(key), word: DEMO_WORDS[key], quot: quot, rem: rem,
				stack: next_stack}}));
	if (key >= 100n)
		demo_greedy(rec, n / key, keys, said, next_stack, exact, wrapped);
	said.push(DEMO_WORDS[key]);
	demo_push(rec, demo_step([String(n)], 0, said, `say ${DEMO_WORDS[key]}`,
		{op: "place", mode: "greedy",
			lookup: {key: String(key), word: DEMO_WORDS[key],
				is_scale: key >= 1000n},
			greedy: {n: String(n), exact: exact, wrapped: wrapped,
				key: String(key), word: DEMO_WORDS[key], quot: quot, rem: rem,
				stack: next_stack}}));
	if (key !== 0n && n % key !== 0n)
		demo_greedy(rec, n % key, keys, said, next_stack, exact, wrapped);
}

/* ---- print ---------------------------------------------------------------- */

function demo_print_steps(sample, mode)
{
	const rec = demo_make_rec("print");
	const words = demo_said(sample.number).split(" ");
	let kept = [];
	let out = "";
	let writes = 0;

	words.forEach(function (word, i)
	{
		const spaced = (i ? " " : "") + word;

		if (mode === "direct")
		{
			out += spaced;
			writes += i ? 2 : 1;
		}
		else
			kept = kept.concat(mode === "words" ? [word] : [spaced]);
		demo_push(rec, {op: mode === "direct" ? "emit" : "buffer",
			kept: kept.slice(), mode: mode, out: out, writes: writes,
			delta: spaced, word: word,
			text: mode === "direct" ? `write "${spaced}" directly to stdout`
				: `keep "${word}" in memory`});
	});
	const flush_bytes = words.join(" ").length + 1;
	if (mode === "words")
		writes += words.length * 2;
	else
		writes += mode === "build" ? 2 : 1;
	rec.stats.writes = writes;
	return demo_finish(rec, {kept: [], mode: mode,
		out: words.join(" ") + "\n", writes: writes,
		delta: mode === "direct" ? "\n" : words.join(" ") + "\n",
		flushed_bytes: flush_bytes,
		text: `${writes} write() call${writes === 1 ? "" : "s"} total`}, true);
}

function demo_print_direct(sample)
{
	return demo_print_steps(sample, "direct");
}

function demo_print_build(sample)
{
	return demo_print_steps(sample, "build");
}

function demo_print_words(sample)
{
	return demo_print_steps(sample, "words");
}

/* ---- registry: one generator per catalog demo id -------------------------- */

const DEMO_GENERATORS = {
	check_digits: demo_check_digits,
	check_atoi: demo_check_atoi,
	load_byte: demo_load_byte,
	load_grow: demo_load_grow,
	load_big: demo_load_big,
	load_count: demo_load_count,
	load_code: demo_load_code,
	store_list: demo_store_list,
	store_array: demo_store_array,
	store_slots: demo_store_slots,
	store_parallel: demo_store_parallel,
	store_lines: demo_store_lines,
	store_raw: demo_store_raw,
	convert_pad: demo_convert_pad,
	convert_groups: demo_convert_groups,
	convert_position: demo_convert_position,
	convert_divide: demo_convert_divide,
	convert_greedy: demo_convert_greedy,
	convert_recursive: demo_convert_recursive,
	print_direct: demo_print_direct,
	print_build: demo_print_build,
	print_words: demo_print_words
};

function demo_run(demo_id, sample_id)
{
	const make = DEMO_GENERATORS[String(demo_id || "").replace(".", "_")];
	const sample = DEMO_PUZZLES.find(function (p)
	{
		return p.id === sample_id;
	}) || DEMO_PUZZLES[0];

	if (!make)
		return null;
	return make(sample);
}

if (typeof module === "object" && module.exports)
{
	module.exports = {DEMO_PUZZLES: DEMO_PUZZLES,
		DEMO_GENERATORS: DEMO_GENERATORS, demo_run: demo_run,
		demo_said: demo_said};
}
