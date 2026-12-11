import os

TARGET_FILES = {"shimmer.csv"}

def delete_target_files(root_dir):
    deleted = 0

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename in TARGET_FILES:
                file_path = os.path.join(dirpath, filename)
                try:
                    os.remove(file_path)
                    print(f"Deleted: {file_path}")
                except Exception as e:
                    print(f"Failed to delete {file_path}: {e}")

    print(f"\nDone.")

if __name__ == "__main__":
    ROOT_DIR = "outputs"
    delete_target_files(os.getcwd())
