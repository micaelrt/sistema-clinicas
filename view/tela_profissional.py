from view.tela_abstrata import TelaAbstrata


class TelaProfissional(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self._mostra_menu("PROFISSIONAIS DE SAÚDE", {
            1: "Incluir profissional",
            2: "Alterar profissional",
            3: "Excluir profissional",
            4: "Listar profissionais",
            0: "Voltar",
        })

    def pega_dados_profissional(self, dados_atuais: dict = None) -> dict:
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
            ("especialidade", "Especialidade", "texto"),
            ("registro_profissional", "Registro profissional (CRM, COREN...)", "texto"),
        ]
        return self._formulario("Dados do profissional", campos, dados_atuais, cabecalho)

    def seleciona_profissional(self, opcoes: list) -> str:
        return self._seleciona("Selecionar profissional", "Profissional", opcoes,
                               "Nenhum profissional cadastrado.")

    def mostra_profissionais(self, profissionais: list):
        linhas = [[dados["nome"], dados["cpf"], dados["celular"],
                   dados["data_nascimento"].strftime("%d/%m/%Y"), dados["especialidade"],
                   dados["registro_profissional"]] for dados in profissionais]
        self._mostra_tabela("Profissionais de saúde",
                            ["Nome", "CPF", "Celular", "Nascimento", "Especialidade", "Registro"], linhas)
