import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import memory

class MemorySimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Managemetn Simulator_2300099")
        self.root.geometry("800x600")
        self.memory_size = 0
        self.hole_list = []
        self.process_list = []

        top_frame = tk.LabelFrame(root, text="System Setup", padx=10, pady=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        tk.Label(top_frame, text="Memory Size:").grid(row=0, column=0)
        self.ent_mem_size = tk.Entry(top_frame, width=10)
        self.ent_mem_size.grid(row=0, column=1, padx=5)
        tk.Button(top_frame, text="Initialize Holes", command=self.init_system).grid(row=0, column=2, padx=10)

        alloc_frame = tk.LabelFrame(root, text="Allocate Process", padx=10, pady=10)
        alloc_frame.pack(fill="x", padx=10, pady=5)
        tk.Label(alloc_frame, text="PID:").grid(row=0, column=0)
        self.ent_pid = tk.Entry(alloc_frame, width=8)
        self.ent_pid.grid(row=0, column=1)
        tk.Label(alloc_frame, text="Seg Name:").grid(row=0, column=2)
        self.ent_seg = tk.Entry(alloc_frame, width=10)
        self.ent_seg.grid(row=0, column=3)
        tk.Label(alloc_frame, text="Size:").grid(row=0, column=4)
        self.ent_size = tk.Entry(alloc_frame, width=8)
        self.ent_size.grid(row=0, column=5)
        self.method_var = tk.StringVar(value="1")
        tk.Radiobutton(alloc_frame, text="First Fit", variable=self.method_var, value="1").grid(row=0, column=6)
        tk.Radiobutton(alloc_frame, text="Best Fit", variable=self.method_var, value="2").grid(row=0, column=7)
        tk.Button(alloc_frame, text="Allocate", bg="#90ee90", command=self.run_allocation).grid(row=0, column=8, padx=10)

        dealloc_frame = tk.Frame(root, pady=10)
        dealloc_frame.pack(fill="x", padx=10)
        tk.Label(dealloc_frame, text="Remove PID:").pack(side="left")
        self.ent_remove = tk.Entry(dealloc_frame, width=10)
        self.ent_remove.pack(side="left", padx=5)
        tk.Button(dealloc_frame, text="Deallocate", bg="#ffcccb", command=self.run_deallocation).pack(side="left")

        tk.Label(root, text="Memory Map:", font=("Arial", 10, "bold")).pack()
        self.canvas = tk.Canvas(root, bg="white", height=150, bd=2, relief="ridge")
        self.canvas.pack(fill="x", padx=20, pady=10)

        tk.Label(root, text="Segment Tables:", font=("Arial", 10, "bold")).pack()
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side="right", fill="y")
        self.seg_table = ttk.Treeview(
            table_frame,
            columns=("Process", "Segment", "Base", "Limit"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        for col in ("Process", "Segment", "Base", "Limit"):
            self.seg_table.heading(col, text=col)
            self.seg_table.column(col, anchor="center")
        self.seg_table.pack(fill="both", expand=True)
        scrollbar.config(command=self.seg_table.yview)

    def update_table(self):
        for row in self.seg_table.get_children():
            self.seg_table.delete(row)
        for p in self.process_list:
            for s in p["Segments Data"]:
                if s["base"] is not None:
                    self.seg_table.insert("", "end", values=(
                        p["Process Name"], s["name"], s["base"], s["seg size"]
                    ))

    def init_system(self):
        try:
            self.memory_size = int(self.ent_mem_size.get())
            holes_input = simpledialog.askstring("Holes", "Enter holes as start,size ; start,size")
            self.hole_list = []
            if holes_input:
                for part in holes_input.split(";"):
                    addr, size = map(int, part.split(","))
                    self.hole_list.append({"address": addr, "hole size": size})
            else:
                self.hole_list = [{"address": 0, "hole size": self.memory_size}]
            self.process_list = []
            messagebox.showinfo("Success", "Memory Initialized")
            self.update_canvas()
            self.update_table()
        except:
            messagebox.showerror("Error", "Invalid Input. Use format: 0,100 ; 200,50")

    def run_allocation(self):
        pid = self.ent_pid.get().strip()
        seg_name = self.ent_seg.get().strip()
        size_str = self.ent_size.get().strip()

        if not pid or not seg_name or not size_str:
            messagebox.showwarning("Input Error", "Please fill in PID, Segment Name, and Size.")
            return
        try:
            size = int(size_str)
        except ValueError:
            messagebox.showerror("Input Error", "Size must be a number.")
            return

        new_process = {
            "Process Name": pid,
            "Number of Segment": 1,
            "Segments Data": [{"name": seg_name, "seg size": size, "base": None}]
        }
        temp_list = [new_process]

        if self.method_var.get() == "1":
            memory.firstfit(temp_list, self.hole_list)
        else:
            memory.bestfit(temp_list, self.hole_list)

        if new_process["Segments Data"][0]["base"] is not None:
            self.process_list.append(new_process)
            self.ent_seg.delete(0, tk.END)
            self.ent_size.delete(0, tk.END)
        else:
            memory.deallocate(self.process_list, self.hole_list, pid)
            messagebox.showwarning("Allocation Failed",
                                   f"Segment '{seg_name}' of '{pid}' could not be placed.\n"
                                   "All segments for this PID have been deallocated.")
        self.update_canvas()
        self.update_table()

    def run_deallocation(self):
        pid = self.ent_remove.get().strip()
        if not pid:
            messagebox.showwarning("Input Error", "Enter a PID to remove.")
            return
        targets = [p for p in self.process_list if p["Process Name"] == pid]
        if not targets:
            messagebox.showwarning("Failed", f"No process with PID '{pid}' found.")
            return
        memory.deallocate(self.process_list, self.hole_list, pid)
        self.ent_remove.delete(0, tk.END)
        self.update_canvas()
        self.update_table()

    def update_canvas(self):
        self.canvas.delete("all")
        if self.memory_size == 0:
            return
        w = self.canvas.winfo_width()
        if w <= 1:
            w = 760

        def get_x(addr):
            return (addr / self.memory_size) * w

        for h in self.hole_list:
            x0 = get_x(h['address'])
            x1 = get_x(h['address'] + h['hole size'])
            self.canvas.create_rectangle(x0, 20, x1, 100, fill="#f0f0f0", outline="black")
            self.canvas.create_text((x0 + x1) / 2, 60, text=f"FREE\n{h['hole size']}")

        for p in self.process_list:
            for s in p['Segments Data']:
                if s['base'] is not None:
                    x0 = get_x(s['base'])
                    x1 = get_x(s['base'] + s['seg size'])
                    self.canvas.create_rectangle(x0, 20, x1, 100, fill="lightblue", outline="black")
                    self.canvas.create_text((x0 + x1) / 2, 60, text=f"{p['Process Name']}\n{s['name']}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MemorySimulatorGUI(root)
    root.mainloop()