from abc import ABC, abstractmethod
from datetime import date, time, datetime

import FreeSimpleGUI as sg

sg.theme("LightBlue2")
sg.set_options(font=("Segoe UI", 11))


class TelaAbstrata(ABC):
    TITULO_SISTEMA = "Sistema de Clínicas"
    FONTE_TITULO = ("Segoe UI", 15, "bold")

    def __init__(self):
        self.__janela = None

    @abstractmethod
    def tela_opcoes(self) -> int:
        pass

    # ------------------------------------------------------------------
    # Ciclo de vida da janela: abrir, ler um evento e fechar.
    # ------------------------------------------------------------------
    def _abre_janela(self, titulo: str, layout: list):
        self.__janela = sg.Window(f"{TelaAbstrata.TITULO_SISTEMA} - {titulo}", layout, finalize=True)

    def _le_janela(self) -> tuple:
        return self.__janela.read()

    def _fecha_janela(self):
        if self.__janela is not None:
            self.__janela.close()
            self.__janela = None

    # ------------------------------------------------------------------
    # Componentes reutilizados por todas as telas.
    # ------------------------------------------------------------------
    def _mostra_menu(self, titulo: str, opcoes: dict) -> int:
        # Um botão por opção; fechar a janela equivale à opção 0 (Voltar/Sair).
        layout = [[sg.Text(titulo, font=TelaAbstrata.FONTE_TITULO)]]
        for numero, descricao in opcoes.items():
            layout.append([sg.Button(descricao, key=("opcao", numero), size=(42, 1))])
        self._abre_janela(titulo, layout)
        evento, _ = self._le_janela()
        self._fecha_janela()
        if evento == sg.WIN_CLOSED:
            return 0
        return evento[1]

    def _formulario(self, titulo: str, campos: list, valores_iniciais: dict = None,
                    cabecalho: str = None) -> dict:
        """Abre um formulário e devolve um dicionário com os valores já convertidos
        (date, time, float...), ou None se o usuário cancelar.

        Cada campo é uma tupla (chave, rótulo, tipo) ou (chave, rótulo, "combo", opções),
        onde opções é uma lista de pares (valor devolvido, texto exibido).
        Tipos: texto, texto_opcional, cpf, cartao, data, hora, valor e combo.
        """
        valores_iniciais = valores_iniciais or {}
        layout = [[sg.Text(titulo, font=TelaAbstrata.FONTE_TITULO)]]
        if cabecalho:
            layout.append([sg.Text(cabecalho)])
        for campo in campos:
            chave, rotulo, tipo = campo[:3]
            inicial = valores_iniciais.get(chave)
            if tipo == "combo":
                opcoes = campo[3]
                padrao = next((texto for valor, texto in opcoes if valor == inicial), "")
                elemento = sg.Combo([texto for _, texto in opcoes], default_value=padrao,
                                    readonly=True, size=(45, 1), key=chave)
            else:
                elemento = sg.Input(self.__formata(inicial), size=(47, 1), key=chave)
            layout.append([sg.Text(f"{rotulo}:", size=(32, 1)), elemento])
        layout.append([sg.Button("Confirmar", bind_return_key=True), sg.Button("Cancelar")])

        self._abre_janela(titulo, layout)
        while True:
            evento, valores = self._le_janela()
            if evento in (sg.WIN_CLOSED, "Cancelar"):
                self._fecha_janela()
                return None
            try:
                dados = {campo[0]: self.__converte(campo, valores[campo[0]]) for campo in campos}
            except ValueError as erro:
                # Mantém a janela aberta para o usuário corrigir o campo.
                self.mostra_mensagem(str(erro))
                continue
            self._fecha_janela()
            return dados

    def _seleciona(self, titulo: str, rotulo: str, opcoes: list, mensagem_vazia: str,
                   valor_inicial=None, cabecalho: str = None):
        # Devolve o valor da opção escolhida (ex.: CPF, nome, código) ou None.
        if not opcoes:
            self.mostra_mensagem(mensagem_vazia)
            return None
        if valor_inicial is None:
            valor_inicial = opcoes[0][0]
        dados = self._formulario(titulo, [("selecionado", rotulo, "combo", opcoes)],
                                 {"selecionado": valor_inicial}, cabecalho)
        return None if dados is None else dados["selecionado"]

    def _mostra_tabelas(self, titulo: str, tabelas: list):
        # tabelas: lista de (subtítulo ou None, cabeçalhos, linhas).
        layout = [[sg.Text(titulo, font=TelaAbstrata.FONTE_TITULO)]]
        for subtitulo, cabecalhos, linhas in tabelas:
            if subtitulo:
                layout.append([sg.Text(subtitulo, font=("Segoe UI", 12, "bold"))])
            layout.append([sg.Table(values=[[str(celula) for celula in linha] for linha in linhas],
                                    headings=cabecalhos, auto_size_columns=True,
                                    num_rows=min(max(len(linhas), 3), 15),
                                    justification="left", expand_x=True)])
        layout.append([sg.Button("Fechar", bind_return_key=True)])
        self._abre_janela(titulo, layout)
        self._le_janela()
        self._fecha_janela()

    def _mostra_tabela(self, titulo: str, cabecalhos: list, linhas: list):
        self._mostra_tabelas(titulo, [(None, cabecalhos, linhas)])

    def _mostra_texto(self, titulo: str, linhas: list):
        layout = [[sg.Text(titulo, font=TelaAbstrata.FONTE_TITULO)],
                  [sg.Multiline("\n".join(linhas), size=(90, 20), disabled=True)],
                  [sg.Button("Fechar", bind_return_key=True)]]
        self._abre_janela(titulo, layout)
        self._le_janela()
        self._fecha_janela()

    def mostra_mensagem(self, mensagem: str):
        sg.popup(mensagem, title=TelaAbstrata.TITULO_SISTEMA)

    def confirma(self, mensagem: str) -> bool:
        layout = [[sg.Text(mensagem)], [sg.Button("Sim"), sg.Button("Não")]]
        self._abre_janela("Confirmação", layout)
        evento, _ = self._le_janela()
        self._fecha_janela()
        return evento == "Sim"

    # ------------------------------------------------------------------
    # Conversão e formatação dos campos de texto.
    # ------------------------------------------------------------------
    def __formata(self, valor) -> str:
        if valor is None:
            return ""
        if isinstance(valor, date):
            return valor.strftime("%d/%m/%Y")
        if isinstance(valor, time):
            return valor.strftime("%H:%M")
        if isinstance(valor, float):
            return f"{valor:.2f}".replace(".", ",")
        return str(valor)

    def __converte(self, campo: tuple, texto: str):
        rotulo, tipo = campo[1], campo[2]
        texto = (texto or "").strip()
        if tipo == "texto_opcional":
            return texto
        if not texto:
            raise ValueError(f"O campo \"{rotulo}\" é obrigatório.")
        if tipo == "texto":
            return texto
        if tipo == "combo":
            return {descricao: valor for valor, descricao in campo[3]}[texto]
        if tipo in ("cpf", "cartao"):
            digitos = "".join(caractere for caractere in texto if caractere.isdigit())
            if tipo == "cpf" and len(digitos) != 11:
                raise ValueError(f"\"{rotulo}\": digite os 11 dígitos do CPF.")
            if tipo == "cartao" and not 13 <= len(digitos) <= 19:
                raise ValueError(f"\"{rotulo}\": o cartão deve ter entre 13 e 19 dígitos.")
            return digitos
        if tipo == "data":
            try:
                return datetime.strptime(texto, "%d/%m/%Y").date()
            except ValueError:
                raise ValueError(f"\"{rotulo}\": data inválida. Use o formato DD/MM/AAAA.")
        if tipo == "hora":
            try:
                return datetime.strptime(texto, "%H:%M").time()
            except ValueError:
                raise ValueError(f"\"{rotulo}\": hora inválida. Use o formato HH:MM.")
        if tipo == "valor":
            try:
                valor = float(texto.replace(",", "."))
            except ValueError:
                raise ValueError(f"\"{rotulo}\": digite um número (ex.: 150,00).")
            if valor < 0:
                raise ValueError(f"\"{rotulo}\": o valor não pode ser negativo.")
            return valor
        raise ValueError(f"Tipo de campo desconhecido: {tipo}")
