<h1 align="center">
  <img src="docs/images/banner.svg" width="100%" alt="Waguri Proposals">
</h1>

<p align="center"><strong>Gere uma proposta comercial em Word e confira a prévia no navegador.</strong></p>

<p align="center">
  <a href="#primeira-proposta">Primeira proposta</a> ·
  <a href="#personalização">Personalização</a> ·
  <a href="#testes">Testes</a>
</p>

O Estúdio Aurora precisa de um portal de atendimento e de duas sessões de treinamento. O [arquivo de exemplo](exemplo.json) reúne os dois itens. O gerador calcula os subtotais e usa o mesmo valor final no Word e na prévia em HTML.

[![Prévia HTML da proposta de portal para o Estúdio Aurora](docs/screenshots/proposta.png)](docs/screenshots/proposta.png)

[Ver no celular](docs/screenshots/mobile.png) · Dados e preços fictícios.

<details>
<summary>Do orçamento ao arquivo</summary>

Altere as quantidades no exemplo e gere a proposta de novo. Confira o total na prévia antes de abrir o Word.

[Dados de exemplo](exemplo.json) · [Geração](gerar_proposta.py)

</details>

## Primeira proposta

Use Python 3.10 ou superior. Os comandos abaixo geram o exemplo sem precisar de um modelo do Word.

```sh
git clone https://github.com/mariathdev/WaguriProposals.git
cd WaguriProposals
python -m pip install -r requirements.txt
python gerar_proposta.py exemplo.json
```

Abra `saida/WP-001.html` para conferir os valores e `saida/WP-001.docx` para editar a proposta. As alterações feitas no Word não atualizam a prévia nem o arquivo JSON.

## Personalização

Copie `exemplo.json` para `proposta.local.json` e edite os campos.

| Campo | Como usar |
| --- | --- |
| `empresa`, `cliente`, `projeto` | Informe quem envia, quem recebe e qual é a entrega. O símbolo da Waguri só aparece quando ela é a empresa. |
| `referencia` | Escolha uma referência nova para cada versão, como `WP-002`. O gerador preserva os documentos anteriores. |
| `prazo`, `validade` | Especifique o prazo da entrega e a validade dos preços. |
| `itens` | Cada linha recebe descrição, quantidade inteira positiva e valor unitário em reais, como `"450.00"`. |

```sh
python gerar_proposta.py proposta.local.json
```

No Windows, use `RODAR.bat proposta.local.json`. Os arquivos locais e a pasta de saída ficam fora do Git.

## Testes

Execute `python -m unittest` para verificar totais, personalização, validação e proteção contra sobrescrita no modo JSON.

<p align="center"><a href="https://waguri.dev/"><img src="docs/brand/waguri-mark.svg" alt="" width="17" height="19"></a> &nbsp;<sub>Desenvolvido por <a href="https://waguri.dev/">Waguri.dev</a></sub></p>
