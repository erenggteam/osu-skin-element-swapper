"""
main.py — Interactive terminal loop that connects the LLM parser
to the skin-swapper logic.
"""

import difflib
import os

from llm_parser import parse_user_request
from skin_swapper import restore_skin_backups, swap_skin_elements


# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------

SKINS_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "osu!", "Skins"
)


# -------------------------------------------------------------------
# Fuzzy folder matching helper
# -------------------------------------------------------------------

def find_closest_skin_folder(input_name, skins_dir):
    """
    Return the closest matching folder name inside *skins_dir* to the
    user-provided *input_name*, or ``None`` if no match is found.

    Uses ``difflib.get_close_matches`` with a low cutoff (0.1) because
    osu! folder names often have heavy symbols and wrappers
    (e.g., ``'- # SkinName # -'``).

    Falls back to a case-insensitive substring search if the fuzzy
    matcher returns nothing, so a shorthand like ``"rafis"`` can still
    match a folder named ``"- Rafis HDDT -"``.
    """
    if not os.path.isdir(skins_dir):
        return None

    folder_names = [
        name
        for name in os.listdir(skins_dir)
        if os.path.isdir(os.path.join(skins_dir, name))
    ]

    matches = difflib.get_close_matches(
        input_name, folder_names, n=1, cutoff=0.1
    )

    if matches:
        return matches[0]

    # Fallback: case-insensitive substring search
    input_lower = input_name.lower()
    for name in folder_names:
        if input_lower in name.lower():
            return name

    return None


# -------------------------------------------------------------------
# Main loop
# -------------------------------------------------------------------

def main():
    print("osu! Skin Swapper Agent running. Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("osu! Agent > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            break

        # --- Undo / revert (no LLM needed) ----------------------------------
        if user_input.lower() in ("undo", "revert"):
            restore_skin = input("Which skin do you want to restore? > ").strip()
            if not restore_skin:
                print()
                continue
            corrected = find_closest_skin_folder(restore_skin, SKINS_DIR)
            if corrected is None:
                corrected = restore_skin
            restored = restore_skin_backups(SKINS_DIR, corrected)
            if restored:
                print(f"Undo complete for '{corrected}'.\n")
            else:
                print(f"Nothing to restore for '{corrected}'.\n")
            continue

        # --- Parse with LLM ------------------------------------------------
        try:
            parsed = parse_user_request(user_input)
        except Exception as exc:
            print(f"[ERROR] LLM parse failed: {exc}\n")
            continue

        source_raw = parsed["source_skin"]
        target_raw = parsed["target_skin"]
        element_type = parsed["element_type"]

        # --- Fuzzy-match source folder --------------------------------------
        source_corrected = find_closest_skin_folder(source_raw, SKINS_DIR)
        if source_corrected is None:
            source_corrected = source_raw
        elif source_corrected != source_raw:
            print(
                f"Matching '{source_raw}' "
                f"to folder '{source_corrected}'"
            )

        # --- Resolve target folder ------------------------------------------
        target_corrected = find_closest_skin_folder(target_raw, SKINS_DIR)
        if target_corrected is None:
            print(
                f"Target '{target_raw}' not found — "
                f"creating new folder."
            )
            os.makedirs(
                os.path.join(SKINS_DIR, target_raw), exist_ok=True
            )
            target_corrected = target_raw
        elif target_corrected != target_raw:
            print(
                f"Matching '{target_raw}' "
                f"to folder '{target_corrected}'"
            )

        # --- Confirmation prompt ---------------------------------------------
        print(
            f"\nReady to execute swap:\n"
            f"  Source Asset: {element_type} from \"{source_corrected}\"\n"
            f"  Target Destination: \"{target_corrected}\"\n"
        )
        confirm = input("Proceed? (y/n): ").strip().lower()
        if confirm not in ("y", "yes"):
            print("Operation cancelled safely.\n")
            continue

        # --- Execute the swap -----------------------------------------------
        try:
            swap_skin_elements(
                SKINS_DIR,
                source_corrected,
                target_corrected,
                element_type,
            )
            print(
                f"Done — copied {element_type} "
                f"from '{source_corrected}' "
                f"to '{target_corrected}'.\n"
            )
        except Exception as exc:
            print(f"[ERROR] Swap failed: {exc}\n")


if __name__ == "__main__":
    main()
