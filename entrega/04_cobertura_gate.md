# 04 — Cobertura e Quality Gate

Limite sugerido: 900 palavras.

## Regras e estados do Gate

A configuração usa cobertura mínima de 80,00% e limiar de risco de 0,80. As regras avaliadas são: defeitos críticos, testes obrigatórios, cobertura, correções declaradas, risco predito e integridade das evidências. Um estado final **APROVADO** exige todas as regras aplicáveis aprovadas e nenhuma evidência ausente; **BLOQUEADO** ocorre quando ao menos uma regra é reprovada; **INSUFICIENTE** ocorre quando não há reprovação direta, mas falta evidência necessária. Cada regra pode estar `pass` (aprovada), `fail` (reprovada), `missing` (evidência ausente) ou `na` (não aplicável). O status `na` significa que a regra não se aplica ao candidato, como correções declaradas no CAND-B, e não significa ausência de dados.

## Candidatos

### CAND-A

- Execução completa (RUN-486a4b1a9a9846989202ecc8f34d27d3): 129/145 linhas cobertas, 84,42%.
- Avaliação do Gate (GATE-1f37c62d07ad4edb812ce5baca980707) e estado final: APROVADO.
- Regras determinantes: não há defeitos críticos abertos; os 10 testes obrigatórios passaram; a cobertura superou 80%; as cinco correções declaradas foram reproduzidas e verificadas; cupons e carrinho tiveram escore 0,091647, abaixo de 0,80; a execução, o cenário, as revisões e o modelo eram compatíveis.

### CAND-B

- Execução completa (RUN-188ffa72fb734af0824667f144a29c16): 122/145 linhas cobertas, 78,89%.
- Avaliação do Gate (GATE-74252bc0ca77424caa79973da1dd4920) e estado final: BLOQUEADO.
- Regras determinantes: BUG-003 está aberto; cinco testes obrigatórios foram reprovados ou não executados; a cobertura ficou abaixo de 80%; não declara correções, portanto a regra ficou `na`; cupons, carrinho, estoque e checkout tiveram escore 0,978231, acima de 0,80; a integridade das evidências passou.

### CAND-C

- Execução completa (RUN-215022ea1fd24856a1a088f8cd550eb3): 129/145 linhas cobertas, 84,42%.
- Avaliação do Gate (GATE-545f2333b6ed4221bc2278550a7c9f76) e estado final: BLOQUEADO.
- Regras determinantes: não há defeitos críticos abertos; os 10 testes obrigatórios passaram; a cobertura superou 80%; as cinco correções declaradas foram reproduzidas e verificadas; checkout teve escore 0,999724, acima de 0,80; por isso o risco predito reprovou apesar das demais regras passarem.

## Cobertura: o que o número diz e o que não diz

A cobertura foi medida pelo aplicativo no escopo `loja.domain` e `loja.services`, somando linhas cobertas sobre o total considerado em cada execução completa. Os 84,42% mostram que a suíte obrigatória alcançou 129 das 145 linhas nesses módulos; os 78,89% mostram 122 das 145 linhas no CAND-B. Esse percentual não é uma cobertura Python global nem substitui métricas externas. Cobertura não prova qualidade do oráculo: uma linha coberta pode conter uma expectativa incompleta ou incorreta, e um caso aprovado não demonstra que o resultado esperado deriva corretamente do requisito.

## Evidência ausente (etapa 6)

- Avaliação do Gate após o reset (GATE-..., do arquivo `evidencias_pos_reset.json`): <<PREENCHER>>
- Regras com evidência ausente e o que faltava: <<PREENCHER>>
- Diferença entre "ausente" e "não aplicável" e por que ausente nunca equivale a aprovado: <<PREENCHER>>
- Ação que supriu a evidência e novo estado: <<PREENCHER>>
