"""
mmm_utils.py

Funções reutilizáveis do projeto tsr-mmm-lab. Extraídas dos notebooks
pra não duplicar código entre eles.
"""

import numpy as np
from scipy.signal import lfilter


def apply_adstock(spend: np.ndarray, decay: float) -> np.ndarray:
    """
    Aplica a transformação de adstock (efeito de memória/carryover):
        adstock[t] = spend[t] + decay * adstock[t-1]
    """
    if not (0 <= decay < 1):
        raise ValueError("decay precisa estar entre 0 (inclusive) e 1 (exclusive)")
    return lfilter([1], [1, -decay], spend)


def buscar_melhor_decay(spend: np.ndarray, sales: np.ndarray, decay_grid: np.ndarray) -> list:
    """
    Testa cada taxa de decaimento do grid, aplica adstock, e mede a
    correlação de Pearson resultante com Sales.
    """
    resultados = []
    for decay in decay_grid:
        adstocked = apply_adstock(spend, decay)
        r = np.corrcoef(adstocked, sales)[0, 1]
        resultados.append((decay, r))
    return resultados
