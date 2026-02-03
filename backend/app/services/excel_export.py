"""Excelエクスポートサービス"""
from io import BytesIO
from datetime import date, time
from typing import List
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter

from app.models.support_record import SupportRecord


class ExcelExportService:
    """Excelファイル生成サービス"""

    WEEKDAYS = ['日', '月', '火', '水', '木', '金', '土']

    @staticmethod
    def format_time(t: time) -> str:
        """時刻をHH:MM形式にフォーマット"""
        return t.strftime("%H:%M") if t else ""

    @staticmethod
    def format_duration(minutes: int) -> str:
        """分を時間単位（小数）にフォーマット"""
        hours = minutes / 60
        # 小数点以下2桁まで、不要な0は削除
        formatted = f"{hours:.2f}".rstrip('0').rstrip('.')
        return formatted

    @classmethod
    def format_date_with_weekday(cls, d: date) -> str:
        """日付をmm月dd日(aaa曜日)形式にフォーマット"""
        # Pythonのweekday(): 月=0, 火=1, ... 日=6
        # WEEKDAYS: 日=0, 月=1, ... 土=6
        weekday_idx = (d.weekday() + 1) % 7
        weekday = cls.WEEKDAYS[weekday_idx]
        return f"{d.month}月{d.day}日({weekday}曜日)"

    @classmethod
    def create_monthly_report(
        cls,
        records: List[SupportRecord],
        year: int,
        month: int,
        supporter_name: str = None
    ) -> BytesIO:
        """月次報告書のExcelファイルを生成する"""
        wb = Workbook()
        ws = wb.active
        ws.title = "月次支援実績報告書"

        # 支援者指定時は支援者列を非表示
        show_supporter_column = supporter_name is None

        # スタイル定義
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="DAEEF3", end_color="DAEEF3", fill_type="solid")
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )
        center_align = Alignment(horizontal="center", vertical="center")

        # ヘッダー列数に応じたマージ範囲
        if show_supporter_column:
            headers = ["No.", "支援者氏名", "利用者氏名", "居住自治体", "支援日", "開始時刻", "終了時刻", "支援時間", "行き先"]
            last_col = "I"
            column_widths = [5, 12, 12, 12, 14, 10, 10, 10, 20]
        else:
            headers = ["No.", "利用者氏名", "居住自治体", "支援日", "開始時刻", "終了時刻", "支援時間", "行き先"]
            last_col = "H"
            column_widths = [5, 12, 12, 14, 10, 10, 10, 20]

        # タイトル
        ws.merge_cells(f"A1:{last_col}1")
        ws["A1"] = f"{year}年{month}月 支援実績報告書"
        ws["A1"].font = Font(bold=True, size=16)
        ws["A1"].alignment = center_align

        if supporter_name:
            ws.merge_cells(f"A2:{last_col}2")
            ws["A2"] = f"支援者: {supporter_name}"
            ws["A2"].font = Font(bold=True, size=12)
            ws["A2"].alignment = Alignment(horizontal="left")

        # ヘッダー行
        header_row = 4

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.border = border
            cell.alignment = center_align

        # データ行
        total_minutes = 0
        for i, record in enumerate(records, 1):
            row = header_row + i
            col_idx = 1
            
            ws.cell(row=row, column=col_idx, value=i).border = border
            ws.cell(row=row, column=col_idx).alignment = center_align
            col_idx += 1
            
            if show_supporter_column:
                ws.cell(row=row, column=col_idx, value=record.supporter.name if record.supporter else "").border = border
                col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=record.client.name if record.client else "").border = border
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=record.client.municipality if record.client else "").border = border
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=cls.format_date_with_weekday(record.support_date)).border = border
            ws.cell(row=row, column=col_idx).alignment = center_align
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=cls.format_time(record.start_time)).border = border
            ws.cell(row=row, column=col_idx).alignment = center_align
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=cls.format_time(record.end_time)).border = border
            ws.cell(row=row, column=col_idx).alignment = center_align
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=cls.format_duration(record.support_duration_minutes)).border = border
            ws.cell(row=row, column=col_idx).alignment = center_align
            col_idx += 1
            
            ws.cell(row=row, column=col_idx, value=record.destination).border = border

            total_minutes += record.support_duration_minutes

        # 合計行
        total_row = header_row + len(records) + 1
        total_col_count = len(headers)
        merge_end_col = get_column_letter(total_col_count - 1)
        ws.merge_cells(f"A{total_row}:{merge_end_col}{total_row}")
        ws.cell(row=total_row, column=1, value="合計").border = border
        ws.cell(row=total_row, column=1).font = header_font
        ws.cell(row=total_row, column=1).alignment = Alignment(horizontal="right")
        
        # マージしたセルの枠線
        for col in range(2, total_col_count):
            ws.cell(row=total_row, column=col).border = border
        
        ws.cell(row=total_row, column=total_col_count, value=cls.format_duration(total_minutes)).border = border
        ws.cell(row=total_row, column=total_col_count).font = header_font
        ws.cell(row=total_row, column=total_col_count).alignment = center_align

        # 列幅調整
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # ファイルをBytesIOに保存
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output

    @classmethod
    def create_service_record(cls, record: SupportRecord) -> BytesIO:
        """サービス実施記録表のExcelファイルを生成する（帳票形式）"""
        wb = Workbook()
        ws = wb.active
        ws.title = "移動支援サービス実施記録票"

        # スタイル定義
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )
        header_fill = PatternFill(start_color="F5F5F5", end_color="F5F5F5", fill_type="solid")
        center_align = Alignment(horizontal="center", vertical="center")
        left_align = Alignment(horizontal="left", vertical="center")
        wrap_align = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # 列幅設定
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 12
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 10
        ws.column_dimensions["F"].width = 14

        # === 行1: タイトルと事業所名 ===
        municipality = record.client.municipality if record.client else ""
        ws.merge_cells("A1:D1")
        ws["A1"] = f"{municipality}移動支援サービス実施記録票"
        ws["A1"].font = Font(bold=True, size=14)
        ws["A1"].alignment = left_align
        
        ws.merge_cells("E1:F1")
        ws["E1"] = record.office.name if record.office else ""
        ws["E1"].alignment = Alignment(horizontal="right", vertical="center")

        # === 行3-4: 基本情報テーブル ===
        # 行3: 利用者名 | (値) | (空) | (空) | 利用者印 | サービス提供責任者
        ws["A3"] = "利用者名"
        ws["A3"].fill = header_fill
        ws["A3"].border = border
        
        ws.merge_cells("B3:D3")
        ws["B3"] = record.client.name if record.client else ""
        ws["B3"].border = border
        ws["C3"].border = border
        ws["D3"].border = border
        
        ws["E3"] = "利用者印"
        ws["E3"].fill = header_fill
        ws["E3"].border = border
        ws["E3"].alignment = center_align
        
        ws["F3"] = "サービス提供\n責任者"
        ws["F3"].fill = header_fill
        ws["F3"].border = border
        ws["F3"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # 行4: 支援者氏名 | (値) | (空) | (空) | (空) | (空)
        ws["A4"] = "支援者氏名"
        ws["A4"].fill = header_fill
        ws["A4"].border = border
        
        ws.merge_cells("B4:D4")
        ws["B4"] = record.supporter.name if record.supporter else ""
        ws["B4"].border = border
        ws["C4"].border = border
        ws["D4"].border = border
        
        ws["E4"] = ""
        ws["E4"].border = border
        
        ws["F4"] = ""  # サービス提供責任者欄は空欄
        ws["F4"].border = border

        # === 行6-7: 日時・場所テーブル ===
        # 行6: 日付 | (日付値) | 開始時間 | (値) | 開始場所 | (値)
        ws.merge_cells("A6:A7")
        ws["A6"] = "日付"
        ws["A6"].fill = header_fill
        ws["A6"].border = border
        ws["A6"].alignment = center_align
        ws["A7"].border = border
        
        # 日付のフォーマット
        weekday_idx = (record.support_date.weekday() + 1) % 7
        weekday = cls.WEEKDAYS[weekday_idx]
        date_str = f"{record.support_date.year}年{record.support_date.month}月{record.support_date.day}日（{weekday}）"
        
        ws.merge_cells("B6:B7")
        ws["B6"] = date_str
        ws["B6"].border = border
        ws["B6"].alignment = center_align
        ws["B7"].border = border
        
        ws["C6"] = "開始時間"
        ws["C6"].fill = header_fill
        ws["C6"].border = border
        ws["C6"].alignment = center_align
        
        ws["D6"] = cls.format_time(record.start_time)
        ws["D6"].border = border
        ws["D6"].alignment = center_align
        
        ws["E6"] = "開始場所"
        ws["E6"].fill = header_fill
        ws["E6"].border = border
        ws["E6"].alignment = center_align
        
        ws["F6"] = record.start_location
        ws["F6"].border = border

        # 行7: (マージ) | (マージ) | 終了時間 | (値) | 終了場所 | (値)
        ws["C7"] = "終了時間"
        ws["C7"].fill = header_fill
        ws["C7"].border = border
        ws["C7"].alignment = center_align
        
        ws["D7"] = cls.format_time(record.end_time)
        ws["D7"].border = border
        ws["D7"].alignment = center_align
        
        ws["E7"] = "終了場所"
        ws["E7"].fill = header_fill
        ws["E7"].border = border
        ws["E7"].alignment = center_align
        
        ws["F7"] = record.end_location
        ws["F7"].border = border

        # === 行9-10: 行き先・支援内容 ===
        ws["A9"] = "行き先等"
        ws["A9"].fill = header_fill
        ws["A9"].border = border
        
        ws.merge_cells("B9:F9")
        ws["B9"] = record.destination
        ws["B9"].border = border
        ws["C9"].border = border
        ws["D9"].border = border
        ws["E9"].border = border
        ws["F9"].border = border

        ws["A10"] = "支援内容"
        ws["A10"].fill = header_fill
        ws["A10"].border = border
        ws["A10"].alignment = Alignment(horizontal="left", vertical="top")
        
        ws.merge_cells("B10:F10")
        ws["B10"] = record.support_content or ""
        ws["B10"].border = border
        ws["B10"].alignment = wrap_align
        ws["C10"].border = border
        ws["D10"].border = border
        ws["E10"].border = border
        ws["F10"].border = border
        ws.row_dimensions[10].height = 50

        # === 行12-13: 備考欄 ===
        ws["A12"] = "備考（利用者の状況や本日のご様子等）"
        ws["A13"] = "連絡事項・申し送り"
        
        ws.merge_cells("A14:F14")
        ws["A14"].border = border
        ws["B14"].border = border
        ws["C14"].border = border
        ws["D14"].border = border
        ws["E14"].border = border
        ws["F14"].border = border
        ws.row_dimensions[14].height = 60

        # ファイルをBytesIOに保存
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output
