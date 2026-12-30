import json
import os
import threading
import time

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib, Gio, Gdk

from . import devices as devices_mod
from . import writer
from . import iso_mode

MODE_DD = 0
MODE_ISO = 1

MONO = "'JetBrains Mono', 'Fira Code', monospace"

CSS = f"""

window.mufus {{
  --m-bg: #f4f5fa;
  --m-card: #ffffff;
  --m-border: #e6e8f0;
  --m-text: #0f172a;
  --m-muted: #64748b;
  --m-faint: #94a3b8;
  --m-accent: #5b5bf7;
  --m-accent-text: #4f46e5;
  --m-soft: #fafbff;
  --m-soft-hover: #f2f2ff;
  --m-dash: #c9cde0;
  --m-dash2: #dfe2ec;
  --m-chip: #eef0ff;
  --m-row-hover: #f8f9fd;
  --m-row-sel: #f3f3ff;
  --m-seg: #eef0f6;
  --m-seg-on: #ffffff;
  --m-trough: #e8eaf3;
  --m-log-bg: #f7f8fc;
  --m-log-text: #334155;
  --m-disabled-bg: #e6e8f0;
  --m-disabled-fg: #a3acbf;
  --m-shadow: rgba(15, 23, 42, 0.05);
  --m-shadow-sm: rgba(15, 23, 42, 0.04);
  --m-shadow-seg: rgba(15, 23, 42, 0.12);
}}

window.mufus.dark {{
  --accent-bg-color: #6d6dfa;
  --accent-color: #a5a8ff;
  --m-bg: #0b0d14;
  --m-card: #131722;
  --m-border: #232838;
  --m-text: #e6e9f2;
  --m-muted: #8b93a7;
  --m-faint: #5d6478;
  --m-accent: #7c7cff;
  --m-accent-text: #a5a8ff;
  --m-soft: #10131c;
  --m-soft-hover: #181b33;
  --m-dash: #2e3447;
  --m-dash2: #262b3b;
  --m-chip: rgba(124, 124, 255, 0.15);
  --m-row-hover: #181c28;
  --m-row-sel: #1a1d38;
  --m-seg: #0d1018;
  --m-seg-on: #232839;
  --m-trough: #20263a;
  --m-log-bg: #0d1018;
  --m-log-text: #b8c0d4;
  --m-disabled-bg: #1a1e2c;
  --m-disabled-fg: #4d5468;
  --m-shadow: rgba(0, 0, 0, 0.35);
  --m-shadow-sm: rgba(0, 0, 0, 0.25);
  --m-shadow-seg: rgba(0, 0, 0, 0.5);
}}

:root {{
  --accent-bg-color: #5b5bf7;
  --accent-color: #4f46e5;
}}

.mufus-bg {{ background-color: var(--m-bg); }}
.mufus-bg headerbar {{ background: transparent; box-shadow: none; }}

.wordmark {{
  font-family: {MONO};
  font-size: 30px;
  font-weight: 800;
  letter-spacing: 10px;
  color: var(--m-text);
}}
.eyebrow {{
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 2.5px;
  color: var(--m-faint);
}}
.step-num {{
  font-family: {MONO};
  font-size: 11px;
  font-weight: 700;
  color: var(--m-accent);
}}
.muted {{ color: var(--m-muted); }}
.mono {{ font-family: {MONO}; }}

.card {{
  background-color: var(--m-card);
  border: 1px solid var(--m-border);
  border-radius: 18px;
  padding: 16px;
  box-shadow: 0 1px 2px var(--m-shadow-sm), 0 10px 30px var(--m-shadow);
}}

.dropzone {{
  border: 1.5px dashed var(--m-dash);
  border-radius: 14px;
  padding: 22px 12px;
  background-color: var(--m-soft);
  transition: all 150ms ease;
}}
.dropzone:hover, .dropzone.drag-hover {{
  border-color: var(--m-accent);
  background-color: var(--m-soft-hover);
}}
.dropzone image {{ color: var(--m-accent); }}

.file-icon {{
  background-image: linear-gradient(135deg, #5b5bf7, #22c3e6);
  border-radius: 12px;
  min-width: 44px;
  min-height: 44px;
  color: white;
}}
.file-name {{ font-weight: 700; color: var(--m-text); }}

.chip {{
  font-family: {MONO};
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1px;
  padding: 2px 8px;
  border-radius: 99px;
  background-color: var(--m-chip);
  color: var(--m-accent-text);
}}

list.devlist {{ background: transparent; }}
list.devlist row {{
  border: 1px solid var(--m-border);
  border-radius: 12px;
  padding: 10px 12px;
  margin-bottom: 6px;
  background-color: var(--m-card);
  transition: all 120ms ease;
}}
list.devlist row:hover {{ background-color: var(--m-row-hover); }}
list.devlist row:selected {{
  border-color: var(--m-accent);
  background-color: var(--m-row-sel);
  color: inherit;
}}
list.devlist row .dev-check {{ color: transparent; }}
list.devlist row:selected .dev-check {{ color: var(--m-accent); }}
list.devlist row image.dev-icon {{ color: var(--m-muted); }}
list.devlist row:selected image.dev-icon {{ color: var(--m-accent); }}

.empty-dev {{
  border: 1.5px dashed var(--m-dash2);
  border-radius: 12px;
  padding: 16px;
}}

.seg {{
  background-color: var(--m-seg);
  border-radius: 12px;
  padding: 4px;
}}
.seg button {{
  background: transparent;
  border-radius: 9px;
  min-height: 34px;
  font-weight: 600;
  color: var(--m-muted);
  box-shadow: none;
}}
.seg button:checked {{
  background-color: var(--m-seg-on);
  color: var(--m-accent-text);
  box-shadow: 0 1px 3px var(--m-shadow-seg);
}}

.opt-entry {{ font-family: {MONO}; }}

.flash-btn {{
  background-image: linear-gradient(90deg, #5b5bf7, #22b8e6);
  color: white;
  border-radius: 14px;
  min-height: 54px;
  font-family: {MONO};
  font-weight: 800;
  letter-spacing: 6px;
  box-shadow: 0 10px 26px rgba(91, 91, 247, 0.28);
  transition: all 150ms ease;
}}
.flash-btn:hover {{
  background-image: linear-gradient(90deg, #6b6bff, #34c8f0);
  box-shadow: 0 12px 30px rgba(91, 91, 247, 0.36);
}}
.flash-btn:disabled {{
  background-image: none;
  background-color: var(--m-disabled-bg);
  color: var(--m-disabled-fg);
  box-shadow: none;
}}

.stage {{
  font-family: {MONO};
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 3px;
  color: var(--m-accent);
}}
.big-pct {{
  font-family: {MONO};
  font-size: 64px;
  font-weight: 200;
  color: var(--m-text);
}}
.pct-sign {{
  font-family: {MONO};
  font-size: 24px;
  font-weight: 300;
  color: var(--m-faint);
}}

progressbar.neon trough {{
  min-height: 8px;
  border-radius: 99px;
  background-color: var(--m-trough);
}}
progressbar.neon progress {{
  min-height: 8px;
  border-radius: 99px;
  background-image: linear-gradient(90deg, #5b5bf7, #22d3ee);
}}

.stat-value {{
  font-family: {MONO};
  font-size: 15px;
  font-weight: 600;
  color: var(--m-text);
}}

.logview, .logview text {{
  background-color: var(--m-log-bg);
  color: var(--m-log-text);
  font-family: {MONO};
  font-size: 11px;
}}
.logframe {{
  border: 1px solid var(--m-border);
  border-radius: 12px;
}}

.badge {{
  border-radius: 99px;
  min-width: 92px;
  min-height: 92px;
  color: white;
}}
.badge.ok {{
  background-image: linear-gradient(135deg, #5b5bf7, #22d3ee);
  box-shadow: 0 14px 36px rgba(91, 91, 247, 0.32);
}}
.badge.err {{
  background-image: linear-gradient(135deg, #ef4444, #f97316);
  box-shadow: 0 14px 36px rgba(239, 68, 68, 0.28);
}}
.badge image {{ color: white; -gtk-icon-palette: warning white, error white, success white; }}
.dark .flash-btn {{ box-shadow: 0 10px 30px rgba(124, 124, 255, 0.30); }}
.done-title {{ font-size: 22px; font-weight: 800; color: var(--m-text); }}
"""


def human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000:
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1000
    return f"{n:.1f} TB"


def human_time(seconds: float) -> str:
    seconds = int(max(0, seconds))
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def looks_hybrid(path: str) -> bool:
    """True if the image carries an MBR boot signature (hybrid ISO / raw .img).

    Hybrid Linux ISOs and raw disk images can be cloned directly (DD mode);
    Windows-style ISOs have an empty system area and need ISO mode.
    """
    if path.lower().endswith(".img"):
        return True
    try:
        with open(path, "rb") as f:
            f.seek(510)
            return f.read(2) == b"\x55\xaa"
    except OSError:
        return True


SETTINGS_PATH = os.path.join(GLib.get_user_config_dir(), "mufus", "settings.json")


def load_settings() -> dict:
    try:
        with open(SETTINGS_PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_settings(data: dict) -> None:
    try:
        os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
        with open(SETTINGS_PATH, "w") as f:
            json.dump(data, f)
    except OSError:
        pass


def eyebrow(text: str) -> Gtk.Label:
    lbl = Gtk.Label(label=text.upper(), xalign=0)
    lbl.add_css_class("eyebrow")
    return lbl


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="MUFUS", default_width=520, default_height=780)

        self.image_path: str | None = None
        self.device_list: list[devices_mod.Device] = []
        self._device_sig: tuple = ()
        self.busy = False
        self.log_views: list[Gtk.TextView] = []
        self.log_buffer = Gtk.TextBuffer()
        self._pulse_id = 0
        self._stage = ""
        self._speed = 0.0
        self._last_sample: tuple[float, int] | None = None

        self.toolbar_view = Adw.ToolbarView()
        self.toolbar_view.add_css_class("mufus-bg")
        header = Adw.HeaderBar()
        header.set_title_widget(Gtk.Box())
        about_btn = Gtk.Button(icon_name="help-about-symbolic")
        about_btn.add_css_class("flat")
        about_btn.set_tooltip_text("About MUFUS")
        about_btn.connect("clicked", self.on_about_clicked)
        header.pack_end(about_btn)
        self.theme_btn = Gtk.Button()
        self.theme_btn.add_css_class("flat")
        self.theme_btn.connect("clicked", self.on_theme_clicked)
        header.pack_end(self.theme_btn)
        self.add_css_class("mufus")
        self.settings = load_settings()
        self.apply_theme(self.settings.get("theme") == "dark")
        self.toolbar_view.add_top_bar(header)

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                               transition_duration=220)
        self.stack.add_named(self._build_setup_page(), "setup")
        self.stack.add_named(self._build_progress_page(), "progress")
        self.stack.add_named(self._build_done_page(), "done")

        self.toast_overlay = Adw.ToastOverlay()
        self.toast_overlay.set_child(self.stack)
        self.toolbar_view.set_content(self.toast_overlay)
        self.set_content(self.toolbar_view)

        self.refresh_devices(force=True)
        self.update_ready_state()
        GLib.timeout_add_seconds(2, self._poll_devices)

    # ================= layout =================

    def _page(self, child: Gtk.Widget, center: bool = False) -> Gtk.Widget:
        if center:
            child.set_valign(Gtk.Align.CENTER)
        clamp = Adw.Clamp(maximum_size=480, tightening_threshold=400)
        clamp.set_child(child)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        sw.set_child(clamp)
        return sw

    def _card(self, step: str, title: str) -> tuple[Gtk.Box, Gtk.Box]:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        card.add_css_class("card")
        head = Gtk.Box(spacing=8)
        num = Gtk.Label(label=step)
        num.add_css_class("step-num")
        head.append(num)
        head.append(eyebrow(title))
        card.append(head)
        return card, head

    @staticmethod
    def _caption(text: str = "", mono: bool = False, **kw) -> Gtk.Label:
        lbl = Gtk.Label(label=text, **kw)
        lbl.add_css_class("muted")
        lbl.add_css_class("caption")
        if mono:
            lbl.add_css_class("mono")
        return lbl

    def _build_setup_page(self) -> Gtk.Widget:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                       margin_top=4, margin_bottom=24, margin_start=20, margin_end=20)

        # Hero
        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, margin_bottom=8)
        wm = Gtk.Label(label="MUFUS", xalign=0)
        wm.add_css_class("wordmark")
        hero.append(wm)
        hero.append(eyebrow("Bootable USB writer · not Rufus"))
        root.append(hero)

        # 01 Source
        src_card, _ = self._card("01", "Source image")
        self.src_stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                                   vhomogeneous=False, interpolate_size=True)

        drop = Gtk.Button()
        drop.add_css_class("flat")
        drop.add_css_class("dropzone")
        self.dropzone = drop
        dz = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        dz.append(Gtk.Image(icon_name="document-open-symbolic", pixel_size=28))
        dz_t = Gtk.Label(label="Drop an ISO or IMG here")
        dz_t.add_css_class("file-name")
        dz.append(dz_t)
        dz.append(self._caption("or click to browse"))
        drop.set_child(dz)
        drop.connect("clicked", self.on_browse_clicked)
        self.src_stack.add_named(drop, "empty")

        filled = Gtk.Box(spacing=12)
        icon_box = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        icon_box.add_css_class("file-icon")
        icon_box.append(Gtk.Image(icon_name="media-optical-symbolic", pixel_size=22,
                                  hexpand=True, halign=Gtk.Align.CENTER,
                                  valign=Gtk.Align.CENTER))
        filled.append(icon_box)
        info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True,
                       valign=Gtk.Align.CENTER)
        self.file_name_lbl = Gtk.Label(xalign=0, ellipsize=3)  # Pango.EllipsizeMode.END
        self.file_name_lbl.add_css_class("file-name")
        info.append(self.file_name_lbl)
        meta = Gtk.Box(spacing=8)
        self.file_size_lbl = self._caption(mono=True, xalign=0)
        meta.append(self.file_size_lbl)
        self.file_kind_chip = Gtk.Label()
        self.file_kind_chip.add_css_class("chip")
        meta.append(self.file_kind_chip)
        info.append(meta)
        filled.append(info)
        change = Gtk.Button(icon_name="document-edit-symbolic", valign=Gtk.Align.CENTER)
        change.add_css_class("flat")
        change.add_css_class("circular")
        change.set_tooltip_text("Choose another image")
        change.connect("clicked", self.on_browse_clicked)
        filled.append(change)
        self.src_stack.add_named(filled, "filled")
        src_card.append(self.src_stack)
        root.append(src_card)

        # Drag and drop anywhere on the window
        target = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
        target.connect("drop", self.on_drop)
        target.connect("enter", self._on_drag_enter)
        target.connect("leave", lambda *_: self.dropzone.remove_css_class("drag-hover"))
        self.add_controller(target)

        # 02 Target
        dev_card, dev_head = self._card("02", "Target drive")
        dev_head.append(Gtk.Box(hexpand=True))
        refresh = Gtk.Button(icon_name="view-refresh-symbolic")
        refresh.add_css_class("flat")
        refresh.add_css_class("circular")
        refresh.set_tooltip_text("Rescan drives")
        refresh.connect("clicked", lambda *_: self.refresh_devices(force=True))
        dev_head.append(refresh)

        self.dev_stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                                   vhomogeneous=False, interpolate_size=True)
        empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        empty.add_css_class("empty-dev")
        e1 = Gtk.Label(label="No USB drive detected")
        e1.add_css_class("file-name")
        empty.append(e1)
        empty.append(self._caption("Plug one in and it will show up here automatically"))
        self.dev_stack.add_named(empty, "empty")

        self.dev_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.dev_list.add_css_class("devlist")
        self.dev_list.connect("row-selected", lambda *_: self.update_ready_state())
        self.dev_stack.add_named(self.dev_list, "list")
        dev_card.append(self.dev_stack)
        root.append(dev_card)

        # 03 Mode
        mode_card, _ = self._card("03", "Write mode")
        seg = Gtk.Box(spacing=4, homogeneous=True)
        seg.add_css_class("seg")
        self.btn_dd = Gtk.ToggleButton(label="DD · Clone", active=True)
        self.btn_iso = Gtk.ToggleButton(label="ISO · Extract", group=self.btn_dd)
        self.btn_dd.connect("toggled", self.on_mode_changed)
        seg.append(self.btn_dd)
        seg.append(self.btn_iso)
        mode_card.append(seg)
        self.mode_hint = self._caption(xalign=0, wrap=True)
        mode_card.append(self.mode_hint)

        self.verify_box = Gtk.Box(spacing=12)
        vb = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
        vt = Gtk.Label(label="Verify after writing", xalign=0)
        vt.add_css_class("heading")
        vb.append(vt)
        vb.append(self._caption("Re-reads the drive and compares sha256", xalign=0))
        self.verify_box.append(vb)
        self.verify_switch = Gtk.Switch(active=True, valign=Gtk.Align.CENTER)
        self.verify_box.append(self.verify_switch)
        mode_card.append(self.verify_box)

        self.label_box = Gtk.Box(spacing=12)
        lt = Gtk.Label(label="Volume label", xalign=0, hexpand=True)
        lt.add_css_class("heading")
        self.label_box.append(lt)
        self.label_entry = Gtk.Entry(text="USB", max_length=11, width_chars=12,
                                     valign=Gtk.Align.CENTER)
        self.label_entry.add_css_class("opt-entry")
        self.label_box.append(self.label_entry)
        mode_card.append(self.label_box)
        root.append(mode_card)

        # Flash
        self.write_btn = Gtk.Button(label="FLASH", margin_top=6)
        self.write_btn.add_css_class("flash-btn")
        self.write_btn.connect("clicked", self.on_write_clicked)
        root.append(self.write_btn)
        self.ready_hint = self._caption()
        root.append(self.ready_hint)

        self.on_mode_changed()
        return self._page(root)

    def _build_progress_page(self) -> Gtk.Widget:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18,
                       margin_top=24, margin_bottom=24, margin_start=20, margin_end=20)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        card.add_css_class("card")

        self.stage_lbl = Gtk.Label(label="PREPARING", xalign=0)
        self.stage_lbl.add_css_class("stage")
        card.append(self.stage_lbl)

        pct_row = Gtk.Box(spacing=4)
        self.pct_lbl = Gtk.Label(label="0", xalign=0)
        self.pct_lbl.add_css_class("big-pct")
        pct_row.append(self.pct_lbl)
        sign = Gtk.Label(label="%", valign=Gtk.Align.END, margin_bottom=14)
        sign.add_css_class("pct-sign")
        pct_row.append(sign)
        card.append(pct_row)

        self.progress = Gtk.ProgressBar()
        self.progress.add_css_class("neon")
        card.append(self.progress)

        stats = Gtk.Box(homogeneous=True, spacing=12, margin_top=4)
        self.stat_done = self._stat(stats, "Processed")
        self.stat_speed = self._stat(stats, "Speed")
        self.stat_eta = self._stat(stats, "Remaining")
        card.append(stats)
        root.append(card)

        self.route_lbl = self._caption(mono=True, xalign=0, wrap=True)
        root.append(self.route_lbl)

        root.append(self._log_expander())
        return self._page(root, center=True)

    def _stat(self, parent: Gtk.Box, title: str) -> Gtk.Label:
        b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        b.append(eyebrow(title))
        v = Gtk.Label(label="—", xalign=0)
        v.add_css_class("stat-value")
        b.append(v)
        parent.append(b)
        return v

    def _log_expander(self) -> Gtk.Widget:
        exp = Gtk.Expander()
        exp.set_label_widget(eyebrow("Details"))
        sw = Gtk.ScrolledWindow(min_content_height=150, margin_top=8)
        sw.add_css_class("logframe")
        view = Gtk.TextView(buffer=self.log_buffer, editable=False, cursor_visible=False,
                            wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=10, bottom_margin=10,
                            left_margin=12, right_margin=12)
        view.add_css_class("logview")
        sw.set_child(view)
        exp.set_child(sw)
        self.log_views.append(view)
        return exp

    def _build_done_page(self) -> Gtk.Widget:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                       margin_top=24, margin_bottom=24, margin_start=20, margin_end=20)

        self.badge = Gtk.Box(halign=Gtk.Align.CENTER)
        self.badge.add_css_class("badge")
        self.badge_icon = Gtk.Image(icon_name="object-select-symbolic", pixel_size=42,
                                    hexpand=True, halign=Gtk.Align.CENTER,
                                    valign=Gtk.Align.CENTER)
        self.badge.append(self.badge_icon)
        root.append(self.badge)

        self.done_title = Gtk.Label(margin_top=14)
        self.done_title.add_css_class("done-title")
        root.append(self.done_title)
        self.done_sub = Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER)
        self.done_sub.add_css_class("muted")
        root.append(self.done_sub)

        again = Gtk.Button(label="FLASH ANOTHER", margin_top=18)
        self.again_btn = again
        again.add_css_class("flash-btn")
        again.connect("clicked", self.on_flash_another)
        root.append(again)

        root.append(self._log_expander())
        return self._page(root, center=True)

    # ================= helpers =================

    def on_about_clicked(self, _btn) -> None:
        about = Adw.AboutDialog.new()
        about.set_application_name("MUFUS")
        about.set_application_icon("drive-removable-media")
        about.set_developer_name("MUFUS")
        about.set_version("0.2")
        about.set_comments("MUFUS is not Rufus.\n\nNative Linux bootable USB creator: "
                           "direct clone (DD mode) or extract/rebuild for "
                           "Windows installers (ISO mode, UEFI boot).")
        about.set_license_type(Gtk.License.MIT_X11)
        about.present(self)

    def apply_theme(self, dark: bool) -> None:
        self.dark = dark
        Adw.StyleManager.get_default().set_color_scheme(
            Adw.ColorScheme.FORCE_DARK if dark else Adw.ColorScheme.FORCE_LIGHT)
        if dark:
            self.add_css_class("dark")
        else:
            self.remove_css_class("dark")
        self.theme_btn.set_icon_name("weather-clear-symbolic" if dark
                                     else "weather-clear-night-symbolic")
        self.theme_btn.set_tooltip_text("Switch to light mode" if dark
                                        else "Switch to dark mode")

    def on_theme_clicked(self, _btn) -> None:
        self.apply_theme(not self.dark)
        self.settings["theme"] = "dark" if self.dark else "light"
        save_settings(self.settings)

    def notify_done(self, message: str, is_error: bool = False) -> None:
        notif = Gio.Notification.new("MUFUS")
        notif.set_body(message)
        notif.set_priority(Gio.NotificationPriority.URGENT if is_error
                           else Gio.NotificationPriority.NORMAL)
        self.get_application().send_notification("mufus-job", notif)

    def toast(self, message: str) -> None:
        self.toast_overlay.add_toast(Adw.Toast.new(message))

    def log(self, text: str) -> None:
        self.log_buffer.insert(self.log_buffer.get_end_iter(), text + "\n")
        mark = self.log_buffer.create_mark(None, self.log_buffer.get_end_iter(), False)
        for view in self.log_views:
            view.scroll_to_mark(mark, 0.0, False, 0, 0)
        self.log_buffer.delete_mark(mark)

    # ---------- devices ----------

    def _poll_devices(self) -> bool:
        if not self.busy and self.stack.get_visible_child_name() == "setup":
            self.refresh_devices()
        return True

    def refresh_devices(self, force: bool = False) -> None:
        try:
            devs = devices_mod.list_removable_devices()
        except Exception:
            devs = []
        sig = tuple((d.path, d.size_bytes, d.model) for d in devs)
        if sig == self._device_sig and not force:
            return
        prev = self.selected_device_obj()
        prev_path = prev.path if prev else None
        self._device_sig = sig
        self.device_list = devs

        while (row := self.dev_list.get_row_at_index(0)) is not None:
            self.dev_list.remove(row)
        for d in devs:
            self.dev_list.append(self._device_row(d))

        self.dev_stack.set_visible_child_name("list" if devs else "empty")
        idx = next((i for i, d in enumerate(devs) if d.path == prev_path), None)
        if idx is None and len(devs) == 1:
            idx = 0
        if idx is not None:
            self.dev_list.select_row(self.dev_list.get_row_at_index(idx))
        self.update_ready_state()

    def _device_row(self, d: devices_mod.Device) -> Gtk.ListBoxRow:
        row = Gtk.ListBoxRow()
        box = Gtk.Box(spacing=12)
        icon = Gtk.Image(icon_name="drive-removable-media-symbolic", pixel_size=22)
        icon.add_css_class("dev-icon")
        box.append(icon)
        info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, hexpand=True)
        name = Gtk.Label(label=d.model or "USB drive", xalign=0, ellipsize=3)
        name.add_css_class("file-name")
        info.append(name)
        info.append(self._caption(f"{d.path}  ·  {human_size(d.size_bytes)}",
                                  mono=True, xalign=0))
        box.append(info)
        check = Gtk.Image(icon_name="object-select-symbolic", pixel_size=16)
        check.add_css_class("dev-check")
        box.append(check)
        row.set_child(box)
        return row

    def selected_device_obj(self) -> devices_mod.Device | None:
        row = self.dev_list.get_selected_row()
        if row is None:
            return None
        idx = row.get_index()
        return self.device_list[idx] if 0 <= idx < len(self.device_list) else None

    # ---------- image ----------

    def on_browse_clicked(self, _btn) -> None:
        dialog = Gtk.FileDialog(title="Select an ISO or IMG image")
        filt = Gtk.FileFilter()
        filt.set_name("Disk images (*.iso, *.img)")
        for pat in ("*.iso", "*.ISO", "*.img", "*.IMG"):
            filt.add_pattern(pat)
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(filt)
        dialog.set_filters(filters)
        dialog.set_default_filter(filt)

        def done(dlg, res):
            try:
                gfile = dlg.open_finish(res)
            except GLib.Error:
                return
            if gfile and gfile.get_path():
                self.set_image(gfile.get_path())
        dialog.open(self, None, done)

    def _on_drag_enter(self, *_args):
        self.dropzone.add_css_class("drag-hover")
        return Gdk.DragAction.COPY

    def on_drop(self, _target, value, _x, _y) -> bool:
        self.dropzone.remove_css_class("drag-hover")
        path = value.get_path() if value else None
        if not path or not os.path.isfile(path):
            return False
        if not path.lower().endswith((".iso", ".img")):
            self.toast("Only .iso and .img files are supported")
            return False
        self.set_image(path)
        return True

    def set_image(self, path: str) -> None:
        if self.busy:
            return
        self.image_path = path
        self.file_name_lbl.set_label(os.path.basename(path))
        self.file_name_lbl.set_tooltip_text(path)
        self.file_size_lbl.set_label(human_size(os.path.getsize(path)))
        hybrid = looks_hybrid(path)
        self.file_kind_chip.set_label("HYBRID" if hybrid else "NON-HYBRID")
        self.file_kind_chip.set_tooltip_text(
            "Bootable as-is: DD mode recommended" if hybrid
            else "No boot sector (e.g. Windows installer): ISO mode recommended")
        (self.btn_dd if hybrid else self.btn_iso).set_active(True)
        base = os.path.splitext(os.path.basename(path))[0]
        self.label_entry.set_text(iso_mode.sanitize_fat_label(base))
        self.src_stack.set_visible_child_name("filled")
        self.update_ready_state()

    # ---------- mode / readiness ----------

    def current_mode(self) -> int:
        return MODE_DD if self.btn_dd.get_active() else MODE_ISO

    def on_mode_changed(self, *_args) -> None:
        iso = self.current_mode() == MODE_ISO
        self.mode_hint.set_label(
            "Extracts the ISO onto a fresh FAT32 partition. For Windows installers. "
            "Boots on UEFI only." if iso else
            "Byte-for-byte clone of the image. For hybrid ISOs such as most Linux distros.")
        self.label_box.set_visible(iso)
        self.verify_box.set_visible(not iso)
        self.update_ready_state()

    def update_ready_state(self) -> None:
        if not hasattr(self, "ready_hint"):
            return
        dev = self.selected_device_obj()
        ready = False
        if not self.image_path:
            hint = "Choose an image to continue"
        elif dev is None:
            hint = "Select a target drive"
        elif (self.current_mode() == MODE_DD
              and os.path.getsize(self.image_path) > dev.size_bytes):
            hint = "Image is larger than the selected drive"
        else:
            hint = f"Everything on {dev.path} will be erased"
            ready = True
        self.ready_hint.set_label(hint)
        self.write_btn.set_sensitive(ready)

    # ================= write flow =================

    def on_write_clicked(self, _btn) -> None:
        device = self.selected_device_obj()
        if not self.image_path or device is None:
            return
        mode = self.current_mode()
        image_size = os.path.getsize(self.image_path)
        if mode == MODE_DD and image_size > device.size_bytes:
            return
        self.confirm_and_write(device, image_size, mode)

    def confirm_and_write(self, device: devices_mod.Device, image_size: int, mode: int) -> None:
        dialog = Adw.AlertDialog.new(
            f"Erase {device.model or device.path}?",
            f"{os.path.basename(self.image_path)}\n→ {device.path} "
            f"({human_size(device.size_bytes)})"
            "\n\nAll data on this drive will be permanently lost.",
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("write", "Erase & Flash")
        dialog.set_response_appearance("write", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")

        def on_response(_d, response):
            if response != "write":
                return
            if mode == MODE_DD:
                self.start_dd_write_thread(device, image_size)
            else:
                self.start_iso_write_thread(device)
        dialog.connect("response", on_response)
        dialog.present(self)

    def begin_job(self, device: devices_mod.Device) -> None:
        self.busy = True
        self.log_buffer.set_text("")
        self.route_lbl.set_label(f"{os.path.basename(self.image_path)}  →  "
                                 f"{device.path}  ({device.model or 'USB'})")
        self.set_stage("Preparing")
        self.progress.set_fraction(0)
        self.pct_lbl.set_label("0")
        for s in (self.stat_done, self.stat_speed, self.stat_eta):
            s.set_label("—")
        self.stack.set_visible_child_name("progress")

    def set_stage(self, stage: str, indeterminate: bool = False) -> None:
        self._stage = stage
        self._speed = 0.0
        self._last_sample = None
        self.stage_lbl.set_label(stage.upper())
        self._stop_pulse()
        if indeterminate:
            self.pct_lbl.set_label("··")
            self.stat_speed.set_label("—")
            self.stat_eta.set_label("—")
            self._pulse_id = GLib.timeout_add(90, self._pulse)

    def _pulse(self) -> bool:
        self.progress.pulse()
        return True

    def _stop_pulse(self) -> None:
        if self._pulse_id:
            GLib.source_remove(self._pulse_id)
            self._pulse_id = 0

    def update_progress(self, p: "writer.Progress", stage: str) -> None:
        if stage != self._stage:
            self.set_stage(stage)
        files = stage == "Copying files"
        frac = p.fraction
        self.progress.set_fraction(frac)
        self.pct_lbl.set_label(f"{frac * 100:.0f}")
        self.stat_done.set_label(f"{p.done} / {p.total} files" if files else
                                 f"{p.done / 1e9:.1f} / {human_size(p.total)}")
        now = time.monotonic()
        if self._last_sample is None:
            self._last_sample = (now, p.done)
        else:
            t0, d0 = self._last_sample
            dt = now - t0
            if dt >= 0.5:
                inst = (p.done - d0) / dt
                self._speed = inst if self._speed == 0 else 0.7 * self._speed + 0.3 * inst
                self._last_sample = (now, p.done)
        if self._speed > 0:
            self.stat_speed.set_label(f"{self._speed:.0f} files/s" if files
                                      else f"{human_size(self._speed)}/s")
            self.stat_eta.set_label(human_time((p.total - p.done) / self._speed))

    def finish_job(self, ok: bool, title: str, message: str) -> None:
        self.busy = False
        self._stop_pulse()
        self.badge.remove_css_class("ok")
        self.badge.remove_css_class("err")
        self.badge.add_css_class("ok" if ok else "err")
        self.badge_icon.set_from_icon_name("object-select-symbolic" if ok
                                           else "dialog-warning-symbolic")
        self.again_btn.set_label("FLASH ANOTHER" if ok else "TRY AGAIN")
        self.done_title.set_label(title)
        self.done_sub.set_label(message)
        self.stack.set_visible_child_name("done")
        self.notify_done(message, not ok)

    def on_flash_another(self, _btn) -> None:
        self.stack.set_visible_child_name("setup")
        self.refresh_devices(force=True)

    def start_dd_write_thread(self, device: devices_mod.Device, image_size: int) -> None:
        self.begin_job(device)
        do_verify = self.verify_switch.get_active()
        image_path = self.image_path
        ui = GLib.idle_add

        def worker():
            try:
                expected_sha = None
                if do_verify:
                    expected_sha = writer.sha256_file(
                        image_path,
                        progress_cb=lambda p: ui(self.update_progress, p, "Hashing image"),
                    )

                ui(self.set_stage, "Unmounting", True)
                writer.unmount_partitions(device, log_cb=lambda m: ui(self.log, m))

                writer.write_image(
                    image_path, device.path,
                    progress_cb=lambda p: ui(self.update_progress, p, "Writing"),
                    log_cb=lambda m: ui(self.log, m),
                )

                if do_verify:
                    ui(self.set_stage, "Verifying", True)
                    ok = writer.verify_device(
                        device.path, image_size, expected_sha,
                        log_cb=lambda m: ui(self.log, m),
                    )
                    if ok:
                        ui(self.finish_job, True, "Flashed & verified",
                           "Your USB drive is ready to boot.")
                    else:
                        ui(self.finish_job, False, "Verification failed",
                           "The data on the drive doesn't match the image. "
                           "The USB may be damaged.")
                else:
                    ui(self.finish_job, True, "Flashed", "Your USB drive is ready to boot.")
            except writer.WriterError as e:
                ui(self.log, f"ERROR: {e}")
                ui(self.finish_job, False, "Write failed", str(e))

        threading.Thread(target=worker, daemon=True).start()

    def start_iso_write_thread(self, device: devices_mod.Device) -> None:
        self.begin_job(device)
        image_path = self.image_path
        label = self.label_entry.get_text() or "USB"
        ui = GLib.idle_add

        def worker():
            try:
                ui(self.set_stage, "Partitioning & extracting", True)
                iso_mode.write_iso_image(
                    image_path, device.path, label,
                    progress_cb=lambda p: ui(self.update_progress, p, "Copying files"),
                    log_cb=lambda m: ui(self.log, m),
                )
                ui(self.finish_job, True, "UEFI drive ready",
                   "Boot it from your firmware's boot menu (UEFI).")
            except writer.WriterError as e:
                ui(self.log, f"ERROR: {e}")
                ui(self.finish_job, False, "Write failed", str(e))

        threading.Thread(target=worker, daemon=True).start()


class MufusApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="io.github.mufus.Mufus")

    def do_startup(self):
        Adw.Application.do_startup(self)
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = MainWindow(self)
        win.present()


def main():
    app = MufusApp()
    app.run()


if __name__ == "__main__":
    main()
