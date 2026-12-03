# Sistema de Clínicas

Trabalhos 1 e 2 de INE5605 (Desenvolvimento de Sistemas Orientados a Objetos I), UFSC 2026.2.

Sistema em Python para gerenciar clínicas, profissionais de saúde, pacientes, atendimentos,
procedimentos e pagamentos. A interface é gráfica (FreeSimpleGUI) e os dados são gravados em
arquivos pelo padrão DAO, sendo recuperados ao abrir o sistema novamente.

## Como executar

```
python main.py
```

Requer Python 3.10 ou superior e a biblioteca FreeSimpleGUI:

```
pip install -r requirements.txt
```

Os dados ficam na pasta `dados/` (criada automaticamente, um arquivo `.pkl` por cadastro).
Para começar do zero, basta apagar essa pasta.

## Organização (MVC)

- `model/`: entidades e regras de negócio (`Pessoa`, `Paciente`, `ProfissionalSaude`, `Clinica`,
  `TipoAtendimento`, `Atendimento`, `Procedimento`, `Pagamento` e suas modalidades)
- `view/`: telas gráficas em FreeSimpleGUI (`TelaAbstrata` com os componentes comuns e uma tela por módulo)
- `controller/`: controladores que ligam as telas ao modelo (`ControladorSistema` e um por módulo)
- `dao/`: persistência em arquivo (`DAO` abstrato com cache em memória e pickle; `PacienteDAO`,
  `ProfissionalDAO`, `ClinicaDAO`, `TipoAtendimentoDAO` e `AtendimentoDAO`). Procedimentos e
  pagamentos são gravados dentro do atendimento (composição)
- `exceptions/`: exceções das regras de negócio
- `docs/diagrama_classes.drawio`: diagrama de classes UML

## Regras implementadas

1. Paciente menor de 18 anos precisa de um responsável maior de idade (`PacienteMenorSemResponsavelException`).
2. O atendimento deve ocorrer dentro do horário de funcionamento da clínica (`HorarioForaDoFuncionamentoException`).
3. O pagamento deve ser feito até a data do atendimento (`PagamentoForaDoPrazoException`).
4. Pagamentos em dinheiro, PIX (com CPF do pagador) ou cartão de crédito (com número e bandeira), com
   pagamento parcial e cálculo do valor restante (`ValorExcedenteException` impede pagar além do devido).

O profissional precisa estar vinculado à clínica para atender nela (`ProfissionalNaoVinculadoException`).
