# Fluxo de Cadastro de Contratos

## Problema Atual

O processo atual de cadastro de contratos permite que o operador conclua o cadastro e gere o documento mesmo quando a empresa fornecedora não possui representantes legais cadastrados.

Como consequência, o contrato pode ser gerado sem informações obrigatórias de representação legal da contratada, produzindo documentos incompletos e juridicamente inadequados.

---

## Objetivo

Garantir que nenhum contrato seja gerado sem que exista pelo menos um representante legal válido associado à empresa fornecedora.

---

## Regras de Negócio

### RN001 - Empresa fornecedora

A empresa fornecedora é identificada a partir dos dados extraídos do documento de empenho.

### RN002 - Representante legal obrigatório

Toda empresa fornecedora utilizada em contratos deve possuir ao menos um representante legal ativo cadastrado.

### RN003 - Bloqueio da geração

O sistema não deve permitir a geração do contrato quando não existir representante legal cadastrado para a empresa fornecedora.

### RN004 - Cadastro durante o fluxo

Caso a empresa não possua representantes legais cadastrados, o sistema deve oferecer ao operador a possibilidade de cadastrá-los imediatamente, sem necessidade de abandonar o processo.

### RN005 - Validação antes da geração

Antes da geração do contrato, o sistema deve validar novamente a existência de representantes legais válidos para evitar inconsistências decorrentes de alterações simultâneas.

---

## Fluxo Proposto

### Etapa 1 - Seleção da compra

O operador seleciona a compra que originará o contrato.

Informações disponíveis:

* Processo
* Material ou serviço
* Valores
* Demais dados da contratação

### Etapa 2 - Upload do empenho

O operador realiza o envio do documento de empenho.

O sistema:

* Extrai os dados da empresa fornecedora.
* Identifica o CNPJ da empresa.
* Localiza ou cria o cadastro da empresa fornecedora.

### Etapa 3 - Verificação de representantes legais

Após identificar a empresa, o sistema verifica a existência de representantes legais cadastrados.

#### Cenário A - Representantes encontrados

O fluxo segue normalmente.

O sistema exibe:

* Nome dos representantes cadastrados.
* Opção para incluir novos representantes.
* Opção para editar representantes existentes.

#### Cenário B - Nenhum representante encontrado

O sistema exibe aviso de pendência:

"Esta empresa não possui representantes legais cadastrados. É necessário cadastrar pelo menos um representante para prosseguir com a geração do contrato."

O sistema disponibiliza:

* Botão "Cadastrar representante legal".
* Formulário de cadastro em modal ou etapa dedicada.

Enquanto não houver representante cadastrado:

* A geração do contrato permanece bloqueada.

### Etapa 4 - Cadastro do representante legal

Dados mínimos sugeridos:

* Nome completo
* CPF
* Cargo/Função

Após salvar:

* O representante passa a ser associado à empresa.
* O fluxo retorna ao cadastro do contrato.

### Etapa 5 - Revisão do contrato

O sistema apresenta:

* Compra selecionada
* Empresa fornecedora
* Representante(s) legal(is)
* Demais informações do contrato

### Etapa 6 - Geração do contrato

Antes da geração, executar validações:

* Compra válida
* Empresa identificada
* Pelo menos um representante legal ativo

Caso alguma validação falhe:

* Impedir geração.
* Exibir mensagem detalhada ao operador.

---

## Requisitos Funcionais

### RF001

Verificar automaticamente a existência de representantes legais após a identificação da empresa fornecedora.

### RF002

Permitir cadastro de representantes legais diretamente no fluxo de criação do contrato.

### RF003

Impedir geração de contratos sem representante legal cadastrado.

### RF004

Permitir seleção do representante que deverá constar no contrato quando houver mais de um cadastrado.

### RF005

Exibir claramente as pendências que impedem a geração do documento.

### RF006

Executar validação final imediatamente antes da geração do contrato.

---


# Implementação da classe PreenchedorTermoCienciaNotificacaoService

## Objetivo

Implementar uma nova classe denominada `PreenchedorTermoCienciaNotificacaoService`, tomando como base a implementação já existente e funcional da classe `PreenchedorContratoService`.

A nova classe deverá seguir os mesmos padrões arquiteturais, convenções, estratégias de leitura e escrita de arquivos DOCX, tratamento de exceções, estrutura de métodos, injeção de dependências e fluxo geral de processamento utilizados pela classe existente.

O objetivo é preencher automaticamente o documento "Termo de Ciência e Notificação" a partir dos dados do contrato.

---

## Requisitos Arquiteturais

### Reutilização

A implementação deve reutilizar ao máximo a lógica existente em `PreenchedorContratoService`.

A nova classe deve:

* Possuir estrutura semelhante.
* Utilizar os mesmos serviços auxiliares já existentes.
* Utilizar os mesmos modelos de domínio.
* Utilizar a mesma estratégia de geração de arquivos.
* Utilizar os mesmos mecanismos de localização e gravação de documentos.

Não devem ser criadas soluções paralelas quando já existir funcionalidade equivalente no preenchedor de contrato.

---

## Diferença Principal

O documento de Termo de Ciência e Notificação não utiliza placeholders delimitados por `<< >>`.

Os campos são apresentados no documento apenas na forma:

```text
CONTRATANTE:
CONTRATADO:
CONTRATO Nº (DE ORIGEM):
OBJETO:
LOCAL e DATA:
Nome:
Cargo:
CPF:
```

seguido de espaço em branco para preenchimento.

Portanto, a lógica de preenchimento deverá localizar os rótulos existentes e inserir o valor correspondente ao lado do texto já existente.

Exemplo:

Antes:

```text
CONTRATANTE:
```

Depois:

```text
CONTRATANTE: Prefeitura Municipal de Exemplo
```

---

## Ajuste Obrigatório de Título

Caso o documento contenha:

```text
ANEXO VI – TERMO DE CIÊNCIA E NOTIFICAÇÃO
```

deve ser substituído por:

```text
TERMO DE CIÊNCIA E NOTIFICAÇÃO
```

A remoção deve preservar a formatação original do parágrafo tanto quanto possível.

---

# Campos a preencher

## CONTRATANTE

Origem:

```python
organizacao_contratante = contrato.contratante
```

Critério:

Utilizar a organização marcada como:

```python
is_propria_instituicao=True
```

Resultado:

```text
CONTRATANTE: <nome da organização contratante>
```

---

## CONTRATADO

Origem:

Fornecedor associado ao contrato.

Resultado:

```text
CONTRATADO: <nome da organização contratada>
```

---

## CONTRATO Nº (DE ORIGEM)

Origem:

```python
contrato.numero
```

Resultado:

```text
CONTRATO Nº (DE ORIGEM): <numero do contrato>
```

---

## OBJETO

Origem:

```python
contrato.compra.objeto
```

Resultado:

```text
OBJETO: <objeto da compra>
```

---

## LOCAL e DATA

Formato:

```text
LOCAL e DATA: <cidade da contratante>, <data por extenso>
```

Exemplo:

```text
LOCAL e DATA: Ribeirão Preto, vinte e quatro de junho de dois mil e vinte e seis
```

Reutilizar, se existir, a mesma lógica de data por extenso utilizada no preenchimento do contrato.

Origem da cidade:

Endereço da organização contratante.

---

# Responsáveis

## Origem dos dados

Utilizar os representantes legais já cadastrados no sistema.

Caso existam múltiplos representantes, utilizar a mesma regra já adotada por `PreenchedorContratoService`.

---

# RESPONSÁVEIS PELA HOMOLOGAÇÃO DO CERTAME OU RATIFICAÇÃO DA DISPENSA/INEXIGIBILIDADE DE LICITAÇÃO

Preencher:

```text
Nome:
Cargo:
CPF:
```

com os dados do representante da organização contratante.

---

# RESPONSÁVEIS QUE ASSINARAM O AJUSTE

## Pela CONTRATANTE

Preencher:

```text
Nome:
Cargo:
CPF:
```

com os dados do representante da organização contratante.

---

## Pela CONTRATADA

Preencher:

```text
Nome:
Cargo:
CPF:
```

com os dados do representante da organização contratada.

---

# ORDENADOR DE DESPESAS DA CONTRATANTE

Preencher:

```text
Nome:
Cargo:
CPF:
```

com os dados do representante da organização contratante.

---

# Regras de CPF

Utilizar o mesmo formato empregado atualmente em `PreenchedorContratoService`.

Exemplo:

```text
123.456.789-00
```

---

# Estratégia de Busca dos Campos

A implementação deve localizar os textos:

```text
CONTRATANTE:
CONTRATADO:
CONTRATO Nº (DE ORIGEM):
OBJETO:
LOCAL e DATA:
```

e complementar a mesma linha.

Para os blocos de responsáveis, a implementação deve localizar o contexto do bloco e preencher os campos subsequentes:

```text
Nome:
Cargo:
CPF:
```

sem alterar outros blocos semelhantes existentes no documento.

---

# Resultado Esperado

A execução deverá gerar um DOCX final contendo todos os campos preenchidos, preservando a formatação original do modelo e removendo o prefixo:

ANEXO VI –

````

de forma que o título final seja apenas:

```text
TERMO DE CIÊNCIA E NOTIFICAÇÃO
````


---

# Especificação – Cadastro de Modelos Oficiais para o Kit de Verificação

## Objetivo

Implementar um módulo administrativo que permita cadastrar e manter os documentos oficiais utilizados na composição do Kit de Verificação de uma compra.

Os documentos deverão ser armazenados no sistema de arquivos da aplicação, não sendo mais obtidos diretamente do website da Procuradoria.

O objetivo é permitir que, quando a Procuradoria publicar novas versões dos modelos, o administrador apenas substitua o arquivo correspondente, sem necessidade de alterações no código-fonte do sistema.

---

# Regras de Negócio

## 1. Documentos do Kit

O Kit de Verificação continuará sendo composto por:

* Planilha Excel gerada pelo sistema;
* Documento Word gerado pelo sistema;
* Modelos oficiais cadastrados no sistema.

Os modelos oficiais deverão ser adicionados automaticamente conforme a modalidade e o tipo da compra.

---

## 2. Categorias de documentos

O sistema deverá trabalhar com três categorias de documentos:

* Documento Principal
* Termo de Referência (TR)
* Contrato

O termo **Documento Principal** representa:

* Edital, quando a modalidade da compra for **Pregão**;
* Aviso de Contratação Direta, quando a modalidade da compra for **Dispensa**.

O nome apresentado ao usuário poderá variar conforme a modalidade, porém internamente ambos pertencem à categoria **Documento Principal**.

---

## 3. Associação com a Compra

Cada modelo deverá ser associado aos seguintes atributos da compra:

* Modalidade
* Categoria do documento
* Tipo da compra

A modalidade utilizará os mesmos valores definidos em `Compra.MODALIDADE_CHOICES`.

O tipo utilizará os mesmos valores definidos em `Compra.TIPO_CHOICES`.

Atualmente os tipos utilizados são:

* Fornecimento
* Serviço sem dedicação exclusiva de mão de obra
* Serviço com dedicação exclusiva de mão de obra

---

## 4. Regras de associação

### Documento Principal

Depende apenas da modalidade.

Exemplos:

* Pregão → Edital
* Dispensa → Aviso de Contratação Direta

Neste caso o campo **Tipo** não deverá ser utilizado.

---

### Termo de Referência

Depende da modalidade e do tipo da compra.

Exemplos:

* Pregão + Fornecimento
* Pregão + Serviço sem dedicação
* Pregão + Serviço com dedicação
* Dispensa + Fornecimento
* Dispensa + Serviço sem dedicação
* Dispensa + Serviço com dedicação

---

### Contrato

Segue exatamente a mesma regra do Termo de Referência.

---

# Modelo de Dados

Criar um novo modelo denominado `ModeloDocumento`.

Campos sugeridos:

* modalidade
* categoria
* arquivo
* data_atualização


---

## Categoria

Utilizar um enum semelhante ao abaixo:

* PRINCIPAL
* TR
* CONTRATO

---

## Tipo

O campo Tipo deverá ser obrigatório apenas para:

* TR
* Contrato

Para Documento Principal o campo deverá permanecer vazio.

Essa validação deverá ser implementada no método `clean()` do modelo.

---

## Restrição de unicidade

Deverá existir apenas um modelo vigente para cada combinação.

Criar uma restrição de unicidade composta por:

* modalidade
* categoria
* tipo

Exemplos válidos:

* Pregão + Principal
* Dispensa + Principal
* Pregão + TR + Fornecimento
* Pregão + TR + Serviço sem dedicação
* Pregão + TR + Serviço com dedicação
* Dispensa + Contrato + Serviço com dedicação

Não poderá existir mais de um registro para a mesma combinação.

---

# Arquivos

Os arquivos deverão ser armazenados no sistema de arquivos da aplicação utilizando `FileField`.

Ao substituir um modelo, o arquivo anterior deverá ser removido do disco para evitar arquivos órfãos.

A implementação deverá utilizar um mecanismo seguro para exclusão do arquivo antigo.

---

# Interface Administrativa

Criar uma tela denominada:

**Modelos Oficiais**

A listagem deverá apresentar:

* Modalidade
* Categoria
* Tipo
* Versão
* Nome do arquivo
* Data da última atualização

A tela deverá permitir:

* cadastrar modelo;
* editar modelo;
* substituir arquivo;
* excluir modelo.

Como existe apenas um modelo vigente para cada combinação, a edição do registro deverá atualizar o mesmo cadastro, não criando novas versões.

---

# Utilização pelo Gerador do Kit

Durante a geração do Kit de Verificação, o sistema deverá localizar automaticamente os modelos oficiais correspondentes à compra.

A lógica deverá seguir:

## Documento Principal

Consultar por:

* modalidade
* categoria = PRINCIPAL

---

## Termo de Referência

Consultar por:

* modalidade
* categoria = TR
* tipo

---

## Contrato

Consultar por:

* modalidade
* categoria = CONTRATO
* tipo

Os arquivos encontrados deverão ser incluídos automaticamente no Kit de Verificação juntamente com os documentos já gerados pelo sistema.

---

# Requisitos de Implementação

* Não utilizar caminhos fixos para os arquivos.
* Utilizar `FileField`.
* Utilizar `MEDIA_ROOT`.
* O código do gerador do Kit não deverá conter verificações específicas para Pregão, Dispensa ou outros casos particulares; a seleção dos documentos deverá ser inteiramente baseada nos registros cadastrados em `ModeloDocumento`.
* Todas as regras de validação deverão ficar concentradas no modelo e não na interface.
* O módulo deverá ser facilmente extensível para novas modalidades de contratação, bastando cadastrar novos modelos, sem necessidade de alterações na lógica de geração do Kit.


---

# Implementação da funcionalidade preliminar de Análise Documental

## Objetivo

Implementar uma nova funcionalidade do Doc2Gen destinada à comparação preliminar entre documentos oficiais e suas respectivas minutas preenchidas.

Esta funcionalidade tem como objetivo **auxiliar a conferência humana**, identificando automaticamente diferenças estruturais e textuais mais evidentes. A decisão final continuará sendo realizada pelo operador.

Nesta primeira etapa, o sistema será implementado **apenas como uma biblioteca Python**, acompanhada de um script de linha de comando para testes.

No futuro, exatamente a mesma implementação será utilizada pela aplicação Django do Doc2Gen.

A arquitetura deve privilegiar reutilização e facilidade de evolução.

---

# Contexto

O Doc2Gen trabalha atualmente com diferentes tipos de documentos administrativos.

Inicialmente esta funcionalidade deverá atender:

- Termo de Referência
- Edital de Pregão
- Aviso de Contratação Direta (Dispensa)

Embora sejam documentos distintos, todos possuem uma estrutura organizada em seções ou capítulos.

Neste momento ainda não existe conhecimento suficiente para afirmar que cada tipo de documento necessitará de um comparador próprio.

Portanto, **não criar comparadores especializados nesta primeira versão.**

A comparação deverá ser completamente genérica.

Especializações poderão ser adicionadas futuramente caso se mostrem realmente necessárias.

---

# Princípios arquiteturais

A arquitetura deve separar claramente:

- leitura dos arquivos;
- normalização do texto;
- identificação da estrutura do documento;
- comparação;
- geração de relatório.

Cada módulo deverá possuir apenas uma responsabilidade.

---

# Conceito fundamental

Nesta implementação **não utilizar o conceito de "Cláusula" como entidade principal**.

Embora contratos utilizem cláusulas, outros documentos administrativos possuem capítulos, itens, seções ou tópicos.

Para tornar o comparador reutilizável, utilizar o conceito genérico de **Seção**.

Uma seção representa qualquer divisão lógica do documento.

Exemplo:

- CLÁUSULA PRIMEIRA
- ITEM 3
- CAPÍTULO II
- OBJETO
- JUSTIFICATIVA
- REQUISITOS DA CONTRATAÇÃO

Todos deverão ser tratados da mesma forma.

---

# Estrutura sugerida

```
doc2gen/

    analise_documental/

        __init__.py

        modelos.py

        comparacao.py

        normalizacao.py

        relatorio.py

        leitores/

            __init__.py

            docx.py

            pdf.py

        parser/

            __init__.py

            secoes.py

scripts/

    comparar_documento.py
```

O diretório `scripts` deverá conter apenas pequenos programas de execução.

Toda a lógica deverá permanecer dentro da biblioteca.

---

# Modelo de dados

Criar uma dataclass representando uma seção.

Exemplo:

```python
@dataclass
class Secao:

    identificador: str

    titulo: str

    texto: str
```

Também criar uma estrutura representando um documento.

```python
@dataclass
class Documento:

    nome: str

    secoes: list[Secao]
```

Também criar uma estrutura representando o resultado da comparação.

Exemplo:

```python
ResultadoComparacao
```

Esta estrutura deverá conter informações suficientes para geração de qualquer tipo de relatório.

---

# Responsabilidade dos módulos

## leitores/docx.py

Responsável exclusivamente por ler arquivos DOCX.

Recebe:

```
caminho do arquivo
```

Retorna:

```
texto bruto
```

Não realizar nenhuma outra atividade.

---

## leitores/pdf.py

Responsável exclusivamente por ler arquivos PDF.

Recebe:

```
caminho do arquivo
```

Retorna:

```
texto bruto
```

Não realizar:

- parser;
- comparação;
- normalização.

Biblioteca sugerida:

```
pdfplumber
```

---

# normalizacao.py

Recebe texto bruto.

Retorna texto normalizado.

Nesta primeira versão implementar apenas:

- remoção de espaços duplicados;
- normalização das quebras de linha;
- remoção de linhas vazias consecutivas;
- remoção de espaços nas extremidades.

Não alterar palavras.

Não remover conteúdo.

---

# parser/secoes.py

Responsável por transformar texto em um objeto Documento.

Recebe:

```
texto
```

Retorna:

```
Documento
```

Nesta primeira implementação utilizar expressões regulares simples para identificar seções.

O parser deverá ser facilmente extensível.

Não implementar regras específicas para Termo de Referência, Edital ou Aviso.

Caso não seja possível identificar seções, retornar o documento inteiro como uma única seção.

---

# comparacao.py

Responsável exclusivamente pela comparação.

Recebe:

```
Documento modelo

Documento minuta
```

Retorna:

```
ResultadoComparacao
```

A comparação deverá ocorrer entre seções equivalentes.

Nesta primeira versão implementar apenas:

- seções iguais;
- seções alteradas;
- seções ausentes;
- seções novas;
- percentual de similaridade.

Utilizar:

```
RapidFuzz
```

O comparador não deverá conhecer:

- PDF;
- DOCX;
- Django;
- regras jurídicas;
- contratos;
- pregão;
- dispensa.

Ele apenas compara dois documentos estruturados.

---

# relatorio.py

Recebe um ResultadoComparacao.

Produz um relatório textual.

Exemplo:

```
Documento modelo

24 seções

Documento analisado

23 seções

-----------------------------------

OK

Objeto

-----------------------------------

ALTERADA

Prazo

Similaridade: 91%

-----------------------------------

AUSENTE

Garantia Contratual

-----------------------------------

NOVA

Anexo Complementar
```

Nenhuma lógica de comparação deverá existir neste módulo.

No futuro poderão existir exportadores para:

- HTML;
- Markdown;
- JSON;
- PDF.

---

# Script

Criar:

```
scripts/comparar_documento.py
```

Uso esperado:

```
python scripts/comparar_documento.py modelo.docx minuta.pdf
```

Fluxo esperado:

1. Ler modelo.
2. Ler minuta.
3. Normalizar.
4. Extrair estrutura.
5. Comparar.
6. Gerar relatório.

O script apenas coordena essas chamadas.

Nenhuma lógica deverá permanecer nele.

---

# Tratamento de erros

Erros previsíveis deverão gerar mensagens amigáveis.

Exemplos:

- arquivo inexistente;
- PDF sem texto;
- DOCX inválido.

Evitar traceback para situações esperadas.

---

# Dependências

Utilizar preferencialmente apenas:

- python-docx
- pdfplumber
- rapidfuzz

Evitar dependências desnecessárias.

---

# Fora do escopo

Não implementar nesta versão:

- OCR;
- IA;
- LLM;
- comparação semântica;
- regras jurídicas;
- banco de dados;
- interface Django;
- API REST;
- exportação HTML;
- exportação PDF.

---

# Evolução prevista

Esta implementação deverá servir como núcleo para futuras funcionalidades do Doc2Gen.

Entre elas:

- validação de Termos de Referência;
- validação de Editais;
- validação de Avisos de Contratação Direta;
- aplicação de regras específicas para cada tipo documental;
- comparação semântica utilizando IA;
- validação automática de seções obrigatórias;
- geração de relatórios em HTML e PDF;
- integração com a interface Django.

Essas funcionalidades deverão ser implementadas como novas camadas sobre o comparador existente, sem necessidade de alterar significativamente sua arquitetura.

---

# Diretrizes importantes

## Não criar comparadores especializados

Nesta etapa não criar classes como:

- ComparadorTR
- ComparadorEdital
- ComparadorAviso

Ainda não existe conhecimento suficiente para justificar essa especialização.

A comparação deverá permanecer totalmente genérica.

Caso futuramente sejam identificadas diferenças significativas entre os tipos documentais, novas especializações poderão ser criadas preservando a implementação existente.

---

## Separar comparação de validação

O comparador deverá apenas identificar diferenças entre documentos.

Ele não deverá decidir se uma diferença representa erro.

Essa interpretação será responsabilidade de futuras camadas de validação.

---

# Critério de sucesso

Ao executar:

```
python scripts/comparar_documento.py modelo.docx minuta.pdf
```

o sistema deverá produzir um relatório contendo:

- quantidade de seções do modelo;
- quantidade de seções da minuta;
- seções iguais;
- seções alteradas;
- percentual de similaridade;
- seções ausentes;
- seções novas.

O principal objetivo desta implementação é estabelecer uma base sólida, genérica e reutilizável para as futuras funcionalidades de validação documental do Doc2Gen.

---

# Extração de Modelo Oficial para Especificação Estruturada (JSON)

## Objetivo

Implementar uma ferramenta capaz de transformar um modelo oficial em PDF em uma representação estruturada em JSON.

Esta representação será utilizada futuramente pelo Doc2Gen para validar minutas de documentos administrativos.

O objetivo desta implementação NÃO é comparar documentos.

Também NÃO é interpretar juridicamente o documento.

O objetivo é apenas representar, de forma estruturada, tudo aquilo que um ser humano consegue identificar visualmente no modelo.

O JSON produzido será posteriormente utilizado pelo comparador documental.

---

# Objetivo funcional

Receber:

```
Modelo.pdf
```

Produzir:

```
Modelo.json
```

---

# Arquitetura

A implementação deverá ser organizada como uma biblioteca reutilizável.

Criar um pequeno script apenas para execução.

```
doc2gen/

    analise_documental/

        extracao/

            leitor_pdf.py

            normalizacao.py

            parser_documento.py

            exportador_json.py

            modelos.py

scripts/

    extrair_modelo.py
```

---

# Fluxo

```
PDF

↓

Extração do texto

↓

Normalização

↓

Identificação da estrutura

↓

Representação interna

↓

JSON
```

---

# Responsabilidades

## leitor_pdf.py

Responsável apenas por extrair texto.

Utilizar preferencialmente:

- pdfplumber

ou

- PyMuPDF

Nenhuma interpretação deverá ocorrer aqui.

---

## normalizacao.py

Responsável por:

- normalizar espaços;
- normalizar quebras de linha;
- remover linhas vazias repetidas;
- preservar o conteúdo.

Não alterar palavras.

Não remover informações.

---

## parser_documento.py

Este módulo representa o núcleo da implementação.

Sua responsabilidade é interpretar o documento.

Ele deverá identificar:

- seções;
- títulos;
- blocos de texto;
- observações;
- placeholders;
- alternativas;
- condicionais.

O parser deverá ser heurístico.

Não utilizar IA.

---

# Modelo interno

Criar dataclasses.

## Documento

```python
Documento
```

Campos sugeridos:

- nome
- paginas
- secoes

---

## Secao

Campos sugeridos:

- identificador
- titulo
- texto
- tipo
- observacoes
- placeholders
- alternativas
- filhos

---

# Tipos de seção

Inicialmente identificar apenas quatro tipos.

## Obrigatória

Texto obrigatório.

Exemplo:

```
Objeto
```

---

## Condicional

Blocos precedidos por expressões como:

```
[INCLUIR...]

[CASO...]

[SE...]

```

O parser deverá armazenar:

- texto da condição;
- conteúdo associado.

---

## Alternativas

Identificar grupos contendo:

```
OU
```

Representar como:

```
tipo = alternativa
```

Cada alternativa deverá possuir seu próprio texto.

---

## Placeholder

Identificar padrões semelhantes a:

```
[...]

[Local]

[dia]

[mês]

[ano]

[R$]
```

Armazenar todos.

---

# Texto

Cada seção deverá armazenar:

- texto original;
- texto normalizado.

---

# JSON

O JSON deverá ser legível.

Exemplo simplificado:

```json
{
    "nome": "TR Serviços",

    "secoes": [

        {

            "identificador": "8.33",

            "titulo": "Participação de Cooperativas",

            "tipo": "condicional",

            "condicao": "INCLUIR CASO SEJA PERMITIDA A PARTICIPAÇÃO DE COOPERATIVA",

            "texto": "...",

            "placeholders": [],

            "alternativas": []

        },

        {

            "identificador": "9.1",

            "tipo": "alternativa",

            "alternativas": [

                {
                    "titulo": "Menor preço",
                    "texto": "..."
                },

                {
                    "titulo": "Maior desconto",
                    "texto": "..."
                },

                {
                    "titulo": "Orçamento sigiloso",
                    "texto": "..."
                }

            ]

        }

    ]
}
```

O formato poderá evoluir futuramente.

---

# Regras

O parser deverá preservar o texto.

Não deverá resumir.

Não deverá modificar redação.

Não deverá interpretar juridicamente.

O objetivo é apenas estruturar.

---

# Identificação de condicionais

Expressões iniciadas por:

```
[INCLUIR

[EXCLUIR

[CASO

[SE

[OBS
```

deverão ser armazenadas como observações da seção.

Sempre preservar o texto integral.

---

# Identificação de placeholders

Detectar conteúdos entre colchetes.

Exemplos:

```
[Local]

[ano]

[...]

[R$]

[número]
```

Todos deverão ser armazenados.

---

# Alternativas

Sempre que existir um grupo separado por:

```
OU
```

armazenar como uma única seção contendo múltiplas alternativas.

Não criar seções independentes.

---

# Exportador

O exportador deverá produzir JSON utilizando apenas a biblioteca padrão do Python.

Utilizar indentação para facilitar leitura.

---

# Script

Criar:

```
scripts/extrair_modelo.py
```

Uso esperado:

```
python scripts/extrair_modelo.py modelo.pdf
```

Resultado:

```
modelo.json
```

---

# Dependências

Preferencialmente:

- pdfplumber

ou

- PyMuPDF

Nenhuma outra dependência deverá ser adicionada sem necessidade.

---

# Fora do escopo

Não implementar:

- IA;
- OCR;
- comparação;
- validação jurídica;
- Django;
- banco de dados.

---

# Evoluções futuras

O JSON produzido nesta implementação será utilizado posteriormente por outro módulo responsável por:

- localizar seções correspondentes na minuta;
- verificar preenchimento de placeholders;
- identificar alternativa escolhida;
- validar inclusão ou exclusão de blocos condicionais;
- comparar textos;
- produzir relatório de conformidade.

Esta implementação deverá apenas construir uma representação estruturada do modelo oficial.

---


# Implementação do `django-oauth-usp` em uma aplicação Django

## Objetivo

Implementar autenticação de usuários da USP por meio da **Senha Única USP (OAuth)** utilizando o pacote [`uspdev/django-oauth-usp`](https://github.com/uspdev/django-oauth-usp).

A implementação deve ser integrada à aplicação Django existente, preservando sua arquitetura, seus modelos, suas URLs e suas funcionalidades atuais sempre que possível.

> **Importante:** antes de alterar o código, inspecione a estrutura atual do projeto, especialmente `settings.py`, `urls.py`, `requirements.txt`/`pyproject.toml`, `models.py`, templates, middleware e configuração de autenticação. Não assuma nomes de módulos ou diretórios que não existam.

---

## 1. Referência oficial

Repositório:

https://github.com/uspdev/django-oauth-usp

O pacote fornece autenticação OAuth com a Senha Única USP e também disponibiliza migrations e um `UserModel` próprio para armazenar os usuários. A documentação do projeto recomenda que as migrations do pacote sejam executadas antes das demais migrations, devido à dificuldade de alterar o `AUTH_USER_MODEL` depois que o projeto já possui migrations aplicadas.

A documentação atual do repositório informa os seguintes componentes principais:

- `django_oauth_usp.accounts` em `INSTALLED_APPS`;
- `OAuthUspMiddleware`;
- `AUTH_USER_MODEL = 'accounts.UserModel'`;
- `OAUTH_CALLBACK_ID`;
- `AUTHLIB_OAUTH_CLIENTS`;
- `REDIRECT_URI`;
- `ALLOWED_UNIDADES`;
- views `accounts_login` e `accounts_authorize`.

Não copie cegamente os exemplos do README: adapte-os à estrutura real da aplicação.

---

## 2. Regra principal: verificar o estado atual antes de implementar

Antes de modificar qualquer arquivo:

1. Identifique a versão do Python.
2. Identifique a versão do Django.
3. Verifique se o projeto já utiliza um `AUTH_USER_MODEL` customizado.
4. Verifique se existem migrations já aplicadas.
5. Verifique se existem modelos que possuem ForeignKey, OneToOneField ou ManyToManyField para `User`.
6. Verifique como o login atual funciona.
7. Verifique se existe `django.contrib.auth.urls`.
8. Verifique se existe middleware de autenticação próprio.
9. Verifique se a aplicação já possui configuração de ambiente por `.env`.
10. Verifique se o projeto utiliza Docker.
11. Verifique se há ambientes separados de desenvolvimento, homologação e produção.
12. Verifique as URLs e o domínio utilizado em cada ambiente.

### Não fazer

- Não substituir um `AUTH_USER_MODEL` existente sem analisar as migrations.
- Não apagar migrations existentes.
- Não recriar o banco de dados.
- Não colocar `client_secret` diretamente no código-fonte.
- Não commitar segredos.
- Não alterar dependências sem verificar compatibilidade.
- Não remover o mecanismo de login atual antes de confirmar que o OAuth USP funciona.
- Não assumir que o projeto está começando do zero.

---

# 3. Instalação

Adicionar o pacote ao mecanismo de dependências utilizado pelo projeto.

Preferir a instalação pelo PyPI, se o projeto utilizar pacotes publicados:

```bash
pip install django-oauth-usp
```

Se o projeto utilizar `requirements.txt`, adicionar a dependência nesse arquivo.

Se utilizar Poetry ou `pyproject.toml`, adicionar a dependência pelo mecanismo correspondente.

Depois, verificar quais dependências o pacote instala e se há conflitos com as versões existentes.

---

# 4. Configuração do `INSTALLED_APPS`

Adicionar:

```python
INSTALLED_APPS = [
    # ...
    'django_oauth_usp.accounts',
    # ...
]
```

Não duplicar o app caso ele já esteja presente.

---

# 5. Configuração do middleware

Adicionar:

```python
MIDDLEWARE = [
    # ...
    'django_oauth_usp.accounts.middleware.OAuthUspMiddleware',
    # ...
]
```

A posição do middleware deve ser avaliada em relação aos middlewares existentes.

Não remover `AuthenticationMiddleware` ou outros middlewares existentes sem verificar o funcionamento da aplicação.

Depois da alteração, confirmar que `request.user` continua funcionando normalmente.

---

# 6. Modelo de usuário

O pacote utiliza:

```python
AUTH_USER_MODEL = 'accounts.UserModel'
```

Porém, **esta é a parte mais importante da implementação**.

## 6.1 Se o projeto ainda não possui `AUTH_USER_MODEL`

Se o projeto for novo e ainda não houver migrations aplicadas que dependam do modelo padrão de usuário:

```python
AUTH_USER_MODEL = 'accounts.UserModel'
```

Adicionar essa configuração antes da primeira migration do projeto.

Executar as migrations conforme a documentação do pacote.

## 6.2 Se o projeto já possui migrations

Se o projeto já utiliza:

```python
django.contrib.auth.models.User
```

ou outro modelo de usuário, **não alterar automaticamente para `accounts.UserModel`**.

Primeiro mapear:

- modelos relacionados ao usuário;
- migrations;
- ForeignKeys;
- OneToOneFields;
- permissões;
- grupos;
- admin;
- referências diretas a `User`;
- código que utiliza `get_user_model()`;
- código que utiliza `settings.AUTH_USER_MODEL`.

Determinar a estratégia de migração antes de fazer qualquer alteração estrutural.

### Regra

Sempre preferir:

```python
from django.contrib.auth import get_user_model

User = get_user_model()
```

e referências por:

```python
settings.AUTH_USER_MODEL
```

em vez de importar diretamente:

```python
from django.contrib.auth.models import User
```

quando isso for aplicável ao código existente.

---

# 7. Configuração OAuth

As credenciais e identificadores da Senha Única USP ficarão no arquivo `.env` da aplicação.

**Não criar nomes alternativos para essas variáveis.** A implementação deve utilizar exatamente as seguintes chaves:

```env
SENHAUNICA_KEY=ime_helios
SENHAUNICA_SECRET=senha
SENHAUNICA_CALLBACK_ID=22
```

> Os valores acima representam a configuração fornecida para o ambiente da aplicação. O arquivo `.env` não deve ser versionado no Git.

O pacote `django-oauth-usp` documenta a configuração por meio de `OAUTH_CALLBACK_ID` e `AUTHLIB_OAUTH_CLIENTS`, com `client_id` e `client_secret`. A implementação deve fazer o mapeamento dessas configurações para as variáveis de ambiente `SENHAUNICA_*` definidas acima. citeturn0view0

## 7.1 Variáveis de ambiente obrigatórias

O arquivo `.env` deve conter:

```env
SENHAUNICA_KEY=ime_helios
SENHAUNICA_SECRET=senha
SENHAUNICA_CALLBACK_ID=22
```

As variáveis representam:

| Variável | Finalidade |
|---|---|
| `SENHAUNICA_KEY` | Client ID / chave da aplicação no OAuth USP |
| `SENHAUNICA_SECRET` | Client Secret / segredo da aplicação no OAuth USP |
| `SENHAUNICA_CALLBACK_ID` | Identificador da callback registrada no OAuth USP |

A aplicação Django deve ler essas variáveis do ambiente. Por exemplo, se o projeto utiliza `os.environ`:

```python
SENHAUNICA_KEY = os.environ["SENHAUNICA_KEY"]
SENHAUNICA_SECRET = os.environ["SENHAUNICA_SECRET"]
SENHAUNICA_CALLBACK_ID = os.environ["SENHAUNICA_CALLBACK_ID"]
```

Depois, fazer o mapeamento para a configuração esperada pelo `django-oauth-usp`, por exemplo:

```python
OAUTH_CALLBACK_ID = SENHAUNICA_CALLBACK_ID

AUTHLIB_OAUTH_CLIENTS = {
    "usp": {
        "client_id": SENHAUNICA_KEY,
        "client_secret": SENHAUNICA_SECRET,
    }
}
```

A configuração da rota de callback continua sendo feita conforme a estrutura de URLs da aplicação, por exemplo:

```python
REDIRECT_URI = "/auth/authorize"
```

O pacote documenta `REDIRECT_URI` como a rota utilizada pela view `accounts_authorize` e `ALLOWED_UNIDADES` como a lista de códigos de unidades autorizadas. citeturn0view0

### 7.2 `.env.example`

Caso seja criado um `.env.example`, ele deve conter somente os nomes das variáveis, sem credenciais reais:

```env
SENHAUNICA_KEY=
SENHAUNICA_SECRET=
SENHAUNICA_CALLBACK_ID=
```

Não substituir esses nomes por `OAUTH_CALLBACK_ID`, `USP_OAUTH_CLIENT_ID`, `USP_OAUTH_CLIENT_SECRET` ou outros nomes.

### 7.3 Segurança

O arquivo `.env`:

- não deve ser versionado no Git;
- deve estar incluído no `.gitignore`;
- não deve ser copiado para a imagem Docker;
- não deve aparecer em logs;
- não deve ser disponibilizado por nenhuma URL;
- não deve ser enviado ao frontend;
- não deve ter seu conteúdo incluído na documentação pública.

O valor de `SENHAUNICA_SECRET` é um segredo e nunca deve aparecer no código-fonte ou em templates.

Se o valor real de uma credencial já tiver sido exposto em um arquivo versionado, considerar essa credencial comprometida e providenciar sua substituição.

---

# 8. Cadastro da aplicação no OAuth USP

A implementação depende das credenciais OAuth fornecidas pela USP.

Obter/confirmar:

- `client_id`;
- `client_secret`;
- `callback_id`;
- URL de callback autorizada;
- unidades USP autorizadas, quando aplicável.

A URL de callback precisa corresponder exatamente ao endereço registrado no serviço OAuth da USP.

Exemplo:

```text
https://app.exemplo.usp.br/auth/authorize
```

Não confundir:

- URL de login da aplicação;
- URL de autorização OAuth;
- callback/redirect URI.

---

# 9. URLs

Adicionar as views fornecidas pelo pacote.

O README do projeto apresenta:

```python
urlpatterns = [
    path('login', accounts_login, name='login'),
    path('authorize', accounts_authorize, name='authorize'),
]
```

Primeiro localizar os imports corretos no pacote instalado.

O resultado esperado é ter uma rota de login semelhante a:

```text
/login
```

e uma rota de callback semelhante a:

```text
/auth/authorize
```

ou outra estrutura equivalente definida pela aplicação.

### Requisito

As URLs devem ser integradas ao `urls.py` existente sem quebrar as rotas atuais.

Preferir nomes de URL e `namespace` coerentes com o projeto.

---

# 10. Fluxo esperado

O fluxo de autenticação deve funcionar aproximadamente assim:

```text
Usuário
   |
   v
/login
   |
   v
Senha Única USP
   |
   v
OAuth USP
   |
   v
/auth/authorize
   |
   v
django-oauth-usp
   |
   +--> valida retorno OAuth
   |
   +--> identifica usuário USP
   |
   +--> verifica ALLOWED_UNIDADES
   |
   +--> cria/atualiza UserModel
   |
   v
Sessão Django autenticada
   |
   v
Aplicação
```

Após o login bem-sucedido:

```python
request.user.is_authenticated
```

deve ser `True`.

---

# 11. Dados disponibilizados pelo UserModel

Segundo o README do pacote, o `UserModel` disponibiliza métodos para obter informações como:

```python
user.get_full_name()
user.get_short_name()
user.email_user()
user.get_phone()
user.is_servidor()
user.get_funcao()
user.get_vinculo()
user.get_setor()
```

Antes de usar esses métodos na aplicação, verificar a implementação atual do pacote instalado e seus tipos/retornos.

Não duplicar informações já armazenadas pelo pacote sem necessidade.

---

# 12. Integração com autorização do Django

Depois da autenticação, verificar a compatibilidade com:

```python
@login_required
```

e:

```python
request.user
```

Também verificar:

- `is_staff`;
- `is_superuser`;
- grupos;
- permissões;
- Django Admin;
- decorators de autorização existentes.

Não assumir que autenticação OAuth significa autorização administrativa.

**Login USP não deve automaticamente conceder privilégios de administrador.**

---

# 13. Controle por unidade USP

O pacote possui:

```python
ALLOWED_UNIDADES
```

Esse parâmetro deve ser configurado conforme a necessidade da aplicação.

Exemplo:

```python
ALLOWED_UNIDADES = [CODIGO_UNIDADE]
```

Não inventar códigos.

Se a aplicação for destinada exclusivamente à FFCLRP, utilizar somente o código institucional efetivamente definido para essa aplicação.

Se houver necessidade de permitir usuários de outras unidades, documentar explicitamente cada código e seu motivo.

---

# 14. Migrations

Depois de confirmar a estratégia para `AUTH_USER_MODEL`, executar:

```bash
python manage.py makemigrations
python manage.py migrate
```

Porém, em uma aplicação existente, primeiro verificar o estado:

```bash
python manage.py showmigrations
```

e:

```bash
python manage.py makemigrations --check
```

Não executar comandos destrutivos.

Se a alteração de `AUTH_USER_MODEL` exigir migração complexa, parar a implementação automática e documentar o problema antes de prosseguir.

---

# 15. Testes

Criar ou atualizar testes para verificar pelo menos:

### Configuração

- Django inicia sem erro;
- `django_oauth_usp.accounts` está carregado;
- middleware está carregado;
- `AUTH_USER_MODEL` está correto quando aplicável.

### Autenticação

- usuário não autenticado é direcionado para login;
- rota de login existe;
- callback existe;
- usuário autenticado possui `request.user`;
- sessão é criada corretamente.

### Usuário USP

Verificar criação/atualização do usuário após retorno OAuth.

Verificar, quando disponíveis:

- nome;
- e-mail;
- telefone;
- vínculo;
- setor;
- função;
- informação de servidor.

### Restrição de unidade

Testar:

1. usuário pertencente a uma unidade permitida;
2. usuário pertencente a uma unidade não permitida.

O segundo caso deve ser rejeitado de maneira segura e amigável.

### Segurança

- segredo não aparece na resposta HTTP;
- segredo não aparece nos logs;
- callback inválido não autentica usuário;
- usuário não autenticado não acessa páginas protegidas;
- não existe bypass pela alteração de parâmetros da URL.

---

# 16. Teste manual

Depois dos testes automatizados:

1. acessar a página de login;
2. clicar em login USP;
3. autenticar na Senha Única;
4. retornar para a aplicação;
5. confirmar que o usuário está autenticado;
6. acessar uma página protegida;
7. verificar os dados de `request.user`;
8. sair da aplicação;
9. confirmar que a sessão foi encerrada;
10. testar novamente com usuário de unidade não autorizada, se houver essa regra.

---

# 17. Logout

Verificar como o logout atual da aplicação funciona.

O logout local deve:

- encerrar a sessão Django;
- impedir acesso às páginas protegidas;
- não deixar dados sensíveis na sessão.

Não implementar logout global da USP sem verificar se o pacote e o serviço OAuth realmente oferecem esse mecanismo.

---

# 18. Templates

Criar ou adaptar uma página de login simples.

Exemplo conceitual:

```html
<a href="{% url 'login' %}">
    Entrar com a Senha Única USP
</a>
```

Não criar um formulário solicitando senha USP.

A senha deve ser digitada exclusivamente no ambiente oficial da USP.

---

# 19. Tratamento de erros

Tratar de maneira amigável:

- falha de autenticação;
- callback inválido;
- usuário não autorizado;
- unidade não autorizada;
- erro de comunicação com OAuth;
- credenciais OAuth ausentes;
- configuração inválida.

Não mostrar:

- `client_secret`;
- tokens OAuth;
- stack traces;
- informações internas de configuração;
- respostas sensíveis do provedor.

Em produção, manter:

```python
DEBUG = False
```

---

# 20. Configuração de produção

Verificar:

```python
DEBUG = False
```

e configuração correta de:

```python
ALLOWED_HOSTS
CSRF_TRUSTED_ORIGINS
SESSION_COOKIE_SECURE
CSRF_COOKIE_SECURE
SECURE_PROXY_SSL_HEADER
```

quando aplicável à infraestrutura utilizada.

Se houver proxy reverso, Traefik, Nginx ou outro terminador TLS, verificar se Django reconhece corretamente HTTPS.

A callback OAuth deve usar HTTPS em produção.

---

# 21. Docker

Se a aplicação usar Docker:

- adicionar a dependência ao arquivo de dependências;
- reconstruir a imagem;
- não instalar manualmente somente dentro do container;
- disponibilizar as variáveis OAuth via ambiente/secrets;
- não copiar `.env` com segredos para a imagem;
- executar migrations no ambiente correto.

Exemplo:

```bash
docker compose build
docker compose up -d
```

Depois:

```bash
docker compose exec <servico-web> python manage.py migrate
```

Substituir `<servico-web>` pelo nome real do serviço.

---

# 22. Compatibilidade com banco existente

A implementação não deve apagar dados existentes.

Antes de alterar o modelo de usuário em produção:

1. fazer backup;
2. testar em ambiente de desenvolvimento;
3. testar em homologação;
4. validar migrations;
5. validar relacionamentos;
6. validar login;
7. somente depois planejar produção.

Se a aplicação já estiver em produção e utilizar o modelo padrão `auth.User`, a migração para `accounts.UserModel` deve ser tratada como uma tarefa específica de migração de dados e não como simples instalação de dependência.

---

# 23. Critérios de aceite

A implementação estará concluída quando:

- [ ] `django-oauth-usp` estiver instalado como dependência do projeto;
- [ ] `django_oauth_usp.accounts` estiver corretamente configurado;
- [ ] middleware estiver configurado;
- [ ] `AUTH_USER_MODEL` estiver definido corretamente ou a estratégia de integração com o modelo existente estiver documentada;
- [ ] migrations estiverem aplicadas sem perda de dados;
- [ ] credenciais OAuth estiverem configuradas exclusivamente por ambiente/secrets;
- [ ] callback OAuth estiver registrada corretamente;
- [ ] login pela Senha Única USP funcionar;
- [ ] usuário autenticado estiver disponível como `request.user`;
- [ ] `@login_required` funcionar;
- [ ] restrição `ALLOWED_UNIDADES` funcionar quando utilizada;
- [ ] logout funcionar;
- [ ] testes automatizados passarem;
- [ ] aplicação iniciar sem warnings/erros relacionados à autenticação;
- [ ] nenhuma credencial estiver versionada no Git;
- [ ] documentação da implementação estiver atualizada.

---

# 24. Comandos úteis

Verificar versão:

```bash
python --version
python -m django --version
```

Verificar migrations:

```bash
python manage.py showmigrations
```

Verificar migrations pendentes:

```bash
python manage.py makemigrations --check
```

Executar testes:

```bash
python manage.py test
```

Verificar configuração:

```bash
python manage.py check
```

Executar migrations:

```bash
python manage.py migrate
```

---

# 25. Estratégia para a IA que implementará esta tarefa

A IA deve trabalhar em etapas e não modificar tudo de uma vez.

## Etapa 1 — Inspeção

Identificar:

- estrutura do projeto;
- versão Django/Python;
- settings;
- URLs;
- modelo de usuário;
- migrations;
- dependências;
- mecanismo atual de login;
- ambiente/configuração.

## Etapa 2 — Plano

Antes de alterar o código, apresentar internamente um plano curto contendo:

1. arquivos que serão alterados;
2. arquivos que serão criados;
3. dependências;
4. alterações de configuração;
5. riscos relacionados ao `AUTH_USER_MODEL`;
6. estratégia de migrations;
7. testes necessários.

## Etapa 3 — Implementação

Implementar somente as alterações necessárias.

## Etapa 4 — Validação

Executar:

```bash
python manage.py check
python manage.py makemigrations --check
python manage.py test
```

Além de testes específicos de autenticação.

## Etapa 5 — Revisão

Verificar:

- secrets;
- URLs;
- middleware;
- migrations;
- permissões;
- templates;
- logs;
- documentação.

## Etapa 6 — Relatório final

Informar:

- arquivos modificados;
- arquivos criados;
- dependências adicionadas;
- variáveis de ambiente necessárias;
- migrations executadas;
- testes executados;
- eventuais pendências de configuração externa da USP.

---

# 26. Configuração que depende do administrador da USP

A IA não deve inventar credenciais OAuth.

Se as credenciais ainda não estiverem disponíveis, deixar claramente documentado que é necessário configurar no `.env`:

```env
SENHAUNICA_KEY=
SENHAUNICA_SECRET=
SENHAUNICA_CALLBACK_ID=
```

Os valores reais devem ser configurados posteriormente no ambiente de execução.

A implementação não deve inventar ou substituir os nomes dessas variáveis.

---

## Referências

- Projeto: https://github.com/uspdev/django-oauth-usp
- Documentação Django — Custom User Model: https://docs.djangoproject.com/en/stable/topics/auth/customizing/
- Django Authentication: https://docs.djangoproject.com/en/stable/topics/auth/


---

Especificação: Controle de Acesso por Lista de Usuários Autorizados
Contexto

O sistema Django já possui:

    Login de superusuário local funcionando (via createsuperuser).

    Login via Senha Única da USP funcionando, usando a biblioteca django-oauth-usp.

O objetivo agora é adicionar uma camada de autorização que restrinja o acesso apenas a usuários previamente cadastrados em uma lista gerenciável pelo banco de dados, através de uma interface visual (admin do Django).

Regras de negócio:

    Superusuários locais sempre têm acesso (não passam pela lista).

    Usuários autenticados via Senha Única só têm acesso se o seu número USP estiver na lista de autorizados e o registro estiver ativo.

    A lista deve ser gerenciável via interface visual (admin do Django).

    A revogação de acesso deve ter efeito imediato (mesmo para usuários já logados).

Tarefa 1: Criar o Modelo UsuarioAutorizado

Arquivo: accounts/models.py (crie o app accounts se não existir, ou use um app equivalente).
python

from django.db import models


class UsuarioAutorizado(models.Model):
    numero_usp = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Número USP",
        help_text="Número USP do usuário autorizado a acessar o sistema."
    )
    ativo = models.BooleanField(
        default=True,
        verbose_name="Ativo",
        help_text="Desmarque para revogar o acesso sem excluir o registro."
    )
    observacao = models.TextField(
        blank=True,
        null=True,
        verbose_name="Observação",
        help_text="Motivo da autorização ou qualquer outra anotação."
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Usuário Autorizado"
        verbose_name_plural = "Usuários Autorizados"
        ordering = ['numero_usp']

    def __str__(self):
        status = 'ativo' if self.ativo else 'inativo'
        return f"{self.numero_usp} ({status})"

Ações necessárias:

    Criar o app accounts (se não existir) e adicioná-lo ao INSTALLED_APPS.

    Rodar python manage.py makemigrations accounts e python manage.py migrate.

Tarefa 2: Registrar no Admin do Django

Arquivo: accounts/admin.py
python

from django.contrib import admin
from .models import UsuarioAutorizado


@admin.register(UsuarioAutorizado)
class UsuarioAutorizadoAdmin(admin.ModelAdmin):
    list_display = ('numero_usp', 'ativo', 'criado_em', 'atualizado_em')
    list_filter = ('ativo',)
    search_fields = ('numero_usp', 'observacao')
    list_editable = ('ativo',)
    readonly_fields = ('criado_em', 'atualizado_em')

Resultado esperado: o admin do Django passa a ter uma seção "Usuários Autorizados" onde é possível cadastrar, buscar, ativar/desativar e excluir autorizações.
Tarefa 3: Criar o Backend de Autenticação Customizado

Arquivo: accounts/backends.py
python

from django.contrib.auth.backends import ModelBackend
from .models import UsuarioAutorizado


class ListaPermitidaBackend(ModelBackend):
    """
    Backend que delega a autenticação para o próximo backend da lista
    (ex: django-oauth-usp) e, em seguida, verifica se o usuário está
    na lista de autorizados.

    Superusuários locais são sempre permitidos.
    """

    def authenticate(self, request, **kwargs):
        # Delega para o próximo backend (ex: OAuthUspBackend)
        user = super().authenticate(request, **kwargs)

        if user is None:
            return None

        # Superusuário local sempre tem acesso
        if user.is_superuser:
            return user

        # Verifica se o número USP está na lista de autorizados e ativo
        # ATENÇÃO: ajustar o campo 'username' conforme o modelo da django-oauth-usp.
        # Verifique em: django_oauth_usp/models.py qual campo guarda o número USP.
        if not UsuarioAutorizado.objects.filter(
            numero_usp=user.username,
            ativo=True
        ).exists():
            return None

        return user

⚠️ Ponto crítico de verificação:
Antes de finalizar, é obrigatório inspecionar o modelo de usuário fornecido pela django-oauth-usp para confirmar em qual campo o número USP é armazenado. Pode ser:

    user.username

    user.numero_usp

    Outro campo customizado

Ajuste o filtro do backend de acordo. Se necessário, use getattr(user, 'numero_usp', user.username).
Tarefa 4: Configurar AUTHENTICATION_BACKENDS

Arquivo: settings.py

Adicione (ou ajuste) a configuração, garantindo que o ListaPermitidaBackend venha antes do backend da django-oauth-usp:
python

AUTHENTICATION_BACKENDS = [
    'accounts.backends.ListaPermitidaBackend',
    'django_oauth_usp.backends.OAuthUspBackend',  # confirmar caminho exato
    'django.contrib.auth.backends.ModelBackend',  # opcional, para login padrão
]

⚠️ Verificação: confirme o caminho exato do backend da django-oauth-usp na documentação ou no código-fonte instalado (pip show django-oauth-usp + inspeção do pacote).
Tarefa 5: Criar Middleware de Revogação Imediata

Isso garante que, se um usuário for removido ou desativado da lista, ele perca o acesso imediatamente, mesmo que já esteja logado.

Arquivo: accounts/middleware.py
python

from django.contrib.auth import logout
from django.shortcuts import redirect
from .models import UsuarioAutorizado


class VerificaAutorizacaoMiddleware:
    """
    Middleware que verifica, a cada requisição, se o usuário autenticado
    ainda está na lista de autorizados. Superusuários são isentos.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and not request.user.is_superuser:
            if not UsuarioAutorizado.objects.filter(
                numero_usp=request.user.username,
                ativo=True
            ).exists():
                logout(request)
                return redirect('login')  # ajustar conforme a URL de login do projeto

        return self.get_response(request)

Adicionar em settings.py:
python

MIDDLEWARE = [
    # ... middlewares existentes ...
    'accounts.middleware.VerificaAutorizacaoMiddleware',
]

⚠️ Ponto de atenção: o middleware deve ser posicionado depois do AuthenticationMiddleware do Django, pois depende de request.user.
Tarefa 6: Reforço na View de Callback (Recomendado)

Como o fluxo OAuth pode não passar pelo authenticate() tradicional em todos os casos, recomenda-se também reforçar a verificação na view de callback da django-oauth-usp. Duas abordagens possíveis:

Opção A — Sobrescrever a view de callback:
Se a django-oauth-usp permitir, crie uma view própria que chame a original e adicione a verificação antes de login(request, user). Se não permitir, use a Opção B.

Opção B — Confiar no middleware:
O middleware da Tarefa 5 já cobre o caso de um usuário logado sem autorização, redirecionando-o para o login. Isso é suficiente na maioria dos casos.
Checklist de Implementação

    □

    App accounts criado e em INSTALLED_APPS.
    □

    Modelo UsuarioAutorizado criado e migrado.
    □

    Modelo registrado no admin com list_editable para ativo.
    □

    Backend ListaPermitidaBackend criado.
    □

    Campo do número USP no modelo da django-oauth-usp confirmado (ajustar backend se necessário).
    □

    AUTHENTICATION_BACKENDS configurado na ordem correta.
    □

    Middleware VerificaAutorizacaoMiddleware criado e registrado.
    □

    Testes:
        □

        Superusuário local consegue logar normalmente.
        □

        Usuário da USP na lista e ativo consegue logar.
        □

        Usuário da USP fora da lista é bloqueado.
        □

        Usuário da USP na lista mas inativo é bloqueado.
        □

        Revogação de acesso (desativar na lista) derruba a sessão do usuário na próxima requisição.

Observações Finais para a IA

    Não modificar o código da biblioteca django-oauth-usp. Toda a customização deve ser feita na aplicação Django.

    Verificar o modelo de usuário da django-oauth-usp antes de assumir que o número USP está em user.username. Ajustar o backend e o middleware conforme necessário.

    Manter a separação de responsabilidades: autenticação via django-oauth-usp, autorização via app accounts.

    Garantir que superusuários locais nunca sejam bloqueados pela lista, nem pelo backend, nem pelo middleware.

    Se o projeto já tiver um app para autenticação, integrar o código lá em vez de criar um novo app accounts.