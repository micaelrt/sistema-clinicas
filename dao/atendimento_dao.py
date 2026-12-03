from dao.dao import DAO
from model.atendimento import Atendimento


class AtendimentoDAO(DAO):
    # Composição: procedimentos e pagamentos são gravados dentro do próprio atendimento,
    # no mesmo arquivo, por isso não têm DAO próprio.
    def __init__(self):
        super().__init__("atendimentos.pkl")

    def chave(self, objeto: Atendimento):
        return objeto.codigo

    def tipo_aceito(self) -> type:
        return Atendimento
