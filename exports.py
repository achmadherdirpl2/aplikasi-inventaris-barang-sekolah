from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

HEADERS=["Kode Barang","Nama Barang","Kategori","Ruangan","Jumlah","Kondisi","Keterangan"]
def export_excel(path, rows):
    wb=Workbook(); ws=wb.active; ws.title="Inventaris"
    ws.append(["LAPORAN INVENTARIS BARANG SEKOLAH"])
    ws.merge_cells("A1:G1"); ws["A1"].font=Font(bold=True,size=15,color="FFFFFF")
    ws["A1"].fill=PatternFill("solid",fgColor="14243B")
    ws.append(HEADERS)
    for c in ws[2]:
        c.font=Font(bold=True,color="FFFFFF");c.fill=PatternFill("solid",fgColor="2563EB")
        c.alignment=Alignment(horizontal="center")
    for r in rows:ws.append(list(r))
    for col in range(1,8):
        width=max(14,max((len(str(ws.cell(row,col).value or "")) for row in range(2,ws.max_row+1)),default=10)+2)
        ws.column_dimensions[get_column_letter(col)].width=min(width,36)
    ws.freeze_panes="A3";wb.save(path)
def export_pdf(path, rows):
    doc=SimpleDocTemplate(path,pagesize=landscape(A4),rightMargin=25,leftMargin=25,topMargin=25,bottomMargin=25)
    styles=getSampleStyleSheet(); story=[Paragraph("Laporan Inventaris Barang Sekolah",styles["Title"]),Spacer(1,14)]
    data=[HEADERS]+[[str(x or "-") for x in r] for r in rows]
    table=Table(data,repeatRows=1,colWidths=[65,125,85,85,42,75,150])
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1d4ed8")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),8),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#eff6ff")]),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("PADDING",(0,0),(-1,-1),6)
    ]))
    story.append(table);doc.build(story)
