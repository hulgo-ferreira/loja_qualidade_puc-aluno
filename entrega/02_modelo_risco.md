# 02 — Modelo de risco

Limite sugerido: 600 palavras. Todos os números vêm da tela *Predição* ou de `artifacts/model/metadata.json`.

## 1. Corte temporal

<<PREENCHER: quais versões treinam, validam e testam o modelo; por que não se embaralha; que informação do futuro não pode entrar.>>

## 2. Métricas reportadas

| Conjunto | Matriz de confusão (TN, FP / FN, TP) | Precisão | Recall | F1 |
|---|---|---|---|---|
| Validação | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |
| Teste final | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |
| Linha de base (classe mais frequente) | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |

## 3. Interpretação das métricas

<<PREENCHER: o que cada métrica diz sobre erros do modelo, o que significa a linha de base ter precisão e recall iguais a zero, e por que os números do teste não foram usados para ajustar o modelo.>>

## 4. Escores dos candidatos: estimativa, não certeza nem culpa

| Candidato | Módulos alterados | Escore(s) | Acima do limiar 0,80? |
|---|---|---|---|
| CAND-A | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |
| CAND-B | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |
| CAND-C | <<PREENCHER>> | <<PREENCHER>> | <<PREENCHER>> |

<<PREENCHER: 3 a 6 frases sobre o limite do escore (dados sintéticos, não calibrado, associação não é causa, prioridade e não veredito sobre pessoas).>>
