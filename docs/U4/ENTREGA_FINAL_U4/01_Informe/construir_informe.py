"""Genera el informe técnico de la Unidad 4 (DOCX y PDF) desde informe_fuente.md.

Uso (desde la raíz del repositorio):
  python docs/U4/ENTREGA_FINAL_U4/01_Informe/construir_informe.py [--pr URL] [--jira URL]

Qué hace:
  1. Reemplaza marcadores {{...}} por contenido real: código extraído de los archivos fuente,
     historial de commits de Git, listado de pruebas y anexos.
  2. Inserta los diagramas oficiales si existen en ../02_Diagramas/png/*.png.
  3. Convierte con pandoc a DOCX, aplica formato INACAP con python-docx y exporta a PDF
     con LibreOffice (actualizando el índice).
"""
import argparse
import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ENTREGA = AQUI.parent
RAIZ = ENTREGA.parents[2]
FUENTE = AQUI / 'informe_fuente.md'
PNG_OFICIALES = ENTREGA / '02_Diagramas' / 'png'
IMG = AQUI / 'img'
BASE_COMMIT = '44d2b67'
SALIDA = 'INFORME_TECNICO_U4'

AUTORES = {'Claude': 'Claude (IA)', 'A T E Z': 'Estudiante (ATEZ)'}


def git(*args):
    return subprocess.run(['git', *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout


def codigo(ruta, objetivo):
    archivo = RAIZ / ruta
    texto = archivo.read_text(encoding='utf-8')
    arbol = ast.parse(texto)
    partes = objetivo.split('.')
    nodos = arbol.body
    nodo = None
    for parte in partes:
        nodo = next((n for n in nodos if getattr(n, 'name', None) == parte), None)
        if nodo is None:
            raise SystemExit(f'No se encontró {objetivo} en {ruta}')
        nodos = getattr(nodo, 'body', [])
    fuente = ast.get_source_segment(texto, nodo)
    lineas = texto.splitlines()
    sangria = lineas[nodo.lineno - 1][: len(lineas[nodo.lineno - 1]) - len(lineas[nodo.lineno - 1].lstrip())]
    primera = sangria + fuente.split('\n')[0] if sangria else fuente.split('\n')[0]
    cuerpo = '\n'.join([primera] + fuente.split('\n')[1:])
    # quitar sangría común para que se lea mejor
    bloque = cuerpo.split('\n')
    minimo = min((len(l) - len(l.lstrip()) for l in bloque if l.strip()), default=0)
    bloque = [l[minimo:] for l in bloque]
    inicio = nodo.lineno
    fin = nodo.end_lineno
    return f'*Archivo `{ruta}`, líneas {inicio} a {fin}.*\n\n```python\n' + '\n'.join(bloque) + '\n```\n'


def figura(oficial, apoyo, titulo, ancho):
    png = PNG_OFICIALES / f'{oficial}.png'
    if png.exists():
        destino = IMG / f'oficial_{oficial}.png'
        shutil.copy(png, destino)
        return f'![{titulo}](img/{destino.name}){{width={ancho}%}}\n'
    if apoyo != '—' and (IMG / f'{apoyo}.png').exists():
        return (f'![{titulo} (esquema de apoyo generado desde la lógica del código; el diagrama oficial '
                f'está en el archivo `{oficial}.drawio`)](img/{apoyo}.png){{width={ancho}%}}\n')
    return (f'> **{titulo}.** El diagrama oficial está en el archivo editable `{oficial}.drawio` '
            f'(carpeta `02_Diagramas`).\n')


def commits():
    salida = git('log', '--reverse', '--format=%h|%an|%ad|%s', '--date=short', f'{BASE_COMMIT}..HEAD')
    filas = [l.split('|', 3) for l in salida.splitlines() if l.strip()]
    tabla = ['| N.º | Commit | Fecha | Autor | Mensaje |', '|---|---|---|---|---|']
    for i, (h, a, f, m) in enumerate(filas, 1):
        m = m.replace('|', '/')
        m = m if len(m) <= 95 else m[:92] + '...'
        tabla.append(f'| {i} | `{h}` | {f} | {AUTORES.get(a, a)} | {m} |')
    conteo = {}
    for _, a, _, _ in filas:
        conteo[a] = conteo.get(a, 0) + 1
    return '\n'.join(tabla), conteo, len(filas)


def resumen_commits(conteo, total):
    partes = ', '.join(f'{AUTORES.get(a, a)}: {n}' for a, n in sorted(conteo.items(), key=lambda x: -x[1]))
    return f'Total de commits de la Unidad 4 en la rama: **{total}** ({partes}).'


def autoria(conteo, total):
    tabla = ['| Autor registrado en Git | Commits | Qué corresponde |', '|---|---|---|']
    descr = {
        'Claude': 'Implementación, pruebas, documentación, scripts y esquemas de apoyo, realizados por la IA a pedido del estudiante',
        'A T E Z': 'Corrección de diagramas, capturas de Jira, fusiones y pushes hechos por el estudiante',
    }
    for a, n in sorted(conteo.items(), key=lambda x: -x[1]):
        tabla.append(f'| {AUTORES.get(a, a)} | {n} de {total} | {descr.get(a, "")} |')
    return '\n'.join(tabla)


def pruebas():
    ruta = RAIZ / 'tests' / 'test_unidad4.py'
    arbol = ast.parse(ruta.read_text(encoding='utf-8'))
    filas = ['| N.º | Clase | Prueba | Qué comprueba |', '|---|---|---|---|']
    n = 0
    for clase in [c for c in arbol.body if isinstance(c, ast.ClassDef)]:
        for f in [x for x in clase.body if isinstance(x, ast.FunctionDef) and x.name.startswith('test')]:
            n += 1
            doc = (ast.get_docstring(f) or '').split('\n')[0]
            filas.append(f'| {n} | `{clase.name}` | `{f.name}` | {doc} |')
    return '\n'.join(filas)


def anexo(ruta):
    texto = (RAIZ / ruta).read_text(encoding='utf-8')
    lineas = texto.splitlines()
    if lineas and lineas[0].startswith('# '):
        lineas = lineas[1:]
    salida = []
    en_codigo = False
    for l in lineas:
        if l.strip().startswith('```'):
            en_codigo = not en_codigo
        if not en_codigo and re.match(r'^#{1,6} ', l):
            nivel = len(l) - len(l.lstrip('#'))
            titulo = l[nivel:].strip()
            salida.append('#' * max(2, nivel) + ' ' + titulo + ' {.unnumbered}')
        else:
            salida.append(l)
    return '\n'.join(salida)


def sqlfile(ruta):
    return f'*Archivo `{ruta}`*\n\n```sql\n' + (RAIZ / ruta).read_text(encoding='utf-8').rstrip() + '\n```\n'


def generar_markdown(args):
    texto = FUENTE.read_text(encoding='utf-8')
    tabla, conteo, total = commits()
    reemplazos = {
        'PR_URL': args.pr, 'JIRA_URL': args.jira,
        'HEAD_HASH': '`' + git('rev-parse', '--short', 'HEAD').strip() + '` (último commit antes de generar este informe)',
        'COMMITS': tabla, 'COMMIT_RESUMEN': resumen_commits(conteo, total),
        'COMMIT_AUTORIA': autoria(conteo, total), 'TESTS': pruebas(),
    }

    def sustituir(m):
        clave = m.group(1)
        if clave in reemplazos:
            return reemplazos[clave]
        if clave.startswith('CODE:'):
            _, ruta, obj = clave.split(':', 2)
            return codigo(ruta, obj)
        if clave.startswith('FIG:'):
            of, ap, ti, an = clave[4:].split('|')
            return figura(of, ap, ti, an)
        if clave.startswith('FIG2:'):
            ap, ti, an = clave[5:].split('|')
            return f'![{ti}](img/{ap}.png){{width={an}%}}\n'
        if clave.startswith('ANEXO:'):
            return anexo(clave[6:])
        if clave.startswith('SQLFILE:'):
            return sqlfile(clave[8:])
        raise SystemExit(f'Marcador desconocido: {clave}')

    return re.sub(r'\{\{([^}]+)\}\}', sustituir, texto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pr', default='*(se registra al abrir el Pull Request)*')
    ap.add_argument('--jira', default='https://atez-dev-ejemplo-01.atlassian.net/jira/software/projects/EC/boards/34/backlog')
    args = ap.parse_args()
    md = AQUI / '_generado.md'
    md.write_text(generar_markdown(args), encoding='utf-8')
    docx = AQUI / f'{SALIDA}.docx'
    subprocess.run(['pandoc', str(md), '-o', str(docx), '--number-sections', '--resource-path', str(AQUI),
                    '-f', 'markdown+pipe_tables+yaml_metadata_block'], check=True)
    subprocess.run([sys.executable, str(AQUI / 'formato_docx.py'), str(docx)], check=True)
    subprocess.run([sys.executable, str(AQUI / 'exportar_pdf.py'), str(docx), str(AQUI / f'{SALIDA}.pdf')], check=False)
    md.unlink()
    print('Listo:', AQUI / f'{SALIDA}.pdf')


if __name__ == '__main__':
    main()
