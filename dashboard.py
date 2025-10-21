import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import json

# --- Configurações da Página e Nomes ---
st.set_page_config(layout="wide")
NOME_ARQUIVO_CREDENCIAL = "credentials.json"
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1hEcsBT5GdyUm5RIHkfPA1cY-5hFqeJf_pmL6rgw-TH4/edit"
NOME_DA_ABA = "banco_de_dados"

# --- Função de Verificação de Senha ---
def check_password():
    # (A função de senha continua a mesma)
    def password_entered():
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Digite a senha para acessar o painel:", type="password", on_change=password_entered, key="password")
        st.markdown("---")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Digite a senha para acessar o painel:", type="password", on_change=password_entered, key="password")
        st.error("😕 Senha incorreta. Tente novamente.")
        st.markdown("---")
        return False
    else:
        return True

# --- Função Principal de Carga e Processamento ---
@st.cache_data(ttl=300)
def carregar_e_processar_dados():
    # Conexão
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    if 'google_credentials_json' in st.secrets:
        creds_dict = json.loads(st.secrets['google_credentials_json'])
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name(NOME_ARQUIVO_CREDENCIAL, scope)
    client = gspread.authorize(creds)
    planilha = client.open_by_url(URL_PLANILHA)
    df = pd.DataFrame(planilha.worksheet(NOME_DA_ABA).get_all_records())

    # LIMPEZA E PREPARAÇÃO 100% ALINHADA COM SEU ÚLTIMO LOG
    df.columns = df.columns.str.strip()
    colunas_numericas = [
        'PLTs_Inspeção', 'CXs_Inspeção', 'M2_Inspeção', 'QB_PLTS_Sep', 'QB_CXs_Sep',
        'QB_PLT_RECEBIMENTO', 'QB_CXS_RECEBIMETNO', # <--- Corrigido para bater com o nome da sua coluna (com o 'T')
        'M2_CXS', 'M2_PLT'
    ]
    for col in colunas_numericas:
        if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    for col in ['AÇÃO', 'TURNO', 'CD_LOG', 'ORIGEM', 'LINHA', 'ITEM', 'Motivo_Sep', 'Motivo_Rec']:
        if col in df.columns: df[col] = df[col].astype(str)

    df['ORIGEM'] = df['ORIGEM'].replace({'PBG/SA': 'PBG', 'Outsourcing': 'OUT'})
    
    # Adicionando a coluna de Período do Processo que estava faltando
    if 'DATA_PRODUÇÃO' in df.columns:
        df['DATA_PRODUÇÃO'] = pd.to_datetime(df['DATA_PRODUÇÃO'], dayfirst=True, errors='coerce')
        data_corte = pd.to_datetime('2025-09-09', dayfirst=True)
        df['Período_Processo'] = 'Antes de 09/09'
        df.loc[df['DATA_PRODUÇÃO'] >= data_corte, 'Período_Processo'] = 'Após 09/09'
    else:
        df['Período_Processo'] = 'N/A'


    return df

# --- Função para calcular e exibir um painel ---
def exibir_painel(titulo, df_painel, tipo_unidade, fase):
    # (Esta função já estava correta, sem alterações)
    st.markdown(f"#### {titulo}")
    
    if tipo_unidade == 'PLT':
        col_total = 'PLTs_Inspeção'
        col_quebra = 'QB_PLTS_Sep' if fase == 'Separação' else 'QB_PLT_RECEBIMENTO'
        unidade_str = "PLTs"
    else: # Caixas
        col_total = 'CXs_Inspeção'
        col_quebra = 'QB_CXs_Sep' if fase == 'Separação' else 'QB_CXS_RECEBIMETNO'
        unidade_str = "CXs"
    
    # ... (Cálculos e criação da tabela com Pandas Styler)
    total_geral = df_painel[col_total].sum()
    avariados_geral = df_painel[col_quebra].sum()
    perc_geral = (avariados_geral / total_geral * 100) if total_geral > 0 else 0
    total_l96 = df_painel[df_painel['LINHA'] == '96'][col_total].sum()
    avariados_l96 = df_painel[df_painel['LINHA'] == '96'][col_quebra].sum()
    perc_l96 = (avariados_l96 / total_l96 * 100) if total_l96 > 0 else 0
    total_l101 = df_painel[df_painel['LINHA'] == '101'][col_total].sum()
    avariados_l101 = df_painel[df_painel['LINHA'] == '101'][col_quebra].sum()
    perc_l101 = (avariados_l101 / total_l101 * 100) if total_l101 > 0 else 0
    total_pbg = df_painel[df_painel['ORIGEM'] == 'PBG'][col_total].sum()
    avariados_pbg = df_painel[df_painel['ORIGEM'] == 'PBG'][col_quebra].sum()
    perc_pbg = (avariados_pbg / total_pbg * 100) if total_pbg > 0 else 0
    total_out = df_painel[df_painel['ORIGEM'] == 'OUT'][col_total].sum()
    avariados_out = df_painel[df_painel['ORIGEM'] == 'OUT'][col_quebra].sum()
    perc_out = (avariados_out / total_out * 100) if total_out > 0 else 0
    table_data = [
        {"Métrica": "Total", "Inspecionados": total_geral, "Avariados": avariados_geral, "%": perc_geral},
        {"Métrica": "Linha 96", "Inspecionados": total_l96, "Avariados": avariados_l96, "%": perc_l96},
        {"Métrica": "Linha 101", "Inspecionados": total_l101, "Avariados": avariados_l101, "%": perc_l101},
        {"Métrica": f"{unidade_str}_PBG", "Inspecionados": total_pbg, "Avariados": avariados_pbg, "%": perc_pbg},
        {"Métrica": f"{unidade_str}_OUT", "Inspecionados": total_out, "Avariados": avariados_out, "%": perc_out},
    ]
    results_df = pd.DataFrame(table_data)
    col_insp_nome = f'{unidade_str}_Inspecionados'
    col_avar_nome = f'{unidade_str}_Avariados'
    results_df.rename(columns={'Inspecionados': col_insp_nome, 'Avariados': col_avar_nome}, inplace=True)
    styler = results_df.style.format({col_insp_nome: '{:d}', col_avar_nome: '{:d}', '%': '{:.2f}%'})
    styler = styler.set_properties(**{'font-weight': 'bold'}, subset=[col_insp_nome, col_avar_nome, '%'])
    st.dataframe(styler, hide_index=True, use_container_width=True)


# --- INÍCIO DA APLICAÇÃO (PROTEGIDO POR SENHA) ---
if check_password():
    st.title("Painel de Inspeção 120 x 120 Portobello")

    df_final = carregar_e_processar_dados()
    
    if df_final.empty:
        st.error("Não foi possível carregar os dados.")
        st.stop()

    # --- Barra Lateral com os Filtros ---
    st.sidebar.header("Filtros da Análise")
    acao_selecionada = st.sidebar.multiselect("Ação:", options=df_final['AÇÃO'].unique(), default=df_final['AÇÃO'].unique())
    turno_selecionado = st.sidebar.multiselect("Turno:", options=df_final['TURNO'].unique(), default=df_final['TURNO'].unique())
    
    df_filtrado = df_final[
        df_final['AÇÃO'].isin(acao_selecionada) & 
        df_final['TURNO'].isin(turno_selecionado)
    ]

    if df_filtrado.empty:
        st.warning("Nenhum dado encontrado para os filtros selecionados.")
        st.stop()

    tipo_analise = st.radio("Selecione a unidade de análise:", ('Pallets (PLTs)', 'Caixas (CXs)'), horizontal=True)
    unidade = 'PLT' if tipo_analise == 'Pallets (PLTs)' else 'CX'
    st.markdown("---")

    df_separacao = df_filtrado
    df_cds = df_filtrado[df_filtrado['CD_LOG'] == 'CDS']
    df_cdr = df_filtrado[df_filtrado['CD_LOG'] == 'CDR']

    col1, col2, col3 = st.columns(3)
    with col1:
        exibir_painel("Separação Interna", df_separacao, unidade, "Separação")
    with col2:
        if not df_cds.empty:
            exibir_painel("Recebimento CDS", df_cds, unidade, "Recebimento")
        else:
            st.markdown("#### Recebimento CDS")
            st.info("Nenhum dado para o CD 'CDS' na seleção atual.")
    with col3:
        if not df_cdr.empty:
            exibir_painel("Recebimento CDR", df_cdr, unidade, "Recebimento")
        else:
            st.markdown("#### Recebimento CDR")
            st.info("Nenhum dado para o CD 'CDR' na seleção atual.")
            
    st.markdown("---")
    with st.expander("Ver dados detalhados da seleção"):
        st.dataframe(df_filtrado)