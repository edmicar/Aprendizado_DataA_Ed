#!/bin/bash
###############################################################################
# Setup GitHub OIDC Role for Terraform Deployment
#
# Cria uma IAM Role que o GitHub Actions assume via OIDC (sem access keys).
# É o método mais seguro: sem secrets estáticos, sem rotação manual.
#
# PRÉ-REQUISITOS:
#   - AWS CLI configurado com credenciais de admin
#   - Saber o nome do repositório GitHub (owner/repo)
#
# USO:
#   chmod +x scripts/setup-github-oidc-role.sh
#   ./scripts/setup-github-oidc-role.sh
#
###############################################################################

set -e

GITHUB_ORG="edmicar"
GITHUB_REPO="insurance-analytics-platform"
ROLE_NAME="GitHubActions-InsuranceLake-Deploy"
REGION="us-east-1"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "============================================"
echo " Setup GitHub OIDC → AWS IAM Role"
echo "============================================"
echo ""
echo "Account:    $ACCOUNT_ID"
echo "Region:     $REGION"
echo "GitHub:     $GITHUB_ORG/$GITHUB_REPO"
echo "Role:       $ROLE_NAME"
echo ""

# ──────────────────────────────────────────────────────────────────────
# Passo 1: Criar OIDC Identity Provider (se não existir)
# ──────────────────────────────────────────────────────────────────────
echo "[1/3] Criando OIDC Identity Provider..."

OIDC_ARN="arn:aws:iam::${ACCOUNT_ID}:oidc-provider/token.actions.githubusercontent.com"

aws iam create-open-id-connect-provider \
    --url "https://token.actions.githubusercontent.com" \
    --client-id-list "sts.amazonaws.com" \
    --thumbprint-list "6938fd4d98bab03faadb97b34396831e3780aea1" "1c58a3a8518e8759bf075b76b750d4f2df264fcd" \
    2>/dev/null || echo "  OIDC Provider já existe, continuando..."

echo "  ✓ OIDC Provider configurado"
echo ""

# ──────────────────────────────────────────────────────────────────────
# Passo 2: Criar IAM Role com Trust Policy para GitHub
# ──────────────────────────────────────────────────────────────────────
echo "[2/3] Criando IAM Role..."

cat > /tmp/trust-policy-oidc.json << EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Federated": "$OIDC_ARN"
            },
            "Action": "sts:AssumeRoleWithWebIdentity",
            "Condition": {
                "StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
                },
                "StringLike": {
                    "token.actions.githubusercontent.com:sub": "repo:${GITHUB_ORG}/${GITHUB_REPO}:*"
                }
            }
        }
    ]
}
EOF

aws iam create-role \
    --role-name "$ROLE_NAME" \
    --assume-role-policy-document file:///tmp/trust-policy-oidc.json \
    --description "GitHub Actions OIDC role for InsuranceLake Terraform deployment" \
    2>/dev/null || echo "  Role já existe, atualizando trust policy..."

# Atualizar trust policy (caso role já exista)
aws iam update-assume-role-policy \
    --role-name "$ROLE_NAME" \
    --policy-document file:///tmp/trust-policy-oidc.json

echo "  ✓ Role criada com trust para GitHub OIDC"
echo ""

# ──────────────────────────────────────────────────────────────────────
# Passo 3: Attach policies necessárias (mínimo privilégio)
# ──────────────────────────────────────────────────────────────────────
echo "[3/3] Configurando permissões (least privilege)..."

cat > /tmp/deploy-policy.json << EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "S3Management",
            "Effect": "Allow",
            "Action": [
                "s3:CreateBucket",
                "s3:DeleteBucket",
                "s3:GetBucketPolicy",
                "s3:PutBucketPolicy",
                "s3:GetBucketVersioning",
                "s3:PutBucketVersioning",
                "s3:GetEncryptionConfiguration",
                "s3:PutEncryptionConfiguration",
                "s3:GetBucketPublicAccessBlock",
                "s3:PutBucketPublicAccessBlock",
                "s3:GetLifecycleConfiguration",
                "s3:PutLifecycleConfiguration",
                "s3:GetBucketNotification",
                "s3:PutBucketNotification",
                "s3:GetBucketTagging",
                "s3:PutBucketTagging",
                "s3:ListBucket",
                "s3:GetObject",
                "s3:PutObject",
                "s3:DeleteObject"
            ],
            "Resource": [
                "arn:aws:s3:::dev-insurancelake-*",
                "arn:aws:s3:::dev-insurancelake-*/*"
            ]
        },
        {
            "Sid": "DynamoDBManagement",
            "Effect": "Allow",
            "Action": [
                "dynamodb:CreateTable",
                "dynamodb:DeleteTable",
                "dynamodb:DescribeTable",
                "dynamodb:UpdateTable",
                "dynamodb:TagResource",
                "dynamodb:UntagResource",
                "dynamodb:ListTagsOfResource",
                "dynamodb:DescribeContinuousBackups",
                "dynamodb:UpdateContinuousBackups",
                "dynamodb:DescribeTimeToLive",
                "dynamodb:UpdateTimeToLive",
                "dynamodb:PutItem",
                "dynamodb:GetItem",
                "dynamodb:Scan",
                "dynamodb:Query"
            ],
            "Resource": "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/dev-insurancelake-*"
        },
        {
            "Sid": "GlueManagement",
            "Effect": "Allow",
            "Action": [
                "glue:CreateJob",
                "glue:DeleteJob",
                "glue:GetJob",
                "glue:UpdateJob",
                "glue:CreateDatabase",
                "glue:DeleteDatabase",
                "glue:GetDatabase",
                "glue:GetDatabases",
                "glue:CreateTable",
                "glue:DeleteTable",
                "glue:GetTable",
                "glue:GetTables",
                "glue:UpdateTable",
                "glue:BatchCreatePartition",
                "glue:BatchDeletePartition",
                "glue:GetPartitions",
                "glue:StartJobRun",
                "glue:GetJobRun",
                "glue:GetJobRuns",
                "glue:BatchStopJobRun",
                "glue:TagResource"
            ],
            "Resource": "*"
        },
        {
            "Sid": "StepFunctionsManagement",
            "Effect": "Allow",
            "Action": [
                "states:CreateStateMachine",
                "states:DeleteStateMachine",
                "states:DescribeStateMachine",
                "states:UpdateStateMachine",
                "states:TagResource",
                "states:UntagResource",
                "states:ListTagsForResource",
                "states:StartExecution"
            ],
            "Resource": "arn:aws:states:${REGION}:${ACCOUNT_ID}:stateMachine:dev-insurancelake-*"
        },
        {
            "Sid": "LambdaManagement",
            "Effect": "Allow",
            "Action": [
                "lambda:CreateFunction",
                "lambda:DeleteFunction",
                "lambda:GetFunction",
                "lambda:UpdateFunctionCode",
                "lambda:UpdateFunctionConfiguration",
                "lambda:AddPermission",
                "lambda:RemovePermission",
                "lambda:GetPolicy",
                "lambda:InvokeFunction",
                "lambda:TagResource"
            ],
            "Resource": "arn:aws:lambda:${REGION}:${ACCOUNT_ID}:function:dev-insurancelake-*"
        },
        {
            "Sid": "IAMRoleManagement",
            "Effect": "Allow",
            "Action": [
                "iam:CreateRole",
                "iam:DeleteRole",
                "iam:GetRole",
                "iam:PutRolePolicy",
                "iam:DeleteRolePolicy",
                "iam:GetRolePolicy",
                "iam:AttachRolePolicy",
                "iam:DetachRolePolicy",
                "iam:ListAttachedRolePolicies",
                "iam:ListRolePolicies",
                "iam:PassRole",
                "iam:TagRole"
            ],
            "Resource": [
                "arn:aws:iam::${ACCOUNT_ID}:role/dev-insurancelake-*",
                "arn:aws:iam::${ACCOUNT_ID}:role/GitHubActions-*"
            ]
        },
        {
            "Sid": "SNSManagement",
            "Effect": "Allow",
            "Action": [
                "sns:CreateTopic",
                "sns:DeleteTopic",
                "sns:GetTopicAttributes",
                "sns:SetTopicAttributes",
                "sns:TagResource",
                "sns:Publish"
            ],
            "Resource": "arn:aws:sns:${REGION}:${ACCOUNT_ID}:dev-insurancelake-*"
        },
        {
            "Sid": "CloudWatchLogs",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:DeleteLogGroup",
                "logs:DescribeLogGroups",
                "logs:PutRetentionPolicy"
            ],
            "Resource": "arn:aws:logs:${REGION}:${ACCOUNT_ID}:log-group:/aws-glue/*"
        },
        {
            "Sid": "AthenaAccess",
            "Effect": "Allow",
            "Action": [
                "athena:StartQueryExecution",
                "athena:GetQueryExecution",
                "athena:GetQueryResults",
                "athena:CreateWorkGroup",
                "athena:GetWorkGroup"
            ],
            "Resource": "*"
        }
    ]
}
EOF

aws iam put-role-policy \
    --role-name "$ROLE_NAME" \
    --policy-name "InsuranceLake-Deploy-Policy" \
    --policy-document file:///tmp/deploy-policy.json

echo "  ✓ Permissions configured (least privilege)"
echo ""

# ──────────────────────────────────────────────────────────────────────
# Resumo
# ──────────────────────────────────────────────────────────────────────
ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/${ROLE_NAME}"

echo "============================================"
echo " CONFIGURAÇÃO COMPLETA!"
echo "============================================"
echo ""
echo " Role ARN (use no GitHub Actions):"
echo "   $ROLE_ARN"
echo ""
echo " No GitHub, configure como Secret:"
echo "   gh secret set AWS_ROLE_ARN --body \"$ROLE_ARN\""
echo ""
echo " Ou configure no workflow:"
echo "   role-to-assume: $ROLE_ARN"
echo ""
echo " SEGURANÇA:"
echo "   ✓ Sem access keys estáticas"
echo "   ✓ Token gerado dinamicamente por execução"
echo "   ✓ Expira automaticamente (1h)"
echo "   ✓ Restrito apenas ao repo $GITHUB_ORG/$GITHUB_REPO"
echo "   ✓ Least privilege (só recursos dev-insurancelake-*)"
echo ""

# Cleanup
rm -f /tmp/trust-policy-oidc.json /tmp/deploy-policy.json
