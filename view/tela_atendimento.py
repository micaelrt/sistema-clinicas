from datetime import date

from view.tela_abstrata import TelaAbstrata


class TelaAtendimento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self._mostra_menu("ATENDIMENTOS E PROCEDIMENTOS", {
            1: "Incluir atendimento",
            2: "Alterar atendimento",
            3: "Excluir atendimento",
            4: "Listar atendimentos",
            5: "Incluir procedimento em um atendimento",
            6: "Alterar procedimento",
            7: "Excluir procedimento",
            8: "Listar procedimentos de um atendimento",
            0: "Voltar",
        })

    def pega_dados_atendimento(self, opcoes: dict, dados_atuais: dict = None) -> dict:
        # opcoes: listas de (valor, texto) para clínicas, pacientes, profissionais e tipos.
        return self._formulario("Dados do atendimento", [
            ("nome_clinica", "Clínica", "combo", opcoes["clinicas"]),
            ("cpf_paciente", "Paciente", "combo", opcoes["pacientes"]),
            ("cpf_profissional", "Profissional", "combo", opcoes["profissionais"]),
            ("nome_tipo", "Tipo de atendimento", "combo", opcoes["tipos"]),
            ("data", "Data (DD/MM/AAAA)", "data"),
            ("hora_inicio", "Hora de início (HH:MM)", "hora"),
            ("hora_fim", "Hora de fim (HH:MM)", "hora"),
            ("valor", "Valor do atendimento (R$)", "valor"),
        ], dados_atuais or {"data": date.today()})

    def seleciona_atendimento(self, opcoes: list) -> int:
        return self._seleciona("Selecionar atendimento", "Atendimento", opcoes,
                               "Nenhum atendimento cadastrado.")

    def mostra_atendimentos(self, atendimentos: list):
        linhas = [[f"#{dados['codigo']}", dados["tipo"], dados["data"].strftime("%d/%m/%Y"),
                   f"{dados['hora_inicio'].strftime('%H:%M')} - {dados['hora_fim'].strftime('%H:%M')}",
                   dados["clinica"], dados["paciente"], dados["profissional"],
                   f"R$ {dados['valor']:.2f}", dados["qtd_procedimentos"],
                   f"R$ {dados['valor_total']:.2f}", f"R$ {dados['valor_pago']:.2f}",
                   f"R$ {dados['valor_restante']:.2f}"] for dados in atendimentos]
        self._mostra_tabela("Atendimentos", ["Código", "Tipo", "Data", "Horário", "Clínica", "Paciente",
                                             "Profissional", "Valor", "Proced.", "Total", "Pago",
                                             "Restante"], linhas)

    def pega_dados_procedimento(self, opcoes_profissionais: list, dados_atuais: dict = None) -> dict:
        return self._formulario("Dados do procedimento", [
            ("descricao", "Descrição", "texto"),
            ("custo", "Custo (R$)", "valor"),
            ("cpf_profissional", "Profissional responsável", "combo", opcoes_profissionais),
        ], dados_atuais)

    def seleciona_procedimento(self, opcoes: list) -> int:
        return self._seleciona("Selecionar procedimento", "Procedimento", opcoes,
                               "Esse atendimento não possui procedimentos.")

    def mostra_procedimentos(self, titulo: str, procedimentos: list):
        linhas = [[numero, dados["descricao"], f"R$ {dados['custo']:.2f}", dados["profissional"]]
                  for numero, dados in enumerate(procedimentos, start=1)]
        self._mostra_tabela(titulo, ["Nº", "Descrição", "Custo", "Responsável"], linhas)
