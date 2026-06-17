#load images frm crystal_dataset folder and narrow to the top N classes

import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
DATASET_DIR = os.path.join(PROJECT_ROOT, "crystal_dataset")

def list_class_counts(dataset_dir):
    counts = {}
    for name in os.listdir(dataset_dir):
        if name.startswith("_"): #skipping _mixed and _unmatched
            continue
        folder = os.path.join(dataset_dir, name)
        if not os.path.isdir(folder):
            continue
        n = sum(
            1 for f in os.listdir(folder)
            if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS
        )
        if n > 0:
            counts[name] = n
            print(f"{name}: {n} images")
    return counts

def select_top_classes(counts, n=10):
    return [name for name, _ in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:n]]


def parse_group(filename):
    parts = filename.split("__")
    if len(parts) >= 3:
        return "__".join(parts[:3])
    return filename

#imaes from same source listing share backgrounds and lighting
#group aware cv checks if the score is inflated by leakage
def load_dataset(dataset_dir, classes):
    paths, labels, groups = [], [], []
    for class_name in classes:
        folder = os.path.join(dataset_dir, class_name)
        for fname in os.listdir(folder):
            ext = os.path.splitext(fname)[1].lower()
            if ext not in IMAGE_EXTENSIONS:
                continue
            paths.append(os.path.join(folder, fname))
            labels.append(class_name)
            groups.append(parse_group(fname))
    return paths, labels, groups

if __name__ == "__main__":
    counts = list_class_counts(DATASET_DIR)
    print(f"\nTotal classes: {len(counts)}")