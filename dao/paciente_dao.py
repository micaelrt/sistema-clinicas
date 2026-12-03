from dao.dao import DAO
from model.paciente import Paciente


class PacienteDAO(DAO):
    def __init__(self):
        super().__init__("pacientes.pkl")

    def chave(self, objeto: Paciente):
        return objeto.cpf

    def tipo_aceito(self) -> type:
        return Paciente
