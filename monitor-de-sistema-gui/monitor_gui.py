from datetime import datetime
import tkinter as tk
from tkinter import ttk
import psutil


def bytes_to_gb(value: int) -> float:
    return value / (1024 ** 3)


class SystemMonitorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Monitor de Sistema")
        self.root.geometry("680x520")
        self.root.minsize(620, 460)
        self.root.configure(padx=16, pady=16)

        self.refresh_ms = 2000
        self.is_paused = False

        psutil.cpu_percent(interval=None)
        for proc in psutil.process_iter():
            try:
                proc.cpu_percent(interval=None)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        self._build_ui()
        self._update_metrics()

    def _build_ui(self) -> None:
        header = ttk.Frame(self.root)
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(header, text="Monitor de Recursos do Sistema", font=("Segoe UI", 12, "bold")).pack(side="left")

        self.pause_btn = ttk.Button(header, text="Pausar", command=self._toggle_pause)
        self.pause_btn.pack(side="right")

        self.updated_var = tk.StringVar(value="Atualizando...")
        ttk.Label(header, textvariable=self.updated_var).pack(side="right", padx=(0, 12))

        metrics_frame = ttk.LabelFrame(self.root, text="Uso em Tempo Real", padding=12)
        metrics_frame.pack(fill="x", pady=(0, 12))

        self.cpu_var = tk.StringVar(value="CPU: 0.0%")
        ttk.Label(metrics_frame, textvariable=self.cpu_var).pack(anchor="w")
        self.cpu_bar = ttk.Progressbar(metrics_frame, mode="determinate", maximum=100)
        self.cpu_bar.pack(fill="x", pady=(4, 10))

        self.ram_var = tk.StringVar(value="Memória RAM: 0.0 / 0.0 GB (0.0%)")
        ttk.Label(metrics_frame, textvariable=self.ram_var).pack(anchor="w")
        self.ram_bar = ttk.Progressbar(metrics_frame, mode="determinate", maximum=100)
        self.ram_bar.pack(fill="x", pady=(4, 0))

        disk_frame = ttk.LabelFrame(self.root, text="Partições de Disco", padding=10)
        disk_frame.pack(fill="x", pady=(0, 12))

        self.disk_tree = ttk.Treeview(
            disk_frame,
            columns=("device", "mount", "used", "total", "percent"),
            show="headings",
            height=3,
        )
        self.disk_tree.heading("device", text="Dispositivo")
        self.disk_tree.heading("mount", text="Ponto")
        self.disk_tree.heading("used", text="Usado")
        self.disk_tree.heading("total", text="Total")
        self.disk_tree.heading("percent", text="Uso (%)")

        self.disk_tree.column("device", width=120, anchor="w")
        self.disk_tree.column("mount", width=90, anchor="w")
        self.disk_tree.column("used", width=110, anchor="e")
        self.disk_tree.column("total", width=110, anchor="e")
        self.disk_tree.column("percent", width=90, anchor="e")
        self.disk_tree.pack(fill="x")

        proc_frame = ttk.LabelFrame(self.root, text="Top 10 Processos por Consumo de RAM", padding=10)
        proc_frame.pack(fill="both", expand=True)

        self.proc_tree = ttk.Treeview(
            proc_frame,
            columns=("pid", "name", "ram_mb", "ram_pct", "cpu_pct"),
            show="headings",
        )
        self.proc_tree.heading("pid", text="PID")
        self.proc_tree.heading("name", text="Processo")
        self.proc_tree.heading("ram_mb", text="RAM (MB)")
        self.proc_tree.heading("ram_pct", text="RAM (%)")
        self.proc_tree.heading("cpu_pct", text="CPU (%)")

        self.proc_tree.column("pid", width=80, anchor="center")
        self.proc_tree.column("name", width=260, anchor="w")
        self.proc_tree.column("ram_mb", width=100, anchor="e")
        self.proc_tree.column("ram_pct", width=90, anchor="e")
        self.proc_tree.column("cpu_pct", width=90, anchor="e")

        scrollbar = ttk.Scrollbar(proc_frame, orient="vertical", command=self.proc_tree.yview)
        self.proc_tree.configure(yscrollcommand=scrollbar.set)

        self.proc_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _toggle_pause(self) -> None:
        self.is_paused = not self.is_paused
        self.pause_btn.configure(text="Retomar" if self.is_paused else "Pausar")
        if not self.is_paused:
            self._update_metrics()

    def _refresh_disks(self) -> None:
        for item in self.disk_tree.get_children():
            self.disk_tree.delete(item)

        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                self.disk_tree.insert(
                    "",
                    "end",
                    values=(
                        part.device,
                        part.mountpoint,
                        f"{bytes_to_gb(usage.used):.1f} GB",
                        f"{bytes_to_gb(usage.total):.1f} GB",
                        f"{usage.percent:.1f}%",
                    ),
                )
            except PermissionError:
                self.disk_tree.insert("", "end", values=(part.device, part.mountpoint, "-", "-", "Sem acesso"))

    def _refresh_processes(self) -> None:
        processes: list[tuple[int, str, float, float, float]] = []
        logical_cpus = psutil.cpu_count(logical=True) or 1

        for proc in psutil.process_iter(["pid", "name", "memory_info", "memory_percent"]):
            try:
                info = proc.info
                mem_info = info.get("memory_info")
                ram_mb = (mem_info.rss / (1024 ** 2)) if mem_info else 0.0
                ram_pct = float(info.get("memory_percent") or 0.0)
                cpu_pct = proc.cpu_percent(interval=None) / logical_cpus
                name = info.get("name") or "desconhecido"
                processes.append((int(info["pid"]), name, ram_mb, ram_pct, cpu_pct))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        processes.sort(key=lambda item: item[2], reverse=True)

        for item in self.proc_tree.get_children():
            self.proc_tree.delete(item)

        for pid, name, ram_mb, ram_pct, cpu_pct in processes[:10]:
            self.proc_tree.insert(
                "",
                "end",
                values=(pid, name, f"{ram_mb:.1f}", f"{ram_pct:.2f}%", f"{cpu_pct:.1f}%"),
            )

    def _update_metrics(self) -> None:
        if self.is_paused:
            return

        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory()
        threads = psutil.cpu_count(logical=True)

        self.cpu_var.set(f"CPU: {cpu:.1f}% ({threads} threads)")
        self.cpu_bar["value"] = cpu

        self.ram_var.set(
            f"Memória RAM: {bytes_to_gb(ram.used):.2f} GB / {bytes_to_gb(ram.total):.2f} GB ({ram.percent:.1f}%)"
        )
        self.ram_bar["value"] = ram.percent

        self._refresh_disks()
        self._refresh_processes()

        now = datetime.now().strftime("%H:%M:%S")
        self.updated_var.set(f"Atualizado: {now}")

        self.root.after(self.refresh_ms, self._update_metrics)


def main() -> None:
    root = tk.Tk()
    SystemMonitorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
