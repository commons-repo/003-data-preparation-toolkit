import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext, messagebox
import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
import threading

class SamplerApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Sampler")
        self.df = None
        self.file_path = None
        self.sampled_df = None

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
        self.y_col_menu.pack(side='left')

        # === Sampling Mode ===
        tk.Label(container, text="Sampling Mode:").grid(row=2, column=0, sticky='w', padx=5, pady=10)
        self.mode_var = tk.StringVar(value="constant")
        tk.Radiobutton(container, text="Constant", variable=self.mode_var, value="constant", 
                       command=self.toggle_mode).grid(row=3, column=0, sticky='w', padx=20)
        tk.Radiobutton(container, text="Random", variable=self.mode_var, value="random",
                       command=self.toggle_mode).grid(row=4, column=0, sticky='w', padx=20)

        # === Constant Parameters ===
        self.constant_frame = tk.Frame(container)
        self.constant_frame.grid(row=5, column=0, columnspan=4, sticky='w', pady=5, padx=5)
        tk.Label(self.constant_frame, text="Step (≥1):").pack(side='left', padx=5)
        self.step_entry = tk.Entry(self.constant_frame, width=10)
        self.step_entry.insert(0, "2")
        self.step_entry.pack(side='left')

        # === Random Parameters ===
        self.random_frame = tk.Frame(container)
        self.random_frame.grid(row=5, column=0, columnspan=4, sticky='w', pady=5, padx=5)
        tk.Label(self.random_frame, text="Min step (≥1):").pack(side='left', padx=5)
        self.min_step_entry = tk.Entry(self.random_frame, width=10)
        self.min_step_entry.insert(0, "1")
        self.min_step_entry.pack(side='left')
        tk.Label(self.random_frame, text="Max step:").pack(side='left', padx=5)
        self.max_step_entry = tk.Entry(self.random_frame, width=10)
        self.max_step_entry.insert(0, "3")
        self.max_step_entry.pack(side='left')

        # === Start Option ===
        self.include_first_var = tk.BooleanVar(value=True)
        tk.Checkbutton(container, text="Include first point (index 0)", 
                       variable=self.include_first_var).grid(row=6, column=0, columnspan=4, sticky='w', padx=5, pady=5)

        # === Action Buttons ===
        button_frame = tk.Frame(container)
        button_frame.grid(row=7, column=0, columnspan=4, sticky='w', padx=5, pady=10)
        
        tk.Button(button_frame, text="Preview Sample", command=self.preview_sample).pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="Save Sample", command=self.save_sample).pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="Batch Process", command=self.open_batch_window, bg='#ffe7cc', relief='ridge').pack(side='left')

        # === Log Box ===
        tk.Label(container, text="Log:").grid(row=8, column=0, sticky='nw', pady=5)
        self.log_box = scrolledtext.ScrolledText(container, width=70, height=10, wrap=tk.WORD)
        self.log_box.grid(row=9, column=0, columnspan=4, padx=5, pady=5)

        # === HELP SECTION ===
        separator = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator.grid(row=10, column=0, columnspan=4, sticky='ew', pady=(15, 10))

        help_frame = tk.Frame(container)
        help_frame.grid(row=11, column=0, columnspan=4, pady=(5, 10))
        tk.Button(help_frame, text="ℹ About This Tool", command=self.show_tool_help, bg='#e7f3ff', relief='ridge').pack()

        # Initialize mode display
        self.toggle_mode()

    def log(self, msg):
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)

    def toggle_mode(self):
        mode = self.mode_var.get()
        if mode == "constant":
            self.constant_frame.grid()
            self.random_frame.grid_remove()
        else:
            self.constant_frame.grid_remove()
            self.random_frame.grid()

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

    def validate_and_sample(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return None

        x_col = self.x_col_menu.get()
        y_col = self.y_col_menu.get()

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showerror("Column Error", "Invalid columns selected.")
            return None

        mode = self.mode_var.get()
        include_first = self.include_first_var.get()
        n = len(self.df)

        try:
            if mode == "constant":
                step = int(self.step_entry.get())
                if step < 1:
                    messagebox.showerror("Invalid Step", "Step must be ≥ 1.")
                    return None
                
                # Check if sampling is possible
                if not include_first and step >= n:
                    messagebox.showerror("Invalid Parameters", 
                                       f"Step ({step}) is too large for data size ({n}).\n"
                                       "No points would be sampled.")
                    return None
                
                indices = self.sample_constant(n, step, include_first)
                suffix = f"constant_{step}"
            
            else:  # random
                min_step = int(self.min_step_entry.get())
                max_step = int(self.max_step_entry.get())
                
                if min_step < 1:
                    messagebox.showerror("Invalid Min Step", "Min step must be ≥ 1.")
                    return None
                if max_step < min_step:
                    messagebox.showerror("Invalid Max Step", "Max step must be ≥ Min step.")
                    return None
                
                # Check if sampling is possible
                if not include_first and min_step >= n:
                    messagebox.showerror("Invalid Parameters", 
                                       f"Min step ({min_step}) is too large for data size ({n}).\n"
                                       "No points would be sampled.")
                    return None
                
                indices = self.sample_random(n, min_step, max_step, include_first)
                suffix = f"random_{min_step}_{max_step}"

            if len(indices) == 0:
                messagebox.showwarning("No Samples", "No points were sampled with current parameters.")
                return None

            # Create sampled dataframe with original_index column
            sampled_data = {
                'original_index': indices,
                x_col: self.df[x_col].iloc[indices].values,
                y_col: self.df[y_col].iloc[indices].values
            }
            sampled_df = pd.DataFrame(sampled_data)
            
            return {
                'df': sampled_df,
                'x_col': x_col,
                'y_col': y_col,
                'suffix': suffix,
                'indices': indices
            }

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid numeric input:\n{e}")
            return None
        except Exception as e:
            messagebox.showerror("Sampling Error", f"Failed to sample:\n{e}")
            return None

    def sample_constant(self, n, step, include_first):
        if include_first:
            indices = list(range(0, n, step))
        else:
            indices = list(range(step, n, step))
        return indices

    def sample_random(self, n, min_step, max_step, include_first):
        indices = []
        if include_first:
            current = 0
            indices.append(current)
        else:
            current = np.random.randint(min_step, max_step + 1)
            if current < n:
                indices.append(current)
        
        while True:
            delay = np.random.randint(min_step, max_step + 1)
            current += delay
            if current >= n:
                break
            indices.append(current)
        
        return indices

    def preview_sample(self):
        result = self.validate_and_sample()
        if result is None:
            return

        self.sampled_df = result['df']
        x_col = result['x_col']
        y_col = result['y_col']
        indices = result['indices']

        self.log(f"✓ Sampled {len(indices)} points from {len(self.df)} total.")

        # Plot
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

        # Top: Original full data
        ax1.plot(self.df[x_col], self.df[y_col], linewidth=1, color='blue', label='Original')
        ax1.set_xlabel(x_col)
        ax1.set_ylabel(y_col)
        ax1.set_title("Original Data")
        ax1.legend()

        # Bottom: Original faint + Sampled highlighted
        ax2.plot(self.df[x_col], self.df[y_col], linewidth=0.8, color='gray', alpha=0.6, label='Original')
        ax2.plot(self.sampled_df[x_col], self.sampled_df[y_col], 
                 linewidth=1.5, color='red', marker='o', markersize=3, label='Sampled')
        ax2.set_xlabel(x_col)
        ax2.set_ylabel(y_col)
        ax2.set_title("Sampled Data")
        ax2.legend()

        plt.tight_layout()
        plt.show()

    def save_sample(self):
        result = self.validate_and_sample()
        if result is None:
            return

        sampled_df = result['df']
        suffix = result['suffix']

        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        default_name = f"{base_name}_sampled_{suffix}.txt"

        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=default_name,
            filetypes=[("Text Files", "*.txt"), ("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if save_path:
            try:
                sampled_df.to_csv(save_path, index=False)
                self.log(f"✅ Saved: {os.path.basename(save_path)} ({len(sampled_df)} rows)")
                messagebox.showinfo("Success", f"Sampled data saved to:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file:\n{e}")
                self.log(f"❌ Save failed: {e}")
        else:
            self.log("Save cancelled.")

    def open_batch_window(self):
        """Open batch processing window."""
        batch_win = tk.Toplevel(self.master)
        batch_win.title("Batch Process - Data Sampler")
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
        info_label = tk.Label(container, text="Uses current sampling settings from main window", 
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

        # Run in thread to avoid freezing UI
        thread = threading.Thread(target=self.batch_process_files, 
                                  args=(input_folder, output_folder, progress_bar, status_label, log_text),
                                  daemon=True)
        thread.start()

    def batch_process_files(self, input_folder, output_folder, progress_bar, status_label, log_text):
        """Process all files in the input folder."""
        # Get current settings
        mode = self.mode_var.get()
        include_first = self.include_first_var.get()

        try:
            if mode == "constant":
                step = int(self.step_entry.get())
                if step < 1:
                    messagebox.showerror("Invalid Step", "Step must be ≥ 1.")
                    return
                params_suffix = f"constant_{step}"
            else:
                min_step = int(self.min_step_entry.get())
                max_step = int(self.max_step_entry.get())
                if min_step < 1 or max_step < min_step:
                    messagebox.showerror("Invalid Parameters", "Check min/max step values.")
                    return
                params_suffix = f"random_{min_step}_{max_step}"
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid numeric input:\n{e}")
            return

        # Get all .txt and .csv files
        files = [f for f in os.listdir(input_folder) if f.endswith('.txt') or f.endswith('.csv')]
        
        if not files:
            messagebox.showinfo("No Files", "No .txt or .csv files found in input folder.")
            return

        total = len(files)
        log_text.insert(tk.END, f"Found {total} files to process...\n")
        log_text.see(tk.END)

        progress_bar['maximum'] = total
        progress_bar['value'] = 0

        successful = 0
        failed = 0

        for idx, filename in enumerate(files):
            input_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]
            output_filename = f"{base_name}_sampled_{params_suffix}.txt"
            output_path = os.path.join(output_folder, output_filename)

            try:
                # Load file
                df = pd.read_csv(input_path)
                
                # Try to use first two columns if no columns set
                columns = list(df.columns)
                if len(columns) < 2:
                    log_text.insert(tk.END, f"⚠ Skipping {filename}: Less than 2 columns\n")
                    log_text.see(tk.END)
                    failed += 1
                    continue

                x_col = columns[0]
                y_col = columns[1]

                if x_col not in df.columns or y_col not in df.columns:
                    log_text.insert(tk.END, f"⚠ Skipping {filename}: Invalid columns\n")
                    log_text.see(tk.END)
                    failed += 1
                    continue

                n = len(df)

                # Sample based on mode
                if mode == "constant":
                    indices = self.sample_constant(n, step, include_first)
                else:
                    indices = self.sample_random(n, min_step, max_step, include_first)

                if len(indices) == 0:
                    log_text.insert(tk.END, f"⚠ Skipping {filename}: No samples generated\n")
                    log_text.see(tk.END)
                    failed += 1
                    continue

                # Create sampled dataframe
                sampled_data = {
                    'original_index': indices,
                    x_col: df[x_col].iloc[indices].values,
                    y_col: df[y_col].iloc[indices].values
                }
                sampled_df = pd.DataFrame(sampled_data)

                # Save
                sampled_df.to_csv(output_path, index=False)
                
                log_text.insert(tk.END, f"✅ {filename}: {len(indices)} samples\n")
                log_text.see(tk.END)
                successful += 1

            except Exception as e:
                log_text.insert(tk.END, f"❌ Error processing {filename}: {e}\n")
                log_text.see(tk.END)
                failed += 1

            # Update progress
            progress_bar['value'] = idx + 1
            status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")

        # Final status
        status_label.config(text=f"✅ Complete: {successful} successful, {failed} failed")
        log_text.insert(tk.END, f"\n{'='*50}\n")
        log_text.insert(tk.END, f"Batch processing complete!\n")
        log_text.insert(tk.END, f"Successful: {successful}\n")
        log_text.insert(tk.END, f"Failed: {failed}\n")
        log_text.see(tk.END)

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: Data Sampler")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
DATA SAMPLER TOOL
=================

PURPOSE
───────
Reduce signal data density by sampling at regular or variable intervals.
Preserves original indices for traceability.

WORKFLOW
────────
1. Load File:
   • Select signal file (.txt or .csv)
   • Choose X and Y columns from dropdowns

2. Select Sampling Mode:
   • Constant: Fixed-step sampling (every Nth point)
   • Random: Variable-step sampling (random interval between min/max)

3. Configure Parameters:
   • Constant: Step size (e.g., 2 = every 2nd point)
   • Random: Min and max step range
   • Include first point: Optional (index 0)

4. Preview:
   • View before/after comparison plots
   • Check sampled data quality

5. Save:
   • Output format: [original]_sampled_[mode]_[params].txt
   • Three columns: original_index, X, Y

SAMPLING MODES
──────────────
Constant Sampling:
  • Fixed step size (e.g., step=3 → indices [0, 3, 6, 9, ...])
  • Uniform reduction with predictable output size

Random Sampling:
  • Variable step between min and max
  • Example: min=1, max=3 → indices [0, 2, 4, 7, 9, ...]
  • Adds variability to sampling pattern

OUTPUT
──────
• Text file with three columns:
  - original_index: row number from source file
  - X: selected X data
  - Y: selected Y data
• Enables mapping sampled data back to source

BATCH PROCESSING
────────────────
• Process multiple files with same sampling settings
• Select input/output folders
• Uses current mode and parameters from main window
• Output files: [original]_sampled_[mode]_[params].txt
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)


# === Launch App ===
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(r"icon-png.ico")
    app = SamplerApp(root)
    root.mainloop()
