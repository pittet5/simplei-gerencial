"""Ponto de entrada do Simplei Gerencial — inicializa banco e inicia a CLI."""

from .conexao_banco_dados import init_db
from . import interface_usuario


def main():

    init_db(seed=True)
    interface_usuario.main()


if __name__ == "__main__":

    main()
