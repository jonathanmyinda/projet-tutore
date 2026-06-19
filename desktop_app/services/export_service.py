import csv

from config import EXPORTS_DIR
from services.report_service import ReportService


class ExportService:
    def __init__(self, db):
        self.reports = ReportService(db)
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    def csv(self, name):
        rows = self.reports.dataset(name)
        path = EXPORTS_DIR / f"rapport_{name}.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            if rows:
                writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
        return path

    def excel(self, name):
        rows = self.reports.dataset(name)
        path = EXPORTS_DIR / f"rapport_{name}.xlsx"
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = name[:31]
        if rows:
            ws.append(list(rows[0].keys()))
            for row in rows:
                ws.append(list(row.values()))
        wb.save(path)
        return path

    def pdf(self, name):
        rows = self.reports.dataset(name)
        path = EXPORTS_DIR / f"rapport_{name}.pdf"
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        c = canvas.Canvas(str(path), pagesize=A4)
        _, height = A4
        y = height - 45
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, y, f"Rapport {name}")
        y -= 28
        c.setFont("Helvetica", 8)
        for row in rows[:55]:
            c.drawString(40, y, " | ".join(str(v) for v in row.values())[:125])
            y -= 14
            if y < 40:
                c.showPage()
                y = height - 40
                c.setFont("Helvetica", 8)
        c.save()
        return path

