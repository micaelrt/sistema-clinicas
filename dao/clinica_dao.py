from dao.dao import DAO
from model.clinica import Clinica


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__("clinicas.pkl")

    def chave(self, objeto: Clinica):
        return objeto.nome.casefold()

    def tipo_aceito(self) -> type:
        return Clinica
