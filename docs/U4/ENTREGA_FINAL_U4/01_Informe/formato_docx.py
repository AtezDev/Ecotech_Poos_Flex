"""Aplica el formato INACAP al DOCX generado por pandoc (portada, encabezado, pie, tablas, código, índice)."""
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AZUL = RGBColor(0xD2, 0x0B, 0x23)
AZUL_HEX = 'D20B23'
CLARO_HEX = 'F4F4F4'
ANCHO_TOTAL = 9638  # A4 con márgenes de 2 cm, en dxa


def fuente(estilo, nombre, tam=None, color=None, negrita=None):
    estilo.font.name = nombre
    rpr = estilo.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for atributo in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(atributo), nombre)
    if tam:
        estilo.font.size = Pt(tam)
    if color is not None:
        estilo.font.color.rgb = color
    if negrita is not None:
        estilo.font.bold = negrita


def sombrear(celda, hexcolor):
    tcpr = celda._tc.get_or_add_tcPr()
    for viejo in tcpr.findall(qn('w:shd')):
        tcpr.remove(viejo)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcpr.append(shd)


def bordes_tabla(tabla):
    tblpr = tabla._tbl.tblPr
    for viejo in tblpr.findall(qn('w:tblBorders')):
        tblpr.remove(viejo)
    bordes = OxmlElement('w:tblBorders')
    for lado in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{lado}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), '999999')
        bordes.append(e)
    tblpr.append(bordes)


def anchos_columnas(tabla):
    n = len(tabla.columns)
    pesos = []
    for j in range(n):
        largos = [len(tabla.rows[i].cells[j].text) for i in range(len(tabla.rows)) if j < len(tabla.rows[i].cells)]
        promedio = sum(largos) / max(1, len(largos))
        mayor = max(largos) if largos else 5
        pesos.append(min(max((promedio * 0.7 + min(mayor, 60) * 0.3), 6), 60))
    suma = sum(pesos)
    return [int(ANCHO_TOTAL * p / suma) for p in pesos]


def formatear_tabla(tabla, es_datos=False):
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(tabla)
    tblpr = tabla._tbl.tblPr
    for viejo in tblpr.findall(qn('w:tblW')):
        tblpr.remove(viejo)
    ancho = OxmlElement('w:tblW')
    ancho.set(qn('w:w'), str(ANCHO_TOTAL))
    ancho.set(qn('w:type'), 'dxa')
    tblpr.append(ancho)
    for viejo in tblpr.findall(qn('w:tblLayout')):
        tblpr.remove(viejo)
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblpr.append(layout)
    medidas = anchos_columnas(tabla)
    grid = tabla._tbl.tblGrid
    for j, gc in enumerate(grid.findall(qn('w:gridCol'))):
        if j < len(medidas):
            gc.set(qn('w:w'), str(medidas[j]))
    for fila_i, fila in enumerate(tabla.rows):
        for j, celda in enumerate(fila.cells):
            if j < len(medidas):
                celda.width = Cm(medidas[j] / 567)
            for p in celda.paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    if fila_i == 0:
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    elif es_datos and j == 0:
                        r.font.bold = True
            if fila_i == 0:
                sombrear(celda, AZUL_HEX)
            elif es_datos and j == 0:
                sombrear(celda, CLARO_HEX)
    # repetir encabezado en cada página
    trpr = tabla.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement('w:tblHeader')
    h.set(qn('w:val'), 'true')
    trpr.append(h)


def campo(parrafo, instruccion):
    for tipo, texto in (('begin', None), (None, instruccion), ('separate', None), (None, ' '), ('end', None)):
        r = parrafo.add_run()
        if tipo:
            f = OxmlElement('w:fldChar')
            f.set(qn('w:fldCharType'), tipo)
            r._r.append(f)
        elif texto == instruccion:
            t = OxmlElement('w:instrText')
            t.set(qn('xml:space'), 'preserve')
            t.text = instruccion
            r._r.append(t)
        else:
            t = OxmlElement('w:t')
            t.text = texto
            r._r.append(t)


def encabezado_pie(doc):
    seccion = doc.sections[0]
    seccion.page_width, seccion.page_height = Cm(21), Cm(29.7)
    seccion.left_margin = seccion.right_margin = Cm(2)
    seccion.top_margin, seccion.bottom_margin = Cm(2.2), Cm(2.0)
    enc = seccion.header.paragraphs[0]
    enc.text = 'INACAP | PROGRAMACIÓN ORIENTADA A OBJETO SEGURO | UNIDAD 4'
    for r in enc.runs:
        r.font.size = Pt(8)
        r.font.name = 'Arial'
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    pie = seccion.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = pie.add_run('EcoTech Flex | Unidad 4 | Página ')
    r.font.size = Pt(8)
    r.font.name = 'Arial'
    campo(pie, ' PAGE ')
    for r in pie.runs:
        r.font.size = Pt(8)
        r.font.name = 'Arial'
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def insertar_indice(doc, despues_de):
    """Inserta salto de página, 'Índice', campo TOC y salto de página después del elemento dado."""
    ancla = despues_de
    def nuevo_parrafo():
        p = OxmlElement('w:p')
        ancla.addnext(p)
        return p
    # construimos en orden inverso con addnext sobre el ancla
    saltos = []
    from docx.text.paragraph import Paragraph
    p_salto1 = OxmlElement('w:p'); ancla.addnext(p_salto1)
    par = Paragraph(p_salto1, doc._body)
    par.add_run().add_break(WD_BREAK.PAGE)
    p_tit = OxmlElement('w:p'); p_salto1.addnext(p_tit)
    par_tit = Paragraph(p_tit, doc._body)
    run = par_tit.add_run('Índice')
    run.font.size = Pt(18); run.font.bold = True; run.font.color.rgb = AZUL; run.font.name = 'Arial'
    p_toc = OxmlElement('w:p'); p_tit.addnext(p_toc)
    par_toc = Paragraph(p_toc, doc._body)
    campo(par_toc, ' TOC \\o "1-2" \\h \\z \\u ')
    p_salto2 = OxmlElement('w:p'); p_toc.addnext(p_salto2)
    Paragraph(p_salto2, doc._body).add_run().add_break(WD_BREAK.PAGE)


class Estilos:
    def __init__(self, st):
        self.st = st
        self.mapa = {}
        for e in st:
            self.mapa[e.style_id.lower()] = e
            self.mapa[(e.name or '').lower().replace(' ', '')] = e

    def __contains__(self, n):
        return n.lower().replace(' ', '') in self.mapa

    def __getitem__(self, n):
        k = n.lower().replace(' ', '')
        if k not in self.mapa:
            from docx.enum.style import WD_STYLE_TYPE
            e = self.st.add_style(n, WD_STYLE_TYPE.PARAGRAPH)
            self.mapa[k] = e
        return self.mapa[k]

    def __iter__(self):
        return iter(self.st)


def main(ruta):
    doc = Document(ruta)
    estilos = Estilos(doc.styles)
    fuente(estilos['Normal'], 'Arial', 10)
    for nombre in ('Body Text', 'First Paragraph', 'Compact'):
        if nombre in estilos:
            fuente(estilos[nombre], 'Arial', 10)
            estilos[nombre].paragraph_format.space_after = Pt(6)
            estilos[nombre].paragraph_format.line_spacing = 1.1
    tamanos = {'Heading 1': 16, 'Heading 2': 13, 'Heading 3': 11, 'Heading 4': 10}
    for nombre, tam in tamanos.items():
        fuente(estilos[nombre], 'Arial', tam, AZUL, True)
        estilos[nombre].paragraph_format.space_before = Pt(14 if nombre == 'Heading 1' else 10)
        estilos[nombre].paragraph_format.space_after = Pt(6)
        estilos[nombre].paragraph_format.keep_with_next = True
    fuente(estilos['Title'], 'Arial', 26, AZUL, False)
    estilos['Title'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    estilos['Title'].paragraph_format.space_before = Pt(10)
    fuente(estilos['Subtitle'], 'Arial', 15, RGBColor(0x4F, 0x81, 0xBD), False)
    estilos['Subtitle'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    estilos['Subtitle'].paragraph_format.space_after = Pt(24)
    for nombre in ('Source Code', 'SourceCode'):
        if nombre in estilos:
            fuente(estilos[nombre], 'Consolas', 7.5)
            estilos[nombre].paragraph_format.space_after = Pt(4)
    for nombre in ('Verbatim Char',):
        if nombre in estilos:
            fuente(estilos[nombre], 'Consolas', 8.5)
    if 'Image Caption' in estilos:
        fuente(estilos['Image Caption'], 'Arial', 8.5, RGBColor(0x44, 0x44, 0x44))
    if 'Table Caption' in estilos:
        fuente(estilos['Table Caption'], 'Arial', 8.5)
    encabezado_pie(doc)

    tablas = doc.tables
    for i, t in enumerate(tablas):
        formatear_tabla(t, es_datos=(i == 0))

    # logo INACAP al inicio de la portada
    import os
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'inacap_logo.png')
    if os.path.exists(logo):
        primero = doc.paragraphs[0]
        nuevo = primero.insert_paragraph_before()
        nuevo.add_run().add_picture(logo, width=Cm(4.2))
    # portada: la primera tabla son los datos; después va el índice
    primera = tablas[0]._tbl
    insertar_indice(doc, primera)
    # salto de página antes de cada Heading 1 numerado grande? solo antes del primer capítulo ya hay salto
    doc.save(ruta)


if __name__ == '__main__':
    main(sys.argv[1])
