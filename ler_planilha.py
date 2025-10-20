import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd

# --- Configurações ---
NOME_ARQUIVO_CREDENCIAL = "credentials.json"
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1hEcsBT5GdyUm5RIHkfPA1cY-5hFqeJf_pmL6rgw-TH4/edit"
NOME_ABA_1 = "Banco_Ação"
NOME_ABA_2 = "banco_de_dados"  # <--- Nome da sua segunda aba

print("Iniciando o script para ler a Planilha Google...")

try:
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(NOME_ARQUIVO_CREDENCIAL, scope)
    client = gspread.authorize(creds)
    print("✅ Autenticação com a API do Google bem-sucedida!")

    planilha = client.open_by_url(URL_PLANILHA)
    print(f"✅ Planilha '{planilha.title}' aberta com sucesso!")
    
    # --- Leitura da ABA 1: Banco_Ação ---
    print(f"\n--- Lendo a aba: '{NOME_ABA_1}' ---")
    aba1 = planilha.worksheet(NOME_ABA_1)
    df_acao = pd.DataFrame(aba1.get_all_records())
    print("🎉 SUCESSO! Os dados foram carregados.")
    print("Abaixo estão as 5 primeiras linhas:")
    print(df_acao.head())
    print("\nInformações das Colunas:")
    df_acao.info()
    
    # --- Leitura da ABA 2: banco_de_dados ---
    print(f"\n\n--- Lendo a aba: '{NOME_ABA_2}' ---")
    try:
        aba2 = planilha.worksheet(NOME_ABA_2)
        df_banco_dados = pd.DataFrame(aba2.get_all_records())
        print("🎉 SUCESSO! Os dados foram carregados.")
        print("Abaixo estão as 5 primeiras linhas:")
        print(df_banco_dados.head())
        print("\nInformações das Colunas:")
        df_banco_dados.info()
    except gspread.exceptions.WorksheetNotFound:
        print(f"❌ ERRO: A aba com o nome '{NOME_ABA_2}' não foi encontrada na planilha.")

except Exception as e:
    print(f"❌ Ocorreu um erro inesperado: {e}")