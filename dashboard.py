import streamlit as st
import pandas as pd
from utils import carregar_e_processar_dados # Importando nossa função central

st.set_page_config(layout="wide", page_title="Resumo Geral de Avarias")

# --- FUNÇÃO DE VERIFICAÇÃO DE SENHA ---
def check_password():
    """Retorna True se o usuário inseriu a senha correta."""

    def password_entered():
        """Checa se a senha digitada pelo usuário é a correta."""
        # A senha é comparada com o que está configurado nos "Secrets" do Streamlit
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Não manter a senha em memória
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # Primeiro login da sessão, mostrar campo de senha.
        st.text_input(
            "Digite a senha para acessar o painel:", type="password", on_change=password_entered, key="password"
        )
        st.markdown("---")
        return False
    elif not st.session_state["password_correct"]:
        # Senha incorreta, mostrar campo e mensagem de erro.
        st.text_input(
            "Digite a senha para acessar o painel:", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Senha incorreta. Tente novamente.")
        st.markdown("---")
        return False
    else:
        # Senha correta, o app pode continuar.
        return True

# --- INÍCIO DA APLICAÇÃO (PROTEGIDO POR SENHA) ---
if check_password():
    # Se a senha estiver correta, todo o código do dashboard abaixo será executado.
    
    st.title("📊 Painel de Análise de Avarias")
    
    df_final = carregar_e_processar_dados()
    
    if df_final.empty:
        st.error("Não foi possível carregar ou processar os dados.")
        st.stop()
    
    # --- Barra Lateral com os Filtros ---
    st.sidebar.header("Filtros da Análise")
    st.sidebar.subheader("Filtros de Produção")
    opcoes_periodo = df_final['Período_Processo'].unique() if 'Período_Processo' in df_final.columns else []
    opcoes_origem = df_final['ORIGEM'].dropna().unique() if 'ORIGEM' in df_final.columns else []
    opcoes_linha = df_final['LINHA'].dropna().unique() if 'LINHA' in df_final.columns else []
    periodo_selecionado = st.sidebar.multiselect("Período do Processo:", options=opcoes_periodo, default=opcoes_periodo)
    origem_selecionada = st.sidebar.multiselect("Origem do Produto:", options=opcoes_origem, default=opcoes_origem)
    linha_selecionada = st.sidebar.multiselect("Linha de Produção:", options=opcoes_linha, default=opcoes_linha)
    st.sidebar.subheader("Filtros da Operação")
    acao_selecionada = st.sidebar.multiselect("Ação:", options=df_final['AÇÃO'].unique(), default=df_final['AÇÃO'].unique())
    cd_selecionado = st.sidebar.multiselect("CD:", options=df_final['CD_LOG'].unique(), default=df_final['CD_LOG'].unique())
    turno_selecionado = st.sidebar.multiselect("Turno:", options=df_final['TURNO'].unique(), default=df_final['TURNO'].unique())
    
    # --- Filtrando o DataFrame com base na seleção ---
    # (A lógica de filtro e exibição continua a mesma)
    df_filtrado = df_final[
        df_final['Período_Processo'].isin(periodo_selecionado) &
        df_final['AÇÃO'].isin(acao_selecionada) & 
        df_final['CD_LOG'].isin(cd_selecionado) &
        df_final['TURNO'].isin(turno_selecionado)
    ]
    if len(opcoes_origem) > 0: df_filtrado = df_filtrado[df_filtrado['ORIGEM'].isin(origem_selecionada)]
    if len(opcoes_linha) > 0: df_filtrado = df_filtrado[df_filtrado['LINHA'].isin(linha_selecionada)]
    
    if df_filtrado.empty:
        st.warning("Nenhum dado encontrado para os filtros selecionados.")
        st.stop()
    
    # --- O restante do seu código para calcular e exibir os painéis ---
    # ... (Cálculos de totais, quebras, porcentagens)
    # ... (Exibição dos painéis com st.columns e a função exibir_painel)
    # Copiei a última versão funcional abaixo para garantir
    
    # Cálculos
    total_plts = df_filtrado['PLTS_TOTAL'].sum()
    total_cxs = df_filtrado['CXS_TOTAL'].sum()
    df_inspecoes_unicas = df_filtrado.drop_duplicates(subset=['PERCURSO'])
    quebras_plts_inicial = df_inspecoes_unicas['QB_PLTS_Sep'].sum()
    quebras_cxs_inicial = df_inspecoes_unicas['QB_CXs_Sep'].sum()
    quebras_plts_receb = df_inspecoes_unicas['QB_PLT_RECEBIMENTO'].sum()
    quebras_cxs_receb = df_inspecoes_unicas['QB_CXS_RECEBIMETNO'].sum()
    perc_plts_inicial = (quebras_plts_inicial / total_plts * 100) if total_plts > 0 else 0
    perc_cxs_inicial = (quebras_cxs_inicial / total_cxs * 100) if total_cxs > 0 else 0
    perc_plts_receb = (quebras_plts_receb / total_plts * 100) if total_plts > 0 else 0
    perc_cxs_receb = (quebras_cxs_receb / total_cxs * 100) if total_cxs > 0 else 0

    st.header("Resumo da Operação (Com base nos filtros)")
    st.markdown("---")
    st.subheader("1. FASE INICIAL (Inspeção na Origem)")
    col1, col2, _ = st.columns([2, 2, 1])
    col1.markdown("**Análise de Pallets (PLTs)**")
    col1.metric("Total de Pallets na Operação", f"{int(total_plts)}")
    col1.metric("Avarias Encontradas", f"{int(quebras_plts_inicial)}")
    col1.metric("% de Avaria", f"{perc_plts_inicial:.2f}%")
    col2.markdown("**Análise de Caixas (CXs)**")
    col2.metric("Total de Caixas na Operação", f"{int(total_cxs)}")
    col2.metric("Avarias Encontradas", f"{int(quebras_cxs_inicial)}")
    col2.metric("% de Avaria", f"{perc_cxs_inicial:.2f}%")
    st.markdown("---")
    st.subheader("2. FASE DE RECEBIMENTO (Inspeção no Destino)")
    col4, col5, _ = st.columns([2, 2, 1])
    col4.markdown("**Análise de Pallets (PLTs)**")
    col4.metric("Total de Pallets na Operação", f"{int(total_plts)}")
    col4.metric("Avarias Encontradas", f"{int(quebras_plts_receb)}")
    col4.metric("% de Avaria", f"{perc_plts_receb:.2f}%")
    col5.markdown("**Análise de Caixas (CXs)**")
    col5.metric("Total de Caixas na Operação", f"{int(total_cxs)}")
    col5.metric("Avarias Encontradas", f"{int(quebras_cxs_receb)}")
    col5.metric("% de Avaria", f"{perc_cxs_receb:.2f}%")
    with st.expander("Ver dados detalhados da seleção (nível do item)"):
        st.dataframe(df_filtrado)