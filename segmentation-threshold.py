import tkinter as tk
from tkinter import filedialog, ttk, messagebox, scrolledtext
import pandas as pd
import numpy as np
import os
import threading

class ForceSegmentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Segmenter (Rule/Threshold)")

        # === Main Container ===
        self.container = tk.Frame(root, padx=15, pady=15)
        self.container.pack()

        # === INPUT FOLDER ===
        tk.Label(self.container, text="Input Folder:").grid(row=0, column=0, sticky='e',padx=5, pady=5)
        self.input_entry = tk.Entry(self.container, width=50)
        self.input_entry.grid(row=0, column=1)
        tk.Button(self.container, text="Browse", command=self.browse_input).grid(row=0, column=2,padx=5, pady=5)

        # === OUTPUT FOLDER ===
        tk.Label(self.container, text="Output Folder:").grid(row=1, column=0, sticky='e',padx=5, pady=5)
        self.output_entry = tk.Entry(self.container, width=50)
        self.output_entry.grid(row=1, column=1)
        tk.Button(self.container, text="Browse", command=self.browse_output).grid(row=1, column=2,padx=5, pady=5)

        # === PARAMETERS ===
        self.add_param("Threshold", "10.0", 2)
        self.add_param("Search Window", "6000", 3)
        self.add_param("Start Padding", "5000", 4)
        self.add_param("End Padding", "6000", 5)

        # === COLUMN SELECTION ===
        tk.Label(self.container, text="X/Abscissa Column:").grid(row=6, column=0, sticky='e',padx=5, pady=5)
        self.x_col_menu = ttk.Combobox(self.container, state='readonly', width=30)
        self.x_col_menu.grid(row=6, column=1, columnspan=2, sticky='w',padx=5, pady=5)

        tk.Label(self.container, text="Data Column:").grid(row=7, column=0, sticky='e',padx=5, pady=5)
        self.data_col_menu = ttk.Combobox(self.container, state='readonly', width=30)
        self.data_col_menu.grid(row=7, column=1, columnspan=2, sticky='w',padx=5, pady=5)

        tk.Button(self.container, text="Start Segmentation", command=self.start_thread).grid(row=8, column=1, pady=5)

        # === PROGRESS + BUTTON ===
        self.progress = ttk.Progressbar(self.container, length=400, mode='determinate')
        self.progress.grid(row=9, column=0, columnspan=3, pady=5)

        self.status_label = tk.Label(self.container, text="")
        self.status_label.grid(row=10, column=0, columnspan=3)

        # === HELP SECTION ===
        separator = tk.Frame(self.container, height=2, bd=1, relief='sunken')
        separator.grid(row=11, column=0, columnspan=3, sticky='ew', pady=(15, 10))

        help_frame = tk.Frame(self.container)
        help_frame.grid(row=12, column=0, columnspan=3, pady=(5, 10))
        tk.Button(help_frame, text="ℹ About This Tool", command=self.show_tool_help, bg='#e7f3ff', relief='ridge').pack()

    '''
    def add_param(self, label, default, row):
        tk.Label(self.root, text=label).grid(row=row, column=0, sticky='e',padx=5, pady=5)
        entry = tk.Entry(self.root)
        entry.insert(0, default)
        entry.grid(row=row, column=1)
        setattr(self, label.split()[0].lower() + "_entry", entry)
    '''

    def add_param(self, label, default, row):
        tk.Label(self.container, text=label).grid(row=row, column=0, sticky='e', padx=5, pady=5)
        entry = tk.Entry(self.container)
        entry.insert(0, default)
        entry.grid(row=row, column=1)
        clean_label = label.strip().lower().replace(" ", "_")
        setattr(self, f"{clean_label}_entry", entry)

    def browse_input(self):
        path = filedialog.askdirectory()
        if path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, path)
            try:
                files = [f for f in os.listdir(path) if f.endswith('.csv') or f.endswith('.txt')]
                if not files:
                    raise ValueError("No CSV files found.")
                df = pd.read_csv(os.path.join(path, files[0]))
                headers = list(df.columns)
                self.x_col_menu['values'] = headers
                self.data_col_menu['values'] = headers
                if len(headers) >= 2:
                    self.x_col_menu.set(headers[0])
                    self.data_col_menu.set(headers[1])
            except Exception as e:
                messagebox.showerror("Header Error", f"Failed to read headers:\n{e}")

    def browse_output(self):
        path = filedialog.askdirectory()
        if path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, path)

    def start_thread(self):
        threading.Thread(target=self.process_all, daemon=True).start()

    def process_all(self):
        input_path = self.input_entry.get()
        output_path = self.output_entry.get()
        threshold = float(self.threshold_entry.get())          
        window_size = int(self.search_window_entry.get())        
        start_pad = int(self.start_padding_entry.get())          
        end_pad = int(self.end_padding_entry.get())  
        x_col = self.x_col_menu.get()
        data_col = self.data_col_menu.get()

        if not x_col or not data_col:
            messagebox.showerror("Missing Columns", "Please select both X/abscissa and data columns.")
            return

        self.progress['value'] = 0
        self.status_label.config(text="Segmentation started...")

        files = [f for f in os.listdir(input_path) if f.endswith('.csv') or f.endswith('.txt')]
        total = len(files)

        for idx, filename in enumerate(files):
            full_path = os.path.join(input_path, filename)
            base_name = os.path.splitext(filename)[0]

            try:
                df = pd.read_csv(full_path)
                if x_col not in df.columns or data_col not in df.columns:
                    print(f"[Skipping] Required columns not found in {filename}")
                    continue

                x_data = df[x_col].to_numpy()
                force_data = df[data_col].to_numpy()
                num_points = len(force_data)

                mountains = []
                cur = 0
                while cur < num_points:
                    try:
                        trig = np.where(force_data[cur:] > threshold)[0][0] + cur
                    except IndexError:
                        break
                    start = max(0, trig - start_pad)
                    end_pos = trig
                    while True:
                        win_start = end_pos + 1
                        win_end = min(win_start + window_size, num_points)
                        if win_start >= win_end:
                            break
                        window = force_data[win_start:win_end]
                        above = np.where(window > threshold)[0]
                        if len(above) > 0:
                            end_pos = win_start + above[-1]
                        else:
                            break
                    final_end = min(end_pos + end_pad, num_points)
                    mountains.append((start, final_end))
                    cur = end_pos + 1

                # === Save Segments ===
                out_folder = os.path.join(output_path, f"{base_name}-part")
                os.makedirs(out_folder, exist_ok=True)
                for j, (s, e) in enumerate(mountains):
                    out_name = f"{base_name}-{j+1}.txt"
                    out_path = os.path.join(out_folder, out_name)
                    df_segment = df[[x_col, data_col]].iloc[s:e]
                    df_segment.to_csv(out_path, index=False)

            except Exception as e:
                print(f"[Error] {filename}: {e}")

            self.progress['value'] = (idx + 1) / total * 100
            self.status_label.config(text=f"Segmented {idx + 1}/{total}: {filename}")

        self.status_label.config(text="✅ Segmentation complete.")

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.root)
        help_window.title("About :: Rule/Threshold-Based Segmentation")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
RULE/THRESHOLD-BASED SEGMENTATION TOOL
==================================

PURPOSE
───────
Batch process signal files using threshold-based segmentation.
Automatically detect and extract signal regions exceeding a threshold.

WORKFLOW
────────
1. Select Folders:
   • Input Folder: signal files (.txt or .csv)
   • Output Folder: segmented results

2. Configure Parameters:
   • Threshold: minimum value triggering segment detection
   • Search Window: points to look ahead for signal continuation
   • Start Padding: points before threshold crossing
   • End Padding: points after signal drops below threshold

3. Select Columns:
    • X/Abscissa Column and Data Column
    • Auto-populated from first file

4. Start Segmentation:
   • Monitor progress bar and status

PARAMETERS
──────────
Threshold:
  • Signal value indicating event start
  • Example: 10.0 for force (Newtons)

Search Window:
  • Look-ahead points after threshold crossing
  • Larger values catch longer events but may merge separate ones

Start Padding:
  • Points included before threshold crossing
  • Captures signal rise time and baseline

End Padding:
  • Points included after signal drops below threshold
  • Captures signal fall time and return to baseline

OUTPUT
──────
• Subfolder per input file: [filename]-part
• Segments: [filename]-1.txt, [filename]-2.txt, etc.
• Contains selected X/abscissa and data columns
• Format: comma-separated values (.txt)

FEATURES
────────
• Batch processing with consistent rules
• Automated event detection
• Configurable padding for context
• Output organized by source file
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)

# === Start UI ===
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(r"icon-png.ico")
    app = ForceSegmentApp(root)
    root.mainloop()
