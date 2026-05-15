import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext, messagebox
import pandas as pd
import matplotlib.pyplot as plt
import os
import threading

class FlexibleDataViewer:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Loader-Parser-Viewer")

        self.container = tk.Frame(master, padx=15, pady=15)
        self.container.pack()

        self.raw_text = ""
        self.df = None

        # === Load Button + Encoding Selector (in same row, packed tightly) ===
        top_frame = tk.Frame(self.container)
        top_frame.grid(row=0, column=0, columnspan=7, sticky='w', padx=5, pady=5)
        
        tk.Button(top_frame, text="Load File", command=self.load_file).pack(side='left', padx=(0, 15))
        
        tk.Label(top_frame, text="Encoding:").pack(side='left', padx=(0, 5))
        self.encoding_var = tk.StringVar(value="auto")
        tk.OptionMenu(top_frame, self.encoding_var,
                  "auto",
                  "utf-8",
                  "utf-8-sig",
                  "cp932 (Shift-JIS)",
                  "cp1252",
                  "latin-1").pack(side='left', padx=(0, 0))

        # === Parsing Options ===
        parse_frame = tk.Frame(self.container)
        parse_frame.grid(row=1, column=0, columnspan=7, sticky='w', padx=5, pady=5)
        
        self.skip_rows_var = tk.StringVar(value="0")
        tk.Label(parse_frame, text="Rows to Skip:").pack(side='left', padx=(0, 5))
        tk.Entry(parse_frame, textvariable=self.skip_rows_var, width=5).pack(side='left', padx=(0, 15))

        self.header_var = tk.BooleanVar(value=True)
        tk.Checkbutton(parse_frame, text="Header Present", variable=self.header_var).pack(side='left', padx=(0, 15))

        self.comma_decimal_var = tk.BooleanVar(value=False)
        tk.Checkbutton(parse_frame, text="Comma as Decimal", variable=self.comma_decimal_var).pack(side='left', padx=(0, 15))

        tk.Label(parse_frame, text="Separator:").pack(side='left', padx=(0, 5))
        self.sep_var = tk.StringVar(value="space/tab (auto)")
        tk.OptionMenu(parse_frame, self.sep_var, "comma (,)", "tab (\\t)", "space/tab (auto)").pack(side='left', padx=(0, 15))

        tk.Button(parse_frame, text="Parse & View Data", command=self.parse_and_view).pack(side='left', padx=0)

        # === Text Viewer ===
        self.text_box = scrolledtext.ScrolledText(self.container, width=100, height=15, wrap=tk.NONE)
        self.text_box.configure(font=("Courier New", 10))
        self.text_box.grid(row=2, column=0, columnspan=7, padx=10, pady=10)

        # === Column Selectors ===
        col_frame = tk.Frame(self.container)
        col_frame.grid(row=3, column=0, columnspan=7, sticky='w', padx=5, pady=5)
        
        tk.Label(col_frame, text="Select X:").pack(side='left', padx=(0, 5))
        self.x_menu = ttk.Combobox(col_frame, state='readonly')
        self.x_menu.pack(side='left', padx=(0, 15))

        tk.Label(col_frame, text="Select Y:").pack(side='left', padx=(0, 5))
        self.y_menu = ttk.Combobox(col_frame, state='readonly')
        self.y_menu.pack(side='left', padx=(0, 15))

        tk.Button(col_frame, text="Plot", command=self.plot_columns).pack(side='left', padx=(0, 5))
        tk.Button(col_frame, text="Customize Plot", command=self.customize_plot).pack(side='left', padx=10)

        # === Save Column(s) Row ===
        save_frame = tk.Frame(self.container)
        save_frame.grid(row=4, column=0, columnspan=7, sticky='nsew', padx=10, pady=10)
        
        tk.Label(save_frame, text="Select Column(s) to Save:").pack(side='top', anchor='w', pady=(0, 5))
        
        listbox_frame = tk.Frame(save_frame)
        listbox_frame.pack(side='top', fill=tk.BOTH, expand=True)
        
        self.save_cols_listbox = tk.Listbox(listbox_frame, selectmode='multiple', height=5, exportselection=False)
        self.save_cols_listbox.pack(side='left', fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(listbox_frame, command=self.save_cols_listbox.yview)
        scrollbar.pack(side='right', fill=tk.Y)
        self.save_cols_listbox.config(yscrollcommand=scrollbar.set)

        # === Action Buttons Row ===
        button_frame = tk.Frame(self.container)
        button_frame.grid(row=5, column=0, columnspan=7, sticky='w', padx=5, pady=5)
        
        tk.Button(button_frame, text="Save Selected", command=self.save_selected_columns).pack(side='left', padx=(0, 5))
        tk.Button(button_frame, text="Save All", command=self.save_full_dataframe).pack(side='left', padx=(10, 15))
        tk.Button(button_frame, text="Batch Process", command=self.open_batch_window, bg='#ffe7cc', relief='ridge').pack(side='left', padx=0)

        # === Help Section ===
        separator = tk.Frame(self.container, height=2, bd=1, relief='sunken')
        separator.grid(row=6, column=0, columnspan=7, sticky='ew', pady=10)

        help_frame = tk.Frame(self.container)
        help_frame.grid(row=7, column=0, columnspan=7, pady=5)

        tk.Button(help_frame, text="ℹ About This Tool", 
                 command=self.show_tool_help,
                 bg='#e7f3ff', relief='ridge', padx=8).pack()


    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt *.csv"), ("All Files", "*.*")])
        if path:
            selected = self.encoding_var.get()

            def normalize_encoding(name):
                if name == "cp932 (Shift-JIS)":
                    return "cp932"
                return name

            if selected == "auto":
                candidates = ["utf-8", "utf-8-sig", "cp932", "cp1252", "latin-1"]
            else:
                candidates = [normalize_encoding(selected)]

            last_error = None
            for enc in candidates:
                try:
                    with open(path, 'r', encoding=enc) as f:
                        self.raw_text = f.read()
                    self.used_encoding = enc
                    break
                except UnicodeDecodeError as e:
                    last_error = e
                    self.raw_text = ""
                    continue

            if not self.raw_text:
                messagebox.showerror("Encoding Error", f"Failed to decode file with encodings: {candidates}\n\nLast error: {last_error}")
                return

            self.text_box.delete(1.0, tk.END)
            self.text_box.insert(tk.END, self.raw_text)
            self.file_path = path
            try:
                # Reflect used encoding in the window title for visibility
                self.master.title(f"Data Loader-Parser-Viewer — {os.path.basename(path)} [{self.used_encoding}]")
            except Exception:
                pass

    def parse_and_view(self):
        if not self.raw_text:
            messagebox.showerror("Error", "No file loaded.")
            return

        # Show feedback while parsing
        self.text_box.delete(1.0, tk.END)
        self.text_box.insert(tk.END, "Parsing data...\nPlease wait.")
        self.master.update()  # Prevent GUI from freezing

        # Handle decimal replacement
        content = self.raw_text.replace(',', '.') if self.comma_decimal_var.get() else self.raw_text

        # Handle separator
        sep_choice = self.sep_var.get()
        if "comma" in sep_choice:
            sep = ","
        elif "tab" in sep_choice:
            sep = "\t"
        else:
            sep = r"\s+"

        try:
            skiprows = int(self.skip_rows_var.get())
            header_option = 0 if self.header_var.get() else None
            from io import StringIO
            self.df = pd.read_csv(StringIO(content), sep=sep, skiprows=skiprows, header=header_option)
            self.df.dropna(axis=1, how='all', inplace=True)

            # Show parsed DataFrame
            self.text_box.delete(1.0, tk.END)
            self.text_box.insert(tk.END, self.df.to_string(index=False))

            # Update dropdowns
            col_names = list(self.df.columns)
            self.x_menu['values'] = col_names
            self.y_menu['values'] = col_names
            if col_names:
                self.x_menu.set(col_names[0])
                self.y_menu.set(col_names[1 if len(col_names) > 1 else 0])

            # Set values for saving column(s)
            self.save_cols_listbox.delete(0, tk.END)
            for col in col_names:
                self.save_cols_listbox.insert(tk.END, col)

        except Exception as e:
            messagebox.showerror("Parse Error", f"Failed to parse file:\n{e}")

    def plot_columns(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please parse data first.")
            return

        x_col = self.x_menu.get()
        y_col = self.y_menu.get()

        # Convert to int if column name is digit and matches integer columns in df
        if x_col.isdigit():
            x_col_int = int(x_col)
            if x_col_int in self.df.columns:
                x_col = x_col_int

        if y_col.isdigit():
            y_col_int = int(y_col)
            if y_col_int in self.df.columns:
                y_col = y_col_int

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showerror("Column Error", "Invalid columns selected.")
            return

        plt.figure(figsize=(10, 4))
        plt.plot(self.df[x_col], self.df[y_col], label=f"{y_col} vs {x_col}", linewidth=1)
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.title(f"{y_col} vs {x_col}")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show()


    def customize_plot(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please parse data first.")
            return

        x_col = self.x_menu.get()
        y_col = self.y_menu.get()

        # Convert to int if string represents digit and matches int-named column
        if x_col.isdigit():
            x_col_int = int(x_col)
            if x_col_int in self.df.columns:
                x_col = x_col_int

        if y_col.isdigit():
            y_col_int = int(y_col)
            if y_col_int in self.df.columns:
                y_col = y_col_int

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showerror("Column Error", "Invalid columns selected.")
            return


        popup = tk.Toplevel(self.master)
        popup.title("Customize Plot")
        popup.iconbitmap(r"icon-png.ico")

        container = tk.Frame(popup, padx=15, pady=15)
        container.pack()

        # --- Labels and Entries ---
        tk.Label(container, text="X-Axis Label:").grid(row=0, column=0, sticky='e', pady=5)
        x_entry = tk.Entry(container, width=30)
        x_entry.insert(0, str(x_col))
        x_entry.grid(row=0, column=1)

        tk.Label(container, text="Y-Axis Label:").grid(row=1, column=0, sticky='e', pady=5)
        y_entry = tk.Entry(container, width=30)
        y_entry.insert(0, str(y_col))
        y_entry.grid(row=1, column=1)

        tk.Label(container, text="Chart Title:").grid(row=2, column=0, sticky='e', pady=5)
        title_entry = tk.Entry(container, width=30)
        title_entry.insert(0, f"{y_col} vs {x_col}")
        title_entry.grid(row=2, column=1)

        tk.Label(container, text="Legend Label (optional):").grid(row=3, column=0, sticky='e', pady=5)
        legend_entry = tk.Entry(container, width=30)
        legend_entry.insert(0, f"{y_col} vs {x_col}")
        legend_entry.grid(row=3, column=1)

        # --- Line Color ---
        tk.Label(container, text="Line Color:").grid(row=4, column=0, sticky='e', pady=5)
        color_var = tk.StringVar(value="black")
        tk.OptionMenu(container, color_var, "black", "blue", "red", "green", "orange", "magenta").grid(row=4, column=1, sticky='w')

        # --- Line Width ---
        tk.Label(container, text="Line Width:").grid(row=5, column=0, sticky='e', pady=5)
        width_entry = tk.Entry(container, width=10)
        width_entry.insert(0, "1.0")
        width_entry.grid(row=5, column=1, sticky='w')

        # --- Grid On/Off ---
        grid_var = tk.BooleanVar(value=True)
        tk.Checkbutton(container, text="Show Grid", variable=grid_var).grid(row=6, columnspan=2, pady=5)

        # --- Apply Button ---
        def apply_plot():
            try:
                x_label = x_entry.get()
                y_label = y_entry.get()
                title = title_entry.get()
                legend = legend_entry.get().strip()
                color = color_var.get()
                width = float(width_entry.get())
                show_grid = grid_var.get()

                plt.figure(figsize=(10, 4))
                plt.plot(self.df[x_col], self.df[y_col],
                         label=legend if legend else None,
                         linewidth=width, color=color)
                plt.xlabel(x_label)
                plt.ylabel(y_label)
                plt.title(title)
                if legend:
                    plt.legend()
                if show_grid:
                    plt.grid(True)
                plt.tight_layout()
                plt.show()
                popup.destroy()
            except Exception as e:
                messagebox.showerror("Plot Error", f"Failed to apply custom plot:\n{e}")

        tk.Button(container, text="Apply & Plot", command=apply_plot).grid(row=7, columnspan=2, pady=15)


    def save_full_dataframe(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please parse data first.")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                 filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
                                                 title="Save Full Table",
                                                 initialfile=os.path.basename(self.file_path) if hasattr(self, "file_path") else "output.txt")
        if save_path:
            try:
                # Prompt for new headers before saving
                result = self.get_renamed_headers(self.df.columns)
                if not result:
                    messagebox.showinfo("Cancelled", "Save operation cancelled.")
                    return

                df_to_save = self.df.copy()
                df_to_save.columns = result["new_headers"]
                df_to_save.to_csv(save_path, sep=",", index=False)
                messagebox.showinfo("Success", f"Full table saved to:\n{save_path}")
                #self.df.to_csv(save_path, sep=",", index=False)
                #messagebox.showinfo("Success", f"Full table saved to:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file:\n{e}")
    
    def save_selected_columns(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please parse data first.")
            return

        selected_indices = self.save_cols_listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Selection Error", "Please select at least one column to save.")
            return

        selected_columns = [self.save_cols_listbox.get(i) for i in selected_indices]
        save_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
                                                title="Save Selected Columns",
                                                initialfile=os.path.basename(self.file_path) if hasattr(self, "file_path") else "output.txt")

        if save_path:
            try:
                # Only rename selected columns
                result = self.get_renamed_headers(selected_columns)
                if not result:
                    messagebox.showinfo("Cancelled", "Save operation cancelled.")
                    return

                df_to_save = self.df[selected_columns].copy()
                df_to_save.columns = result["new_headers"]
                df_to_save.to_csv(save_path, sep=",", index=False)
                messagebox.showinfo("Success", f"Selected columns saved to:\n{save_path}")
                #self.df[selected_columns].to_csv(save_path, sep=",", index=False)
                #messagebox.showinfo("Success", f"Selected columns saved to:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file:\n{e}")

    # === Batch Processing ===
    def open_batch_window(self):
        """Open batch processing window for folder-based parsing/saving."""
        batch_win = tk.Toplevel(self.master)
        batch_win.title("Batch Process - Loader/Parser/Viewer")
        batch_win.geometry("620x490")

        try:
            batch_win.iconbitmap(r"icon-png.ico")
        except:
            pass

        container = tk.Frame(batch_win, padx=15, pady=15)
        container.pack(fill=tk.BOTH, expand=True)

        # Input Folder
        tk.Label(container, text="Input Folder:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        input_entry = tk.Entry(container, width=55)
        input_entry.grid(row=0, column=1, padx=5)
        tk.Button(container, text="Browse", command=lambda: self.browse_folder(input_entry)).grid(row=0, column=2, padx=5)

        # Output Folder
        tk.Label(container, text="Output Folder:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        output_entry = tk.Entry(container, width=55)
        output_entry.grid(row=1, column=1, padx=5)
        tk.Button(container, text="Browse", command=lambda: self.browse_folder(output_entry)).grid(row=1, column=2, padx=5)

        # Info Label
        tk.Label(container, text="Uses current parsing + column selection settings",
             fg="blue", font=('Arial', 9, 'italic')).grid(row=2, column=0, columnspan=3, pady=8)

        # Header rename option (applied once to all files)
        self.batch_rename_var = tk.BooleanVar(value=False)
        tk.Checkbutton(container, text="Rename headers once before batch", variable=self.batch_rename_var).grid(row=3, column=0, columnspan=3, sticky='w', padx=5, pady=(0,8))

        # Start Button
        start_btn = tk.Button(container, text="Start Batch Processing",
                     command=lambda: self.start_batch_processing(input_entry.get(), output_entry.get(),
                                         progress_bar, status_label, log_text, self.batch_rename_var.get()))
        start_btn.grid(row=4, column=1, pady=10)

        # Progress Bar
        progress_bar = ttk.Progressbar(container, length=450, mode='determinate')
        progress_bar.grid(row=5, column=0, columnspan=3, pady=10)

        # Status Label
        status_label = tk.Label(container, text="", fg="black")
        status_label.grid(row=6, column=0, columnspan=3)

        # Log
        tk.Label(container, text="Log:").grid(row=7, column=0, sticky='nw', padx=5, pady=5)
        log_text = scrolledtext.ScrolledText(container, width=80, height=12, wrap=tk.WORD)
        log_text.grid(row=8, column=0, columnspan=3, padx=10, pady=(5, 20))

    def browse_folder(self, entry_widget):
        folder = filedialog.askdirectory()
        if folder:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, folder)

    def start_batch_processing(self, input_folder, output_folder, progress_bar, status_label, log_text, rename_headers):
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

        # Prepare file list and optional header overrides before threading
        files = [f for f in os.listdir(input_folder) if f.endswith('.txt') or f.endswith('.csv')]
        if not files:
            messagebox.showinfo("No Files", "No .txt or .csv files found in input folder.")
            return

        # Capture selected columns (if any) from main UI for consistent batch behavior
        selected_indices = self.save_cols_listbox.curselection()
        selected_columns = [self.save_cols_listbox.get(i) for i in selected_indices] if selected_indices else None

        header_overrides = None
        if rename_headers:
            first_file_path = os.path.join(input_folder, files[0])
            try:
                first_df = self.parse_file_with_current_settings(first_file_path)
                # Use selected columns for the rename dialog when applicable
                if selected_columns:
                    missing = [col for col in selected_columns if col not in first_df.columns]
                    if missing:
                        messagebox.showerror("Header Rename Error", f"Selected columns not found in first file:\n{missing}")
                        return
                    columns_for_dialog = selected_columns
                else:
                    columns_for_dialog = list(first_df.columns)

                header_dialog_result = self.get_renamed_headers(columns_for_dialog)
                if not header_dialog_result:
                    return  # User cancelled
                header_overrides = header_dialog_result["new_headers"]
            except Exception as e:
                messagebox.showerror("Header Rename Error", f"Could not prepare headers:\n{e}")
                return

        thread = threading.Thread(target=self.batch_process_files,
                                  args=(input_folder, output_folder, progress_bar, status_label, log_text, header_overrides, selected_columns),
                                  daemon=True)
        thread.start()

    def parse_file_with_current_settings(self, file_path):
        # Determine encoding candidates based on self.encoding_var
        selected = self.encoding_var.get()

        def normalize_encoding(name):
            if name == "cp932 (Shift-JIS)":
                return "cp932"
            return name

        if selected == "auto":
            candidates = ["utf-8", "utf-8-sig", "cp932", "cp1252", "latin-1"]
        else:
            candidates = [normalize_encoding(selected)]

        # Try to read with fallback
        raw_text = ""
        last_error = None
        for enc in candidates:
            try:
                with open(file_path, 'r', encoding=enc) as f:
                    raw_text = f.read()
                break
            except UnicodeDecodeError as e:
                last_error = e
                continue

        if not raw_text:
            raise Exception(f"Failed to decode {file_path} with encodings {candidates}. Last error: {last_error}")

        content = raw_text.replace(',', '.') if self.comma_decimal_var.get() else raw_text

        sep_choice = self.sep_var.get()
        if "comma" in sep_choice:
            sep = ","
        elif "tab" in sep_choice:
            sep = "\t"
        else:
            sep = r"\s+"

        skiprows = int(self.skip_rows_var.get()) if self.skip_rows_var.get().isdigit() else 0
        header_option = 0 if self.header_var.get() else None

        from io import StringIO
        df = pd.read_csv(StringIO(content), sep=sep, skiprows=skiprows, header=header_option)
        df.dropna(axis=1, how='all', inplace=True)
        return df

    def batch_process_files(self, input_folder, output_folder, progress_bar, status_label, log_text, header_overrides=None, selected_columns=None):
        files = [f for f in os.listdir(input_folder) if f.endswith('.txt') or f.endswith('.csv')]
        if not files:
            messagebox.showinfo("No Files", "No .txt or .csv files found in input folder.")
            return

        total = len(files)
        progress_bar['maximum'] = total
        progress_bar['value'] = 0
        log_text.insert(tk.END, f"Found {total} files to process...\n")
        log_text.see(tk.END)

        success = 0
        failed = 0

        for idx, filename in enumerate(files):
            input_path = os.path.join(input_folder, filename)
            base_name = os.path.splitext(filename)[0]
            output_name = f"{base_name}_parsed.txt"
            output_path = os.path.join(output_folder, output_name)

            try:
                df = self.parse_file_with_current_settings(input_path)

                # If columns were selected in main UI, use them; otherwise save full
                if selected_columns:
                    missing = [col for col in selected_columns if col not in df.columns]
                    if missing:
                        log_text.insert(tk.END, f"⚠ Skipping {filename}: missing columns {missing}\n")
                        failed += 1
                        progress_bar['value'] = idx + 1
                        status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")
                        log_text.see(tk.END)
                        continue
                    df_to_save = df[selected_columns].copy()
                else:
                    df_to_save = df.copy()

                # Apply header overrides to the target DataFrame only
                if header_overrides:
                    if len(header_overrides) != len(df_to_save.columns):
                        log_text.insert(tk.END, f"⚠ Skipping {filename}: header count mismatch (expected {len(header_overrides)}, found {len(df_to_save.columns)})\n")
                        failed += 1
                        progress_bar['value'] = idx + 1
                        status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")
                        log_text.see(tk.END)
                        continue
                    df_to_save.columns = header_overrides

                # Save (no renaming prompts in batch)
                df_to_save.to_csv(output_path, sep=",", index=False)
                log_text.insert(tk.END, f"✅ {filename}: {len(df_to_save)} rows\n")
                success += 1

            except Exception as e:
                log_text.insert(tk.END, f"❌ Error processing {filename}: {e}\n")
                failed += 1

            progress_bar['value'] = idx + 1
            status_label.config(text=f"Processing {idx + 1}/{total}: {filename}")
            log_text.see(tk.END)

        status_label.config(text=f"✅ Complete: {success} successful, {failed} failed")
        log_text.insert(tk.END, f"\n{'='*50}\n")
        log_text.insert(tk.END, f"Batch processing complete!\nSuccessful: {success}\nFailed: {failed}\n")
        log_text.see(tk.END)


    def get_renamed_headers(self, columns):
        popup = tk.Toplevel(self.master)
        popup.title("Edit column headers before saving")
        popup.iconbitmap(r"icon-png.ico")
        entries = []

        tk.Label(popup, text="Edit column names below (or leave as-is):", padx=10, pady=10).pack()

        for col in columns:
            frame = tk.Frame(popup)
            frame.pack(padx=10, pady=2)
            tk.Label(frame, text=col).pack(side='left')
            entry = tk.Entry(frame, width=30)
            entry.insert(0, col)
            entry.pack(side='left', padx=5)
            entries.append(entry)

        result = {"confirmed": False, "new_headers": []}

        def confirm():
            result["confirmed"] = True
            result["new_headers"] = [e.get() for e in entries]
            popup.destroy()

        def cancel():
            popup.destroy()

        button_frame = tk.Frame(popup)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Save with these headers", command=confirm).pack(side='left', padx=10)
        tk.Button(button_frame, text="Cancel", command=cancel).pack(side='left', padx=10)

        popup.grab_set()
        popup.wait_window()

        return result if result["confirmed"] else None

    def show_tool_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: Data Loader-Parser-Viewer")
        help_window.geometry("650x500")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
DATA LOADER-PARSER-VIEWER TOOL
===============================

PURPOSE
───────
Load, parse, and explore raw signal data files with flexible format handling.
Extract specific columns, visualize data, and export cleaned datasets.
Supports multiple character encodings including Japanese (Shift-JIS/cp932).

ENCODING SELECTOR
─────────────────
Located next to "Load File" button. Choose the appropriate encoding:

• auto (default)
  - Tries: UTF-8 → UTF-8-sig → cp932 (Shift-JIS) → cp1252 → Latin-1
  - Best for mixed file sources; stops at first successful decode

• utf-8 / utf-8-sig
  - Use for modern tools, Linux, UTF-8 with BOM

• cp932 (Shift-JIS)
  - Use for Japanese Windows instruments and Japanese metadata

• cp1252
  - Use for Western Windows exports (Excel, Western European)

• latin-1
  - Fallback for ISO-8859-1 files

WORKFLOW
────────
1. Select Encoding (optional):
   • Default "auto" works for most files
   • Switch manually if characters look corrupted

2. Load File:
   • Select raw data file (.txt or .csv)
   • Window title shows filename + encoding used

3. Configure Parsing:
   • Rows to Skip: skip header/metadata rows
   • Header Present: first row contains column names
   • Comma as Decimal: European format (e.g., 3,14)
   • Separator: comma, tab, or auto-detect

4. Parse & View:
   • Click Parse & View Data
   • Inspect parsed table

5. Visualize:
   • Select X and Y columns
   • Click Plot or Customize Plot for styling options

6. Select Columns:
   • Click columns in list to select/deselect
   • Select multiple for export

7. Save:
   • Save Selected Columns or Save Full Table
   • Option to rename headers before saving

OUTPUT
──────
• Text files (.txt) with comma-separated values
• Custom column headers
• Cleaned, parsed data
• Consistent encoding across all operations

BATCH PROCESSING
────────────────
• Process multiple files with same encoding + parsing settings
• Select input/output folders
• Uses current column selection (if none, saves all)
• Optional: rename headers once before batch starts
• Applies selected encoding to ALL files in folder
• Consistent file handling across batch

FEATURES
────────
• Multi-encoding file support (UTF-8, Windows, Shift-JIS, Latin-1)
• European decimal support
• Metadata row skipping
• Column extraction
• Quick visualization
• Header customization
• Batch processing with consistent encoding
• Japanese metadata support
        """

        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')

        close_btn = tk.Button(help_window, text="Close", command=help_window.destroy)
        close_btn.pack(pady=10)


# === Launch App ===
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(r"icon-png.ico")
    app = FlexibleDataViewer(root)
    root.mainloop()
