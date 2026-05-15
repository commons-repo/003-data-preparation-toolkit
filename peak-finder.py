import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext, messagebox
import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
import threading
from scipy.signal import find_peaks

class PeakFinderApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Peak Finder")
        self.df = None
        self.file_path = None
        self.peaks_df = None

        # === Main Container ===
        container = tk.Frame(master, padx=15, pady=15)
        container.pack()

        # === Load File ===
        load_frame = tk.Frame(container)
        load_frame.grid(row=0, column=0, columnspan=4, sticky='w', padx=5, pady=5)
        
        tk.Button(load_frame, text="Load File", command=self.load_file).pack(side='left', padx=(0, 10))
        self.file_label = tk.Label(load_frame, text="No file loaded", fg="gray", anchor='w')
        self.file_label.pack(side='left', fill='x', expand=True)

        # === Column Selection ===
        col_frame = tk.Frame(container)
        col_frame.grid(row=1, column=0, columnspan=4, sticky='w', padx=5, pady=5)
        
        tk.Label(col_frame, text="Select X:").pack(side='left', padx=(0, 5))
        self.x_col_menu = ttk.Combobox(col_frame, state='readonly', width=20)
        self.x_col_menu.pack(side='left', padx=(0, 15))

        tk.Label(col_frame, text="Select Y:").pack(side='left', padx=(0, 5))
        self.y_col_menu = ttk.Combobox(col_frame, state='readonly', width=20)
        self.y_col_menu.pack(side='left', padx=(0, 15))

        tk.Button(col_frame, text="Plot Data", command=self.plot_data).pack(side='left')

        # === Parameters Header with Help Button ===
        param_header_frame = tk.Frame(container)
        param_header_frame.grid(row=2, column=0, columnspan=4, sticky='w', padx=5, pady=(10, 5))
        
        tk.Label(param_header_frame, text="Peak Detection Parameters:").pack(side='left')
        tk.Button(param_header_frame, text="ℹ Help", command=self.show_help, 
                 bg='#e7f3ff', relief='ridge', padx=8).pack(side='left', padx=(10, 0))

        # === Parameter Inputs ===
        params_frame = tk.Frame(container)
        params_frame.grid(row=3, column=0, columnspan=4, sticky='w', padx=20, pady=5)

        # Prominence
        tk.Label(params_frame, text="Prominence (optional):").grid(row=0, column=0, sticky='w', pady=3)
        self.prominence_entry = tk.Entry(params_frame, width=12)
        self.prominence_entry.grid(row=0, column=1, sticky='w', padx=(5, 20))

        # Distance
        tk.Label(params_frame, text="Distance (optional):").grid(row=0, column=2, sticky='w', pady=3)
        self.distance_entry = tk.Entry(params_frame, width=12)
        self.distance_entry.grid(row=0, column=3, sticky='w', padx=5)

        # Height
        tk.Label(params_frame, text="Height (optional):").grid(row=1, column=0, sticky='w', pady=3)
        self.height_entry = tk.Entry(params_frame, width=12)
        self.height_entry.grid(row=1, column=1, sticky='w', padx=(5, 20))

        # Width
        tk.Label(params_frame, text="Width (optional):").grid(row=1, column=2, sticky='w', pady=3)
        self.width_entry = tk.Entry(params_frame, width=12)
        self.width_entry.grid(row=1, column=3, sticky='w', padx=5)

        # === Peak Type Selection ===
        tk.Label(container, text="Peak Type:").grid(row=4, column=0, sticky='w', padx=5, pady=(10, 5))
        
        type_frame = tk.Frame(container)
        type_frame.grid(row=5, column=0, columnspan=4, sticky='w', padx=20, pady=5)
        
        self.peak_type_var = tk.StringVar(value="maxima")
        tk.Radiobutton(type_frame, text="Maxima (upward peaks)", variable=self.peak_type_var, 
                      value="maxima").pack(side='left', padx=(0, 15))
        tk.Radiobutton(type_frame, text="Minima (downward peaks)", variable=self.peak_type_var, 
                      value="minima").pack(side='left', padx=(0, 15))
        tk.Radiobutton(type_frame, text="Both (maxima + minima)", variable=self.peak_type_var, 
                      value="both").pack(side='left')

        # === Action Buttons ===
        button_frame = tk.Frame(container)
        button_frame.grid(row=6, column=0, columnspan=4, sticky='w', padx=5, pady=10)
        
        tk.Button(button_frame, text="Preview Peaks", command=self.preview_peaks).pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="Save Peaks", command=self.save_peaks).pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="Batch Process", command=self.open_batch_window, bg='#ffe7cc', relief='ridge').pack(side='left')

        # === Log Box ===
        tk.Label(container, text="Log:").grid(row=7, column=0, sticky='nw', pady=5)
        self.log_box = scrolledtext.ScrolledText(container, width=70, height=10, wrap=tk.WORD)
        self.log_box.grid(row=8, column=0, columnspan=4, padx=5, pady=5)

        # === HELP SECTION ===
        separator = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator.grid(row=9, column=0, columnspan=4, sticky='ew', pady=(15, 10))

        help_frame = tk.Frame(container)
        help_frame.grid(row=10, column=0, columnspan=4, pady=(5, 10))
        tk.Button(help_frame, text="ℹ About This Tool", command=self.show_tool_help, bg='#e7f3ff', relief='ridge').pack()

    def log(self, msg):
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)

    def show_help(self):
        help_window = tk.Toplevel(self.master)
        help_window.title("Peak Detection Parameters - Help")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
PEAK DETECTION PARAMETERS GUIDE
================================

All parameters are OPTIONAL. Leave blank to ignore that parameter.

1. PROMINENCE (float ≥ 0)
   ─────────────────────
   • What: How much a peak "stands out" from surrounding baseline
   • Think: Vertical distance from peak to lowest nearby valley
   • Example: prominence=2.0 means peak must rise ≥2.0 units above nearby valleys
   • When to use: MOST IMPORTANT - filters noise and small fluctuations
   • Typical values: 0.1 to 10 (depends on signal scale)

2. DISTANCE (integer ≥ 1)
   ─────────────────────
   • What: Minimum number of samples between consecutive peaks
   • Example: distance=50 means at least 50 data points between peaks
   • When to use: Avoid detecting multiple peaks on same feature
   • Typical values: 5 to 100 (depends on sampling rate)

3. HEIGHT (float ≥ 0)
   ──────────────────
   • What: Minimum Y-value a peak must have
   • Example: height=10 means only detect peaks with Y ≥ 10
   • When to use: Filter by absolute threshold (e.g., force > 50N)
   • Typical values: Depends on your Y-axis range

4. WIDTH (float ≥ 0)
   ─────────────────
   • What: Minimum peak width at half-prominence (in samples)
   • Example: width=10 means peak must be ≥10 samples wide
   • When to use: Filter narrow spikes, find sustained peaks
   • Typical values: 3 to 50

PEAK TYPES
──────────
• Maxima: Find local maxima (upward peaks)
• Minima: Find local minima (downward peaks/valleys)
• Both: Find all local extrema (maxima + minima)

EXAMPLES
────────
• Noisy force signal: prominence=5.0, distance=20
• Clean acceleration: prominence=0.5, distance=10
• Threshold detection: height=100, prominence=2.0
• Wide peaks only: prominence=1.0, width=15
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')  # Make read-only

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt *.csv"), ("All Files", "*.*")])
        if not path:
            self.log("File loading cancelled.")
            return
        try:
            self.df = pd.read_csv(path)
            self.file_path = path
            self.file_label.config(text=os.path.basename(path), fg="black")
            
            columns = list(self.df.columns)
            self.x_col_menu['values'] = columns
            self.y_col_menu['values'] = columns
            if len(columns) >= 2:
                self.x_col_menu.set(columns[0])
                self.y_col_menu.set(columns[1])
            elif len(columns) == 1:
                self.x_col_menu.set(columns[0])
                self.y_col_menu.set(columns[0])
            
            self.log(f"Loaded: {os.path.basename(path)} ({len(self.df)} rows, {len(columns)} columns)")
        except Exception as e:
            messagebox.showerror("Load Error", f"Failed to load file:\n{e}")
            self.log(f"❌ Load failed: {e}")

    def plot_data(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return

        x_col = self.x_col_menu.get()
        y_col = self.y_col_menu.get()

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showerror("Column Error", "Invalid columns selected.")
            return

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(self.df[x_col], self.df[y_col], linewidth=1, color='blue')
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(f"{y_col} vs {x_col}")
        plt.tight_layout()
        plt.show()
        self.log(f"Plotted: {y_col} vs {x_col}")

    def detect_peaks(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return None

        x_col = self.x_col_menu.get()
        y_col = self.y_col_menu.get()

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showerror("Column Error", "Invalid columns selected.")
            return None

        y_data = self.df[y_col].to_numpy()
        peak_type = self.peak_type_var.get()

        # Build kwargs from user inputs
        kwargs = {}
        
        try:
            # Prominence (float)
            prom_text = self.prominence_entry.get().strip()
            if prom_text:
                prom_val = float(prom_text)
                if prom_val < 0:
                    messagebox.showerror("Invalid Input", "Prominence must be ≥ 0")
                    return None
                kwargs['prominence'] = prom_val

            # Distance (integer)
            dist_text = self.distance_entry.get().strip()
            if dist_text:
                dist_val = int(dist_text)
                if dist_val < 1:
                    messagebox.showerror("Invalid Input", "Distance must be ≥ 1")
                    return None
                kwargs['distance'] = dist_val

            # Height (float)
            height_text = self.height_entry.get().strip()
            if height_text:
                height_val = float(height_text)
                if height_val < 0:
                    messagebox.showerror("Invalid Input", "Height must be ≥ 0")
                    return None
                kwargs['height'] = height_val

            # Width (float)
            width_text = self.width_entry.get().strip()
            if width_text:
                width_val = float(width_text)
                if width_val < 0:
                    messagebox.showerror("Invalid Input", "Width must be ≥ 0")
                    return None
                kwargs['width'] = width_val

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid numeric input:\n{e}")
            return None

        # Detect peaks based on type
        try:
            if peak_type == "maxima":
                peaks, _ = find_peaks(y_data, **kwargs)
                peak_indices = peaks
                peak_labels = ['maxima'] * len(peaks)
            
            elif peak_type == "minima":
                peaks, _ = find_peaks(-y_data, **kwargs)
                peak_indices = peaks
                peak_labels = ['minima'] * len(peaks)
            
            else:  # both
                max_peaks, _ = find_peaks(y_data, **kwargs)
                min_peaks, _ = find_peaks(-y_data, **kwargs)
                peak_indices = np.sort(np.concatenate([max_peaks, min_peaks]))
                peak_labels = []
                for idx in peak_indices:
                    if idx in max_peaks:
                        peak_labels.append('maxima')
                    else:
                        peak_labels.append('minima')

            if len(peak_indices) == 0:
                messagebox.showinfo("No Peaks Found", 
                                   "No peaks detected with current parameters.\n"
                                   "Try relaxing the constraints (lower values or leave fields blank).")
                return None

            # Create DataFrame with peaks
            peaks_data = {
                'original_index': peak_indices,
                x_col: self.df[x_col].iloc[peak_indices].values,
                y_col: self.df[y_col].iloc[peak_indices].values,
                'peak_type': peak_labels
            }
            peaks_df = pd.DataFrame(peaks_data)

            return {
                'df': peaks_df,
                'x_col': x_col,
                'y_col': y_col,
                'indices': peak_indices,
                'labels': peak_labels,
                'kwargs': kwargs
            }

        except Exception as e:
            messagebox.showerror("Peak Detection Error", f"Failed to detect peaks:\n{e}")
            return None

    def preview_peaks(self):
        result = self.detect_peaks()
        if result is None:
            return

        self.peaks_df = result['df']
        x_col = result['x_col']
        y_col = result['y_col']
        indices = result['indices']
        labels = result['labels']

        self.log(f"✓ Detected {len(indices)} peaks")
        
        # Count by type
        max_count = labels.count('maxima')
        min_count = labels.count('minima')
        if max_count > 0 and min_count > 0:
            self.log(f"  ({max_count} maxima, {min_count} minima)")

        # Plot
        fig, ax = plt.subplots(figsize=(10, 5))

        # Original signal
        ax.plot(self.df[x_col], self.df[y_col], linewidth=1, color='blue', label='Original Signal')

        # Plot peaks by type
        for idx, label in zip(indices, labels):
            color = 'red' if label == 'maxima' else 'darkblue'
            marker = '^' if label == 'maxima' else 'v'
            ax.plot(self.df[x_col].iloc[idx], self.df[y_col].iloc[idx], 
                   marker=marker, markersize=8, color=color, 
                   label=f'{label.capitalize()}' if idx == indices[0] or (label == 'minima' and labels[0] == 'maxima' and idx == indices[labels.index('minima')]) else '')

        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(f"Peak Detection Results ({len(indices)} peaks)")
        
        # Remove duplicate labels in legend
        handles, labels_legend = ax.get_legend_handles_labels()
        by_label = dict(zip(labels_legend, handles))
        ax.legend(by_label.values(), by_label.keys())
        
        plt.tight_layout()
        plt.show()

    def save_peaks(self):
        result = self.detect_peaks()
        if result is None:
            return

        peaks_df = result['df']
        
        # Drop peak_type column for saving (keep only original_index, X, Y)
        save_df = peaks_df.drop(columns=['peak_type'])

        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        default_name = f"{base_name}_peaks.txt"

        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=default_name,
            filetypes=[("Text Files", "*.txt"), ("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if save_path:
            try:
                save_df.to_csv(save_path, index=False)
                self.log(f"✅ Saved: {os.path.basename(save_path)} ({len(save_df)} peaks)")
                messagebox.showinfo("Success", f"Peak data saved to:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file:\n{e}")
                self.log(f"❌ Save failed: {e}")
        else:
            self.log("Save cancelled.")

    def open_batch_window(self):
        """Open batch processing window."""
        batch_win = tk.Toplevel(self.master)
        batch_win.title("Batch Process - Peak Finder")
        batch_win.geometry("580x420")
        
        try:
            batch_win.iconbitmap(r"icon-png.ico")
        except:
            pass

        container = tk.Frame(batch_win, padx=15, pady=15)
        container.pack(fill=tk.BOTH, expand=True)

        # Input Folder
        tk.Label(container, text="Input Folder:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        input_entry = tk.Entry(container, width=50)
        input_entry.grid(row=0, column=1, padx=5)
        tk.Button(container, text="Browse", command=lambda: self.browse_folder(input_entry)).grid(row=0, column=2, padx=5)

        # Output Folder
        tk.Label(container, text="Output Folder:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        output_entry = tk.Entry(container, width=50)
        output_entry.grid(row=1, column=1, padx=5)
        tk.Button(container, text="Browse", command=lambda: self.browse_folder(output_entry)).grid(row=1, column=2, padx=5)

        # Info Label
        info_label = tk.Label(container, text="Uses current peak settings from main window",
                             fg="blue", font=('Arial', 9, 'italic'))
        info_label.grid(row=2, column=0, columnspan=3, pady=10)

        # Start Button
        start_btn = tk.Button(container, text="Start Batch Processing",
                             command=lambda: self.start_batch_processing(input_entry.get(), output_entry.get(),
                                                                         progress_bar, status_label, log_text))
        start_btn.grid(row=3, column=1, pady=10)

        # Progress Bar
        progress_bar = ttk.Progressbar(container, length=400, mode='determinate')
        progress_bar.grid(row=4, column=0, columnspan=3, pady=10)

        # Status Label
        status_label = tk.Label(container, text="", fg="black")
        status_label.grid(row=5, column=0, columnspan=3)

        # Log
        tk.Label(container, text="Log:").grid(row=6, column=0, sticky='nw', padx=5, pady=5)
        log_text = scrolledtext.ScrolledText(container, width=70, height=10, wrap=tk.WORD)
        log_text.grid(row=7, column=0, columnspan=3, padx=10, pady=(5, 20))

    def browse_folder(self, entry_widget):
        """Browse and select folder."""
        folder = filedialog.askdirectory()
        if folder:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, folder)

    def start_batch_processing(self, input_folder, output_folder, progress_bar, status_label, log_text):
        """Start batch processing in a separate thread."""
        if not input_folder or not output_folder:
            messagebox.showwarning("Missing Folders", "Please select both input and output folders.")
            return

        if not os.path.isdir(input_folder):
            messagebox.showerror("Invalid Input", "Input folder does not exist.")
            return

        if not os.path.isdir(output_folder):
            try:
                os.makedirs(output_folder, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Output Error", f"Cannot create output folder:\n{e}")
                return

        thread = threading.Thread(target=self.batch_process_files,
                                  args=(input_folder, output_folder, progress_bar, status_label, log_text),
                                  daemon=True)
        thread.start()

    def batch_process_files(self, input_folder, output_folder, progress_bar, status_label, log_text):
        """Process all files in the input folder using current peak settings."""
        # Build kwargs from current inputs
        kwargs = {}
        peak_type = self.peak_type_var.get()

        try:
            prom_text = self.prominence_entry.get().strip()
            if prom_text:
                prom_val = float(prom_text)
                if prom_val < 0:
                    messagebox.showerror("Invalid Input", "Prominence must be ≥ 0")
                    return
                kwargs['prominence'] = prom_val

            dist_text = self.distance_entry.get().strip()
            if dist_text:
                dist_val = int(dist_text)
                if dist_val < 1:
                    messagebox.showerror("Invalid Input", "Distance must be ≥ 1")
                    return
                kwargs['distance'] = dist_val

            height_text = self.height_entry.get().strip()
            if height_text:
                height_val = float(height_text)
                if height_val < 0:
                    messagebox.showerror("Invalid Input", "Height must be ≥ 0")
                    return
                kwargs['height'] = height_val

            width_text = self.width_entry.get().strip()
            if width_text:
                width_val = float(width_text)
                if width_val < 0:
                    messagebox.showerror("Invalid Input", "Width must be ≥ 0")
                    return
                kwargs['width'] = width_val

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid numeric input:\n{e}")
            return

        files = [f for f in os.listdir(input_folder) if f.endswith('.txt') or f.endswith('.csv')]
        if not files:
            messagebox.showinfo("No Files", "No .txt or .csv files found in input folder.")
            return

        total = len(files)
        progress_bar['maximum'] = total
        progress_bar['value'] = 0
        log_text.insert(tk.END, f"Found {total} files to process...\n")
        log_text.see(tk.END)

        successful = 0
        failed = 0

        for idx, filename in enumerate(files):
            input_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]
            output_filename = f"{base_name}_peaks.txt"
            output_path = os.path.join(output_folder, output_filename)

            try:
                df = pd.read_csv(input_path)
                columns = list(df.columns)
                if len(columns) < 2:
                    log_text.insert(tk.END, f"⚠ Skipping {filename}: Less than 2 columns\n")
                    failed += 1
                    progress_bar['value'] = idx + 1
                    status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")
                    log_text.see(tk.END)
                    continue

                x_col = columns[0]
                y_col = columns[1]
                y_data = df[y_col].to_numpy()

                # Detect peaks
                if peak_type == "maxima":
                    peaks, _ = find_peaks(y_data, **kwargs)
                    peak_indices = peaks
                    peak_labels = ['maxima'] * len(peaks)
                elif peak_type == "minima":
                    peaks, _ = find_peaks(-y_data, **kwargs)
                    peak_indices = peaks
                    peak_labels = ['minima'] * len(peaks)
                else:  # both
                    max_peaks, _ = find_peaks(y_data, **kwargs)
                    min_peaks, _ = find_peaks(-y_data, **kwargs)
                    peak_indices = np.sort(np.concatenate([max_peaks, min_peaks]))
                    peak_labels = []
                    for idx_peak in peak_indices:
                        if idx_peak in max_peaks:
                            peak_labels.append('maxima')
                        else:
                            peak_labels.append('minima')

                if len(peak_indices) == 0:
                    log_text.insert(tk.END, f"⚠ Skipping {filename}: No peaks detected\n")
                    failed += 1
                else:
                    peaks_data = {
                        'original_index': peak_indices,
                        x_col: df[x_col].iloc[peak_indices].values,
                        y_col: df[y_col].iloc[peak_indices].values,
                        'peak_type': peak_labels
                    }
                    peaks_df = pd.DataFrame(peaks_data)
                    save_df = peaks_df.drop(columns=['peak_type'])
                    save_df.to_csv(output_path, index=False)
                    log_text.insert(tk.END, f"✅ {filename}: {len(peak_indices)} peaks\n")
                    successful += 1

            except Exception as e:
                log_text.insert(tk.END, f"❌ Error processing {filename}: {e}\n")
                failed += 1

            progress_bar['value'] = idx + 1
            status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")
            log_text.see(tk.END)

        status_label.config(text=f"✅ Complete: {successful} successful, {failed} failed")
        log_text.insert(tk.END, f"\n{'='*50}\n")
        log_text.insert(tk.END, f"Batch processing complete!\n")
        log_text.insert(tk.END, f"Successful: {successful}\n")
        log_text.insert(tk.END, f"Failed: {failed}\n")
        log_text.see(tk.END)

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: Peak Finder")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
PEAK FINDER TOOL
================

PURPOSE
───────
Automatically detect and extract local maxima (upward peaks), minima (downward
peaks/valleys), or both from signal data using scipy's peak detection algorithm.

TYPICAL WORKFLOW
────────────────
1. Click "Load File" → select your signal file (.txt or .csv)
2. Select X and Y columns from dropdowns
3. Optional: Click "Plot Data" to visualize the signal first
4. Choose Peak Type:
   • Maxima: Detect upward peaks only
   • Minima: Detect downward peaks/valleys only
   • Both: Detect all local extrema (maxima + minima)
5. Configure detection parameters (all optional):
   • Click "ℹ Help" next to parameters for detailed explanations
   • Start with Prominence only (e.g., 1.0), leave others blank
   • Adjust based on preview results
6. Click "Preview Peaks" → see detected peaks overlaid on signal
   • Maxima shown as red upward triangles (^)
   • Minima shown as blue downward triangles (v)
7. If results look good, click "Save Peaks"
   • If too many/few peaks, adjust parameters and preview again

KEY CONCEPTS
────────────
• Peak Detection: Uses scipy.signal.find_peaks algorithm
• Maxima: Local maximum points (higher than neighboring points)
• Minima: Local minimum points (lower than neighboring points)
• Prominence: Most important parameter - how much peak "stands out"
• Distance: Minimum spacing between consecutive peaks
• Height: Absolute Y-value threshold
• Width: Minimum peak width (advanced use)

OUTPUT
──────
• Text file (.txt) with three columns:
  - original_index: Row number from source file
  - X column: Your selected X data at peak locations
  - Y column: Your selected Y data at peak locations
• Filename format: "[original]_peaks.txt"
• Preview plot shows detected peaks marked on original signal

WHEN TO USE
───────────
• Identify maxima/minima in time-series or signal data
• Count events or cycles in periodic signals
• Extract peak locations for further analysis
• Find threshold crossings with specific characteristics
• Locate significant features automatically
• original_index column allows mapping back to source data

BATCH PROCESSING
────────────────
• Click "Batch Process" to open the batch window
• Select Input Folder (all .txt/.csv files to be processed)
• Select Output Folder
• Uses current peak settings from the main window (peak type + parameters)
• Outputs: "[original]_peaks.txt" for each file (original_index + selected X/Y)
• Progress bar + log show status across all files
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)


# === Launch App ===
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(r"icon-png.ico")
    app = PeakFinderApp(root)
    root.mainloop()
