import logging
import shutil
import pandas as pd
import numpy as np
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from typing import List, Optional

# ==============================================================================
# 1. FUNÇÕES AUXILIARES E ESTILO (Reutilizáveis ou Específicas)
# ==============================================================================

def _limpar_cfop_excel(valor_celula) -> List[str]:
    if not valor_celula: return []
    s = str(valor_celula).replace(' ', '').strip()
    partes = s.split('/')
    return [p for p in partes if p.isdigit()]

def _normalizar_aliquota(valor_celula) -> float:
    if valor_celula is None: return 0.0
    try:
        val = float(valor_celula)
        if 0 < val < 1: return round(val * 100, 2)
        return val
    except (ValueError, TypeError): return 0.0

def _escrever_seguro(ws: Worksheet, linha: int, coluna: int, valor: float):
    # Lógica simplificada de escrita segura (sem considerar merge complexo por enquanto)
    cell = ws.cell(row=linha, column=coluna)
    cell.value = valor
    return cell

def _aplicar_estilo_tabela(ws, linha, col_inicial, col_final, is_header=False, cor_header="4F81BD"):
    thin = Side(border_style="thin", color="000000")
    borda = Border(top=thin, left=thin, right=thin, bottom=thin)
    for c in range(col_inicial, col_final + 1):
        cell = ws.cell(row=linha, column=c)
        cell.border = borda
        if is_header:
            cell.fill = PatternFill(start_color=cor_header, end_color=cor_header, fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        else:
            if c == col_final: cell.alignment = Alignment(horizontal="left")
            else: 
                cell.alignment = Alignment(horizontal="right")
                cell.number_format = '#,##0.00'

# ==============================================================================
# 2. LÓGICA ESPECÍFICA DO MOVELEIRO
# ==============================================================================

def preencher_quadro_entradas_moveleiro(ws: Worksheet, df_totalizadores: pd.DataFrame):
    logging.info("Iniciando preenchimento ENTRADAS (Moveleiro)...")
    # AQUI VAI A LÓGICA ESPECÍFICA DO MOVELEIRO
    # Exemplo: Ler linhas e colunas de um jeito diferente do comércio
    
    # Placeholder: Apenas para teste, vamos escrever um total na célula A1
    if not df_totalizadores.empty:
        total = df_totalizadores['Total Operação'].sum()
        ws['A1'] = "TOTAL MOVELEIRO (TESTE)"
        ws['B1'] = total
        logging.info(f"Escreveu total moveleiro: {total}")

def preencher_quadro_saidas_moveleiro(ws: Worksheet, df_saidas: pd.DataFrame):
    logging.info("Iniciando preenchimento SAÍDAS (Moveleiro)...")
    # AQUI VAI A LÓGICA ESPECÍFICA DO MOVELEIRO

# ==============================================================================
# 3. PRINCIPAL (PONTO DE ENTRADA)
# ==============================================================================

def preencher_template_moveleiro(template_path: Path, df_entradas: pd.DataFrame, df_saidas: pd.DataFrame = None) -> str:
    logging.info(f"Processando arquivo base (Moveleiro): {template_path}")
    
    if (df_entradas is None or df_entradas.empty) and (df_saidas is None or df_saidas.empty):
        return str(template_path)

    try:
        path_origem = Path(template_path)
        pasta = path_origem.parent
        novo_nome = f"{path_origem.stem}_PREENCHIDA_MOVELEIRO{path_origem.suffix}"
        path_destino = pasta / novo_nome
        
        shutil.copy(path_origem, path_destino)
        wb = load_workbook(path_destino)
        
        # Adapte o nome da aba conforme o template do moveleiro
        ws = wb["Apuracao"] if "Apuracao" in wb.sheetnames else wb.active
        
        if df_entradas is not None and not df_entradas.empty:
            preencher_quadro_entradas_moveleiro(ws, df_entradas)
            
        if df_saidas is not None and not df_saidas.empty:
            preencher_quadro_saidas_moveleiro(ws, df_saidas)
        
        wb.save(path_destino)
        logging.info(f"Sucesso! Arquivo Moveleiro gerado: {path_destino}")
        return str(path_destino)

    except Exception as e:
        logging.error(f"Erro fatal no preenchimento Moveleiro: {e}")
        raise e