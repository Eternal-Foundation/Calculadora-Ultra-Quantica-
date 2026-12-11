# Calculadora Ultra Quântica 5000

Calculadora científica para desktop, feita em Python e PySide6, com tema escuro
em ciano, azul e roxo. O motor de cálculo é um parser próprio, sem `eval()`.

## Capturas de tela

| Tela inicial | Digitando uma expressão |
|:---:|:---:|
| <img src="docs/img/tela-inicial.png" alt="Calculadora com o visor zerado e o teclado científico" width="380"> | <img src="docs/img/digitando.png" alt="Calculadora com a expressão 5+5 no visor" width="380"> |

**Tela inicial.** O visor mostra `0` e a calculadora começa em graus (**DEG**);
clique no botão para alternar para radianos (**RAD**). De cima para baixo ficam
as funções científicas, as constantes e os parênteses, os números e as
operações. O `⌫` apaga um caractere e o `C` limpa tudo.

**Digitando uma expressão.** A conta (`5+5`) aparece no visor, cuja borda fica
em ciano quando ele está em foco. Pressione `=` ou Enter para calcular. A área
acima do visor mostra a conta feita e as mensagens de erro.

## Recursos

- Operações aritméticas, potências, raízes, logaritmos e fatorial
- Funções trigonométricas em graus ou radianos
- Constantes π, e e τ
- Mensagens de erro em português
- Uso por botões ou teclado

## Instalação (Flatpak, Linux x86_64)

Baixe o `QuantumCalc.flatpak` em
[Releases](https://github.com/Eternal-Foundation/Calculadora-Ultra-Quantica-/releases)
e, na pasta do arquivo, rode:

```bash
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user QuantumCalc.flatpak
flatpak run io.github.quantumcalc.Calculadora
```

Para remover: `flatpak uninstall --user io.github.quantumcalc.Calculadora`.

## Executar pelo código-fonte

Requer Python 3.11 ou superior. Os comandos são executados na pasta do projeto.

**Linux**

```bash
# Debian/Ubuntu, se faltar o venv ou a biblioteca do X11:
sudo apt install python3-venv libxcb-cursor0

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
quantum-calc
```

**Windows (PowerShell)** — ainda não testado

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
quantum-calc
```

## Gerar o Flatpak

```bash
bash flatpak/gerar_flatpak.sh
```

O script gera `flatpak/QuantumCalc.flatpak` e instala. A primeira execução baixa
o runtime e o PySide6 do Flathub.

## Como usar

| Item | Regra |
|---|---|
| Decimal | `,` ou `.` |
| Separador de argumentos | `;`, como em `log(8;2)` ou `root(32;5)` |
| Multiplicação | sempre explícita: `2*π`, e não `2π` |
| Potência | `^` ou `**`; `-2^2` vale `-4` |
| Teclado | Enter ou `=` calcula, Esc limpa |

## Testes

```bash
python -m pytest
```

## Estrutura

```
src/quantum_calc/
  core/      motor de cálculo, sem interface
  services/  reservado para o histórico
  ui/        janela, teclado, visor e tema
tests/       testes automatizados
flatpak/     manifesto e script de empacotamento
docs/img/    imagens deste README
```

## Próximas etapas

Histórico, conversor de unidades e gráficos.

## Licença

[MIT](LICENSE) © 2026 Eternal Foundation
