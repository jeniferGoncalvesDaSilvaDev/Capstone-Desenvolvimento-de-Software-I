import unittest

from main import Estacionamento, executar_menu, exibir_veiculos_que_sairam


class EstacionamentoTests(unittest.TestCase):
    def setUp(self):
        self.estacionamento = Estacionamento()

    def test_inicia_com_dez_vagas_livres(self):
        self.assertEqual(len(self.estacionamento.vagas_livres), 10)
        self.assertEqual(self.estacionamento.vagas_ocupadas, ())

    def test_entrada_atribui_primeira_vaga_e_normaliza_placa(self):
        movimentacao = self.estacionamento.registrar_entrada("abc-1234")

        self.assertEqual(movimentacao.placa, "ABC1234")
        self.assertEqual(movimentacao.vaga, 1)
        self.assertIs(self.estacionamento.consultar_veiculo("ABC1234"), movimentacao)

    def test_rejeita_placa_invalida_e_placa_ja_estacionada(self):
        with self.assertRaisesRegex(ValueError, "Placa inválida"):
            self.estacionamento.registrar_entrada("ABC123")

        self.estacionamento.registrar_entrada("ABC1234")
        with self.assertRaisesRegex(ValueError, "já está estacionado"):
            self.estacionamento.registrar_entrada("abc-1234")

    def test_rejeita_entrada_quando_todas_as_dez_vagas_estao_ocupadas(self):
        for numero in range(10):
            self.estacionamento.registrar_entrada(f"ABC{numero:04}")

        self.assertEqual(len(self.estacionamento.vagas_ocupadas), 10)
        with self.assertRaisesRegex(ValueError, "Não há vagas disponíveis"):
            self.estacionamento.registrar_entrada("XYZ0001")

    def test_saida_libera_vaga_e_preserva_movimentacao_no_historico(self):
        entrada = self.estacionamento.registrar_entrada("ABC1234")
        saida = self.estacionamento.registrar_saida("ABC1234")

        self.assertIs(saida, entrada)
        self.assertIsNotNone(saida.saida)
        self.assertIsNone(self.estacionamento.consultar_veiculo("ABC1234"))
        self.assertEqual(self.estacionamento.vagas_livres[0], 1)
        self.assertEqual(self.estacionamento.movimentacoes, (entrada,))

    def test_lista_veiculos_que_ja_sairam(self):
        self.estacionamento.registrar_entrada("ABC1234")
        self.estacionamento.registrar_saida("ABC1234")
        mensagens = []

        exibir_veiculos_que_sairam(self.estacionamento, mensagens.append)

        self.assertTrue(any("ABC1234" in mensagem for mensagem in mensagens))
        self.assertTrue(any("Vaga liberada: 01" in mensagem for mensagem in mensagens))

    def test_menu_invalida_entrada_sem_encerrar_execucao(self):
        respostas = iter(("9", "2", "placa-invalida", "0"))
        mensagens = []

        executar_menu(
            self.estacionamento,
            solicitar=lambda _: next(respostas),
            imprimir=mensagens.append
        )

        self.assertTrue(any("Opção inválida" in mensagem for mensagem in mensagens))
        self.assertTrue(any("Placa inválida" in mensagem for mensagem in mensagens))
        self.assertEqual(len(self.estacionamento.movimentacoes), 0)
        self.assertIn("Sistema encerrado.", mensagens)


if __name__ == "__main__":
    unittest.main()
