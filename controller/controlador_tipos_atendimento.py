from model.tipo_atendimento import TipoAtendimento
from dao.tipo_atendimento_dao import TipoAtendimentoDAO
from view.tela_tipo_atendimento import TelaTipoAtendimento
from exceptions.nao_encontrado_exception import NaoEncontradoException
from exceptions.cadastro_duplicado_exception import CadastroDuplicadoException


class ControladorTiposAtendimento:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__tipo_dao = TipoAtendimentoDAO()
        self.__tela_tipo_atendimento = TelaTipoAtendimento()

    @property
    def tipos(self) -> list:
        return self.__tipo_dao.get_all()

    def pega_tipo_por_nome(self, nome: str) -> TipoAtendimento:
        tipo = self.__tipo_dao.get(nome.strip().casefold())
        if tipo is None:
            raise NaoEncontradoException(f"Nenhum tipo de atendimento cadastrado com o nome {nome}.")
        return tipo

    def opcoes_tipos(self) -> list:
        return [(tipo.nome, tipo.nome) for tipo in self.tipos]

    def incluir_tipo(self):
        dados = self.__tela_tipo_atendimento.pega_dados_tipo()
        if dados is None:
            return
        self.__verifica_nome_disponivel(dados["nome"])
        self.__tipo_dao.add(TipoAtendimento(dados["nome"], dados["descricao"]))
        self.__tela_tipo_atendimento.mostra_mensagem("Tipo de atendimento cadastrado com sucesso.")

    def alterar_tipo(self):
        tipo = self.__seleciona_tipo()
        if tipo is None:
            return
        dados = self.__tela_tipo_atendimento.pega_dados_tipo({"nome": tipo.nome, "descricao": tipo.descricao})
        if dados is None:
            return
        self.__verifica_nome_disponivel(dados["nome"], ignorar=tipo)
        TipoAtendimento(dados["nome"], dados["descricao"])  # valida antes de alterar
        chave_antiga = tipo.nome.casefold()
        tipo.nome = dados["nome"]
        tipo.descricao = dados["descricao"]
        self.__tipo_dao.update(tipo, chave_antiga)
        # atendimentos.pkl guarda o nome do tipo de cada atendimento; regrava para manter igual.
        self.__controlador_sistema.controlador_atendimentos.regrava_atendimentos()
        self.__tela_tipo_atendimento.mostra_mensagem("Tipo de atendimento alterado com sucesso.")

    def excluir_tipo(self):
        tipo = self.__seleciona_tipo()
        if tipo is None:
            return
        if self.__controlador_sistema.controlador_atendimentos.possui_referencia(tipo):
            self.__tela_tipo_atendimento.mostra_mensagem(
                "Não é possível excluir: existem atendimentos desse tipo.")
            return
        if not self.__tela_tipo_atendimento.confirma(f"Excluir o tipo de atendimento {tipo.nome}?"):
            return
        self.__tipo_dao.remove(tipo.nome.casefold())
        self.__tela_tipo_atendimento.mostra_mensagem("Tipo de atendimento excluído com sucesso.")

    def listar_tipos(self):
        if not self.tipos:
            self.__tela_tipo_atendimento.mostra_mensagem("Nenhum tipo de atendimento cadastrado.")
            return
        self.__tela_tipo_atendimento.mostra_tipos(
            [{"nome": tipo.nome, "descricao": tipo.descricao} for tipo in self.tipos])

    def abre_tela(self):
        opcoes = {
            1: self.incluir_tipo,
            2: self.alterar_tipo,
            3: self.excluir_tipo,
            4: self.listar_tipos,
        }
        while True:
            opcao = self.__tela_tipo_atendimento.tela_opcoes()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except (NaoEncontradoException, CadastroDuplicadoException, ValueError, TypeError) as erro:
                self.__tela_tipo_atendimento.mostra_mensagem(f"Erro: {erro}")

    def __seleciona_tipo(self) -> TipoAtendimento:
        nome = self.__tela_tipo_atendimento.seleciona_tipo(self.opcoes_tipos())
        return None if nome is None else self.pega_tipo_por_nome(nome)

    def __verifica_nome_disponivel(self, nome: str, ignorar: TipoAtendimento = None):
        existente = self.__tipo_dao.get(nome.strip().casefold())
        if existente is not None and existente is not ignorar:
            raise CadastroDuplicadoException(f"Já existe um tipo de atendimento com o nome {nome}.")
