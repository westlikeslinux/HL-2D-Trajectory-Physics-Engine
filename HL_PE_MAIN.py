import math
import os
import tkinter as tk
from tkinter import colorchooser
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
#packages

root = tk.Tk()
root.title("HL Physics Simulation Instance; v pre1.0")
root.geometry("1080x650")


def on_close():
    root.destroy()
    os._exit(0)


root.protocol("WM_DELETE_WINDOW", on_close)

fig = Figure(figsize=(6, 5), dpi=100)
ax = fig.add_subplot(111)

colors = {
    "traj": "#111111",
    "v0": "#333333",
    "vf": "#333333",
    "g": "#666666",
    "w": "#666666",
}


def open_equations_window():
    eq_win = tk.Toplevel(root)
    eq_win.title("HL Math Educere Stuff Reference")
    eq_win.geometry("620x520")

    eq_fig = Figure(figsize=(6, 5), dpi=100)
    eq_ax = eq_fig.add_subplot(111)
    eq_ax.axis("off")

    equations_text = (
        "1. Initial Velocity Decomposition\n"
        r"$v_{0x} = |v_0|\cos(\theta), \qquad v_{0y} = |v_0|\sin(\theta)$" + "\n\n"
        "2. Relative Air Velocity & Quadratic Drag\n"
        r"$\mathbf{v}_{rel} = \mathbf{v} - \mathbf{w}, \qquad \mathbf{a}_{drag} = -k\,|\mathbf{v}_{rel}|\,\mathbf{v}_{rel}$" + "\n\n"
        r"3. Numerical Euler Integration (Time Step $\Delta t$)" + "\n"
        r"$\mathbf{v}_{n+1} = \mathbf{v}_n + (\mathbf{g} + \mathbf{a}_{drag})\,\Delta t, \qquad \mathbf{r}_{n+1} = \mathbf{r}_n + \mathbf{v}_{n+1}\,\Delta t$" + "\n\n"
        "4. Trajectory Arc Length (Line Integral)\n"
        r"$L = \int_C ds \approx \sum \sqrt{\Delta x^2 + \Delta y^2}$" + "\n\n"
        "5. Curve Center of Mass (COM)\n"
        r"$\bar{x} = \frac{1}{L}\sum \left(\frac{x_{n-1} + x_n}{2}\right)\Delta s_n, \qquad \bar{y} = \frac{1}{L}\sum \left(\frac{y_{n-1} + y_n}{2}\right)\Delta s_n$" + "\n\n"
        "6. Resultant Impact Speed & Landing Angle\n"
        r"$|v_f| = \sqrt{v_{fx}^2 + v_{fy}^2}, \qquad \theta' = \arctan2(v_{fy},\, v_{fx})$"
    )

    eq_ax.text(0.04, 0.96, equations_text, transform=eq_ax.transAxes, va="top", ha="left", fontsize=11)

    eq_canvas = FigureCanvasTkAgg(eq_fig, master=eq_win)
    eq_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    eq_canvas.draw()



def run_simulation():
    if hasattr(root, "anim_job") and root.anim_job is not None:
        root.after_cancel(root.anim_job)

    speed = float(speed_entry.get())
    angle = float(angle_entry.get())
    gx = float(gx_entry.get())
    gy = float(gy_entry.get())
    wind_x = float(wind_entry.get())
    wind_y = 0.0
    drag_k = float(drag_entry.get())

    rad = math.radians(angle)
    vx0 = speed * math.cos(rad)
    vy0 = speed * math.sin(rad)

    ax.clear()
    ax.grid(True, alpha=0.35)
    ax.axhline(0, color="#222222", linewidth=1)
    ax.axvline(0, color="#222222", linewidth=1)

    x, y = 0.0, 0.0
    vx, vy = vx0, vy0
    dt = 0.01
    xs, ys = [x], [y]

    arc_length = 0.0
    weighted_x = 0.0
    weighted_y = 0.0

    steps = 0
    while y >= 0 and steps < 5000:
        steps += 1
        prev_x, prev_y = x, y

        rel_vx = vx - wind_x
        rel_vy = vy - wind_y
        rel_speed = math.hypot(rel_vx, rel_vy)

        ax_drag = -drag_k * rel_speed * rel_vx
        ay_drag = -drag_k * rel_speed * rel_vy

        vx += (gx + ax_drag) * dt
        vy += (gy + ay_drag) * dt

        x += vx * dt
        y += vy * dt

        clamped_y = max(y, 0.0)
        ds = math.hypot(x - prev_x, clamped_y - prev_y)

        arc_length += ds
        weighted_x += 0.5 * (prev_x + x) * ds
        weighted_y += 0.5 * (prev_y + clamped_y) * ds

        xs.append(x)
        ys.append(clamped_y)

    com_x = weighted_x / arc_length if arc_length > 0 else 0.0
    com_y = weighted_y / arc_length if arc_length > 0 else 0.0
    vf_mag = math.hypot(vx, vy)
    theta_prime = math.degrees(math.atan2(vy, vx))

    ax.plot(com_x, com_y, marker="s", markersize=8, color="white", markeredgecolor="black", markeredgewidth=1.5, label="Center of Mass (COM)")
    ax.text(com_x, com_y + 1.2, f"COM ({com_x:.1f}, {com_y:.1f})", color="#222222", fontsize=9, ha="center")

    ax.quiver(0, 0, vx0, vy0, angles="xy", scale_units="xy", scale=1, color=colors["v0"], alpha=0.6, label="Initial Velocity (v₀)")
    ax.quiver(x, 0, vx, vy, angles="xy", scale_units="xy", scale=1, color=colors["vf"], alpha=0.6, label="Landing Resultant (v_f)")
    ax.quiver(0, 0, gx, gy, angles="xy", scale_units="xy", scale=1, color=colors["g"], alpha=0.3, label="Gravity (g)")
    ax.quiver(0, 0, wind_x, wind_y, angles="xy", scale_units="xy", scale=1, color=colors["w"], alpha=0.3, label="Wind Vector (w)")

    traj_line, = ax.plot([], [], color=colors["traj"], linewidth=2.0, alpha=1.0, label="Trajectory")
    projectile_dot, = ax.plot([], [], marker="o", markersize=6, color=colors["traj"])

    ax.set_xlim(-5, max(x + vx + 5, 25))
    ax.set_ylim(min(vy - 3, gy - 3, -15), max(max(ys), vy0) + 5)
    ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.85)

    results_var.set(
        f"Trajectory Length:\n  {arc_length:.2f} m\n\n"
        f"Horizontal Range:\n  {x:.2f} m\n\n"
        f"Center of Mass:\n  ({com_x:.2f}, {com_y:.2f}) m\n\n"
        f"Initial Speed |v₀|:\n  {speed:.2f} m/s\n\n"
        f"Resultant Speed |v_f|:\n  {vf_mag:.2f} m/s\n\n"
        f"Launch Angle (θ):\n  {angle:.1f}°\n\n"
        f"Landing Angle (θ'):\n  {theta_prime:.1f}°"
    )

    def animate_step(frame=1):
        if frame <= len(xs):
            traj_line.set_data(xs[:frame], ys[:frame])
            projectile_dot.set_data([xs[frame - 1]], [ys[frame - 1]])
            canvas.draw_idle()
            root.anim_job = root.after(15, animate_step, frame + 8)
        else:
            traj_line.set_data(xs, ys)
            projectile_dot.set_data([xs[-1]], [ys[-1]])
            canvas.draw_idle()

    animate_step(3)


left_panel = tk.Frame(root, width=185, padx=12, pady=10, relief=tk.GROOVE, borderwidth=1)
left_panel.pack(side=tk.LEFT, fill=tk.Y)
left_panel.pack_propagate(False)

tk.Label(left_panel, text="INPUTS", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 4))


def make_sidebar_input(label_text, default_val):
    tk.Label(left_panel, text=label_text).pack(anchor="w", pady=(2, 0))
    box = tk.Entry(left_panel, width=16)
    box.insert(0, str(default_val))
    box.pack(anchor="w", pady=(0, 2))
    return box


speed_entry = make_sidebar_input("Speed |v₀|", 20.0)
angle_entry = make_sidebar_input("Angle θ (°)", 45.0)
gx_entry = make_sidebar_input("Gravity X", 0.0)
gy_entry = make_sidebar_input("Gravity Y", -9.81)
wind_entry = make_sidebar_input("Wind X", -4.0)
drag_entry = make_sidebar_input("Drag k", 0.02)

tk.Label(left_panel, text="COLORS", font=("Arial", 10, "bold")).pack(anchor="w", pady=(8, 2))


def make_color_picker(label_text, key):
    row = tk.Frame(left_panel)
    row.pack(fill=tk.X, pady=1)
    tk.Label(row, text=label_text).pack(side=tk.LEFT)

    def pick():
        chosen = colorchooser.askcolor(color=colors[key], title=f"Choose {label_text} Color")
        if chosen[1]:
            colors[key] = chosen[1]
            swatch.config(bg=chosen[1])
            run_simulation()

    swatch = tk.Button(row, bg=colors[key], width=3, relief=tk.SOLID, borderwidth=1, command=pick)
    swatch.pack(side=tk.RIGHT)


make_color_picker("Trajectory", "traj")
make_color_picker("Initial Vel (v₀)", "v0")
make_color_picker("Landing Vel (v_f)", "vf")
make_color_picker("Gravity (g)", "g")
make_color_picker("Wind (w)", "w")

sim_btn = tk.Button(left_panel, text="Simulate", command=run_simulation)
sim_btn.pack(fill=tk.X, pady=(10, 4))

eq_btn = tk.Button(left_panel, text="View Equations", command=open_equations_window)
eq_btn.pack(fill=tk.X, pady=(2, 0))

right_panel = tk.Frame(root, width=200, padx=12, pady=12, relief=tk.GROOVE, borderwidth=1)
right_panel.pack(side=tk.RIGHT, fill=tk.Y)
right_panel.pack_propagate(False)

tk.Label(right_panel, text="RESULTS", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 8))

results_var = tk.StringVar()
results_label = tk.Label(right_panel, textvariable=results_var, justify=tk.LEFT, anchor="nw", font=("Consolas", 9))
results_label.pack(fill=tk.BOTH, expand=True)

canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

pan_start = [None, None]


def on_press(event):
    if event.inaxes == ax and event.button == 1:
        pan_start[0], pan_start[1] = event.xdata, event.ydata


def on_drag(event):
    if pan_start[0] is not None and event.xdata is not None and event.ydata is not None:
        dx = event.xdata - pan_start[0]
        dy = event.ydata - pan_start[1]
        ax.set_xlim(ax.get_xlim()[0] - dx, ax.get_xlim()[1] - dx)
        ax.set_ylim(ax.get_ylim()[0] - dy, ax.get_ylim()[1] - dy)
        canvas.draw_idle()


def on_release(event):
    pan_start[0], pan_start[1] = None, None


def on_scroll(event):
    if event.inaxes != ax:
        return
    scale = 0.85 if event.button == "up" else 1.18
    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()
    cx, cy = event.xdata, event.ydata
    ax.set_xlim(cx - (cx - x_min) * scale, cx + (x_max - cx) * scale)
    ax.set_ylim(cy - (cy - y_min) * scale, cy + (y_max - cy) * scale)
    canvas.draw_idle()


fig.canvas.mpl_connect("button_press_event", on_press)
fig.canvas.mpl_connect("motion_notify_event", on_drag)

fig.canvas.mpl_connect("button_release_event", on_release)
fig.canvas.mpl_connect("scroll_event", on_scroll)

run_simulation()
root.mainloop()