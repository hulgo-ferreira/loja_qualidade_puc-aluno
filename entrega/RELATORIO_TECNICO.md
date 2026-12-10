# Relatório Técnico — Projeto Final

**Aluno:** Hulgo (prefere ser chamado de Hugo)  
**Matrícula:** 1665084  
**Sistema:** Windows 10 Home Single Language, build 19045  
**Python:** 3.14.4  
**Cenário:** Loja Qualidade — cenário oficial do Projeto Final  
**Semente:** 20260615  
**Data de início:** 08/12/2026 às 21:36  
**Data do relatório:** 10/12/2026  
**Modelo:** risk-logreg-v1

## 1. Identificação e objetivo

Este relatório consolida a execução do Projeto Final da disciplina Engenharia de Qualidade com IA e Análise de Dados. O objetivo foi analisar dados sintéticos, interpretar um modelo de risco, revisar e executar casos de teste e recomendar uma release simulada para CAND-A, CAND-B e CAND-C.

Os dados são inteiramente fictícios. Não foram enviados ao laboratório nem à ferramenta de IA dados pessoais reais, credenciais ou informações confidenciais.

## 2. Dados e indicadores

A preparação foi registrada como **DATA-8be7805768e8474ba54362c66cefac0e**.

| Problema | Quantidade | Tratamento |
|---|---:|---|
| IDs de registros duplicados | 10 | Remoção pelo `record_id` no tratado, preservando o bruto |
| Valores de churn ausentes | 12 | Imputação pela mediana do módulo cupons no tratado |
| Vínculos de defeitos inconsistentes | 6 | Marcação `link_consistent=False` e preservação para auditoria |
| Correções declaradas sem teste | 41 | Não elevadas automaticamente para correção verificada |

Para o módulo atribuído, **cupons**, no período das versões 1 a 20:

- churn bruto e tratado: 4.763 linhas, representando linhas adicionadas e removidas;
- frequência: 97 commits distintos;
- defeitos: 5 versões com rótulo de defeito para a próxima versão;
- correções declaradas: 2;
- correções verificadas no histórico tratado: 2.

Churn, frequência e defeitos são unidades diferentes. Churn não mede quantidade de commits, frequência não mede volume de linhas e a contagem absoluta de defeitos não é uma densidade. O tratamento melhora consistência e rastreabilidade, mas não transforma dados sintéticos em evidência de produção.

## 3. Modelo de risco

O modelo usa regressão logística e separa os dados por versão:

- treino: versões 1–14;
- validação: versões 15–17;
- teste final: versões 18–20;
- corte geral: versão 21.

Não houve embaralhamento temporal. Os atributos existem no fechamento da versão `v`; o rótulo `defect_next_version` só é conhecido em `v+1` e não entrou no treinamento ou na inferência.

| Conjunto | Matriz TN, FP / FN, TP | Precisão | Recall | F1 |
|---|---|---:|---:|---:|
| Validação | 66, 42 / 15, 27 | 0,391304 | 0,642857 | 0,486486 |
| Teste final | 75, 26 / 21, 28 | 0,518519 | 0,571429 | 0,543689 |
| Linha de base | 101, 0 / 49, 0 | 0,000000 | 0,000000 | 0,000000 |

O recall de validação de 64,29% indica que o modelo encontrou cerca dessa proporção dos positivos reais, mas com 42 falsos positivos. No teste final, a precisão foi de 51,85%, o recall de 57,14% e o F1 de 54,37%. A linha de base não encontrou nenhum positivo. O teste final não foi usado para ajustar limiar ou hiperparâmetros.

Limiar operacional do Gate: 0,80.

| Candidato | Módulos alterados | Escores | Resultado contra o limiar |
|---|---|---|---|
| CAND-A | cupons, carrinho | 0,091647; 0,091647 | abaixo |
| CAND-B | cupons, carrinho, estoque, checkout | 0,978231 em todos | acima |
| CAND-C | checkout | 0,999724 | acima |

O escore é uma estimativa sintética e não uma probabilidade calibrada de produção. Associação não demonstra causa. No contexto deste projeto, ele orienta investigação e prioridade, não culpa pessoas nem prova que uma falha ocorrerá.

## 4. Casos gerados pela IA e revisão humana

A ferramenta utilizada foi GitHub Copilot, MAI Code 2 Flash. O prompt completo e a resposta bruta estão em `entrega/03_casos_ia/prompt_completo.txt` e `entrega/03_casos_ia/resposta_bruta.txt`.

### 4.1 IA-EST-LIMITE-ACEITO

- Requisito: REQ-EST-001.
- Base do oráculo: quantidade igual ao estoque é aceita; só excedente é rejeitado.
- Entradas: `stock=5`, `quantity=5`.
- Esperado derivado antes da execução: `accepted=true`, `stock_after=5`.
- Resultado no CAND-B, RUN-f2ac2ee0afd5422dbd7944cf64cee58f: falhou. Observado: pedido confirmado, `stock_after=0`.
- Resultado no CAND-A, RUN-c8c51264e2f14a5f89bf5b8f2754ac00: falhou pelo mesmo motivo.

A aprovação de quantidade igual ao estoque foi observada, mas o campo `stock_after` não correspondeu ao esperado do caso. Por isso, o caso não prova defeito no aceite em si; ele evidencia uma divergência na interpretação operacional de `check_stock` como verificação ou fechamento.

### 4.2 IA-CUP-TETO-PUC20

- Requisito: REQ-CUP-002.
- Base do oráculo:
  - subtotal = 10.000 × 3 = 30.000 centavos;
  - desconto percentual bruto = 30.000 × 20 // 100 = 6.000;
  - teto PUC20 = 5.000;
  - total = 30.000 − 5.000 = 25.000.
- Resultado no CAND-A, RUN-c8c51264e2f14a5f89bf5b8f2754ac00: passou.
- Resultado no CAND-B, RUN-f2ac2ee0afd5422dbd7944cf64cee58f: falhou. Observado: desconto 20, total 29.980.

O esperado não foi copiado do observado. A divergência no CAND-B é incompatível com REQ-CUP-002. A aprovação no CAND-A não prova correção em todos os candidatos.

### 4.3 T-FRACO-DESCONTO × T-CUP-PERCENTUAL

A suíte obrigatória contém **T-CUP-PERCENTUAL**, derivado de REQ-CUP-002, com subtotal de 10.000, desconto de 2.000 e total de 8.000. O identificador **T-FRACO-DESCONTO não consta** em `seed_demo.py`, nos arquivos de evidências exportados, no histórico de execuções nem em `casos.json`. Portanto, não é possível comparar observacionalmente esses dois casos nesta entrega.

Cobertura alta não prova oráculo forte. Uma alta porcentagem indica que linhas de implementação foram executadas, não que as expectativas cobrem todas as fronteiras, mínimos, tetos, truncamentos ou cenários relevantes. T-CUP-PERCENTUAL verifica uma situação simples, mas não substitui casos que testem teto, mínimo, cupom expirado e diferença entre desconto percentual/fixo.

## 5. Evidências dos candidatos e Quality Gate

### CAND-A

- Suíte completa: RUN-486a4b1a9a9846989202ecc8f34d27d3;
- resultado: 10/10 testes aprovados;
- cobertura: 129/145 linhas, 84,42%;
- Gate: GATE-1f37c62d07ad4edb812ce5baca980707;
- estado: APROVADO.

Regras: nenhum defeito crítico; testes aprovados; cobertura acima de 80%; cinco correções verificadas; risco 0,091647 nos módulos cupons e carrinho; integridade compatível.

### CAND-B

- Suíte completa: RUN-188ffa72fb734af0824667f144a29c16;
- resultado: 5 aprovados e 5 reprovados;
- cobertura: 122/145 linhas, 78,89%;
- Gate: GATE-74252bc0ca77424caa79973da1dd4920;
- estado: BLOQUEADO.

Falhas: BUG-003 aberto; cupom expirado, percentual, limite de estoque, idempotência e recálculo reprovados/não aprovados; risco 0,978231 em todos os módulos alterados.

### CAND-C

- Suíte completa: RUN-215022ea1fd24856a1a088f8cd550eb3;
- resultado: 10/10 testes aprovados;
- cobertura: 129/145 linhas, 84,42%;
- Gate: GATE-545f2333b6ed4221bc2278550a7c9f76;
- estado: BLOQUEADO.

A cobertura e os testes passaram, mas o risco de checkout foi 0,999724, acima do limiar 0,80.

## 6. Evidência ausente após reset

Após o reset:

- GATE-c881ce63a27443aaa04a591ca05aefd4: EVIDENCIAS_INSUFICIENTES;
- faltavam execução completa, cobertura, integridade e comparações das correções;
- RUN-f78a70b68f1b4038a67819a697fb3a8f supriu a suíte, cobertura e integridade do CAND-A;
- GATE-1099668af55b4e7aa233136d77b65894 permaneceu insuficiente por falta das comparações de correções;
- RUN-4783bfeaf8ea4e1d9fa2e9327f69b6fa no CAND-B forneceu a comparação necessária;
- GATE-cb13afc770da479b8925013d9e7df968 ficou APROVADO com cinco correções verificadas.

“Ausente” significa que não existe dado suficiente para decisão. Não é aprovação, nem reprovação. “Não aplicável” significa que a regra não se aplica ao candidato, como correções declaradas no CAND-B.

## 7. Confrontação das respostas do Assistente

### Por que a release foi bloqueada?

Para CAND-B, GATE-74252bc0ca77424caa79973da1dd4920 confirma defeito crítico, cinco testes reprovados/não executados, cobertura inferior a 80% e risco acima do limiar. Para CAND-C, o mesmo Gate confirma que os testes e a cobertura passaram, mas o risco predito bloqueou. As respostas estão coerentes com as evidências.

### Qual módulo investigar primeiro?

No CAND-B e no CAND-C, os maiores escores foram acima de 0,978. Porém, o assistente informa corretamente que isso é prioridade estatística, não causa comprovada. O módulo não deve ser culpado sem investigação técnica.

### Quais evidências faltam?

Após o reset, GATE-c881ce63a27443aaa04a591ca05aefd4 registrou execução, cobertura, integridade e comparações de correção como ausentes. A comparação foi suprida apenas com execuções compatíveis nos cenários defeituoso e corrigido.

### Limitação da cobertura

A cobertura mede linhas executadas de `loja.domain` e `loja.services`. Não mede qualidade do oráculo. O CAND-B apresentou 78,89%, abaixo do limite; CAND-A e CAND-C 84,42%, acima do limite, mas isso não substitui análise de defeitos e risco.

## 8. Recomendação de release

**Recomendação: liberar CAND-A em simulação; bloquear CAND-B e CAND-C.**

CAND-A foi aprovado pelo Gate pós-reset em GATE-cb13afc770da479b8925013d9e7df968, com todos os testes obrigatórios aprovados, cobertura de 84,42%, correções verificadas e escores abaixo de 0,80.

CAND-B foi bloqueado por múltiplas razões independentes: defeito crítico, falhas obrigatórias, cobertura abaixo do mínimo e risco acima do limiar.

CAND-C teve boa cobertura e testes, mas o escore de checkout 0,999724 bloqueou a release. Antes de uma release real, seriam necessários teste integrado, monitoramento, critérios de rollback e validação do modelo com dados reais.

## 9. Uso responsável da IA

Ferramenta: GitHub Copilot, MAI Code 2 Flash. A IA auxiliou na geração dos casos e na redação técnica. Não recebeu dados pessoais reais, senha, CPF, cartão ou informação sigilosa. O JSON foi validado pelo schema e revisado antes da execução. Nenhum código recebido da IA foi executado.

Verificações humanas realizadas:

- confirmação dos requisitos atribuídos;
- cálculo manual do subtotal, desconto e teto;
- comparação antes da execução;
- revisão do schema e dos identificadores;
- execução em dois candidatos diferentes;
- confronto dos RUNs e Gate com os arquivos de evidências;
- preservação da resposta bruta sem uso do observado como oráculo;
- revisão da recomendação de release.

## 10. Reflexão crítica

### O resultado esperado foi deduzido do requisito ou copiado do observado?

Foi deduzido dos requisitos. Antes da execução, REQ-EST-001 fundamentou a aceitação da quantidade igual ao estoque e REQ-CUP-002 fundamentou o cálculo, o teto e o total. Os valores não foram ajustados ao observado.

### Cobertura alta prova oráculo forte?

Não. Cobertura alta prova execução de linhas, não qualidade das expectativas. T-CUP-PERCENTUAL possui oráculo derivado de REQ-CUP-002, mas não verifica todas as fronteiras. T-FRACO-DESCONTO não existe nesta evidência local e, portanto, não pode ser usado como comparação factual. Cobertura não substitui revisão de requisitos, bordas e cenários.

### Cuidados éticos e LGPD

Como o projeto trabalha com dados fictícios, não foram enviados dados pessoais reais. Em dados reais, seriam necessárias finalidade definida, minimização, base legal, avaliação de compartilhamento com terceiro e possível transferência internacional, prazo de retenção, direitos dos titulares, segurança e revisão contratual da IA. O escore não deve ser usado para avaliar pessoas nem como decisão automática. O humano mantém responsabilidade pela recomendação e o sistema apenas informa prioridades.

## 11. Limitações

- dados inteiramente sintéticos;
- modelo não calibrado para produção;
- escore estatístico não demonstra causalidade;
- cobertura limitada ao escopo didático `loja.domain` e `loja.services`;
- casos próprios limitados a dois requisitos;
- comparação com T-FRACO-DESCONTO indisponível nesta base;
- execução simulada sem validação de produção ou impacto real.

## 12. Conclusão

A evidência disponível sustenta a liberação simulada de CAND-A e o bloqueio de CAND-B e CAND-C. CAND-A também deve ser submetido a testes integrados e monitoramento antes de uma decisão real. Cobertura, risco e resultados de testes são evidências complementares, não substituem oráculo, revisão humana e responsabilidade decisória.
