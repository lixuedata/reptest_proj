import tkinter as tk
import random
import math
import time


class Particle:
    def __init__(self, canvas, x, y, vx, vy, color, size, life):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.age = 0
        self.id = canvas.create_oval(self.x - size, self.y - size,
                                     self.x + size, self.y + size,
                                     fill=color, outline="")

    def update(self, dt):
        self.vy += 0.12 * dt  # gravity
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        t = max(0.0, 1.0 - self.age / self.life)
        # fade color by blending with black
        r = int(self.color[0] * t)
        g = int(self.color[1] * t)
        b = int(self.color[2] * t)
        fill = f"#{r:02x}{g:02x}{b:02x}"
        self.canvas.coords(self.id, self.x - self.size, self.y - self.size,
                           self.x + self.size, self.y + self.size)
        self.canvas.itemconfig(self.id, fill=fill)

    def is_dead(self):
        return self.age >= self.life or self.y > self.canvas.winfo_height() + 50


class Rocket:
    def __init__(self, canvas, x, y, vx, vy, color):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.id = canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="")
        self.exploded = False

    def update(self, dt):
        self.vy += 0.06 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.canvas.coords(self.id, self.x - 3, self.y - 3, self.x + 3, self.y + 3)

    def should_explode(self):
        # explode near peak or random chance
        return self.vy >= 0 or random.random() < 0.01

    def explode(self):
        self.canvas.delete(self.id)
        self.exploded = True


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


class FireworksApp:
    COLORS = ['#ff3b3b', '#ff9a3b', '#ffd93b', '#3bff9a', '#3bb0ff', '#a13bff', '#ff3bbf']

    def __init__(self, width=900, height=600):
        self.root = tk.Tk()
        self.root.title('Fireworks')
        self.width = width
        self.height = height
        self.canvas = tk.Canvas(self.root, width=width, height=height, bg='black')
        self.canvas.pack()
        self.particles = []
        self.rockets = []
        self.last_time = time.time()
        self.running = True
        self.root.protocol('WM_DELETE_WINDOW', self._on_close)
        # launch first rocket after small delay
        self.root.after(200, self.launch_random_rocket)
        self._update_loop()

    def _on_close(self):
        self.running = False
        self.root.destroy()

    def launch_random_rocket(self):
        x = random.uniform(self.width * 0.2, self.width * 0.8)
        y = self.height + 10
        vx = random.uniform(-0.5, 0.5)
        vy = random.uniform(-8.5, -11.5)
        color = random.choice(self.COLORS)
        self.rockets.append(Rocket(self.canvas, x, y, vx, vy, color))
        # schedule next rocket
        self.root.after(random.randint(400, 1200), self.launch_random_rocket)

    def spawn_explosion(self, x, y, base_color_hex):
        parts = random.randint(24, 80)
        base_rgb = hex_to_rgb(base_color_hex)
        for i in range(parts):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1.5, 6.5) * random.uniform(0.6, 1.2)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            size = random.uniform(1.4, 3.6)
            life = random.uniform(1.4, 2.8)
            # add color variation
            r = min(255, max(0, int(base_rgb[0] * random.uniform(0.6, 1.0) + random.uniform(-30, 30))))
            g = min(255, max(0, int(base_rgb[1] * random.uniform(0.6, 1.0) + random.uniform(-30, 30))))
            b = min(255, max(0, int(base_rgb[2] * random.uniform(0.6, 1.0) + random.uniform(-30, 30))))
            color = (r, g, b)
            self.particles.append(Particle(self.canvas, x, y, vx, vy, color, size, life))

    def _update_loop(self):
        now = time.time()
        dt = min(0.05, now - self.last_time)
        self.last_time = now
        # update rockets
        for rocket in list(self.rockets):
            rocket.update(dt * 60)
            if rocket.should_explode():
                x, y = rocket.x, rocket.y
                rocket.explode()
                self.rockets.remove(rocket)
                self.spawn_explosion(x, y, rocket.color)

        # update particles
        for p in list(self.particles):
            p.update(dt * 60)
            if p.is_dead():
                try:
                    self.canvas.delete(p.id)
                except Exception:
                    pass
                self.particles.remove(p)

        if self.running:
            self.root.after(16, self._update_loop)

    def run(self):
        self.root.mainloop()


if __name__ == '__main__':
    app = FireworksApp(900, 600)
    app.run()
