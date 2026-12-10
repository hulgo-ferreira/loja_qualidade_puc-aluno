# 05 — Decisão de release

Limite sugerido: 700 palavras.

## Recomendação

| Candidato | Recomendação (liberar / bloquear / liberar com condições) | Evidência principal (ID) |
|---|---|---|
| CAND-A | Liberar | GATE-cb13afc770da479b8925013d9e7df968; RUN-f78a70b68f1b4038a67819a697fb3a8f |
| CAND-B | Bloquear | GATE-74252bc0ca77424caa79973da1dd4920; RUN-188ffa72fb734af0824667f144a29c16 |
| CAND-C | Bloquear | GATE-545f2333b6ed4221bc2278550a7c9f76; RUN-215022ea1fd24856a1a088f8cd550eb3 |

**Candidato recomendado para a release (ou "nenhum"):** CAND-A.

## Justificativa baseada em evidências

No estado pós-reset, CAND-A alcançou GATE-cb13afc770da479b8925013d9e7df968 com estado APROVADO. A suíte completa RUN-f78a70b68f1b4038a67819a697fb3a8f teve 10 de 10 testes obrigatórios aprovados e cobertura de 84,42%; não havia defeitos críticos abertos; as correções declaradas foram verificadas após a comparação com CAND-B; cupons e carrinho tiveram risco 0,091647, abaixo do limiar 0,80. CAND-B ficou BLOQUEADO em GATE-74252bc0ca77424caa79973da1dd4920: cinco testes obrigatórios falharam ou não foram executados, cobertura ficou em 78,89%, BUG-003 estava aberto e os módulos alterados tiveram risco 0,978231. CAND-C ficou BLOQUEADO em GATE-545f2333b6ed4221bc2278550a7c9f76: embora testes, cobertura de 84,42% e correções passassem, checkout teve risco 0,999724, acima do limiar.

## Riscos residuais

O risco residual do CAND-A é que o modelo usa dados sintéticos e o escore não é probabilidade calibrada. Também não foi executada análise de produção real, nem foi possível confirmar desempenho além dos testes obrigatórios e dos casos próprios. CAND-B apresenta risco comercial por defeito crítico aberto e baixa cobertura. CAND-C apresenta risco de módulo de checkout acima do limite, mesmo com boa cobertura.

## Limitações da análise

Os dados são sintéticos, o modelo não foi validado para produção e o escore é associativo, não causal. O percentual de cobertura mede linhas consideradas em `loja.domain` e `loja.services`, não garante ausência de defeitos nem qualidade do oráculo. Os dois casos próprios são limitados em escopo e não cobrem todos os requisitos da loja. Os resultados dependem das revisões, dos cenários e das execuções registradas nesta máquina.

## Pendências antes de uma release real

Antes de uma release real, seria necessário investigar BUG-003 em CAND-B, revisar os módulos de alto risco e executar testes adicionais orientados por requisitos não cobertos. CAND-C deveria reduzir ou justificar o risco de checkout, repetir os testes em ambiente compatível e revisar o Gate. CAND-A deveria passar por testes de integração, aprovação de produto/negócio, monitoramento pós-release e definição de critérios de rollback. Também seria necessário validar novamente o modelo com dados reais e calibrados.
