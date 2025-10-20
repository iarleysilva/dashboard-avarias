import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# --- Configurações (as mesmas do outro script) ---
NOME_ARQUIVO_CREDENCIAL = "credentials.json"
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1hEcsBT5GdyUm5RIHkfPA1cY-5hFqeJf_pmL6rgw-TH4/edit"
NOME_ABA_ACAO = "Banco_Ação"
NOME_ABA_DADOS = "banco_de_dados"

def conectar_e_ler_abas():
    """Conecta na planilha e retorna os dois DataFrames."""
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(NOME_ARQUIVO_CREDENCIAL, scope)
    client = gspread.authorize(creds)
    planilha = client.open_by_url(URL_PLANILHA)
    
    aba_acao = planilha.worksheet(NOME_ABA_ACAO)
    df_acao = pd.DataFrame(aba_acao.get_all_records())
    
    aba_dados = planilha.worksheet(NOME_ABA_DADOS)
    df_banco_dados = pd.DataFrame(aba_dados.get_all_records())
    
    print("✅ Abas lidas com sucesso!")
    return df_acao, df_banco_dados

# --- Início do Script ---
df_acao, df_banco_dados = conectar_e_ler_abas()

# --- PASSO 1 e 2: LIMPEZA E PREPARAÇÃO ---
print("\nLimpando e preparando os dados...")
# Limpeza df_acao
colunas_numericas_acao = ['PLTs_Inspeção', 'CXs_Inspeção', 'QB_PLTS_Sep', 'QB_CXs_Sep', 'QB_PLT_RECEBIMENTO', 'QB_CXS_RECEBIMETNO']
for col in colunas_numericas_acao:
    df_acao[col] = pd.to_numeric(df_acao[col], errors='coerce').fillna(0)

# Limpeza df_banco_dados
# Converte a data de produção para formato de data, tratando erros
df_banco_dados['DATA_PRODUÇÃO'] = pd.to_datetime(df_banco_dados['DATA_PRODUÇÃO'], errors='coerce')
print("Conversão de datas e números concluída.")

# --- PASSO 3: COMBINAR AS TABELAS (MERGE) ---
print("\nCombinando as duas tabelas usando a coluna 'PERCURSO'...")
df_combinado = pd.merge(
    df_acao,
    df_banco_dados,
    on="PERCURSO",
    how="left" # 'left' mantém todas as inspeções e adiciona os dados de produção que encontrar
)
print("Tabelas combinadas com sucesso!")

# --- PASSO 4: CRIAR NOVAS COLUNAS DE ANÁLISE ---
print("\nCriando coluna de análise 'Período do Processo'...")
# Define a data de corte (9 de Setembro)
data_corte = pd.to_datetime('2025-09-09') 

# Cria a coluna baseada na condição
df_combinado['Período_Processo'] = df_combinado.apply(
    lambda row: 'Após 09/09' if row['DATA_PRODUÇÃO'] >= data_corte else 'Antes de 09/09',
    axis=1
)
print("Coluna 'Período_Processo' criada.")


# --- Exibindo o Resultado Final ---
print("\n\n🎉🎉🎉 SUCESSO! A SUPER TABELA FOI CRIADA! 🎉🎉🎉")
print("\nAbaixo estão as 5 primeiras linhas da tabela combinada e enriquecida:")
print(df_combinado.head())

print("\n\nInformações das colunas da nova tabela:")
df_combinado.info()