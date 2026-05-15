import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext, messagebox
import pandas as pd
import os
import threading
from io import StringIO

class DataInserterApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Inserter")
        self.df = None
        self.df_modified = None
        self.file_path = None
        self.current_file = None
        self.metadata_lines = []
        self.batch_delete_column = []  # Memory for batch processing - stores list of deleted columns
        self.batch_insert_after_col = None  # Memory for insertion - stores column name to insert after

        # === Main Container ===
        container = tk.Frame(master, padx=15, pady=15)
        container.pack(fill=tk.BOTH, expand=True)

        # === Load File ===
        load_frame = tk.Frame(container)
        load_frame.grid(row=0, column=0, columnspan=4, sticky='w', padx=5, pady=5)
        
        tk.Button(load_frame, text="Load File", command=self.load_file).pack(side='left', padx=(0, 10))
        
        # === Encoding Selector ===
        tk.Label(load_frame, text="Encoding:").pack(side='left', padx=(10, 5))
        self.encoding_var = tk.StringVar(value="auto")
        tk.OptionMenu(load_frame, self.encoding_var,
                      "auto",
                      "utf-8",
                      "utf-8-sig",
                      "cp932 (Shift-JIS)",
                      "cp1252",
                      "latin-1").pack(side='left', padx=5)
        
        self.file_label = tk.Label(load_frame, text="No file loaded", fg="gray", anchor='w')
        self.file_label.pack(side='left', fill='x', expand=True)

        # === Metadata Section ===
        separator1 = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator1.grid(row=1, column=0, columnspan=4, sticky='ew', pady=10)

        metadata_header_frame = tk.Frame(container)
        metadata_header_frame.grid(row=2, column=0, columnspan=4, sticky='ew', padx=5, pady=(5, 3))
        
        metadata_label = tk.Label(metadata_header_frame, text="Metadata (Free-form text, prepended before data):", font=('Arial', 9, 'bold'))
        metadata_label.pack(side='left')
        
        self.metadata_char_label = tk.Label(metadata_header_frame, text="(0 chars)", fg="gray", font=('Arial', 8))
        self.metadata_char_label.pack(side='left', padx=10)
        
        tk.Button(metadata_header_frame, text="Clear Metadata", command=self.clear_metadata).pack(side='right')

        self.metadata_text = scrolledtext.ScrolledText(container, width=120, height=4, wrap=tk.WORD)
        self.metadata_text.bind('<KeyRelease>', lambda e: self.update_metadata_preview())
        self.metadata_text.grid(row=3, column=0, columnspan=4, padx=5, pady=(0, 10))

        # === Insert Column Section ===
        separator2 = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator2.grid(row=4, column=0, columnspan=4, sticky='ew', pady=10)

        insert_label = tk.Label(container, text="Insert New Column:", font=('Arial', 9, 'bold'))
        insert_label.grid(row=5, column=0, columnspan=4, sticky='w', padx=5, pady=(5, 3))

        # Row 6: Insert controls
        insert_frame = tk.Frame(container)
        insert_frame.grid(row=6, column=0, columnspan=4, sticky='ew', padx=15, pady=5)

        tk.Label(insert_frame, text="Header:").pack(side='left', padx=(0, 5))
        self.col_header_entry = tk.Entry(insert_frame, width=12)
        self.col_header_entry.pack(side='left', padx=5)

        tk.Label(insert_frame, text="Start:").pack(side='left', padx=(10, 5))
        self.col_start_entry = tk.Entry(insert_frame, width=10)
        self.col_start_entry.bind('<KeyRelease>', lambda e: self.update_end_display())
        self.col_start_entry.pack(side='left', padx=5)

        tk.Label(insert_frame, text="Step:").pack(side='left', padx=(10, 5))
        self.col_step_entry = tk.Entry(insert_frame, width=8)
        self.col_step_entry.insert(0, "1")
        self.col_step_entry.bind('<KeyRelease>', lambda e: self.update_end_display())
        self.col_step_entry.pack(side='left', padx=5)

        tk.Label(insert_frame, text="End:").pack(side='left', padx=(10, 5))
        self.col_end_label = tk.Label(insert_frame, text="—", fg="blue", width=8)
        self.col_end_label.pack(side='left', padx=5)

        # Row 7: Position selector
        pos_frame = tk.Frame(container)
        pos_frame.grid(row=7, column=0, columnspan=4, sticky='ew', padx=15, pady=5)

        tk.Label(pos_frame, text="Position:").pack(side='left', padx=(0, 5))
        self.col_position_menu = ttk.Combobox(pos_frame, state='readonly', width=20)
        self.col_position_menu.pack(side='left', padx=5)

        self.col_preview_label = tk.Label(pos_frame, text="", fg="green", font=('Arial', 8))
        self.col_preview_label.pack(side='left', padx=10)

        # Row 8: Action buttons (Insert, Delete selector, Delete button)
        action_frame = tk.Frame(container)
        action_frame.grid(row=8, column=0, columnspan=4, sticky='ew', padx=15, pady=10)
        
        tk.Button(action_frame, text="Insert Column", command=self.insert_column).pack(side='left', padx=(0, 15))
        
        tk.Label(action_frame, text="Delete Column:").pack(side='left', padx=(0, 5))
        self.col_delete_menu = ttk.Combobox(action_frame, state='readonly', width=20)
        self.col_delete_menu.pack(side='left', padx=(0, 5))
        
        tk.Button(action_frame, text="Delete Selected", command=self.delete_selected_column).pack(side='left')

        # === Side-by-side Data Tables ===
        separator3 = tk.Frame(container, height=2, bd=1, relief='sunken')
        separator3.grid(row=9, column=0, columnspan=4, sticky='ew', pady=10)

        # Left panel - Original
        tk.Label(container, text="Original Data:", font=('Arial', 9, 'bold')).grid(row=10, column=0, sticky='w', padx=5, pady=(5, 3))
        self.table_original = scrolledtext.ScrolledText(container, width=55, height=12, wrap=tk.NONE)
        self.table_original.grid(row=11, column=0, columnspan=2, sticky='nsew', padx=(5, 2), pady=(0, 10))
        self.table_original.config(state='disabled')

        # Right panel - Modified
        tk.Label(container, text="Modified Data:", font=('Arial', 9, 'bold')).grid(row=10, column=2, sticky='w', padx=5, pady=(5, 3))
        self.table_modified = scrolledtext.ScrolledText(container, width=55, height=12, wrap=tk.NONE)
        self.table_modified.grid(row=11, column=2, columnspan=2, sticky='nsew', padx=(2, 5), pady=(0, 10))
        self.table_modified.config(state='disabled')

        container.grid_rowconfigure(11, weight=1)
        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(2, weight=1)

        # === Action Buttons ===
        button_frame = tk.Frame(container)
        button_frame.grid(row=12, column=0, columnspan=4, sticky='w', padx=5, pady=10)

        tk.Button(button_frame, text="Save Modified File", command=self.save_file).pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="Batch Process", command=self.open_batch_window, bg='#ffe7cc', relief='ridge').pack(side='left', padx=(0, 10))
        tk.Button(button_frame, text="ℹ About This Tool", command=self.show_help, bg='#e7f3ff', relief='ridge', padx=8).pack(side='left')

        # === Log Box ===
        tk.Label(container, text="Log:").grid(row=13, column=0, sticky='nw', pady=(10, 3), padx=5)
        self.log_box = scrolledtext.ScrolledText(container, width=120, height=6, wrap=tk.WORD)
        self.log_box.grid(row=14, column=0, columnspan=4, padx=5, pady=(0, 5))

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt *.csv"), ("All Files", "*.*")])
        if path:
            self.file_path = path
            self.current_file = path
            self.file_label.config(text=path, fg="black")
            try:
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
                        with open(path, 'r', encoding=enc) as f:
                            raw_text = f.read()
                        self.used_encoding = enc
                        break
                    except UnicodeDecodeError as e:
                        last_error = e
                        continue

                if not raw_text:
                    messagebox.showerror("Encoding Error", f"Failed to decode file with encodings: {candidates}\n\nLast error: {last_error}")
                    return
                
                # Try to parse as CSV
                try:
                    self.df = pd.read_csv(StringIO(raw_text), sep=None, engine='python')
                except:
                    self.df = pd.read_csv(StringIO(raw_text))
                
                self.df.dropna(axis=1, how='all', inplace=True)
                self.df_modified = self.df.copy()
                self.batch_delete_column = []  # Reset batch delete memory on new file load
                self.batch_insert_after_col = None  # Reset batch insert reference on new file load
                
                # Display original in left panel
                self.table_original.config(state='normal')
                self.table_original.delete(1.0, tk.END)
                self.table_original.insert(tk.END, self.df.to_string(index=False))
                self.table_original.config(state='disabled')

                # Display modified in right panel (initially same as original)
                self.refresh_modified_view()

                # Update position menu with column options
                col_names = list(self.df.columns)
                positions = ["At start"] + [f"After {col}" for col in col_names] + ["At end"]
                self.col_position_menu['values'] = positions
                self.col_position_menu.set(positions[-1])  # Default to "At end"

                self.log_box.insert(tk.END, f"✅ Loaded: {path}\n  Rows: {len(self.df)}, Columns: {len(self.df.columns)}\n")
                self.log_box.see(tk.END)

            except Exception as e:
                messagebox.showerror("Load Error", f"Failed to load file:\n{e}")
                self.log_box.insert(tk.END, f"❌ Load error: {e}\n")
                self.log_box.see(tk.END)

    def refresh_modified_view(self):
        """Refresh the modified data display on the right panel (with metadata preview)."""
        if self.df_modified is None:
            return
        self.table_modified.config(state='normal')
        self.table_modified.delete(1.0, tk.END)
        
        # Get metadata and add to preview
        metadata_content = self.metadata_text.get(1.0, tk.END).strip()
        if metadata_content:
            self.table_modified.insert(tk.END, metadata_content)
            self.table_modified.insert(tk.END, '\n')
        
        # Add data
        self.table_modified.insert(tk.END, self.df_modified.to_string(index=False))
        self.table_modified.config(state='disabled')
        
        # Update delete dropdown with current column names
        col_names = list(self.df_modified.columns)
        self.col_delete_menu['values'] = col_names
        if col_names:
            self.col_delete_menu.set(col_names[-1])  # Default to last column

    def update_end_display(self):
        """Update the calculated end value display based on start/step."""
        if self.df_modified is None:
            self.col_end_label.config(text="—")
            self.col_preview_label.config(text="")
            return

        try:
            start = float(self.col_start_entry.get())
            step = float(self.col_step_entry.get())
            num_rows = len(self.df_modified)
            
            if step <= 0:
                self.col_end_label.config(text="invalid", fg="red")
                self.col_preview_label.config(text="Step must be > 0", fg="red")
                return
            
            # Calculate end value: start + (num_rows - 1) * step
            end = start + (num_rows - 1) * step
            self.col_end_label.config(text=f"{end:.2f}", fg="blue")
            self.col_preview_label.config(text=f"Will generate {num_rows} values", fg="green")
            
        except ValueError:
            self.col_end_label.config(text="—", fg="gray")
            self.col_preview_label.config(text="", fg="gray")

    def save_file(self):
        if self.df_modified is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return

        # Generate default filename based on loaded file
        default_filename = ""
        if self.current_file:
            import os
            base_name = os.path.splitext(os.path.basename(self.current_file))[0]
            ext = os.path.splitext(self.current_file)[1]
            default_filename = f"{base_name}_modified{ext}"

        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=default_filename,
            filetypes=[("Text Files", "*.txt"), ("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not save_path:
            return

        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                # Write metadata if present
                metadata_content = self.metadata_text.get(1.0, tk.END).strip()
                if metadata_content:
                    f.write(metadata_content)
                    # Single blank line separator between metadata and data
                    f.write('\n')
                
                # Write modified data
                f.write(self.df_modified.to_csv(index=False))
            
            messagebox.showinfo("Success", f"Modified file saved to:\n{save_path}")
            self.log_box.insert(tk.END, f"✅ Saved: {save_path}\n")
            self.log_box.see(tk.END)
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save file:\n{e}")
            self.log_box.insert(tk.END, f"❌ Save error: {e}\n")
            self.log_box.see(tk.END)

    def insert_column(self):
        """Insert a new column with start/step values (end auto-calculated)."""
        if self.df_modified is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return

        header = self.col_header_entry.get().strip()
        if not header:
            messagebox.showwarning("Missing Header", "Please enter a column header.")
            return

        try:
            start = float(self.col_start_entry.get())
            step = float(self.col_step_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Start and Step must be numbers.")
            return

        if step <= 0:
            messagebox.showerror("Invalid Step", "Step must be positive.")
            return

        try:
            # Generate sequence matching number of rows
            num_values = len(self.df_modified)
            values = [start + i * step for i in range(num_values)]
            end = start + (num_values - 1) * step

            # Determine insertion position
            position_text = self.col_position_menu.get()
            if position_text == "At start":
                insert_pos = 0
                self.batch_insert_after_col = "__START__"  # Special marker for start
            elif position_text == "At end":
                insert_pos = len(self.df_modified.columns)
                self.batch_insert_after_col = "__END__"  # Special marker for end
            else:
                # Extract column name from "After column_name"
                col_name = position_text.replace("After ", "")
                insert_pos = list(self.df_modified.columns).index(col_name) + 1
                self.batch_insert_after_col = col_name  # Store the column reference

            # Insert column into modified dataframe
            self.df_modified.insert(insert_pos, header, values)

            # Refresh modified panel
            self.refresh_modified_view()

            # Update position menu
            col_names = list(self.df_modified.columns)
            positions = ["At start"] + [f"After {col}" for col in col_names] + ["At end"]
            self.col_position_menu['values'] = positions

            self.log_box.insert(tk.END, f"✅ Column {header} inserted: {num_values} values from {start} to {end:.2f} (step {step})\n")
            self.log_box.see(tk.END)

        except Exception as e:
            messagebox.showerror("Insertion Error", f"Failed to insert column:\n{e}")
            self.log_box.insert(tk.END, f"❌ Insertion error: {e}\n")
            self.log_box.see(tk.END)

    def delete_selected_column(self):
        """Delete the selected column from the modified dataframe."""
        if self.df_modified is None:
            messagebox.showwarning("No Data", "Please load a file first.")
            return

        col_to_delete = self.col_delete_menu.get()
        if not col_to_delete:
            messagebox.showwarning("No Selection", "Please select a column to delete.")
            return

        try:
            # Add to deletion list for batch processing (avoid duplicates)
            if col_to_delete not in self.batch_delete_column:
                self.batch_delete_column.append(col_to_delete)
            
            self.df_modified.drop(columns=[col_to_delete], inplace=True)

            # Refresh modified panel
            self.refresh_modified_view()

            # Update position menu
            col_names = list(self.df_modified.columns)
            positions = ["At start"] + [f"After {col}" for col in col_names] + ["At end"]
            self.col_position_menu['values'] = positions

            self.log_box.insert(tk.END, f"✅ Column {col_to_delete} deleted\n")
            self.log_box.see(tk.END)

        except Exception as e:
            messagebox.showerror("Deletion Error", f"Failed to delete column:\n{e}")
            self.log_box.insert(tk.END, f"❌ Deletion error: {e}\n")
            self.log_box.see(tk.END)

    def clear_metadata(self):
        """Clear all metadata from the text box."""
        self.metadata_text.delete(1.0, tk.END)
        self.update_metadata_preview()
        self.log_box.insert(tk.END, f"✅ Metadata cleared\n")
        self.log_box.see(tk.END)

    def update_metadata_preview(self):
        """Show metadata character count and refresh modified view preview."""
        metadata_content = self.metadata_text.get(1.0, tk.END).rstrip('\n')
        char_count = len(metadata_content)
        line_count = len(metadata_content.split('\n')) if metadata_content else 0
        
        # Update character count label
        self.metadata_char_label.config(text=f"({char_count} chars, {line_count} lines)")
        
        # Refresh modified data panel to show metadata + data together
        self.refresh_modified_view()

    # === Batch Processing ===
    def open_batch_window(self):
        """Open batch processing window."""
        batch_win = tk.Toplevel(self.master)
        batch_win.title("Batch Process - Data Inserter")
        batch_win.geometry("620x450")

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
        info_text = "Uses current column insertion settings and metadata for all files"
        if self.batch_delete_column:
            cols_to_delete = ", ".join(self.batch_delete_column)
            info_text += f"\nColumns to delete: {cols_to_delete}"
        tk.Label(container, text=info_text,
                 fg="blue", font=('Arial', 9, 'italic')).grid(row=2, column=0, columnspan=3, pady=8)

        # Start Button
        start_btn = tk.Button(container, text="Start Batch Processing",
                             command=lambda: self.start_batch_processing(input_entry.get(), output_entry.get(),
                                                                         progress_bar, status_label, log_text))
        start_btn.grid(row=3, column=1, pady=10)

        # Progress Bar
        progress_bar = ttk.Progressbar(container, length=450, mode='determinate')
        progress_bar.grid(row=4, column=0, columnspan=3, pady=10)

        # Status Label
        status_label = tk.Label(container, text="", fg="black")
        status_label.grid(row=5, column=0, columnspan=3)

        # Log
        tk.Label(container, text="Log:").grid(row=6, column=0, sticky='nw', padx=5, pady=5)
        log_text = scrolledtext.ScrolledText(container, width=80, height=12, wrap=tk.WORD)
        log_text.grid(row=7, column=0, columnspan=3, padx=10, pady=(5, 20))

    def browse_folder(self, entry_widget):
        folder = filedialog.askdirectory()
        if folder:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, folder)

    def start_batch_processing(self, input_folder, output_folder, progress_bar, status_label, log_text):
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

        # Get metadata (optional)
        metadata_content = self.metadata_text.get(1.0, tk.END).strip()

        # Get column insertion parameters (optional)
        header = self.col_header_entry.get().strip()
        start = None
        step = None
        insert_after_col = self.batch_insert_after_col  # Get stored column reference

        if header:  # Only validate if user wants to insert a column
            try:
                start = float(self.col_start_entry.get())
                step = float(self.col_step_entry.get())
            except ValueError:
                messagebox.showerror("Invalid Parameters", "Start and Step must be numbers.")
                return

            if step <= 0:
                messagebox.showerror("Invalid Step", "Step must be positive.")
                return

        # Get column deletion list (optional, from memory)
        cols_to_delete = self.batch_delete_column if self.batch_delete_column else []

        # Check if at least one action is configured
        if not metadata_content and not header and not cols_to_delete:
            messagebox.showwarning("Nothing to Do", "Please enter metadata, column header, and/or select a column to delete.")
            return

        thread = threading.Thread(target=self.batch_process_files,
                                  args=(input_folder, output_folder, progress_bar, status_label, log_text,
                                        metadata_content, header, start, step, insert_after_col, cols_to_delete),
                                  daemon=True)
        thread.start()

    def batch_process_files(self, input_folder, output_folder, progress_bar, status_label, log_text,
                           metadata_content, col_header, col_start, col_step, insert_after_col, cols_to_delete=None):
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
            output_name = f"{base_name}_modified.txt"
            output_path = os.path.join(output_folder, output_name)

            try:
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
                        with open(input_path, 'r', encoding=enc) as f:
                            raw_text = f.read()
                        break
                    except UnicodeDecodeError as e:
                        last_error = e
                        continue

                if not raw_text:
                    raise Exception(f"Failed to decode {input_path} with encodings {candidates}. Last error: {last_error}")
                
                # Parse file
                try:
                    df = pd.read_csv(StringIO(raw_text), sep=None, engine='python')
                except:
                    df = pd.read_csv(StringIO(raw_text))
                
                df.dropna(axis=1, how='all', inplace=True)

                # Track actions
                actions = []

                # Insert column FIRST (if header is provided)
                if col_header:
                    num_values = len(df)
                    values = [col_start + i * col_step for i in range(num_values)]

                    # Determine insertion position using stored column reference
                    if insert_after_col == "__START__":
                        final_insert_pos = 0
                    elif insert_after_col == "__END__":
                        final_insert_pos = len(df.columns)
                    elif insert_after_col and insert_after_col in df.columns:
                        # Find the column and insert after it
                        final_insert_pos = list(df.columns).index(insert_after_col) + 1
                    else:
                        # Fallback to end if reference column not found
                        final_insert_pos = len(df.columns)
                        if insert_after_col:
                            actions.append(f"ref column '{insert_after_col}' not found, inserting at end")

                    df.insert(final_insert_pos, col_header, values)
                    actions.append(f"column {col_header} inserted")

                # Delete columns SECOND (if specified, after insertion to preserve position)
                if cols_to_delete:
                    for col_to_delete in cols_to_delete:
                        if col_to_delete in df.columns:
                            df.drop(columns=[col_to_delete], inplace=True)
                            actions.append(f"column {col_to_delete} deleted")
                        else:
                            actions.append(f"column {col_to_delete} not found (skipped)")

                # Track metadata if present
                if metadata_content:
                    actions.append("metadata added")

                # Write output file
                with open(output_path, 'w', encoding='utf-8') as f:
                    if metadata_content:
                        f.write(metadata_content)
                        f.write("\n")
                    f.write(df.to_csv(index=False))

                action_str = ", ".join(actions) if actions else "processed"
                log_text.insert(tk.END, f"✅ {filename}: {len(df)} rows ({action_str})\n")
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

    def show_help(self):
        """Show help dialog explaining this tool's purpose and workflow."""
        help_window = tk.Toplevel(self.master)
        help_window.title("About :: Data Inserter")
        help_window.geometry("650x550")
        
        try:
            help_window.iconbitmap(r"icon-png.ico")
        except:
            pass

        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=15, pady=15, font=('Consolas', 9))
        text_widget.pack(fill=tk.BOTH, expand=True)

        help_text = """
DATA INSERTER TOOL
==================

PURPOSE
───────
Add metadata and insert sequential columns into data files.
Supports both single-file and batch processing modes.
Handles multiple character encodings including Japanese metadata.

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
   • Select data file (.txt or .csv)
   • View original data (left panel) and modified preview (right panel)

3. Add Metadata (Optional):
   • Enter free-form text in metadata box
   • Preview updates in real-time in right panel
   • Metadata is prepended before data in output

4. Insert Column (Optional):
   • Column Header: name for new column
   • Start: initial value
   • Step: increment between rows
   • End: auto-calculated as Start + (rows-1) × Step
   • Position: insert location (start, after column, or end)

5. Delete Column (Optional):
   • Select column from dropdown and delete

6. Save:
   • Output file: original_name_modified.txt
   • Contains metadata (if added) and modified data

BATCH PROCESSING
────────────────
• Process multiple files with same encoding + metadata/column settings
• Select input/output folders
• Operations applied in order:
  - Insert new column (if configured)
  - Delete specified columns (if configured)
  - Add metadata
• Multiple columns can be deleted (one at a time in single-file mode)
• Column insertion happens at STORED POSITION, then deletions applied
• Skips deletion if column doesn't exist in a file
• Applies selected encoding to ALL files in batch
• Output files: original_name_modified.txt

FEATURES
────────
• Multi-encoding file support (UTF-8, Windows, Shift-JIS, Latin-1)
• Live preview of modifications
• Real-time metadata updates
• Flexible column positioning
• Independent metadata and column operations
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
    try:
        root.iconbitmap(r"icon-png.ico")
    except:
        pass
    root.geometry("900x700")
    app = DataInserterApp(root)
    root.mainloop()
