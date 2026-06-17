import pandas as pd
import openpyxl
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter
from datetime import date
import os

REPORTS_DIR = "reports"

# colors
HEADER_BG   = "1F3864"   # dark navy
HEADER_FG   = "FFFFFF"
ANOMALY_BG  = "FF4C4C"   # red highlight for flagged trades
ANOMALY_FG  = "FFFFFF"
ALT_ROW_BG  = "EBF0FA"   # light blue alternating rows
BORDER_COLOR = "B8C4D4"


def _thin_border():
    side = Side(style="thin", color=BORDER_COLOR)
    return Border(left=side, right=side, top=side, bottom=side)


def _style_header_row(ws, row_num: int, num_cols: int) -> None:
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.font = Font(bold=True, color=HEADER_FG, size=10)
        cell.fill = PatternFill("solid", fgColor=HEADER_BG)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = _thin_border()


def _write_df_to_sheet(ws, df: pd.DataFrame, start_row: int = 1,
                       highlight_anomalies: bool = False) -> None:
    """Write a DataFrame into a worksheet with basic formatting."""
    rows = list(dataframe_to_rows(df, index=False, header=True))

    for r_idx, row in enumerate(rows, start=start_row):
        is_header = r_idx == start_row
        is_anomaly_row = False

        if not is_header and highlight_anomalies and "is_anomaly" in df.columns:
            data_row_idx = r_idx - start_row - 1
            if data_row_idx >= 0 and data_row_idx < len(df):
                is_anomaly_row = bool(df.iloc[data_row_idx]["is_anomaly"])

        for c_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.border = _thin_border()
            cell.alignment = Alignment(vertical="center")

            if is_header:
                cell.font = Font(bold=True, color=HEADER_FG, size=10)
                cell.fill = PatternFill("solid", fgColor=HEADER_BG)
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif is_anomaly_row:
                cell.fill = PatternFill("solid", fgColor=ANOMALY_BG)
                cell.font = Font(color=ANOMALY_FG, size=9)
            elif r_idx % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=ALT_ROW_BG)
                cell.font = Font(size=9)
            else:
                cell.font = Font(size=9)


def _autofit_columns(ws) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                max_len = max(max_len, len(str(cell.value or "")))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max_len + 4, 40)


def build_report(
    tca_summary_df: pd.DataFrame,
    slippage_df: pd.DataFrame,
    volume_df: pd.DataFrame,
    anomalies_df: pd.DataFrame,
    report_date: str,
) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    output_path = os.path.join(REPORTS_DIR, f"tca_report_{report_date}.xlsx")

    wb = openpyxl.Workbook()

    # --- Sheet 1: TCA Summary ---
    ws1 = wb.active
    ws1.title = "TCA Summary"
    ws1["A1"] = f"TCA Summary — {report_date}"
    ws1["A1"].font = Font(bold=True, size=14, color=HEADER_BG)
    ws1.row_dimensions[1].height = 24
    _write_df_to_sheet(ws1, tca_summary_df, start_row=3)
    _autofit_columns(ws1)

    # --- Sheet 2: Slippage by Asset ---
    ws2 = wb.create_sheet("Slippage by Asset")
    ws2["A1"] = f"Slippage Analysis — {report_date}"
    ws2["A1"].font = Font(bold=True, size=14, color=HEADER_BG)
    ws2.row_dimensions[1].height = 24
    _write_df_to_sheet(ws2, slippage_df, start_row=3)
    _autofit_columns(ws2)

    # --- Sheet 3: Daily Volume ---
    ws3 = wb.create_sheet("Daily Volume")
    ws3["A1"] = f"Volume Breakdown — {report_date}"
    ws3["A1"].font = Font(bold=True, size=14, color=HEADER_BG)
    ws3.row_dimensions[1].height = 24
    _write_df_to_sheet(ws3, volume_df, start_row=3)
    _autofit_columns(ws3)

    # --- Sheet 4: Flagged Anomalies ---
    ws4 = wb.create_sheet("Flagged Anomalies")
    ws4["A1"] = f"Anomaly Flags — {report_date}"
    ws4["A1"].font = Font(bold=True, size=14, color="CC0000")
    ws4.row_dimensions[1].height = 24

    if anomalies_df.empty:
        ws4["A3"] = "No anomalies detected for this date."
        ws4["A3"].font = Font(italic=True, color="666666")
    else:
        _write_df_to_sheet(ws4, anomalies_df, start_row=3, highlight_anomalies=True)
        _autofit_columns(ws4)

    wb.save(output_path)
    print(f"Report saved → {output_path}")
    return output_path