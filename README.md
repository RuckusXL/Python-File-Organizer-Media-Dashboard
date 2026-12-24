# Desktop-File-Organizer

A Python-based automation tool designed for bulk organize jobs based on file extension.

This project was built to practice real-world IT scripting concepts including file system operations, automation, and command-line interaction.

## Usage

Requires Python 3. There is nothing else to install.

```
python fileOrganizer.py --dry-run             # preview, moves nothing
python fileOrganizer.py                       # organize your Desktop
python fileOrganizer.py --path "C:\path\to\folder"  # organize another folder
```

| Folder | File types |
| --- | --- |
| Python | .py |
| Fake Text files | .txt |
| Fake Media | .mp4, .mkv, .mp3 |
| Fake Images | .jpg, .png |

Other file types are left where they are. If a file with the same name already exists in the folder, the new one is saved as `name (1).ext`, so nothing is overwritten.

## Tests

```
python -m unittest
```
