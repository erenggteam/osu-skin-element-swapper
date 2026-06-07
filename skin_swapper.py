"""
osu! Skin Element Swapper

Provides the core file-copying logic to swap skin elements (cursors,
hitcircles, hitsounds) between osu! skin folders while safely backing up
original files.
"""

import os
import shutil


# -------------------------------------------------------------------
# Element file lists
# -------------------------------------------------------------------

_CURSOR_FILES = [
    "cursor.png",
    "cursor@2x.png",
    "cursortrail.png",
    "cursortrail@2x.png",
]

_HITCIRCLE_FILES = [
    "hitcircle.png",
    "hitcircle@2x.png",
    "hitcircleoverlay.png",
    "hitcircleoverlay@2x.png",
]

_INTERFACE_FILES = [
    "scorebar-bg.png",
    "scorebar-bg@2x.png",
    "scorebar-colour.png",
    "scorebar-colour@2x.png",
    "section-pass.png",
    "section-pass@2x.png",
    "section-fail.png",
    "section-fail@2x.png",
]

_RANKING_FILES = [
    "ranking-panel.png",
    "ranking-panel@2x.png",
    "ranking-title.png",
    "ranking-title@2x.png",
    "ranking-A.png",
    "ranking-S.png",
    "ranking-X.png",
]

_MENU_FILES = [
    "menu-background.jpg",
    "welcome.wav",
    "seeya.wav",
]

_HITSOUND_FILES = [
    "normal-hitnormal.wav",
    "normal-hitclap.wav",
    "normal-hitwhistle.wav",
    "normal-hitfinish.wav",
    "soft-hitnormal.wav",
    "soft-hitclap.wav",
    "soft-hitwhistle.wav",
    "soft-hitfinish.wav",
    "drum-hitnormal.wav",
    "drum-hitclap.wav",
    "drum-hitwhistle.wav",
    "drum-hitfinish.wav",
    # Commonly-used extra hitsounds
    "normal-slidertick.wav",
    "soft-slidertick.wav",
    "drum-slidertick.wav",
    "spinnerspin.wav",
    "spinnerbonus.wav",
]

_ELEMENT_MAP = {
    "cursor": _CURSOR_FILES,
    "hitcircles": _HITCIRCLE_FILES,
    "hitsounds": _HITSOUND_FILES,
    "interface": _INTERFACE_FILES,
    "ranking": _RANKING_FILES,
    "menu": _MENU_FILES,
}

# -------------------------------------------------------------------
# skin.ini keys to transfer per element type
# -------------------------------------------------------------------

_INI_KEY_MAP = {
    "cursor": [
        "CursorRotate",
        "CursorExpand",
        "CursorCentre",
        "CursorTrailRotate",
    ],
    "hitcircles": [
        "HitCircleOverlayAboveNumber",
        "SliderBallFlip",
        "AllowSliderBallTint",
    ],
    "hitsounds": [
        "LayeredHitSounds",
    ],
    "interface": [],
    "ranking": [],
    "menu": [],
}


# -------------------------------------------------------------------
# skin.ini config transfer
# -------------------------------------------------------------------


def _transfer_skin_ini_config(source_dir, target_dir, element_type):
    """
    Read *element_type* keys from the source ``skin.ini`` [General]
    section and apply them to the target ``skin.ini``.

    Uses line-by-line parsing so that comments and formatting in
    non-target sections are never touched.  Keys that already exist
    in the target are updated in place; missing keys are appended.
    """
    src_ini = os.path.join(source_dir, "skin.ini")
    dst_ini = os.path.join(target_dir, "skin.ini")

    # Nothing to copy from
    if not os.path.isfile(src_ini):
        return

    # Ensure target file exists
    if not os.path.isfile(dst_ini):
        open(dst_ini, "w").close()

    # --- Gather relevant key-values from source [General] -------------------
    wanted_lower = {k.lower() for k in _INI_KEY_MAP[element_type]}
    source_vals = {}  # lowercase_key -> (original_key, original_value)

    with open(src_ini, encoding="utf-8-sig") as f:
        in_general = False
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.lower().startswith("["):
                # Enter or leave [General] section
                in_general = stripped.lower() == "[general]"
            elif in_general and "=" in stripped:
                parts = stripped.split("=", 1)
                key = parts[0].strip()
                val = parts[1].strip()
                if key.lower() in wanted_lower:
                    source_vals[key.lower()] = (key, val)

    if not source_vals:
        return

    # --- Read target, update matching keys, collect missing ones ------------
    with open(dst_ini, encoding="utf-8-sig") as f:
        target_lines = f.readlines()

    in_general = False
    general_start = None  # line index of [General] header
    general_end = None    # line index where [General] ends (next section)
    updated = set()       # set of lowercase keys already written
    new_lines = []

    for i, line in enumerate(target_lines):
        stripped = line.strip()
        if stripped.lower().startswith("["):
            if in_general:
                general_end = i
            in_general = stripped.lower() == "[general]"
            if in_general:
                general_start = i
            new_lines.append(line)
        elif in_general and "=" in stripped:
            parts = stripped.split("=", 1)
            key = parts[0].strip()
            key_lower = key.lower()
            if key_lower in source_vals:
                # Preserve target's key casing, use source's value
                _, src_val = source_vals[key_lower]
                new_lines.append(f"{key}={src_val}\n")
                updated.add(key_lower)
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)

    # Mark end-of-file as the end of [General] if we never left it
    if in_general:
        general_end = len(new_lines)

    # --- Append any keys that didn't exist in target ------------------------
    missing = [k for k in source_vals if k not in updated]
    if missing:
        if general_start is None:
            # No [General] section at all — create one at end of file
            new_lines.append("[General]\n")
            for key_lower in missing:
                orig_key, orig_val = source_vals[key_lower]
                new_lines.append(f"{orig_key}={orig_val}\n")
        else:
            # Insert right before the next section header (or EOF)
            insert_at = general_end if general_end is not None else len(new_lines)
            for key_lower in missing:
                orig_key, orig_val = source_vals[key_lower]
                new_lines.insert(insert_at, f"{orig_key}={orig_val}\n")
                insert_at += 1

    # --- Write target -------------------------------------------------------
    with open(dst_ini, "w", encoding="utf-8-sig") as f:
        f.writelines(new_lines)


def swap_skin_elements(
    skins_dir, source_skin, target_skin, element_type, create_copy=False
):
    """
    Copy all files belonging to *element_type* from *source_skin* to
    *target_skin*, creating ``.bak`` backups of any files that would be
    overwritten.

    Parameters
    ----------
    skins_dir : str
        Path to the osu! ``Skins`` directory containing both skin folders.
    source_skin : str
        Name of the skin folder to copy *from*.
    target_skin : str
        Name of the skin folder to copy *into*.
    element_type : str
        One of ``'cursor'``, ``'hitcircles'``, ``'hitsounds'``,
        ``'interface'``, ``'ranking'``, or ``'menu'``.
    create_copy : bool
        If ``True``, duplicate *target_skin* into a new folder named
        ``"target_skin (Edit)"`` and apply changes there instead.

    Returns
    -------
    str or None
        The name of the skin folder that was actually modified
        (useful when *create_copy* is ``True``).

    Raises
    ------
    ValueError
        If *element_type* is not recognised.
    FileNotFoundError
        If the source or target skin folder does not exist.
    """

    # --- 1. Validate element type -------------------------------------------
    if element_type not in _ELEMENT_MAP:
        valid = ", ".join(_ELEMENT_MAP)
        raise ValueError(
            f"Unknown element_type '{element_type}'. "
            f"Valid options are: {valid}"
        )

    # --- 2. Build full paths ------------------------------------------------
    source_dir = os.path.join(skins_dir, source_skin)
    target_dir = os.path.join(skins_dir, target_skin)

    # --- 2a. Create a copy if requested -------------------------------------
    if create_copy:
        copy_name = f"{target_skin} (Edit)"
        copy_dir = os.path.join(skins_dir, copy_name)
        if os.path.isdir(copy_dir):
            raise FileExistsError(
                f"Copy folder already exists: {copy_name}"
            )
        if not os.path.isdir(target_dir):
            raise FileNotFoundError(
                f"Target skin folder does not exist: {target_dir}"
            )
        shutil.copytree(target_dir, copy_dir)
        target_dir = copy_dir
        target_skin = copy_name
    else:
        if not os.path.isdir(target_dir):
            raise FileNotFoundError(
                f"Target skin folder does not exist: {target_dir}"
            )

    if not os.path.isdir(source_dir):
        raise FileNotFoundError(
            f"Source skin folder does not exist: {source_dir}"
        )

    # --- 3. Copy each file --------------------------------------------------
    filenames = _ELEMENT_MAP[element_type]

    for filename in filenames:
        src_file = os.path.join(source_dir, filename)
        dst_file = os.path.join(target_dir, filename)

        # Skip if the source skin doesn't have this file
        if not os.path.isfile(src_file):
            continue

        # --- 3a. Backup existing target file if no backup exists ------------
        if os.path.isfile(dst_file):
            backup_file = dst_file + ".bak"
            if not os.path.isfile(backup_file):
                os.rename(dst_file, backup_file)

        # --- 3b. Copy the new file from source to target --------------------
        shutil.copy2(src_file, dst_file)

    # --- 4. Transfer relevant skin.ini [General] settings -------------------
    _transfer_skin_ini_config(source_dir, target_dir, element_type)

    return target_skin


def restore_skin_backups(skins_dir, target_skin):
    """
    Restore ``.bak`` files inside *target_skin* back to their original
    names, undoing a previous swap.

    For every file ending in ``.bak`` (e.g. ``cursor.png.bak``):
    1. Delete the current active file (if it exists).
    2. Rename the ``.bak`` file back to its original name.

    Parameters
    ----------
    skins_dir : str
        Path to the osu! ``Skins`` directory.
    target_skin : str
        Name of the skin folder to restore.

    Returns
    -------
    bool
        ``True`` if at least one file was restored, ``False`` if no
        ``.bak`` files were found.
    """
    skin_path = os.path.join(skins_dir, target_skin)

    if not os.path.isdir(skin_path):
        print(f"Skin folder not found: {skin_path}")
        return False

    backup_files = [
        f for f in os.listdir(skin_path) if f.endswith(".bak")
    ]

    if not backup_files:
        print(f"No backup files found in '{target_skin}'.")
        return False

    for backup_name in backup_files:
        original_name = backup_name[: -len(".bak")]
        backup_path = os.path.join(skin_path, backup_name)
        original_path = os.path.join(skin_path, original_name)

        # Remove the current active file if it exists
        if os.path.isfile(original_path):
            os.remove(original_path)

        # Restore the backup
        os.rename(backup_path, original_path)
        print(f"Restored: {original_name}")

    return True
