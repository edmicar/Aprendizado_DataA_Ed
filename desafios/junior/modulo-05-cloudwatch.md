# Módulo 05 — CloudWatch: Monitorar e Entender o que Acontece

## Objetivo: Ver logs, entender métricas, criar um alerta básico

---

## O que é o CloudWatch?

O CloudWatch é o sistema de **observabilidade** da AWS. Ele responde:
- O que aconteceu? → **Logs** (texto detalhado de cada execução)
- Como está indo? → **Metrics** (números: tempo de execução, erros, custo)
- Quando deu problema? → **Alarms** (notificação automática quando algo sai do normal)

Sem CloudWatch, você não sabe se algo falhou até alguém reclamar.

---

## Contexto

Seu líder:

> "Ontem o Crawler deu erro e ninguém percebeu por 6 horas. Eu quero que você aprenda a olhar os logs e criar um alerta para quando algo falha. Se quebrou, eu quero saber em 5 minutos — não no dia seguinte."

---

## Passo a Passo

### Passo 1: Acessar CloudWatch

1. Console AWS → barra de busca → **"CloudWatch"**
2. Clique em **"CloudWatch"**

---

### Passo 2: Encontrar os Logs do Crawler

1. Menu lateral → **"Logs"** → **"Log groups"**
2. Procure o log group: `/aws-glue/crawlers`
3. Clique nele
4. Você verá "Log streams" — cada execução do Crawler gera um stream
5. Clique no mais recente

✅ **Validação:** Você vê mensagens tipo:
```
[INFO] Crawler jr-insurancelake-policy-crawler started
[INFO] Found 1 file(s) with 10 record(s) in table policydata
[INFO] Crawler completed successfully. Tables added: 1
```

---

### Passo 3: Entender a Estrutura de Logs

| Componente | O que é | Exemplo |
|---|---|---|
| Log Group | Agrupamento por serviço/recurso | `/aws-glue/crawlers` |
| Log Stream | Uma execução específica | `jr-insurancelake-policy-crawler-2024-06-15` |
| Log Event | Uma linha de log | `[INFO] Found 1 file(s)...` |
| Timestamp | Quando aconteceu | `2024-06-15T09:23:45Z` |

---

### Passo 4: Explorar Métricas S3

1. Menu lateral → **"Metrics"** → **"All metrics"**
2. Busque por **"S3"**
3. Clique em **"Storage Metrics"** → selecione seu bucket
4. Você verá gráficos de:
   - NumberOfObjects (quantos arquivos)
   - BucketSizeBytes (tamanho total)

⚠️ **Nota:** Métricas do S3 atualizam 1x por dia. Pode levar 24h para aparecer.

---

### Passo 5: Criar um Alerta (Alarm)

Vamos criar um alerta simples: se o Glue Crawler falhar, receber notificação.

1. Menu lateral → **"Alarms"** → **"All alarms"** → **"Create alarm"**
2. **Select metric:**
   - Busque por "Glue"
   - Selecione "Glue" → "Crawlers" → procure a métrica `CrawlerErrors`
   - Se não encontrar (porque não houve erro ainda), pode pular este passo e usar a opção 5b abaixo
3. **Conditions:**
   - Threshold type: Static
   - Whenever CrawlerErrors is: **Greater than 0**
4. **Notification:**
   - Clique em **"Create new topic"**
   - Nome: `jr-insurancelake-alerts`
   - Email: seu email
   - Clique em **"Create topic"**
5. **Name:**
   - Alarm name: `jr-crawler-error-alarm`
6. Clique em **"Create alarm"**

⚠️ **Importante:** Confirme a subscription no email que a AWS enviou (cheque spam).

---

### Passo 5b: Alternativa — Log Metric Filter

Se a métrica de Crawler não existir ainda, crie um filtro nos logs:

1. Vá para **"Log groups"** → `/aws-glue/crawlers`
2. Clique na aba **"Metric filters"** → **"Create metric filter"**
3. **Filter pattern:** `ERROR`
4. **Metric name:** `CrawlerErrors`
5. **Metric namespace:** `JrInsuranceLake`
6. **Metric value:** 1
7. Clique em **"Create"**

Agora, toda vez que "ERROR" aparecer nos logs do Crawler, o CloudWatch incrementa a métrica.

---

## Conceitos Aprendidos

| Conceito | O que é | Para que serve |
|---|---|---|
| Log Group | Container de logs por serviço | Agrupar logs do mesmo recurso |
| Log Stream | Uma execução dentro do grupo | Ver o que aconteceu naquela vez |
| Metric | Número que varia ao longo do tempo | Monitorar saúde/performance |
| Alarm | Regra que dispara quando métrica sai do range | Notificar quando algo quebra |
| Metric Filter | Transforma texto de log em métrica numérica | Contar erros automaticamente |

---

## Resultado Esperado

Ao final deste módulo:
- Você sabe encontrar logs de qualquer execução
- Sabe ler mensagens de erro e sucesso
- Tem um alerta configurado que avisa se algo falhar
- Entende a diferença entre Log (texto) e Metric (número)

---

## Desafio Extra

1. Procure os logs do Athena: log group `/aws-athena/queries/`
2. Encontre quanto tempo suas queries levaram para executar
3. Crie um metric filter que conta quantas queries falharam (pattern: `FAILED`)

---

## Próximo Módulo

➡️ `modulo-06-mini-pipeline.md` — Juntar TUDO: S3 + Catalog + Athena + IAM num fluxo completo

---

*"Se você não sabe que algo quebrou, é a mesma coisa de não ter feito nada." — Líder técnico*
