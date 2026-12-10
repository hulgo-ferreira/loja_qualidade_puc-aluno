# 02 — Modelo de risco

Limite sugerido: 600 palavras. Todos os números vêm da tela *Predição* ou de `artifacts/model/metadata.json`.

## 1. Corte temporal

O modelo usa as versões 1–14 para treino, 15–17 para validação e 18–20 para o teste final. O corte de dados é 21. Essa separação respeita a ordem temporal dos dados e evita que o modelo utilize informações disponíveis apenas no futuro. Para cada versão `v`, os atributos são conhecidos no fechamento da versão, enquanto o rótulo `defect_next_version` só é conhecido em `v+1`. Por isso, não se embaralham versões nem linhas: a série temporal precisa simular uma previsão antes de conhecer o defeito da próxima versão. Os rótulos das linhas cujo estado futuro ainda não estaria disponível ficam fora do corte. A imitação, padronização e a regressão logística são ajustadas somente no treino; a validação escolhe e avalia o processo, mas o teste final permanece intocado até a avaliação final.

## 2. Métricas reportadas

| Conjunto | Matriz de confusão (TN, FP / FN, TP) | Precisão | Recall | F1 |
|---|---|---|---|---|
| Validação | 66, 42 / 15, 27 | 0,391304 | 0,642857 | 0,486486 |
| Teste final | 75, 26 / 21, 28 | 0,518519 | 0,571429 | 0,543689 |
| Linha de base (classe mais frequente) | 101, 0 / 49, 0 | 0,000000 | 0,000000 | 0,000000 |

## 3. Interpretação das métricas

Na validação, o modelo acertou 66 negativos e 27 positivos, mas gerou 42 falsos positivos e deixou 15 positivos não detectados. A precisão de 0,391304 indica que, entre os módulos previstos como defeituosos, cerca de 39,13% eram realmente positivos; o recall de 0,642857 indica que o modelo encontrou cerca de 64,29% dos positivos reais. O F1 de 0,486486 resume o equilíbrio imperfeito entre precisão e recall. No teste final, a precisão sobe para 0,518519 e o recall cai para 0,571429, com F1 de 0,543689. Isso significa que o modelo melhora a identificação da classe positiva em relação à validação, mas ainda comete 26 falsos positivos e não detecta 21 positivos. A linha de base prevê sempre a classe mais frequente e não identifica nenhum positivo: por isso, precisão, recall e F1 são zero. Os números do teste final não foram usados para ajustar o limiar, os hiperparâmetros ou os candidatos demonstrativos; o teste foi usado apenas para reportar a capacidade final do modelo já definido.

## 4. Escores dos candidatos: estimativa, não certeza nem culpa

| Candidato | Módulos alterados | Escore(s) | Acima do limiar 0,80? |
|---|---|---|---|
| CAND-A | cupons, carrinho | cupons = 0,091647; carrinho = 0,091647 | Não |
| CAND-B | cupons, carrinho, estoque, checkout | cupons = 0,978231; carrinho = 0,978231; estoque = 0,978231; checkout = 0,978231 | Sim, em todos |
| CAND-C | checkout | checkout = 0,999724 | Sim |

Os escores são estimativas de associação sobre dados sintéticos e não foram calibrados como probabilidades de falha em produção. Cada escore deve ser interpretado como uma prioridade para investigação, não como veredito sobre pessoas, equipe ou causa. Correlação não demonstra causalidade: um escore alto não prova que o módulo falhará, apenas indica que o vetor estatístico foi considerado de maior risco pelo modelo. O limite de 0,80 é uma regra operacional definida para o laboratório e não uma garantia de qualidade mínima.
