
import pathlib
from xml.sax.saxutils import escape as xesc
def export_gpx(dirpath: str, coords):
    p=pathlib.Path(dirpath)/"track.gpx"
    head = '<?xml version="1.0" encoding="UTF-8"?><gpx version="1.1" creator="Nereus">\n<trk><name>Nereus</name><trkseg>'
    tail = '</trkseg></trk></gpx>'
    with p.open("w", encoding="utf-8") as f:
        f.write(head)
        for lat,lon in coords: f.write(f"<trkpt lat=\"{lat}\" lon=\"{lon}\"/>\n")
        f.write(tail)
    return str(p)
def export_kml(dirpath: str, coords):
    p=pathlib.Path(dirpath)/"track.kml"
    with p.open("w", encoding="utf-8") as f:
        f.write('<kml xmlns="http://www.opengis.net/kml/2.2"><Document><Placemark><LineString><coordinates>\n')
        for lat,lon in coords: f.write(f"{lon},{lat},0 ")
        f.write('\n</coordinates></LineString></Placemark></Document></kml>')
    return str(p)
def report_pdf(dirpath: str, meta: dict):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    p = pathlib.Path(dirpath)/"report.pdf"
    c = canvas.Canvas(str(p), pagesize=A4)
    txt = c.beginText(40, 800); txt.textLine("Nereus Mission Report")
    for k,v in meta.items(): txt.textLine(f"{k}: {v}")
    c.drawText(txt); c.showPage(); c.save(); return str(p)
