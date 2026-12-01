import math
import tkinter as tk


def get_tetrahedron():
    vertices = [
        (1.0, 1.0, 1.0),
        (1.0, -1.0, -1.0),
        (-1.0, 1.0, -1.0),
        (-1.0, -1.0, 1.0)
    ]
    edges = [
        (0, 1), (0, 2), (0, 3),
        (1, 2), (1, 3), (2, 3)
    ]
    return vertices, edges


def get_dodecahedron():
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    inv_phi = 1.0 / phi

    raw = [
        (-1, -1, -1), (-1, -1, 1), (-1, 1, -1), (-1, 1, 1),
        (1, -1, -1), (1, -1, 1), (1, 1, -1), (1, 1, 1),
        (0, -inv_phi, -phi), (0, -inv_phi, phi), (0, inv_phi, -phi), (0, inv_phi, phi),
        (-inv_phi, -phi, 0), (-inv_phi, phi, 0), (inv_phi, -phi, 0), (inv_phi, phi, 0),
        (-phi, 0, -inv_phi), (phi, 0, -inv_phi), (-phi, 0, inv_phi), (phi, 0, inv_phi)
    ]
    vertices = [(x * 0.7, y * 0.7, z * 0.7) for x, y, z in raw]

    edges = []
    edge_len = (2.0 / phi) * 0.7
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            dx = vertices[i][0] - vertices[j][0]
            dy = vertices[i][1] - vertices[j][1]
            dz = vertices[i][2] - vertices[j][2]
            if abs(math.sqrt(dx * dx + dy * dy + dz * dz) - edge_len) < 0.001:
                edges.append((i, j))
    return vertices, edges


def rotate(pt, ax, ay, az):
    x, y, z = pt
    rx, ry, rz = math.radians(ax), math.radians(ay), math.radians(az)

    y1 = y * math.cos(rx) - z * math.sin(rx)
    z1 = y * math.sin(rx) + z * math.cos(rx)

    x2 = x * math.cos(ry) + z1 * math.sin(ry)
    z2 = -x * math.sin(ry) + z1 * math.cos(ry)

    x3 = x2 * math.cos(rz) - y1 * math.sin(rz)
    y3 = x2 * math.sin(rz) + y1 * math.cos(rz)

    return x3, y3, z2


def project(pt, mode, d, scale, cx, cy):
    x, y, z = pt
    if mode == "ortho":
        xp = x * scale
        yp = y * scale
    else:
        denom = z + d if abs(z + d) > 0.1 else 0.1
        xp = (d * x / denom) * scale
        yp = (d * y / denom) * scale
    return cx + xp, cy - yp


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторная работа №11 - Вариант 6")
        self.root.geometry("1000x650")

        self.ax = 0
        self.ay = 0
        self.az = 0

        self.shape = tk.StringVar(value="tetra")
        self.proj = tk.StringVar(value="ortho")

        top = tk.Frame(root, padx=8, pady=6)
        top.pack(side=tk.TOP, fill=tk.X)

        f1 = tk.LabelFrame(top, text="Фигура", padx=6, pady=4)
        f1.pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(f1, text="Тетраэдр", variable=self.shape, value="tetra", command=self.draw).pack(anchor="w")
        tk.Radiobutton(f1, text="Додекаэдр", variable=self.shape, value="dodeca", command=self.draw).pack(anchor="w")

        f2 = tk.LabelFrame(top, text="Проекция", padx=6, pady=4)
        f2.pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(f2, text="Ортогональная", variable=self.proj, value="ortho", command=self.draw).pack(anchor="w")
        tk.Radiobutton(f2, text="Центральная", variable=self.proj, value="central", command=self.draw).pack(anchor="w")

        f3 = tk.LabelFrame(top, text="Расстояние d", padx=6, pady=4)
        f3.pack(side=tk.LEFT, padx=5)
        self.d_slider = tk.Scale(f3, from_=2, to=15, resolution=0.5, orient=tk.HORIZONTAL, command=lambda _: self.draw())
        self.d_slider.set(6.0)
        self.d_slider.pack()

        f4 = tk.LabelFrame(top, text="Вращение", padx=6, pady=4)
        f4.pack(side=tk.LEFT, padx=5)

        for name, axis in [("X", 0), ("Y", 1), ("Z", 2)]:
            row = tk.Frame(f4)
            row.pack(side=tk.LEFT, padx=4)
            tk.Label(row, text=f"{name}:").pack(side=tk.LEFT)
            tk.Button(row, text="+", width=2, command=lambda a=axis: self.turn(a, 15)).pack(side=tk.LEFT)
            tk.Button(row, text="-", width=2, command=lambda a=axis: self.turn(a, -15)).pack(side=tk.LEFT)

        tk.Button(f4, text="Сброс", command=self.reset).pack(side=tk.LEFT, padx=6)

        self.canvas = tk.Canvas(root, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.canvas.bind("<Configure>", lambda _: self.draw())

        self.draw()

    def turn(self, axis, deg):
        if axis == 0:
            self.ax = (self.ax + deg) % 360
        elif axis == 1:
            self.ay = (self.ay + deg) % 360
        else:
            self.az = (self.az + deg) % 360
        self.draw()

    def reset(self):
        self.ax = self.ay = self.az = 0
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 960
        h = self.canvas.winfo_height() or 520
        cx, cy = w / 2, h / 2

        if self.shape.get() == "tetra":
            verts, edges = get_tetrahedron()
            label_fig = "ТЕТРАЭДР"
            color = "blue"
        else:
            verts, edges = get_dodecahedron()
            label_fig = "ДОДЕКАЭДР"
            color = "green"

        d = self.d_slider.get()
        if self.proj.get() == "ortho":
            label_proj = "ОРТОГОНАЛЬНАЯ ПРОЕКЦИЯ"
        else:
            label_proj = f"ЦЕНТРАЛЬНАЯ ПРОЕКЦИЯ (d={d})"

        self.canvas.create_text(15, 20, anchor="w", text=f"{label_fig} - {label_proj}", font=("Arial", 11, "bold"))

        self.canvas.create_line(cx, cy, cx + 80, cy, arrow=tk.LAST, fill="red", width=2)
        self.canvas.create_text(cx + 90, cy, text="X", fill="red")

        self.canvas.create_line(cx, cy, cx, cy - 80, arrow=tk.LAST, fill="green", width=2)
        self.canvas.create_text(cx, cy - 90, text="Y", fill="green")

        self.canvas.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill="black")
        self.canvas.create_text(cx + 8, cy + 10, text="Z", fill="blue")

        pts_3d = [rotate(v, self.ax, self.ay, self.az) for v in verts]
        pts_2d = [project(v, self.proj.get(), d, 120, cx, cy) for v in pts_3d]

        for i, j in edges:
            self.canvas.create_line(pts_2d[i][0], pts_2d[i][1], pts_2d[j][0], pts_2d[j][1], fill=color, width=2)

        for x, y in pts_2d:
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="red", outline="red")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()