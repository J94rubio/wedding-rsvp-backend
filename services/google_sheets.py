import os
import json
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

SPREADSHEET_ID = '1-2ILR2aumcfc_j88VIcPkyxNHTKYlGp593r1BaB1Z0k'
# CREDENTIALS_FILE = 'wedding-rsvp-497419-b252d36a3d5d.json'

HEADERS = ['#', 'Fecha/Hora', 'Nombre', 'Teléfono', 'Asistentes', 'Mensaje', 'Estado']

def get_client():
    credentials_info = json.loads(
        os.environ["GOOGLE_SERVICE_ACCOUNT"]
    )

    creds = Credentials.from_service_account_info(
        credentials_info,
        scopes=SCOPES
    )

    return gspread.authorize(creds)

def get_sheet():
    client = get_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    try:
        return spreadsheet.worksheet('Confirmaciones')
    except gspread.WorksheetNotFound:
        return spreadsheet.add_worksheet(title='Confirmaciones', rows=1000, cols=7)

def initialize_sheet():
    sheet = get_sheet()
    data = sheet.get_all_values()

    if not data:
        # Escribir cabeceras
        sheet.append_row(HEADERS)

        # Formato cabeceras: negrita + fondo dorado + texto blanco
        sheet.format('A1:G1', {
            'backgroundColor': {'red': 0.78, 'green': 0.65, 'blue': 0.29},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })

        # Congelar la primera fila
        sheet.freeze(rows=1)

        # Ancho de columnas
        spreadsheet = get_client().open_by_key(SPREADSHEET_ID)
        requests = [
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 0, 'endIndex': 1},
                'properties': {'pixelSize': 50}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 1, 'endIndex': 2},
                'properties': {'pixelSize': 150}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 2, 'endIndex': 3},
                'properties': {'pixelSize': 180}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 3, 'endIndex': 4},
                'properties': {'pixelSize': 150}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 4, 'endIndex': 5},
                'properties': {'pixelSize': 120}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 5, 'endIndex': 6},
                'properties': {'pixelSize': 250}, 'fields': 'pixelSize'
            }},
            {'updateDimensionProperties': {
                'range': {'sheetId': sheet.id, 'dimension': 'COLUMNS', 'startIndex': 6, 'endIndex': 7},
                'properties': {'pixelSize': 120}, 'fields': 'pixelSize'
            }},
        ]
        spreadsheet.batch_update({'requests': requests})
        print('✅ Tabla inicializada en Google Sheets')

def add_confirmation(data):
    sheet = get_sheet()

    # Calcular número de fila
    all_rows = sheet.get_all_values()
    row_number = len(all_rows)  # fila 1 = cabecera, entonces el # es len - 1 + 1

    new_row = [
        row_number,
        datetime.now().strftime('%d/%m/%Y %H:%M'),
        data.get('nombre'),
        data.get('telefono'),
        data.get('asistencia'),
        data.get('mensaje', ''),
        'Confirmado'
    ]

    sheet.append_row(new_row)

    # Formato fila de datos: centrar columnas #, fecha, asistentes, estado
    row_index = row_number + 1
    sheet.format(f'A{row_index}:G{row_index}', {
        'horizontalAlignment': 'LEFT',
    })
    sheet.format(f'A{row_index}:B{row_index}', {
        'horizontalAlignment': 'CENTER',
    })
    sheet.format(f'E{row_index}:E{row_index}', {
        'horizontalAlignment': 'CENTER',
    })
    sheet.format(f'G{row_index}:G{row_index}', {
        'horizontalAlignment': 'CENTER',
        'textFormat': {'foregroundColor': {'red': 0.18, 'green': 0.49, 'blue': 0.20}},
    })

    return True

def get_invitado_by_slug(slug):
    client = get_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    sheet = spreadsheet.worksheet('Sheet1')
    records = sheet.get_all_records(expected_headers=['WhatsApp', 'Nombre', 'Cupos'])

    for record in records:
        nombre = record.get('Nombre', '')
        nombre_slug = nombre.strip().replace(' ', '-')
        if nombre_slug.lower() == slug.lower():
            return {
                'nombre': nombre,
                'cupos': record.get('Cupos', 1),
                'whatsapp': str(record.get('WhatsApp', ''))
            }

    return None