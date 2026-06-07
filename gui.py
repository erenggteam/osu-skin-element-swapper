"""
gui.py — Modern graphical interface for the osu! skin swapper
built with CustomTkinter.
"""

import os
import tkinter.messagebox as mb
import customtkinter as ctk

from skin_swapper import restore_skin_backups, swap_skin_elements


# -------------------------------------------------------------------
# Path discovery
# -------------------------------------------------------------------

SKINS_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "osu!", "Skins"
)


# -------------------------------------------------------------------
# Application
# -------------------------------------------------------------------

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("osu! Skin Swapper Agent")
        self.geometry("500x550")
        self.resizable(False, False)

        # --- Validate skins directory ---------------------------------------
        if not os.path.isdir(SKINS_DIR):
            mb.showerror(
                "Skins directory not found",
                f"Could not locate the osu! Skins folder at:\n{SKINS_DIR}\n\n"
                "Make sure osu! is installed or adjust SKINS_DIR in gui.py.",
            )
            self.destroy()
            return

        # --- Populate skin list ---------------------------------------------
        self.skin_names = sorted([
            name
            for name in os.listdir(SKINS_DIR)
            if os.path.isdir(os.path.join(SKINS_DIR, name))
        ])

        # --- UI setup -------------------------------------------------------
        self._build_ui()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        row = 0

        # --- Source skin dropdown -------------------------------------------
        lbl_src = ctk.CTkLabel(self, text="Source Skin", anchor="w")
        lbl_src.grid(row=row, column=0, padx=20, pady=(20, 0), sticky="ew")
        row += 1

        self.src_var = ctk.StringVar(value=self.skin_names[0] if self.skin_names else "")
        self.src_dropdown = ctk.CTkOptionMenu(
            self, variable=self.src_var, values=self.skin_names
        )
        self.src_dropdown.grid(row=row, column=0, padx=20, pady=(4, 10), sticky="ew")
        row += 1

        # --- Target skin dropdown -------------------------------------------
        lbl_tgt = ctk.CTkLabel(self, text="Target Skin", anchor="w")
        lbl_tgt.grid(row=row, column=0, padx=20, pady=(0, 0), sticky="ew")
        row += 1

        self.tgt_var = ctk.StringVar(value=self.skin_names[0] if self.skin_names else "")
        self.tgt_dropdown = ctk.CTkOptionMenu(
            self, variable=self.tgt_var, values=self.skin_names
        )
        self.tgt_dropdown.grid(row=row, column=0, padx=20, pady=(4, 10), sticky="ew")
        row += 1

        # --- Element type checkboxes ----------------------------------------
        lbl_elem = ctk.CTkLabel(self, text="Elements to swap", anchor="w")
        lbl_elem.grid(row=row, column=0, padx=20, pady=(10, 4), sticky="ew")
        row += 1

        self.elem_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.elem_frame.grid(row=row, column=0, padx=20, pady=(0, 10), sticky="ew")
        self.elem_frame.grid_columnconfigure((0, 1, 2), weight=1)
        row += 1

        self.cursor_var = ctk.BooleanVar(value=True)
        self.hitcircles_var = ctk.BooleanVar()
        self.hitsounds_var = ctk.BooleanVar()
        self.interface_var = ctk.BooleanVar()
        self.ranking_var = ctk.BooleanVar()
        self.menu_var = ctk.BooleanVar()

        ctk.CTkCheckBox(
            self.elem_frame, text="Cursor", variable=self.cursor_var
        ).grid(row=0, column=0, sticky="w", pady=2)

        ctk.CTkCheckBox(
            self.elem_frame, text="Hitcircles", variable=self.hitcircles_var
        ).grid(row=0, column=1, sticky="w", pady=2)

        ctk.CTkCheckBox(
            self.elem_frame, text="Hitsounds", variable=self.hitsounds_var
        ).grid(row=0, column=2, sticky="w", pady=2)

        ctk.CTkCheckBox(
            self.elem_frame, text="Interface/Healthbar", variable=self.interface_var
        ).grid(row=1, column=0, sticky="w", pady=2)

        ctk.CTkCheckBox(
            self.elem_frame, text="Ranking Screen", variable=self.ranking_var
        ).grid(row=1, column=1, sticky="w", pady=2)

        ctk.CTkCheckBox(
            self.elem_frame, text="Menu Sounds/BG", variable=self.menu_var
        ).grid(row=1, column=2, sticky="w", pady=2)

        # --- Save-as-copy checkbox ------------------------------------------
        self.copy_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            self,
            text="Save as a new skin copy (Don't overwrite original)",
            variable=self.copy_var,
        ).grid(row=row, column=0, padx=20, pady=(10, 4), sticky="w")
        row += 1

        # --- Execute swap button --------------------------------------------
        self.swap_btn = ctk.CTkButton(
            self,
            text="Execute Swap",
            command=self._on_swap,
        )
        self.swap_btn.grid(row=row, column=0, padx=20, pady=(10, 4), sticky="ew")
        row += 1

        # --- Undo button ----------------------------------------------------
        self.undo_btn = ctk.CTkButton(
            self,
            text="Undo / Restore Backup",
            fg_color="gray30",
            hover_color="gray20",
            command=self._on_undo,
        )
        self.undo_btn.grid(row=row, column=0, padx=20, pady=(4, 10), sticky="ew")
        row += 1

        # --- Status log -----------------------------------------------------
        lbl_log = ctk.CTkLabel(self, text="Status log", anchor="w")
        lbl_log.grid(row=row, column=0, padx=20, pady=(10, 0), sticky="ew")
        row += 1

        self.log_box = ctk.CTkTextbox(self, height=140, state="disabled")
        self.log_box.grid(row=row, column=0, padx=20, pady=(4, 20), sticky="ew")
        row += 1

    # ------------------------------------------------------------------
    # Logging helper
    # ------------------------------------------------------------------

    def _log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.update_idletasks()

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------

    def _refresh_skin_lists(self):
        self.skin_names = sorted([
            name
            for name in os.listdir(SKINS_DIR)
            if os.path.isdir(os.path.join(SKINS_DIR, name))
        ])
        self.src_dropdown.configure(values=self.skin_names)
        self.tgt_dropdown.configure(values=self.skin_names)

    def _on_swap(self):
        source = self.src_var.get()
        target = self.tgt_var.get()

        if source == target:
            mb.showwarning("Same skin", "Source and target skins are identical.")
            return

        selected = []
        if self.cursor_var.get():
            selected.append("cursor")
        if self.hitcircles_var.get():
            selected.append("hitcircles")
        if self.hitsounds_var.get():
            selected.append("hitsounds")
        if self.interface_var.get():
            selected.append("interface")
        if self.ranking_var.get():
            selected.append("ranking")
        if self.menu_var.get():
            selected.append("menu")

        if not selected:
            mb.showwarning("No elements", "Select at least one element type.")
            return

        create_copy = self.copy_var.get()

        self.swap_btn.configure(state="disabled")
        self.undo_btn.configure(state="disabled")

        for elem in selected:
            try:
                actual_target = swap_skin_elements(
                    SKINS_DIR, source, target, elem, create_copy=create_copy
                )
                self._log(
                    f"Successfully copied {elem} "
                    f"from '{source}' to '{actual_target}'."
                )
            except Exception as exc:
                self._log(f"[ERROR] {elem}: {exc}")

        if create_copy:
            self._refresh_skin_lists()

        self.swap_btn.configure(state="normal")
        self.undo_btn.configure(state="normal")

    def _on_undo(self):
        target = self.tgt_var.get()

        self.undo_btn.configure(state="disabled")
        self.swap_btn.configure(state="disabled")

        try:
            restored = restore_skin_backups(SKINS_DIR, target)
            if restored:
                self._log(f"Undo complete for '{target}'.")
            else:
                self._log(f"No backups to restore for '{target}'.")
        except Exception as exc:
            self._log(f"[ERROR] Undo failed: {exc}")

        self.undo_btn.configure(state="normal")
        self.swap_btn.configure(state="normal")


# -------------------------------------------------------------------
# Entry point
# -------------------------------------------------------------------

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = App()
    app.mainloop()
