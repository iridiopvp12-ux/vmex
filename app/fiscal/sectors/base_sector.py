# app/fiscal/sectors/base_sector.py
from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd
from typing import Dict, Any

class SetorFiscal(ABC):
    """Classe base que define o contrato para qualquer setor fiscal."""

    def __init__(self, configs: Dict[str, Any]):
        self.configs = configs

    @abstractmethod
    def processar_analise(self, 
                          df_sped: pd.DataFrame, 
                          df_sped_itens: pd.DataFrame,
                          df_xml_totais: pd.DataFrame, 
                          df_xml_itens: pd.DataFrame,
                          df_cte_sped: pd.DataFrame,
                          df_xml_cte: pd.DataFrame,
                          regras_map: Dict,
                          df_analitico_combinado: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Lógica principal de cruzamento de dados.
        Deve retornar um dicionário com os DataFrames prontos para o relatório.
        """
        pass

    @abstractmethod
    def gerar_relatorios(self, 
                         dataframes: Dict[str, pd.DataFrame], 
                         caminho_saida: Path,
                         template_apuracao_path: Path = None):
        """
        Gera os arquivos finais (Excel de Conciliação e/ou Template Preenchido).
        """
        pass