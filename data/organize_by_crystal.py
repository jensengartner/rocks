#!/usr/bin/env python3
"""Organize crystal images into class-per-folder dataset for vision model training."""

import argparse
import os
import re
import shutil
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

SOURCE_FOLDERS = ["crystal_collection", "crystals"]
OUTPUT_FOLDER = "crystal_dataset"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

CRYSTAL_KEYWORDS = {
    "rose_quartz": ["rose quartz", "rosequartz"],
    "smoky_quartz": ["smoky quartz", "smokyquartz"],
    "rutilated_quartz": ["rutilated quartz", "rutilatedquartz"],
    "tourmalinated_quartz": [
        "tourmalinated quartz",
        "tourmaline quartz",
        "tourmaline-quartz",
    ],
    "clear_quartz": ["clear quartz", "clearquartz"],
    "crackle_quartz": ["crackle quartz"],
    "blue_quartz": ["blue quartz"],
    "quartz": ["quartz"],
    "black_tourmaline": ["black tourmaline"],
    "pink_tourmaline": ["pink tourmaline"],
    "tourmaline": ["tourmaline"],
    "tiger_eye": ["tiger eye", "tigers eye", "tiger's eye", "tigereye"],
    "red_tiger_eye": ["red tiger eye", "red tiger's eye"],
    "blue_tiger_eye": ["blue tiger eye", "blue tigereye", "tigereye blue"],
    "yellow_tiger_eye": ["yellow tiger eye"],
    "green_aventurine": ["green aventurine"],
    "blue_aventurine": ["blue aventurine"],
    "red_aventurine": ["red aventurine"],
    "aventurine": ["aventurine", "aventuring"],
    "black_obsidian": [
        "black obsidian",
        "snowflake obsidian",
        "sheen obsidian",
        "apache tears",
    ],
    "obsidian": ["obsidian"],
    "rainbow_moonstone": ["rainbow moon", "rainbow moonstone"],
    "peach_moonstone": ["peach moon", "peach moonstone"],
    "moonstone": ["moonstone", "cream moon"],
    "angel_aura_amethyst": ["angel aura amethyst", "brandberg amethyst"],
    "amethyst": ["amethyst", "amythyst"],
    "blue_lace_agate": ["blue lace agate"],
    "moss_agate": ["moss agate", "montana moss agate"],
    "banded_agate": ["banded agate"],
    "botswana_agate": ["botswana agate"],
    "tree_agate": ["tree agate"],
    "apricot_agate": ["apricot agate"],
    "agate": ["agate"],
    "dalmatian_jasper": ["dalmatian jasper", "dalmatian"],
    "leopardskin_jasper": ["leopardskin jasper", "leopard skin"],
    "picasso_jasper": ["picasso jasper"],
    "red_jasper": ["red jasper"],
    "ocean_jasper": ["ocean jasper"],
    "jasper": ["jasper"],
    "black_onyx": ["black onyx"],
    "green_onyx": ["green onyx"],
    "onyx": ["onyx"],
    "labradorite": ["labradorite"],
    "selenite": ["selenite"],
    "citrine": ["citrine"],
    "ametrine": ["ametrine"],
    "amazonite": ["amazonite"],
    "aquamarine": ["aquamarine"],
    "fluorite": ["fluorite"],
    "hematite": ["hematite"],
    "malachite": ["malachite"],
    "pyrite": ["pyrite"],
    "sodalite": ["sodalite"],
    "lapis_lazuli": ["lapis lazuli", "lapis"],
    "rhodonite": ["rhodonite"],
    "rhodochrosite": ["rhodochrosite"],
    "carnelian": ["carnelian"],
    "sunstone": ["sunstone"],
    "howlite": ["howlite"],
    "magnesite": ["magnesite"],
    "serpentine": ["serpentine"],
    "unakite": ["unakite"],
    "shungite": ["shungite"],
    "kyanite": ["kyanite"],
    "calcite": ["calcite"],
    "angelite": ["angelite"],
    "azurite": ["azurite"],
    "charoite": ["charoite"],
    "chrysocolla": ["chrysocolla"],
    "morganite": ["morganite"],
    "peridot": ["peridot"],
    "topaz": ["topaz"],
    "garnet": ["garnet"],
    "bloodstone": ["bloodstone", "blood stone"],
    "aragonite": ["aragonite"],
    "celestite": ["celestite"],
    "mookaite": ["mookaite"],
    "prehnite": ["prehnite"],
    "tanzanite": ["tanzanite"],
    "zircon": ["zircon"],
    "amber": ["amber"],
    "abalone": ["abalone"],
    "bismuth": ["bismuth"],
    "auralite": ["auralite"],
    "atlantisite": ["atlantisite"],
    "astrophyllite": ["astrophyllite"],
    "apophyllite": ["apophyllite"],
    "arfvedsonite": ["arfvedsonite"],
    "ancestralite": ["ancestralite"],
    "agatized_coral": ["agatized coral"],
    "blue_apatite": ["blue apatite", "apatite"],
    "lepidolite": ["lepidolite"],
    "moldavite": ["moldavite"],
    "nuummite": ["nuummite"],
    "scolecite": ["scolecite"],
    "stichtite": ["stichtite"],
    "super_seven": ["super seven", "super7"],
    "tektite": ["tektite"],
    "variscite": ["variscite"],
    "zoisite": ["zoisite"],
    "bronzeite": ["bronzeite", "bronzite"],
    "iolite": ["iolite"],
    "ruby_fuchsite": ["ruby in fuchsite", "ruby fuchsite"],
    "fuchsite": ["fuchsite"],
    "bytownite": ["bytownite"],
    "bustamite": ["bustamite"],
    "dumortierite": ["dumortierite"],
    "petrified_wood": ["petrified wood"],
    "opalite": ["opalite"],
}

PATTERNS = sorted(
    (
        (term, canonical)
        for canonical, terms in CRYSTAL_KEYWORDS.items()
        for term in terms
    ),
    key=lambda item: len(item[0]),
    reverse=True,
)


def normalize(text):
    text = text.lower()
    text = text.replace("_", " ").replace("-", " ").replace("•", " ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def classify(text):
    """Return crystal name, '_mixed', or '_unmatched'."""
    normalized = normalize(text)
    matched_terms = []

    for term, canonical in PATTERNS:
        if term in normalized:
            matched_terms.append((term, canonical))

    if not matched_terms:
        return "_unmatched"

    best_len = max(len(term) for term, _ in matched_terms)
    best = [(term, canonical) for term, canonical in matched_terms if len(term) == best_len]
    crystals = {canonical for _, canonical in best}

    if len(crystals) == 1:
        return next(iter(crystals))
    return "_mixed"


def sanitize_path_component(name):
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_") or "unknown"


def unique_dest_path(dest_dir, source_tag, folder_name, original_name):
    base_name = (
        f"{sanitize_path_component(source_tag)}__"
        f"{sanitize_path_component(folder_name)}__"
        f"{original_name}"
    )
    dest_path = os.path.join(dest_dir, base_name)

    if not os.path.exists(dest_path):
        return dest_path

    stem, ext = os.path.splitext(base_name)
    counter = 1
    while os.path.exists(os.path.join(dest_dir, f"{stem}_{counter}{ext}")):
        counter += 1
    return os.path.join(dest_dir, f"{stem}_{counter}{ext}")


def iter_images(source_root):
    for dirpath, _, filenames in os.walk(source_root):
        rel_dir = os.path.relpath(dirpath, source_root)
        folder_name = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")

        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in IMAGE_EXTENSIONS:
                continue
            yield folder_name, filename, os.path.join(dirpath, filename)


def organize(output_folder, dry_run=False):
    stats = Counter()
    unmatched_examples = []
    mixed_examples = []

    for source_name in SOURCE_FOLDERS:
        source_root = os.path.join(PROJECT_ROOT, source_name)
        if not os.path.isdir(source_root):
            print(f"Skipping missing source directory: {source_root}")
            continue

        print(f"Scanning {source_name}...")
        for folder_name, filename, file_path in iter_images(source_root):
            search_text = f"{folder_name} {filename}"
            label = classify(search_text)
            stats[label] += 1

            if label == "_unmatched" and len(unmatched_examples) < 20:
                unmatched_examples.append(f"{source_name}/{folder_name}/{filename}")
            elif label == "_mixed" and len(mixed_examples) < 20:
                mixed_examples.append(f"{source_name}/{folder_name}/{filename}")

            if dry_run:
                continue

            dest_dir = os.path.join(output_folder, label)
            os.makedirs(dest_dir, exist_ok=True)
            dest_path = unique_dest_path(dest_dir, source_name, folder_name, filename)
            shutil.copy2(file_path, dest_path)

    total = sum(stats.values())
    assigned = sum(count for label, count in stats.items() if not label.startswith("_"))

    print("\n--- Summary ---")
    print(f"Total images: {total}")
    print(f"Assigned to crystal classes: {assigned}")
    print(f"Mixed (skipped bundles): {stats['_mixed']}")
    print(f"Unmatched: {stats['_unmatched']}")
    print(f"Crystal classes used: {sum(1 for label in stats if not label.startswith('_'))}")

    print("\nTop classes:")
    for label, count in stats.most_common(15):
        if label.startswith("_"):
            continue
        print(f"  {label}: {count}")

    if mixed_examples:
        print("\nMixed examples:")
        for example in mixed_examples:
            print(f"  {example}")

    if unmatched_examples:
        print("\nUnmatched examples:")
        for example in unmatched_examples:
            print(f"  {example}")

    if dry_run:
        print("\nDry run complete. No files copied.")
    else:
        print(f"\nDataset written to: {output_folder}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Organize crystal images into class-per-folder dataset."
    )
    parser.add_argument(
        "--output",
        default=os.path.join(PROJECT_ROOT, OUTPUT_FOLDER),
        help=f"Output directory (default: {OUTPUT_FOLDER}/)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print classification summary without copying files",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    organize(args.output, dry_run=args.dry_run)
