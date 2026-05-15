import subprocess
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, scrolledtext
from version import __version__


def get_project_dir() -> Path:
    return Path(__file__).resolve().parent


def get_venv_python(project_dir: Path) -> Path:
    win_python = project_dir / "myenv" / "Scripts" / "python.exe"
    if win_python.exists():
        return win_python
    return Path(sys.executable)


def launch_script(script_name: str):
    project_dir = get_project_dir()
    script_path = project_dir / script_name

    if not script_path.exists():
        messagebox.showerror("Missing File", f"Could not find: {script_path}")
        return

    python_exe = get_venv_python(project_dir)

    try:
        # Launch as a separate process so the launcher stays responsive.
        subprocess.Popen(
            [str(python_exe), str(script_path)],
            cwd=str(project_dir),
        )
    except Exception as e:
        messagebox.showerror("Launch Failed", f"Failed to start {script_name}:\n{e}")


def build_ui(root: tk.Tk):
    root.title(f"Data Preparation Toolkit :: Launcher (v{__version__})")
    root.geometry("450x420")

    container = tk.Frame(root, padx=16, pady=16)
    container.pack(fill=tk.BOTH, expand=True)

    title = tk.Label(container, text="Open a tool in a new window:", font=("Segoe UI", 11))
    title.pack(anchor="w", pady=(0, 12))

    btn1 = tk.Button(
        container,
        text="Loader-Parser-Viewer Tool",
        width=35,
        command=lambda: launch_script("loader-parser-viewer.py"),
    )
    btn1.pack(pady=6)

    btn2 = tk.Button(
        container,
        text="Segmentation Tool (ROI-Based)",
        width=35,
        command=lambda: launch_script("segmentation-roi.py"),
    )
    btn2.pack(pady=6)

    btn2b = tk.Button(
        container,
        text="Segmentation Tool (ROI Multi-Channel)",
        width=35,
        command=lambda: launch_script("segmentation-roi-multi.py"),
    )
    btn2b.pack(pady=6)

    btn3 = tk.Button(
        container,
        text="Segmentation Tool (Rule/Threshold-Based)",
        width=35,
        command=lambda: launch_script("segmentation-threshold.py"),
    )
    btn3.pack(pady=6)

    btn4 = tk.Button(
        container,
        text="Sampler Tool",
        width=35,
        command=lambda: launch_script("sampler.py"),
    )
    btn4.pack(pady=6)

    btn5 = tk.Button(
        container,
        text="Peak Finder Tool",
        width=35,
        command=lambda: launch_script("peak-finder.py"),
    )
    btn5.pack(pady=6)

    btn6 = tk.Button(
        container,
        text="Data Inserter Tool",
        width=35,
        command=lambda: launch_script("data-inserter.py"),
    )
    btn6.pack(pady=6)

    # Separator before About button
    separator = tk.Frame(container, height=2, bd=1, relief='sunken')
    separator.pack(fill='x', pady=20)

    # About button
    about_btn = tk.Button(
        container,
        text="About This Toolkit",
        width=35,
        command=lambda: show_about(root),
        bg='#e7f3ff',
        relief='ridge'
    )
    about_btn.pack(pady=6)


def apply_window_icon(root: tk.Tk):
    project_dir = get_project_dir()
    ico = project_dir / "icon-png.ico"
    png = project_dir / "icon.png"

    try:
        if ico.exists():
            root.iconbitmap(default=str(ico))
        elif png.exists():
            img = tk.PhotoImage(file=str(png))
            root.iconphoto(True, img)
    except Exception:
        # If setting an icon fails, ignore silently.
        pass


def show_about(root: tk.Tk):
    """Show an About dialog with a brief overview and team credits."""
    about = tk.Toplevel(root)
    about.title("About :: Data Preparation Toolkit")
    about.geometry("800x520")

    # Try to apply window icon
    project_dir = get_project_dir()
    ico = project_dir / "icon-png.ico"
    try:
        if ico.exists():
            about.iconbitmap(default=str(ico))
    except Exception:
        pass

    header = tk.Label(about, text="Data Preparation Toolkit", font=("Segoe UI", 12, "bold"))
    header.pack(anchor="w", padx=14, pady=(12, 4))

    sub = tk.Label(about, text="Overview & Credits", font=("Segoe UI", 10))
    sub.pack(anchor="w", padx=14, pady=(0, 8))

    body = scrolledtext.ScrolledText(about, wrap=tk.WORD, font=('Consolas', 9), padx=15, pady=15)
    body.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 8))

    text = (
        "Overview\n"
        "────────\n"
        "This toolkit centralizes recurring measured-data tasks: loading and parsing raw files,\n"
        "segmenting data (ROI and threshold-based), sampling/re-sampling, and peak finding.\n"
        "\"Signal\" here is inclusive shorthand for any measured numeric dataset from sensors or\n"
        "instruments—force, torque, vibration, AE, surface profiles/height maps (e.g., laser or\n"
        "stylus scans), etc. The goal is to reduce duplication, speed iteration, and enable\n"
        "consistent, reproducible workflows across projects.\n\n"
        "Who We Are\n"
        "──────────\n"
        "• Angkush Kumar Ghosh – Lead Developer; Assistant Professor, Kitami Institute of Technology (Japan).\n"
        "• 小河原 悠 (Kogawara Yu) – Contributor and Tester; 4th-year undergraduate student (Machine Intelligence & Biomechanics Course, Kitami Institute of Technology).\n"
        "• Saman Fattahi – Contributor and Tester; Postdoctoral Researcher, KSF – Institute for Advanced Manufacturing, Furtwangen University (Germany).\n\n"
        "Why We Built This\n"
        "─────────────────\n"
        "Data preparation (measured datasets from sensors/instruments) shows up in nearly every project. By sharing a common, lightweight\n"
        "toolkit, we aim to streamline routine steps and keep experiments reproducible.\n"
    )

    body.insert("1.0", text)
    body.configure(state="disabled")

    btn = tk.Button(about, text="Close", command=about.destroy, padx=20, pady=5)
    btn.pack(pady=(10, 14))


def main():
    root = tk.Tk()
    apply_window_icon(root)
    build_ui(root)
    root.mainloop()


if __name__ == "__main__":
    main()
