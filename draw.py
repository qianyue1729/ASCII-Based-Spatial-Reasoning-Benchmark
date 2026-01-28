import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.lines as mlines
from matplotlib.path import Path
import numpy as np
import csv
from pathlib import Path as FsPath

# --- 设置学术风格 ---
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['mathtext.fontset'] = 'stix'

# 定义配色 (IJCNN/IEEE Style)
COLOR_BG = "#FFFFFF"
COLOR_TEXT = "#333333"
COLOR_ACCENT_BLUE = "#00539C"  # IEEE Blue like
COLOR_ACCENT_ORANGE = "#E05206" # Contrast for highlights
COLOR_GRAY_LIGHT = "#F0F2F5"
COLOR_GRAY_BORDER = "#D1D5DB"

ROOT_DIR = FsPath(__file__).resolve().parent
RESULT_DIR = ROOT_DIR / "Result"
FIG_DIR = RESULT_DIR / "figures"

def draw_intro_figure():
    # 创建画布: 14英寸宽, 8英寸高
    fig = plt.figure(figsize=(14, 8), facecolor='white')
    
    # 使用 GridSpec 布局: 3行 (三个任务), 3列 (输入 -> 过程 -> 输出)
    # 宽度比例: 输入(3) : 箭头(1.5) : 输出(3)
    gs = fig.add_gridspec(3, 3, width_ratios=[3, 1.2, 3], height_ratios=[1, 1, 1], wspace=0.1, hspace=0.3)

    # =========================================================================
    # 任务 1: ASCII Mechanism (齿轮)
    # =========================================================================
    
    # --- 1.1 Input (ASCII) ---
    ax1_in = fig.add_subplot(gs[0, 0])
    setup_input_axis(ax1_in, "Task 1: Mechanism (Dynamics)")
    ascii_gear = (
        "      *** ***\n"
        "     * * * *\n"
        "    * A  * >< * B  *\n"
        "     * * * *\n"
        "      *** ***\n\n"
        "Q: If A rotates CW, \n"
        "   how does B rotate?"
    )
    add_ascii_text(ax1_in, ascii_gear)

    # --- 1.2 Gap (Arrow) ---
    ax1_mid = fig.add_subplot(gs[0, 1])
    draw_reasoning_arrow(ax1_mid)

    # --- 1.3 Output (Visual Truth) ---
    ax1_out = fig.add_subplot(gs[0, 2])
    setup_output_axis(ax1_out, "Latent Spatial Model")
    
    # 绘制两个齿轮
    draw_gear(ax1_out, center=(0.35, 0.5), radius=0.15, teeth=8, color=COLOR_ACCENT_BLUE, label="A")
    draw_gear(ax1_out, center=(0.65, 0.5), radius=0.15, teeth=8, color=COLOR_ACCENT_BLUE, label="B", offset_angle=22.5)
    
    # 绘制箭头 (A顺时针, B逆时针)
    add_curved_arrow(ax1_out, center=(0.35, 0.5), radius=0.22, start_angle=120, end_angle=60, cw=True, color=COLOR_ACCENT_ORANGE)
    add_curved_arrow(ax1_out, center=(0.65, 0.5), radius=0.22, start_angle=60, end_angle=120, cw=False, color=COLOR_ACCENT_ORANGE)
    
    ax1_out.text(0.5, 0.1, "Interaction: Meshing\nResult: Counter-Clockwise", ha='center', fontsize=9, color=COLOR_TEXT)

    # =========================================================================
    # 任务 2: 3D Folding (几何)
    # =========================================================================

    # --- 2.1 Input (ASCII) ---
    ax2_in = fig.add_subplot(gs[1, 0])
    setup_input_axis(ax2_in, "Task 2: 3D Folding (Geometry)")
    ascii_fold = (
        "      +---+\n"
        "      | 1 |\n"
        "  +---+---+---+\n"
        "  | 2 | 3 | 4 |\n"
        "  +---+---+---+\n"
        "      | 5 |\n"
        "      +---+\n"
        "      | 6 |\n"
        "      +---+"
    )
    add_ascii_text(ax2_in, ascii_fold)

    # --- 2.2 Gap ---
    ax2_mid = fig.add_subplot(gs[1, 1])
    draw_reasoning_arrow(ax2_mid)

    # --- 2.3 Output ---
    ax2_out = fig.add_subplot(gs[1, 2])
    setup_output_axis(ax2_out, "")
    # 绘制简单的3D立方体线框
    draw_cube_wireframe(ax2_out, center=(0.5, 0.5), size=0.3)
    ax2_out.text(0.5, 0.1, "Spatial State: Closed Cube\nTopology: Valid", ha='center', fontsize=9, color=COLOR_TEXT)

    # =========================================================================
    # 任务 3: Maze Pathfinding (规划)
    # =========================================================================

    # --- 3.1 Input (ASCII) ---
    ax3_in = fig.add_subplot(gs[2, 0])
    setup_input_axis(ax3_in, "Task 3: Pathfinding (Planning)")
    ascii_maze = (
        " ###########\n"
        " #S........#\n"
        " #.###.###.#\n"
        " #.#.....#.#\n"
        " #...###...#\n"
        " #........E#\n"
        " ###########"
    )
    add_ascii_text(ax3_in, ascii_maze)

    # --- 3.2 Gap ---
    ax3_mid = fig.add_subplot(gs[2, 1])
    draw_reasoning_arrow(ax3_mid)

    # --- 3.3 Output ---
    ax3_out = fig.add_subplot(gs[2, 2])
    setup_output_axis(ax3_out, "")
    # 绘制迷宫网格和路径
    draw_maze_grid(ax3_out)
    ax3_out.text(0.5, 0.1, "Search Space: 2D Grid\nPath: Exists (S -> E)", ha='center', fontsize=9, color=COLOR_TEXT)

    # =========================================================================
    # 全局标题与标注
    # =========================================================================
    fig.suptitle("The ASCII Reasoning Benchmark: Evaluating Spatial Intelligence via Structured Text", 
                 fontsize=16, fontweight='bold', color=COLOR_TEXT, y=0.96)
    
    # 添加列标签
    fig.text(0.24, 0.91, "(a) Symbolic Input (ASCII Stream)", ha='center', fontsize=12, fontweight='bold', color=COLOR_ACCENT_BLUE)
    fig.text(0.5, 0.91, "Inference Gap", ha='center', fontsize=12, fontweight='bold', color="#666666")
    fig.text(0.77, 0.91, "(b) Latent Spatial Reality (Ground Truth)", ha='center', fontsize=12, fontweight='bold', color=COLOR_ACCENT_ORANGE)

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)
    
    # 保存
    plt.savefig('ASCII_Benchmark_Intro.png', dpi=300, bbox_inches='tight')
    plt.savefig('ASCII_Benchmark_Intro.pdf', bbox_inches='tight') # 矢量图
    print("Figure generated: ASCII_Benchmark_Intro.png & .pdf")

# =============================================================================
# 绘图辅助函数
# =============================================================================

def setup_input_axis(ax, title):
    ax.set_facecolor(COLOR_GRAY_LIGHT)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(COLOR_GRAY_BORDER)
        spine.set_linewidth(1.5)
    ax.set_title(title, loc='left', fontsize=10, fontweight='bold', pad=10, color="#444444")

def setup_output_axis(ax, title):
    ax.set_facecolor('white')
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False) # 移除边框，更干净
    if title:
        ax.set_title(title, loc='left', fontsize=10, fontweight='bold', pad=10, color="#444444")

def add_ascii_text(ax, text):
    ax.text(0.5, 0.5, text, ha='center', va='center', 
            fontfamily='monospace', fontsize=11, color='#222222')

def draw_reasoning_arrow(ax):
    ax.set_axis_off()
    # 画一个简单的箭头
    arrow = patches.FancyArrowPatch((0.1, 0.5), (0.9, 0.5), 
                                    mutation_scale=20, 
                                    color='#999999', 
                                    arrowstyle='-|>', 
                                    linewidth=3)
    ax.add_patch(arrow)
    # 添加 Transformer 图标示意
    rect = patches.Rectangle((0.35, 0.35), 0.3, 0.3, linewidth=2, edgecolor='#00539C', facecolor='white')
    ax.add_patch(rect)
    ax.text(0.5, 0.5, "LLM", ha='center', va='center', fontsize=8, fontweight='bold', color='#00539C')
    ax.text(0.5, 0.75, "Structure\nInference", ha='center', va='center', fontsize=8, color='#666666')

def draw_gear(ax, center, radius, teeth, color, label, offset_angle=0):
    cx, cy = center
    # 简单的齿轮画法：圆 + 齿
    base_circle = patches.Circle(center, radius, color=color, alpha=0.2)
    ax.add_patch(base_circle)
    # 轮廓
    outline = patches.Circle(center, radius, color=color, fill=False, linewidth=2)
    ax.add_patch(outline)
    # 齿
    for i in range(teeth):
        angle = np.deg2rad(i * (360/teeth) + offset_angle)
        dx = np.cos(angle) * (radius + 0.03)
        dy = np.sin(angle) * (radius + 0.03)
        # 简单的齿方块
        rect = patches.Rectangle((cx + dx - 0.02, cy + dy - 0.02), 0.04, 0.04, angle=np.rad2deg(angle), color=color)
        ax.add_patch(rect)
    ax.text(cx, cy, label, ha='center', va='center', fontsize=14, fontweight='bold', color=color)

def add_curved_arrow(ax, center, radius, start_angle, end_angle, cw, color):
    # 使用 Arc 和 arrow head 模拟
    style = f"Simple, tail_width=0.5, head_width=4, head_length=4"
    kw = dict(arrowstyle=style, color=color)
    # 这里用 FancyArrowPatch 的 arc 模式比较复杂，用简单标注代替
    # 计算起点终点
    theta = np.linspace(np.deg2rad(start_angle), np.deg2rad(end_angle), 10)
    x = center[0] + radius * np.cos(theta)
    y = center[1] + radius * np.sin(theta)
    ax.plot(x, y, color=color, linewidth=2)
    
    # 箭头头
    end_x = center[0] + radius * np.cos(np.deg2rad(end_angle))
    end_y = center[1] + radius * np.sin(np.deg2rad(end_angle))
    
    # 简单的箭头方向计算
    if cw:
        dx = 1 if end_angle < start_angle else -1 # 简化处理
    else:
        dx = -1
        
    ax.annotate('', xy=(end_x, end_y), xytext=(x[-2], y[-2]),
                arrowprops=dict(arrowstyle='->', color=color, lw=2))

def draw_cube_wireframe(ax, center, size):
    cx, cy = center
    d = size / 2
    offset = size / 4
    
    # 前面
    p1 = (cx - d, cy - d)
    p2 = (cx + d, cy - d)
    p3 = (cx + d, cy + d)
    p4 = (cx - d, cy + d)
    
    # 后面
    p1_b = (p1[0] + offset, p1[1] + offset)
    p2_b = (p2[0] + offset, p2[1] + offset)
    p3_b = (p3[0] + offset, p3[1] + offset)
    p4_b = (p4[0] + offset, p4[1] + offset)
    
    lines = [
        (p1, p2), (p2, p3), (p3, p4), (p4, p1), # Front face
        (p1_b, p2_b), (p2_b, p3_b), (p3_b, p4_b), (p4_b, p1_b), # Back face
        (p1, p1_b), (p2, p2_b), (p3, p3_b), (p4, p4_b) # Connecting lines
    ]
    
    for start, end in lines:
        l = mlines.Line2D([start[0], end[0]], [start[1], end[1]], color=COLOR_ACCENT_BLUE, linewidth=1.5)
        ax.add_line(l)

    # 填充前面半透明
    poly = patches.Polygon([p1, p2, p3, p4], alpha=0.1, color=COLOR_ACCENT_BLUE)
    ax.add_patch(poly)

def draw_maze_grid(ax):
    # 画一个 5x5 的示意网格
    grid_size = 0.6
    start_x, start_y = 0.2, 0.8
    cell_size = grid_size / 5
    
    for i in range(6):
        # 横线
        ax.plot([start_x, start_x + grid_size], [start_y - i*cell_size, start_y - i*cell_size], color='black', lw=0.5)
        # 竖线
        ax.plot([start_x + i*cell_size, start_x + i*cell_size], [start_y, start_y - grid_size], color='black', lw=0.5)
        
    # 墙壁填充 (示例)
    walls = [(1,1), (1,2), (2,3), (3,1)]
    for wx, wy in walls:
        rect = patches.Rectangle((start_x + wx*cell_size, start_y - (wy+1)*cell_size), cell_size, cell_size, color='black')
        ax.add_patch(rect)
        
    # 路径 (S -> E)
    path_cells = [(0,0), (0,1), (0,2), (0,3), (1,3), (2,3), (3,3), (4,3), (4,4)]
    path_x = [start_x + c[0]*cell_size + cell_size/2 for c in path_cells]
    path_y = [start_y - c[1]*cell_size - cell_size/2 for c in path_cells]
    ax.plot(path_x, path_y, color=COLOR_ACCENT_ORANGE, lw=3, alpha=0.8)
    
    # S 和 E
    ax.text(path_x[0], path_y[0], 'S', ha='center', va='center', color='green', fontweight='bold', fontsize=10)
    ax.text(path_x[-1], path_y[-1], 'E', ha='center', va='center', color='red', fontweight='bold', fontsize=10)

def _read_experiment_overview(path):
    model_scenario_acc = {}
    model_display_name = {}
    if not path.exists():
        return model_scenario_acc, model_display_name
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mdir = row["model_dir"]
            scen = row["scenario"]
            acc = float(row["accuracy"]) if row["accuracy"] else None
            model_scenario_acc.setdefault(mdir, {})[scen] = acc
            mname = row.get("model_name", mdir)
            disp = mname.split("/")[-1] if "/" in mname else mname
            model_display_name.setdefault(mdir, disp)
    return model_scenario_acc, model_display_name

def _read_model_ranking(path):
    model_rank = []
    if not path.exists():
        return model_rank
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    rows.sort(key=lambda r: float(r["avg_accuracy"]) if r["avg_accuracy"] else 0.0, reverse=True)
    for r in rows:
        mdir = r["model_dir"]
        avg = float(r["avg_accuracy"]) if r["avg_accuracy"] else None
        scen_count = int(r["scen_count"]) if r.get("scen_count") else None
        model_rank.append((mdir, avg, scen_count))
    return model_rank

def _read_scenario_difficulty(path):
    scenarios = []
    if not path.exists():
        return scenarios
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    rows.sort(key=lambda r: float(r["avg_accuracy"]) if r["avg_accuracy"] else 0.0, reverse=True)
    for r in rows:
        scen = r["scenario"]
        avg = float(r["avg_accuracy"]) if r["avg_accuracy"] else None
        model_count = int(r["model_count"]) if r.get("model_count") else None
        scenarios.append((scen, avg, model_count))
    return scenarios

def _pretty_scenario_name(scen):
    mapping = {
        "ascii_mechanism": "Mechanical Transmission",
        "3d_folding": "3D Geometric Folding",
        "ascii_circuit": "Logic Circuit Analysis",
        "ascii_ray_tracing": "Geometric Ray Tracing",
        "ascii_balance": "Physical Equilibrium",
        "ascii_data_analyst": "Structured Data Analysis",
        "ascii_jigsaw": "Pattern Completion",
        "maze_pathfinding": "Maze Pathfinding",
        "tetris_logic": "Tetris Logic",
    }
    return mapping.get(scen, scen.replace("_", " ").title())

def _ensure_fig_dir():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    return FIG_DIR

def _draw_accuracy_heatmap(model_rank, model_display_name, scenario_order, model_scenario_acc):
    if not model_rank or not scenario_order:
        return
    models = [m[0] for m in model_rank]
    matrix = np.full((len(models), len(scenario_order)), np.nan, dtype=float)
    for i, mdir in enumerate(models):
        scen_map = model_scenario_acc.get(mdir, {})
        for j, scen in enumerate(scenario_order):
            val = scen_map.get(scen)
            if val is not None and val > 0:
                matrix[i, j] = val * 100.0
    fig_w = max(9, 0.65 * len(scenario_order) + 4)
    fig_h = max(6, 0.35 * len(models) + 4)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=COLOR_BG)
    cmap = plt.cm.YlGnBu.copy()
    cmap.set_bad(color=COLOR_GRAY_LIGHT)
    im = ax.imshow(matrix, aspect="auto", cmap=cmap, vmin=0, vmax=100)
    ax.set_xticks(range(len(scenario_order)))
    ax.set_xticklabels([_pretty_scenario_name(s) for s in scenario_order], rotation=35, ha="right", fontsize=9)
    ax.set_yticks(range(len(models)))
    ax.set_yticklabels([model_display_name.get(m, m) for m in models], fontsize=9)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            if not np.isnan(val):
                ax.text(j, i, f"{val:.1f}", ha="center", va="center", fontsize=6, color=COLOR_TEXT)
    cbar = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.02)
    cbar.set_label("Accuracy (%)", fontsize=10, color=COLOR_TEXT)
    ax.set_title("Model Performance Heatmap Across Scenarios", fontsize=12, fontweight="bold", color=COLOR_TEXT, pad=12)
    ax.set_xlabel("Scenario", fontsize=10, color=COLOR_TEXT)
    ax.set_ylabel("Model", fontsize=10, color=COLOR_TEXT)
    fig.tight_layout()
    out_dir = _ensure_fig_dir()
    fig.savefig(out_dir / "accuracy_heatmap.png", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "accuracy_heatmap.pdf", bbox_inches="tight")

def _draw_model_ranking_bar(model_rank, model_display_name):
    if not model_rank:
        return
    names = [model_display_name.get(m[0], m[0]) for m in model_rank]
    values = [m[1] * 100.0 if m[1] is not None else np.nan for m in model_rank]
    fig_h = max(5, 0.35 * len(names) + 3)
    fig, ax = plt.subplots(figsize=(9, fig_h), facecolor=COLOR_BG)
    colors = [COLOR_ACCENT_BLUE for _ in values]
    if len(colors) > 0:
        colors[0] = COLOR_ACCENT_ORANGE
    y = np.arange(len(names))
    ax.barh(y, values, color=colors, edgecolor=COLOR_GRAY_BORDER, height=0.7)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Average Accuracy (%)", fontsize=10, color=COLOR_TEXT)
    ax.set_title("Overall Model Ranking", fontsize=12, fontweight="bold", color=COLOR_TEXT, pad=12)
    for i, v in enumerate(values):
        if not np.isnan(v):
            ax.text(v + 1.0, i, f"{v:.1f}", va="center", fontsize=8, color=COLOR_TEXT)
    ax.grid(axis="x", linestyle="--", alpha=0.25)
    fig.tight_layout()
    out_dir = _ensure_fig_dir()
    fig.savefig(out_dir / "model_ranking.png", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "model_ranking.pdf", bbox_inches="tight")

def _draw_scenario_difficulty_bar(scenarios):
    if not scenarios:
        return
    names = [_pretty_scenario_name(s[0]) for s in scenarios]
    values = [s[1] * 100.0 if s[1] is not None else np.nan for s in scenarios]
    fig_h = max(4.5, 0.45 * len(names) + 2.5)
    fig, ax = plt.subplots(figsize=(9, fig_h), facecolor=COLOR_BG)
    y = np.arange(len(names))
    ax.barh(y, values, color=COLOR_ACCENT_BLUE, edgecolor=COLOR_GRAY_BORDER, height=0.7)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Average Accuracy (%)", fontsize=10, color=COLOR_TEXT)
    ax.set_title("Scenario Difficulty Profile", fontsize=12, fontweight="bold", color=COLOR_TEXT, pad=12)
    for i, v in enumerate(values):
        if not np.isnan(v):
            ax.text(v + 1.0, i, f"{v:.1f}", va="center", fontsize=8, color=COLOR_TEXT)
    ax.grid(axis="x", linestyle="--", alpha=0.25)
    fig.tight_layout()
    out_dir = _ensure_fig_dir()
    fig.savefig(out_dir / "scenario_difficulty.png", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "scenario_difficulty.pdf", bbox_inches="tight")
def _aggregate_difficulty_accuracy_from_raw(result_dir):
    per_scen_diff = {}
    if not result_dir.exists():
        return per_scen_diff
    for model_dir in result_dir.iterdir():
        if not model_dir.is_dir():
            continue
        for scen_dir in model_dir.iterdir():
            if not scen_dir.is_dir():
                continue
            for raw_file in scen_dir.glob("*_raw.json"):
                try:
                    import json
                    with raw_file.open("r", encoding="utf-8") as f:
                        data = json.load(f)
                    stats = data.get("statistics", {})
                    by_diff = stats.get("by_difficulty", {})
                    scen_name = None
                    bs = stats.get("by_scenario")
                    if isinstance(bs, dict) and len(bs) == 1:
                        scen_name = list(bs.keys())[0]
                    if not scen_name:
                        scen_name = scen_dir.name
                    for k in ("1", "2", "3"):
                        v = by_diff.get(k, {}).get("accuracy")
                        if v is None:
                            continue
                        val = float(v)
                        if val <= 1.0:
                            val = val * 100.0
                        if val == 0.0:
                            continue
                        per_scen_diff.setdefault(scen_name, {}).setdefault(int(k), []).append(val)
                except Exception:
                    continue
    agg = {}
    for scen, diff_map in per_scen_diff.items():
        agg[scen] = {}
        for d, arr in diff_map.items():
            if arr:
                agg[scen][d] = float(np.nanmean(arr))
            else:
                agg[scen][d] = np.nan
    return agg

def _draw_scenario_difficulty_layers(scenario_order, diff_acc_map):
    if not diff_acc_map:
        return
    filtered = []
    for scen in scenario_order:
        dmap = diff_acc_map.get(scen, {})
        has_val = any([not np.isnan(dmap.get(d, np.nan)) and dmap.get(d, np.nan) > 0 for d in (1, 2, 3)])
        if has_val:
            filtered.append(scen)
    if not filtered:
        return
    names = [_pretty_scenario_name(s) for s in filtered]
    x_base = np.arange(len(filtered))
    w = 0.24
    offsets = [-w, 0.0, w]
    colors = ["#6CA0DC", "#7D5BA6", "#E07A5F"]
    labels = ["Difficulty 1", "Difficulty 2", "Difficulty 3"]
    fig_w = max(12, 1.9 * len(names) + 3.5)
    fig_h = 7
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=COLOR_BG)
    for idx, d in enumerate([1, 2, 3]):
        vals = []
        for scen in filtered:
            v = diff_acc_map.get(scen, {}).get(d, np.nan)
            vals.append(v)
        xp = x_base + offsets[idx]
        ax.bar(xp, vals, width=w, color=colors[idx], edgecolor=COLOR_GRAY_BORDER, label=labels[idx])
        for i, v in enumerate(vals):
            if not np.isnan(v):
                ax.text(xp[i], v + 0.8, f"{v:.1f}", ha="center", va="bottom", fontsize=15, fontweight="bold", color=COLOR_TEXT)
    ax.set_xticks(x_base)
    ax.set_xticklabels(names, fontsize=13.5, fontweight="bold", rotation=0, ha="center")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Accuracy (%)", fontsize=15, fontweight="bold", color=COLOR_TEXT)
    ax.set_xlabel("Task", fontsize=14, fontweight="bold", color=COLOR_TEXT)
    ax.set_title("")
    ax.tick_params(axis="y", labelsize=15)
    ax.grid(axis="y", linestyle="--", alpha=0.25)
    ax.legend(loc="upper right", frameon=False, fontsize=22)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.12, top=0.9)
    out_dir = _ensure_fig_dir()
    png_path = out_dir / "scenario_difficulty_layers.png"
    pdf_path = out_dir / "scenario_difficulty_layers.pdf"
    try:
        fig.savefig(png_path, dpi=300, bbox_inches="tight")
        fig.savefig(pdf_path, bbox_inches="tight")
    except PermissionError:
        fig.savefig(out_dir / "scenario_difficulty_layers_new.png", dpi=300, bbox_inches="tight")
        fig.savefig(out_dir / "scenario_difficulty_layers_new.pdf", bbox_inches="tight")

def draw_experiment_figures():
    overview_path = RESULT_DIR / "experiment_overview.csv"
    ranking_path = RESULT_DIR / "experiment_model_ranking.csv"
    scenario_path = RESULT_DIR / "experiment_scenario_difficulty.csv"
    if not overview_path.exists():
        print(f"Missing: {overview_path}")
        return
    model_scenario_acc, model_display_name = _read_experiment_overview(overview_path)
    model_rank = _read_model_ranking(ranking_path)
    scenario_stats = _read_scenario_difficulty(scenario_path)
    scenario_order = [s[0] for s in scenario_stats] if scenario_stats else sorted({s for m in model_scenario_acc.values() for s in m.keys()})
    if not model_rank:
        model_rank = [(m, None, None) for m in model_scenario_acc.keys()]
    _draw_accuracy_heatmap(model_rank, model_display_name, scenario_order, model_scenario_acc)
    _draw_model_ranking_bar(model_rank, model_display_name)
    _draw_scenario_difficulty_bar(scenario_stats)
    diff_acc_map = _aggregate_difficulty_accuracy_from_raw(RESULT_DIR)
    _draw_scenario_difficulty_layers(scenario_order, diff_acc_map)
    print(f"Figures saved to: {FIG_DIR}")

if __name__ == "__main__":
    draw_experiment_figures()
