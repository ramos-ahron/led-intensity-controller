"""Rebuild every SVG in docs/diagrams from the repository data. Standard library only."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BG, PANEL, TXT, MUTED, ACC = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#58a6ff"
FONT = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"

def head(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{title}</title><desc>{desc}</desc>'
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker>'
            f'<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{ACC}"/></marker></defs>'
            f'<rect width="{w}" height="{h}" fill="{BG}"/>'
            f'<g font-family="{FONT}" font-size="14" fill="{TXT}">')

def box(x, y, w, h, lines, accent=False, sub=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PANEL}" stroke="{ACC if accent else MUTED}" stroke-width="{2 if accent else 1}"/>'
    n = len(lines) + (1 if sub else 0)
    y0 = y + h / 2 - (n - 1) * 9 + 5
    for k, l in enumerate(lines):
        s += f'<text x="{x+w/2}" y="{y0+k*18}" text-anchor="middle" font-weight="600">{l}</text>'
    if sub:
        s += f'<text x="{x+w/2}" y="{y0+len(lines)*18}" text-anchor="middle" font-size="12" fill="{MUTED}">{sub}</text>'
    return s

def arrow(x1, y1, x2, y2, accent=False):
    c = ACC if accent else MUTED
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="1.5" marker-end="url(#{"b" if accent else "a"})"/>'

def label(x, y, t, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="12" fill="{MUTED}">{t}</text>'

def write(name, body, w, h):
    path = os.path.join(HERE, name)
    return path, body

def save(name, svg):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(svg + "</g></svg>\n")

# 1. hardware and firmware overview
s = head(900, 300, "System overview", "Potentiometer and three buttons feed a PIC24F16KA101 that drives an LED by software PWM and sends duty cycle and ADC values over UART to a Python logger.")
s += box(30, 40, 170, 60, ["Potentiometer"], sub="AN5, 10-bit ADC")
s += box(30, 130, 170, 60, ["PB1  PB2  PB3"], sub="change notification")
s += box(300, 70, 250, 130, ["PIC24F16KA101", "state machine"], accent=True, sub="500 kHz clock")
s += box(660, 40, 210, 60, ["LED on RB8"], sub="software PWM, Timer1")
s += box(660, 130, 210, 60, ["UART2 to PC"], sub="4800 baud")
s += box(660, 220, 210, 60, ["VoltageADCPlotter.py"], sub="CSV and plots")
s += arrow(200, 70, 300, 110) + arrow(200, 160, 300, 160)
s += arrow(550, 100, 660, 70, True) + arrow(550, 160, 660, 160) + arrow(765, 190, 765, 220)
save("overview.svg", s)

# 2. state machine
s = head(900, 400, "State machine", "Six states. PB1 toggles off and on, PB2 toggles blinking, PB3 toggles UART transmission while on.")
pos = {"OFF_MODE": (60, 60), "OFF_BLINK": (60, 260), "ON_MODE": (380, 60), "ON_BLINK": (380, 260),
       "TRANSMIT_UART_ON": (700, 60), "TRANSMIT_UART_BLINK": (700, 260)}
W, H = 150, 64
for n, (x, y) in pos.items():
    s += box(x, y, W, H, ["TRANSMIT UART", n.split("_")[-1]] if n.startswith("TRANSMIT") else [n.replace("_", " ")], accent=(n == "ON_MODE"))
mid = lambda n: (pos[n][0] + W / 2, pos[n][1] + H / 2)
s += arrow(210, 85, 380, 85, True) + label(295, 78, "PB1")
s += arrow(380, 107, 210, 107) + label(295, 125, "PB1")
s += arrow(95, 124, 95, 260) + label(78, 195, "PB2", "end")
s += arrow(175, 260, 175, 124) + label(192, 195, "PB2", "start")
s += arrow(430, 124, 430, 260) + label(413, 195, "PB2", "end")
s += arrow(500, 260, 500, 124) + label(517, 195, "PB2", "start")
s += arrow(530, 85, 700, 85) + label(615, 78, "PB3")
s += arrow(700, 107, 530, 107) + label(615, 125, "PB3")
s += arrow(750, 124, 750, 260) + label(733, 195, "PB2", "end")
s += arrow(820, 260, 820, 124) + label(837, 195, "PB2", "start")
s += arrow(530, 292, 700, 292) + label(615, 285, "PB3")
s += arrow(700, 314, 530, 314) + label(615, 332, "PB3")
s += label(450, 385, "PB1 also moves TRANSMIT UART ON to OFF MODE. The three blink states ignore PB1.")
save("state-machine.svg", s)

# 3. brightness signal chain
s = head(900, 190, "Brightness signal chain", "ADC value 0 to 1023 is scaled to a duty cycle 0 to 50 ticks, compared with a Timer1 counter to drive the LED, and sent as a percent over UART.")
steps = [("do_ADC()", "0 to 1023"), ("adc x 50 / 1023", "baseDutyCycle 0 to 50"), ("blink gate", "Timer2, 500 ms toggle"),
         ("Timer1 ISR", "on if counter &lt; duty"), ("transmitVoltageADC()", "duty x 100 / 50")]
for k, (a, b) in enumerate(steps):
    x = 20 + k * 175
    s += box(x, 60, 150, 70, [a], accent=(k == 3), sub=b)
    if k: s += arrow(x - 25, 95, x, 95, k == 3)
save("brightness-chain.svg", s)

# 4. data chart from CSV
rows = list(csv.DictReader(open(os.path.join(ROOT, "log", "Group_26.csv"))))
assert len(rows) == 937
t = [float(r["Time"]) for r in rows]; inten = [int(r["Intensity"]) for r in rows]; adc = [int(r["ADC Value"]) for r in rows]
def panel(x0, y0, w, h, xs, ys, ymax, title, ylab, color):
    o = f'<text x="{x0}" y="{y0-14}" font-weight="600">{title}</text>'
    o += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{PANEL}" stroke="{MUTED}" stroke-width="0.5"/>'
    for g in (0, .5, 1):
        yy = y0 + h - g * h
        o += f'<line x1="{x0}" y1="{yy}" x2="{x0+w}" y2="{yy}" stroke="{MUTED}" stroke-width="0.3"/>'
        o += f'<text x="{x0-6}" y="{yy+4}" text-anchor="end" font-size="11" fill="{MUTED}">{int(g*ymax)}</text>'
    for tx in (0, 15, 30, 45, 60):
        xx = x0 + tx / 60 * w
        o += f'<text x="{xx}" y="{y0+h+16}" text-anchor="middle" font-size="11" fill="{MUTED}">{tx}</text>'
    o += f'<text x="{x0+w/2}" y="{y0+h+34}" text-anchor="middle" font-size="12" fill="{MUTED}">time (s)</text>'
    o += f'<text x="{x0-40}" y="{y0+h/2}" font-size="12" fill="{MUTED}" transform="rotate(-90 {x0-40} {y0+h/2})" text-anchor="middle">{ylab}</text>'
    pts = " ".join(f"{x0+x/60*w:.1f},{y0+h-y/ymax*h:.1f}" for x, y in zip(xs, ys))
    return o + f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.3"/>'
s = head(960, 330, "Logged run", "One 60 second logged run: ADC reading and LED duty cycle against time, 937 samples.")
s += panel(70, 50, 380, 210, t, adc, 1023, "ADC reading (raw)", "ADC counts", ACC)
s += panel(560, 50, 380, 210, t, inten, 100, "LED intensity (duty cycle %)", "percent", "#f78166")
save("logged-run.svg", s)
print("ok")
