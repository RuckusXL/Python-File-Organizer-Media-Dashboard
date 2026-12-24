#This script organizes files on the desktop into folders based on their file extensions. It creates folders for Python files, text files, media files, and image files, and moves the corresponding files into these folders.
#This script is for educational purposes only and should be used as a learning tool for understanding basic file operations in Python. It is not intended for production use and may not include error handling or best practices for file management.
#This script was created with the help of ChatGPT and is a collaborative effort between the author and the AI. The author provided the initial idea and structure for the script, while ChatGPT assisted with writing the code and providing suggestions for improvements.
#Day 5 python project.
#Author: RuckusXL & ChatGPT

import argparse
import os
import shutil

#Pick a name that isn't taken yet: notes.txt, notes (1).txt, notes (2).txt ...
def unique_path(path):
    base, ext = os.path.splitext(path)
    new_path = path
    number = 1
    while os.path.exists(new_path):
        new_path = f"{base} ({number}){ext}"
        number += 1
    return new_path

#Organize files on the desktop into folders based on their file extensions
#Pass a path to organize a different folder, or dry_run=True to preview without moving anything
def isit_mom(base_path=None, dry_run=False):
    if base_path is None:
        base_path = os.path.join(os.path.expanduser("~"), "Desktop")

    folders = {
        "Python": [".py"],
        "Fake Text files": [".txt"],
        "Fake Media": [".mp4", ".mkv", ".mp3"],
        "Fake Images": [".jpg", ".png"]
    }

    # Create folders if they don’t exist
    for folder in folders:
        folder_path = os.path.join(base_path, folder)
        if not dry_run and not os.path.exists(folder_path):
            os.mkdir(folder_path)

    # Loop through files
    for file in os.listdir(base_path):
        file_path = os.path.join(base_path, file)

        # Don't move this script while it's running
        if os.path.abspath(file_path) == os.path.abspath(__file__):
            continue

        if os.path.isfile(file_path):
            for folder, extensions in folders.items():
                if file.lower().endswith(tuple(extensions)):
                    destination = unique_path(os.path.join(base_path, folder, file))
                    if dry_run:
                        print(f"Would move {file} → {folder}")
                    else:
                        shutil.move(file_path, destination)
                        print(f"Moved {file} → {folder}")
                    break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sort files into folders by file type.")
    parser.add_argument("--path", help="folder to organize (default: your Desktop)")
    parser.add_argument("--dry-run", action="store_true", help="show what would move without moving it")
    args = parser.parse_args()

    if args.path is not None and not os.path.isdir(args.path):
        parser.error(f"folder not found: {args.path}")

    isit_mom(args.path, args.dry_run)
