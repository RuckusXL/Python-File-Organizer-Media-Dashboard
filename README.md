# Desktop-File-Organizer

A Python-based automation tool designed for bulk organize jobs based on file extension.

This project was built to practice real-world IT scripting concepts including file system operations, automation, and command-line interaction.

## Usage

Requires Python 3. There is nothing else to install.

```
python fileOrganizer.py --dry-run             # preview, moves nothing
python fileOrganizer.py                       # organize your Desktop
python fileOrganizer.py --path "C:\path\to\folder"  # organize another folder
python fileOrganizer.py --undo                # put the last run's files back
```

| Folder | File types |
| --- | --- |
| Python | .py |
| Text files | .txt, .pdf |
| Documents | .doc, .docx, .xls, .xlsx, .csv, .ppt, .pptx |
| Media | .mp4, .mkv, .mov, .mp3, .wav |
| Images | .jpg, .jpeg, .png, .gif, .webp |
| Archives | .zip, .7z, .rar |

Other file types are left where they are. If a file with the same name already exists in the folder, the new one is saved as `name (1).ext`, so nothing is overwritten.

Each run that moves files saves a list of them to `organizer_log.json` in the organized folder. `--undo` reads that file, so it only reverses the most recent run. If you used `--path`, use the same path when you undo. Add `--dry-run` to preview an undo.

## Tests

```
python -m unittest
```
