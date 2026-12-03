from model.atendimento import Atendimento
from model.pagamento import Pagamento
from model.pagamento_dinheiro import PagamentoDinheiro
from model.pagamento_pix import PagamentoPix
from model.pagamento_cartao import PagamentoCartao
from view.tela_pagamento import TelaPagamento
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.pagamento_fora_do_prazo_exception import PagamentoForaDoPrazoException
from exceptions.valor_excedente_exception import ValorExcedenteException


class ControladorPagamentos:
    def __init__(self, controlador_sistema):
        # Não tem DAO próprio: os pagamentos ficam dentro de cada Atendimento (composição)
        # e são gravados no arquivo de atendimentos pelo ControladorAtendimentos.
        self.__controlador_sistema = controlador_sistema
        self.__tela_pagamento = TelaPagamento()

    def incluir_pagamento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        if atendimento.valor_restante() <= 0:
            self.__tela_pagamento.mostra_mensagem("Esse atendimento já está quitado.")
            return
        modalidade = self.__tela_pagamento.seleciona_modalidade()
        if modalidade == 0:
            return
        dados = self.__tela_pagamento.pega_dados_pagamento(self.__resumo(atendimento), modalidade)
        if dados is None:
            return
        if modalidade == TelaPagamento.DINHEIRO:
            pagamento = PagamentoDinheiro(dados["data"], dados["valor_pago"], atendimento)
        elif modalidade == TelaPagamento.PIX:
            pagamento = PagamentoPix(dados["data"], dados["valor_pago"], atendimento, dados["cpf_pagador"])
        else:
            pagamento = PagamentoCartao(dados["data"], dados["valor_pago"], atendimento,
                                        dados["numero_cartao"], dados["bandeira"])
        atendimento.incluir_pagamento(pagamento)
        self.__salva(atendimento)
        self.__tela_pagamento.mostra_mensagem(
            f"Pagamento registrado. Valor restante: R$ {atendimento.valor_restante():.2f}")

    def alterar_pagamento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        pagamento = self.__seleciona_pagamento(atendimento)
        if pagamento is None:
            return
        dados = self.__tela_pagamento.pega_dados_pagamento(
            self.__resumo(atendimento), dados_atuais={"data": pagamento.data, "valor_pago": pagamento.valor_pago})
        if dados is None:
            return
        atendimento.alterar_pagamento(pagamento, dados["data"], dados["valor_pago"])
        self.__salva(atendimento)
        self.__tela_pagamento.mostra_mensagem(
            f"Pagamento alterado. Valor restante: R$ {atendimento.valor_restante():.2f}")

    def excluir_pagamento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        pagamento = self.__seleciona_pagamento(atendimento)
        if pagamento is None:
            return
        if not self.__tela_pagamento.confirma(
                f"Excluir o pagamento de R$ {pagamento.valor_pago:.2f} ({pagamento.modalidade()})?"):
            return
        atendimento.excluir_pagamento(pagamento)
        self.__salva(atendimento)
        self.__tela_pagamento.mostra_mensagem(
            f"Pagamento excluído. Valor restante: R$ {atendimento.valor_restante():.2f}")

    def listar_pagamentos(self):
        atendimentos = self.__controlador_sistema.controlador_atendimentos.atendimentos
        if not atendimentos:
            self.__tela_pagamento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return
        pagamentos = []
        for atendimento in atendimentos:
            pagamentos += self.__dados_pagamentos(atendimento)
        self.__tela_pagamento.mostra_pagamentos([self.__resumo(atendimento) for atendimento in atendimentos],
                                                pagamentos)

    def abre_tela(self):
        opcoes = {
            1: self.incluir_pagamento,
            2: self.alterar_pagamento,
            3: self.excluir_pagamento,
            4: self.listar_pagamentos,
        }
        while True:
            opcao = self.__tela_pagamento.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, PagamentoForaDoPrazoException,
                    ValorExcedenteException, ValueError, TypeError) as erro:
                self.__tela_pagamento.mostra_mensagem(f"Erro: {erro}")

    def __salva(self, atendimento: Atendimento):
        self.__controlador_sistema.controlador_atendimentos.salva_atendimento(atendimento)

    def __seleciona_atendimento(self) -> Atendimento:
        controlador_atendimentos = self.__controlador_sistema.controlador_atendimentos
        codigo = self.__tela_pagamento.seleciona_atendimento(controlador_atendimentos.opcoes_atendimentos())
        return None if codigo is None else controlador_atendimentos.pega_atendimento_por_codigo(codigo)

    def __seleciona_pagamento(self, atendimento: Atendimento) -> Pagamento:
        pagamentos = atendimento.pagamentos
        opcoes = [(indice, f"{indice + 1} - {pagamento.data.strftime('%d/%m/%Y')} | "
                           f"R$ {pagamento.valor_pago:.2f} | {pagamento.modalidade()}")
                  for indice, pagamento in enumerate(pagamentos)]
        indice = self.__tela_pagamento.seleciona_pagamento(opcoes, self.__resumo(atendimento))
        return None if indice is None else pagamentos[indice]

    def __resumo(self, atendimento: Atendimento) -> dict:
        return {
            "codigo": atendimento.codigo,
            "paciente": atendimento.paciente.nome,
            "data": atendimento.data,
            "valor_total": atendimento.valor_total(),
            "valor_pago": atendimento.valor_pago(),
            "valor_restante": atendimento.valor_restante(),
        }

    def __dados_pagamentos(self, atendimento: Atendimento) -> list:
        return [{"codigo_atendimento": atendimento.codigo,
                 "data": pagamento.data,
                 "valor_pago": pagamento.valor_pago,
                 "modalidade": pagamento.modalidade(),
                 "paciente": pagamento.paciente().nome}
                for pagamento in atendimento.pagamentos]
