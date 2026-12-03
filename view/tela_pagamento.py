from datetime import date

from view.tela_abstrata import TelaAbstrata


class TelaPagamento(TelaAbstrata):
    DINHEIRO = 1
    PIX = 2
    CARTAO = 3

    def tela_opcoes(self) -> int:
        return self._mostra_menu("PAGAMENTOS", {
            1: "Incluir pagamento",
            2: "Alterar pagamento",
            3: "Excluir pagamento",
            4: "Listar pagamentos",
            0: "Voltar",
        })

    def seleciona_atendimento(self, opcoes: list) -> int:
        return self._seleciona("Selecionar atendimento", "Atendimento", opcoes,
                               "Nenhum atendimento cadastrado.")

    def seleciona_modalidade(self) -> int:
        # Devolve 1, 2 ou 3; 0 se o usuário cancelar.
        return self._mostra_menu("Modalidade de pagamento", {
            TelaPagamento.DINHEIRO: "Dinheiro",
            TelaPagamento.PIX: "PIX",
            TelaPagamento.CARTAO: "Cartão de crédito",
            0: "Cancelar",
        })

    def pega_dados_pagamento(self, resumo: dict, modalidade: int = None,
                             dados_atuais: dict = None) -> dict:
        # Na inclusão, os campos extras dependem da modalidade; na alteração (modalidade None)
        # só a data e o valor podem mudar.
        campos = [("data", "Data do pagamento (DD/MM/AAAA)", "data"),
                  ("valor_pago", "Valor pago (R$)", "valor")]
        if modalidade == TelaPagamento.PIX:
            campos.append(("cpf_pagador", "CPF do pagador", "cpf"))
        elif modalidade == TelaPagamento.CARTAO:
            campos += [("numero_cartao", "Número do cartão", "cartao"),
                       ("bandeira", "Bandeira", "texto")]
        iniciais = dados_atuais or {"data": date.today(), "valor_pago": resumo["valor_restante"]}
        return self._formulario("Dados do pagamento", campos, iniciais, self.__texto_resumo(resumo))

    def seleciona_pagamento(self, opcoes: list, resumo: dict) -> int:
        return self._seleciona("Selecionar pagamento", "Pagamento", opcoes,
                               "Esse atendimento não possui pagamentos.",
                               cabecalho=self.__texto_resumo(resumo))

    def mostra_pagamentos(self, resumos: list, pagamentos: list):
        linhas_resumo = [[f"#{dados['codigo']}", dados["paciente"], dados["data"].strftime("%d/%m/%Y"),
                          f"R$ {dados['valor_total']:.2f}", f"R$ {dados['valor_pago']:.2f}",
                          f"R$ {dados['valor_restante']:.2f}"] for dados in resumos]
        linhas_pagamentos = [[f"#{dados['codigo_atendimento']}", dados["data"].strftime("%d/%m/%Y"),
                              f"R$ {dados['valor_pago']:.2f}", dados["modalidade"], dados["paciente"]]
                             for dados in pagamentos]
        self._mostra_tabelas("Pagamentos", [
            ("Situação dos atendimentos",
             ["Atendimento", "Paciente", "Data", "Total", "Pago", "Restante"], linhas_resumo),
            ("Pagamentos registrados",
             ["Atendimento", "Data", "Valor", "Modalidade", "Paciente"], linhas_pagamentos),
        ])

    def __texto_resumo(self, resumo: dict) -> str:
        return (f"Atendimento #{resumo['codigo']} | Paciente: {resumo['paciente']} | "
                f"Data: {resumo['data'].strftime('%d/%m/%Y')}\n"
                f"Total: R$ {resumo['valor_total']:.2f} | Pago: R$ {resumo['valor_pago']:.2f} | "
                f"Restante: R$ {resumo['valor_restante']:.2f}")
