import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import RectangleSelector
import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext
import os

class ROICutterApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Segmenter (ROI)")
        self.df = None
        self.file_path = None
        self.selected_range = {'xmin': None, 'xmax': None}

        # === Main Container ===
        container = tk.Frame(master, padx=15, pady=15)
        container.pack()

        # === Buttons ===
        tk.Button(container, text="Load File", command=self.load_file).pack(pady=5)
        
        dropdown_frame = tk.Frame(container)
        dropdown_frame.pack(pady=5)

        tk.Label(dropdown_frame, text="Select X:").grid(row=0, column=0, padx=5)
        self.x_col_menu = ttk.Combobox(dropdown_frame, state="readonly", width=20)
        self.x_col_menu.grid(row=0, column=1)

        tk.Label(dropdown_frame, text="Select Y:").grid(row=0, column=2, padx=5)
        self.y_col_menu = ttk.Combobox(dropdown_frame, state="readonly", width=20)
        self.y_col_menu.grid(row=0, column=3)

        tk.Button(container, text="Plot-Segment-Save", command=self.plot_and_cut).pack(pady=5)

        # === Log Box ===
        self.feedback = scrolledtext.ScrolledText(container, width=70, height=20, wrap=tk.WORD)
        self.feedback.pack(padx=10, pady=10)

        # === Help Section ===
        separator = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator.pack(fill='x', padx=10, pady=(15, 10))

        help_frame = tk.Frame(container)
        help_frame.pack(pady=(5, 10))

        tk.Button(help_frame, text="ℹ About This Tool", 
                 command=self.show_tool_help,
                 bg='#e7f3ff', relief='ridge', padx=8).pack()

    def log(self, msg):
        self.feedback.insert(tk.END, msg + "\n")
        self.feedback.see(tk.END)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not path:
            self.log("File loading cancelled.")
            return
        try:
            df = pd.read_csv(path)
            self.df = df
            self.file_path = path
            self.x_col_menu['values'] = df.columns.tolist()
            self.y_col_menu['values'] = df.columns.tolist()
            self.x_col_menu.set(df.columns[0])
            self.y_col_menu.set(df.columns[1])
            self.log(f"Loaded: {os.path.basename(path)}")
        except Exception as e:
            self.log(f"❌ Failed to load file: {e}")

    def plot_and_cut(self):
        if self.df is None or self.file_path is None:
            self.log("No file loaded.")
            return

        x_col = self.x_col_menu.get()
        y_col = self.y_col_menu.get()

        if x_col not in self.df.columns or y_col not in self.df.columns:
            self.log("Invalid column selection.")
            return

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(self.df[x_col], self.df[y_col], linewidth=0.8)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title("Drag to select, ENTER to save, ESC to cancel.")
        ax.grid(True)
        plt.tight_layout()

        def onselect(eclick, erelease):
            self.selected_range['xmin'], self.selected_range['xmax'] = sorted([eclick.xdata, erelease.xdata])
            self.log(f"Selected: {self.selected_range['xmin']:.4f} to {self.selected_range['xmax']:.4f}")
            self.log("Press ENTER to save or ESC to cancel.")

        def on_key(event):
            if event.key == 'enter':
                if self.selected_range['xmin'] is None:
                    self.log("⚠ No region selected yet.")
                    return
                xmin = self.selected_range['xmin']
                xmax = self.selected_range['xmax']
                segment = self.df[(self.df[x_col] >= xmin) & (self.df[x_col] <= xmax)][[x_col, y_col]]

                base_name = os.path.splitext(os.path.basename(self.file_path))[0]
                default_name = f"{base_name}_roi.txt"
                save_path = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    initialfile=default_name,
                    filetypes=[("Text Files", "*.txt")]
                )
                if save_path:
                    segment.to_csv(save_path, index=False)
                    self.log(f"✅ Saved: {save_path}")
                else:
                    self.log("Save cancelled.")
            elif event.key == 'escape':
                self.selected_range = {'xmin': None, 'xmax': None}
                self.log("Selection cancelled.")

        selector = RectangleSelector(
            ax, onselect,
            useblit=True,
            button=[1],
            minspanx=1e-6, minspany=1e-6,
            spancoords='data',
            interactive=True
        )
        fig.canvas.mpl_connect('key_press_event', on_key)
        plt.show()

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: ROI-Based Segmentation")
        help_window.geometry("650x450")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
ROI-BASED SEGMENTATION TOOL
============================

PURPOSE
───────
Manually select and extract a specific region of interest (ROI) from signal
using visual, interactive selection.

WORKFLOW
────────
1. Load File:
   • Select signal file (.txt format)
   • X and Y columns auto-populate

2. Plot-Segment-Save:
   • Plot window opens
   • Drag mouse to select ROI (creates selection box)
   • Adjust selection by dragging edges

3. Save:
   • Press ENTER to open save dialog
   • Press ESC to cancel and restart selection
   • Choose filename and location

OUTPUT
──────
• Text file (.txt) with comma-separated values
• Selected X-range and corresponding Y values
• Default filename: [original_name]_roi.txt

FEATURES
────────
• Visual control over extraction region
• Interactive selection adjustment
• Single-file focused workflow
• Precise event isolation
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)


# === Launch the App ===
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(r"icon-png.ico")
    app = ROICutterApp(root)
    root.mainloop()
