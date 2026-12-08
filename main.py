import re
import sys
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Optional


VAGAS_PADRAO = 10

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


@dataclass
class Movimentacao:
    placa: str
    vaga: int
    entrada: datetime
    saida: Optional[datetime] = None

    @property
    def estacionado(self):
        return self.saida is None


class Estacionamento:
    def __init__(self, total_vagas=VAGAS_PADRAO):
        if not isinstance(total_vagas, int) or total_vagas <= 0:
            raise ValueError("O estacionamento deve ter pelo menos uma vaga.")

        self.total_vagas = total_vagas
        self._vagas = {numero: None for numero in range(1, total_vagas + 1)}
        self._veiculos_estacionados = {}
        self._movimentacoes = []

    @staticmethod
    def normalizar_placa(placa):
        if not isinstance(placa, str):
            raise ValueError("A placa deve ser informada como texto.")

        placa_normalizada = re.sub(r"[\s-]", "", placa.strip().upper())
        if not re.fullmatch(r"[A-Z0-9]{7}", placa_normalizada):
            raise ValueError(
                "Placa inválida. Informe sete caracteres alfanuméricos."
            )
        return placa_normalizada

    @property
    def vagas_livres(self):
        return tuple(
            numero for numero, movimentacao in self._vagas.items()
            if movimentacao is None
        )

    @property
    def vagas_ocupadas(self):
        return tuple(
            (numero, movimentacao.placa)
            for numero, movimentacao in self._vagas.items()
            if movimentacao is not None
        )

    @property
    def veiculos_estacionados(self):
        return tuple(
            self._veiculos_estacionados[placa]
            for _, placa in self.vagas_ocupadas
        )

    @property
    def movimentacoes(self):
        return tuple(self._movimentacoes)

    def registrar_entrada(self, placa):
        placa = self.normalizar_placa(placa)
        if placa in self._veiculos_estacionados:
            raise ValueError(f"O veículo {placa} já está estacionado.")

        vaga_livre = next(iter(self.vagas_livres), None)
        if vaga_livre is None:
            raise ValueError("Não há vagas disponíveis.")

        movimentacao = Movimentacao(
            placa=placa,
            vaga=vaga_livre,
            entrada=datetime.now().astimezone()
        )
        self._vagas[vaga_livre] = movimentacao
        self._veiculos_estacionados[placa] = movimentacao
        self._movimentacoes.append(movimentacao)
        return movimentacao

    def consultar_veiculo(self, placa):
        placa = self.normalizar_placa(placa)
        return self._veiculos_estacionados.get(placa)

    def registrar_saida(self, placa):
        placa = self.normalizar_placa(placa)
        movimentacao = self._veiculos_estacionados.get(placa)
        if movimentacao is None:
            raise ValueError(f"O veículo {placa} não está estacionado.")

        movimentacao.saida = datetime.now().astimezone()
        self._vagas[movimentacao.vaga] = None
        del self._veiculos_estacionados[placa]
        return movimentacao


def _formatar_data(data):
    return data.strftime("%d/%m/%Y %H:%M:%S")


def exibir_vagas(estacionamento, imprimir=print):
    imprimir("\n--- Situação das vagas ---")
    vagas_ocupadas = dict(
        (numero, placa) for numero, placa in estacionamento.vagas_ocupadas
    )
    for numero in range(1, estacionamento.total_vagas + 1):
        placa = vagas_ocupadas.get(numero)
        if placa:
            imprimir(f"Vaga {numero:02}: OCUPADA - {placa}")
        else:
            imprimir(f"Vaga {numero:02}: LIVRE")
    imprimir(
        f"Livres: {len(estacionamento.vagas_livres)} | "
        f"Ocupadas: {len(estacionamento.vagas_ocupadas)}"
    )


def exibir_estacionados(estacionamento, imprimir=print):
    imprimir("\n--- Veículos atualmente estacionados ---")
    if not estacionamento.veiculos_estacionados:
        imprimir("Nenhum veículo estacionado.")
        return

    for movimentacao in estacionamento.veiculos_estacionados:
        imprimir(
            f"Placa: {movimentacao.placa} | Vaga: {movimentacao.vaga:02} | "
            f"Entrada: {_formatar_data(movimentacao.entrada)}"
        )


def exibir_historico(estacionamento, imprimir=print):
    imprimir("\n--- Histórico de movimentações ---")
    if not estacionamento.movimentacoes:
        imprimir("Nenhuma movimentação registrada.")
        return

    for movimentacao in estacionamento.movimentacoes:
        if movimentacao.estacionado:
            status = "ESTACIONADO"
            detalhes_saida = "Saída: ainda não registrada"
        else:
            status = "SAIU"
            detalhes_saida = f"Saída: {_formatar_data(movimentacao.saida)}"
        imprimir(
            f"Placa: {movimentacao.placa} | Vaga: {movimentacao.vaga:02} | "
            f"Entrada: {_formatar_data(movimentacao.entrada)} | "
            f"{detalhes_saida} | Status: {status}"
        )


def exibir_veiculos_que_sairam(estacionamento, imprimir=print):
    veiculos_que_sairam = tuple(
        movimentacao for movimentacao in estacionamento.movimentacoes
        if not movimentacao.estacionado
    )
    imprimir("\n--- Veículos que já saíram ---")
    if not veiculos_que_sairam:
        imprimir("Nenhum veículo realizou saída.")
        return

    for movimentacao in veiculos_que_sairam:
        imprimir(
            f"Placa: {movimentacao.placa} | Vaga liberada: "
            f"{movimentacao.vaga:02} | Saída: "
            f"{_formatar_data(movimentacao.saida)}"
        )


def executar_menu(
    estacionamento,
    solicitar: Callable[[str], str] = input,
    imprimir: Callable[[str], None] = print
):
    while True:
        imprimir(
            "\n=== PARKFLOW ===\n"
            "1. Ver vagas\n"
            "2. Registrar entrada de veículo\n"
            "3. Consultar localização pela placa\n"
            "4. Registrar saída de veículo\n"
            "5. Listar veículos estacionados\n"
            "6. Listar veículos que já saíram\n"
            "7. Consultar histórico de movimentações\n"
            "0. Encerrar"
        )

        try:
            opcao = solicitar("Escolha uma opção: ").strip()
            if opcao == "0":
                imprimir("Sistema encerrado.")
                return
            if opcao == "1":
                exibir_vagas(estacionamento, imprimir)
            elif opcao == "2":
                placa = solicitar("Placa do veículo: ")
                movimentacao = estacionamento.registrar_entrada(placa)
                imprimir(
                    f"Entrada registrada: {movimentacao.placa} estacionado "
                    f"na vaga {movimentacao.vaga:02}."
                )
            elif opcao == "3":
                placa = solicitar("Placa do veículo: ")
                movimentacao = estacionamento.consultar_veiculo(placa)
                if movimentacao is None:
                    imprimir("Veículo não encontrado no estacionamento.")
                else:
                    imprimir(
                        f"Veículo {movimentacao.placa} está na vaga "
                        f"{movimentacao.vaga:02}."
                    )
            elif opcao == "4":
                placa = solicitar("Placa do veículo: ")
                movimentacao = estacionamento.registrar_saida(placa)
                imprimir(
                    f"Saída registrada para {movimentacao.placa}. "
                    f"A vaga {movimentacao.vaga:02} foi liberada."
                )
            elif opcao == "5":
                exibir_estacionados(estacionamento, imprimir)
            elif opcao == "6":
                exibir_veiculos_que_sairam(estacionamento, imprimir)
            elif opcao == "7":
                exibir_historico(estacionamento, imprimir)
            else:
                imprimir("Opção inválida. Escolha uma opção do menu.")
        except ValueError as erro:
            imprimir(f"Operação não realizada: {erro}")
        except (EOFError, KeyboardInterrupt):
            imprimir("\nSistema encerrado.")
            return


def main():
    executar_menu(Estacionamento())


if __name__ == "__main__":
    main()
