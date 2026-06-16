#!/usr/bin/env python3
"""
Insurance Analytics Platform - Gerador de Massa de Dados Sintéticos

Gera dados consistentes para:
- PolicyData (3 anos de histórico, múltiplas LOBs, estados, new/renewal)
- ClaimData (sinistros associados às apólices, distribuição realista)
- ProposalData (propostas/cotações - nem todas viram apólice)
- BillingData (parcelas de pagamento)

Uso no AWS CloudShell ou Glue Python Shell:
    python3 scripts/generate-sample-data.py

Uso com parâmetros:
    python3 scripts/generate-sample-data.py --policies 5000 --years 3 --output-dir ./generated-data

Após gerar, faça upload para o S3 Collect bucket:
    aws s3 sync ./generated-data/ s3://COLLECT_BUCKET/SyntheticGeneralData/
"""

import csv
import random
import os
import argparse
from datetime import datetime, timedelta
from typing import List, Dict

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO
# ─────────────────────────────────────────────────────────────────────────────

STATES = ['SP', 'RJ', 'MG', 'RS', 'PR', 'BA', 'SC', 'PE', 'CE', 'DF', 'GO', 'PA']
LOBS = ['Auto', 'Home', 'Business', 'Life', 'Health']
CLAIM_TYPES_BY_LOB = {
    'Auto': ['Collision', 'Theft', 'Total Loss', 'Glass', 'Third Party'],
    'Home': ['Fire', 'Water Damage', 'Theft', 'Storm', 'Electrical'],
    'Business': ['Liability', 'Property Damage', 'Business Interruption', 'Cyber', 'Workers Comp'],
    'Life': ['Death', 'Disability', 'Critical Illness'],
    'Health': ['Hospitalization', 'Surgery', 'Outpatient', 'Dental', 'Vision'],
}
PREMIUM_RANGES = {
    'Auto': (3000, 25000),
    'Home': (5000, 40000),
    'Business': (15000, 120000),
    'Life': (2000, 15000),
    'Health': (4000, 20000),
}
CLAIM_SEVERITY = {
    'Auto': (1000, 50000),
    'Home': (2000, 80000),
    'Business': (5000, 200000),
    'Life': (10000, 500000),
    'Health': (500, 30000),
}

FIRST_NAMES = [
    'João', 'Maria', 'Carlos', 'Ana', 'Pedro', 'Fernanda', 'Lucas', 'Juliana',
    'Roberto', 'Lucia', 'Fernando', 'Camila', 'André', 'Patricia', 'Ricardo',
    'Beatriz', 'Marcos', 'Larissa', 'Gabriel', 'Amanda', 'Rafael', 'Isabela',
    'Bruno', 'Carolina', 'Diego', 'Vanessa', 'Thiago', 'Daniela', 'Eduardo', 'Renata'
]
LAST_NAMES = [
    'Silva', 'Santos', 'Oliveira', 'Costa', 'Ferreira', 'Souza', 'Lima', 'Mendes',
    'Pereira', 'Rodrigues', 'Almeida', 'Nascimento', 'Carvalho', 'Gomes', 'Ribeiro',
    'Martins', 'Araújo', 'Barbosa', 'Moreira', 'Cardoso', 'Dias', 'Correia'
]
COMPANY_NAMES = [
    'Tech Solutions Ltda', 'Empresa ABC SA', 'Global Corp', 'Inova Sistemas',
    'Brasil Logística', 'Construtora Alfa', 'Rede Varejo', 'Grupo Energia',
    'Saúde Total', 'Auto Peças Nacional', 'Indústria Beta', 'Comercial Delta',
    'Agro Business', 'Digital Services', 'Pharma Brasil', 'Transportes Express'
]

PROPOSAL_STATUS = ['Accepted', 'Rejected', 'Pending', 'Expired', 'Cancelled']
BILLING_STATUS = ['Paid', 'Pending', 'Overdue', 'Cancelled']

# ─────────────────────────────────────────────────────────────────────────────
# GERADORES
# ─────────────────────────────────────────────────────────────────────────────

def generate_name(lob: str) -> str:
    """Gera nome de pessoa ou empresa baseado na LOB"""
    if lob == 'Business':
        return random.choice(COMPANY_NAMES)
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def generate_policies(num_policies: int, start_year: int, end_year: int) -> List[Dict]:
    """Gera apólices com distribuição realista ao longo dos anos"""
    policies = []
    policy_counter = 0

    for year in range(start_year, end_year + 1):
        # Distribuir apólices ao longo do ano
        policies_this_year = num_policies // (end_year - start_year + 1)
        # Mais renovações em anos posteriores
        renewal_rate = min(0.3 + (year - start_year) * 0.1, 0.7)

        for i in range(policies_this_year):
            policy_counter += 1
            lob = random.choice(LOBS)
            state = random.choice(STATES)
            is_renewal = random.random() < renewal_rate

            # Data efetiva distribuída ao longo do ano
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            effective_date = datetime(year, month, day)
            # Duração: 12 meses (maioria) ou 6 meses (alguns)
            term_months = random.choice([12, 12, 12, 12, 6])
            expiration_date = effective_date + timedelta(days=term_months * 30)

            premium_min, premium_max = PREMIUM_RANGES[lob]
            written_premium = round(random.uniform(premium_min, premium_max), 2)

            # Earned premium proporcional ao tempo decorrido
            today = datetime.now()
            if expiration_date < today:
                earned_premium = written_premium
            elif effective_date > today:
                earned_premium = 0
            else:
                days_elapsed = (today - effective_date).days
                total_days = (expiration_date - effective_date).days
                earned_premium = round(written_premium * (days_elapsed / max(total_days, 1)), 2)

            policies.append({
                'PolicyNumber': f"POL-{year}-{policy_counter:05d}",
                'EffectiveDate': effective_date.strftime('%m/%d/%Y'),
                'ExpirationDate': expiration_date.strftime('%m/%d/%Y'),
                'WrittenPremiumAmount': written_premium,
                'EarnedPremium': earned_premium,
                'NewOrRenewal': 'Renewal' if is_renewal else 'New',
                'LineOfBusiness': lob,
                'State': state,
                'InsuredName': generate_name(lob),
            })

    return policies


def generate_claims(policies: List[Dict], claim_frequency: float = 0.15) -> List[Dict]:
    """Gera sinistros baseados nas apólices (frequência configurável)"""
    claims = []
    claim_counter = 0

    for policy in policies:
        # Nem toda apólice tem sinistro
        if random.random() > claim_frequency:
            continue

        lob = policy['LineOfBusiness']
        effective = datetime.strptime(policy['EffectiveDate'], '%m/%d/%Y')
        expiration = datetime.strptime(policy['ExpirationDate'], '%m/%d/%Y')

        # Quantidade de sinistros (maioria 1, alguns 2-3)
        num_claims = random.choices([1, 2, 3], weights=[0.75, 0.20, 0.05])[0]

        for _ in range(num_claims):
            claim_counter += 1

            # Data do acidente dentro da vigência
            days_in_policy = max((expiration - effective).days, 1)
            accident_offset = random.randint(0, days_in_policy)
            accident_date = effective + timedelta(days=accident_offset)

            # Severidade baseada na LOB
            sev_min, sev_max = CLAIM_SEVERITY[lob]
            amount = round(random.uniform(sev_min, sev_max), 2)

            # Status: mais antigos têm mais chance de estar Paid
            days_since = (datetime.now() - accident_date).days
            if days_since > 180:
                status = random.choices(['Paid', 'Closed', 'Open'], weights=[0.7, 0.2, 0.1])[0]
            elif days_since > 60:
                status = random.choices(['Paid', 'Open', 'Under Review'], weights=[0.4, 0.4, 0.2])[0]
            else:
                status = random.choices(['Open', 'Under Review', 'Paid'], weights=[0.5, 0.3, 0.2])[0]

            claim_type = random.choice(CLAIM_TYPES_BY_LOB[lob])

            claims.append({
                'ClaimId': f"CLM-{claim_counter:06d}",
                'PolicyNumber': policy['PolicyNumber'],
                'AccidentDate': accident_date.strftime('%Y-%m-%d'),
                'AccidentYearTotalIncurredAmount': amount,
                'ClaimStatus': status,
                'ClaimType': claim_type,
            })

    return claims


def generate_proposals(num_proposals: int, start_year: int, end_year: int) -> List[Dict]:
    """Gera propostas/cotações (nem todas viram apólice)"""
    proposals = []

    for i in range(num_proposals):
        year = random.randint(start_year, end_year)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        proposal_date = datetime(year, month, day)

        lob = random.choice(LOBS)
        state = random.choice(STATES)
        premium_min, premium_max = PREMIUM_RANGES[lob]
        quoted_premium = round(random.uniform(premium_min, premium_max), 2)

        # Taxa de conversão ~40%
        status = random.choices(
            PROPOSAL_STATUS,
            weights=[0.40, 0.25, 0.10, 0.15, 0.10]
        )[0]

        proposals.append({
            'ProposalId': f"PROP-{year}-{i+1:05d}",
            'ProposalDate': proposal_date.strftime('%Y-%m-%d'),
            'ProspectName': generate_name(lob),
            'LineOfBusiness': lob,
            'State': state,
            'QuotedPremium': quoted_premium,
            'Status': status,
            'Channel': random.choice(['Direct', 'Broker', 'Digital', 'Partnership']),
            'AgentCode': f"AGT-{random.randint(100, 999)}",
        })

    return proposals


def generate_billing(policies: List[Dict]) -> List[Dict]:
    """Gera parcelas de faturamento para cada apólice"""
    billing = []
    bill_counter = 0

    for policy in policies:
        written_premium = policy['WrittenPremiumAmount']
        effective = datetime.strptime(policy['EffectiveDate'], '%m/%d/%Y')

        # Número de parcelas: 1, 4, ou 12
        num_installments = random.choice([1, 4, 4, 12, 12])
        installment_amount = round(written_premium / num_installments, 2)

        for inst in range(num_installments):
            bill_counter += 1
            due_date = effective + timedelta(days=30 * inst)

            # Status baseado na data
            if due_date < datetime.now():
                status = random.choices(['Paid', 'Paid', 'Paid', 'Overdue'], weights=[0.85, 0.05, 0.05, 0.05])[0]
            else:
                status = 'Pending'

            billing.append({
                'BillingId': f"BILL-{bill_counter:07d}",
                'PolicyNumber': policy['PolicyNumber'],
                'InstallmentNumber': inst + 1,
                'TotalInstallments': num_installments,
                'DueDate': due_date.strftime('%Y-%m-%d'),
                'Amount': installment_amount,
                'Status': status,
                'PaymentMethod': random.choice(['CreditCard', 'BankSlip', 'DirectDebit', 'PIX']),
            })

    return billing


# ─────────────────────────────────────────────────────────────────────────────
# ESCRITOR CSV
# ─────────────────────────────────────────────────────────────────────────────

def write_csv(data: List[Dict], filepath: str):
    """Escreve lista de dicts como CSV"""
    if not data:
        return
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"  ✓ {filepath} ({len(data)} registros)")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Gera dados sintéticos de seguros')
    parser.add_argument('--policies', type=int, default=3000, help='Número de apólices')
    parser.add_argument('--proposals', type=int, default=5000, help='Número de propostas')
    parser.add_argument('--years', type=int, default=3, help='Anos de histórico')
    parser.add_argument('--claim-frequency', type=float, default=0.15, help='Frequência de sinistros (0-1)')
    parser.add_argument('--output-dir', type=str, default='./generated-data', help='Diretório de saída')
    parser.add_argument('--seed', type=int, default=42, help='Seed para reprodutibilidade')
    args = parser.parse_args()

    random.seed(args.seed)
    end_year = datetime.now().year
    start_year = end_year - args.years + 1

    print("============================================")
    print(" Gerador de Dados Sintéticos - Seguros")
    print("============================================")
    print(f"  Políticas:    {args.policies}")
    print(f"  Propostas:    {args.proposals}")
    print(f"  Período:      {start_year}-{end_year}")
    print(f"  Freq. Claims: {args.claim_frequency:.0%}")
    print(f"  Output:       {args.output_dir}")
    print("")

    # Gerar dados
    print("Gerando dados...")
    policies = generate_policies(args.policies, start_year, end_year)
    claims = generate_claims(policies, args.claim_frequency)
    proposals = generate_proposals(args.proposals, start_year, end_year)
    billing = generate_billing(policies)

    # Escrever CSVs (organizados por pasta = tabela no pipeline)
    print("\nEscrevendo arquivos...")
    write_csv(policies, f"{args.output_dir}/PolicyData/policy-data.csv")
    write_csv(claims, f"{args.output_dir}/ClaimData/claim-data.csv")
    write_csv(proposals, f"{args.output_dir}/ProposalData/proposal-data.csv")
    write_csv(billing, f"{args.output_dir}/BillingData/billing-data.csv")

    # Gerar arquivos particionados por ano (para UC3 - histórico)
    print("\nGerando partições anuais...")
    for year in range(start_year, end_year + 1):
        year_policies = [p for p in policies if p['EffectiveDate'].endswith(f"/{year}")]
        year_claims = [c for c in claims if c['AccidentDate'].startswith(str(year))]
        if year_policies:
            write_csv(year_policies, f"{args.output_dir}/PolicyData/{year}/01/01/policy-data-{year}.csv")
        if year_claims:
            write_csv(year_claims, f"{args.output_dir}/ClaimData/{year}/01/01/claim-data-{year}.csv")

    # Resumo
    print("\n============================================")
    print(" DADOS GERADOS COM SUCESSO!")
    print("============================================")
    print(f"  Apólices:     {len(policies)}")
    print(f"  Sinistros:    {len(claims)}")
    print(f"  Propostas:    {len(proposals)}")
    print(f"  Faturamento:  {len(billing)}")
    print(f"  Loss Ratio:   {sum(c['AccidentYearTotalIncurredAmount'] for c in claims) / sum(p['EarnedPremium'] for p in policies if p['EarnedPremium'] > 0):.1%}")
    print("")
    print("Upload para S3:")
    print(f"  aws s3 sync {args.output_dir}/ s3://COLLECT_BUCKET/SyntheticGeneralData/")
    print("")
    print("Ou por tabela (dispara pipeline individual):")
    print(f"  aws s3 cp {args.output_dir}/PolicyData/policy-data.csv s3://BUCKET/SyntheticGeneralData/PolicyData/")
    print(f"  aws s3 cp {args.output_dir}/ClaimData/claim-data.csv s3://BUCKET/SyntheticGeneralData/ClaimData/")
    print(f"  aws s3 cp {args.output_dir}/ProposalData/proposal-data.csv s3://BUCKET/SyntheticGeneralData/ProposalData/")
    print(f"  aws s3 cp {args.output_dir}/BillingData/billing-data.csv s3://BUCKET/SyntheticGeneralData/BillingData/")


if __name__ == '__main__':
    main()
