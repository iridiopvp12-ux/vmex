import logging
import time
import pandas as pd
import FreeSimpleGUI as sg
from pathlib import Path
from typing import List, Optional

# Importações de Infraestrutura (Parsers)
from app.fiscal.extractors.sped_parser import extrair_dados_sped
from app.fiscal.extractors.xml_parser import processar_pasta_xml
from app.fiscal.extractors.rules_parser import ler_regras_acumuladores

# Importações dos Setores (Strategy)
# AQUI ESTÁ A DIFERENÇA: Importamos e usamos as duas classes
from app.fiscal.sectors.comercio_geral import SetorComercioGeral
from app.fiscal.reports.moveleiro import SetorMoveleiro

# --- LOGGING SETUP (Necessário para a UI) ---
class MultilineHandler(logging.Handler):
    def __init__(self, multiline_element: sg.Multiline):
        super().__init__()
        self.multiline = multiline_element
    def emit(self, record):
        msg = self.format(record)
        try:
            if self.multiline and self.multiline.Widget:
                self.multiline.update(f'{msg}\n', append=True)
        except: pass

def setup_logging(base_path: Path, multiline_element=None, username=None):
    from app.logging_config import setup_logging as core_setup
    return core_setup(str(base_path), "INFO", username) 

# --- FUNÇÃO ORQUESTRADORA ---
def executar_analise_completa(
    caminho_sped: Path, pasta_xmls: Path, caminho_regras: Path, window: sg.Window, username: str,
    cfop_sem_credito_icms: List[str], cfop_sem_credito_ipi: List[str], tolerancia_valor: float,
    caminho_regras_detalhadas: Optional[Path] = None,
    template_apuracao_path: Optional[Path] = None,
    tipo_setor: str = 'Comercio' # Parâmetro recebido da UI
) -> None:
    
    try:
        logging.info(f"Análise iniciada. Usuário: {username}. Setor: {tipo_setor}")
        
        # 1. Extração de Dados (Comum a todos)
        logging.info("1. Extraindo dados do SPED...")
        # Nota: extrair_dados_sped retorna: df_sped, df_sped_itens, df_sped_analitico, df_sped_cte
        df_sped, df_sped_itens, df_sped_analitico, df_sped_cte = extrair_dados_sped(caminho_sped)
        
        logging.info("2. Processando XMLs...")
        # Nota: processar_pasta_xml retorna: df_totais, df_itens, df_cte_xml
        df_xml_totais, df_xml_itens, df_xml_cte = processar_pasta_xml(pasta_xmls, window)
        
        logging.info("3. Lendo Regras...")
        df_regras = ler_regras_acumuladores(caminho_regras)
        regras_map = df_regras.set_index(['CNPJ_CPF', 'CFOP'])['ACUMULADOR'].to_dict()

        # 4. Configuração do Setor
        configs_setor = {
            'cfop_sem_credito_icms': cfop_sem_credito_icms,
            'cfop_sem_credito_ipi': cfop_sem_credito_ipi,
            'tolerancia': tolerancia_valor,
            'regras_detalhadas_path': caminho_regras_detalhadas
        }

        # 5. Seleção da Estratégia (Setor)
        # AQUI MUDOU: Se for Moveleiro, usa a classe Moveleiro
        if tipo_setor == 'Moveleiro':
            logging.info(">>> Ativando Módulo: INDÚSTRIA MOVELEIRA")
            setor = SetorMoveleiro(configs_setor) 
        else:
            logging.info(">>> Ativando Módulo: COMÉRCIO GERAL")
            setor = SetorComercioGeral(configs_setor)

        # 6. Processamento (Strategy)
        logging.info("Executando regras de negócio do setor...")
        resultados = setor.processar_analise(
            df_sped, df_sped_itens, df_xml_totais, df_xml_itens, 
            df_sped_cte, df_xml_cte, regras_map, df_sped_analitico
        )

        # 7. Geração de Relatórios (Strategy)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        caminho_saida = caminho_sped.parent / f'Relatorio_{tipo_setor}_{timestamp}.xlsx'
        
        setor.gerar_relatorios(resultados, caminho_saida, template_apuracao_path)

        logging.info("Processo concluído com sucesso.")
        
        # Tenta contar problemas para o resumo (se houver coluna STATUS_GERAL)
        total_problemas = 0
        if 'recon' in resultados and 'STATUS_GERAL' in resultados['recon'].columns:
             total_problemas = resultados['recon']['STATUS_GERAL'].apply(lambda x: x != 'OK' and x != 'N/A').sum()

        window.write_event_value('-THREAD_DONE-', (caminho_saida, total_problemas))

    except Exception as e:
        logging.exception("Erro crítico na análise.")
        window.write_event_value('-THREAD_ERROR-', f"Erro: {e}")