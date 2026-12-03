from model.profissional_saude import ProfissionalSaude
from dao.profissional_dao import ProfissionalDAO
from view.tela_profissional import TelaProfissional
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.cadastro_duplicado_exception import CadastroDuplicadoException


class ControladorProfissionais:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__profissional_dao = ProfissionalDAO()
        self.__tela_profissional = TelaProfissional()

    @property
    def profissionais(self) -> list:
        return self.__profissional_dao.get_all()

    def pega_profissional_por_cpf(self, cpf: str) -> ProfissionalSaude:
        profissional = self.__profissional_dao.get(cpf)
        if profissional is None:
            raise NaoEncontradoException(f"Nenhum profissional cadastrado com o CPF {cpf}.")
        return profissional

    def opcoes_profissionais(self, profissionais: list = None) -> list:
        # Pares (valor, texto) usados nas listas de seleção das telas.
        if profissionais is None:
            profissionais = self.profissionais
        return [(profissional.cpf, f"{profissional.nome} - {profissional.especialidade} (CPF {profissional.cpf})")
                for profissional in profissionais]

    def incluir_profissional(self):
        dados = self.__tela_profissional.pega_dados_profissional()
        if dados is None:
            return
        if self.__profissional_dao.get(dados["cpf"]) is not None:
            raise CadastroDuplicadoException(f"Já existe um profissional com o CPF {dados['cpf']}.")
        profissional = ProfissionalSaude(dados["nome"], dados["cpf"], dados["celular"],
                                         dados["data_nascimento"], dados["especialidade"],
                                         dados["registro_profissional"])
        self.__profissional_dao.add(profissional)
        self.__tela_profissional.mostra_mensagem("Profissional cadastrado com sucesso.")

    def alterar_profissional(self):
        cpf = self.__tela_profissional.seleciona_profissional(self.opcoes_profissionais())
        if cpf is None:
            return
        profissional = self.pega_profissional_por_cpf(cpf)
        dados = self.__tela_profissional.pega_dados_profissional(self.__dados_profissional(profissional))
        if dados is None:
            return
        # Valida todos os dados antes de alterar o objeto real.
        ProfissionalSaude(dados["nome"], profissional.cpf, dados["celular"], dados["data_nascimento"],
                          dados["especialidade"], dados["registro_profissional"])
        profissional.nome = dados["nome"]
        profissional.celular = dados["celular"]
        profissional.data_nascimento = dados["data_nascimento"]
        profissional.especialidade = dados["especialidade"]
        profissional.registro_profissional = dados["registro_profissional"]
        self.__profissional_dao.update(profissional)
        self.__tela_profissional.mostra_mensagem("Profissional alterado com sucesso.")

    def excluir_profissional(self):
        cpf = self.__tela_profissional.seleciona_profissional(self.opcoes_profissionais())
        if cpf is None:
            return
        profissional = self.pega_profissional_por_cpf(cpf)
        if self.__controlador_sistema.controlador_atendimentos.possui_referencia(profissional):
            self.__tela_profissional.mostra_mensagem(
                "Não é possível excluir: o profissional possui atendimentos ou procedimentos.")
            return
        clinicas = [clinica.nome for clinica in self.__controlador_sistema.controlador_clinicas.clinicas
                    if clinica.possui_profissional(profissional)]
        if clinicas:
            self.__tela_profissional.mostra_mensagem(
                f"Não é possível excluir: desvincule o profissional das clínicas {', '.join(clinicas)}.")
            return
        if not self.__tela_profissional.confirma(f"Excluir este profissional?\n\n{profissional.exibir_dados()}"):
            return
        self.__profissional_dao.remove(profissional.cpf)
        self.__tela_profissional.mostra_mensagem("Profissional excluído com sucesso.")

    def listar_profissionais(self):
        if not self.profissionais:
            self.__tela_profissional.mostra_mensagem("Nenhum profissional cadastrado.")
            return
        self.__tela_profissional.mostra_profissionais(
            [self.__dados_profissional(profissional) for profissional in self.profissionais])

    def abre_tela(self):
        opcoes = {
            1: self.incluir_profissional,
            2: self.alterar_profissional,
            3: self.excluir_profissional,
            4: self.listar_profissionais,
        }
        while True:
            opcao = self.__tela_profissional.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, CadastroDuplicadoException, ValueError, TypeError) as erro:
                self.__tela_profissional.mostra_mensagem(f"Erro: {erro}")

    def __dados_profissional(self, profissional: ProfissionalSaude) -> dict:
        return {
            "cpf": profissional.cpf,
            "nome": profissional.nome,
            "celular": profissional.celular,
            "data_nascimento": profissional.data_nascimento,
            "especialidade": profissional.especialidade,
            "registro_profissional": profissional.registro_profissional,
        }
