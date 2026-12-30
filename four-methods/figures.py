"""畫書面報告的圖 2 與圖 3。請先執行 node simulate.js，產生圖 3 需要的 results/curves_seed1.json。"""
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"

TEAL, BLUE, GOLD, GRAY = "#07776D", "#3F68B0", "#B7791F", "#A9B8BD"
INK, SUB = "#113540", "#435E68"


def pick_font():
    """依序找可用的繁體中文字型，也可以用環境變數 CGM_FONT 指定字型檔。"""
    path = os.environ.get("CGM_FONT")
    if path:
        font_manager.fontManager.addfont(path)
        return font_manager.FontProperties(fname=path).get_name()
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Noto Sans TC", "Noto Sans CJK TC", "Microsoft JhengHei", "PingFang TC", "Heiti TC", "Noto Sans CJK JP"):
        if name in installed:
            return name
    raise SystemExit("找不到繁體中文字型，請用環境變數 CGM_FONT 指定字型檔的路徑。")


plt.rcParams.update({
    "font.family": pick_font(), "axes.unicode_minus": False,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 1, "axes.edgecolor": "#9FAEB4",
    "xtick.color": SUB, "ytick.color": SUB, "text.color": INK, "axes.labelcolor": SUB,
})


def figure2():
    """三款感測器的 MARD。數字取自 Eichenlaub 等人的表 3、表 4，以 YSI 為參考。"""
    data = {
        "FreeStyle Libre 3": ([11.6, 16.2, 8.1], BLUE),
        "Dexcom G7": ([12.0, 16.3, 8.7], GRAY),
        "Simplera": ([11.6, 9.2, 20.1], TEAL),
    }
    fig, ax = plt.subplots(figsize=(10, 4.3))
    x, width = np.arange(3), 0.25
    for i, (name, (values, color)) in enumerate(data.items()):
        bars = ax.bar(x + (i - 1) * (width + 0.015), values, width, color=color, label=name, zorder=3)
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + width / 2, value + 0.45, f"{value:.1f}%", ha="center", va="bottom", fontsize=14.5,
                    color=INK, fontweight="normal" if name == "Dexcom G7" else "bold")
    ax.set_xticks(x, ["整體", "急降（每分鐘下降超過 2 mg/dL）", "急升（每分鐘上升超過 2 mg/dL）"], fontsize=14.5)
    ax.tick_params(axis="x", length=0, pad=7)
    ax.set_ylim(0, 24)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, 1.13), frameon=False, fontsize=14.5,
              handlelength=1, handleheight=1, columnspacing=1.8)
    fig.subplots_adjust(left=0.02, right=0.985, top=0.9, bottom=0.12)
    fig.savefig(OUT / "fig2.png", dpi=200)
    plt.close(fig)


def figure3():
    """種子 1 的兩種血糖情境，標出每種方法首次警報的時間。"""
    curves = json.loads((OUT / "curves_seed1.json").read_text(encoding="utf-8"))
    minutes = np.arange(81)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True)
    for ax, key, title in zip(axes, ("low", "near"), ("跌破門檻", "接近後回升")):
        reference, raw, _, trend = curves[key]["lines"]
        raw_alarm, _, trend_alarm, confirmed_alarm = curves[key]["alarms"]
        ax.axhspan(34, 70, color="#FBF1ED", zorder=0)
        ax.axhline(70, color="#BC5B3D", ls=(0, (5, 3)), lw=1.5, zorder=2)
        ax.plot(minutes, raw, color=BLUE, lw=1.8, label="原始讀值", zorder=3)
        ax.plot(minutes, trend, color=GOLD, lw=1.8, label="趨勢補償", zorder=4)
        ax.plot(minutes, reference, color=TEAL, lw=2.6, label="參考血糖", zorder=5)
        ax.set_title(title, fontsize=16, fontweight="bold", color=INK, loc="left", pad=7)
        ax.set(xlim=(0, 80), ylim=(34, 134), xticks=range(0, 81, 20), yticks=[40, 70, 100, 130])
        ax.tick_params(labelsize=13.5, length=0)
        ax.grid(color="#E8EDEE", lw=1, zorder=0)
        ax.set_xlabel("時間（分）", fontsize=13.5)

        low = key == "low"
        marks = [("o", GOLD, "趨勢補償", trend_alarm, trend), ("D", INK, "連續確認", confirmed_alarm, trend),
                 ("o", BLUE, "原始讀值", raw_alarm, raw)]
        if low:
            marks.insert(0, ("o", TEAL, "血糖跌破", 41, reference))
        for n, (shape, color, name, minute, series) in enumerate(marks):
            y = (62 if low else 60) - n * 7.6
            if minute > 0:
                ax.plot([minute], [series[minute]], shape, ms=9.5 if shape == "o" else 8.5, color=color,
                        mec="white", mew=1.6, zorder=7)
                label = f"第 {minute} 分" + ("" if low else "（誤報）")
            else:
                label = "未觸發"
            ax.plot([2.6], [y], shape, ms=8 if shape == "o" else 7, color=color, zorder=7)
            ax.text(5.2, y, f"{name}　{label}", fontsize=13.2, color=INK, va="center", zorder=7)
    axes[0].set_ylabel("mg/dL", fontsize=13.5)
    axes[0].text(79, 72.3, "門檻 70", ha="right", va="bottom", fontsize=12.5, color="#A24A2F")
    handles, labels = axes[0].get_legend_handles_labels()
    order = [2, 0, 1]
    fig.legend([handles[i] for i in order], [labels[i] for i in order], ncol=3, loc="upper left",
               bbox_to_anchor=(0.055, 1.015), frameon=False, fontsize=14, handlelength=1.6, columnspacing=1.8)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.82, bottom=0.14, wspace=0.085)
    fig.savefig(OUT / "fig3.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    figure2()
    figure3()
    print("已輸出 results/fig2.png 與 results/fig3.png")
