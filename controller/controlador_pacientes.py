from model.paciente import Paciente
from dao.paciente_dao import PacienteDAO
from view.tela_paciente import TelaPaciente
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.cadastro_duplicado_exception import CadastroDuplicadoException
from exceptions.paciente_menor_sem_responsavel_exception import PacienteMenorSemResponsavelException


class ControladorPacientes:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__paciente_dao = PacienteDAO()
        self.__tela_paciente = TelaPaciente()

    @property
    def pacientes(self) -> list:
        return self.__paciente_dao.get_all()

    def pega_paciente_por_cpf(self, cpf: str) -> Paciente:
        paciente = self.__paciente_dao.get(cpf)
        if paciente is None:
            raise NaoEncontradoException(f"Nenhum paciente cadastrado com o CPF {cpf}.")
        return paciente

    def opcoes_pacientes(self, somente_adultos: bool = False) -> list:
        # Pares (valor, texto) usados nas listas de seleção das telas.
        return [(paciente.cpf, f"{paciente.nome} (CPF {paciente.cpf})") for paciente in self.pacientes
                if not somente_adultos or paciente.maior_de_idade()]

    def incluir_paciente(self):
        dados = self.__tela_paciente.pega_dados_paciente()
        if dados is None:
            return
        if self.__paciente_dao.get(dados["cpf"]) is not None:
            raise CadastroDuplicadoException(f"Já existe um paciente com o CPF {dados['cpf']}.")
        try:
            paciente = Paciente(dados["nome"], dados["cpf"], dados["celular"], dados["data_nascimento"])
        except PacienteMenorSemResponsavelException:
            # Regra 1: menor de 18 anos só é atendido com um responsável maior de idade.
            cpf_responsavel = self.__tela_paciente.seleciona_responsavel(self.opcoes_pacientes(True))
            if cpf_responsavel is None:
                return
            paciente = Paciente(dados["nome"], dados["cpf"], dados["celular"],
                                dados["data_nascimento"], self.pega_paciente_por_cpf(cpf_responsavel))
        self.__paciente_dao.add(paciente)
        self.__tela_paciente.mostra_mensagem("Paciente cadastrado com sucesso.")

    def alterar_paciente(self):
        cpf = self.__tela_paciente.seleciona_paciente(self.opcoes_pacientes())
        if cpf is None:
            return
        paciente = self.pega_paciente_por_cpf(cpf)
        dados = self.__tela_paciente.pega_dados_paciente(self.__dados_paciente(paciente))
        if dados is None:
            return
        responsavel = None
        try:
            # Valida os novos dados num objeto temporário antes de alterar o paciente real.
            Paciente(dados["nome"], paciente.cpf, dados["celular"], dados["data_nascimento"])
        except PacienteMenorSemResponsavelException:
            if self.__eh_responsavel(paciente):
                raise ValueError("Esse paciente é responsável por outro paciente e precisa ser maior de idade.")
            opcoes = [opcao for opcao in self.opcoes_pacientes(True) if opcao[0] != paciente.cpf]
            atual = paciente.responsavel.cpf if paciente.responsavel is not None else None
            cpf_responsavel = self.__tela_paciente.seleciona_responsavel(opcoes, atual)
            if cpf_responsavel is None:
                return
            responsavel = self.pega_paciente_por_cpf(cpf_responsavel)
        paciente.nome = dados["nome"]
        paciente.celular = dados["celular"]
        paciente.data_nascimento = dados["data_nascimento"]
        paciente.responsavel = responsavel
        self.__paciente_dao.update(paciente)
        self.__tela_paciente.mostra_mensagem("Paciente alterado com sucesso.")

    def excluir_paciente(self):
        cpf = self.__tela_paciente.seleciona_paciente(self.opcoes_pacientes())
        if cpf is None:
            return
        paciente = self.pega_paciente_por_cpf(cpf)
        if self.__controlador_sistema.controlador_atendimentos.possui_referencia(paciente):
            self.__tela_paciente.mostra_mensagem("Não é possível excluir: o paciente possui atendimentos.")
            return
        if self.__eh_responsavel(paciente):
            self.__tela_paciente.mostra_mensagem("Não é possível excluir: o paciente é responsável por outro paciente.")
            return
        if not self.__tela_paciente.confirma(f"Excluir este paciente?\n\n{paciente.exibir_dados()}"):
            return
        self.__paciente_dao.remove(paciente.cpf)
        self.__tela_paciente.mostra_mensagem("Paciente excluído com sucesso.")

    def listar_pacientes(self):
        if not self.pacientes:
            self.__tela_paciente.mostra_mensagem("Nenhum paciente cadastrado.")
            return
        self.__tela_paciente.mostra_pacientes([self.__dados_paciente(paciente) for paciente in self.pacientes])

    def abre_tela(self):
        opcoes = {
            1: self.incluir_paciente,
            2: self.alterar_paciente,
            3: self.excluir_paciente,
            4: self.listar_pacientes,
        }
        while True:
            opcao = self.__tela_paciente.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, CadastroDuplicadoException,
                    PacienteMenorSemResponsavelException, ValueError, TypeError) as erro:
                self.__tela_paciente.mostra_mensagem(f"Erro: {erro}")

    def __dados_paciente(self, paciente: Paciente) -> dict:
        return {
            "cpf": paciente.cpf,
            "nome": paciente.nome,
            "celular": paciente.celular,
            "data_nascimento": paciente.data_nascimento,
            "idade": paciente.idade(),
            "responsavel": paciente.responsavel.nome if paciente.responsavel is not None else None,
        }

    def __eh_responsavel(self, paciente: Paciente) -> bool:
        return any(outro.responsavel is paciente for outro in self.pacientes)
