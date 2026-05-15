import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import RectangleSelector
import tkinter as tk
from tkinter import filedialog, scrolledtext
import os

class ROIMultiCutterApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Segmenter (ROI Multi-Channel)")
        self.df = None
        self.file_path = None
        self.selected_range = {'xmin': None, 'xmax': None}

        # === Main Container ===
        container = tk.Frame(master, padx=15, pady=15)
        container.pack()

        # === Load Button ===
        tk.Button(container, text="Load File", command=self.load_file, width=20).pack(pady=5)

        # === X Column Selection ===
        x_frame = tk.Frame(container)
        x_frame.pack(pady=5)
        tk.Label(x_frame, text="Select X:").pack(side='left', padx=5)
        self.x_var = tk.StringVar()
        self.x_menu = tk.OptionMenu(x_frame, self.x_var, "")
        self.x_menu.config(width=20)
        self.x_menu.pack(side='left')
        self.x_var.trace('w', self.on_x_column_changed)

        # === Y Columns Multi-Select ===
        y_frame = tk.Frame(container)
        y_frame.pack(pady=10)
        tk.Label(y_frame, text="Select Y:").pack(anchor='w')
        
        listbox_frame = tk.Frame(y_frame)
        listbox_frame.pack()
        
        scrollbar = tk.Scrollbar(listbox_frame, orient='vertical')
        self.y_listbox = tk.Listbox(listbox_frame, selectmode='multiple', 
                                     width=30, height=8, 
                                     yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.y_listbox.yview)
        self.y_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # === Action Buttons ===
        btn_frame = tk.Frame(container)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Select All", command=self.select_all_y).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Deselect All", command=self.deselect_all_y).pack(side='left', padx=5)
        
        tk.Button(container, text="Plot-Segment-Save",
              command=self.plot_and_cut, width=18).pack(pady=10)

        # === Log Box ===
        tk.Label(container, text="Log:").pack(anchor='w', pady=(10, 3))
        self.feedback = scrolledtext.ScrolledText(container, width=60, height=12, wrap=tk.WORD)
        self.feedback.pack(pady=5)

        # === Help Section ===
        separator = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator.pack(fill='x', padx=10, pady=(15, 10))

        tk.Button(container, text="ℹ About This Tool", 
                 command=self.show_tool_help,
                 bg='#e7f3ff', relief='ridge', padx=8).pack(pady=5)

    def log(self, msg):
        self.feedback.insert(tk.END, msg + "\n")
        self.feedback.see(tk.END)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt *.csv"), ("All Files", "*.*")])
        if not path:
            self.log("File loading cancelled.")
            return
        try:
            df = pd.read_csv(path)
            self.df = df
            self.file_path = path
            
            # Populate X column menu
            columns = df.columns.tolist()
            menu = self.x_menu['menu']
            menu.delete(0, 'end')
            for col in columns:
                menu.add_command(label=col, command=lambda value=col: self.x_var.set(value))
            self.x_var.set(columns[0])
            
            self.log(f"Loaded: {os.path.basename(path)} ({len(df)} rows, {len(columns)} columns)")
        except Exception as e:
            self.log(f"❌ Failed to load file: {e}")

    def on_x_column_changed(self, *args):
        """Update Y column listbox when X column changes."""
        if self.df is None:
            return
        
        x_col = self.x_var.get()
        if not x_col:
            return
        
        # Clear and repopulate Y listbox with all columns except X
        self.y_listbox.delete(0, tk.END)
        for col in self.df.columns:
            if col != x_col:
                self.y_listbox.insert(tk.END, col)

    def select_all_y(self):
        self.y_listbox.select_set(0, tk.END)

    def deselect_all_y(self):
        self.y_listbox.select_clear(0, tk.END)

    def plot_and_cut(self):
        if self.df is None or self.file_path is None:
            self.log("No file loaded.")
            return

        x_col = self.x_var.get()
        if not x_col:
            self.log("Please select X column.")
            return

        selected_indices = self.y_listbox.curselection()
        if not selected_indices:
            self.log("Please select at least one Y column.")
            return

        y_cols = [self.y_listbox.get(i) for i in selected_indices]
        
        self.log(f"Plotting {len(y_cols)} subplots: X={x_col}, Y={', '.join(y_cols)}")

        # Create subplots (shared X axis for synchronized zoom/pan)
        num_plots = len(y_cols)
        fig, axes = plt.subplots(num_plots, 1, figsize=(12, 3*num_plots), sharex=True)
        
        # Handle single subplot case (axes is not array)
        if num_plots == 1:
            axes = [axes]
        
        # Plot each Y column
        for i, (ax, y_col) in enumerate(zip(axes, y_cols)):
            ax.plot(self.df[x_col], self.df[y_col], linewidth=0.8)
            ax.set_ylabel(y_col)
            ax.grid(True)
            if i == 0:
                ax.set_title("Drag to select, ENTER to save, ESC to cancel.")
        
        axes[-1].set_xlabel(x_col)
        plt.tight_layout()

        # Rectangle selector on first subplot (applies to all via shared X)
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
                
                # Extract segment for X column + all selected Y columns
                mask = (self.df[x_col] >= xmin) & (self.df[x_col] <= xmax)
                columns_to_save = [x_col] + y_cols
                segment = self.df.loc[mask, columns_to_save]

                base_name = os.path.splitext(os.path.basename(self.file_path))[0]
                default_name = f"{base_name}_roi_multi.txt"
                save_path = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    initialfile=default_name,
                    filetypes=[("Text Files", "*.txt"), ("CSV Files", "*.csv")]
                )
                if save_path:
                    segment.to_csv(save_path, index=False)
                    self.log(f"✅ Saved: {save_path} ({len(segment)} rows, {len(columns_to_save)} columns)")
                    plt.close(fig)
                else:
                    self.log("Save cancelled.")
                    
            elif event.key == 'escape':
                self.selected_range = {'xmin': None, 'xmax': None}
                self.log("Selection cancelled.")

        # Attach selector to all subplots with visible styling
        selectors = []
        for ax in axes:
            selector = RectangleSelector(
                ax, onselect,
                useblit=True,
                button=[1],
                minspanx=1e-6, minspany=1e-6,
                spancoords='data',
                interactive=True,
                props=dict(facecolor='red', edgecolor='red', alpha=0.3, fill=True),
                handle_props=dict(color='red', alpha=0.7)
            )
            selectors.append(selector)
        
        fig.canvas.mpl_connect('key_press_event', on_key)
        plt.show()

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: ROI Multi-Channel Segmentation")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
ROI Multi-Channel SEGMENTATION TOOL
===================================

PURPOSE
───────
Select region of interest (ROI) once and extract multiple signal columns
simultaneously with perfect alignment. Visualize all signals in synchronized
subplots for accurate multi-channel segmentation.

WORKFLOW
────────
1. Load File:
   • Select signal file (.txt or .csv)
   • All columns auto-populate

2. Select Columns:
   • X Column: shared abscissa (e.g. time, position)
   • Y Columns: select multiple ordinates (e.g. Fx, Fy, Fz)
   • Use Select All/Deselect All for convenience

3. Plot & Segment:
   • Opens multi-subplot window
   • One subplot per selected Y column
   • All subplots share X axis (synchronized zoom/pan)

4. ROI Selection:
   • Drag selection box on any subplot
   • Same X-range applies to all signals automatically
   • Visual comparison across all channels

5. Save:
   • Press ENTER to save
   • Press ESC to cancel selection
   • Output contains X + all selected Y columns for same range

OUTPUT
──────
• Text file with comma-separated values
• X column + all selected Y columns
• All signals perfectly aligned (same X-range)
• Default filename: [original_name]_roi_multi.txt

KEY FEATURES
────────────
• Multi-channel segmentation with single ROI selection
• Synchronized subplot visualization
• Zoom/pan applies to all subplots together
• Perfect alignment across all signals
• No manual repetition needed
• Compare signal patterns before selection

WHEN TO USE
───────────
• Multi-sensor data with synchronized acquisition
• Need same X-range across multiple signals
• Avoid manual selection errors from repetition
• Visual comparison of multiple channels required
• Multiple ordinates sharing common abscissa
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)


# === Launch the App ===
if __name__ == "__main__":
    root = tk.Tk()
    try:
        root.iconbitmap(r"icon-png.ico")
    except:
        pass
    app = ROIMultiCutterApp(root)
    root.mainloop()
