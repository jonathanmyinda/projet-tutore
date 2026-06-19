import customtkinter as ctk


def clear(frame):
    for child in frame.winfo_children():
        child.destroy()


class DataTable(ctk.CTkScrollableFrame):
    def __init__(self, parent, rows, max_cols=8):
        super().__init__(parent, corner_radius=14)
        self.pack(fill="both", expand=True, padx=20, pady=12)
        if not rows:
            ctk.CTkLabel(self, text="Aucune donnee").pack(pady=24)
            return
        cols = list(rows[0].keys())[:max_cols]
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 5))
        for col in cols:
            ctk.CTkLabel(header, text=col, width=135, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=3)
        for row in rows:
            line = ctk.CTkFrame(self)
            line.pack(fill="x", pady=3)
            for col in cols:
                ctk.CTkLabel(line, text=str(row.get(col, ""))[:24], width=135, anchor="w").pack(side="left", padx=3)

