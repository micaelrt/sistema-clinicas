from model.atendimento import Atendimento
from model.procedimento import Procedimento
from dao.atendimento_dao import AtendimentoDAO
from view.tela_atendimento import TelaAtendimento
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.paciente_menor_sem_responsavel_exception import PacienteMenorSemResponsavelException
from exceptions.horario_fora_do_funcionamento_exception import HorarioForaDoFuncionamentoException
from exceptions.profissional_nao_vinculado_exception import ProfissionalNaoVinculadoException
from exceptions.pagamento_fora_do_prazo_exception import PagamentoForaDoPrazoException
from exceptions.valor_excedente_exception import ValorExcedenteException


class ControladorAtendimentos:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__atendimento_dao = AtendimentoDAO()
        # Continua a numeração a partir do maior código já gravado.
        self.__proximo_codigo = max((atendimento.codigo for atendimento in self.atendimentos), default=0) + 1
        self.__tela_atendimento = TelaAtendimento()

    @property
    def atendimentos(self) -> list:
        return sorted(self.__atendimento_dao.get_all(), key=lambda atendimento: atendimento.codigo)

    def pega_atendimento_por_codigo(self, codigo: int) -> Atendimento:
        atendimento = self.__atendimento_dao.get(codigo)
        if atendimento is None:
            raise NaoEncontradoException(f"Nenhum atendimento com o código {codigo}.")
        return atendimento

    def opcoes_atendimentos(self) -> list:
        return [(atendimento.codigo,
                 f"#{atendimento.codigo} | {atendimento.data.strftime('%d/%m/%Y')} | "
                 f"{atendimento.paciente.nome} | {atendimento.clinica.nome}")
                for atendimento in self.atendimentos]

    def salva_atendimento(self, atendimento: Atendimento):
        # Usado também pelo ControladorPagamentos: os pagamentos são gravados dentro do atendimento.
        self.__atendimento_dao.update(atendimento)

    def regrava_atendimentos(self):
        for atendimento in self.atendimentos:
            self.__atendimento_dao.update(atendimento)

    def reconecta_referencias(self):
        # Chamado ao iniciar o sistema. Cada arquivo .pkl guarda sua própria cópia dos objetos
        # relacionados; aqui as cópias são trocadas pelos objetos oficiais dos outros DAOs,
        # para que alterar um paciente, por exemplo, reflita nos atendimentos dele.
        sistema = self.__controlador_sistema
        for atendimento in self.atendimentos:
            atendimento.reconectar(
                sistema.controlador_clinicas.pega_clinica_por_nome(atendimento.clinica.nome),
                sistema.controlador_pacientes.pega_paciente_por_cpf(atendimento.paciente.cpf),
                sistema.controlador_profissionais.pega_profissional_por_cpf(atendimento.profissional.cpf),
                sistema.controlador_tipos_atendimento.pega_tipo_por_nome(atendimento.tipo.nome))
            for procedimento in atendimento.procedimentos:
                procedimento.profissional = sistema.controlador_profissionais.pega_profissional_por_cpf(
                    procedimento.profissional.cpf)

    def possui_referencia(self, objeto) -> bool:
        for atendimento in self.atendimentos:
            if objeto in (atendimento.clinica, atendimento.paciente,
                          atendimento.profissional, atendimento.tipo):
                return True
            if any(procedimento.profissional is objeto for procedimento in atendimento.procedimentos):
                return True
        return False

    def incluir_atendimento(self):
        dados = self.__tela_atendimento.pega_dados_atendimento(self.__opcoes_formulario())
        if dados is None:
            return
        clinica, paciente, profissional, tipo = self.__busca_relacionados(dados)
        atendimento = Atendimento(self.__proximo_codigo, clinica, paciente, profissional, tipo,
                                  dados["data"], dados["hora_inicio"], dados["hora_fim"], dados["valor"])
        self.__atendimento_dao.add(atendimento)
        self.__proximo_codigo += 1
        self.__tela_atendimento.mostra_mensagem(
            f"Atendimento cadastrado com sucesso. Código: {atendimento.codigo}")

    def alterar_atendimento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        dados = self.__tela_atendimento.pega_dados_atendimento(self.__opcoes_formulario(), {
            "nome_clinica": atendimento.clinica.nome,
            "cpf_paciente": atendimento.paciente.cpf,
            "cpf_profissional": atendimento.profissional.cpf,
            "nome_tipo": atendimento.tipo.nome,
            "data": atendimento.data,
            "hora_inicio": atendimento.hora_inicio,
            "hora_fim": atendimento.hora_fim,
            "valor": atendimento.valor,
        })
        if dados is None:
            return
        clinica, paciente, profissional, tipo = self.__busca_relacionados(dados)
        atendimento.alterar_dados(clinica, paciente, profissional, tipo, dados["data"],
                                  dados["hora_inicio"], dados["hora_fim"], dados["valor"])
        self.__atendimento_dao.update(atendimento)
        self.__tela_atendimento.mostra_mensagem("Atendimento alterado com sucesso.")

    def excluir_atendimento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        if not self.__tela_atendimento.confirma(
                f"Excluir o atendimento #{atendimento.codigo}?\n"
                "Os procedimentos e pagamentos dele também serão excluídos."):
            return
        # Composição: os procedimentos e pagamentos são excluídos junto com o atendimento.
        self.__atendimento_dao.remove(atendimento.codigo)
        self.__tela_atendimento.mostra_mensagem("Atendimento excluído com sucesso.")

    def listar_atendimentos(self):
        if not self.atendimentos:
            self.__tela_atendimento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return
        self.__tela_atendimento.mostra_atendimentos(
            [self.__dados_atendimento(atendimento) for atendimento in self.atendimentos])

    def incluir_procedimento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        dados = self.__tela_atendimento.pega_dados_procedimento(self.__opcoes_profissionais(atendimento))
        if dados is None:
            return
        profissional = self.__controlador_sistema.controlador_profissionais.pega_profissional_por_cpf(
            dados["cpf_profissional"])
        atendimento.incluir_procedimento(dados["descricao"], dados["custo"], profissional)
        self.__atendimento_dao.update(atendimento)
        self.__tela_atendimento.mostra_mensagem("Procedimento incluído com sucesso.")

    def alterar_procedimento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        procedimento = self.__seleciona_procedimento(atendimento)
        if procedimento is None:
            return
        dados = self.__tela_atendimento.pega_dados_procedimento(self.__opcoes_profissionais(atendimento), {
            "descricao": procedimento.descricao,
            "custo": procedimento.custo,
            "cpf_profissional": procedimento.profissional.cpf,
        })
        if dados is None:
            return
        profissional = self.__controlador_sistema.controlador_profissionais.pega_profissional_por_cpf(
            dados["cpf_profissional"])
        atendimento.alterar_procedimento(procedimento, dados["descricao"], dados["custo"], profissional)
        self.__atendimento_dao.update(atendimento)
        self.__tela_atendimento.mostra_mensagem("Procedimento alterado com sucesso.")

    def excluir_procedimento(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        procedimento = self.__seleciona_procedimento(atendimento)
        if procedimento is None:
            return
        if not self.__tela_atendimento.confirma(f"Excluir o procedimento \"{procedimento.descricao}\"?"):
            return
        atendimento.excluir_procedimento(procedimento)
        self.__atendimento_dao.update(atendimento)
        self.__tela_atendimento.mostra_mensagem("Procedimento excluído com sucesso.")

    def listar_procedimentos(self):
        atendimento = self.__seleciona_atendimento()
        if atendimento is None:
            return
        if not atendimento.procedimentos:
            self.__tela_atendimento.mostra_mensagem("Esse atendimento não possui procedimentos.")
            return
        self.__tela_atendimento.mostra_procedimentos(f"Procedimentos do atendimento #{atendimento.codigo}",
                                                     self.__dados_procedimentos(atendimento))

    def abre_tela(self):
        opcoes = {
            1: self.incluir_atendimento,
            2: self.alterar_atendimento,
            3: self.excluir_atendimento,
            4: self.listar_atendimentos,
            5: self.incluir_procedimento,
            6: self.alterar_procedimento,
            7: self.excluir_procedimento,
            8: self.listar_procedimentos,
        }
        while True:
            opcao = self.__tela_atendimento.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, PacienteMenorSemResponsavelException,
                    HorarioForaDoFuncionamentoException, ProfissionalNaoVinculadoException,
                    PagamentoForaDoPrazoException, ValorExcedenteException,
                    ValueError, TypeError) as erro:
                self.__tela_atendimento.mostra_mensagem(f"Erro: {erro}")

    def __seleciona_atendimento(self) -> Atendimento:
        codigo = self.__tela_atendimento.seleciona_atendimento(self.opcoes_atendimentos())
        return None if codigo is None else self.pega_atendimento_por_codigo(codigo)

    def __opcoes_formulario(self) -> dict:
        sistema = self.__controlador_sistema
        opcoes = {
            "clinicas": sistema.controlador_clinicas.opcoes_clinicas(),
            "pacientes": sistema.controlador_pacientes.opcoes_pacientes(),
            "profissionais": sistema.controlador_profissionais.opcoes_profissionais(),
            "tipos": sistema.controlador_tipos_atendimento.opcoes_tipos(),
        }
        faltando = [nome for nome, lista in (("clínica", opcoes["clinicas"]), ("paciente", opcoes["pacientes"]),
                                             ("profissional", opcoes["profissionais"]),
                                             ("tipo de atendimento", opcoes["tipos"])) if not lista]
        if faltando:
            raise NaoEncontradoException(
                f"Para registrar um atendimento, cadastre antes: {', '.join(faltando)}.")
        return opcoes

    def __opcoes_profissionais(self, atendimento: Atendimento) -> list:
        # Só os profissionais vinculados à clínica do atendimento podem fazer o procedimento.
        if not atendimento.clinica.profissionais:
            raise NaoEncontradoException(f"A clínica {atendimento.clinica.nome} não possui profissionais vinculados.")
        return self.__controlador_sistema.controlador_profissionais.opcoes_profissionais(
            atendimento.clinica.profissionais)

    def __busca_relacionados(self, dados: dict) -> tuple:
        sistema = self.__controlador_sistema
        clinica = sistema.controlador_clinicas.pega_clinica_por_nome(dados["nome_clinica"])
        paciente = sistema.controlador_pacientes.pega_paciente_por_cpf(dados["cpf_paciente"])
        profissional = sistema.controlador_profissionais.pega_profissional_por_cpf(dados["cpf_profissional"])
        tipo = sistema.controlador_tipos_atendimento.pega_tipo_por_nome(dados["nome_tipo"])
        return clinica, paciente, profissional, tipo

    def __seleciona_procedimento(self, atendimento: Atendimento) -> Procedimento:
        procedimentos = atendimento.procedimentos
        opcoes = [(indice, f"{indice + 1} - {procedimento.descricao} | R$ {procedimento.custo:.2f} | "
                           f"{procedimento.profissional.nome}")
                  for indice, procedimento in enumerate(procedimentos)]
        indice = self.__tela_atendimento.seleciona_procedimento(opcoes)
        return None if indice is None else procedimentos[indice]

    def __dados_procedimentos(self, atendimento: Atendimento) -> list:
        return [{"descricao": procedimento.descricao,
                 "custo": procedimento.custo,
                 "profissional": procedimento.profissional.nome}
                for procedimento in atendimento.procedimentos]

    def __dados_atendimento(self, atendimento: Atendimento) -> dict:
        return {
            "codigo": atendimento.codigo,
            "tipo": atendimento.tipo.nome,
            "data": atendimento.data,
            "hora_inicio": atendimento.hora_inicio,
            "hora_fim": atendimento.hora_fim,
            "clinica": atendimento.clinica.nome,
            "paciente": atendimento.paciente.nome,
            "profissional": atendimento.profissional.nome,
            "valor": atendimento.valor,
            "qtd_procedimentos": len(atendimento.procedimentos),
            "valor_total": atendimento.valor_total(),
            "valor_pago": atendimento.valor_pago(),
            "valor_restante": atendimento.valor_restante(),
        }
