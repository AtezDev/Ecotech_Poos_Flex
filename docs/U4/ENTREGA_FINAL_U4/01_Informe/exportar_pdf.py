"""Abre el DOCX en LibreOffice, actualiza el índice y los campos, y exporta a PDF y DOCX actualizados.

Requiere LibreOffice (soffice) y el módulo uno de Python.
"""
import os
import subprocess
import sys
import time

import uno
from com.sun.star.beans import PropertyValue


def pv(nombre, valor):
    p = PropertyValue()
    p.Name, p.Value = nombre, valor
    return p


def main(origen, pdf):
    proc = subprocess.Popen(['soffice', '--headless', '--invisible', '--norestore',
                             '--accept=socket,host=localhost,port=2002;urp;'])
    ctx = None
    for _ in range(60):
        try:
            local = uno.getComponentContext()
            res = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
            ctx = res.resolve('uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext')
            break
        except Exception:
            time.sleep(1)
    if ctx is None:
        raise SystemExit('No se pudo conectar con LibreOffice')
    escritorio = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
    doc = escritorio.loadComponentFromURL('file://' + os.path.abspath(origen), '_blank', 0, (pv('Hidden', True),))
    indices = doc.getDocumentIndexes()
    for i in range(indices.getCount()):
        indices.getByIndex(i).update()
    doc.getTextFields().refresh()
    # segunda pasada: el índice puede cambiar la paginación
    for i in range(indices.getCount()):
        indices.getByIndex(i).update()
    doc.storeToURL('file://' + os.path.abspath(pdf), (pv('FilterName', 'writer_pdf_Export'),))
    doc.storeToURL('file://' + os.path.abspath(origen), (pv('FilterName', 'MS Word 2007 XML'),))
    doc.close(True)
    try:
        escritorio.terminate()
    except Exception:
        pass
    try:
        proc.wait(timeout=30)
    except Exception:
        proc.kill()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
