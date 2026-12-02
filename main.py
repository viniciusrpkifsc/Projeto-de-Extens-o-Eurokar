#!/usr/bin/env python3
"""
Sistema de Gestão de Estoque e Controle de Notas - Oficina Mecânica Eurokar
Ponto de entrada da aplicação
"""

import sys
import os

# Adiciona o diretório raiz ao path para imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_session
from ui.main_window import MainWindow

def main():
    """Inicializa o banco de dados e abre a janela principal"""
    print("Iniciando Sistema Eurokar...")

    # Inicializa o banco de dados
    init_db()
    print("Banco de dados inicializado com sucesso!")

    # Cria e executa a janela principal
    app = MainWindow()
    app.run()

if __name__ == "__main__":
    main()