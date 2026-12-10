# 06 — Uso responsável da IA e reflexão ética

Limite sugerido: 1100 palavras.

### Declaração de uso de IA

- **Ferramenta e versão:** GitHub Copilot, MAI Code 2 Flash.
- **Data e hora do uso:** 2026-12-10, entre aproximadamente 19:44 e 20:02.
- **Para que usei:** Gere o rascunho dos dois casos da etapa 4, revi a redação da documentação e ajudei a organizar informações já obtidas no laboratório.
- **Onde está o prompt completo e a resposta bruta:** `03_casos_ia/prompt_completo.txt` e `03_casos_ia/resposta_bruta.txt`.
- **Usei IA em outras partes do trabalho?** Sim, apenas para revisão textual e orientação operacional desta atividade; os resultados, cálculos, execuções e identificadores foram obtidos no laboratório e registrados por mim.
- **Verificações humanas realizadas (lista):** confirmei os requisitos REQ-EST-001 e REQ-CUP-002; recalculei subtotal, desconto e teto; revisei o JSON no schema; confirmei que os casos tinham prefixo IA-; revisei antes da execução; comparei esperado e observado; confirmei RUN- e GATE- no arquivo de evidências; não alterei evidências.

## Perguntas críticas

### P1 — O que exatamente você enviou à IA (contexto, dados, requisitos)? Havia algum dado pessoal real ou sigiloso?

Enviei o contexto fictício do laboratório, os requisitos REQ-EST-001 e REQ-CUP-002, dados do SKU-CAFE e dos cupons PUC20/EXPIRADO10 e a instrução para produzir JSON. Não enviei nome real, senha, CPF, cartão ou qualquer dado sigiloso. Minha matrícula já estava na documentação local, mas não foi enviada à IA como dado pessoal.

### P2 — Quais afirmações da IA você verificou, como (requisito, conta, execução) e quais descartou ou corrigiu?

Verifiquei que quantidade igual ao estoque é aceita pela regra REQ-EST-001 e que o subtotal de 30.000 centavos gera 6.000 de desconto bruto, limitado a 5.000. A IA não foi usada como oráculo: os valores foram recalculados antes da execução. Não aceitei automaticamente os resultados observados no CAND-B; mantive o esperado derivado da regra e registrei a divergência em RUN-f2ac2ee0afd5422dbd7944cf64cee58f.

### P3 — Cite um erro, omissão ou excesso de confiança da IA nesta atividade (ou explique por que não houve e como verificou isso).

A resposta da IA apresentou corretamente a hipótese do teto, mas não podia saber a implementação efetiva. Ela descreveu o estoque como sem consumo no caso de limite, enquanto a execução observou consumo até zero. A hipótese foi verificada por RUN-f2ac2ee0afd5422dbd7944cf64cee58f e interpretada contra o requisito, não corrigida apenas para fazer o caso passar.

### P4 — Que decisões foram exclusivamente suas e por que não poderiam ser delegadas à IA?

Decidi quais candidatos liberar, bloquear ou investigar, porque isso exige assumir responsabilidade por consequências organizacionais. Escolhi a recomendação CAND-A com base em GATE-cb13afc770da479b8925013d9e7df968 e limitei a análise pelas evidências disponíveis. A IA também não poderia assumir autoria humana da revisão e da decisão de release.

### P5 — Se estes dados fossem reais (clientes, pedidos), que riscos de LGPD surgiriam? Aponte ao menos três (ex.: finalidade, minimização, base legal, compartilhamento com terceiro ou transferência internacional, retenção, direitos do titular) e uma medida para cada.

Haveria risco de finalidade excessiva: dados de pedidos seriam usados em modelos sem explicação suficiente. Medida: registrar finalidade e base legal. Haveria excesso de dados enviados a terceiros como ferramentas de IA: medida: minimizar e anonimizar, com contrato e avaliação de retenção. Haveria transferência internacional: medida: verificar localização, garantias contratuais e cláusulas adequadas. Haveria retenção indevida: medida: definir prazo e apagar dados vencidos. Também haveria risco aos direitos dos titulares: medida: permitir acesso, correção e exclusão conforme aplicável, além de segurança por controle de acesso e criptografia.

### P6 — O escore de risco poderia prejudicar pessoas (por exemplo, se usado para avaliar desenvolvedores)? Qual é o limite ético de uso do escore?

Sim. O escore não é probabilidade real calibrada, não demonstra causalidade e foi treinado com dados sintéticos. Usá-lo para avaliar pessoas seria injusto e potencialmente discriminatório. O limite ético é usá-lo apenas como prioridade estatística para investigação técnica, nunca como nota individual, promoção, demissão ou culpa.

### P7 — Se a release recomendada falhar em produção, quem responde: a IA, o Gate ou você? Justifique.

A responsabilidade final é humana. A IA apenas auxiliou na redação e geração; o Gate aplica regras predefinidas; eu revisei evidências e tomei a recomendação. Se CAND-A falhar, devo responder pela decisão, mas os responsáveis técnicos devem incluir quem aprovou o processo e quem implementou ou operou o produto. Registrar critérios, responsáveis e limitações reduz obscuridade sem transferir a responsabilidade integralmente para IA ou ferramenta.

### P8 — O que você faria diferente para reduzir viés e alucinação da IA na geração de casos de teste?

Forneceria menos contexto ambíguo e pediria que a IA cite requisito e cálculo separadamente. Exigiria casos independentes, manteria o JSON bruto sem edição, faria revisão humana antes da execução e compararia com pelo menos um conjunto de casos conhecidos. Também testaria variações de prompt, revisaria entradas fora da fronteira e registraria todas as tentativas para rastreabilidade.

### LGPD — síntese aplicável a dados reais

Os dados são fictícios, mas o mesmo raciocínio se aplica a dados reais: uma IA ou outra organização pode ser terceiro, podendo ocorrer transferência internacional e retenção indevida. O processo deveria usar finalidade definida, minimização, base legal adequada, contratos e controles técnicos, além de respeitar acesso, correção, eliminação e segurança dos titulares. Para este projeto, o melhor é continuar sem enviar dados pessoais reais à IA e manter apenas registros fictícios e evidências locais.
