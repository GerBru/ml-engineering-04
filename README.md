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

## Governança e LGPD

O enunciado descreve uma fintech brasileira de crédito; os dados são do Lending Club, uma plataforma americana. Este plano trata os dados como se fossem de clientes dessa fintech e aplica a LGPD (Lei 13.709/2018).

### Dados pessoais e como foram tratados

O princípio que guia o projeto é o da necessidade (art. 6º, III): fica só o que a análise de crédito precisa. A ingestão mantém as features, as colunas auxiliares e o alvo listados no [`config.yaml`](config.yaml); todas as outras colunas são descartadas antes de qualquer outra etapa.

| Categoria | Colunas | Tratamento |
|---|---|---|
| Identificadores diretos | `id`, `member_id`, `url` | Descartados (já vêm vazios nesta versão da base) |
| Texto livre escrito pelo cliente | `emp_title`, `title`, `desc` | Descartados: podem conter nome, empregador ou dados de saúde, que são dados sensíveis (art. 5º, II) |
| Localização | `zip_code`, `addr_state` | Descartados: quase-identificadores e proxies de raça e renda (ver mitigação de vieses) |
| Dados financeiros e de crédito | renda, DTI, saldos, histórico de crédito, tempo de emprego, moradia | Mantidos: são o mínimo para avaliar a capacidade de pagamento |
| Informações posteriores à concessão | pagamentos, recuperações, acordos | Descartadas: não existem na hora da decisão |

- **Os dados mantidos são pseudonimizados, não anonimizados.** Não há identificador direto, mas a combinação de atributos ainda pode apontar uma pessoa, então eles continuam sendo dados pessoais (art. 12) e recebem o mesmo cuidado.
- **Segurança (art. 46):** a base bruta fica num remoto DVC privado no Google Drive, acessível só à dupla. No Git vai apenas o ponteiro `.dvc`, e as credenciais ficam em `.dvc/config.local`, fora do versionamento.
- **Logs e métricas não guardam linhas:** os logs do pipeline e o MLflow registram só contagens, status, latências e métricas agregadas.

### Base legal da decisão de crédito

- **Proteção do crédito (art. 7º, X):** é a base para usar dados financeiros e de histórico de crédito na concessão.
- **Procedimentos preliminares a contrato (art. 7º, V):** a análise acontece porque o cliente pediu o empréstimo.
- **Monitoramento do modelo:** acompanhar drift e desempenho tem a mesma finalidade da concessão (art. 6º, I). Uma decisão de crédito errada prejudica o cliente e a fintech, e o monitoramento existe para evitar isso.
- **Decisão automatizada (art. 20):** o cliente pode pedir a revisão de uma decisão tomada só pelo modelo e tem direito a informações claras sobre os critérios usados (§1º). A fintech adota a revisão por um analista como política. A lei não a exige desde a Lei 13.853/2019, mas ela reduz o risco de erro e de discriminação. Para explicar cada decisão, o próprio XGBoost calcula a contribuição de cada variável (valores SHAP).

### Plano de retenção

| Dado | Onde fica | Prazo | Depois do prazo |
|---|---|---|---|
| Cadastro e proposta de clientes com contrato | Sistemas da fintech | Duração do contrato e mais 5 anos após a quitação (Lei 9.613/1998, art. 10, §2º) | Eliminação (art. 16) |
| Dataset de Referência (treino) | `data/reference/`, versionado | Enquanto a versão do modelo estiver em uso e mais 5 anos, para permitir a revisão de decisões e auditorias | Eliminação |
| Lotes de produção e predições | `data/production/` | O mesmo prazo dos contratos a que se referem | Eliminação |
| Linhas barradas pelo contrato (quarentena) | `data/quarantine/` | Até a correção na origem, no máximo 90 dias | Eliminação |
| Logs, métricas e relatórios de drift | MLflow, `reports/` | Sem prazo: só contêm agregados, sem dados pessoais | Mantidos como histórico do pipeline |

### Mitigação de vieses

- **Sem atributos sensíveis no modelo:** a base não traz raça, gênero, idade, religião nem saúde. Os campos de texto livre, que poderiam revelá-los, são descartados na ingestão.
- **Sem proxies de localização:** `zip_code` e `addr_state` ficam fora porque a localização acompanha raça e renda, nos EUA e no Brasil. Mantê-los permitiria discriminação indireta (art. 6º, IX).
- **Riscos que continuam no modelo:** `emp_length = n/a` tem default bem maior (18% contra 12% em 2013) e pode refletir desemprego ou trabalho informal. Renda e tipo de moradia acompanham a condição socioeconômica. Essas variáveis ficam porque medem a capacidade de pagamento, e o risco fica registrado aqui.
- **Limitação:** sem atributos protegidos na base, não dá para medir métricas de equidade entre grupos.
- **Acompanhamento:** os relatórios de drift mostram, lote a lote, a distribuição de cada variável; uma mudança no perfil de quem pede crédito aparece ali.

### Análise causal

_Em construção: o diagrama causal e a separação entre drift simulado e drift natural serão completados com os resultados da Etapa 2._

- **Por que o recorte:** quando a base foi extraída, boa parte dos empréstimos de 60 meses emitidos a partir de 2014 ainda estava em aberto, e o mesmo vale para os de 36 meses de 2016 em diante. Um default encerra o contrato antes de uma quitação normal, então, entre os contratos já encerrados dessas safras, há defaults demais: o default parece maior sem que o risco tenha piorado. Por isso o projeto usa só os empréstimos de 36 meses de 2013 a 2015, que já têm desfecho.
- **Drift natural:** sem nenhuma simulação, o AUC do modelo por trimestre fica estável (0,68 a 0,70), mas o modelo passa a subestimar o risco. Em 2015T4, o default real é 14,7% e o previsto, 10,1%.
- **Composição × piora dentro de cada grade:** de 2013 a 2015 a carteira ficou mais concentrada nos grades melhores (grade A passa de 17% para 25%), o que reduziria o default. Mesmo assim, o default subiu de 12,3% para cerca de 15%, porque dentro de cada grade ele piorou (grade B de 9,8% para 11,9%, grade C de 15,3% para 19,4%). A mudança vem da relação entre as variáveis e o risco, não só do perfil da carteira.
