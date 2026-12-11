Primeira versão da Calculadora Ultra Quântica 5000: uma calculadora científica
para desktop, feita em Python e PySide6, com tema escuro em ciano, azul e roxo.

## Recursos
- Operações aritméticas, potências, raízes, logaritmos e fatorial
- Funções trigonométricas em graus ou radianos
- Constantes π, e e τ
- Avaliador de expressões próprio, sem `eval()`
- Mensagens de erro em português
- Uso por botões ou teclado

## Instalação (Linux x86_64)
É preciso ter o Flatpak e o repositório Flathub configurados:

```bash
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user QuantumCalc.flatpak
flatpak run io.github.quantumcalc.Calculadora
```

## Como digitar
- Decimal com `,` ou `.`
- Argumentos separados por `;`, como em `log(8;2)`
- Multiplicação explícita: `2*π`

## Testado em
Kubuntu 26.10, KDE Plasma (Wayland).

## Problema conhecido
Ao reaproveitar um resultado, pode haver perda de precisão: `1/3 =` seguido
de `×3` mostra `0,999999999999999`.

## Ainda não incluído
Histórico, conversor de unidades e gráficos.
