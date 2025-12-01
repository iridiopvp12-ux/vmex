import logging
from pathlib import Path
from typing import Dict, Any

# Herda do Comércio para reaproveitar a lógica de processamento (que é igual por enquanto)
from app.fiscal.sectors.comercio_geral import SetorComercioGeral
from app.fiscal.reports.report_generator import gerar_relatorio_excel

# Importa a lógica de apuração ESPECÍFICA do Moveleiro
from app.fiscal.reports.apuracao_moveleiro import preencher_template_moveleiro

class SetorMoveleiro(SetorComercioGeral):
    """
    Implementação da lógica fiscal para o setor de Indústria Moveleira.
    Herda o processamento do Comércio, mas usa um template de apuração diferente.
    """

    def gerar_relatorios(self, dataframes, caminho_saida, template_apuracao_path=None):
        logging.info(f">>> [Setor: Moveleiro] Gerando Excel em: {caminho_saida}")
        
        # 1. Gera o Relatório Principal (Analítico) - Igual ao comércio
        gerar_relatorio_excel(
            caminho_saida,
            dataframes['recon'],
            dataframes['itens'],
            dataframes['aliquota'],
            dataframes['totalizadores_ent'],
            dataframes['totalizadores_sai'],
            dataframes['cte']
        )

        # 2. Preenche o Template de Apuração (ESPECÍFICO MOVELEIRO)
        if template_apuracao_path:
            logging.info(">>> Preenchendo Template de Apuração (Moveleiro)...")
            preencher_template_moveleiro(
                template_apuracao_path,
                dataframes['totalizadores_ent'],
                dataframes['totalizadores_sai']
            )