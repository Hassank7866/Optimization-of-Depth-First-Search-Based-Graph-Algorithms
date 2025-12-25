import time
import tkinter as tk
from tkinter import messagebox
from collections import defaultdict
import math
import sys
import tracemalloc

# Increase recursion depth for the Recursive method
sys.setrecursionlimit(2000)

# ---------------------------------------------------------
# GRAPH CLASS
# ---------------------------------------------------------
class Graph:
    def __init__(self):
        self.graph = defaultdict(list)
        self.nodes = set()

    def add_edge(self, u, v):
        self.graph[u].append(v)
        self.nodes.add(u)
        self.nodes.add(v)

    def clear_graph(self):
        self.graph.clear()
        self.nodes.clear()

# ---------------------------------------------------------
# MAIN APPLICATION ENGINE
# ---------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DFS Optimization & Performance Engine")
        self.geometry("1000x850")
        self.configure(bg="#121212")

        self.graph = Graph()
        self.shared_data = {}

        container = tk.Frame(self, bg="#121212")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (HomeScreen, GraphBuilder, DFSRunner, VisualizerCanvas, DFSResult):
            frame = F(container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(HomeScreen)

    def show_frame(self, page):
        frame = self.frames[page]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

# ---------------------------------------------------------
# SCREEN 1: HOME
# ---------------------------------------------------------
class HomeScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        tk.Label(self, text="DFS ALGORITHM\nOPTIMIZATION TOOL", 
                 font=("Impact", 42), bg="#121212", fg="cyan").pack(pady=60)
        
        tk.Button(self, text="LAUNCH ENGINE", bg="cyan", fg="black", 
                  font=("Arial", 16, "bold"), width=20, height=2,
                  command=lambda: controller.show_frame(GraphBuilder)).pack(pady=20)

# ---------------------------------------------------------
# SCREEN 2: GRAPH BUILDER
# ---------------------------------------------------------
class GraphBuilder(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#1a1a1a")
        self.controller = controller
        
        header = tk.Frame(self, bg="#1a1a1a")
        header.pack(fill="x", padx=10, pady=10)
        tk.Button(header, text="🏠 Home", bg="#333", fg="white", 
                  command=lambda: controller.show_frame(HomeScreen)).pack(side="left")

        tk.Label(self, text="Step 1: Define Topology", font=("Arial", 24, "bold"), 
                 bg="#1a1a1a", fg="cyan").pack(pady=10)
        
        f = tk.Frame(self, bg="#1a1a1a")
        f.pack(pady=10)
        self.u = tk.Entry(f, width=5, font=("Arial", 18), justify="center")
        self.u.pack(side="left", padx=5)
        tk.Label(f, text="→", fg="white", bg="#1a1a1a", font=("Arial", 18)).pack(side="left")
        self.v = tk.Entry(f, width=5, font=("Arial", 18), justify="center")
        self.v.pack(side="left", padx=5)
        
        tk.Button(self, text="Add Connection", command=self.add, bg="cyan", width=20).pack(pady=10)
        
        self.out = tk.Text(self, width=65, height=12, bg="#000", fg="#0f0", font=("Consolas", 11))
        self.out.pack(pady=10)

        nav = tk.Frame(self, bg="#1a1a1a")
        nav.pack(pady=10)
        tk.Button(nav, text="Clear All", bg="#ff5555", fg="white", command=self.clear).pack(side="left", padx=10)
        tk.Button(nav, text="Next: Strategy Selection ➔", bg="#44ff44", font=("Arial", 12, "bold"),
                  command=lambda: controller.show_frame(DFSRunner)).pack(side="left", padx=10)

    def add(self):
        try:
            u_val, v_val = int(self.u.get()), int(self.v.get())
            self.controller.graph.add_edge(u_val, v_val)
            self.u.delete(0, 'end'); self.v.delete(0, 'end'); self.u.focus()
            self.display()
        except: messagebox.showerror("Input Error", "Enter numeric Node IDs")

    def display(self):
        self.out.delete("1.0", "end")
        for n, adj in sorted(self.controller.graph.graph.items()):
            self.out.insert("end", f"Node {n} Optimized Adjacency: {adj}\n")

    def clear(self):
        self.controller.graph.clear_graph()
        self.display()

# ---------------------------------------------------------
# SCREEN 3: DFS RUNNER (Strategy Selection)
# ---------------------------------------------------------
class DFSRunner(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller
        
        tk.Label(self, text="Step 2: Execution Strategy", font=("Arial", 24, "bold"), 
                 bg="#121212", fg="cyan").pack(pady=40)
        
        tk.Label(self, text="Enter Starting Node:", font=("Arial", 14), bg="#121212", fg="white").pack()
        self.s = tk.Entry(self, font=("Arial", 18), width=10, justify="center")
        self.s.pack(pady=10)
        
        tk.Label(self, text="Optimization Mode:", font=("Arial", 14), bg="#121212", fg="white").pack(pady=10)
        self.strat = tk.StringVar(value="Iterative (Memory-Efficient)")
        opts = tk.OptionMenu(self, self.strat, "Recursive (Time-Stamping)", "Iterative (Memory-Efficient)")
        opts.config(width=25, font=("Arial", 12))
        opts.pack()
        
        btn_f = tk.Frame(self, bg="#121212")
        btn_f.pack(pady=40)
        tk.Button(btn_f, text="⬅ Back", command=lambda: controller.show_frame(GraphBuilder), width=10).pack(side="left", padx=10)
        tk.Button(btn_f, text="EXECUTE ENGINE ▶", bg="cyan", font=("Arial", 14, "bold"), 
                  command=self.run).pack(side="left", padx=10)

    def run(self):
        try:
            val = int(self.s.get())
            if val not in self.controller.graph.nodes:
                messagebox.showwarning("Warning", "Node ID not found!")
                return
            self.controller.shared_data['start'] = val
            self.controller.shared_data['mode'] = self.strat.get()
            self.controller.show_frame(VisualizerCanvas)
        except: messagebox.showerror("Error", "Enter a valid start node")

# ---------------------------------------------------------
# SCREEN 4: VISUALIZER (Animation + Real-time Metrics)
# ---------------------------------------------------------
class VisualizerCanvas(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller
        
        top = tk.Frame(self, bg="#121212")
        top.pack(fill="x", padx=10, pady=5)
        tk.Button(top, text="⬅ Cancel", command=lambda: controller.show_frame(DFSRunner)).pack(side="left")
        self.status = tk.Label(top, text="Analyzing Topology...", bg="#121212", fg="yellow", font=("Arial", 12))
        self.status.pack(side="left", padx=20)

        self.canvas = tk.Canvas(self, bg="#0a0a0a", highlightthickness=1, highlightbackground="#333")
        self.canvas.pack(fill="both", expand=True, padx=20, pady=10)
        self.node_widgets = {}

    def on_show(self):
        self.canvas.delete("all")
        self.node_widgets = {}
        graph = self.controller.graph
        nodes = sorted(list(graph.nodes))
        
        # Circular Layout Optimization
        cx, cy, r = 450, 300, 220
        coords = {n: (cx+r*math.cos(2*math.pi*i/len(nodes)), cy+r*math.sin(2*math.pi*i/len(nodes))) for i, n in enumerate(nodes)}

        # Draw Edges
        for u in graph.graph:
            for v in graph.graph[u]:
                self.canvas.create_line(coords[u], coords[v], fill="#333", arrow=tk.LAST, width=2)

        # Draw Nodes
        for n, (x, y) in coords.items():
            self.node_widgets[n] = self.canvas.create_oval(x-25, y-25, x+25, y+25, fill="#222", outline="cyan", width=2)
            self.canvas.create_text(x, y, text=str(n), fill="white", font=("Arial", 10, "bold"))

        self.after(500, self.execute_optimized_dfs)

    def execute_optimized_dfs(self):
        start_node = self.controller.shared_data['start']
        mode = self.controller.shared_data['mode']
        
        # --- ANIMATION SPEED SETTING ---
        # 0.8 seconds per node (Change to 1.0 or higher for even slower)
        ANIMATION_DELAY = 0.8 
        
        tracemalloc.start()
        total_sleep_time = 0
        t_start = time.perf_counter()
        
        visited = set()
        path = []

        if "Recursive" in mode:
            self.status.config(text="Mode: Recursive (Stack Frames)")
            def walk(u):
                nonlocal total_sleep_time
                if u not in visited:
                    visited.add(u)
                    path.append(u)
                    self.canvas.itemconfig(self.node_widgets[u], fill="#00ff00")
                    self.update()
                    
                    time.sleep(ANIMATION_DELAY)
                    total_sleep_time += ANIMATION_DELAY
                    
                    for v in self.controller.graph.graph[u]:
                        walk(v)
            walk(start_node)
        else:
            self.status.config(text="Mode: Iterative (Heap Stack)")
            stack = [start_node]
            while stack:
                u = stack.pop()
                if u not in visited:
                    visited.add(u)
                    path.append(u)
                    self.canvas.itemconfig(self.node_widgets[u], fill="#00ff00")
                    self.update()
                    
                    time.sleep(ANIMATION_DELAY)
                    total_sleep_time += ANIMATION_DELAY
                    
                    for v in reversed(self.controller.graph.graph[u]):
                        if v not in visited:
                            stack.append(v)

        t_end = time.perf_counter()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        # Calculation: Total time minus the artificial sleep delay
        net_time = ((t_end - t_start) - total_sleep_time) * 1000

        self.controller.shared_data.update({
            "path": path,
            "exec_time": max(0.0001, net_time), # Ensure it doesn't show negative due to float precision
            "memory": peak / 1024
        })
        self.status.config(text="Execution Complete!", fg="#00ff00")
        self.after(800, lambda: self.controller.show_frame(DFSResult))

# ---------------------------------------------------------
# SCREEN 5: RESULTS (Performance Comparison)
# ---------------------------------------------------------
class DFSResult(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller
        
        tk.Label(self, text="OPTIMIZATION METRICS", font=("Impact", 36), bg="#121212", fg="cyan").pack(pady=40)
        
        card = tk.Frame(self, bg="#1c1c1c", padx=30, pady=30, highlightthickness=1, highlightbackground="cyan")
        card.pack(pady=10)

        self.t_lbl = tk.Label(card, text="", font=("Consolas", 16), bg="#1c1c1c", fg="#0f0", justify="left")
        self.t_lbl.pack(anchor="w", pady=5)
        
        self.m_lbl = tk.Label(card, text="", font=("Consolas", 16), bg="#1c1c1c", fg="#0f0", justify="left")
        self.m_lbl.pack(anchor="w", pady=5)

        self.p_lbl = tk.Label(self, text="", font=("Arial", 12), bg="#121212", fg="#aaa", wraplength=800)
        self.p_lbl.pack(pady=30)

        tk.Button(self, text="RESTART ENGINE", bg="cyan", font=("Arial", 12, "bold"),
                  command=lambda: controller.show_frame(HomeScreen), width=20).pack(pady=10)

    def on_show(self):
        d = self.controller.shared_data
        self.t_lbl.config(text=f"⏱  Net Logic Speed : {d['exec_time']:.4f} ms")
        self.m_lbl.config(text=f"💾  Peak Memory Usage: {d['memory']:.2f} KB")
        self.p_lbl.config(text=f"Discovery Path: {' ➔ '.join(map(str, d['path']))}")

if __name__ == "__main__":
    App().mainloop()