import os
import pickle
from abc import ABC, abstractmethod


class DAO(ABC):
    # Pasta onde ficam os arquivos .pkl (dentro do projeto, ao lado do main.py).
    PASTA_DADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")

    @abstractmethod
    def __init__(self, nome_arquivo: str):
        self.__caminho = os.path.join(DAO.PASTA_DADOS, nome_arquivo)
        # Cache em memória: chave -> objeto. Toda leitura é feita aqui; o arquivo é
        # lido uma única vez (no início) e regravado a cada alteração.
        self.__cache = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    def __dump(self):
        os.makedirs(DAO.PASTA_DADOS, exist_ok=True)
        with open(self.__caminho, "wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def __load(self):
        with open(self.__caminho, "rb") as arquivo:
            self.__cache = pickle.load(arquivo)

    # Cada DAO concreto diz qual atributo identifica o objeto e qual classe ele aceita.
    @abstractmethod
    def chave(self, objeto):
        pass

    @abstractmethod
    def tipo_aceito(self) -> type:
        pass

    def add(self, objeto):
        if not isinstance(objeto, self.tipo_aceito()):
            raise TypeError(f"Esse DAO só armazena objetos do tipo {self.tipo_aceito().__name__}.")
        self.__cache[self.chave(objeto)] = objeto
        self.__dump()

    def update(self, objeto, chave_antiga=None):
        # chave_antiga: usada quando a alteração mudou a chave do objeto (ex.: nome da clínica).
        if chave_antiga is not None and chave_antiga != self.chave(objeto):
            self.__cache.pop(chave_antiga, None)
        self.add(objeto)

    def get(self, chave):
        return self.__cache.get(chave)

    def remove(self, chave):
        if self.__cache.pop(chave, None) is not None:
            self.__dump()

    def get_all(self) -> list:
        return list(self.__cache.values())
