import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd

# --- Configurações ---
NOME_ARQUIVO_CREDENCIAL = "credentials.json"
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1hEcsBT5GdyUm5RIHkfPA1cY-5hFqeJf_pmL6rgw-TH4/edit"
NOME_DA_ABA = "banco_de_dados"

print(f"Iniciando o script para ler a versão final da aba '{NOME_DA_ABA}'...")

try:
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(NOME_ARQUIVO_CREDENCIAL, scope)
    client = gspread.authorize(creds)
    print("✅ Autenticação com a API do Google bem-sucedida!")

    planilha = client.open_by_url(URL_PLANILHA)
    print(f"✅ Planilha '{planilha.title}' aberta com sucesso!")
    
    aba = planilha.worksheet(NOME_DA_ABA)
    
    # --- LINHA CORRIGIDA ---
    # Removido o parâmetro 'skip_blank_rows' que não existe
    df = pd.DataFrame(aba.get_all_records(head=1, default_blank=''))
    
    print("\n🎉 SUCESSO! Os dados da aba foram carregados.")
    
    # Exibe todas as colunas no print do head
    pd.set_option('display.max_columns', None)
    print("\nAbaixo estão as 5 primeiras linhas:")
    print(df.head())
    
    print(f"\nTotal de {len(df)} linhas carregadas.")

    print("\n--- Informações de Todas as Colunas ---")
    df.info(verbose=True)

except gspread.exceptions.WorksheetNotFound:
    print(f"❌ ERRO: A aba com o nome '{NOME_DA_ABA}' não foi encontrada na planilha.")
except Exception as e:
    print(f"❌ Ocorreu um erro inesperado: {e}")