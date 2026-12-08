# ParkFlow

Sistema de gerenciamento de estacionamento executado pelo terminal. O programa controla dez vagas, registra entradas e saídas por placa e mantém o histórico das movimentações durante a execução.

## Funcionalidades

- Exibe as dez vagas e identifica quais estão livres ou ocupadas.
- Registra a entrada de um veículo e atribui automaticamente a primeira vaga livre.
- Valida placas com sete caracteres alfanuméricos; aceita letras minúsculas, espaços e hífen na entrada.
- Impede estacionar a mesma placa duas vezes e informa quando não há vagas disponíveis.
- Consulta a vaga de um veículo estacionado.
- Registra a saída e libera a vaga correspondente.
- Lista os veículos ainda estacionados e consulta o histórico de entradas e saídas.
- Trata opções e placas inválidas sem interromper o programa.

## Executar

Requer Python 3.10 ou superior. Não usa dependências externas.

```powershell
python main.py
```

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Estrutura

```text
main.py             Aplicação de terminal e regras do estacionamento
tests/
  test_main.py      Testes de vagas, placas, entradas, saídas e menu
README.md
requirements.txt
```

As movimentações ficam em memória e são mantidas somente enquanto o programa estiver em execução.
