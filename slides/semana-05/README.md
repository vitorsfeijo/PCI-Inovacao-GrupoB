# Apresentação final — semana 5 (04/12)

Apresentação de **23 slides, para 20 minutos**, com o mesmo design das semanas 1, 2 e 4. Ela conta a trajetória inteira do projeto: **Contexto → Trajetória → Solução → Avaliação → Fechamento**. Começa pelo problema e pelo Ciclo 2, do outro Grupo B, passa pelo pitch e pela escolha da inovação, e termina nos resultados do relatório técnico final ([`../../relatorio/main.tex`](../../relatorio/main.tex)).

- `apresentacao.tex`: fonte principal Beamer, 16:9, tema Singapore e as cores das semanas anteriores.
- `apresentacao.pdf`: apresentação compilada (gerada por `compilar.sh`).
- `roteiro.md`: sugestão de fala, tempos, divisão entre os três, fontes de cada número e ressalvas.
- `compilar.sh` (Linux) e `compilar.ps1` (Windows): compilam a apresentação.

As figuras não foram duplicadas: o fluxo do compilador e as capturas vêm de [`../semana-02/figs/`](../semana-02/figs), e a captura da tradução, de [`../../relatorio/figuras/`](../../relatorio/figuras).

## Compilar

Com uma distribuição LaTeX que inclua Beamer, TikZ, pgfplots e babel-português:

```sh
# Linux, a partir de qualquer pasta:
sh slides/semana-05/compilar.sh
```

```powershell
# Windows, a partir da raiz do repositório:
powershell -ExecutionPolicy Bypass -File slides/semana-05/compilar.ps1
```

No Fedora, o que falta além do necessário para o relatório é o Beamer: `sudo dnf install 'tex(beamer.cls)'`.

Os arquivos auxiliares ficam em `build/`; o PDF é copiado para junto do fonte.

## Recorte

- **Números do Ciclo 3:** os do relatório final (Tabelas 1 e 2, Figuras 1 e 2). Regras e pacientes são **sintéticos**.
- **Números do Ciclo 2:** os da apresentação final do Ciclo 2 e do `PCI-Saude-GroupB/docs/06-veredito-sobre-planning.md`.
- **Hipóteses:** a numeração é a do relatório final (H1 a H5), diferente da pré-apresentação (H1 a H4). O roteiro explica a correspondência.
