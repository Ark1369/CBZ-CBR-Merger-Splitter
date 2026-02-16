# CBZ CBR Merger/Splitter
A Desktop GUI Application for Merging/Splitting Manga/Comic Book Archives (CBZ/CBR files) with automatic Volume detection.

![Version](https://img.shields.io/badge/version-1-blue)
![Python](https://img.shields.io/badge/python-3.6+-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

## 🌟 Features

### Merge Operations
- **Single File Merge**: Combine multiple comic archives into one
- **Auto-Volume Grouping**: Automatically detect and group by volume numbers
- **Smart File Ordering**: Reorder files with drag-and-drop or arrow buttons
- **Batch Processing**: Process multiple files simultaneously

### Split Operations
- **Auto-Split with Smart Merge**: Detect volumes and intelligently merge pages from multiple files
- **Manual Split**: Split files at specific page numbers
- **Overlap Detection**: Identifies and handles volumes spanning multiple files
- **Volume Analysis**: Preview detection before processing

### General Features
- 🎯 Intuitive tabbed GUI interface
- 🖱️ Drag-and-drop support (with tkinterdnd2)
- 📁 Recursive folder scanning
- 📋 Real-time operation logging
- 🎨 Clean, modern UI with emoji icons
- ⌨️ Keyboard shortcuts for quick navigation
- 📖 ComicInfo.xml metadata preservation

## 📋 Requirements

- **Python**: 3.6 or higher
- **Dependencies**:
  - `rarfile` (required)
  - `tkinterdnd2` (optional, for drag-and-drop)
- **External Tools**:
  - `unrar` or WinRAR (for CBR support)

## 🚀 Installation

### 1. Install Python
Download from [python.org](https://www.python.org/downloads/)

### 2. Install Dependencies
```bash
pip install rarfile
pip install tkinterdnd2  # Optional
```

### 3. Install RAR Support
**macOS:**
```bash
brew install unrar
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install unrar
```

**Windows:**
Download and install WinRAR from [rarlab.com](https://www.rarlab.com/)

### 4. Run the Application
```bash
python cbz_merge_split.py
```

## 📖 Usage

### Quick Start: Merge Comics
1. Launch the application
2. Go to the **📚 Merge CBZ/CBR** tab
3. Add files (drag-drop or use buttons)
4. Choose merge mode:
   - **Single file**: Merge all into one CBZ
   - **Auto-volume**: Create separate CBZ per volume
5. Set output location
6. Click **🚀 Merge Files**

### Quick Start: Split Comics
1. Go to the **✂️ Split CBZ/CBR** tab
2. Add files to split
3. Choose split mode:
   - **Auto-detect**: Split by volume markers
   - **Manual**: Split at specific page numbers
4. Click **🚀 Split Files**

## 🎯 Use Cases

### Merge Chapters into Volumes
```
Input:  chapter_01.cbz, chapter_02.cbz, chapter_03.cbz
Output: complete_volume.cbz
```

### Auto-Group by Volume
```
Input:  manga_v01_ch01.cbz, manga_v01_ch02.cbz, manga_v02_ch01.cbz
Output: manga v01.cbz, manga v02.cbz
```

### Split Multi-Volume Archives
```
Input:  collection.cbz (contains v01, v02, v03 pages)
Output: collection v01.cbz, collection v02.cbz, collection v03.cbz
```

### Smart Merge Overlapping Volumes
```
Input:  file1.cbz (has v01, v02), file2.cbz (has v02, v03)
Output: series v01.cbz, series v02.cbz (merged), series v03.cbz
```

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+M` | Switch to Merge tab |
| `Ctrl+S` | Switch to Split tab |
| `Ctrl+L` | Clear log |

## 🔍 Volume Detection

The tool automatically detects volume numbers from filenames using these patterns:

- `v01`, `v1`, `v.1`
- `vol01`, `vol 1`, `vol.1`
- `volume 01`, `volume.1`

**Examples:**
- ✅ `One_Piece_v01.cbz` → Volume 1
- ✅ `Naruto vol.5.cbz` → Volume 5
- ✅ `Bleach Volume 10.cbz` → Volume 10
- ❌ `Series_1.cbz` → Not detected (missing 'v' marker)

## 📁 File Formats

| Format | Extension | Read | Write |
|--------|-----------|------|-------|
| Comic Book ZIP | `.cbz` | ✅ | ✅ |
| Comic Book RAR | `.cbr` | ✅ | ❌ |

*Note: All output files are in CBZ format*

## 🛠️ Advanced Options

### Preserve Original Filenames
- **OFF**: Files numbered as `0001.jpg`, `0002.jpg`
- **ON**: Files numbered as `0001_original_name.jpg`

### Delete Originals After Split
- Automatically removes source files after successful split
- ⚠️ Use with caution - creates backups first!

## 🐛 Troubleshooting

### Can't Open CBR Files
**Solution:** Install unrar
```bash
# macOS
brew install unrar

# Linux
sudo apt-get install unrar
```

### No Drag-and-Drop
**Solution:** Install tkinterdnd2
```bash
pip install tkinterdnd2
```

### Volume Not Detected
**Solution:** Rename files to include volume markers (`v01`, `vol01`, `volume 01`)

### App Freezes During Operation
**Solution:** This is normal for large files - check log panel for progress

## 🏗️ Architecture

```
ComicArchiveTool
├── GUI Layer (tkinter)
│   ├── Merge Tab
│   ├── Split Tab
│   └── Log Panel
├── Business Logic
│   ├── Volume Detection
│   ├── File Processing
│   └── Archive Handling
└── Utilities
    ├── Filename Sanitization
    ├── Pattern Matching
    └── Temporary File Management
```

## 📊 Performance

| File Count | Typical Time | Recommendation |
|------------|--------------|----------------|
| 1-10 files | < 1 minute | Process normally |
| 10-50 files | 1-5 minutes | Monitor log |
| 50-100 files | 5-15 minutes | Be patient |
| 100+ files | 15+ minutes | Consider batching |


## ⚠️ Disclaimer

This script was created with the help of AI.

## 💡 Tips

1. **Organize Before Processing**: Name files consistently with volume markers
2. **Backup First**: Keep original files until you verify the output
3. **Use Auto-Detect**: The smart merge feature handles complex scenarios
4. **Monitor the Log**: Real-time feedback on all operations
5. **Test Small First**: Try with a few files before batch processing

