"""
fig_audit — 把 rubric 里"人眼才看得出"的排版项翻译成机器可判的量。
拦截脚本的 savefig，在写盘前量图，绕开"评判者看不见渲染结果"的盲区。
"""
import matplotlib
matplotlib.use("Agg")
import json, re, sys, os
import numpy as np
from matplotlib.figure import Figure

RESULTS = {}
_orig_savefig = Figure.savefig
_captured = []

def _audit(fig):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    out = {}

    axes = [a for a in fig.axes if a.get_visible()]
    out["n_axes"] = len(axes)

    # --- 1. y 轴动态范围利用率：数据跨度 / 轴跨度（压平检测） ---
    utils, spans = [], []
    for ax in axes:
        ys = []
        for ln in ax.get_lines():
            d = np.asarray(ln.get_ydata(), dtype=float)
            d = d[np.isfinite(d)]
            if d.size:
                ys.append(d)
        if not ys:
            continue
        allv = np.concatenate(ys)
        dspan = float(allv.max() - allv.min())
        lo, hi = ax.get_ylim()
        aspan = float(hi - lo)
        if aspan > 0:
            utils.append(dspan / aspan)
            spans.append((dspan, aspan, lo, hi))
    out["y_util_per_panel"] = [round(u, 3) for u in utils]
    out["y_util_min"] = round(min(utils), 3) if utils else None
    out["y_starts_at_zero"] = sum(1 for _, _, lo, _ in spans if abs(lo) < 1e-12)

    # --- 2. 文字重叠检测：所有可见 Text 两两 bbox 相交 ---
    texts = []
    for t in fig.findobj(matplotlib.text.Text):
        s = (t.get_text() or "").strip()
        if not s or not t.get_visible():
            continue
        try:
            bb = t.get_window_extent(renderer=rend)
        except Exception:
            continue
        if bb.width <= 0 or bb.height <= 0:
            continue
        texts.append((s, bb))
    overlaps = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            s1, b1 = texts[i]; s2, b2 = texts[j]
            ix = max(0, min(b1.x1, b2.x1) - max(b1.x0, b2.x0))
            iy = max(0, min(b1.y1, b2.y1) - max(b1.y0, b2.y0))
            if ix > 1 and iy > 1:
                area = ix * iy
                frac = area / min(b1.width * b1.height, b2.width * b2.height)
                if frac > 0.12:
                    overlaps.append((s1[:28], s2[:28], round(frac, 2)))
    out["n_text_overlaps"] = len(overlaps)
    out["overlap_examples"] = overlaps[:4]

    # --- 3. 面板尺寸一致性 ---
    ws, hs = [], []
    for ax in axes:
        bb = ax.get_position()
        ws.append(bb.width); hs.append(bb.height)
    if ws:
        out["panel_w_cv"] = round(float(np.std(ws) / np.mean(ws)), 4)
        out["panel_h_cv"] = round(float(np.std(hs) / np.mean(hs)), 4)

    # --- 4. 字面占位符（未被 f-string 替换） ---
    placeholder_pat = re.compile(r"(n_up/7|\{[a-zA-Z_]+\}|X\.XXX|%s|%d)")
    hits = sorted({s for s, _ in texts if placeholder_pat.search(s)})
    out["literal_placeholders"] = hits

    # --- 5. 每面板线条数 & 端点标记 ---
    nlines, marked = [], []
    for ax in axes:
        lns = [l for l in ax.get_lines() if len(np.asarray(l.get_xdata())) > 1]
        nlines.append(len(lns))
        marked.append(sum(1 for l in lns if l.get_marker() not in (None, "None", "", " ")))
    out["lines_per_panel"] = nlines
    out["marked_lines_per_panel"] = marked

    # --- 6. figure 尺寸 / 宽高比 ---
    w, h = fig.get_size_inches()
    out["fig_in"] = [round(float(w), 2), round(float(h), 2)]
    out["fig_ratio"] = round(float(w / h), 2)
    return out


def _patched(self, *a, **k):
    if not _captured:
        try:
            RESULTS.update(_audit(self))
        except Exception as e:
            RESULTS["audit_error"] = repr(e)
        _captured.append(1)
    return _orig_savefig(self, *a, **k)

Figure.savefig = _patched

script = sys.argv[1]
outjson = sys.argv[2]
src = open(script, encoding="utf-8").read()
g = {"__name__": "__main__", "__file__": script}
try:
    exec(compile(src, script, "exec"), g)
    RESULTS["ran"] = True
except Exception as e:
    RESULTS["ran"] = False
    RESULTS["run_error"] = repr(e)[:200]
open(outjson, "w").write(json.dumps(RESULTS, ensure_ascii=False))
