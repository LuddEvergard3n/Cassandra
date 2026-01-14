# ui/styles.py

# Colors
BACKGROUND = "#1e1e1e"
PANEL = "#252526"
TEXT = "#d4d4d4"
ACCENT = "#569cd6"
SUCCESS = "#6a9955"
ERROR = "#f44747"

# Fonts
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 12, "bold")
FONT_MONO = ("Consolas", 10)

# Spacing
PADDING_SM = 6
PADDING_MD = 10
PADDING_LG = 16


def apply_root_style(root):
    root.configure(bg=BACKGROUND)
