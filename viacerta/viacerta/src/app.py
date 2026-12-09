
import streamlit as st
from answer import perguntar
from quiz import gerar_questao

st.set_page_config(
    page_title="ViaCerta IA",
    page_icon="🚦",
    layout="wide"
)

# ESTADO DA SESSAO

if "historico" not in st.session_state:
    st.session_state["historico"] = []

if "monitoramento" not in st.session_state:
    st.session_state["monitoramento"] = []

if "acertos" not in st.session_state:
    st.session_state["acertos"] = 0
    st.session_state["tentativas"] = 0
    st.session_state["questao_num"] = 0


# ESTILIZACAO

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&display=swap');

    h1, h2, h3 {
        font-family: 'Poppins', sans-serif;
    }

    .badge {
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
        color: white;
        margin-bottom: 0.5rem;
    }

    .badge-leve { background-color: #2E7D32; }
    .badge-media { background-color: #A66B00; }
    .badge-grave { background-color: #EF6C00; }
    .badge-gravissima { background-color: #C62828; }
    .badge-indefinida { background-color: #616161; }
    </style>
    """,
    unsafe_allow_html=True
)


# CLASSIFICACAO DA GRAVIDADE

def badge_gravidade(gravidade):

    gravidade = str(gravidade or "").lower().strip()

    classificacoes = {
        "leve": (
            "badge-leve",
            "🟢 Infração leve"
        ),
        "média": (
            "badge-media",
            "🟡 Infração média"
        ),
        "grave": (
            "badge-grave",
            "⚠️ Infração grave"
        ),
        "gravíssima": (
            "badge-gravissima",
            "⛔ Infração gravíssima"
        )
    }

    if gravidade not in classificacoes:
        return ""

    classe, texto = classificacoes[gravidade]

    return (
        f'<span class="badge {classe}">'
        f'{texto}</span>'
    )


# EXIBICAO DAS RESPOSTAS

def exibir_resposta(resultado):

    if resultado.get("erro"):

        if "APITimeoutError" in resultado["erro"]:
            st.warning("O assistente demorou mais que o esperado. Tente enviar sua pergunta novamente.")
        else:
            st.error(resultado["erro"])

        if resultado.get("resposta_bruta"):
            st.code(resultado["resposta_bruta"])

        return

    if resultado.get("resposta") == "não encontrado":

        st.warning(resultado.get("explicacao"))
        return

    badge = badge_gravidade(
        resultado.get("gravidade")
    )

    if badge:
        st.markdown(
            badge,
            unsafe_allow_html=True
        )

    st.markdown(
        f"**{resultado.get('resposta', '')}**"
    )

    st.write(
        resultado.get("explicacao", "")
    )

    ressalvas = resultado.get("ressalvas_legais") or []
    if ressalvas:
        st.warning("A legislação pode prever exceções para esta situação.")
        with st.expander("Consultar ressalvas legislativas"):
            for ressalva in ressalvas:
                st.write(ressalva.get("artigo", ""))
                st.write(ressalva.get("trecho", ""))

    fontes = resultado.get("fontes") or []

    if not fontes and resultado.get("artigo"):

        fontes = [{
            "documento": resultado.get("documento"),
            "artigo": resultado.get("artigo"),
            "trecho": resultado.get("trecho")
        }]

    if fontes:

        with st.expander(
            f"📄 Fontes legislativas ({len(fontes)})"
        ):

            for indice, fonte in enumerate(
                fontes,
                start=1
            ):

                with st.container(border=True):

                    st.markdown(
                        f"**Fonte {indice} — "
                        f"{fonte.get('artigo', '')}**"
                    )

                    st.caption(
                        fonte.get("documento", "")
                    )

                    if fonte.get("tema"):

                        st.caption(fonte["tema"])

                    st.text(
                        fonte.get("trecho", "")
                    )

                    if fonte.get("fonte"):

                        st.link_button(
                            "Consultar legislação oficial",
                            fonte["fonte"]
                        )


# FORMATACAO DOS INDICADORES

def formatar_numero(numero):

    return f"{numero:,}".replace(",", ".")


def formatar_decimal(numero):

    return f"{numero:.2f}".replace(".", ",")


# CABECALHO

col_logo, col_titulo = st.columns([1, 10])

with col_logo:

    st.markdown(
        "<div style='font-size:3rem;'>🚦</div>",
        unsafe_allow_html=True
    )

with col_titulo:

    st.title("ViaCerta IA")

    st.caption(
        "Assistente inteligente de educação "
        "e legislação de trânsito."
    )

st.info(
    "Finalidade educacional. Não substitui "
    "os órgãos oficiais de trânsito.",
    icon="ℹ️"
)


# BARRA LATERAL

with st.sidebar:

    st.header("🚦 ViaCerta IA")

    st.markdown("---")

    st.caption("Seu assistente de trânsito")

    pagina = st.radio("Navegação", ["Tirar dúvidas", "Questões de estudo", "Monitoramento", "Sobre o projeto"], label_visibility="collapsed")
    st.divider()

    st.link_button(
        "Consultar CTB oficial",
        "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm"
    )

    if st.button(
        "+ Nova conversa",
        use_container_width=True
    ):

        st.session_state["historico"] = []

        st.session_state.pop(
            "pergunta_sugerida",
            None
        )

        st.rerun()


# ABAS PRINCIPAIS




# ABA DE PERGUNTAS

if pagina == "Tirar dúvidas":

    for pergunta_hist, resultado_hist in (
        st.session_state["historico"]
    ):

        with st.chat_message("user"):

            st.write(pergunta_hist)

        with st.chat_message(
            "assistant",
            avatar="🚦"
        ):

            exibir_resposta(resultado_hist)

    if not st.session_state["historico"]:

        st.subheader("Vamos estudar trânsito?")
        st.write("Aprenda sobre as regras de trânsito e prepare-se para a prova da CNH.")
        st.caption("Sugestões para começar")

        exemplos = [
            "É obrigatório usar cinto de segurança?",
            "Posso estacionar perto de uma esquina?",
            "Qual a penalidade por dirigir bêbado?"
        ]

        colunas = st.columns(3)

        for indice, exemplo in enumerate(exemplos):

            with colunas[indice]:

                if st.button(
                    exemplo,
                    key=f"exemplo_{indice}",
                    use_container_width=True
                ):

                    st.session_state[
                        "pergunta_sugerida"
                    ] = exemplo

    pergunta = st.chat_input(
        "Pergunte sobre uma regra de trânsito..."
    )

    pergunta_sugerida = st.session_state.pop(
        "pergunta_sugerida",
        None
    )

    pergunta = pergunta or pergunta_sugerida

    if pergunta:

        with st.chat_message("user"):

            st.write(pergunta)

        with st.chat_message(
            "assistant",
            avatar="🚦"
        ):

            with st.spinner(
                "Consultando a legislação..."
            ):

                try:

                    resultado = perguntar(
                        pergunta,
                        st.session_state["historico"]
                    )

                except Exception as e:

                    resultado = {
                        "erro": f"Erro ao consultar a IA: {e}"
                    }

            exibir_resposta(resultado)

        st.session_state["historico"].append(
            (pergunta, resultado)
        )

        # ARMAZENAMENTO DAS METRICAS

        metricas = resultado.get("monitoramento")

        if metricas:

            registro = dict(metricas)

            registro["pergunta"] = pergunta

            st.session_state["monitoramento"].append(
                registro
            )


# ABA DE QUESTOES

if pagina == "Questões de estudo":

    col1, col2, col3 = st.columns(3)

    acertos = st.session_state["acertos"]
    tentativas = st.session_state["tentativas"]

    aproveitamento = (
        acertos / tentativas * 100
        if tentativas else 0
    )

    col1.metric("Acertos", acertos)

    col2.metric("Tentativas", tentativas)

    col3.metric(
        "Aproveitamento",
        f"{aproveitamento:.0f}%"
    )

    st.markdown("---")

    tema = st.text_input(
        "Tema (opcional):",
        placeholder=(
            "Ex: estacionamento, velocidade, álcool"
        ),
        key="tema_questao"
    )

    if st.button(
        "🎲 Gerar questão",
        type="primary"
    ):

        with st.spinner("Gerando questão..."):

            try:

                st.session_state["questao"] = gerar_questao(
                    tema.strip() or None
                )

                st.session_state["questao_num"] += 1
                st.session_state["respondida"] = False

            except Exception as e:

                st.error(
                    f"Erro ao gerar questão: {e}"
                )

                st.session_state["questao"] = None

    questao = st.session_state.get("questao")

    if questao:

        if questao.get("erro"):

            st.error(questao["erro"])

        else:

            with st.container(border=True):

                st.markdown(
                    f"**{questao['pergunta']}**"
                )

                escolha = st.radio(
                    "Escolha uma alternativa:",
                    options=list(
                        questao["alternativas"].keys()
                    ),
                    format_func=lambda k: (
                        f"{k}) "
                        f"{questao['alternativas'][k]}"
                    ),
                    index=None,
                    disabled=st.session_state.get(
                        "respondida",
                        False
                    ),
                    key=(
                        f"escolha_"
                        f"{st.session_state['questao_num']}"
                    )
                )

                if st.button(
                    "Confirmar resposta",
                    disabled=st.session_state.get(
                        "respondida",
                        False
                    )
                ):

                    if escolha is None:

                        st.warning(
                            "Escolha uma alternativa."
                        )

                    else:

                        st.session_state["tentativas"] += 1

                        st.session_state[
                            "ultima_escolha"
                        ] = escolha

                        if escolha == questao["resposta_correta"]:

                            st.session_state["acertos"] += 1

                        st.session_state[
                            "respondida"
                        ] = True

                        st.rerun()

                if st.session_state.get("respondida"):

                    if (
                        st.session_state.get("ultima_escolha")
                        == questao["resposta_correta"]
                    ):

                        st.success("✅ Resposta correta!")

                    else:

                        st.error(
                            "Resposta incorreta. "
                            "A alternativa correta é "
                            f"{questao['resposta_correta']}."
                        )

                    st.write(
                        questao.get("explicacao", "")
                    )

                    st.caption(
                        f"📄 Fonte: "
                        f"{questao.get('documento')} — "
                        f"{questao.get('artigo')}"
                    )


# ABA DE MONITORAMENTO

if pagina == "Monitoramento":

    st.subheader("Monitoramento da inteligência artificial")

    st.caption(
        "Indicadores de consumo, desempenho "
        "e funcionamento do ViaCerta IA."
    )

    registros = st.session_state["monitoramento"]

    total_consultas = len(registros)

    if not registros:

        st.info(
            "Realize uma consulta na aba Tirar dúvida "
            "para visualizar os indicadores."
        )

    else:

        # CALCULO DOS INDICADORES

        tokens_entrada = sum(
            r.get("tokens_entrada", 0)
            for r in registros
        )

        tokens_saida = sum(
            r.get("tokens_saida", 0)
            for r in registros
        )

        tokens_total = sum(
            r.get("tokens_total", 0)
            for r in registros
        )

        chamadas_api = sum(
            r.get("chamadas_api", 0)
            for r in registros
        )

        chamadas_ferramentas = sum(
            r.get("chamadas_ferramentas", 0)
            for r in registros
        )

        buscas_complementares = sum(
            r.get("buscas_complementares", 0)
            for r in registros
        )

        tempo_medio = sum(
            r.get("tempo_resposta", 0)
            for r in registros
        ) / total_consultas

        sucessos = sum(
            r.get("status") == "sucesso"
            for r in registros
        )

        erros = sum(
            r.get("status") == "erro"
            for r in registros
        )

        sem_fundamentacao = sum(
            r.get("status") == "sem fundamentação"
            for r in registros
        )

        bloqueios = sum(r.get("status") in ("bloqueado", "bloqueado_saida") for r in registros)
        taxa_sucesso = ((sucessos + bloqueios) / total_consultas * 100)

        # INDICADORES PRINCIPAIS

        st.markdown("### Visão geral")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Consultas realizadas",
            total_consultas
        )

        col2.metric(
            "Tokens registrados",
            formatar_numero(tokens_total)
        )

        col3.metric(
            "Tempo médio",
            f"{formatar_decimal(tempo_medio)} s"
        )

        col4.metric(
            "Sucesso operacional",
            f"{taxa_sucesso:.1f}%"
        )

        st.markdown("---")

        # CONSUMO DE TOKENS

        st.markdown("### Consumo de tokens")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Input Tokens",
            formatar_numero(tokens_entrada)
        )

        col2.metric(
            "Output Tokens",
            formatar_numero(tokens_saida)
        )

        col3.metric(
            "Média por consulta",
            formatar_numero(
                round(tokens_total / total_consultas)
            )
        )

        if not all(
            r.get("tokens_completos", False)
            for r in registros
        ):

            st.warning(
                "Algumas consultas possuem dados "
                "incompletos de consumo de tokens."
            )

        st.bar_chart({
            "Tokens de entrada": [
                r.get("tokens_entrada", 0)
                for r in registros
            ],
            "Tokens de saída": [
                r.get("tokens_saida", 0)
                for r in registros
            ]
        })

        st.markdown("---")

        # FUNCTION CALLING E RAG

        st.markdown("### Function Calling e RAG")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Chamadas à API",
            chamadas_api
        )

        col2.metric(
            "Chamadas de ferramentas",
            chamadas_ferramentas
        )

        col3.metric(
            "Buscas complementares",
            buscas_complementares
        )

        st.markdown("---")

        # LATENCIA

        st.markdown("### Tempo de resposta")

        st.line_chart({
            "Tempo em segundos": [
                r.get("tempo_resposta", 0)
                for r in registros
            ]
        })

        st.markdown("---")

        # ESTABILIDADE

        st.markdown("### Segurança e Guardrails")
        g1, g2, g3 = st.columns(3)
        g1.metric("Entradas bloqueadas", sum(r.get("status")=="bloqueado" for r in registros))
        g2.metric("Saídas bloqueadas", sum(r.get("status")=="bloqueado_saida" for r in registros))
        g3.metric("Alertas legislativos", sum(r.get("alertas_guardrail", 0) or 0 for r in registros))
        st.caption("Indicadores de proteção e validação das respostas da IA.")
        st.divider()

        st.markdown("### Estabilidade operacional")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Consultas com sucesso",
            sucessos
        )

        col2.metric(
            "Erros técnicos",
            erros
        )

        col3.metric(
            "Sem fundamentação",
            sem_fundamentacao
        )

        st.caption(
            "Sucesso operacional não representa "
            "uma validação da precisão jurídica."
        )

        st.markdown("---")

        # HISTORICO DETALHADO

        st.markdown("### Histórico de consultas")

        tabela = []

        for indice, r in enumerate(
            registros,
            start=1
        ):

            tabela.append({
                "Consulta": indice,
                "Data e hora": r.get("data_hora"),
                "Pergunta": r.get("pergunta"),
                "Input Tokens": r.get("tokens_entrada", 0),
                "Output Tokens": r.get("tokens_saida", 0),
                "Total Tokens": r.get("tokens_total", 0),
                "Tempo (s)": r.get("tempo_resposta", 0),
                "API": r.get("chamadas_api", 0),
                "Tools": r.get("chamadas_ferramentas", 0),
                "Fontes consultadas": r.get(
                    "fontes_consultadas", 0
                ),
                "Fontes citadas": r.get("fontes_citadas", 0),
                "Memória": r.get("interacoes_memoria", 0),
                "Status": r.get("status")
            })

        st.dataframe(
            tabela,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")

        st.caption(
            "Os indicadores são armazenados durante "
            "a sessão atual do navegador."
        )

        if st.button(
            "Limpar indicadores",
            key="limpar_monitoramento"
        ):

            st.session_state["monitoramento"] = []

            st.rerun()


if pagina == "Sobre o projeto":
    st.subheader("Sobre o ViaCerta IA")
    st.write("Assistente inteligente de educação e legislação de trânsito.")
    st.metric("Registros legislativos indexados", 391)
    with st.expander("Tecnologias e arquitetura"):
        st.write("Gemini, Python, Streamlit, ChromaDB, TF-IDF, RAG, Function Calling e Few-shot Prompting.")
    with st.expander("Segurança e monitoramento"):
        st.write("Guardrails, memória conversacional e observabilidade.")
