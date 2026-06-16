#!/bin/bash
###############################################################################
# Insurance Analytics Platform - FULL DEPLOY FROM SCRATCH
#
# Executa TUDO necessário para ter o pipeline funcionando em uma conta nova.
# Rode no AWS CloudShell com credenciais configuradas.
#
# PRÉ-REQUISITOS:
#   - Conta AWS com permissões (ou conta de workshop)
#   - Terraform instalado (ou usar GitHub Actions)
#   - Este repositório clonado
#
# USO:
#   chmod +x scripts/full-deploy-from-scratch.sh
#   ./scripts/full-deploy-from-scratch.sh
#
###############################################################################

set -e

ENVIRONMENT="dev"
REGION="us-east-1"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ETL_BUCKET="${ENVIRONMENT}-insurancelake-etl-scripts"
COLLECT_BUCKET="${ENVIRONMENT}-insurancelake-${ACCOUNT_ID}-${REGION}-collect"

echo "============================================"
echo " FULL DEPLOY FROM SCRATCH"
echo " Account: $ACCOUNT_ID"
echo " Region:  $REGION"
echo "============================================"
echo ""

# ──────────────────────────────────────────────────────────────────────
# FASE 1: Infraestrutura (se não usar GitHub Actions)
# ──────────────────────────────────────────────────────────────────────
echo "[FASE 1] Verificando infraestrutura..."
if aws s3 ls "s3://$COLLECT_BUCKET" 2>/dev/null; then
    echo "  ✓ Buckets já existem (infraestrutura OK)"
else
    echo "  ✗ Buckets não encontrados. Execute terraform apply primeiro."
    echo "    cd terraform/environments/dev && terraform init && terraform apply"
    exit 1
fi
echo ""

# ──────────────────────────────────────────────────────────────────────
# FASE 2: Upload dos scripts PySpark (lib/ do repo AWS)
# ──────────────────────────────────────────────────────────────────────
echo "[FASE 2] Syncing ETL scripts from AWS repo..."

TEMP_DIR="/tmp/aws-insurancelake-etl"
if [ -d "$TEMP_DIR" ]; then
    echo "  Repo já clonado, atualizando..."
    cd "$TEMP_DIR" && git pull --quiet && cd -
else
    echo "  Clonando repo AWS InsuranceLake..."
    git clone --depth 1 https://github.com/aws-solutions-library-samples/aws-insurancelake-etl.git "$TEMP_DIR"
fi

# Upload PySpark main scripts
echo "  Uploading main PySpark scripts..."
aws s3 cp "$TEMP_DIR/lib/glue_scripts/etl_collect_to_cleanse.py" \
    "s3://$ETL_BUCKET/etl/glue-scripts/collect_to_cleanse.py" --quiet
aws s3 cp "$TEMP_DIR/lib/glue_scripts/etl_cleanse_to_consume.py" \
    "s3://$ETL_BUCKET/etl/glue-scripts/cleanse_to_consume.py" --quiet

# Upload lib/ modules
echo "  Uploading Python lib modules..."
aws s3 sync "$TEMP_DIR/lib/glue_scripts/lib" \
    "s3://$ETL_BUCKET/etl/glue-scripts/lib/" --quiet

echo "  ✓ PySpark scripts synced"
echo ""

# ──────────────────────────────────────────────────────────────────────
# FASE 3: Upload das NOSSAS configs (compatíveis com nosso schema)
# ──────────────────────────────────────────────────────────────────────
echo "[FASE 3] Uploading custom ETL configurations..."

# Schema mapping
aws s3 sync glue-scripts/transformation-spec/ \
    "s3://$ETL_BUCKET/etl/transformation-spec/" --quiet

# Spark SQL (NOSSO, compatível com nosso schema)
aws s3 sync glue-scripts/transformation-sql/ \
    "s3://$ETL_BUCKET/etl/transformation-sql/" --quiet

echo "  ✓ Custom configs uploaded"
echo ""

# ──────────────────────────────────────────────────────────────────────
# FASE 4: Setup S3 Trigger (Lambda + Notification)
# ──────────────────────────────────────────────────────────────────────
echo "[FASE 4] Setting up S3 trigger..."
chmod +x scripts/setup-s3-trigger.sh
./scripts/setup-s3-trigger.sh
echo ""

# ──────────────────────────────────────────────────────────────────────
# FASE 5: Carregar dados de exemplo
# ──────────────────────────────────────────────────────────────────────
echo "[FASE 5] Uploading sample data..."

echo "  Uploading claim data..."
aws s3 cp sample-data/claim-data.csv \
    "s3://$COLLECT_BUCKET/SyntheticGeneralData/ClaimData/" --quiet

echo "  Waiting 10s for claim pipeline to start..."
sleep 10

echo "  Uploading policy data..."
aws s3 cp sample-data/policy-data.csv \
    "s3://$COLLECT_BUCKET/SyntheticGeneralData/PolicyData/" --quiet

echo "  ✓ Sample data uploaded"
echo ""

# ──────────────────────────────────────────────────────────────────────
# RESUMO
# ──────────────────────────────────────────────────────────────────────
echo "============================================"
echo " DEPLOY COMPLETO!"
echo "============================================"
echo ""
echo " Próximos passos:"
echo "   1. Verifique Step Functions no Console (2 execuções)"
echo "   2. Aguarde ~5 min para os Glue Jobs completarem"
echo "   3. Consulte no Athena:"
echo "      SELECT * FROM syntheticgeneraldata_consume.policydata LIMIT 10;"
echo ""
echo " Para QuickSight:"
echo "   1. Ative QuickSight no Console (se ainda não fez)"
echo "   2. Crie dataset apontando para syntheticgeneraldata_consume"
echo ""
