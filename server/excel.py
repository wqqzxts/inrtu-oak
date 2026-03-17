import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

INDICATORS = [
    "wbc","rbc","hgb","hct","mcv","mch","mchc",
    "rdw_cv","rdw_sd","plt","mpv","pdw","pct",
    "neu","leu","mon","eos","bas"
]

COLOR_ABOVE = "FFCCCC"
COLOR_BELOW = "CCE5FF"
COLOR_NORM  = "CCFFCC"
COLOR_HEADER = "2C3E50"
COLOR_TITLE = "1A252F"


def _thin_border():
    s = Side(style="thin")
    return Border(left=s, right=s, top=s, bottom=s)


def build_excel(analyses: list[dict], norms: dict) -> bytes:
    wb = Workbook()
    wb.remove(wb.active)  # remove default sheet

    for analysis in analyses:
        date_str = analysis["created_at"].strftime("%d.%m.%Y %H-%M")
        sheet_name = f"Анализ {date_str}"[:31]
        ws = wb.create_sheet(title=sheet_name)

        # Column widths
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 16
        ws.column_dimensions["C"].width = 16
        ws.column_dimensions["D"].width = 16
        ws.column_dimensions["E"].width = 14

        # Title row
        ws.merge_cells("A1:E1")
        title_cell = ws["A1"]
        title_cell.value = f"Общий анализ крови — {date_str}"
        title_cell.font = Font(name="Calibri", bold=True, size=13, color="FFFFFF")
        title_cell.fill = PatternFill("solid", fgColor=COLOR_TITLE)
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 28

        # Header row
        headers = ["Код", "Значение", "Мин. норма", "Макс. норма", "Оценка"]
        for col, h in enumerate(headers, start=1):
            cell = ws.cell(row=2, column=col, value=h)
            cell.font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill("solid", fgColor=COLOR_HEADER)
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = _thin_border()
        ws.row_dimensions[2].height = 20

        # Data rows
        data_row = 3
        for field in INDICATORS:
            value = analysis.get(field)
            if value is None:
                continue
            code = field.upper()
            norm = norms.get(code)
            if not norm:
                continue

            min_v = float(norm["min_value"])
            max_v = float(norm["max_value"])

            if value < min_v:
                status_label = "Ниже нормы"
                fill_color = COLOR_BELOW
            elif value > max_v:
                status_label = "Выше нормы"
                fill_color = COLOR_ABOVE
            else:
                status_label = "Норма"
                fill_color = COLOR_NORM

            row_data = [code, value, min_v, max_v, status_label]
            for col, val in enumerate(row_data, start=1):
                cell = ws.cell(row=data_row, column=col, value=val)
                cell.fill = PatternFill("solid", fgColor=fill_color)
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = _thin_border()
                cell.font = Font(name="Calibri", size=10)
            data_row += 1

        # Conclusion rows
        conclusion_row = data_row + 1
        ws.merge_cells(f"A{conclusion_row}:E{conclusion_row}")
        label = ws[f"A{conclusion_row}"]
        label.value = "Заключение:"
        label.font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
        label.fill = PatternFill("solid", fgColor=COLOR_HEADER)
        label.alignment = Alignment(horizontal="left", vertical="center")
        label.border = _thin_border()
        ws.row_dimensions[conclusion_row].height = 20

        text_row = conclusion_row + 1
        conclusion_text = analysis.get("conclusion", "")
        num_lines = max(1, len(conclusion_text) // 80 + conclusion_text.count("\n") + 1)
        ws.merge_cells(f"A{text_row}:E{text_row + num_lines}")
        text_cell = ws[f"A{text_row}"]
        text_cell.value = conclusion_text
        text_cell.font = Font(name="Calibri", size=10)
        text_cell.alignment = Alignment(wrap_text=True, vertical="top")
        text_cell.border = _thin_border()
        ws.row_dimensions[text_row].height = 15 * num_lines

    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()
