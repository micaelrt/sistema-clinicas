from view.tela_abstrata import TelaAbstrata


class TelaClinica(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self._mostra_menu("CLÍNICAS", {
            1: "Incluir clínica",
            2: "Alterar clínica",
            3: "Excluir clínica",
            4: "Listar clínicas",
            5: "Vincular profissional à clínica",
            6: "Desvincular profissional da clínica",
            0: "Voltar",
        })

    def pega_dados_clinica(self, dados_atuais: dict = None) -> dict:
        return self._formulario("Dados da clínica", [
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("descricao", "Descrição (opcional)", "texto_opcional"),
            ("hora_abertura", "Hora de abertura (HH:MM)", "hora"),
            ("hora_fechamento", "Hora de fechamento (HH:MM)", "hora"),
        ], dados_atuais)

    def seleciona_clinica(self, opcoes: list) -> str:
        return self._seleciona("Selecionar clínica", "Clínica", opcoes, "Nenhuma clínica cadastrada.")

    def seleciona_profissional(self, opcoes: list, mensagem_vazia: str) -> str:
        return self._seleciona("Selecionar profissional", "Profissional", opcoes, mensagem_vazia)

    def mostra_clinicas(self, clinicas: list):
        linhas = [[dados["nome"], dados["cidade"], dados["descricao"] or "-",
                   f"{dados['hora_abertura'].strftime('%H:%M')} às {dados['hora_fechamento'].strftime('%H:%M')}",
                   "; ".join(dados["profissionais"]) or "nenhum vinculado"] for dados in clinicas]
        self._mostra_tabela("Clínicas",
                            ["Nome", "Cidade", "Descrição", "Funcionamento", "Profissionais"], linhas)
