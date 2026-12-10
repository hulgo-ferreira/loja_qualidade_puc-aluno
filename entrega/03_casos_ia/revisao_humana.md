# Revisão humana dos dois casos

Limite sugerido: 700 palavras. Os resultados esperados foram derivados dos requisitos antes das execuções.

### IA-EST-LIMITE-ACEITO

- **Requisito e trecho do requisito que fundamenta o esperado:** REQ-EST-001 estabelece que, se um item excede o estoque, o pedido é rejeitado sem consumo e, em contrapartida, a quantidade igual ao estoque é aceita.
- **Como derivei o esperado a partir do requisito (conta ou regra):** Comparei diretamente quantidade 5 com estoque 5. Como não há excedente, a quantidade deve ser aceita. Mantive `accepted: true` e previ `stock_after: 5` para representar a operação de verificação de estoque; esses valores não foram inferidos da execução.
- **O que a IA propôs:** A IA criou o caso de fronteira com `check_stock`, identificador próprio e os mesmos valores derivados acima.
- **O que alterei e por quê (ou "nada", com a verificação feita):** Mantive o requisito, a operação, as entradas e o esperado após conferir o schema e a regra; documentei a revisão nas notas do próprio caso.
- **Revisão do caso executada no aplicativo (vN):** v2, revisado e marcado como revisado antes da execução.
- **Execução (RUN-...), candidato e cenário:** RUN-f2ac2ee0afd5422dbd7944cf64cee58f no CAND-B, cenário cenario-alfa, e RUN-c8c51264e2f14a5f89bf5b8f2754ac00 no CAND-A, cenário cenario-beta.
- **Esperado × observado:** Em ambos, o esperado era `accepted: true` e `stock_after: 5`. O observado confirmou `accepted: true`, mas mostrou `stock_after: 0` e um pedido confirmado no CAND-B e no CAND-A.
- **Interpretação do resultado (passou/falhou: o que isso prova e o que não prova):** O caso falhou. Embora demonstrasse que a fronteira não é rejeitada, o resultado mostrou que `check_stock` foi executado como fechamento de pedido, consumindo todo o estoque. Isso pode indicar diferença de implementação ou interpretação da operação no adaptador; não prova que o aceite da regra esteja incorreto. Também não prova uma falha geral para todos os cenários: o mesmo resultado mostrou aceite em ambos os candidatos, mas com efeito de estoque divergente do esperado.

### IA-CUP-TETO-PUC20

- **Requisito e trecho do requisito que fundamenta o esperado:** REQ-CUP-002 exige calcular `subtotal × valor // 100` para cupom percentual, aplicar o teto do cupom e nunca permitir que o desconto ultrapasse o subtotal.
- **Como derivei o esperado a partir do requisito (conta ou regra):** Para PUC20 e subtotal de 30.000 centavos, calculei 30.000 × 20 // 100 = 6.000. O teto de PUC20 limita o desconto a 5.000; o total fica 30.000 - 5.000 = 25.000 centavos.
- **O que a IA propôs:** A IA criou um caso de fronteira próprio para PUC20 com subtotal de 30.000, desconto bruto de 6.000 e teto de 5.000.
- **O que alterei e por quê (ou "nada", com a verificação feita):** Mantive o pacote e o esperado após recalcular a conta diretamente pela regra; não usei o observado para ajustar os valores.
- **Revisão do caso executada no aplicativo (vN):** v2, revisado e marcado como revisado antes da execução.
- **Execução (RUN-...), candidato e cenário:** RUN-f2ac2ee0afd5422dbd7944cf64cee58f no CAND-B, cenário cenario-alfa, e RUN-c8c51264e2f14a5f89bf5b8f2754ac00 no CAND-A, cenário cenario-beta.
- **Esperado × observado:** O esperado era subtotal 30.000, desconto 5.000 e total 25.000. No CAND-A todos os valores coincidiram. No CAND-B o observado apresentou subtotal 30.000, desconto 20 e total 29.980.
- **Interpretação do resultado (passou/falhou: o que isso prova e o que não prova):** O caso passou no CAND-A e falhou no CAND-B. Uma aprovação isolada não prova que o sistema está correto em todos os candidatos ou cenários; uma reprovação pode indicar defeito do adaptador ou dependência do contexto. Para decidir, comparei com REQ-CUP-002: a divergência no CAND-B não é compatível com a regra, pois o percentual calculado deveria gerar o teto de 5.000. O caso e o resultado oferecem evidência local sobre o comportamento observado, não prova causalidade sobre a implementação.
