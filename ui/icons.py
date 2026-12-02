"""Carregador de ícones PNG (Phosphor Icons) para o Eurokar"""
import os
import tkinter as tk


class IconManager:
    """Gerencia carregamento e cache de ícones PNG"""

    _instance = None
    _icons = {}
    _icons_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icons")

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # Não carrega quando iniciar - e sim quando precisar  
        pass

    def _carregar_todos(self):
        """Carrega todos os PNGs da pasta icons"""
        if not os.path.exists(self._icons_dir):
            print(f"[IconManager] Pasta de ícones não encontrada: {self._icons_dir}")
            return

        for arquivo in os.listdir(self._icons_dir):
            if arquivo.lower().endswith(".png"):
                nome = os.path.splitext(arquivo)[0]
                caminho = os.path.join(self._icons_dir, arquivo)
                try:
                    self._icons[nome] = tk.PhotoImage(file=caminho)
                except Exception as e:
                    print(f"[IconManager] Erro ao carregar {arquivo}: {e}")

    def get(self, nome: str, tamanho: tuple = None) -> tk.PhotoImage:
        """
        Retorna ícone carregado.
        Se tamanho for passado, retorna versão redimensionada (subsample).
        """
        if nome not in self._icons:
            # Tenta carregar sob demanda
            caminho = os.path.join(self._icons_dir, f"{nome}.png")
            if os.path.exists(caminho):
                try:
                    self._icons[nome] = tk.PhotoImage(file=caminho)
                except Exception as e:
                    print(f"[IconManager] Erro ao carregar {nome}: {e}")
                    return None
            else:
                print(f"[IconManager] Ícone não encontrado: {nome}")
                return None

        icon = self._icons[nome]

        if tamanho and icon.width() > tamanho[0]:
            # Redimensiona usando subsample (apenas redução inteira)
            factor = max(1, icon.width() // tamanho[0])
            return icon.subsample(factor, factor)

        return icon

    def get_or_blank(self, nome: str) -> tk.PhotoImage:
        """Retorna ícone ou um placeholder transparente 16x16"""
        icon = self.get(nome)
        if icon:
            return icon
        # Placeholder transparente
        if "_blank" not in self._icons:
            self._icons["_blank"] = tk.PhotoImage(width=16, height=16)
        return self._icons["_blank"]


# Instância global
icons = IconManager()


def get_icon(nome: str, tamanho: tuple = None) -> tk.PhotoImage:
    """Função helper para pegar ícone"""
    return icons.get(nome, tamanho)


def get_icon_safe(nome: str) -> tk.PhotoImage:
    """Função helper que nunca falha (retorna blank se não achar)"""
    return icons.get_or_blank(nome)