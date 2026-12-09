# 01 — Dados e indicadores

Limite sugerido: 900 palavras. Cite o identificador `DATA-...` da sua preparação de dados (tela *Dados*).

## 1. Problemas encontrados nos dados brutos e decisão de tratamento

Identificador da preparação: DATA-8be7805768e8474ba54362c66cefac0e

| Problema | Onde observei (tela ou arquivo) | Quantidade | Decisão (preservar, corrigir, marcar) e justificativa |
|---|---|---|---|
| IDs de registros duplicados | Tela Dados e `data/raw/module_versions.csv` | 10 IDs duplicados no conjunto bruto; no módulo cupons houve a duplicidade `SIM-MV-1202` | Remover duplicidades pelo `record_id` no arquivo tratado, preservando o bruto. Evita contar duas vezes o mesmo registro, sem apagar a evidência original. |
| Valores de churn ausentes | Tela Dados e `data/raw/module_versions.csv` | 12 registros | Preservar o dado bruto e imputar somente o churn ausente pela mediana do módulo no tratado. Não preencher rótulos ou outros campos; a marca `churn_imputed=True` mantém a rastreabilidade. |
| Vínculos de defeitos inconsistentes | Tela Dados e `data/treated/module_versions.csv` | 6 registros | Marcar a inconsistência com `link_consistent=False` e preservar o registro para auditoria. Não considerar o vínculo como correção verificada sem defeito, teste e vínculo coerentes. |
| Correções declaradas sem teste | Tela Dados e dados brutos/tratados | 41 registros declararam fix sem teste | Preservar a declaração e não elevá-la automaticamente para correção verificada. Só `fix_verified=True` quando há defeito, teste vinculado e vínculo coerente. |

## 2. As quatro leituras do módulo atribuído

Módulo: cupons · Janela: versões 1 a 20. Valores brutos e tratados calculados nos arquivos CSV; a tela *Métricas* confirmou os totais tratados.

### Leitura 1 — Churn

- Valor bruto: 4.763 linhas (após deduplicar o `record_id` repetido `SIM-MV-1202`; bruto completo sem deduplicação: 4.957) · Valor tratado: 4.763 linhas
- Como calculado: soma de `churn_lines` das versões 1–20. O tratado não imputou churn para cupons.
- O que significa: representa o volume acumulado de linhas adicionadas e removidas no módulo cupons nesse período.
- O que NÃO significa: não mede perda de clientes, quantidade de commits ou densidade de defeitos.

### Leitura 2 — Frequência de mudanças

- Valor bruto: 97 commits distintos (também 97 pelo somatório de `commit_frequency` após deduplicar `SIM-MV-1202`) · Valor tratado: 97 commits distintos
- Como calculado: contagem de `commit_id` distintos em `data/raw/change_events.csv` para cupons nas versões 1–20; os 97 IDs também estão registrados sem duplicação no conjunto tratado.
- O que significa: indica quantas mudanças de código distintas foram registradas no módulo cupons na janela.
- O que NÃO significa: não representa volume de linhas alteradas, nem é uma taxa ou densidade.

### Leitura 3 — Defeitos

- Valor bruto: 5 rótulos de defeito · Valor tratado: 5 rótulos de defeito
- Como calculado: contagem de linhas cupons com `defect_next_version=1` ou `defect_id` preenchido nas versões 1–20. Foram contados rótulos, não os registros ou linhas.
- O que significa: indica que cinco versões do módulo cupons apresentaram registro de defeito para a próxima versão.
- O que NÃO significa: não é densidade, percentual ou taxa de defeitos por tamanho do código.

### Leitura 4 — Correção declarada × correção verificada

- Declaradas: 2 · Verificadas: 2
- Como calculado: nas versões 1–20, cupons teve `declared_fix=True` nas versões 6 e 10. Ambas possuem defeito de origem, `linked_test` e vínculo coerente no tratado, e foram marcadas `fix_verified=True`.
- O que significa: duas afirmações de correção têm evidência de vínculo coerente com defeito e teste no histórico tratado.
- O que NÃO significa: duas declarações não são prova isolada de ausência futura de defeitos. Uma declaração sem teste não deveria ser tratada como correção verificada.

## 3. Como as leituras se relacionam sem se confundirem

Churn de 4.763 linhas e frequência de 97 commits distintos mostram alteração de código em diferentes unidades: linhas modificadas e mudanças distintas. Frequência não substitui o churn, e nenhum dos dois prova defeito por si só. Os cinco defeitos registrados são uma contagem absoluta, não uma densidade relacionada ao tamanho do módulo. Entre as duas correções declaradas, os vínculos tratados foram verificados para ambas, mas isso não elimina a possibilidade de outros defeitos ou limitações no histórico sintético. O tratamento tornou os dados consistentes; não altera nem comprova a realidade dos dados brutos.
