# Tech Challenge Fase 4: monitoramento de um modelo de crédito

Projeto do Tech Challenge da Fase 4 do curso de ML Engineering da FIAP. O tema é observabilidade contínua, detecção de drift, qualidade de dados e governança em produção.

Uma fintech de crédito tem um modelo de credit scoring em produção que pode estar degradando sem que ninguém perceba. Em volta de um classificador XGBoost treinado com dados do Lending Club, o projeto monta:

- contratos de qualidade de dados;
- uma simulação de degradação ao longo do tempo (data drift e concept drift);
- a detecção dessa degradação com ferramentas de observabilidade;
- a documentação de governança e LGPD, com análise causal.

## Checklist de entrega

Esta lista traz só os requisitos obrigatórios do enunciado e é conferida item a item antes da entrega.

### Dataset

- [x] Dataset público de classificação binária financeira com pelo menos 5.000 amostras (Lending Club Loan Data: 2.260.668 empréstimos)

### Repositório GitHub

- [ ] Pipeline de validação de dados (data contracts) configurado
- [ ] Scripts para simulação e detecção estatística de drift
- [ ] Dashboards ou relatórios HTML gerados comprovando o monitoramento
- [ ] Documentação consolidada de governança neste README
- [ ] Histórico de commits semântico e organizado

### Bibliotecas requeridas

- [ ] XGBoost para o modelo base de risco de crédito
- [ ] Pandera para validação e qualidade de dados (data contracts)
- [ ] Evidently AI para detecção de drift e geração de relatórios

### Boas práticas obrigatórias

- [ ] Separação clara entre o dataset de Referência (treino) e o dataset de Produção (onde o drift ocorre)
- [ ] Pelo menos 3 regras rígidas de qualidade de dados
- [ ] Relatório estatístico evidenciando a mudança de distribuição (PSI ou Kolmogorov-Smirnov)
- [ ] Documentação de compliance com plano de privacidade (LGPD)

### Etapa 1: validação de dados e contratos

- [ ] Classificador base treinado no Dataset de Referência limpo
- [ ] Contrato de dados com regras estritas (ex.: renda não nula, faixas válidas, sem duplicatas)
- [ ] Lote com erros forçado no pipeline, com o contrato falhando e bloqueando a ingestão
- [ ] **Entregável:** script de validação de dados operante e modelo baseline treinado

### Etapa 2: simulação e detecção de drift

- [ ] Dataset de Produção que simula a passagem do tempo, com a distribuição de pelo menos 2 variáveis importantes alterada de propósito
- [ ] Cenário de degradação cobrindo data drift e concept drift
- [ ] Predições do modelo geradas para o Dataset de Produção
- [ ] Evidently AI comparando o Dataset de Referência com o Dataset de Produção
- [ ] Testes estatísticos (PSI, KS) identificando quais features sofreram drift
- [ ] **Entregável:** relatório de drift (HTML do Evidently) apontando claramente as variáveis degradadas

### Etapa 3: observabilidade de pipelines e modelos

- [ ] Logs de execução do pipeline (sucesso e falha na ingestão e na transformação) centralizados junto com os resultados dos testes de drift
- [ ] Rastreamento com MLflow
- [ ] Métricas de saúde definidas e documentadas: status das tarefas do pipeline, latência, volume de dados processados, quantidade de alertas de falha e de drift
- [ ] **Entregável:** MLflow evidenciando a saúde do pipeline de dados, a estabilidade da infraestrutura e os alertas de degradação do modelo

### Etapa 4: governança (neste README)

- [ ] Plano de proteção de dados: como os dados sensíveis (PII) foram tratados
- [ ] Base legal para a decisão de crédito
- [ ] Plano de retenção dos dados
- [ ] Mitigação de vieses
- [ ] Análise causal do problema
- [ ] **Entregável:** documentação completa de governança e causalidade neste README e link do vídeo

### Vídeo STAR (até 5 minutos)

- [ ] **Situation:** o risco da degradação silenciosa de modelos de crédito no mundo real
- [ ] **Task:** os requisitos técnicos (interceptar dados ruins, detectar drift, garantir compliance)
- [ ] **Action:** as ferramentas de validação e observabilidade escolhidas, a simulação do drift e o plano de governança
- [ ] **Result:** demonstração do relatório apontando o drift, dos alertas gerados e das lições aprendidas
- [ ] Demonstração técnica da degradação do modelo, com explicação do impacto
- [ ] Vídeo gravado, com no máximo 5 minutos
- [ ] Link do vídeo neste README
