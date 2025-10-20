# Dentro de utils.py
import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import json # Adicione esta linha

NOME_ARQUIVO_CREDENCIAL = "credentials.json"
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1hEcsBT5GdyUm5RIHkfPA1cY-5hFqeJf_pmL6rgw-TH4/edit"
NOME_DA_ABA = "banco_de_dados"

@st.cache_data(ttl=300)
def carregar_e_processar_dados():
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]

    # Lógica para ler as credenciais de forma segura (online e local)
    if 'google_credentials_json' in st.secrets:
        creds_dict = json.loads(st.secrets['google_credentials_json'])
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name(NOME_ARQUIVO_CREDENCIAL, scope)

    client = gspread.authorize(creds)
    planilha = client.open_by_url(URL_PLANILHA)
    df = pd.DataFrame(planilha.worksheet(NOME_DA_ABA).get_all_records())

    # Limpeza e preparação dos dados...
    df.columns = df.columns.str.strip()
    colunas_numericas = [
        'PLTs_Inspeção', 'CXs_Inspeção', 'M2_Inspeção', 'QB_PLTS_Sep', 'QB_CXs_Sep', 
        'QB_PLT_RECEBIMENTO', 'QB_CXS_RECEBIMETNO', 'M2_CXS', 'M2_PLT'
    ]
    for col in colunas_numericas:
        if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    for col in ['AÇÃO', 'TURNO', 'CD_LOG', 'ORIGEM', 'LINHA', 'ITEM', 'Motivo_Sep', 'Motivo_Rec']:
        if col in df.columns: df[col] = df[col].astype(str)

    df['ORIGEM'] = df['ORIGEM'].replace({'PBG/SA': 'PBG', 'Outsourcing': 'OUT'})

    return df