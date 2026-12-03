from view.tela_abstrata import TelaAbstrata


class TelaPaciente(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self._mostra_menu("PACIENTES", {
            1: "Incluir paciente",
            2: "Alterar paciente",
            3: "Excluir paciente",
            4: "Listar pacientes",
            0: "Voltar",
        })

    def pega_dados_paciente(self, dados_atuais: dict = None) -> dict:
        # Sem dados_atuais é inclusão (pede o CPF); com dados_atuais é alteração (CPF fixo).
        campos = []
        cabecalho = None
        if dados_atuais is None:
            campos.append(("cpf", "CPF", "cpf"))
        else:
            cabecalho = f"CPF: {dados_atuais['cpf']} (o CPF não pode ser alterado)"
        campos += [
            ("nome", "Nome", "texto"),
            ("celular", "Celular", "texto"),
            ("data_nascimento", "Data de nascimento (DD/MM/AAAA)", "data"),
        ]
        return self._formulario("Dados do paciente", campos, dados_atuais, cabecalho)

    def seleciona_paciente(self, opcoes: list) -> str:
        return self._seleciona("Selecionar paciente", "Paciente", opcoes,
                               "Nenhum paciente cadastrado.")

    def seleciona_responsavel(self, opcoes: list, cpf_atual: str = None) -> str:
        return self._seleciona("Responsável", "Responsável", opcoes,
                               "Paciente menor de idade: cadastre antes um paciente adulto "
                               "para ser o responsável.",
                               cpf_atual, "Paciente menor de 18 anos: escolha um responsável maior de idade.")

    def mostra_pacientes(self, pacientes: list):
        linhas = [[dados["nome"], dados["cpf"], dados["celular"],
                   dados["data_nascimento"].strftime("%d/%m/%Y"), dados["idade"],
                   dados["responsavel"] or "-"] for dados in pacientes]
        self._mostra_tabela("Pacientes",
                            ["Nome", "CPF", "Celular", "Nascimento", "Idade", "Responsável"], linhas)
