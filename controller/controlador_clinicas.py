from model.clinica import Clinica
from dao.clinica_dao import ClinicaDAO
from view.tela_clinica import TelaClinica
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.cadastro_duplicado_exception import CadastroDuplicadoException
from exceptions.profissional_nao_vinculado_exception import ProfissionalNaoVinculadoException


class ControladorClinicas:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__clinica_dao = ClinicaDAO()
        self.__tela_clinica = TelaClinica()

    @property
    def clinicas(self) -> list:
        return self.__clinica_dao.get_all()

    def pega_clinica_por_nome(self, nome: str) -> Clinica:
        clinica = self.__clinica_dao.get(nome.strip().casefold())
        if clinica is None:
            raise NaoEncontradoException(f"Nenhuma clínica cadastrada com o nome {nome}.")
        return clinica

    def opcoes_clinicas(self) -> list:
        return [(clinica.nome, f"{clinica.nome} ({clinica.cidade})") for clinica in self.clinicas]

    def reconecta_referencias(self):
        # Chamado ao iniciar o sistema: troca as cópias dos profissionais gravadas em
        # clinicas.pkl pelos objetos carregados pelo ProfissionalDAO.
        controlador_profissionais = self.__controlador_sistema.controlador_profissionais
        for clinica in self.clinicas:
            clinica.reconectar_profissionais(
                [controlador_profissionais.pega_profissional_por_cpf(profissional.cpf)
                 for profissional in clinica.profissionais])

    def incluir_clinica(self):
        dados = self.__tela_clinica.pega_dados_clinica()
        if dados is None:
            return
        self.__verifica_nome_disponivel(dados["nome"])
        clinica = Clinica(dados["nome"], dados["cidade"], dados["descricao"],
                          dados["hora_abertura"], dados["hora_fechamento"])
        self.__clinica_dao.add(clinica)
        self.__tela_clinica.mostra_mensagem("Clínica cadastrada com sucesso.")

    def alterar_clinica(self):
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return
        dados = self.__tela_clinica.pega_dados_clinica(self.__dados_clinica(clinica))
        if dados is None:
            return
        self.__verifica_nome_disponivel(dados["nome"], ignorar=clinica)
        # Valida todos os dados antes de alterar o objeto real.
        Clinica(dados["nome"], dados["cidade"], dados["descricao"],
                dados["hora_abertura"], dados["hora_fechamento"])
        chave_antiga = clinica.nome.casefold()
        clinica.nome = dados["nome"]
        clinica.cidade = dados["cidade"]
        clinica.descricao = dados["descricao"]
        clinica.alterar_horario(dados["hora_abertura"], dados["hora_fechamento"])
        # O nome é a chave no DAO: se mudou, a entrada antiga é trocada pela nova.
        self.__clinica_dao.update(clinica, chave_antiga)
        # atendimentos.pkl guarda o nome da clínica de cada atendimento; regrava para manter igual.
        self.__controlador_sistema.controlador_atendimentos.regrava_atendimentos()
        self.__tela_clinica.mostra_mensagem("Clínica alterada com sucesso.")

    def excluir_clinica(self):
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return
        if self.__controlador_sistema.controlador_atendimentos.possui_referencia(clinica):
            self.__tela_clinica.mostra_mensagem("Não é possível excluir: a clínica possui atendimentos.")
            return
        if not self.__tela_clinica.confirma(f"Excluir a clínica {clinica.nome}?"):
            return
        # Agregação: excluir a clínica não exclui os profissionais vinculados.
        self.__clinica_dao.remove(clinica.nome.casefold())
        self.__tela_clinica.mostra_mensagem("Clínica excluída com sucesso.")

    def listar_clinicas(self):
        if not self.clinicas:
            self.__tela_clinica.mostra_mensagem("Nenhuma clínica cadastrada.")
            return
        self.__tela_clinica.mostra_clinicas([self.__dados_clinica(clinica) for clinica in self.clinicas])

    def vincular_profissional(self):
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return
        controlador_profissionais = self.__controlador_sistema.controlador_profissionais
        disponiveis = [profissional for profissional in controlador_profissionais.profissionais
                       if not clinica.possui_profissional(profissional)]
        cpf = self.__tela_clinica.seleciona_profissional(
            controlador_profissionais.opcoes_profissionais(disponiveis),
            "Não há profissionais disponíveis para vincular a essa clínica.")
        if cpf is None:
            return
        profissional = controlador_profissionais.pega_profissional_por_cpf(cpf)
        clinica.adicionar_profissional(profissional)
        self.__clinica_dao.update(clinica)
        self.__tela_clinica.mostra_mensagem(f"{profissional.nome} vinculado(a) à clínica {clinica.nome}.")

    def desvincular_profissional(self):
        clinica = self.__seleciona_clinica()
        if clinica is None:
            return
        controlador_profissionais = self.__controlador_sistema.controlador_profissionais
        cpf = self.__tela_clinica.seleciona_profissional(
            controlador_profissionais.opcoes_profissionais(clinica.profissionais),
            "Essa clínica não possui profissionais vinculados.")
        if cpf is None:
            return
        profissional = controlador_profissionais.pega_profissional_por_cpf(cpf)
        clinica.remover_profissional(profissional)
        self.__clinica_dao.update(clinica)
        self.__tela_clinica.mostra_mensagem(f"{profissional.nome} desvinculado(a) da clínica {clinica.nome}.")

    def abre_tela(self):
        opcoes = {
            1: self.incluir_clinica,
            2: self.alterar_clinica,
            3: self.excluir_clinica,
            4: self.listar_clinicas,
            5: self.vincular_profissional,
            6: self.desvincular_profissional,
        }
        while True:
            opcao = self.__tela_clinica.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, CadastroDuplicadoException,
                    ProfissionalNaoVinculadoException, ValueError, TypeError) as erro:
                self.__tela_clinica.mostra_mensagem(f"Erro: {erro}")

    def __seleciona_clinica(self) -> Clinica:
        nome = self.__tela_clinica.seleciona_clinica(self.opcoes_clinicas())
        return None if nome is None else self.pega_clinica_por_nome(nome)

    def __dados_clinica(self, clinica: Clinica) -> dict:
        return {
            "nome": clinica.nome,
            "cidade": clinica.cidade,
            "descricao": clinica.descricao,
            "hora_abertura": clinica.hora_abertura,
            "hora_fechamento": clinica.hora_fechamento,
            "profissionais": [f"{profissional.nome} ({profissional.especialidade})"
                              for profissional in clinica.profissionais],
        }

    def __verifica_nome_disponivel(self, nome: str, ignorar: Clinica = None):
        existente = self.__clinica_dao.get(nome.strip().casefold())
        if existente is not None and existente is not ignorar:
            raise CadastroDuplicadoException(f"Já existe uma clínica com o nome {nome}.")
