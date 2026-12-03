from view.tela_abstrata import TelaAbstrata


class TelaTipoAtendimento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self._mostra_menu("TIPOS DE ATENDIMENTO", {
            1: "Incluir tipo",
            2: "Alterar tipo",
            3: "Excluir tipo",
            4: "Listar tipos",
            0: "Voltar",
        })

    def pega_dados_tipo(self, dados_atuais: dict = None) -> dict:
        return self._formulario("Dados do tipo de atendimento", [
            ("nome", "Nome (ex.: Consulta, Exame, Retorno)", "texto"),
            ("descricao", "Descrição (opcional)", "texto_opcional"),
        ], dados_atuais)

    def seleciona_tipo(self, opcoes: list) -> str:
        return self._seleciona("Selecionar tipo de atendimento", "Tipo", opcoes,
                               "Nenhum tipo de atendimento cadastrado.")

    def mostra_tipos(self, tipos: list):
        linhas = [[dados["nome"], dados["descricao"] or "-"] for dados in tipos]
        self._mostra_tabela("Tipos de atendimento", ["Nome", "Descrição"], linhas)
