# 🎨 osu! Skin Swapper Agent

A lightweight, zero-dependency desktop application designed to effortlessly mix-and-match assets between your favorite osu! skins. No file digging, no folder hunting—just select, check, and swap.

---

## ✨ Features

* 🚀 **Zero Setup Required**: Dynamically locates your local osu! skins path automatically on startup.
* 🔄 **Smart Element Swapping**: Mix and match components with a single click:
  * **Gameplay**: Cursors, Hitcircles, Modifiers
  * **Audio**: Hitsounds, Menu SFX, Welcome/Seeya prompts
  * **Interface**: Healthbars, Section Pass/Fail icons, Ranking Screens
* ⚙️ **Automatic `skin.ini` Sync**: Reads configuration parameters (like `CursorExpand` or `HitCircleOverlayAboveNumber`) from the source skin and updates the target's ini file so gameplay mechanics don't break.
* 🛡️ **Built-in Safety Nets**:
  * **Save as Copy**: Duplicate target skins into a fresh folder (`Skin Name (Edit)`) to keep your master collection pristine.
  * **Time Machine Undo**: Restores `.bak` files seamlessly if you don't like an edit.

---

## 🛠️ How to Use

1. Head over to the [Releases](https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO_NAME/releases) tab and download the latest version of `gui.exe`.
2. Double-click the file to launch the visual interface.
3. Use the dropdown menus to select your **Source Skin** and **Target Skin**.
4. Check the boxes for the elements you want to bring over.
5. *(Optional)* Check **"Save as a new skin copy"** if you want to preserve your original target skin.
6. Click **Execute Swap**! 

> 💡 **Tip:** If you are using **osu! lazer**, simply go to your lazer options menu and click **"Import skins from stable"** after running a swap to load your fresh edits instantly.

---

## 📂 Project Architecture

For anyone wanting to inspect the core logic or run the project through Python source code:

| File | Purpose |
| :--- | :--- |
| `gui.py` | Built with `CustomTkinter` to provide a sleek, modern dark-mode interface. |
| `skin_swapper.py` | Contains the backend asset-moving logic, backup routines, and line-by-line configuration editing. |

---

## 📝 Requirements for Source Building

If you prefer running the source scripts raw or compiling them yourself:

```bash
pip install customtkinter pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --collect-all customtkinter gui.py
