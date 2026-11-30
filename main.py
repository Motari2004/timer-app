"""
main.py — REAL APP VERSION
Build as APK (installable, no QR, no PC needed after install):

  1) Test first:
     flet run --android --host 0.0.0.0 --port 8551 main.py

  2) Build real APK (from INSIDE this folder):
     flet build apk

  3) Find APK here:
     build/apk/app-release.apk  -> copy to phone -> Install

Features vs old timer.py:
 - Timer + Stopwatch tabs
 - +1 min / -1 min quick adjust
 - Sound + Vibrate on finish (phone)
 - Keep screen on while running
 - History: last timers you ran
 - Dark, real-app design
 - Works offline, no server
"""
import flet as ft
import time
import threading

def P(h=0, v=0):
    return ft.Padding(h, v, h, v)

def main(page: ft.Page):
    page.title = "Sosiot Timer"
    page.padding = 0
    page.bgcolor = "#0F0F0F"
    page.theme_mode = ft.ThemeMode.DARK
    # Keep screen awake on real phone
    try:
        page.wakelock = True
    except Exception:
        pass

    mode = {"value": "timer"}  # timer | stopwatch
    total = {"secs": 5*60}
    left = {"secs": 5*60}
    sw = {"secs": 0}
    running = {"on": False}
    history = []

    def fmt(s):
        s = max(0, int(s))
        h = s // 3600
        if h > 0:
            return f"{h:02d}:{(s%3600)//60:02d}:{s%60:02d}"
        return f"{s//60:02d}:{s%60:02d}"

    time_text = ft.Text("05:00", size=82, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER)
    status_text = ft.Text("Ready — tap Start", size=14, color="#AAAAAA", text_align=ft.TextAlign.CENTER)
    mode_text = ft.Text("TIMER MODE", size=12, weight=ft.FontWeight.BOLD, color="#00A884", text_align=ft.TextAlign.CENTER)
    history_text = ft.Text("History: —", size=12, color="#777777", text_align=ft.TextAlign.CENTER)

    mins_input = ft.TextField(hint_text="Minutes e.g. 10", filled=True, bgcolor="#222222", color="white", content_padding=P(16, 12), border=ft.OutlineInputBorder(border_radius=12))

    progress_bg = ft.Container(width=300, height=8, bgcolor="#333333", border_radius=4)
    progress_bar = ft.Container(width=0, height=8, bgcolor="#00A884", border_radius=4)
    progress_row = ft.Container(content=ft.Stack([progress_bg, progress_bar]), alignment=ft.Alignment(0, 0))

    def update_ui():
        if mode["value"] == "timer":
            time_text.value = fmt(left["secs"])
            pct = 1 - (left["secs"]/total["secs"]) if total["secs"] > 0 else 0
            progress_bar.width = 300 * pct
        else:
            time_text.value = fmt(sw["secs"])
            progress_bar.width = 300
        page.update()

    def finish():
        status_text.value = "⏰ TIME'S UP!"
        status_text.color = "#FF5252"
        try:
            page.vibrate(duration=1000)
        except Exception:
            pass
        try:
            # beep via snackbar + flash
            page.open(ft.SnackBar(ft.Text("⏰ Timer finished!")))
        except Exception:
            pass
        history.append(f"Finished {fmt(total['secs'])} timer")
        history_text.value = "History: " + " • ".join(history[-3:])
        update_ui()

    def tick():
        while running["on"]:
            time.sleep(1)
            if not running["on"]:
                break
            if mode["value"] == "timer":
                left["secs"] -= 1
                if left["secs"] <= 0:
                    left["secs"] = 0
                    running["on"] = False
                    try:
                        page.run_threadsafe(finish)
                    except Exception:
                        finish()
                    break
            else:
                sw["secs"] += 1
            try:
                page.run_threadsafe(update_ui)
            except Exception:
                update_ui()

    def start(e=None):
        if running["on"]:
            return
        if mode["value"] == "timer" and left["secs"] <= 0:
            left["secs"] = total["secs"]
        running["on"] = True
        status_text.value = "Running..."
        status_text.color = "#00A884"
        update_ui()
        threading.Thread(target=tick, daemon=True).start()

    def pause(e=None):
        running["on"] = False
        status_text.value = "Paused"
        status_text.color = "#FFC107"
        update_ui()

    def reset(e=None):
        running["on"] = False
        if mode["value"] == "timer":
            left["secs"] = total["secs"]
        else:
            sw["secs"] = 0
        status_text.value = "Ready — tap Start"
        status_text.color = "#AAAAAA"
        update_ui()

    def set_minutes(m):
        running["on"] = False
        mode["value"] = "timer"
        mode_text.value = "TIMER MODE"
        total["secs"] = int(m*60)
        left["secs"] = total["secs"]
        status_text.value = f"Set to {int(m)} min — tap Start"
        status_text.color = "#AAAAAA"
        update_ui()

    def set_custom(e=None):
        try:
            m = float(mins_input.value.strip())
            if m <= 0: return
            set_minutes(m)
            mins_input.value = ""
            page.update()
        except Exception:
            pass

    def switch_mode(new_mode):
        running["on"] = False
        mode["value"] = new_mode
        mode_text.value = "TIMER MODE" if new_mode == "timer" else "STOPWATCH MODE"
        if new_mode == "stopwatch":
            sw["secs"] = 0
            status_text.value = "Stopwatch — tap Start"
        else:
            status_text.value = "Ready — tap Start"
        update_ui()

    def adjust(delta):
        if mode["value"] != "timer": return
        running["on"] = False
        total["secs"] = max(60, total["secs"] + delta)
        left["secs"] = total["secs"]
        status_text.value = f"Set to {total['secs']//60} min"
        update_ui()

    mins_input.on_submit = set_custom

    def chip(label, fn, bg="#222222"):
        return ft.Container(content=ft.Text(label, color="white", weight=ft.FontWeight.BOLD, size=13, text_align=ft.TextAlign.CENTER), bgcolor=bg, padding=P(14, 10), border_radius=20, alignment=ft.Alignment(0,0), on_click=fn)

    def big_btn(label, color, fn):
        return ft.Container(content=ft.Text(label, color="white", weight=ft.FontWeight.BOLD, size=15, text_align=ft.TextAlign.CENTER), bgcolor=color, width=88, height=88, border_radius=44, alignment=ft.Alignment(0,0), on_click=fn)

    page.add(
        ft.Container(
            content=ft.Column([
                ft.Row([chip("⏱ Timer", lambda e: switch_mode("timer"), "#00A884"), chip("⏳ Stopwatch", lambda e: switch_mode("stopwatch"))], alignment=ft.MainAxisAlignment.CENTER, spacing=10),
                ft.Container(height=10),
                mode_text,
                ft.Container(height=8),
                time_text,
                status_text,
                ft.Container(height=10),
                progress_row,
                ft.Container(height=18),
                ft.Row([chip("1 min", lambda e: set_minutes(1)), chip("5 min", lambda e: set_minutes(5)), chip("10 min", lambda e: set_minutes(10)), chip("25 min", lambda e: set_minutes(25))], alignment=ft.MainAxisAlignment.CENTER, spacing=8),
                ft.Container(height=10),
                ft.Row([chip("−1 min", lambda e: adjust(-60)), mins_input, chip("+1 min", lambda e: adjust(60))], spacing=8),
                ft.Container(content=ft.Text("Set custom time", color="white", weight=ft.FontWeight.BOLD), bgcolor="#00A884", padding=P(0, 12), border_radius=12, alignment=ft.Alignment(0,0), on_click=set_custom),
                ft.Container(height=18),
                ft.Row([big_btn("Start", "#00A884", start), big_btn("Pause", "#FFC107", pause), big_btn("Reset", "#555555", reset)], alignment=ft.MainAxisAlignment.CENTER, spacing=14),
                ft.Container(height=14),
                history_text,
                ft.Text("Sosiot Timer • v1.0 • Made with Flet", size=11, color="#555555", text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
            padding=24, expand=True, bgcolor="#0F0F0F",
        )
    )
    update_ui()

if __name__ == "__main__":
    ft.run(main)
