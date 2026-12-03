from dao.dao import DAO
from model.tipo_atendimento import TipoAtendimento


class TipoAtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("tipos_atendimento.pkl")

    def chave(self, objeto: TipoAtendimento):
        return objeto.nome.casefold()

    def tipo_aceito(self) -> type:
        return TipoAtendimento
