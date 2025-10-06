try:
    ERRO_INTERNO = 'Erro interno'
    ERRO_AMBIENTE = 'Erro de ambiente'
    ERRO_ARQUIVO_ENTRADA = 'Erro no arquivo de entrada'
    ERRO_ARQUIVO_SAIDA = 'Erro no arquivo de saída'
    ERRO_GENERICO = 'Erro genérico'

    try:
        from pathlib import Path
        import pandas as pd
        import webbrowser
    except:
        raise FileNotFoundError(
            (
                f'{ERRO_AMBIENTE}: Não foi possível importar as '
                'libs externas. Revise Se o Python está corretamente '
                'instalado, configurado no Path do sistema e com as '
                'libs instaladas ou apague manualmente a pasta venv e '
                'execute novamente o script.'
            )
        )

    diretorio_dados = Path('.') / 'dados'
    if not diretorio_dados.exists():
        raise FileNotFoundError(
            f'{ERRO_ARQUIVO_ENTRADA}: Não existe uma pasta chamada "dados".'
        )

    lista_arquivo_csv = list(Path.glob(diretorio_dados, '**/*.csv'))

    if not lista_arquivo_csv:
        raise FileNotFoundError(
            f'{ERRO_ARQUIVO_ENTRADA}: Não existe arquivo csv a ser consumido.'
        )

    # Configura o pandas para mostrar todas as linhas e colunas
    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_columns", None)

    arquivo_csv = lista_arquivo_csv[0]
    arquivo_html = diretorio_dados / f"{arquivo_csv.stem}.html"

    # abrindo o arquivo CSV
    df_lancamento_horas = pd.read_csv(arquivo_csv)

    # Preenchendo a coluna 'horas' com 0 onde for nulo 
    df_lancamento_horas['Horas'] = df_lancamento_horas['Horas'].fillna(0)

    # filtrando a coluna 'horas'
    df_lancamento_horas = df_lancamento_horas[
        ~(df_lancamento_horas['Horas'] == 8)
    ]

    # Convertendo 'Horas' para numérico, substituindo vírgula por ponto
    df_lancamento_horas['Horas'] = df_lancamento_horas['Horas'] \
        .str.replace(',', '.') \
        .astype(float)

    df_lancamento_horas.drop(
        ['Created By', 'Natureza Atividade',],
        axis=1,
        inplace=True,
    )

    # Criar coluna auxiliar para ordenar
    df_lancamento_horas['Data_Ordenacao'] = pd.to_datetime(
        df_lancamento_horas['Data Atividade'], format='%d/%m/%Y'
    )

    df_agrupado = (
        df_lancamento_horas
        .groupby("Data Atividade", as_index=False)
        .agg({
            "Horas": "sum",
            "Projeto": lambda x: "; ".join(set(x)),
            "Demanda": lambda x: "; ".join(set(x)),
            "Descrição Atividade": lambda x: "; ".join(set(x)),
            "Profissional": lambda x: "; ".join(set(x)),
            "ID": lambda x: ", ".join(map(str, x)),
            "Data_Ordenacao": "first"  # inclui a coluna auxiliar para ordenar
        })
    )

    # Agora ordena corretamente
    df_agrupado = df_agrupado.sort_values("Data_Ordenacao")

    # Remove a coluna auxiliar
    df_agrupado = df_agrupado.drop(columns=["Data_Ordenacao"])

    df_agrupado["Horas"] = df_agrupado["Horas"].round(2)

    try:
        styled = (
            df_agrupado.style
            .set_caption("Lançamento de Horas")
            .format({"Horas": "{:.2f}"})
            .background_gradient(cmap="Blues", subset=["Horas"])
            .set_table_styles([
                {"selector": "body", "props": [
                    ("background-color", "#444")
                ]},
                {"selector": "caption", "props": [
                    ("caption-side", "top"),
                    ("font-size", "18px"),
                    ("font-weight", "bold"),
                    ("margin-bottom", "10px")
                ]},
                {"selector": "th", "props": [
                    ("background-color", "#444"),
                    ("color", "#eee"),
                    ("font-size", "14px"),
                    ("padding", "8px"),
                    ("border", "1px solid #555")
                ]},
                {"selector": "td", "props": [
                    ("padding", "6px"),
                    ("text-align", "center"),
                    ("border", "1px solid #555"),
                ]}
            ])
            .set_properties(**{"font-family": "Arial, sans-serif"})
        )

        styled.to_html(arquivo_html, encoding='utf-8')
    except:
        raise ProcessLookupError(
            f'{ERRO_ARQUIVO_SAIDA}: Não foi possível converter a tabela de ' \
            'resultado para o arquivo HTML de exportação.'
        )

    try:
        webbrowser.open(url=arquivo_html, new=1)
    except:
        raise ProcessLookupError(
            f'{ERRO_ARQUIVO_SAIDA}: Não foi possível abrir o arquivo HTML ' \
            'de exportação.'
        )
except Exception as erro:
    if any(ERRO_AMBIENTE in str(e) for e in erro.args):
        mensagem_erro = f'Revise se o ambiente Python + libs está ' \
            'corretamente configurado. \n\n {erro}'
    elif any(ERRO_INTERNO in str(e) for e in erro.args):
        mensagem_erro = f'Revise se o arquivo csv está no padrão. \n\n {erro}'
    elif any(ERRO_ARQUIVO_ENTRADA in str(e) for e in erro.args):
        mensagem_erro = f'Revise se o arquivo csv existe e está no padrão. \n\n {erro}'
    elif any(ERRO_ARQUIVO_SAIDA in str(e) for e in erro.args):
        mensagem_erro = f'Verifique se o arquivo não está sendo usado ' \
            'por outro programa e caso sim, feche-o. \n\n {erro}'
    else:
        mensagem_erro = f'{ERRO_GENERICO}: \n\n {erro}'

    print(mensagem_erro)
    input("\n Pressione Enter para sair...")
