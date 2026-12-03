from dao.dao import DAO
from model.profissional_saude import ProfissionalSaude


class ProfissionalDAO(DAO):
    def __init__(self):
        super().__init__("profissionais.pkl")

    def chave(self, objeto: ProfissionalSaude):
        return objeto.cpf

    def tipo_aceito(self) -> type:
        return ProfissionalSaude
