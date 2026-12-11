# Calculadora Ultra Quântica 5000

Calculadora científica desktop em Python e PySide6. Esta é a **Etapa 1**:
motor de cálculo seguro, teclado, visor e tema escuro. Histórico, conversor
e gráficos ainda não existem.

Requisitos: Python 3.11 ou superior.

## Linux

```bash
# Debian/Ubuntu, se faltar o venv ou a biblioteca do X11:
sudo apt install python3-venv libxcb-cursor0

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
quantum-calc            # ou: python -m quantum_calc
```

O Qt escolhe Wayland ou X11 sozinho. Se a janela não abrir em Wayland, teste
`QT_QPA_PLATFORM=xcb quantum-calc`. Para investigar falhas de plugin, use
`QT_DEBUG_PLUGINS=1 quantum-calc`.

## Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
quantum-calc
```

Se o PowerShell bloquear a ativação:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`.

## Testes

```bash
python -m pytest
```

`tests/test_ui.py` é pulado quando o PySide6 não está instalado.

## Como usar

| Item | Regra |
|---|---|
| Decimal | `,` ou `.` |
| Separador de argumentos | `;`, como em `log(8;2)` ou `root(32;5)` |
| Multiplicação | sempre explícita: `2*π`, e não `2π` |
| Potência | `^` ou `**`; `-2^2` vale `-4` |
| Funções | `sin cos tan asin acos atan sinh cosh tanh sqrt cbrt root ln log log2 exp abs`, e `n!` |
| Constantes | `π` (`pi`), `τ` (`tau`), `e` |
| Ângulos | botão DEG/RAD; começa em DEG |
| Teclado | Enter ou `=` calcula, Esc limpa |

## Limitações

- Os cálculos usam ponto flutuante de 64 bits: cerca de 15 dígitos de
  precisão. Inteiros muito grandes são aproximados.
- Somente números reais (sem complexos).

## Estrutura

```
src/quantum_calc/
  core/evaluator.py    tokenizador e parser, sem Qt
  services/            reservado para o histórico
  ui/state.py          lógica do visor, sem Qt
  ui/main_window.py    janela principal
  ui/keypad.py         teclado científico
  ui/display.py        campo de expressão
  ui/theme.qss         tema
tests/
```

## Flatpak (Linux)

```bash
bash flatpak/gerar_flatpak.sh
```

Gera `flatpak/QuantumCalc.flatpak` e instala. A primeira execução baixa o
runtime e o PySide6 do Flathub. Para instalar o arquivo em outro computador:

```bash
flatpak install --user QuantumCalc.flatpak
```

Depois de atualizar o runtime KDE, gere o pacote de novo: o PySide6 embutido
precisa corresponder à versão do Qt.

Remover: `flatpak uninstall --user io.github.quantumcalc.Calculadora`.
