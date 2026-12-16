import ctypes
import json
import math
import os
import re
import signal
import subprocess
import sys
import threading
import time
import tkinter as tk
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageTk

# Enable crisp High-DPI rendering on Windows
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

APP_TITLE = "Model Quota Orb"
STATE_DIR = Path.home() / ".gemini" / "antigravity" / "plugin_data" / "model-quota-orb"
STATE_FILE = STATE_DIR / "widget_state.json"
LOCK_FILE = STATE_DIR / "widget.pid"

TRANSPARENT_KEY = "#010203"
BG_DARK = "#141821"
BG_CARD = "#1B212E"
BG_INNER = "#11151E"
BORDER_SUBTLE = "#2B3447"
BORDER_STRONG = "#3C4860"
TEXT_PRIMARY = "#F3F6FA"
TEXT_SECONDARY = "#B4C0D3"
TEXT_MUTED = "#7D8CA3"
COLOR_OK = "#10B981"
COLOR_WARN = "#F59E0B"
COLOR_DANGER = "#EF4444"
COLOR_WEEKLY = "#38BDF8"
COLOR_INFO = "#60A5FA"
TRACK_COLOR = "#273043"

ORB_SIZE = 86
SUPERSAMPLE = 4


def resolve_agy_bin() -> str:
    env_bin = os.environ.get("AGY_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin

    candidates: list[Path] = []
    if sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA", "")
        if local_app:
            candidates.append(Path(local_app) / "agy" / "bin" / "agy.exe")
        candidates.append(Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe")
    else:
        candidates.extend(
            [
                Path.home() / ".local" / "bin" / "agy",
                Path.home() / ".agy" / "bin" / "agy",
                Path("/opt/homebrew/bin/agy"),
                Path("/usr/local/bin/agy"),
            ]
        )

    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return "agy.exe" if sys.platform == "win32" else "agy"


def load_font(size: int, bold: bool = False):
    candidates: list[Path] = []
    if sys.platform == "win32":
        win_fonts = Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts"
        names = ["segoeuib.ttf", "msyhbd.ttc", "arialbd.ttf"] if bold else ["segoeui.ttf", "msyh.ttc", "arial.ttf"]
        candidates.extend(win_fonts / n for n in names)
    elif sys.platform == "darwin":
        candidates.extend(
            [
                Path("/System/Library/Fonts/SFNS.ttf"),
                Path("/System/Library/Fonts/Helvetica.ttc"),
                Path("/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf"),
            ]
        )
    else:
        candidates.extend(
            [
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
                Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
            ]
        )

    for fp in candidates:
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size)
            except Exception:
                pass
    return ImageFont.load_default()


def format_pct(frac) -> str:
    if not isinstance(frac, (int, float)) or math.isnan(frac):
        return "--"
    pct = max(0.0, min(100.0, float(frac) * 100.0))
    if pct >= 99.95:
        return "100%"
    return f"{pct:.1f}%"


def format_pct_short(frac) -> str:
    if not isinstance(frac, (int, float)) or math.isnan(frac):
        return "--"
    pct = max(0.0, min(100.0, float(frac) * 100.0))
    return f"{round(pct)}%"


def color_for_fraction(frac, is_weekly: bool = False) -> str:
    if not isinstance(frac, (int, float)) or math.isnan(frac):
        return TEXT_MUTED
    if frac < 0.20:
        return COLOR_DANGER
    if frac < 0.50:
        return COLOR_WARN
    return COLOR_WEEKLY if is_weekly else COLOR_OK


def parse_iso_utc(iso_str: str):
    if not iso_str:
        return None
    try:
        s = iso_str.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.fromisoformat(s)
    except Exception:
        return None


def format_countdown(iso_str: str) -> str:
    dt = parse_iso_utc(iso_str)
    if dt is None:
        return "Full (100%)"
    now = datetime.now(timezone.utc)
    diff = int((dt - now).total_seconds())
    if diff <= 0:
        return "即将刷新 / Resetting soon"
    days, rem = divmod(diff, 86400)
    hours, rem = divmod(rem, 3600)
    mins, secs = divmod(rem, 60)
    if days > 0:
        return f"{days}天 {hours}小时 {mins}分后重置"
    if hours > 0:
        return f"{hours}小时 {mins}分 {secs}秒后重置"
    return f"{mins}分 {secs}秒后重置"


def format_local_clock(iso_str: str) -> str:
    dt = parse_iso_utc(iso_str)
    if dt is None:
        return ""
    local_dt = dt.astimezone()
    now_local = datetime.now().astimezone()
    if local_dt.date() == now_local.date():
        return local_dt.strftime("%H:%M:%S")
    return local_dt.strftime("%m-%d %H:%M")


def bucket_zh_name(bucket: dict) -> str:
    w = (bucket.get("window") or "").lower()
    name = bucket.get("name") or ""
    if w == "5h" or "five hour" in name.lower():
        return "5 小时限额"
    if w == "weekly" or "weekly" in name.lower():
        return "每周限额"
    return name or bucket.get("id") or "限额"


def extract_models_list(desc: str) -> list[str]:
    if not desc:
        return []
    m = re.search(r"Models within this group:\s*(.+)$", desc, flags=re.IGNORECASE)
    if not m:
        return []
    return [x.strip() for x in m.group(1).split(",") if x.strip()]


def parse_json_payload(stdout: str) -> dict:
    trimmed = (stdout or "").strip()
    if not trimmed:
        raise ValueError("agy usage --json returned empty output.")
    try:
        return json.loads(trimmed)
    except json.JSONDecodeError:
        a = trimmed.find("{")
        b = trimmed.rfind("}")
        if a >= 0 and b > a:
            return json.loads(trimmed[a : b + 1])
        raise


def fetch_quota_sync() -> dict:
    agy_bin = resolve_agy_bin()
    t0 = time.perf_counter()
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
    try:
        proc = subprocess.run(
            [agy_bin, "usage", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=25,
            creationflags=creationflags,
        )
        duration_ms = int((time.perf_counter() - t0) * 1000)
        if proc.returncode != 0 and not proc.stdout.strip():
            raise RuntimeError(proc.stderr.strip() or f"agy exited with code {proc.returncode}")
        raw = parse_json_payload(proc.stdout)
        data = (raw.get("command") or {}).get("data") or {}
        groups = data.get("groups") or []
        return {
            "ok": raw.get("status") == "SUCCESS" or len(groups) > 0,
            "status": raw.get("status") or "UNKNOWN",
            "description": data.get("description") or "",
            "groups": groups,
            "fetchedAt": datetime.now(timezone.utc).isoformat(),
            "durationMs": duration_ms,
            "error": None,
        }
    except Exception as exc:
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return {
            "ok": False,
            "status": "ERROR",
            "description": "",
            "groups": [],
            "fetchedAt": datetime.now(timezone.utc).isoformat(),
            "durationMs": duration_ms,
            "error": str(exc),
        }


def draw_rounded_arc(draw: ImageDraw.ImageDraw, bbox, start_deg: float, sweep_deg: float, width: int, fill: str):
    if sweep_deg <= 0.2:
        return
    end_deg = start_deg + sweep_deg
    draw.arc(bbox, start=start_deg, end=end_deg, fill=fill, width=width)
    x0, y0, x1, y1 = bbox
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    r = ((x1 - x0) / 2.0) - (width / 2.0)
    cap_r = width / 2.0
    for deg in (start_deg, end_deg):
        rad = math.radians(deg)
        px = cx + r * math.cos(rad)
        py = cy + r * math.sin(rad)
        draw.ellipse((px - cap_r, py - cap_r, px + cap_r, py + cap_r), fill=fill)


def render_orb_image(
    frac_5h,
    frac_weekly,
    group_short: str,
    loading: bool = False,
    error: bool = False,
    hovered: bool = False,
) -> Image.Image:
    s = ORB_SIZE * SUPERSAMPLE
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = 3 * SUPERSAMPLE
    border_w = 2 * SUPERSAMPLE
    bg_fill = "#1B2230" if hovered else BG_DARK
    ring_border = "#4B5D7E" if hovered else BORDER_SUBTLE

    draw.ellipse((pad, pad, s - pad, s - pad), fill=bg_fill, outline=ring_border, width=border_w)

    outer_inset = 7 * SUPERSAMPLE
    outer_w = int(5.5 * SUPERSAMPLE)
    outer_box = (outer_inset, outer_inset, s - outer_inset, s - outer_inset)
    draw.ellipse(outer_box, outline=TRACK_COLOR, width=outer_w)

    inner_inset = 15 * SUPERSAMPLE
    inner_w = int(3.0 * SUPERSAMPLE)
    inner_box = (inner_inset, inner_inset, s - inner_inset, s - inner_inset)
    draw.ellipse(inner_box, outline="#202838", width=inner_w)

    start_angle = -90.0
    if isinstance(frac_5h, (int, float)) and not math.isnan(frac_5h):
        c5 = color_for_fraction(frac_5h, is_weekly=False)
        draw_rounded_arc(draw, outer_box, start_angle, max(0.0, min(1.0, frac_5h)) * 360.0, outer_w, c5)
    elif error:
        draw_rounded_arc(draw, outer_box, start_angle, 360.0, outer_w, COLOR_DANGER)

    if isinstance(frac_weekly, (int, float)) and not math.isnan(frac_weekly):
        cw = color_for_fraction(frac_weekly, is_weekly=True)
        draw_rounded_arc(draw, inner_box, start_angle, max(0.0, min(1.0, frac_weekly)) * 360.0, inner_w, cw)

    main_text = "..." if (loading and frac_5h is None) else ("ERR" if (error and frac_5h is None) else format_pct_short(frac_5h))
    font_main = load_font(14 * SUPERSAMPLE, bold=True)
    font_sub = load_font(8 * SUPERSAMPLE, bold=False)

    tb = draw.textbbox((0, 0), main_text, font=font_main)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    tx = (s - tw) / 2.0 - tb[0]
    ty = (s / 2.0) - th - (1.5 * SUPERSAMPLE) - tb[1]
    main_color = COLOR_DANGER if (error and frac_5h is None) else TEXT_PRIMARY
    draw.text((tx, ty), main_text, font=font_main, fill=main_color)

    sub_text = "Sync" if loading else group_short
    sb = draw.textbbox((0, 0), sub_text, font=font_sub)
    sw = sb[2] - sb[0]
    sx = (s - sw) / 2.0 - sb[0]
    sy = (s / 2.0) + (3.5 * SUPERSAMPLE) - sb[1]
    sub_color = COLOR_INFO if loading else TEXT_SECONDARY
    draw.text((sx, sy), sub_text, font=font_sub, fill=sub_color)

    small = img.resize((ORB_SIZE, ORB_SIZE), Image.Resampling.LANCZOS)
    bg_hex = TRANSPARENT_KEY if sys.platform == "win32" else BG_DARK
    bg_rgb = tuple(int(bg_hex[i : i + 2], 16) for i in (1, 3, 5))
    flat = Image.new("RGBA", (ORB_SIZE, ORB_SIZE), bg_rgb + (255,))
    px = small.load()
    fpx = flat.load()
    for y in range(ORB_SIZE):
        for x in range(ORB_SIZE):
            r, g, b, a = px[x, y]
            if a < 110:
                fpx[x, y] = bg_rgb + (255,)
            else:
                fpx[x, y] = (r, g, b, 255)
    return flat.convert("RGB")


class QuotaFloatingWidget:
    def __init__(self):
        self.state_cfg = self._load_state()
        self.data = None
        self.loading = True
        self.hovered = False
        self.fetch_lock = threading.Lock()
        self.fetching = False

        self._press_x = 0
        self._press_y = 0
        self._win_start_x = 0
        self._win_start_y = 0
        self._dragged = False

        self.tooltip_win = None
        self.tooltip_after_id = None
        self.tooltip_widgets = {}
        self.detail_win = None
        self.detail_countdown_labels = []
        self.detail_status_lbl = None
        self.detail_refresh_btn = None

        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.overrideredirect(True)
        bg_key = TRANSPARENT_KEY if sys.platform == "win32" else BG_DARK
        self.root.configure(bg=bg_key)
        if sys.platform == "win32":
            self.root.attributes("-transparentcolor", TRANSPARENT_KEY)
        self.root.attributes("-topmost", bool(self.state_cfg.get("topmost", True)))

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        default_x = 22
        default_y = max(40, sh - ORB_SIZE - 88)
        x = int(self.state_cfg.get("x", default_x))
        y = int(self.state_cfg.get("y", default_y))
        x = max(0, min(sw - ORB_SIZE, x))
        y = max(0, min(sh - ORB_SIZE, y))
        self.root.geometry(f"{ORB_SIZE}x{ORB_SIZE}+{x}+{y}")

        self.orb_label = tk.Label(
            self.root,
            bg=bg_key,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.orb_label.pack(fill="both", expand=True)

        self.orb_label.bind("<Enter>", self._on_enter)
        self.orb_label.bind("<Leave>", self._on_leave)
        self.orb_label.bind("<ButtonPress-1>", self._on_press)
        self.orb_label.bind("<B1-Motion>", self._on_drag)
        self.orb_label.bind("<ButtonRelease-1>", self._on_release)
        self.orb_label.bind("<Button-3>", self._on_right_click)
        if sys.platform == "darwin":
            self.orb_label.bind("<Button-2>", self._on_right_click)

        self.menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            activebackground=BORDER_STRONG,
            activeforeground=TEXT_PRIMARY,
        )

        self._orb_photo = None
        self._redraw_orb()
        self._write_pid()

        self.trigger_refresh()
        self._schedule_tick()
        self._schedule_auto_refresh()

    def _load_state(self) -> dict:
        try:
            if STATE_FILE.exists():
                return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
        return {
            "focus_group": "Gemini Models",
            "auto_minutes": 5,
            "topmost": True,
        }

    def _save_state(self):
        try:
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            self.state_cfg["x"] = self.root.winfo_x()
            self.state_cfg["y"] = self.root.winfo_y()
            STATE_FILE.write_text(json.dumps(self.state_cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _write_pid(self):
        try:
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
        except Exception:
            pass

    def _pick_active_group(self):
        groups = (self.data or {}).get("groups") or []
        if not groups:
            return None
        focus = self.state_cfg.get("focus_group", "Gemini Models")
        if focus == "__lowest__":
            best_g = None
            best_f = 2.0
            for g in groups:
                for b in g.get("buckets") or []:
                    f = b.get("remaining_fraction")
                    if isinstance(f, (int, float)) and f < best_f:
                        best_f = f
                        best_g = g
            return best_g or groups[0]
        for g in groups:
            if g.get("name") == focus:
                return g
        return groups[0]

    def _group_buckets_map(self, group: dict):
        b5, bw = None, None
        for b in (group or {}).get("buckets") or []:
            w = (b.get("window") or "").lower()
            if w == "5h" or "five hour" in (b.get("name") or "").lower():
                b5 = b
            elif w == "weekly" or "weekly" in (b.get("name") or "").lower():
                bw = b
        return b5, bw

    def _short_group_label(self, group: dict) -> str:
        if not group:
            return "Quota"
        name = (group.get("name") or "").strip()
        if "gemini" in name.lower():
            return "Gemini"
        if "claude" in name.lower() or "gpt" in name.lower():
            return "Claude"
        return name[:6] or "Quota"

    def _redraw_orb(self):
        group = self._pick_active_group()
        b5, bw = self._group_buckets_map(group)
        f5 = b5.get("remaining_fraction") if b5 else None
        fw = bw.get("remaining_fraction") if bw else None
        err = bool(self.data and not self.data.get("ok"))
        img = render_orb_image(
            frac_5h=f5,
            frac_weekly=fw,
            group_short=self._short_group_label(group),
            loading=self.loading,
            error=err,
            hovered=self.hovered,
        )
        self._orb_photo = ImageTk.PhotoImage(img)
        self.orb_label.configure(image=self._orb_photo)

    def _on_enter(self, _ev):
        self.hovered = True
        self._redraw_orb()
        if self.detail_win is not None:
            return
        if self.tooltip_after_id:
            self.root.after_cancel(self.tooltip_after_id)
        self.tooltip_after_id = self.root.after(140, self._show_tooltip)

    def _on_leave(self, _ev):
        self.hovered = False
        self._redraw_orb()
        if self.tooltip_after_id:
            self.root.after_cancel(self.tooltip_after_id)
            self.tooltip_after_id = None
        self._hide_tooltip()

    def _on_press(self, ev):
        self._press_x = ev.x_root
        self._press_y = ev.y_root
        self._win_start_x = self.root.winfo_x()
        self._win_start_y = self.root.winfo_y()
        self._dragged = False
        self._hide_tooltip()

    def _on_drag(self, ev):
        dx = ev.x_root - self._press_x
        dy = ev.y_root - self._press_y
        if abs(dx) >= 5 or abs(dy) >= 5:
            self._dragged = True
        if self._dragged:
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            nx = max(0, min(sw - ORB_SIZE, self._win_start_x + dx))
            ny = max(0, min(sh - ORB_SIZE, self._win_start_y + dy))
            self.root.geometry(f"{ORB_SIZE}x{ORB_SIZE}+{nx}+{ny}")
            if self.detail_win is not None:
                self._position_popup(self.detail_win)

    def _on_release(self, _ev):
        if self._dragged:
            self._save_state()
        else:
            self.toggle_detail_popup()

    def _on_right_click(self, ev):
        self._hide_tooltip()
        self.menu.delete(0, "end")
        self.menu.add_command(
            label="收起详细面板 / Hide Details" if self.detail_win else "展开全部模型详情 / All Models",
            command=self.toggle_detail_popup,
        )
        self.menu.add_command(label="↻ 立即刷新 / Refresh Now", command=self.trigger_refresh)
        self.menu.add_separator()

        sub = tk.Menu(
            self.menu,
            tearoff=0,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            activebackground=BORDER_STRONG,
            activeforeground=TEXT_PRIMARY,
        )
        current_focus = self.state_cfg.get("focus_group", "Gemini Models")
        groups = (self.data or {}).get("groups") or []
        for g in groups:
            gname = g.get("name", "")
            prefix = "● " if current_focus == gname else "   "
            sub.add_command(label=f"{prefix}{gname}", command=lambda n=gname: self._set_focus_group(n))
        prefix_low = "● " if current_focus == "__lowest__" else "   "
        sub.add_command(label=f"{prefix_low}自动追踪最紧缺 / Lowest", command=lambda: self._set_focus_group("__lowest__"))
        self.menu.add_cascade(label="主圆环显示 / Pin Group", menu=sub)

        topmost = bool(self.state_cfg.get("topmost", True))
        self.menu.add_command(
            label=f"{'✓ ' if topmost else '   '}始终置顶 / Always on Top",
            command=self._toggle_topmost,
        )
        self.menu.add_separator()
        self.menu.add_command(label="退出挂件 / Exit", command=self.quit_app)
        try:
            self.menu.tk_popup(ev.x_root, ev.y_root)
        finally:
            self.menu.grab_release()

    def _set_focus_group(self, group_name: str):
        self.state_cfg["focus_group"] = group_name
        self._save_state()
        self._redraw_orb()
        if self.detail_win is not None:
            self._rebuild_detail_contents()

    def _toggle_topmost(self):
        new_val = not bool(self.state_cfg.get("topmost", True))
        self.state_cfg["topmost"] = new_val
        self.root.attributes("-topmost", new_val)
        if self.detail_win is not None:
            self.detail_win.attributes("-topmost", new_val)
        self._save_state()

    def _position_popup(self, win: tk.Toplevel, gap: int = 10):
        win.update_idletasks()
        pw = win.winfo_reqwidth()
        ph = win.winfo_reqheight()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        ox = self.root.winfo_x()
        oy = self.root.winfo_y()

        x = ox + ORB_SIZE + gap
        if x + pw > sw - 12:
            x = ox - pw - gap
        x = max(8, min(sw - pw - 8, x))

        y = oy + ORB_SIZE - ph
        if y < 12:
            y = oy
        y = max(12, min(sh - ph - 48, y))
        win.geometry(f"+{x}+{y}")

    def _show_tooltip(self):
        self.tooltip_after_id = None
        if not self.hovered or self.detail_win is not None:
            return
        self._hide_tooltip()

        tip = tk.Toplevel(self.root)
        tip.overrideredirect(True)
        tip.attributes("-topmost", True)
        tip.configure(bg=BORDER_STRONG)
        self.tooltip_win = tip
        self.tooltip_widgets = {}

        outer = tk.Frame(tip, bg=BG_DARK, padx=12, pady=10)
        outer.pack(padx=1, pady=1)

        group = self._pick_active_group()
        if not group:
            msg = "正在读取模型额度..." if self.loading else f"读取失败：{(self.data or {}).get('error', '请点击重试')}"
            tk.Label(outer, text=msg, bg=BG_DARK, fg=TEXT_PRIMARY, font=("Microsoft YaHei UI", 9)).pack(anchor="w")
        else:
            b5, bw = self._group_buckets_map(group)
            head = tk.Frame(outer, bg=BG_DARK)
            head.pack(fill="x", pady=(0, 6))
            tk.Label(
                head,
                text=group.get("name", "Model Group"),
                bg=BG_DARK,
                fg=TEXT_PRIMARY,
                font=("Microsoft YaHei UI", 10, "bold"),
            ).pack(side="left")
            fetched_clock = format_local_clock((self.data or {}).get("fetchedAt", ""))
            if fetched_clock:
                tk.Label(
                    head,
                    text=f"  {fetched_clock}",
                    bg=BG_DARK,
                    fg=TEXT_MUTED,
                    font=("Segoe UI", 8),
                ).pack(side="right")

            for idx, (b, is_w) in enumerate([(b5, False), (bw, True)]):
                if not b:
                    continue
                row = tk.Frame(outer, bg=BG_CARD, padx=9, pady=6)
                row.pack(fill="x", pady=(0, 5 if idx == 0 else 0))

                top = tk.Frame(row, bg=BG_CARD)
                top.pack(fill="x")
                tk.Label(
                    top,
                    text=bucket_zh_name(b),
                    bg=BG_CARD,
                    fg=TEXT_SECONDARY,
                    font=("Microsoft YaHei UI", 9),
                ).pack(side="left")
                frac = b.get("remaining_fraction")
                tk.Label(
                    top,
                    text=f"  剩余 {format_pct(frac)}",
                    bg=BG_CARD,
                    fg=color_for_fraction(frac, is_weekly=is_w),
                    font=("Segoe UI", 10, "bold"),
                ).pack(side="right")

                reset_iso = b.get("reset_time") or ""
                if reset_iso:
                    cd_text = f"{format_countdown(reset_iso)}（{format_local_clock(reset_iso)}）"
                else:
                    cd_text = "当前满额（100%）"
                lbl_cd = tk.Label(
                    row,
                    text=cd_text,
                    bg=BG_CARD,
                    fg=TEXT_MUTED,
                    font=("Microsoft YaHei UI", 8),
                )
                lbl_cd.pack(anchor="w", pady=(2, 0))
                if reset_iso:
                    self.tooltip_widgets[id(lbl_cd)] = (lbl_cd, reset_iso)

            tk.Label(
                outer,
                text="左键点击查看全部模型 · 拖动可移动位置",
                bg=BG_DARK,
                fg=TEXT_MUTED,
                font=("Microsoft YaHei UI", 8),
            ).pack(anchor="w", pady=(6, 0))

        self._position_popup(tip, gap=10)

    def _hide_tooltip(self):
        if self.tooltip_win is not None:
            try:
                self.tooltip_win.destroy()
            except Exception:
                pass
            self.tooltip_win = None
            self.tooltip_widgets = {}

    def toggle_detail_popup(self):
        self._hide_tooltip()
        if self.detail_win is not None:
            self._close_detail_popup()
        else:
            self._open_detail_popup()

    def _close_detail_popup(self):
        if self.detail_win is not None:
            try:
                self.detail_win.destroy()
            except Exception:
                pass
            self.detail_win = None
            self.detail_countdown_labels = []
            self.detail_status_lbl = None
            self.detail_refresh_btn = None

    def _open_detail_popup(self):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", bool(self.state_cfg.get("topmost", True)))
        win.configure(bg=BORDER_STRONG)
        win.bind("<Escape>", lambda _e: self._close_detail_popup())
        self.detail_win = win
        self._rebuild_detail_contents()
        self._position_popup(win, gap=12)

    def _rebuild_detail_contents(self):
        win = self.detail_win
        if win is None:
            return
        for child in win.winfo_children():
            child.destroy()
        self.detail_countdown_labels = []

        panel = tk.Frame(win, bg=BG_DARK, padx=14, pady=12, width=390)
        panel.pack(padx=1, pady=1, fill="both", expand=True)

        header = tk.Frame(panel, bg=BG_DARK)
        header.pack(fill="x", pady=(0, 8))

        title_col = tk.Frame(header, bg=BG_DARK)
        title_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_col,
            text="模型额度监控 · Model Quota",
            bg=BG_DARK,
            fg=TEXT_PRIMARY,
            font=("Microsoft YaHei UI", 11, "bold"),
        ).pack(anchor="w")

        fetched_clock = format_local_clock((self.data or {}).get("fetchedAt", ""))
        status_txt = "正在读取..." if self.loading else (f"已更新 {fetched_clock}" if (self.data and self.data.get("ok")) else "读取异常")
        status_fg = COLOR_INFO if self.loading else (COLOR_OK if (self.data and self.data.get("ok")) else COLOR_DANGER)
        self.detail_status_lbl = tk.Label(
            title_col,
            text=f"● {status_txt}   (agy usage --json)",
            bg=BG_DARK,
            fg=status_fg,
            font=("Microsoft YaHei UI", 8),
        )
        self.detail_status_lbl.pack(anchor="w", pady=(1, 0))

        btn_row = tk.Frame(header, bg=BG_DARK)
        btn_row.pack(side="right", anchor="n")

        self.detail_refresh_btn = tk.Button(
            btn_row,
            text="刷新中" if self.loading else "↻ 刷新",
            command=self.trigger_refresh,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            activebackground=BORDER_STRONG,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            padx=9,
            pady=4,
            font=("Microsoft YaHei UI", 8, "bold"),
            cursor="hand2",
            state="disabled" if self.loading else "normal",
        )
        self.detail_refresh_btn.pack(side="left", padx=(0, 6))

        tk.Button(
            btn_row,
            text="✕",
            command=self._close_detail_popup,
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            activebackground=COLOR_DANGER,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            padx=7,
            pady=4,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        ).pack(side="left")

        tk.Frame(panel, bg=BORDER_SUBTLE, height=1).pack(fill="x", pady=(2, 10))

        if self.data and not self.data.get("ok"):
            err_box = tk.Frame(panel, bg="#2A161A", padx=10, pady=8, highlightbackground=COLOR_DANGER, highlightthickness=1)
            err_box.pack(fill="x", pady=(0, 10))
            tk.Label(
                err_box,
                text=f"读取失败：{self.data.get('error', '未知错误')}",
                bg="#2A161A",
                fg="#FCA5A5",
                wraplength=340,
                justify="left",
                font=("Microsoft YaHei UI", 8),
            ).pack(anchor="w")

        groups = (self.data or {}).get("groups") or []
        focus_group = self.state_cfg.get("focus_group", "Gemini Models")

        if not groups and self.loading:
            tk.Label(
                panel,
                text="正在通过官方 agy CLI 获取全部模型额度...",
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
                padx=16,
                pady=20,
                font=("Microsoft YaHei UI", 9),
            ).pack(fill="x", pady=(0, 8))

        for g in groups:
            gname = g.get("name", "Model Group")
            is_pinned = focus_group == gname
            card = tk.Frame(
                panel,
                bg=BG_CARD,
                padx=11,
                pady=9,
                highlightbackground=COLOR_OK if is_pinned else BORDER_SUBTLE,
                highlightthickness=1,
            )
            card.pack(fill="x", pady=(0, 9))

            ghead = tk.Frame(card, bg=BG_CARD)
            ghead.pack(fill="x")
            tk.Label(
                ghead,
                text=gname,
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=("Microsoft YaHei UI", 10, "bold"),
            ).pack(side="left")

            pin_btn = tk.Button(
                ghead,
                text="★ 圆环主显" if is_pinned else "设为主显",
                command=lambda n=gname: self._set_focus_group(n),
                bg="#133128" if is_pinned else BG_INNER,
                fg=COLOR_OK if is_pinned else TEXT_MUTED,
                activebackground=BORDER_STRONG,
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                bd=0,
                padx=7,
                pady=2,
                font=("Microsoft YaHei UI", 8),
                cursor="hand2",
            )
            pin_btn.pack(side="right")

            models = extract_models_list(g.get("description") or "")
            if models:
                tk.Label(
                    card,
                    text=" · ".join(models),
                    bg=BG_CARD,
                    fg=TEXT_MUTED,
                    wraplength=345,
                    justify="left",
                    font=("Segoe UI", 8),
                ).pack(anchor="w", pady=(3, 7))

            for b in g.get("buckets") or []:
                is_w = (b.get("window") or "").lower() == "weekly"
                frac = b.get("remaining_fraction")
                pct_val = max(0.0, min(1.0, float(frac))) if isinstance(frac, (int, float)) else 0.0
                bar_color = color_for_fraction(frac, is_weekly=is_w)

                brow = tk.Frame(card, bg=BG_INNER, padx=9, pady=7)
                brow.pack(fill="x", pady=(0, 6))

                btop = tk.Frame(brow, bg=BG_INNER)
                btop.pack(fill="x")
                tk.Label(
                    btop,
                    text=bucket_zh_name(b),
                    bg=BG_INNER,
                    fg=TEXT_PRIMARY,
                    font=("Microsoft YaHei UI", 9, "bold"),
                ).pack(side="left")
                tk.Label(
                    btop,
                    text=format_pct(frac),
                    bg=BG_INNER,
                    fg=bar_color,
                    font=("Segoe UI", 11, "bold"),
                ).pack(side="right")

                bar_w = 334
                bar_h = 8
                cv = tk.Canvas(brow, width=bar_w, height=bar_h, bg=BG_INNER, highlightthickness=0, bd=0)
                cv.pack(fill="x", pady=(5, 4))
                cv.create_rectangle(0, 0, bar_w, bar_h, fill=TRACK_COLOR, outline="")
                fill_w = max(2, int(bar_w * pct_val)) if pct_val > 0 else 0
                if fill_w > 0:
                    cv.create_rectangle(0, 0, fill_w, bar_h, fill=bar_color, outline="")

                reset_iso = b.get("reset_time") or ""
                if reset_iso:
                    cd_txt = f"{format_countdown(reset_iso)}（本地 {format_local_clock(reset_iso)}）"
                else:
                    cd_txt = "当前满额，尚未消耗本周期额度"
                cd_lbl = tk.Label(
                    brow,
                    text=cd_txt,
                    bg=BG_INNER,
                    fg=TEXT_SECONDARY if reset_iso else TEXT_MUTED,
                    font=("Microsoft YaHei UI", 8),
                )
                cd_lbl.pack(anchor="w")
                if reset_iso:
                    self.detail_countdown_labels.append((cd_lbl, reset_iso))

        footer = tk.Frame(panel, bg=BG_DARK)
        footer.pack(fill="x", pady=(2, 0))

        auto_min = int(self.state_cfg.get("auto_minutes", 5))
        tk.Label(
            footer,
            text="自动刷新：",
            bg=BG_DARK,
            fg=TEXT_MUTED,
            font=("Microsoft YaHei UI", 8),
        ).pack(side="left")

        for mins, lbl in [(0, "关"), (2, "2分"), (5, "5分"), (10, "10分")]:
            active = auto_min == mins
            tk.Button(
                footer,
                text=lbl,
                command=lambda m=mins: self._set_auto_minutes(m),
                bg=BORDER_STRONG if active else BG_CARD,
                fg=TEXT_PRIMARY if active else TEXT_MUTED,
                activebackground=BORDER_STRONG,
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                bd=0,
                padx=6,
                pady=2,
                font=("Microsoft YaHei UI", 8),
                cursor="hand2",
            ).pack(side="left", padx=(0, 4))

        tk.Button(
            footer,
            text="退出挂件",
            command=self.quit_app,
            bg=BG_DARK,
            fg=TEXT_MUTED,
            activebackground="#2A161A",
            activeforeground=COLOR_DANGER,
            relief="flat",
            bd=0,
            padx=6,
            pady=2,
            font=("Microsoft YaHei UI", 8),
            cursor="hand2",
        ).pack(side="right")

        self._position_popup(win, gap=12)

    def _set_auto_minutes(self, mins: int):
        self.state_cfg["auto_minutes"] = mins
        self._save_state()
        self._schedule_auto_refresh()
        if self.detail_win is not None:
            self._rebuild_detail_contents()

    def trigger_refresh(self):
        with self.fetch_lock:
            if self.fetching:
                return
            self.fetching = True
        self.loading = True
        self._redraw_orb()
        if self.detail_status_lbl is not None:
            try:
                self.detail_status_lbl.configure(text="● 正在读取...   (agy usage --json)", fg=COLOR_INFO)
                if self.detail_refresh_btn is not None:
                    self.detail_refresh_btn.configure(text="刷新中", state="disabled")
            except Exception:
                pass

        def worker():
            res = fetch_quota_sync()
            self.root.after(0, lambda: self._on_fetch_done(res))

        threading.Thread(target=worker, daemon=True).start()

    def _on_fetch_done(self, res: dict):
        with self.fetch_lock:
            self.fetching = False
        self.loading = False
        if not res.get("ok") and self.data and self.data.get("groups"):
            res["groups"] = self.data["groups"]
        self.data = res
        self._redraw_orb()
        if self.detail_win is not None:
            self._rebuild_detail_contents()
        if self.tooltip_win is not None:
            self._show_tooltip()

    def _schedule_tick(self):
        for lbl, iso in list(self.tooltip_widgets.values()):
            try:
                lbl.configure(text=f"{format_countdown(iso)}（{format_local_clock(iso)}）")
            except Exception:
                pass
        for lbl, iso in list(self.detail_countdown_labels):
            try:
                lbl.configure(text=f"{format_countdown(iso)}（本地 {format_local_clock(iso)}）")
            except Exception:
                pass
        self.root.after(1000, self._schedule_tick)

    def _schedule_auto_refresh(self):
        if hasattr(self, "_auto_after_id") and self._auto_after_id:
            try:
                self.root.after_cancel(self._auto_after_id)
            except Exception:
                pass
            self._auto_after_id = None
        mins = int(self.state_cfg.get("auto_minutes", 5))
        if mins > 0:
            self._auto_after_id = self.root.after(mins * 60 * 1000, self._on_auto_timer)

    def _on_auto_timer(self):
        self._auto_after_id = None
        self.trigger_refresh()
        self._schedule_auto_refresh()

    def quit_app(self):
        self._save_state()
        try:
            if LOCK_FILE.exists():
                LOCK_FILE.unlink()
        except Exception:
            pass
        self._hide_tooltip()
        self._close_detail_popup()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def terminate_existing_instance():
    try:
        if not LOCK_FILE.exists():
            return
        old_pid = int(LOCK_FILE.read_text(encoding="utf-8").strip())
        if old_pid <= 0 or old_pid == os.getpid():
            return
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/PID", str(old_pid), "/F"],
                capture_output=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        else:
            os.kill(old_pid, signal.SIGTERM)
    except Exception:
        pass


if __name__ == "__main__":
    if "--test-render" in sys.argv:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        out_png = STATE_DIR / "orb_preview.png"
        res = fetch_quota_sync()
        g = (res.get("groups") or [{}])[0]
        b5 = next((b for b in g.get("buckets") or [] if (b.get("window") or "") == "5h"), None)
        bw = next((b for b in g.get("buckets") or [] if (b.get("window") or "") == "weekly"), None)
        im = render_orb_image(
            b5.get("remaining_fraction") if b5 else None,
            bw.get("remaining_fraction") if bw else None,
            "Gemini",
            loading=False,
            error=not res.get("ok"),
        )
        im.save(out_png)
        print(json.dumps({"ok": res.get("ok"), "groups": len(res.get("groups") or []), "preview": str(out_png)}, ensure_ascii=False))
        sys.exit(0)

    terminate_existing_instance()
    QuotaFloatingWidget().run()
