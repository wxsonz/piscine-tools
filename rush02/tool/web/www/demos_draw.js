/* demos_draw.js: rush02's animated drawings of the preset demos, one renderer
   per part, for the shared player (teamweb/www/demo_play.js). */

"use strict";

const DEMO_SCALES = ["", "thousand", "million", "billion", "trillion"];
const DEMO_LADDER = ["1000000000", "1000000", "1000", "100", "90", "80", "70",
	"60", "50", "40", "30", "20", "19", "15", "13", "10", "9", "5", "2", "1", "0"];
const DEMO_LAYOUT = {
	list: "linked list: each node points to the next",
	array: "contiguous array of {key, word} structs",
	parallel: "two arrays side by side, joined by index i",
	lines: "array of pointers to each line of the file",
	raw: "whole file text kept raw, scanned each lookup",
	slots: "direct bucket per kind of word (O(1) lookup)"
};

/* ---- shared small helpers ----------------------------------------------- */

function demo_vis(text)
{
	return text.replace(/\n/g, "↵\n");
}

function demo_scale_name(groups, i)
{
	const after = groups.length - 1 - i;

	if (after <= 0)
		return "ones";
	return DEMO_SCALES[after] || `10^${after * 3}`;
}

function demo_is_forward(state)
{
	return state.prev_idx === state.idx - 1;
}

/* ---- 1. check: animated character tape + digit gate / uint32 gauge ------ */

function demo_draw_check(state, rec, stage, step)
{
	const chars = step.chars || "";
	const at = step.at;
	const is_done = step.op === "done";
	const is_bad = step.op === "reject" || step.op === "error";
	let tape = "";

	/* 1. character tape with bobbing read-head pointer */
	for (let i = 0; i < chars.length; i++)
	{
		const ch = chars[i];
		const code = ch.charCodeAt(0);
		let cls = "ptok";
		let head = "";

		if (i === at)
		{
			cls += is_bad ? " cur bad anim-shake" : " cur anim-pop";
			head = "<i class=\"phead\">▼</i>";
		}
		else if (i < at)
			cls += is_done ? " r2-tok-ok r2-wave" : " past";
		tape += `<span class="${cls}" style="--d:${i}">${head}`
			+ `<small>${i}</small><b>${page_esc(ch)}</b>`
			+ `<em class="pstride">${code}</em></span>`;
	}
	/* 2. mode-specific live panel */
	let panel = "";
	if (step.mode === "atoi")
	{
		const pct = Math.min(100, Math.max(0, step.pct || 0));
		const over = Boolean(step.wrapped);
		const shake = step.overflow_here ? " anim-shake" : "";
		const pop = step.op === "store" && demo_is_forward(state) ? " anim-pop" : "";
		let formula = "";

		if (step.overflow_here)
		{
			formula = `<code>${page_esc(step.prev_val)} × 10 + ${page_esc(step.digit_ch)} `
				+ `= ${page_esc(step.exact)}</code> <span class="r2-badge bad">OVERFLOW mod 2³²</span>`;
		}
		else if (step.digit_ch !== undefined && step.op === "store")
		{
			formula = `<code>${page_esc(step.prev_val)} × 10 + ${page_esc(step.digit_ch)} `
				+ `= ${page_esc(step.value)}</code>`;
		}
		else
		{
			formula = over
				? `<span class="r2-badge bad">WRAPPED: ${page_esc(step.exact)} → ${page_esc(step.value)}</span>`
				: "<span class=\"r2-badge ok\">FITS IN 32 BITS</span>";
		}
		panel = `<div class="r2-reg${over ? " over" : ""}${shake}">`
			+ `<div class="r2-reg-top"><span class="r2-reg-lbl">unsigned int n</span>`
			+ `<span class="r2-reg-val${pop}">${page_esc(step.value)}</span></div>`
			+ `<div class="r2-reg-eq">${formula}</div>`
			+ "<div class=\"r2-gauge-wrap\"><div class=\"r2-gauge\">"
			+ `<i class="r2-gauge-fill${over ? " over" : ""}" style="width:${pct}%"></i></div>`
			+ "<div class=\"r2-gauge-marks\"><span>0</span>"
			+ "<span>UINT_MAX = 4,294,967,295</span></div></div></div>";
	}
	else
	{
		const cur = at >= 0 && at < chars.length ? chars[at] : null;
		const badge = cur !== null
			? `<span class="r2-badge ok anim-pop">'0' (48) ≤ '${page_esc(cur)}' (${cur.charCodeAt(0)}) ≤ '9' (57) ✓</span>`
			: `<span class="r2-badge ok anim-pop">ALL ${chars.length} CHARS VALID · STAYS TEXT (∞ DIGITS)</span>`;
		panel = `<div class="r2-gate-card"><span class="r2-gate-lbl">ASCII DIGIT GATE</span>`
			+ `${badge}</div>`;
	}
	stage.innerHTML = `<div class="demo-tape r2-tape">${tape}</div>${panel}`;
}

/* ---- 2. load: 3-column animated FILE ── read() ──▶ MEMORY pipeline ------ */

function demo_load_file_html(step)
{
	const text = step.file || "";
	const pos = Math.max(0, Math.min(text.length, step.pos || 0));
	const len = Math.max(0, Math.min(text.length - pos, step.len || 0));
	const past = text.slice(0, pos);
	const cur = text.slice(pos, pos + len);
	const rest = text.slice(pos + len);
	let out = "";

	if (past)
		out += `<span class="r2-f-past">${page_esc(demo_vis(past))}</span>`;
	if (cur)
		out += `<mark class="r2-f-cur anim-pop">${page_esc(demo_vis(cur))}</mark>`;
	if (rest)
		out += `<span class="r2-f-rest">${page_esc(demo_vis(rest))}</span>`;
	return out || "(empty)";
}

function demo_draw_load(state, rec, stage, step)
{
	const prev = demo_is_forward(state) ? state.prev_step : null;
	const prev_got = prev && prev.got ? prev.got : "";
	const got = step.got || "";
	const mode = step.mode || "byte";
	const active_read = step.len > 0 || (mode === "grow" && step.op === "buffer");
	const growing = mode === "grow" && step.op === "store";
	let call_lbl = "read()";
	let extra = "";

	/* 1. pipe call label and mode banner */
	if (mode === "byte")
		call_lbl = active_read ? "read(fd, &c, 1)" : "read() → 0";
	else if (mode === "grow")
		call_lbl = active_read ? `read(fd, buf, ${step.chunk_cap})` : (growing ? "malloc + copy" : "read() → 0");
	else if (mode === "big")
		call_lbl = active_read ? "read(fd, buf, 4096)" : "buf[4096]";
	else if (mode === "count")
		call_lbl = step.pass === 1 ? (active_read ? "pass 1: count" : "malloc(n+1)") : (active_read ? "pass 2: fill" : "close(fd)");
	else if (mode === "code")
		call_lbl = "NO read()";

	if (mode === "count")
	{
		const p1 = step.pass === 1 && step.op === "check";
		const pm = step.pass === 1 && step.op === "buffer";
		const p2 = step.pass === 2;
		extra = "<div class=\"r2-passes\">"
			+ `<span class="r2-pass${p1 ? " on anim-pop" : " past"}">1. count (${step.counted} B)</span>`
			+ "<span class=\"r2-parr\">→</span>"
			+ `<span class="r2-pass${pm ? " on anim-pop" : (p2 ? " past" : "")}">malloc(${step.counted + 1})</span>`
			+ "<span class=\"r2-parr\">→</span>"
			+ `<span class="r2-pass${p2 ? " on anim-pop" : ""}">2. read exact</span></div>`;
	}
	else if (mode === "big")
	{
		const used = got.length;
		const pct = Math.max(used ? 3 : 0, Math.round(100 * used / (step.cap || 4096)));
		extra = "<div class=\"r2-cap-bar\"><span class=\"r2-cap-lbl\">"
			+ `buf[4096]: <b>${used}</b> / 4096 B used</span>`
			+ "<div class=\"r2-gauge\"><i class=\"r2-gauge-fill\" "
			+ `style="width:${pct}%"></i></div>`
			+ "<span class=\"r2-cap-warn\">hard wall at 4096 B</span></div>";
	}
	else if (mode === "grow")
	{
		const free_note = step.freed
			? `<span class="r2-badge warn anim-pop">free(old ${step.freed + 1}B)</span>` : "";
		const staging = step.op === "buffer" && step.piece
			? `<span class="r2-badge gold anim-pop">buf[16]: +${step.piece.length}B</span>` : "";
		extra = `<div class="r2-grow-meta"><span class="r2-badge">heap: ${step.alloc || 0}B</span>`
			+ `${staging}${free_note}</div>`;
	}

	/* 2. destination memory content with fresh appended highlight */
	let mem_html = "(empty)";
	if (got)
	{
		if (prev_got && got.startsWith(prev_got) && got.length > prev_got.length)
		{
			mem_html = page_esc(demo_vis(prev_got))
				+ `<mark class="dp-fresh">${page_esc(demo_vis(got.slice(prev_got.length)))}</mark>`;
		}
		else if (!prev_got && step.op === "store")
			mem_html = `<mark class="dp-fresh">${page_esc(demo_vis(got))}</mark>`;
		else
			mem_html = page_esc(demo_vis(got));
	}
	const file_cls = mode === "code" ? " r2-bypassed" : (active_read ? " dp-buf-on" : "");
	const mem_cls = mode === "code" ? " r2-code-mem"
		: (step.op === "store" || step.op === "done" ? " dp-out-on" : "");
	const mem_lbl = mode === "code" ? "BINARY (.rodata)" : `MEMORY (${got.length} B)`;

	stage.innerHTML = extra + "<div class=\"demo-print r2-io\">"
		+ `<div class="dp-box r2-io-box${file_cls}">`
		+ "<p class=\"lab\">FILE: numbers.dict</p>"
		+ (mode === "code" ? "<span class=\"r2-stamp-off\">NEVER OPENED</span>" : "")
		+ `<pre>${demo_load_file_html(step)}</pre></div>`
		+ `<div class="dp-pipe${active_read ? " active" : ""}${mode === "code" ? " off" : ""}">`
		+ `<span class="dp-call">${page_esc(call_lbl)}</span>`
		+ "<span class=\"dp-track\"><i class=\"dp-pkt\"></i></span>"
		+ `<span class="dp-cnt${active_read ? " anim-pop" : ""}">#${step.reads}</span></div>`
		+ `<div class="dp-box r2-io-box${mem_cls}">`
		+ `<p class="lab">${mem_lbl}</p>`
		+ `<pre>${mem_html}</pre></div></div>`;
}

/* ---- 3. store: phase pill + layout-specific memory diagrams ------------- */

function demo_store_state_cls(step, i)
{
	if (i === step.found && step.found >= 0)
		return " found anim-pop";
	if (i === step.at)
		return step.phase === "build" ? " fresh anim-slide" : " probe anim-pop";
	if (step.phase === "lookup" && i < step.at)
		return " past";
	return "";
}

function demo_draw_store(state, rec, stage, step)
{
	const rows = step.rows || [];
	const layout = step.layout || "array";
	const phase = step.phase || "build";
	let p_badge = "<span class=\"r2-badge gold\">PHASE 1 · BUILD</span>";

	if (phase === "lookup")
		p_badge = `<span class="r2-badge on">PHASE 2 · LOOKUP "${page_esc(step.target || "100")}"</span>`;
	else if (phase === "done")
		p_badge = "<span class=\"r2-badge ok anim-pop\">FOUND \"100\" → \"hundred\"</span>";

	let body = `<div class="r2-store-head">${p_badge}`
		+ `<span class="r2-store-desc">${page_esc(DEMO_LAYOUT[layout] || "")}</span></div>`;

	/* 1. linked list: head -> [key|word|next] -> ... -> NULL */
	if (layout === "list")
	{
		body += "<div class=\"r2-ll\"><span class=\"r2-ll-head\">head</span>";
		for (let i = 0; i < rows.length; i++)
		{
			const r = rows[i];
			const cls = demo_store_state_cls(step, i);
			const ptr = i === step.at && phase === "lookup" ? "<i class=\"r2-cur\">▼</i>" : "";
			const edge_on = phase === "lookup" && i <= step.at ? " on" : "";

			body += `<span class="r2-ll-arr${edge_on}">──▶</span>`
				+ `<div class="r2-node${cls}">${ptr}`
				+ `<span class="r2-nk">${page_esc(r.key)}</span>`
				+ `<span class="r2-nv">${page_esc(r.word)}</span></div>`;
		}
		body += "<span class=\"r2-ll-arr\">──▶</span><span class=\"r2-ll-null\">NULL</span></div>";
	}
	/* 2. contiguous struct array: dict[0..N] */
	else if (layout === "array")
	{
		body += "<div class=\"r2-arr\">";
		for (let i = 0; i < rows.length; i++)
		{
			const r = rows[i];
			const cls = demo_store_state_cls(step, i);
			const ptr = i === step.at && phase === "lookup" ? "<i class=\"r2-cur\">▼</i>" : "";

			body += `<div class="r2-acell${cls}">${ptr}`
				+ `<small>dict[${i}]</small>`
				+ `<span class="r2-nk">.key "${page_esc(r.key)}"</span>`
				+ `<span class="r2-nv">.word "${page_esc(r.word)}"</span></div>`;
		}
		body += "</div>";
	}
	/* 3. parallel arrays: keys[i] synchronized over words[i] */
	else if (layout === "parallel")
	{
		let krow = "";
		let links = "";
		let wrow = "";

		for (let i = 0; i < rows.length; i++)
		{
			const r = rows[i];
			const cls = demo_store_state_cls(step, i);
			const on = i === step.at || i === step.found;

			krow += `<span class="r2-pcell${cls}"><small>[${i}]</small><b>${page_esc(r.key)}</b></span>`;
			links += `<span class="r2-plink${on ? " on" : ""}">↕</span>`;
			wrow += `<span class="r2-pcell${cls}"><small>[${i}]</small><b>${page_esc(r.word)}</b></span>`;
		}
		body += "<div class=\"r2-par\">"
			+ `<div class="r2-par-row"><span class="r2-par-lbl">keys[]</span><div class="r2-par-cells">${krow}</div></div>`
			+ `<div class="r2-par-row"><span class="r2-par-lbl"></span><div class="r2-par-cells">${links}</div></div>`
			+ `<div class="r2-par-row"><span class="r2-par-lbl">words[]</span><div class="r2-par-cells">${wrow}</div></div></div>`;
	}
	/* 4. direct slots: 4 shelves, O(1) jump */
	else if (layout === "slots")
	{
		const shelves = [
			{kind: "ones", title: "ones[0..9]"},
			{kind: "teens", title: "teens[0..9]"},
			{kind: "tens", title: "tens[0..9]"},
			{kind: "scale", title: "scale[0..12]"}
		];
		if (step.jump)
			body += `<p class="demo-formula anim-pop"><code>${page_esc(step.jump)}</code></p>`;
		body += "<div class=\"r2-shelves\">";
		for (const sh of shelves)
		{
			const idx = rows.findIndex(function (r)
			{
				return r.kind === sh.kind;
			});
			const hit = idx >= 0 ? rows[idx] : null;
			const cls = idx >= 0 ? demo_store_state_cls(step, idx) : " empty";
			const o1 = idx >= 0 && idx === step.found ? "<span class=\"r2-o1\">O(1) HIT</span>" : "";

			body += `<div class="r2-shelf${cls}"><span class="r2-sh-lbl">${sh.title}</span>`
				+ (hit ? `<span class="r2-sh-val"><b>${page_esc(hit.key)}</b> → "${page_esc(hit.word)}"</span>${o1}`
					: "<span class=\"r2-sh-empty\">empty</span>") + "</div>";
		}
		body += "</div>";
	}
	/* 5. array of lines: lines[i] -> "key: word" */
	else if (layout === "lines")
	{
		body += "<div class=\"r2-lines\">";
		for (let i = 0; i < rows.length; i++)
		{
			const r = rows[i];
			const cls = demo_store_state_cls(step, i);

			body += `<div class="r2-lrow${cls}"><span class="r2-lptr">lines[${i}]</span>`
				+ "<span class=\"r2-ll-arr\">──▶</span>"
				+ `<code class="r2-ltxt"><b>${page_esc(r.key)}</b>: ${page_esc(r.word)}</code></div>`;
		}
		body += "</div>";
	}
	/* 6. raw file text with sliding scan window */
	else
	{
		body += "<div class=\"r2-raw\">";
		for (let i = 0; i < rows.length; i++)
		{
			const r = rows[i];
			const cls = demo_store_state_cls(step, i);

			body += `<span class="r2-rseg${cls}"><b>${page_esc(r.key)}</b>: ${page_esc(r.word)}<i>↵</i></span>`;
		}
		body += "</div>";
	}
	stage.innerHTML = body;
}

/* ---- 4. convert: bespoke animated visualizers for all 6 converters ------ */

function demo_conv_triplets_html(state, rec, step)
{
	const groups = step.groups || [];
	const is_raw = groups.length === 1 && step.at < 0 && step.op === "check";
	const is_win = step.op === "done" && rec.solved;
	const is_err = step.op === "error" || step.op === "reject";
	const span = step.digit_span || null;
	let html = "<div class=\"r2-groups\">";

	for (let i = 0; i < groups.length; i++)
	{
		const g = groups[i];
		const is_active = i === step.at;
		const is_skip = is_active && step.op === "skip";
		const is_past = (step.at >= 0 && i < step.at) || is_win;
		let gcls = "r2-grp";

		if (is_win)
			gcls += " win r2-wave";
		else if (is_err)
			gcls += " bad anim-shake";
		else if (is_skip)
			gcls += " skipped anim-pop";
		else if (is_active)
			gcls += " active";
		else if (is_past)
			gcls += " done";
		else if (step.op === "prefill")
			gcls += " anim-pop";

		const scale = is_raw ? "input" : demo_scale_name(groups, i);
		let dhtml = "";
		let phtml = "";
		const places = g.length === 3 ? ["H", "T", "O"]
			: (g.length === 2 ? ["T", "O"] : ["O"]);

		for (let k = 0; k < g.length; k++)
		{
			const d = g[k];
			const is_pad = i === 0 && step.pad && k < step.pad;
			const is_drop = i === 0 && step.pad_drop && k < step.pad_drop;
			const in_span = is_active && !is_skip && (
				span ? (k >= span[0] && k <= span[1])
					: (step.digit < 0 || step.digit === k));
			let dcls = "r2-d";

			if (d === "0" && !in_span)
				dcls += " zero";
			if (is_pad)
				dcls += " pad";
			if (is_drop)
				dcls += " anim-drop";
			if (in_span)
				dcls += " on anim-pop";
			dhtml += `<span class="${dcls}">${page_esc(d)}</span>`;
			if (!is_raw && g.length <= 3)
				phtml += `<span class="r2-pl">${places[k]}</span>`;
		}
		let extra_tag = "";
		if (is_skip)
			extra_tag = "<span class=\"r2-skip-tag\">SKIP 000</span>";
		else if (is_raw && step.need_pad)
			extra_tag = `<span class="r2-pad-need">+${step.need_pad} zero(s) left</span>`;

		html += `<div class="${gcls}" style="--d:${i}">`
			+ `<span class="r2-gscale">${page_esc(scale)}</span>`
			+ `<div class="r2-gdigits">${dhtml}</div>`
			+ (phtml ? `<div class="r2-gplaces">${phtml}</div>` : "")
			+ `${extra_tag}</div>`;
	}
	return html + "</div>";
}

function demo_conv_position_html(rec, step)
{
	const raw = step.raw || step.groups.join("");
	const at = step.raw_at !== undefined ? step.raw_at : -1;
	const info = step.pos_info || null;
	const is_win = step.op === "done" && rec.solved;
	let tape = "";

	for (let i = 0; i < raw.length; i++)
	{
		let cls = "ptok";
		let head = "";

		if (i === at)
		{
			cls += step.op === "skip" ? " cur r2-quiet anim-pop" : " cur anim-pop";
			head = "<i class=\"phead\">▼</i>";
		}
		else if ((at >= 0 && i < at) || is_win)
			cls += is_win ? " r2-tok-ok r2-wave" : " past";
		tape += `<span class="${cls}" style="--d:${i}">${head}`
			+ `<small>${raw.length - 1 - i}</small><b>${page_esc(raw[i])}</b></span>`;
	}
	let mod = "";
	if (info)
	{
		const scale_hit = info.mod3 === 0 && info.after > 0;
		mod = "<div class=\"r2-mod3\">"
			+ `<code>left=${info.left} · ${info.left} % 3 = ${info.mod3}</code>`
			+ `<span class="r2-mchip${info.mod3 === 2 ? " on anim-pop" : ""}">2: H</span>`
			+ `<span class="r2-mchip${info.mod3 === 1 ? " on anim-pop" : ""}">1: T</span>`
			+ `<span class="r2-mchip${info.mod3 === 0 ? " on anim-pop" : ""}">0: O</span>`
			+ (scale_hit ? `<span class="r2-mchip scale anim-pop">×10^${info.after * 3}</span>` : "")
			+ "</div>";
	}
	return `<div class="demo-tape r2-tape">${tape}</div>${mod}`;
}

function demo_conv_greedy_html(step)
{
	const g = step.greedy || {};
	const cur_n = BigInt(g.n || "0");
	let out = "";

	if (g.wrapped)
	{
		out += `<p class="r2-over-strip anim-shake">uint32_t overflow: `
			+ `<b>${page_esc(g.exact)}</b> wraps to <b>${page_esc(g.n)}</b></p>`;
	}
	/* 1. call stack breadcrumb + current split */
	const trail = (g.stack || []).map(function (v, i)
	{
		const last = i === g.stack.length - 1;
		return `<span class="r2-crumb${last ? " on anim-pop" : ""}">${page_esc(v)}</span>`;
	}).join("<span class=\"r2-parr\">→</span>");
	let split = "";
	if (g.key !== null && g.key !== undefined)
	{
		split = "<div class=\"r2-gsplit\">"
			+ `<span class="r2-gbox">n = <b>${page_esc(g.n)}</b></span>`
			+ (g.quot !== null ? `<span class="r2-gbox q">quot <b>${page_esc(g.quot)}</b></span>` : "")
			+ `<span class="r2-gbox k anim-pop">key <b>${page_esc(g.key)}</b> (${page_esc(g.word)})</span>`
			+ (g.rem !== null ? `<span class="r2-gbox r">rem <b>${page_esc(g.rem)}</b></span>` : "")
			+ "</div>";
	}
	if (trail || split)
		out += `<div class="r2-greedy-top">${trail ? `<div class="r2-crumbs">${trail}</div>` : ""}${split}</div>`;
	/* 2. sorted dictionary key ladder */
	let ladder = "<div class=\"r2-ladder\">";
	for (const k of DEMO_LADDER)
	{
		const kv = BigInt(k);
		const is_hit = g.key === k;
		const too_big = g.key !== null && g.key !== undefined && kv > cur_n;
		const cls = is_hit ? " hit anim-pop" : (too_big ? " big" : "");
		const lbl = k.length >= 10 ? "10⁹" : (k.length >= 7 ? "10⁶" : (k.length >= 4 ? "10³" : k));

		ladder += `<span class="r2-lkey${cls}" title="${k}: ${DEMO_WORDS[k]}">${lbl}</span>`;
	}
	return out + ladder + "</div>";
}

function demo_draw_convert(state, rec, stage, step)
{
	const prev = demo_is_forward(state) ? state.prev_step : null;
	const prev_len = prev && prev.said ? prev.said.length : 0;
	const mode = step.mode || "pad";
	let body = "";

	/* 1. mode-specific header formula / overflow strip */
	if (mode === "groups" && step.cut_info)
	{
		body += `<p class="demo-formula"><code>len = ${step.cut_info.len} → `
			+ `first group = ${step.cut_info.first} digit(s) · no padding</code></p>`;
	}
	else if (mode === "divide" && step.div_info)
	{
		const d = step.div_info;
		if (d.wrapped)
		{
			body += `<p class="r2-over-strip anim-shake">uint32_t overflow: `
				+ `<b>${page_esc(d.exact)}</b> wraps to <b>${page_esc(d.n)}</b></p>`;
		}
		if (d.expr)
			body += `<p class="demo-formula anim-pop"><code>${page_esc(d.expr)}</code></p>`;
	}

	/* 2. main algorithm visualization */
	if (mode === "position")
		body += demo_conv_position_html(rec, step);
	else if (mode === "greedy")
		body += demo_conv_greedy_html(step);
	else
		body += demo_conv_triplets_html(state, rec, step);

	/* 3. recursive live call-stack frames */
	if (mode === "recursive" && step.frames && step.frames.length)
	{
		const prev_cnt = prev && prev.frames ? prev.frames.length : 0;
		body += "<div class=\"r2-stack\"><span class=\"r2-st-lbl\">CALL STACK</span>";
		step.frames.forEach(function (f, i)
		{
			const fresh = i >= prev_cnt ? " anim-slide" : "";
			const cls = f.active ? " on" : (f.done ? " done" : "");

			body += `<span class="r2-frame${cls}${fresh}">`
				+ `call ${i + 1}: <b>${page_esc(f.group)}</b>`
				+ ` <i>→ ${f.rest ? page_esc(f.rest) : "base"}</i></span>`;
		});
		body += "</div>";
	}

	/* 4. live dictionary lookup chip */
	if (step.lookup)
	{
		const tag = step.lookup.is_scale ? " scale" : "";
		body += `<div class="r2-lookup${tag} anim-pop">`
			+ `<span class="r2-lk-k">dict["${page_esc(step.lookup.key)}"]</span>`
			+ "<span class=\"r2-lk-arr\">──▶</span>"
			+ `<span class="r2-lk-w">${page_esc(step.lookup.word)}</span></div>`;
	}

	/* 5. animated spoken sentence ribbon */
	const said = step.said || [];
	const rib_cls = step.op === "done" && rec.solved ? " ok"
		: (step.op === "error" ? " bad" : "");
	let words_html = "<span class=\"r2-said-empty\">(nothing spoken yet)</span>";

	if (said.length)
	{
		words_html = said.map(function (w, i)
		{
			const fresh = i >= prev_len ? " fresh anim-word-in" : "";

			return `<span class="r2-said-word${fresh}">${page_esc(w)}</span>`;
		}).join("");
	}
	body += `<p class="dm-lab">spoken words</p>`
		+ `<div class="r2-said-ribbon${rib_cls}">${words_html}</div>`;
	stage.innerHTML = body;
}

/* ---- 5. print: animated MEMORY ── write() ──▶ STDOUT pipeline ----------- */

function demo_draw_print(state, rec, stage, step)
{
	const prev = demo_is_forward(state) ? state.prev_step : null;
	const prev_out = prev && prev.out ? prev.out : "";
	const prev_writes = prev ? (prev.writes || 0) : 0;
	const mode = step.mode || "direct";
	const kept = step.kept || [];
	const out = step.out || "";
	const writes = step.writes || 0;
	const flushing = writes > prev_writes && (step.op === "emit" || step.op === "done");
	const buffering = step.op === "buffer";

	/* 1. left box: memory representation */
	let mem_title = "MEMORY (direct: no buffer)";
	let mem_body = "<span class=\"r2-mem-none\">nothing kept — partial output is already on screen if a later word fails</span>";

	if (mode === "build")
	{
		mem_title = "MEMORY (growing string)";
		if (kept.length)
		{
			const head = kept.slice(0, -1).join("");
			const tail = kept[kept.length - 1];
			mem_body = `<pre>${page_esc(head)}<mark class="dp-buf-mark anim-pop">${page_esc(tail)}</mark></pre>`;
		}
		else
			mem_body = "<pre>(flushed &amp; freed)</pre>";
	}
	else if (mode === "words")
	{
		mem_title = "MEMORY (word array)";
		if (kept.length)
		{
			mem_body = "<div class=\"r2-warr\">" + kept.map(function (w, i)
			{
				const fresh = i === kept.length - 1 && buffering ? " on anim-pop" : "";
				return `<span class="r2-wslot${fresh}"><small>[${i}]</small><b>${page_esc(w)}</b></span>`;
			}).join("") + "</div>";
		}
		else
			mem_body = "<pre>(flushed)</pre>";
	}

	/* 2. middle pipe: write() syscall + animated packet */
	const delta = step.delta || "";
	const bytes = flushing ? Math.max(1, out.length - prev_out.length) : 0;
	const pipe_lbl = flushing ? `write(1, …, ${bytes}B)` : "write() idle";

	/* 3. right box: stdout with newly printed text highlighted */
	let out_html = "(nothing yet)";
	if (out)
	{
		if (flushing && out.startsWith(prev_out) && out.length > prev_out.length)
		{
			out_html = page_esc(prev_out)
				+ `<mark class="dp-fresh">${page_esc(out.slice(prev_out.length))}</mark>`;
		}
		else if (flushing && delta)
			out_html = `<mark class="dp-fresh">${page_esc(out)}</mark>`;
		else
			out_html = page_esc(out);
	}

	stage.innerHTML = "<div class=\"demo-print\">"
		+ `<div class="dp-box${buffering ? " dp-buf-on" : ""}">`
		+ `<p class="lab">${mem_title}</p>${mem_body}</div>`
		+ `<div class="dp-pipe${flushing ? " active" : ""}">`
		+ `<span class="dp-call">${page_esc(pipe_lbl)}</span>`
		+ "<span class=\"dp-track\"><i class=\"dp-pkt\"></i></span>"
		+ `<span class="dp-cnt${flushing ? " anim-pop" : ""}">#${writes}</span></div>`
		+ `<div class="dp-box${flushing ? " dp-out-on" : ""}">`
		+ `<p class="lab">STDOUT (${writes} write call${writes === 1 ? "" : "s"})</p>`
		+ `<pre>${out_html}</pre></div></div>`;
}

/* ---- truth stats chips -------------------------------------------------- */

function demo_stats(rec)
{
	const chips = [`<span class="fact">steps: <b>${rec.total}</b></span>`];
	const names = {reads: "read() calls", writes: "write() calls",
		looks: "places looked at"};

	for (const [key, label] of Object.entries(names))
	{
		if (rec.stats[key] !== undefined)
			chips.push(`<span class="fact">${label}: <b>${rec.stats[key]}</b></span>`);
	}
	if (rec.kind === "convert" || rec.kind === "check")
	{
		chips.push(rec.solved ? "<span class=\"fact ok\">right</span>"
			: "<span class=\"fact warn\">wrong for this number</span>");
	}
	return chips.join("");
}
