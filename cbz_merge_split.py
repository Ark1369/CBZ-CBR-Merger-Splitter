#To install Dependencies - Run the following command in terminal

#pip install rarfile tkinterdnd2

#To Run Script run the following command in terminal in the folder script is placed in

#python cbz_merge_split.py

#Or run it via UV, which auto installs all dependencies.

#pip install uv

#uv run cbz_merge_split.py

# /// script
# dependencies = [
#     "rarfile",
#     "tkinterdnd2",
# ]
# ///

#----------------Script Starts here----------------#

import os
import sys
import zipfile
import rarfile
import shutil
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import threading
from typing import List, Tuple, Dict
import re
from collections import defaultdict

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    HAS_DND = True
except ImportError:
    HAS_DND = False
    print("tkinterdnd2 not found. Drag-and-drop will be disabled.")
    print("Install with: pip install tkinterdnd2")


class ComicArchiveTool:
    def __init__(self, root):
        self.root = root
        self.root.title("CBZ/CBR Merger & Splitter")
        self.root.geometry("1000x700")
        self.root.minsize(1000, 800)

        # Variables
        self.files_to_merge = []
        self.files_to_split = []
        self.merge_completed = False
        self.split_completed = False
        self.log_visible = tk.BooleanVar(value=False)

        # Configure grid weights for main window
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.setup_ui()
        
        # Clean up on close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Keyboard shortcuts
        self.root.bind('<Control-m>', lambda e: self.notebook.select(0))
        self.root.bind('<Control-s>', lambda e: self.notebook.select(1))
        self.root.bind('<Control-l>', lambda e: self.log_text.delete(1.0, tk.END))

    def on_closing(self):
        """Clean up temp directories before closing"""
        temp_patterns = ["temp_merge", "temp_split"]
        for pattern in temp_patterns:
            try:
                for item in os.listdir('.'):
                    if item.startswith(pattern) and os.path.isdir(item):
                        shutil.rmtree(item)
            except:
                pass
        self.root.destroy()

    def setup_ui(self):
        # Main container using grid
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky="nsew")
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.grid(row=0, column=0, sticky="nsew", pady=(0, 5))

        # Merge tab
        self.merge_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.merge_frame, text="📚 Merge CBZ/CBR")
        self.setup_merge_ui()

        # Split tab
        self.split_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.split_frame, text="✂️ Split CBZ/CBR")
        self.setup_split_ui()

        # Log frame at bottom
        self.log_container = ttk.Frame(main_container)
        self.log_container.grid(row=1, column=0, sticky="ew")
        
        # Log header
        log_header = ttk.Frame(self.log_container)
        log_header.pack(fill=tk.X)
        
        self.log_toggle_btn = ttk.Button(log_header, text="📋 Log ▶",  
                                          command=self.toggle_log, width=12)
        self.log_toggle_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(log_header, text="Clear Log", 
                  command=lambda: self.log_text.delete(1.0, tk.END),
                  width=12).pack(side=tk.LEFT)
        
        # Log text area
        self.log_frame = ttk.Frame(self.log_container)
        # self.log_frame.pack(fill=tk.BOTH, pady=(5, 0))  # Start collapsed
        
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame, height=6, wrap=tk.WORD,
            bg="#1e1e1e", fg="#00ff00",
            insertbackground="white",
            font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def toggle_log(self):
        """Toggle log visibility"""
        if self.log_visible.get():
            self.log_frame.pack_forget()
            self.log_toggle_btn.config(text="📋 Log ▶")
            self.log_visible.set(False)
        else:
            self.log_frame.pack(fill=tk.BOTH, pady=(5, 0))
            self.log_toggle_btn.config(text="📋 Log ▼")
            self.log_visible.set(True)

    # ==================== MERGE TAB ====================

    def setup_merge_ui(self):
        # Configure grid weights for responsive layout
        self.merge_frame.grid_rowconfigure(0, weight=3)
        self.merge_frame.grid_rowconfigure(1, weight=0)
        self.merge_frame.grid_rowconfigure(2, weight=0)
        self.merge_frame.grid_rowconfigure(3, weight=0)
        self.merge_frame.grid_rowconfigure(4, weight=0)
        self.merge_frame.grid_columnconfigure(0, weight=1)

        # ===== FILE LIST SECTION =====
        list_frame = ttk.LabelFrame(self.merge_frame, text="Files to Merge", padding="10")
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        # Info label
        ttk.Label(list_frame, text="Drag & Drop Files/Folders here, or use Buttons below", 
                 foreground="gray", font=('Segoe UI', 9)).grid(row=0, column=0, sticky="w", pady=(0, 5))

        # Listbox with scrollbar
        list_container = ttk.Frame(list_frame)
        list_container.grid(row=1, column=0, sticky="nsew")
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.merge_listbox = tk.Listbox(
            list_container, yscrollcommand=scrollbar.set,
            selectmode=tk.EXTENDED, font=('Segoe UI', 9),
            activestyle='none')
        self.merge_listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.merge_listbox.yview)

        if HAS_DND:
            self.merge_listbox.drop_target_register(DND_FILES)
            self.merge_listbox.dnd_bind('<<Drop>>', self.on_drop_merge)

        # Buttons
        btn_container = ttk.Frame(list_frame)
        btn_container.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        ttk.Button(btn_container, text="➕ Add Files", command=self.add_merge_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_container, text="📁 Add Folder", command=self.add_merge_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="➖ Remove", command=self.remove_merge_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="🗑️ Clear All", command=self.clear_merge_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="⬆️ Up", command=lambda: self.move_item(-1)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="⬇️ Down", command=lambda: self.move_item(1)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="🔍 Detect Volumes", command=self.detect_merge_volumes).pack(side=tk.LEFT, padx=5)

        # ===== MERGE MODE SECTION =====
        mode_frame = ttk.LabelFrame(self.merge_frame, text="Merge Mode", padding="10")
        mode_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        mode_frame.grid_columnconfigure(0, weight=1)

        self.merge_mode_var = tk.StringVar(value="single")
        ttk.Radiobutton(mode_frame, text="Single File (Merge loaded files into one CBZ)", 
                       variable=self.merge_mode_var, value="single",
                       command=self.update_merge_mode).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Radiobutton(mode_frame, text="Auto-Group by Volume (Create Separate CBZ per Volume)", 
                       variable=self.merge_mode_var, value="auto_volume",
                       command=self.update_merge_mode).grid(row=1, column=0, sticky="w", pady=2)

        # Volume preview (hidden by default)
        self.volume_preview_frame = ttk.Frame(mode_frame)
        self.volume_preview_frame.grid(row=2, column=0, sticky="ew", pady=(5, 0))
        self.volume_preview_frame.grid_columnconfigure(0, weight=1)
        self.volume_preview_frame.grid_remove()

        self.merge_volumes_display = scrolledtext.ScrolledText(
            self.volume_preview_frame, height=4, wrap=tk.WORD,
            state=tk.DISABLED, font=('Consolas', 8))
        self.merge_volumes_display.grid(row=0, column=0, sticky="ew")

        # ===== OUTPUT SECTION =====
        output_frame = ttk.LabelFrame(self.merge_frame, text="Output Settings", padding="10")
        output_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        output_frame.grid_columnconfigure(1, weight=1)

        # Single file output (default visible)
        self.single_output_frame = ttk.Frame(output_frame)
        self.single_output_frame.grid(row=0, column=0, columnspan=3, sticky="ew")
        self.single_output_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(self.single_output_frame, text="Filename:", width=12).grid(row=0, column=0, sticky="w")
        self.merge_output_var = tk.StringVar(value="merged_output.cbz")
        ttk.Entry(self.single_output_frame, textvariable=self.merge_output_var).grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Button(self.single_output_frame, text="Browse", command=self.browse_merge_output).grid(row=0, column=2)

        # Volume output (hidden by default)
        self.volume_output_frame = ttk.Frame(output_frame)
        self.volume_output_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(self.volume_output_frame, text="Directory:", width=12).grid(row=0, column=0, sticky="w")
        self.merge_volume_output_var = tk.StringVar()
        ttk.Entry(self.volume_output_frame, textvariable=self.merge_volume_output_var).grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Button(self.volume_output_frame, text="Browse", command=self.browse_merge_volume_output).grid(row=0, column=2)
        ttk.Label(self.volume_output_frame, text="(Leave empty to use first file's directory)", 
                 foreground="gray", font=('Segoe UI', 8)).grid(row=1, column=1, sticky="w", pady=(2, 0))

        # ===== OPTIONS SECTION =====
        options_frame = ttk.LabelFrame(self.merge_frame, text="Options", padding="10")
        options_frame.grid(row=3, column=0, sticky="ew", pady=(0, 10))

        self.merge_preserve_filenames_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, 
                       text="Preserve Original Filenames (e.g., 0001_original_name.jpg, else will use 0001.jpg)",
                       variable=self.merge_preserve_filenames_var).pack(anchor=tk.W)

        # ===== MERGE BUTTON =====
        ttk.Button(self.merge_frame, text="🚀 Merge Files", 
                  command=self.merge_files).grid(row=4, column=0, pady=(0, 5))

    def update_merge_mode(self):
        """Update UI based on merge mode selection"""
        if self.merge_mode_var.get() == "single":
            self.volume_preview_frame.grid_remove()
            self.volume_output_frame.grid_remove()
            self.single_output_frame.grid()
        else:
            self.single_output_frame.grid_remove()
            self.volume_output_frame.grid(row=0, column=0, columnspan=3, sticky="ew")
            self.volume_preview_frame.grid()
            if self.files_to_merge:
                self.detect_merge_volumes()

    # ==================== SPLIT TAB ====================

    def setup_split_ui(self):
        # Configure grid weights
        self.split_frame.grid_rowconfigure(0, weight=3)  # File list
        self.split_frame.grid_rowconfigure(1, weight=0)  # Mode
        self.split_frame.grid_rowconfigure(2, weight=0)  # Preview/Manual (dynamic)
        self.split_frame.grid_rowconfigure(3, weight=0)  # Output
        self.split_frame.grid_rowconfigure(4, weight=0)  # Options
        self.split_frame.grid_rowconfigure(5, weight=0)  # Button
        self.split_frame.grid_columnconfigure(0, weight=1)

        # ===== FILE LIST SECTION =====
        list_frame = ttk.LabelFrame(self.split_frame, text="Files to Split", padding="10")
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(list_frame, text="Drag & Drop Files/Folders here, or use Buttons below", 
                 foreground="gray", font=('Segoe UI', 9)).grid(row=0, column=0, sticky="w", pady=(0, 5))

        # Listbox
        list_container = ttk.Frame(list_frame)
        list_container.grid(row=1, column=0, sticky="nsew")
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.split_listbox = tk.Listbox(
            list_container, yscrollcommand=scrollbar.set,
            selectmode=tk.EXTENDED, font=('Segoe UI', 9),
            activestyle='none')
        self.split_listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.split_listbox.yview)

        if HAS_DND:
            self.split_listbox.drop_target_register(DND_FILES)
            self.split_listbox.dnd_bind('<<Drop>>', self.on_drop_split)

        # Buttons
        btn_container = ttk.Frame(list_frame)
        btn_container.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        ttk.Button(btn_container, text="➕ Add Files", command=self.add_split_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_container, text="📁 Add Folder", command=self.add_split_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="➖ Remove", command=self.remove_split_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="🗑️ Clear All", command=self.clear_split_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_container, text="🔍 Analyze All", command=self.analyze_all_split_files).pack(side=tk.LEFT, padx=5)

        # ===== SPLIT MODE SECTION =====
        mode_frame = ttk.LabelFrame(self.split_frame, text="Split Mode", padding="10")
        mode_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.split_mode_var = tk.StringVar(value="auto")
        ttk.Radiobutton(mode_frame, text="Auto-Detect Volumes with Smart Merging (recommended)", 
                       variable=self.split_mode_var, value="auto",
                       command=self.update_split_mode).pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(mode_frame, text="Manual Split by Page Numbers (Single File)", 
                       variable=self.split_mode_var, value="manual",
                       command=self.update_split_mode).pack(anchor=tk.W, pady=2)

        # ===== AUTO PREVIEW SECTION =====
        self.auto_split_preview_frame = ttk.LabelFrame(self.split_frame, text="Volume Detection Preview", padding="10")
        self.auto_split_preview_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        self.auto_split_preview_frame.grid_columnconfigure(0, weight=1)

        self.split_preview_display = scrolledtext.ScrolledText(
            self.auto_split_preview_frame, height=6, wrap=tk.WORD,
            state=tk.DISABLED, font=('Consolas', 8))
        self.split_preview_display.grid(row=0, column=0, sticky="ew")

        # ===== MANUAL SPLIT SECTION =====
        self.manual_split_frame = ttk.LabelFrame(self.split_frame, text="Manual Split Settings", padding="10")
        self.manual_split_frame.grid_columnconfigure(1, weight=1)

        # File info row
        ttk.Label(self.manual_split_frame, text="File:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.manual_file_label = ttk.Label(self.manual_split_frame, text="No file selected", 
                                           font=('Segoe UI', 9, 'italic'), foreground='gray')
        self.manual_file_label.grid(row=0, column=1, sticky="w")

        ttk.Label(self.manual_split_frame, text="Pages:").grid(row=0, column=2, sticky="w", padx=(20, 5))
        self.total_pages_var = tk.StringVar(value="N/A")
        ttk.Label(self.manual_split_frame, textvariable=self.total_pages_var, 
                 font=('Segoe UI', 9, 'bold')).grid(row=0, column=3, sticky="w")

        ttk.Button(self.manual_split_frame, text="Analyze", 
                  command=self.analyze_manual_split_file).grid(row=0, column=4, sticky="e", padx=(10, 0))

        # Split points row
        ttk.Label(self.manual_split_frame, text="Split at:").grid(row=1, column=0, sticky="w", padx=(0, 5), pady=(10, 0))
        self.split_points_var = tk.StringVar()
        ttk.Entry(self.manual_split_frame, textvariable=self.split_points_var).grid(row=1, column=1, columnspan=4, sticky="ew", pady=(10, 0))

        ttk.Label(self.manual_split_frame, text="Example: 100, 200, 300 (creates 4 files)", 
                 foreground="gray", font=('Segoe UI', 8)).grid(row=2, column=1, columnspan=4, sticky="w", pady=(2, 0))

        # ===== OUTPUT SECTION =====
        output_frame = ttk.LabelFrame(self.split_frame, text="Output Settings", padding="10")
        output_frame.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        output_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(output_frame, text="Directory:", width=12).grid(row=0, column=0, sticky="w")
        self.split_output_var = tk.StringVar()
        ttk.Entry(output_frame, textvariable=self.split_output_var).grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Button(output_frame, text="Browse", command=self.browse_split_output).grid(row=0, column=2)
        ttk.Label(output_frame, text="(Leave empty to use each file's directory)", 
                 foreground="gray", font=('Segoe UI', 8)).grid(row=1, column=1, sticky="w", pady=(2, 0))

        # ===== OPTIONS SECTION =====
        options_frame = ttk.LabelFrame(self.split_frame, text="Options", padding="10")
        options_frame.grid(row=4, column=0, sticky="ew", pady=(0, 10))

        self.split_preserve_filenames_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, 
                       text="Preserve Original Filenames (e.g., 0001_original_name.jpg, else will use 0001.jpg)",
                       variable=self.split_preserve_filenames_var).pack(anchor=tk.W, pady=(0, 5))

        self.delete_after_split_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, 
                       text="⚠️ Delete Original Files after Successful Split (Use with Caution!)",
                       variable=self.delete_after_split_var).pack(anchor=tk.W)

        # ===== SPLIT BUTTON =====
        self.split_button = ttk.Button(self.split_frame, text="🚀 Split Files", 
                                       command=self.split_files)
        self.split_button.grid(row=5, column=0, pady=(0, 5))

        self.update_split_mode()

    def update_split_mode(self):
        """Update UI based on split mode selection"""
        if self.split_mode_var.get() == "auto":
            self.manual_split_frame.grid_remove()
            self.auto_split_preview_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
            self.split_button.config(text="🚀 Split All Files by Volume (Smart Merge)")
            if self.files_to_split:
                self.analyze_all_split_files()
        else:
            self.auto_split_preview_frame.grid_remove()
            self.manual_split_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
            self.split_button.config(text="🚀 Split Selected File")

    # ==================== SHARED UTILITY METHODS ====================

    def sanitize_filename(self, filename):
        """Remove invalid characters from filename"""
        invalid_chars = '<>:"|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        filename = filename.strip(' .')
        if len(filename) > 200:
            name, ext = os.path.splitext(filename)
            filename = name[:200] + ext
        return filename

    def generate_filename(self, counter, original_name, preserve_original):
        """Generate filename based on user preferences"""
        file_ext = os.path.splitext(original_name)[1]
        
        if preserve_original:
            clean_name = os.path.basename(original_name)
            name_without_ext = os.path.splitext(clean_name)[0]
            sanitized = self.sanitize_filename(name_without_ext)
            return f"{counter:04d}_{sanitized}{file_ext}"
        else:
            return f"{counter:04d}{file_ext}"

    def extract_volume_number(self, filename):
        """Extract volume number from filename using various patterns"""
        patterns = [
            r'[._\-\s\(]?v(\d+)',
            r'[._\-\s\(]?v.(\d+)',
            r'[._\-\s\(]?vol(\d+)',
            r'[._\-\s\(]?vol-(\d+)',
            r'[._\-\s\(]?vo(\d+)',
            r'[._\-\s\(]?vol.(\d+)',
            r'[._\-\s\(]?volume[\s._\-]?(\d+)',
        ]
        filename_lower = filename.lower()
        for pattern in patterns:
            match = re.search(pattern, filename_lower)
            if match:
                return int(match.group(1))
        return None

    def extract_base_name_for_volume(self, filenames):
        """Extract common base name from filenames"""
        if not filenames:
            return "output"
        first = os.path.splitext(filenames[0])[0]
        patterns = [
            r'[._\-\s\(]?v\d+', r'[._\-\s\(]?vol\.?\s?\d+',
            r'[._\-\s\(]?vol\d+', r'[._\-\s\(]?vol\.?\s?\d+',
            r'[._\-\s\(]?vol.\d+', r'[._\-\s\(]?vol\.?\s?\d+',
            r'[._\-\s\(]?volume\.?\s?\d+', r'\s+\d+$', r'[._\-]+$'
        ]
        result = first
        for pattern in patterns:
            result = re.sub(pattern, '', result, flags=re.IGNORECASE)
        result = re.sub(r'[._\-\s]+$', '', result)
        result = re.sub(r'\s+', ' ', result).strip()
        return result if result else "output"

    def log(self, message):
        """Add message to log window"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def scan_folder_for_comics(self, folder_path):
        """Recursively scan folder for CBZ/CBR files"""
        comic_files = []
        try:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith(('.cbz', '.cbr')):
                        comic_files.append(os.path.join(root, file))
        except Exception as e:
            self.log(f"ERROR scanning folder {folder_path}: {str(e)}")
        return sorted(comic_files)

    def parse_drop_items(self, data):
        """Parse dropped data to extract file/folder paths"""
        items = []
        if data.startswith('{'):
            data = data.strip('{}')
            items = [item.strip() for item in data.split('} {')]
        else:
            items = data.split()
        cleaned_items = []
        for item in items:
            cleaned = item.strip('{}')
            if os.path.exists(cleaned):
                cleaned_items.append(cleaned)
        return cleaned_items

    # ==================== MERGE-SPECIFIC METHODS ====================

    def auto_clear_if_needed(self):
        """Auto-clear the merge list if previous merge was successful"""
        if len(self.files_to_merge) > 0:
            self.log("Auto-clearing previous merge list...")
            self.merge_listbox.delete(0, tk.END)
            self.files_to_merge.clear()
            self.merge_completed = False


    def on_drop_merge(self, event):
        """Handle drag and drop for merge tab"""
        self.auto_clear_if_needed()
        items = self.parse_drop_items(event.data)
        added_count = 0
        for item in items:
            if os.path.isfile(item) and item.lower().endswith(('.cbz', '.cbr')):
                if item not in self.files_to_merge:
                    self.files_to_merge.append(item)
                    self.merge_listbox.insert(tk.END, os.path.basename(item))
                    added_count += 1
            elif os.path.isdir(item):
                self.log(f"Scanning folder: {os.path.basename(item)}")
                comic_files = self.scan_folder_for_comics(item)
                for file in comic_files:
                    if file not in self.files_to_merge:
                        self.files_to_merge.append(file)
                        self.merge_listbox.insert(tk.END, os.path.basename(file))
                        added_count += 1
                self.log(f"  Found {len(comic_files)} comic file(s) in folder")
        if added_count > 0:
            self.log(f"Added {added_count} file(s) to merge list")

    def add_merge_files(self):
        """Add files to merge list"""
        self.auto_clear_if_needed()
        files = filedialog.askopenfilenames(
            title="Select CBZ/CBR files",
            filetypes=[("Comic Archives", "*.cbz *.cbr"), ("All Files", "*.*")]
        )
        for file in files:
            if file not in self.files_to_merge:
                self.files_to_merge.append(file)
                self.merge_listbox.insert(tk.END, os.path.basename(file))
        if files:
            self.log(f"Added {len(files)} file(s) to merge list")

    def add_merge_folder(self):
        """Add folder to merge list"""
        self.auto_clear_if_needed()
        folder = filedialog.askdirectory(title="Select folder containing CBZ/CBR files")
        if folder:
            self.log(f"Scanning folder: {os.path.basename(folder)}")
            comic_files = self.scan_folder_for_comics(folder)
            added_count = 0
            for file in comic_files:
                if file not in self.files_to_merge:
                    self.files_to_merge.append(file)
                    self.merge_listbox.insert(tk.END, os.path.basename(file))
                    added_count += 1
            if added_count > 0:
                self.log(f"Added {added_count} file(s) from folder")
            else:
                self.log("No comic files found in folder")

    def remove_merge_files(self):
        """Remove selected files from merge list"""
        selected = self.merge_listbox.curselection()
        for index in reversed(selected):
            self.merge_listbox.delete(index)
            del self.files_to_merge[index]
        if selected:
            self.log(f"Removed {len(selected)} file(s) from merge list")

    def clear_merge_files(self):
        """Clear merge list"""
        self.merge_listbox.delete(0, tk.END)
        self.files_to_merge.clear()
        self.merge_completed = False
        self.log("Cleared merge list")

    def move_item(self, direction):
        """Move selected item up or down in merge list"""
        selected = self.merge_listbox.curselection()
        if not selected:
            return
        for index in selected:
            if direction == -1 and index == 0:
                continue
            if direction == 1 and index == len(self.files_to_merge) - 1:
                continue
            new_index = index + direction
            self.files_to_merge[index], self.files_to_merge[new_index] = \
                self.files_to_merge[new_index], self.files_to_merge[index]
            item = self.merge_listbox.get(index)
            self.merge_listbox.delete(index)
            self.merge_listbox.insert(new_index, item)
            self.merge_listbox.selection_set(new_index)

    def browse_merge_output(self):
        """Browse for merge output file"""
        initial_dir = None
        if self.files_to_merge:
            initial_dir = os.path.dirname(self.files_to_merge[0])
        filename = filedialog.asksaveasfilename(
            title="Save merged file as",
            initialdir=initial_dir,
            defaultextension=".cbz",
            filetypes=[("CBZ Archive", "*.cbz"), ("All Files", "*.*")]
        )
        if filename:
            self.merge_output_var.set(filename)

    def browse_merge_volume_output(self):
        """Browse for volume output directory"""
        initial_dir = None
        if self.files_to_merge:
            initial_dir = os.path.dirname(self.files_to_merge[0])
        directory = filedialog.askdirectory(
            title="Select output directory for volumes",
            initialdir=initial_dir
        )
        if directory:
            self.merge_volume_output_var.set(directory)

    def detect_merge_volumes(self):
        """Detect and display volumes in the merge list"""
        if not self.files_to_merge:
            self.log("No files in merge list")
            return
        volume_groups = {}
        no_volume_files = []
        for file_path in self.files_to_merge:
            filename = os.path.basename(file_path)
            vol_num = self.extract_volume_number(filename)
            if vol_num is not None:
                if vol_num not in volume_groups:
                    volume_groups[vol_num] = []
                volume_groups[vol_num].append(filename)
            else:
                no_volume_files.append(filename)
        self.merge_volumes_display.config(state=tk.NORMAL)
        self.merge_volumes_display.delete(1.0, tk.END)
        if not volume_groups and not no_volume_files:
            self.merge_volumes_display.insert(tk.END, "No files to analyze")
        elif not volume_groups:
            self.merge_volumes_display.insert(tk.END, "❌ No volume markers detected\n")
            self.merge_volumes_display.insert(tk.END, f"All {len(no_volume_files)} files will merge into one CBZ")
        else:
            sorted_vols = sorted(volume_groups.keys())
            for vol in sorted_vols:
                file_count = len(volume_groups[vol])
                self.merge_volumes_display.insert(tk.END, f"✓ Volume {vol:02d}: {file_count} file(s)\n")
            if no_volume_files:
                self.merge_volumes_display.insert(tk.END, f"\n⚠ {len(no_volume_files)} files without volume markers\n")
                self.merge_volumes_display.insert(tk.END, "  (will be grouped as 'no_volume')")
            self.log(f"Detected {len(sorted_vols)} volume(s) in merge list")
        self.merge_volumes_display.config(state=tk.DISABLED)

    def merge_files(self):
        if len(self.files_to_merge) < 1:
            self.log("ERROR: Need at least 1 file to merge")
            return
        self.merge_completed = False
        if self.merge_mode_var.get() == "single":
            if len(self.files_to_merge) < 2:
                self.log("ERROR: Need at least 2 files to merge")
                return
            output_path = self.merge_output_var.get()
            if not output_path:
                self.log("ERROR: No output filename specified")
                return
            if not os.path.isabs(output_path) and os.path.dirname(output_path) == '':
                output_dir = os.path.dirname(self.files_to_merge[0])
                output_path = os.path.join(output_dir, output_path)
            preserve = self.merge_preserve_filenames_var.get()
            thread = threading.Thread(target=self._merge_files_thread, args=(output_path, preserve))
            thread.start()
        else:
            output_dir = self.merge_volume_output_var.get().strip()
            if not output_dir:
                output_dir = os.path.dirname(self.files_to_merge[0])
                self.log(f"Using directory: {output_dir}")
            preserve = self.merge_preserve_filenames_var.get()
            thread = threading.Thread(target=self._merge_by_volume_thread, args=(output_dir, preserve))
            thread.start()

    def _merge_files_thread(self, output_path, preserve_filenames):
        """Single file merge"""
        try:
            self.log(f"Starting merge of {len(self.files_to_merge)} files...")
            if preserve_filenames:
                self.log("📝 Preserving original filenames with sequence prefix")
            else:
                self.log("🔢 Using clean sequential numbering")
            temp_dir = "temp_merge"
            os.makedirs(temp_dir, exist_ok=True)
            comic_info_saved = False
            file_counter = 1
            used_filenames = set()
            for file_path in self.files_to_merge:
                self.log(f"Processing: {os.path.basename(file_path)}")
                if file_path.lower().endswith('.cbz'):
                    archive = zipfile.ZipFile(file_path, 'r')
                else:
                    archive = rarfile.RarFile(file_path, 'r')
                with archive:
                    for item in archive.namelist():
                        if item.endswith('/'):
                            continue
                        if item.lower().endswith('comicinfo.xml'):
                            if not comic_info_saved:
                                archive.extract(item, temp_dir)
                                if item != 'ComicInfo.xml':
                                    os.rename(os.path.join(temp_dir, item), 
                                            os.path.join(temp_dir, 'ComicInfo.xml'))
                                comic_info_saved = True
                                self.log("  Preserved ComicInfo.xml")
                            continue
                        new_name = self.generate_filename(file_counter, item, preserve_filenames)
                        original_new_name = new_name
                        duplicate_counter = 1
                        while new_name in used_filenames:
                            name, ext = os.path.splitext(original_new_name)
                            new_name = f"{name}_dup{duplicate_counter}{ext}"
                            duplicate_counter += 1
                        used_filenames.add(new_name)
                        data = archive.read(item)
                        with open(os.path.join(temp_dir, new_name), 'wb') as f:
                            f.write(data)
                        file_counter += 1
            self.log(f"Creating output file: {os.path.basename(output_path)}")
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for filename in sorted(os.listdir(temp_dir)):
                    file_path = os.path.join(temp_dir, filename)
                    zf.write(file_path, filename)
            shutil.rmtree(temp_dir)
            self.log(f"SUCCESS: Merged {len(self.files_to_merge)} files into {os.path.basename(output_path)}")
            self.log(f"Total pages: {file_counter - 1}")
            self.merge_completed = True
            self.log("List will auto-clear when new files are added")
        except Exception as e:
            self.log(f"ERROR: Merge failed - {str(e)}")
            import traceback
            self.log(traceback.format_exc())
            self.merge_completed = False
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    def _merge_by_volume_thread(self, output_dir, preserve_filenames):
        """Merge files grouped by volume into separate CBZ files"""
        try:
            self.log(f"Starting auto-volume merge of {len(self.files_to_merge)} files...")
            if preserve_filenames:
                self.log("📝 Preserving original filenames with sequence prefix")
            else:
                self.log("🔢 Using clean sequential numbering")
            volume_groups = {}
            no_volume_files = []
            for file_path in self.files_to_merge:
                filename = os.path.basename(file_path)
                vol_num = self.extract_volume_number(filename)
                if vol_num is not None:
                    if vol_num not in volume_groups:
                        volume_groups[vol_num] = []
                    volume_groups[vol_num].append(file_path)
                else:
                    no_volume_files.append(file_path)
            if not volume_groups and not no_volume_files:
                self.log("ERROR: No files to merge")
                return
            total_volumes = len(volume_groups) + (1 if no_volume_files else 0)
            self.log(f"Creating {total_volumes} volume file(s)...")
            sorted_vols = sorted(volume_groups.keys())
            for vol_num in sorted_vols:
                files = volume_groups[vol_num]
                base_name = self.extract_base_name_for_volume([os.path.basename(f) for f in files])
                output_filename = f"{base_name} v{vol_num:02d}.cbz"
                output_path = os.path.join(output_dir, output_filename)
                self.log(f"\n--- Volume {vol_num:02d} ({len(files)} files) ---")
                self._merge_single_volume(files, output_path, vol_num, preserve_filenames)
            if no_volume_files:
                base_name = self.extract_base_name_for_volume([os.path.basename(f) for f in no_volume_files])
                output_filename = f"{base_name} (no_volume).cbz"
                output_path = os.path.join(output_dir, output_filename)
                self.log(f"\n--- Files without volume markers ({len(no_volume_files)} files) ---")
                self._merge_single_volume(no_volume_files, output_path, None, preserve_filenames)
            self.log(f"\n✓ SUCCESS: Created {total_volumes} volume file(s) in {output_dir}")
            self.merge_completed = True
            self.log("List will auto-clear when new files are added")
        except Exception as e:
            self.log(f"ERROR: Auto-volume merge failed - {str(e)}")
            import traceback
            self.log(traceback.format_exc())
            self.merge_completed = False

    def _merge_single_volume(self, files, output_path, vol_num, preserve_filenames):
        """Merge a single volume's files into one CBZ"""
        temp_dir = f"temp_merge_vol_{vol_num if vol_num else 'no_volume'}"
        try:
            os.makedirs(temp_dir, exist_ok=True)
            comic_info_saved = False
            file_counter = 1
            used_filenames = set()
            for file_path in files:
                self.log(f"  Processing: {os.path.basename(file_path)}")
                if file_path.lower().endswith('.cbz'):
                    archive = zipfile.ZipFile(file_path, 'r')
                else:
                    archive = rarfile.RarFile(file_path, 'r')
                with archive:
                    for item in archive.namelist():
                        if item.endswith('/'):
                            continue
                        if item.lower().endswith('comicinfo.xml'):
                            if not comic_info_saved:
                                archive.extract(item, temp_dir)
                                if item != 'ComicInfo.xml':
                                    os.rename(os.path.join(temp_dir, item), 
                                            os.path.join(temp_dir, 'ComicInfo.xml'))
                                comic_info_saved = True
                            continue
                        new_name = self.generate_filename(file_counter, item, preserve_filenames)
                        original_new_name = new_name
                        duplicate_counter = 1
                        while new_name in used_filenames:
                            name, ext = os.path.splitext(original_new_name)
                            new_name = f"{name}_dup{duplicate_counter}{ext}"
                            duplicate_counter += 1
                        used_filenames.add(new_name)
                        data = archive.read(item)
                        with open(os.path.join(temp_dir, new_name), 'wb') as f:
                            f.write(data)
                        file_counter += 1
            self.log(f"  Creating: {os.path.basename(output_path)}")
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for filename in sorted(os.listdir(temp_dir)):
                    file_path_temp = os.path.join(temp_dir, filename)
                    zf.write(file_path_temp, filename)
            self.log(f"  ✓ Complete: {file_counter - 1} pages")
        finally:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    # ==================== SPLIT-SPECIFIC METHODS ====================

    def auto_clear_split_if_needed(self):
        """Auto-clear the split list if previous split was successful"""
        if len(self.files_to_split) > 0:  # Removed split_completed check
            self.log("Auto-clearing previous split list...")
            self.split_listbox.delete(0, tk.END)
            self.files_to_split.clear()
            self.split_completed = False


    def on_drop_split(self, event):
        """Handle drag and drop for split tab"""
        self.auto_clear_split_if_needed()
        items = self.parse_drop_items(event.data)
        added_count = 0
        for item in items:
            if os.path.isfile(item) and item.lower().endswith(('.cbz', '.cbr')):
                if item not in self.files_to_split:
                    self.files_to_split.append(item)
                    self.split_listbox.insert(tk.END, os.path.basename(item))
                    added_count += 1
            elif os.path.isdir(item):
                self.log(f"Scanning folder: {os.path.basename(item)}")
                comic_files = self.scan_folder_for_comics(item)
                for file in comic_files:
                    if file not in self.files_to_split:
                        self.files_to_split.append(file)
                        self.split_listbox.insert(tk.END, os.path.basename(file))
                        added_count += 1
                self.log(f"  Found {len(comic_files)} comic file(s) in folder")
        if added_count > 0:
            self.log(f"Added {added_count} file(s) to split list")
            if self.split_mode_var.get() == "auto":
                self.analyze_all_split_files()

    def add_split_files(self):
        """Add files to split list"""
        self.auto_clear_split_if_needed()
        files = filedialog.askopenfilenames(
            title="Select CBZ/CBR files to split",
            filetypes=[("Comic Archives", "*.cbz *.cbr"), ("All Files", "*.*")]
        )
        for file in files:
            if file not in self.files_to_split:
                self.files_to_split.append(file)
                self.split_listbox.insert(tk.END, os.path.basename(file))
        if files:
            self.log(f"Added {len(files)} file(s) to split list")
            if self.split_mode_var.get() == "auto":
                self.analyze_all_split_files()

    def add_split_folder(self):
        """Add folder of files to split list"""
        self.auto_clear_split_if_needed()
        folder = filedialog.askdirectory(title="Select folder containing CBZ/CBR files")
        if folder:
            self.log(f"Scanning folder: {os.path.basename(folder)}")
            comic_files = self.scan_folder_for_comics(folder)
            added_count = 0
            for file in comic_files:
                if file not in self.files_to_split:
                    self.files_to_split.append(file)
                    self.split_listbox.insert(tk.END, os.path.basename(file))
                    added_count += 1
            if added_count > 0:
                self.log(f"Added {added_count} file(s) from folder")
                if self.split_mode_var.get() == "auto":
                    self.analyze_all_split_files()
            else:
                self.log("No comic files found in folder")

    def remove_split_files(self):
        """Remove selected files from split list"""
        selected = self.split_listbox.curselection()
        for index in reversed(selected):
            self.split_listbox.delete(index)
            del self.files_to_split[index]
        if selected:
            self.log(f"Removed {len(selected)} file(s) from split list")

    def clear_split_files(self):
        """Clear all files from split list"""
        self.split_listbox.delete(0, tk.END)
        self.files_to_split.clear()
        self.split_completed = False
        self.log("Cleared split list")

    def browse_split_output(self):
        """Browse for split output directory"""
        initial_dir = None
        if self.files_to_split:
            initial_dir = os.path.dirname(self.files_to_split[0])
        directory = filedialog.askdirectory(
            title="Select output directory",
            initialdir=initial_dir
        )
        if directory:
            self.split_output_var.set(directory)

    def analyze_all_split_files(self):
        """Analyze all files and detect overlapping volumes"""
        if not self.files_to_split:
            self.log("No files in split list")
            return
        self.split_preview_display.config(state=tk.NORMAL)
        self.split_preview_display.delete(1.0, tk.END)
        volume_file_map = defaultdict(list)
        files_with_volumes = 0
        files_without_volumes = 0
        self.split_preview_display.insert(tk.END, f"Analyzing {len(self.files_to_split)} file(s)...\n\n")
        for file_path in self.files_to_split:
            filename = os.path.basename(file_path)
            try:
                if file_path.lower().endswith('.cbz'):
                    with zipfile.ZipFile(file_path, 'r') as archive:
                        all_files = [f for f in archive.namelist() 
                                    if not f.endswith('/') and not f.lower().endswith('comicinfo.xml')]
                else:
                    with rarfile.RarFile(file_path, 'r') as archive:
                        all_files = [f for f in archive.namelist() 
                                    if not f.endswith('/') and not f.lower().endswith('comicinfo.xml')]
                volumes = set()
                for img_file in all_files:
                    vol_num = self.extract_volume_number(img_file)
                    if vol_num is not None:
                        volumes.add(vol_num)
                        volume_file_map[vol_num].append(filename)
                if volumes:
                    sorted_vols = sorted(volumes)
                    vol_str = ', '.join([f"v{v:02d}" for v in sorted_vols])
                    self.split_preview_display.insert(tk.END, f"✓ {filename}\n")
                    self.split_preview_display.insert(tk.END, f"  Volumes: {vol_str} ({len(volumes)} volume(s))\n\n")
                    files_with_volumes += 1
                else:
                    self.split_preview_display.insert(tk.END, f"⚠ {filename}\n")
                    self.split_preview_display.insert(tk.END, f"  No volume markers detected\n\n")
                    files_without_volumes += 1
            except Exception as e:
                self.split_preview_display.insert(tk.END, f"❌ {filename}\n")
                self.split_preview_display.insert(tk.END, f"  Error: {str(e)}\n\n")
        self.split_preview_display.insert(tk.END, "="*50 + "\n")
        overlapping_volumes = {vol: files for vol, files in volume_file_map.items() if len(files) > 1}
        if overlapping_volumes:
            self.split_preview_display.insert(tk.END, "🔄 OVERLAP DETECTED - Smart Merge will combine:\n\n")
            for vol in sorted(overlapping_volumes.keys()):
                files = overlapping_volumes[vol]
                self.split_preview_display.insert(tk.END, f"  Volume {vol:02d} found in {len(files)} files:\n")
                for f in files:
                    self.split_preview_display.insert(tk.END, f"    • {f}\n")
                self.split_preview_display.insert(tk.END, f"    → Will merge into single v{vol:02d}.cbz\n\n")
            self.split_preview_display.insert(tk.END, "="*50 + "\n")
        unique_volumes = len(volume_file_map)
        self.split_preview_display.insert(tk.END, f"Summary:\n")
        self.split_preview_display.insert(tk.END, f"  Files with volumes: {files_with_volumes}\n")
        self.split_preview_display.insert(tk.END, f"  Files without volumes: {files_without_volumes}\n")
        self.split_preview_display.insert(tk.END, f"  Unique volumes to create: {unique_volumes}\n")
        if overlapping_volumes:
            self.split_preview_display.insert(tk.END, f"  Volumes requiring merge: {len(overlapping_volumes)}\n")
        self.split_preview_display.config(state=tk.DISABLED)
        self.log(f"Analysis complete: {unique_volumes} unique volume(s) detected")
        if overlapping_volumes:
            self.log(f"⚠️ {len(overlapping_volumes)} volume(s) span multiple files - will auto-merge")

    def analyze_manual_split_file(self):
        """Analyze single file for manual split mode"""
        selected = self.split_listbox.curselection()
        if not selected:
            self.log("ERROR: No file selected")
            return
        file_path = self.files_to_split[selected[0]]
        self.manual_file_label.config(text=os.path.basename(file_path))
        try:
            if file_path.lower().endswith('.cbz'):
                with zipfile.ZipFile(file_path, 'r') as zf:
                    files = [f for f in zf.namelist() if not f.endswith('/') and 
                            not f.lower().endswith('comicinfo.xml')]
            else:
                with rarfile.RarFile(file_path, 'r') as rf:
                    files = [f for f in rf.namelist() if not f.endswith('/') and 
                            not f.lower().endswith('comicinfo.xml')]
            self.total_pages_var.set(str(len(files)))
            self.log(f"File contains {len(files)} pages")
        except Exception as e:
            self.log(f"ERROR: Failed to analyze file - {str(e)}")

    def split_files(self):
        """Main split method - handles both auto and manual modes"""
        if not self.files_to_split:
            self.log("ERROR: No files selected for splitting")
            return
        self.split_completed = False
        if self.split_mode_var.get() == "auto":
            output_dir = self.split_output_var.get().strip()
            delete_originals = self.delete_after_split_var.get()
            preserve_filenames = self.split_preserve_filenames_var.get()
            thread = threading.Thread(target=self._batch_auto_split_with_merge_thread, 
                                      args=(output_dir, delete_originals, preserve_filenames))
            thread.start()
        else:
            selected = self.split_listbox.curselection()
            if not selected:
                self.log("ERROR: No file selected for manual split")
                return
            file_path = self.files_to_split[selected[0]]
            split_points_str = self.split_points_var.get().strip()
            if not split_points_str:
                self.log("ERROR: No split points specified")
                return
            try:
                split_points = [int(x.strip()) for x in split_points_str.split(',')]
                split_points = sorted(set(split_points))
            except ValueError:
                self.log("ERROR: Invalid split points format")
                return
            output_dir = self.split_output_var.get().strip()
            if not output_dir:
                output_dir = os.path.dirname(file_path)
            preserve_filenames = self.split_preserve_filenames_var.get()
            thread = threading.Thread(target=self._manual_split_single_file_thread, 
                                      args=(file_path, split_points, output_dir, preserve_filenames))
            thread.start()

    def _batch_auto_split_with_merge_thread(self, output_dir, delete_originals, preserve_filenames):
        """Process multiple files with smart volume merging"""
        try:
            self.log(f"Starting batch auto-split with smart merge...")
            self.log(f"Processing {len(self.files_to_split)} file(s)")
            if preserve_filenames:
                self.log("📝 Preserving original filenames with sequence prefix")
            else:
                self.log("🔢 Using clean sequential numbering")
            self.log("="*60)
            self.log("\n📊 Phase 1: Scanning files and mapping volumes...")
            volume_data_map = defaultdict(list)
            base_name = None
            successful_files = []
            failed_files = []
            for idx, file_path in enumerate(self.files_to_split, 1):
                filename = os.path.basename(file_path)
                self.log(f"[{idx}/{len(self.files_to_split)}] Scanning: {filename}")
                try:
                    if file_path.lower().endswith('.cbz'):
                        archive = zipfile.ZipFile(file_path, 'r')
                    else:
                        archive = rarfile.RarFile(file_path, 'r')
                    with archive:
                        all_files = sorted([f for f in archive.namelist() 
                                           if not f.endswith('/') and not f.lower().endswith('comicinfo.xml')])
                        comic_info_data = None
                        for name in archive.namelist():
                            if name.lower().endswith('comicinfo.xml'):
                                comic_info_data = archive.read(name)
                                break
                        if base_name is None:
                            base_name = self.extract_base_name_for_volume([filename])
                        current_volume = None
                        volume_pages = []
                        for img_file in all_files:
                            vol_num = self.extract_volume_number(img_file)
                            if vol_num is not None and vol_num != current_volume:
                                if current_volume is not None and volume_pages:
                                    volume_data_map[current_volume].append({
                                        'file_path': file_path,
                                        'pages': volume_pages.copy(),
                                        'comic_info': comic_info_data
                                    })
                                    volume_pages = []
                                current_volume = vol_num
                            if current_volume is not None:
                                page_data = archive.read(img_file)
                                volume_pages.append((img_file, page_data))
                        if current_volume is not None and volume_pages:
                            volume_data_map[current_volume].append({
                                'file_path': file_path,
                                'pages': volume_pages.copy(),
                                'comic_info': comic_info_data
                            })
                        successful_files.append(file_path)
                except Exception as e:
                    self.log(f"  ❌ Error: {str(e)}")
                    failed_files.append((file_path, str(e)))
            if not volume_data_map:
                self.log("\n❌ No volumes detected in any files")
                return
            self.log(f"\n📦 Phase 2: Creating {len(volume_data_map)} merged volume(s)...")
            if not output_dir:
                output_dir = os.path.dirname(self.files_to_split[0])
                self.log(f"Using output directory: {output_dir}")
            for vol_num in sorted(volume_data_map.keys()):
                sources = volume_data_map[vol_num]
                output_filename = f"{base_name} v{vol_num:02d}.cbz"
                output_path = os.path.join(output_dir, output_filename)
                if len(sources) > 1:
                    source_files = [os.path.basename(s['file_path']) for s in sources]
                    self.log(f"\n🔄 Volume {vol_num:02d} - Merging from {len(sources)} source(s):")
                    for sf in source_files:
                        self.log(f"    • {sf}")
                else:
                    self.log(f"\n✂️ Volume {vol_num:02d} - Extracting from 1 source")
                total_pages = 0
                comic_info = None
                used_filenames = set()
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    page_counter = 1
                    for source_data in sources:
                        if comic_info is None and source_data['comic_info']:
                            comic_info = source_data['comic_info']
                        for original_name, page_data in source_data['pages']:
                            new_name = self.generate_filename(page_counter, original_name, preserve_filenames)
                            original_new_name = new_name
                            duplicate_counter = 1
                            while new_name in used_filenames:
                                name, ext = os.path.splitext(original_new_name)
                                new_name = f"{name}_dup{duplicate_counter}{ext}"
                                duplicate_counter += 1
                            used_filenames.add(new_name)
                            zf.writestr(new_name, page_data)
                            page_counter += 1
                            total_pages += 1
                    if comic_info:
                        zf.writestr('ComicInfo.xml', comic_info)
                self.log(f"  ✓ Created: {output_filename} ({total_pages} pages)")
            if delete_originals and successful_files:
                self.log(f"\n🗑️ Phase 3: Deleting original files...")
                for file_path in successful_files:
                    try:
                        os.remove(file_path)
                        self.log(f"  ✓ Deleted: {os.path.basename(file_path)}")
                    except Exception as e:
                        self.log(f"  ❌ Failed to delete {os.path.basename(file_path)}: {str(e)}")
            self.log(f"\n{'='*60}")
            self.log(f"✅ BATCH SPLIT WITH SMART MERGE COMPLETE!")
            self.log(f"  Successfully processed: {len(successful_files)}/{len(self.files_to_split)} file(s)")
            self.log(f"  Unique volumes created: {len(volume_data_map)}")
            if failed_files:
                self.log(f"  Failed: {len(failed_files)} file(s)")
            self.split_completed = True
            self.log("\nList will auto-clear when new files are added")
        except Exception as e:
            self.log(f"\n❌ ERROR: Batch split failed - {str(e)}")
            import traceback
            self.log(traceback.format_exc())
            self.split_completed = False

    def _manual_split_single_file_thread(self, file_path, split_points, output_dir, preserve_filenames):
        """Manual split of a single file"""
        try:
            self.log(f"Starting manual split: {os.path.basename(file_path)}")
            self.log(f"Split points: {split_points}")
            if preserve_filenames:
                self.log("📝 Preserving original filenames")
            else:
                self.log("🔢 Using clean sequential numbering")
            if file_path.lower().endswith('.cbz'):
                archive = zipfile.ZipFile(file_path, 'r')
            else:
                archive = rarfile.RarFile(file_path, 'r')
            with archive:
                all_files = sorted([f for f in archive.namelist() 
                                   if not f.endswith('/') and not f.lower().endswith('comicinfo.xml')])
                comic_info_data = None
                for name in archive.namelist():
                    if name.lower().endswith('comicinfo.xml'):
                        comic_info_data = archive.read(name)
                        break
                total_files = len(all_files)
                self.log(f"Total pages: {total_files}")
                ranges = []
                start = 1
                for point in split_points:
                    if point > total_files:
                        continue
                    ranges.append((start, point - 1))
                    start = point
                ranges.append((start, total_files))
                base_name = Path(file_path).stem
                for idx, (start, end) in enumerate(ranges, 1):
                    output_filename = f"{base_name}_part{idx:02d}.cbz"
                    output_path = os.path.join(output_dir, output_filename)
                    self.log(f"Creating part {idx}: pages {start}-{end}")
                    used_filenames = set()
                    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                        if comic_info_data:
                            zf.writestr('ComicInfo.xml', comic_info_data)
                        page_counter = 1
                        for file_idx in range(start - 1, end):
                            if file_idx < len(all_files):
                                original_name = all_files[file_idx]
                                new_name = self.generate_filename(page_counter, original_name, preserve_filenames)
                                original_new_name = new_name
                                duplicate_counter = 1
                                while new_name in used_filenames:
                                    name, ext = os.path.splitext(original_new_name)
                                    new_name = f"{name}_dup{duplicate_counter}{ext}"
                                    duplicate_counter += 1
                                used_filenames.add(new_name)
                                data = archive.read(original_name)
                                zf.writestr(new_name, data)
                                page_counter += 1
                    self.log(f"  ✓ Created: {output_filename}")
            self.log(f"\nSUCCESS: Split into {len(ranges)} files")
            self.split_completed = True
        except Exception as e:
            self.log(f"ERROR: Manual split failed - {str(e)}")
            import traceback
            self.log(traceback.format_exc())
            self.split_completed = False


def main():
    if HAS_DND:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()

    app = ComicArchiveTool(root)

    # Configure style
    style = ttk.Style()
    style.theme_use('clam')

    root.mainloop()

if __name__ == "__main__":
    main()
