#This script organizes files on the desktop into folders based on their file extensions. It creates folders for Python files, text files, media files, and image files, and moves the corresponding files into these folders.
#This script is for educational purposes only and should be used as a learning tool for understanding basic file operations in Python. It is not intended for production use and may not include error handling or best practices for file management.
#This script was created with the help of ChatGPT and is a collaborative effort between the author and the AI. The author provided the initial idea and structure for the script, while ChatGPT assisted with writing the code and providing suggestions for improvements.
#Day 5 python project.
#Author: RuckusXL & ChatGPT

import argparse
import errno
import json
import os
import shutil

#File that remembers what the last run moved
LOG_NAME = "organizer_log.json"

#Pick a name that isn't taken yet: notes.txt, notes (1).txt, notes (2).txt ...
def unique_path(path):
    base, ext = os.path.splitext(path)
    new_path = path
    number = 1
    while os.path.exists(new_path):
        new_path = f"{base} ({number}){ext}"
        number += 1
    return new_path

#Move one file. Returns False if it can't be moved, for example because another program has it open
def move_file(source, destination):
    try:
        # A rename either works completely or not at all, so a locked file can't end up copied twice
        try:
            os.rename(source, destination)
        except OSError as error:
            if error.errno != errno.EXDEV:
                raise
            shutil.move(source, destination)  # The destination is on a different drive
    except OSError as error:
        print(f"Skipped {os.path.basename(source)} ({error.strerror}). Close it if it's open, then try again")
        return False
    return True

#Write the list of moves to the log file
def save_log(base_path, moves):
    with open(os.path.join(base_path, LOG_NAME), "w", encoding="utf-8") as f:
        json.dump(moves, f, indent=4)

#Organize files on the desktop into folders based on their file extensions
#Pass a path to organize a different folder, or dry_run=True to preview without moving anything
def isit_mom(base_path=None, dry_run=False):
    if base_path is None:
        base_path = os.path.join(os.path.expanduser("~"), "Desktop")

    folders = {
        "Python": [".py"],
        "Text files": [".txt", ".pdf"],
        "Documents": [".doc", ".docx", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"],
        "Media": [".mp4", ".mkv", ".mov", ".mp3", ".wav"],
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
        "Archives": [".zip", ".7z", ".rar"]
    }

    # Create folders if they don’t exist
    for folder in folders:
        folder_path = os.path.join(base_path, folder)
        if not dry_run and not os.path.exists(folder_path):
            os.mkdir(folder_path)

    # Loop through files
    moves = []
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
                        print(f"Would move {file} -> {folder}")
                    elif move_file(file_path, destination):
                        # Save after every move, so the log is right even if a later move fails
                        moves.append({"from": os.path.abspath(file_path), "to": os.path.abspath(destination)})
                        save_log(base_path, moves)
                        print(f"Moved {file} -> {folder}")
                    break

#Put the files from the last run back where they came from
def undo(base_path=None, dry_run=False):
    if base_path is None:
        base_path = os.path.join(os.path.expanduser("~"), "Desktop")

    log_path = os.path.join(base_path, LOG_NAME)
    if not os.path.exists(log_path):
        print("Nothing to undo")
        return

    with open(log_path, encoding="utf-8") as f:
        moves = json.load(f)

    # Go backwards, removing each move from the log once it's undone
    for move in reversed(moves.copy()):
        name = os.path.basename(move["to"])
        if not os.path.exists(move["to"]):
            print(f"Skipped {name} (it was moved, renamed or deleted)")
        elif dry_run:
            print(f"Would move {name} back")
        elif move_file(move["to"], unique_path(move["from"])):
            print(f"Moved {name} back")
        else:
            continue  # Keep it in the log so --undo can try again

        if not dry_run:
            moves.remove(move)
            save_log(base_path, moves)

    if not dry_run and not moves:
        os.remove(log_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sort files into folders by file type.")
    parser.add_argument("--path", help="folder to organize (default: your Desktop)")
    parser.add_argument("--dry-run", action="store_true", help="show what would move without moving it")
    parser.add_argument("--undo", action="store_true", help="put the files from the last run back")
    args = parser.parse_args()

    if args.path is not None and not os.path.isdir(args.path):
        parser.error(f"folder not found: {args.path}")

    if args.undo:
        undo(args.path, args.dry_run)
    else:
        isit_mom(args.path, args.dry_run)
