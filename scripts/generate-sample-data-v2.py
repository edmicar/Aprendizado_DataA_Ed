#!/usr/bin/env python3
"""
Insurance Analytics Platform - Gerador de Massa de Dados v2
===========================================================

Gera dados CONSISTENTES e SEMANTICAMENTE REALISTAS para todas as 5 trilhas:
- PolicyData   (apólices) - base para tudo
- ClaimData    (sinistros) - vinculado a apólices
- BillingData  (faturamento) - vinculado a apólices
- ProposalData (propostas/cotações) - funil comercial
- FraudData    (avaliações de fraude) - vinculado a sinistros

CARACTERÍSTICAS:
- Integridade referencial entre TODAS as tabelas
- Distribuições realistas baseadas no mercado brasileiro de seguros
- Sazonalidade (mais sinistros auto em feriados, mais incêndios no inverno)
- Correlações de negócio (inadimplentes têm mais claims, apólices novas mais fraude)
- Dados sujos intencionais (configurável) para exercícios de Data Quality
- Escalável de 10 a 1.000.000+ registros

USO:
    python scripts/generate-sample-data-v2.py
    python scripts/generate-sample-data-v2.py --policies 50000 --years 3
    python scripts/generate-sample-data-v2.py --policies 100 --dirty --dirty-rate 0.05
    python scripts/generate-sample-data-v2.py --output-dir ./generated-data --format parquet

UPLOAD PARA S3:
    aws s3 sync ./generated-data/ s3://COLLECT_BUCKET/SyntheticGeneralData/
"""

import csv
import json
import random
import os
import sys
import argparse
import hashlib
from datetime import datetime, timedelta, date
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field, asdict
from decimal import Decimal, ROUND_HALF_UP

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO DE MERCADO (baseado em dados reais SUSEP 2023)
# ═══════════════════════════════════════════════════════════════════════════════

# Distribuição de LOBs no mercado brasileiro (market share aproximado)
LOB_DISTRIBUTION = {
    'Auto': 0.42,       # 42% da carteira
    'Home': 0.18,       # 18%
    'Business': 0.15,   # 15%
    'Life': 0.15,       # 15%
    'Health': 0.10,     # 10%
}

# Distribuição geográfica (proporcional ao PIB estadual)
STATE_DISTRIBUTION = {
    'SP': 0.32, 'RJ': 0.14, 'MG': 0.10, 'RS': 0.07, 'PR': 0.07,
    'BA': 0.05, 'SC': 0.05, 'PE': 0.04, 'DF': 0.04, 'CE': 0.03,
    'GO': 0.03, 'PA': 0.02, 'ES': 0.02, 'MA': 0.01, 'AM': 0.01,
}

# Prêmios médios por LOB e tipo (New vs Renewal) - valores em R$
PREMIUM_PARAMS = {
    'Auto': {'new_mean': 4200, 'new_std': 1800, 'renewal_mean': 3800, 'renewal_std': 1500,
             'min': 1200, 'max': 35000},
    'Home': {'new_mean': 8500, 'new_std': 4000, 'renewal_mean': 7800, 'renewal_std': 3500,
             'min': 2000, 'max': 60000},
    'Business': {'new_mean': 45000, 'new_std': 30000, 'renewal_mean': 42000, 'renewal_std': 28000,
                 'min': 8000, 'max': 500000},
    'Life': {'new_mean': 6000, 'new_std': 3000, 'renewal_mean': 5500, 'renewal_std': 2800,
             'min': 1500, 'max': 50000},
    'Health': {'new_mean': 9000, 'new_std': 4500, 'renewal_mean': 10000, 'renewal_std': 5000,
               'min': 3000, 'max': 45000},
}

# Frequência de sinistros por LOB (% de apólices com ao menos 1 claim/ano)
CLAIM_FREQUENCY = {
    'Auto': 0.12,       # 12% das apólices auto têm sinistro
    'Home': 0.05,       # 5%
    'Business': 0.08,   # 8%
    'Life': 0.02,       # 2%
    'Health': 0.25,     # 25% (consultas, exames)
}

# Severidade média de sinistros por LOB (% do prêmio)
CLAIM_SEVERITY_PCT = {
    'Auto': {'mean': 0.65, 'std': 0.4, 'max_mult': 5.0},
    'Home': {'mean': 1.2, 'std': 0.8, 'max_mult': 8.0},
    'Business': {'mean': 0.8, 'std': 0.6, 'max_mult': 10.0},
    'Life': {'mean': 15.0, 'std': 5.0, 'max_mult': 30.0},
    'Health': {'mean': 0.3, 'std': 0.2, 'max_mult': 3.0},
}

# Tipos de sinistro por LOB com peso (distribuição realista)
CLAIM_TYPES = {
    'Auto': [('Collision', 0.40), ('Theft', 0.15), ('Total Loss', 0.10),
             ('Glass', 0.15), ('Third Party', 0.12), ('Fire', 0.03), ('Flood', 0.05)],
    'Home': [('Fire', 0.10), ('Water Damage', 0.25), ('Theft', 0.15),
             ('Storm', 0.20), ('Electrical', 0.15), ('Structural', 0.10), ('Flood', 0.05)],
    'Business': [('Liability', 0.20), ('Property Damage', 0.20), ('Business Interruption', 0.15),
                 ('Cyber', 0.10), ('Workers Comp', 0.15), ('Equipment', 0.10), ('Fire', 0.10)],
    'Life': [('Death', 0.30), ('Disability', 0.35), ('Critical Illness', 0.25),
             ('Accident', 0.10)],
    'Health': [('Hospitalization', 0.20), ('Surgery', 0.15), ('Outpatient', 0.30),
               ('Dental', 0.15), ('Vision', 0.10), ('Maternity', 0.10)],
}

# Canais de venda com taxa de conversão realista
CHANNELS = {
    'Direct': {'weight': 0.25, 'conversion': 0.55, 'avg_discount': 0.0},
    'Broker': {'weight': 0.35, 'conversion': 0.65, 'avg_discount': 0.05},
    'Digital': {'weight': 0.25, 'conversion': 0.35, 'avg_discount': 0.10},
    'Partnership': {'weight': 0.15, 'conversion': 0.45, 'avg_discount': 0.03},
}

# Métodos de pagamento por faixa de prêmio
PAYMENT_METHODS = {
    'low': [('PIX', 0.35), ('BankSlip', 0.30), ('CreditCard', 0.25), ('DirectDebit', 0.10)],
    'mid': [('CreditCard', 0.35), ('BankSlip', 0.25), ('DirectDebit', 0.25), ('PIX', 0.15)],
    'high': [('DirectDebit', 0.40), ('CreditCard', 0.30), ('BankSlip', 0.20), ('PIX', 0.10)],
}

# Indicadores de fraude e correlações
FRAUD_INDICATORS = [
    'multiple_claims_short_period',
    'high_value_relative_to_premium',
    'total_loss_new_policy',
    'inconsistent_accident_report',
    'new_policy_quick_claim',
    'repair_shop_flagged',
    'delayed_reporting',
    'high_value_claim',
    'business_interruption_unverified',
    'policyholder_financial_distress',
    'witness_inconsistency',
    'prior_claim_history',
]

# ═══════════════════════════════════════════════════════════════════════════════
# NOMES REALISTAS (CPF-like para dar realismo, mas fictícios)
# ═══════════════════════════════════════════════════════════════════════════════

FIRST_NAMES_M = [
    'João', 'Carlos', 'Pedro', 'Lucas', 'Fernando', 'André', 'Ricardo', 'Marcos',
    'Gabriel', 'Rafael', 'Bruno', 'Diego', 'Thiago', 'Eduardo', 'Roberto', 'Paulo',
    'Gustavo', 'Leonardo', 'Matheus', 'Felipe', 'Daniel', 'Rodrigo', 'Marcelo',
    'Alexandre', 'Vinicius', 'Henrique', 'Leandro', 'Sergio', 'Fabio', 'Renato',
    'José', 'Antonio', 'Francisco', 'Luiz', 'Manoel', 'Joaquim', 'Raimundo',
]

FIRST_NAMES_F = [
    'Maria', 'Ana', 'Fernanda', 'Juliana', 'Camila', 'Patricia', 'Lucia', 'Amanda',
    'Isabela', 'Larissa', 'Beatriz', 'Carolina', 'Vanessa', 'Daniela', 'Renata',
    'Tatiana', 'Cristina', 'Sandra', 'Monica', 'Adriana', 'Simone', 'Claudia',
    'Mariana', 'Leticia', 'Natalia', 'Priscila', 'Bianca', 'Aline', 'Viviane',
    'Gabriela', 'Raquel', 'Luciana', 'Helena', 'Clara', 'Vitoria', 'Rafaela',
]

LAST_NAMES = [
    'Silva', 'Santos', 'Oliveira', 'Souza', 'Rodrigues', 'Ferreira', 'Alves',
    'Pereira', 'Lima', 'Gomes', 'Costa', 'Ribeiro', 'Martins', 'Carvalho',
    'Almeida', 'Lopes', 'Soares', 'Fernandes', 'Vieira', 'Barbosa', 'Rocha',
    'Dias', 'Nascimento', 'Andrade', 'Moreira', 'Nunes', 'Marques', 'Machado',
    'Mendes', 'Freitas', 'Cardoso', 'Ramos', 'Gonçalves', 'Santana', 'Teixeira',
    'Correia', 'Araújo', 'Pinto', 'Campos', 'Castro', 'Moura', 'Melo', 'Azevedo',
]

COMPANY_PREFIXES = [
    'Tech', 'Brasil', 'Global', 'Inova', 'Alpha', 'Omega', 'Neo', 'Pro',
    'Super', 'Mega', 'Ultra', 'Prime', 'Master', 'Smart', 'Fast', 'Top',
    'Rio', 'São Paulo', 'Sul', 'Norte', 'Central', 'Nacional', 'Regional',
]

COMPANY_SUFFIXES = [
    'Solutions', 'Systems', 'Corp', 'Group', 'Services', 'Tech', 'Digital',
    'Logística', 'Transportes', 'Construções', 'Comércio', 'Indústria',
    'Alimentos', 'Energia', 'Saúde', 'Educação', 'Varejo', 'Agro',
]

COMPANY_TYPES = ['Ltda', 'S.A.', 'ME', 'EPP', 'EIRELI']

# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def weighted_choice(options_with_weights):
    """Escolhe item baseado em pesos. options = [(item, weight), ...]"""
    items, weights = zip(*options_with_weights)
    return random.choices(items, weights=weights, k=1)[0]


def weighted_choice_dict(d: dict) -> str:
    """Escolhe key de dict baseado em values como pesos."""
    keys = list(d.keys())
    weights = list(d.values())
    return random.choices(keys, weights=weights, k=1)[0]


def normal_clamp(mean, std, min_val, max_val):
    """Gera valor normal distribution, limitado ao range."""
    val = random.gauss(mean, std)
    return max(min_val, min(max_val, val))


def generate_person_name() -> str:
    """Gera nome de pessoa realista."""
    if random.random() < 0.5:
        first = random.choice(FIRST_NAMES_M)
    else:
        first = random.choice(FIRST_NAMES_F)
    last1 = random.choice(LAST_NAMES)
    # 40% chance de ter dois sobrenomes
    if random.random() < 0.4:
        last2 = random.choice(LAST_NAMES)
        while last2 == last1:
            last2 = random.choice(LAST_NAMES)
        return f"{first} {last1} {last2}"
    return f"{first} {last1}"


def generate_company_name() -> str:
    """Gera nome de empresa realista."""
    prefix = random.choice(COMPANY_PREFIXES)
    suffix = random.choice(COMPANY_SUFFIXES)
    ctype = random.choice(COMPANY_TYPES)
    return f"{prefix} {suffix} {ctype}"


def generate_insured_name(lob: str) -> str:
    """Gera nome baseado no LOB (empresas para Business)."""
    if lob == 'Business':
        return generate_company_name()
    return generate_person_name()


def date_range_random(start: date, end: date) -> date:
    """Data aleatória entre start e end."""
    delta = (end - start).days
    if delta <= 0:
        return start
    return start + timedelta(days=random.randint(0, delta))


def seasonal_weight(month: int, lob: str) -> float:
    """Peso sazonal para geração de claims (mais no verão para auto, inverno para fire)."""
    if lob == 'Auto':
        # Mais acidentes em dezembro/janeiro (festas) e julho (férias)
        seasonal = {1: 1.3, 2: 1.0, 3: 0.9, 4: 0.9, 5: 0.8, 6: 0.9,
                    7: 1.2, 8: 0.9, 9: 0.9, 10: 1.0, 11: 1.1, 12: 1.4}
    elif lob == 'Home':
        # Mais danos por chuva no verão (nov-mar)
        seasonal = {1: 1.4, 2: 1.3, 3: 1.2, 4: 0.8, 5: 0.7, 6: 0.6,
                    7: 0.6, 8: 0.7, 9: 0.8, 10: 1.0, 11: 1.2, 12: 1.3}
    else:
        seasonal = {m: 1.0 for m in range(1, 13)}
    return seasonal.get(month, 1.0)

# ═══════════════════════════════════════════════════════════════════════════════
# GERADORES PRINCIPAIS
# ═══════════════════════════════════════════════════════════════════════════════

class InsuranceDataGenerator:
    """Gerador principal com estado para garantir integridade referencial."""

    def __init__(self, seed: int = 42, start_year: int = 2022,
                 end_year: int = 2024, dirty: bool = False,
                 dirty_rate: float = 0.03):
        random.seed(seed)
        self.start_year = start_year
        self.end_year = end_year
        self.dirty = dirty
        self.dirty_rate = dirty_rate
        self.today = date.today()

        # Contadores
        self.policy_counter = 0
        self.claim_counter = 0
        self.billing_counter = 0
        self.proposal_counter = 0
        self.fraud_counter = 0
        self.agent_counter = 0

        # Dados gerados (para integridade referencial)
        self.policies: List[Dict] = []
        self.claims: List[Dict] = []
        self.billing: List[Dict] = []
        self.proposals: List[Dict] = []
        self.fraud_assessments: List[Dict] = []

        # Agentes (pool fixo)
        self.agents = [f"AGT-{i:03d}" for i in range(1, 51)]

        # Assessores de fraude
        self.assessors = [f"ASR-{i:02d}" for i in range(1, 11)]

    def generate_all(self, num_policies: int, num_extra_proposals: int = 0):
        """Gera todas as bases com integridade referencial."""
        print("=" * 60)
        print(" GERADOR DE DADOS v2 — Insurance Analytics Platform")
        print("=" * 60)
        print(f"  Apólices solicitadas:  {num_policies}")
        print(f"  Período:              {self.start_year}-{self.end_year}")
        print(f"  Dados sujos:          {'Sim' if self.dirty else 'Não'}")
        if self.dirty:
            print(f"  Taxa de sujeira:      {self.dirty_rate:.1%}")
        print()

        # 1. Gerar propostas (funil: nem toda vira apólice)
        print("[1/5] Gerando propostas...")
        total_proposals = int(num_policies / 0.55)  # ~55% conversão média
        total_proposals += num_extra_proposals
        self._generate_proposals(total_proposals)

        # 2. Gerar apólices (a partir de propostas aceitas + diretas)
        print("[2/5] Gerando apólices...")
        self._generate_policies(num_policies)

        # 3. Gerar billing (parcelas para cada apólice)
        print("[3/5] Gerando faturamento...")
        self._generate_billing()

        # 4. Gerar claims (sinistros vinculados a apólices)
        print("[4/5] Gerando sinistros...")
        self._generate_claims()

        # 5. Gerar fraud assessments (para cada claim)
        print("[5/5] Gerando avaliações de fraude...")
        self._generate_fraud()

        # Dados sujos (opcional)
        if self.dirty:
            print(f"\n[DIRTY] Injetando {self.dirty_rate:.1%} de dados sujos...")
            self._inject_dirty_data()

        print("\n" + "=" * 60)
        print(" GERAÇÃO COMPLETA!")
        print("=" * 60)
        self._print_summary()

    def _generate_proposals(self, total: int):
        """Gera propostas com taxa de conversão realista por canal."""
        for i in range(total):
            self.proposal_counter += 1
            year = random.randint(self.start_year, self.end_year)
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            proposal_date = date(year, month, day)

            lob = weighted_choice_dict(LOB_DISTRIBUTION)
            state = weighted_choice_dict(STATE_DISTRIBUTION)
            channel = weighted_choice([(k, v['weight']) for k, v in CHANNELS.items()])
            agent = random.choice(self.agents)

            params = PREMIUM_PARAMS[lob]
            quoted_premium = round(normal_clamp(
                params['new_mean'], params['new_std'], params['min'], params['max']
            ), 2)

            # Conversão baseada no canal
            conv_rate = CHANNELS[channel]['conversion']
            # Ajustar por LOB (Business converte menos por ser mais complexo)
            if lob == 'Business':
                conv_rate *= 0.8
            elif lob == 'Health':
                conv_rate *= 1.1

            if random.random() < conv_rate:
                status = 'Accepted'
            else:
                status = random.choices(
                    ['Rejected', 'Expired', 'Pending', 'Cancelled'],
                    weights=[0.35, 0.30, 0.20, 0.15]
                )[0]
                # Pending só faz sentido para propostas recentes
                if status == 'Pending' and proposal_date < self.today - timedelta(days=60):
                    status = 'Expired'

            self.proposals.append({
                'ProposalId': f"PROP-{year}-{self.proposal_counter:06d}",
                'ProposalDate': proposal_date.isoformat(),
                'ProspectName': generate_insured_name(lob),
                'LineOfBusiness': lob,
                'State': state,
                'QuotedPremium': quoted_premium,
                'Status': status,
                'Channel': channel,
                'AgentCode': agent,
            })

    def _generate_policies(self, num_policies: int):
        """Gera apólices. Parte vem de propostas aceitas, parte é renovação."""
        # Propostas aceitas → viram apólices
        accepted = [p for p in self.proposals if p['Status'] == 'Accepted']
        random.shuffle(accepted)

        # Usar propostas aceitas para criar apólices (até atingir o target)
        policies_from_proposals = min(len(accepted), int(num_policies * 0.6))
        renewal_count = num_policies - policies_from_proposals

        # Apólices de propostas aceitas
        for i in range(policies_from_proposals):
            self.policy_counter += 1
            prop = accepted[i]
            proposal_date = date.fromisoformat(prop['ProposalDate'])
            effective = proposal_date + timedelta(days=random.randint(5, 30))
            term = random.choices([365, 180], weights=[0.85, 0.15])[0]
            expiration = effective + timedelta(days=term)

            params = PREMIUM_PARAMS[prop['LineOfBusiness']]
            discount = CHANNELS.get(prop['Channel'], {}).get('avg_discount', 0)
            written = round(prop['QuotedPremium'] * (1 - discount), 2)

            earned = self._calc_earned_premium(written, effective, expiration)

            self.policies.append({
                'PolicyNumber': f"POL-{effective.year}-{self.policy_counter:06d}",
                'EffectiveDate': effective.strftime('%m/%d/%Y'),
                'ExpirationDate': expiration.strftime('%m/%d/%Y'),
                'WrittenPremiumAmount': written,
                'EarnedPremium': earned,
                'NewOrRenewal': 'New',
                'LineOfBusiness': prop['LineOfBusiness'],
                'State': prop['State'],
                'InsuredName': prop['ProspectName'],
            })

        # Apólices de renovação (não vieram de proposta)
        for i in range(renewal_count):
            self.policy_counter += 1
            year = random.randint(self.start_year, self.end_year)
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            effective = date(year, month, day)
            term = random.choices([365, 180], weights=[0.9, 0.1])[0]
            expiration = effective + timedelta(days=term)

            lob = weighted_choice_dict(LOB_DISTRIBUTION)
            state = weighted_choice_dict(STATE_DISTRIBUTION)
            params = PREMIUM_PARAMS[lob]

            written = round(normal_clamp(
                params['renewal_mean'], params['renewal_std'],
                params['min'], params['max']
            ), 2)
            earned = self._calc_earned_premium(written, effective, expiration)

            self.policies.append({
                'PolicyNumber': f"POL-{year}-{self.policy_counter:06d}",
                'EffectiveDate': effective.strftime('%m/%d/%Y'),
                'ExpirationDate': expiration.strftime('%m/%d/%Y'),
                'WrittenPremiumAmount': written,
                'EarnedPremium': earned,
                'NewOrRenewal': 'Renewal',
                'LineOfBusiness': lob,
                'State': state,
                'InsuredName': generate_insured_name(lob),
            })

    def _calc_earned_premium(self, written: float, effective: date, expiration: date) -> float:
        """Calcula prêmio ganho proporcional ao tempo decorrido."""
        if expiration <= self.today:
            return written
        if effective >= self.today:
            return 0.0
        days_elapsed = (self.today - effective).days
        total_days = (expiration - effective).days
        if total_days <= 0:
            return written
        return round(written * (days_elapsed / total_days), 2)

    def _generate_billing(self):
        """Gera parcelas de pagamento para cada apólice."""
        for pol in self.policies:
            self.billing_counter += 1
            written = pol['WrittenPremiumAmount']
            effective = datetime.strptime(pol['EffectiveDate'], '%m/%d/%Y').date()

            # Número de parcelas baseado no valor
            if written < 5000:
                installments = random.choices([1, 4], weights=[0.4, 0.6])[0]
            elif written < 20000:
                installments = random.choices([1, 4, 12], weights=[0.1, 0.5, 0.4])[0]
            else:
                installments = random.choices([4, 12], weights=[0.3, 0.7])[0]

            amount = round(written / installments, 2)

            # Método de pagamento baseado no valor
            if written < 5000:
                tier = 'low'
            elif written < 20000:
                tier = 'mid'
            else:
                tier = 'high'
            method = weighted_choice(PAYMENT_METHODS[tier])

            # Gerar parcelas
            # Inadimplência correlacionada com LOB e tipo
            base_overdue_prob = 0.04  # 4% base
            if pol['NewOrRenewal'] == 'New':
                base_overdue_prob *= 1.5  # Novos inadimplem mais
            if pol['LineOfBusiness'] == 'Auto':
                base_overdue_prob *= 1.3  # Auto tem mais inadimplência

            for inst in range(installments):
                self.billing_counter += 1
                due_date = effective + timedelta(days=30 * inst)

                if due_date < self.today:
                    if random.random() < base_overdue_prob:
                        status = 'Overdue'
                    else:
                        status = random.choices(['Paid', 'Cancelled'], weights=[0.97, 0.03])[0]
                else:
                    status = 'Pending'

                self.billing.append({
                    'BillingId': f"BILL-{self.billing_counter:07d}",
                    'PolicyNumber': pol['PolicyNumber'],
                    'InstallmentNumber': inst + 1,
                    'TotalInstallments': installments,
                    'DueDate': due_date.isoformat(),
                    'Amount': amount,
                    'Status': status,
                    'PaymentMethod': method,
                })

    def _generate_claims(self):
        """Gera sinistros vinculados a apólices com distribuição realista."""
        for pol in self.policies:
            lob = pol['LineOfBusiness']
            freq = CLAIM_FREQUENCY[lob]

            # Inadimplentes têm mais claims (correlação de negócio)
            pol_bills = [b for b in self.billing if b['PolicyNumber'] == pol['PolicyNumber']]
            overdue_count = sum(1 for b in pol_bills if b['Status'] == 'Overdue')
            if overdue_count > 0:
                freq *= 1.5  # 50% mais claims para inadimplentes

            # Verificar se esta apólice terá claims
            if random.random() > freq:
                continue

            effective = datetime.strptime(pol['EffectiveDate'], '%m/%d/%Y').date()
            expiration = datetime.strptime(pol['ExpirationDate'], '%m/%d/%Y').date()

            # Quantos claims (maioria 1)
            num_claims = random.choices([1, 2, 3, 4], weights=[0.72, 0.20, 0.06, 0.02])[0]

            for _ in range(num_claims):
                self.claim_counter += 1
                # Data do acidente dentro da vigência
                accident = date_range_random(effective, min(expiration, self.today))

                # Aplicar sazonalidade
                if random.random() > seasonal_weight(accident.month, lob) * 0.7:
                    continue  # Skip baseado em sazonalidade

                # Severidade
                sev = CLAIM_SEVERITY_PCT[lob]
                severity_pct = normal_clamp(sev['mean'], sev['std'], 0.05, sev['max_mult'])
                amount = round(pol['WrittenPremiumAmount'] * severity_pct, 2)
                amount = max(500, min(amount, 2000000))  # Floor R$500, cap R$2M

                # Status baseado em idade
                days_since = (self.today - accident).days
                if days_since > 180:
                    status = random.choices(['Paid', 'Closed', 'Denied', 'Open'],
                                           weights=[0.60, 0.20, 0.10, 0.10])[0]
                elif days_since > 60:
                    status = random.choices(['Paid', 'Open', 'Denied'],
                                           weights=[0.40, 0.45, 0.15])[0]
                else:
                    status = random.choices(['Open', 'Paid'],
                                           weights=[0.70, 0.30])[0]

                claim_type = weighted_choice(CLAIM_TYPES[lob])

                self.claims.append({
                    'ClaimId': f"CLM-{self.claim_counter:06d}",
                    'PolicyNumber': pol['PolicyNumber'],
                    'AccidentDate': accident.isoformat(),
                    'AccidentYearTotalIncurredAmount': amount,
                    'ClaimStatus': status,
                    'ClaimType': claim_type,
                })

    def _generate_fraud(self):
        """Gera avaliações de fraude para cada sinistro."""
        for claim in self.claims:
            self.fraud_counter += 1
            accident = date.fromisoformat(claim['AccidentDate'])
            assessment_date = accident + timedelta(days=random.randint(1, 14))

            # Encontrar a apólice correspondente
            pol = next((p for p in self.policies
                        if p['PolicyNumber'] == claim['PolicyNumber']), None)

            # Calcular fraud score baseado em indicadores reais
            score = 0.0
            indicators = []

            # Fator: apólice nova com claim rápido
            if pol and pol['NewOrRenewal'] == 'New':
                eff = datetime.strptime(pol['EffectiveDate'], '%m/%d/%Y').date()
                days_to_claim = (accident - eff).days
                if days_to_claim < 60:
                    score += 0.20
                    indicators.append('new_policy_quick_claim')

            # Fator: valor alto relativo ao prêmio
            if pol and claim['AccidentYearTotalIncurredAmount'] > pol['WrittenPremiumAmount'] * 2:
                score += 0.15
                indicators.append('high_value_relative_to_premium')

            # Fator: total loss em apólice nova
            if pol and pol['NewOrRenewal'] == 'New' and claim['ClaimType'] == 'Total Loss':
                score += 0.25
                indicators.append('total_loss_new_policy')

            # Fator: valor absoluto alto
            if claim['AccidentYearTotalIncurredAmount'] > 100000:
                score += 0.10
                indicators.append('high_value_claim')

            # Fator: inadimplência do segurado
            pol_bills = [b for b in self.billing
                         if b['PolicyNumber'] == claim['PolicyNumber']]
            overdue = sum(1 for b in pol_bills if b['Status'] == 'Overdue')
            if overdue > 0:
                score += 0.15
                indicators.append('policyholder_financial_distress')

            # Fator: múltiplos claims no período
            same_pol_claims = [c for c in self.claims
                               if c['PolicyNumber'] == claim['PolicyNumber']]
            if len(same_pol_claims) > 2:
                score += 0.20
                indicators.append('multiple_claims_short_period')

            # Ruído aleatório (nem tudo é previsível)
            score += random.gauss(0, 0.08)
            score = max(0.0, min(1.0, round(score, 2)))

            # Status de investigação baseado no score
            if score >= 0.7:
                inv_status = random.choices(
                    ['Under Investigation', 'Confirmed Fraud', 'Pending Review'],
                    weights=[0.5, 0.2, 0.3])[0]
            elif score >= 0.4:
                inv_status = random.choices(
                    ['Pending Review', 'Cleared', 'Under Investigation'],
                    weights=[0.4, 0.4, 0.2])[0]
            else:
                inv_status = random.choices(
                    ['Cleared', 'Pending Review'],
                    weights=[0.9, 0.1])[0]

            indicators_str = ';'.join(indicators) if indicators else 'none'
            assessor = random.choice(self.assessors)

            self.fraud_assessments.append({
                'FraudAssessmentId': f"FRD-{self.fraud_counter:06d}",
                'ClaimId': claim['ClaimId'],
                'PolicyNumber': claim['PolicyNumber'],
                'AssessmentDate': assessment_date.isoformat(),
                'FraudScore': score,
                'FraudIndicators': indicators_str,
                'InvestigationStatus': inv_status,
                'AssessorCode': assessor,
                'Notes': self._generate_fraud_note(score, indicators, inv_status),
            })

    def _generate_fraud_note(self, score, indicators, status):
        """Gera nota textual realista para assessment de fraude."""
        if score < 0.2:
            return random.choice([
                'Sinistro legítimo - documentação completa',
                'Sem indicadores de fraude - liberado',
                'Análise OK - boletim de ocorrência confirma',
                'Caso simples - aprovado pelo assessor',
            ])
        elif score < 0.5:
            return random.choice([
                'Alguns indicadores presentes mas não conclusivos',
                'Monitorar em próximos sinistros do segurado',
                'Valor elevado porém documentação adequada',
                'Aguardando documentação complementar',
            ])
        elif score < 0.7:
            return random.choice([
                'Múltiplos indicadores - requer investigação aprofundada',
                'Padrão atípico identificado - encaminhado para SIU',
                'Inconsistências no relato - perícia solicitada',
                'Histórico do segurado levanta suspeitas',
            ])
        else:
            return random.choice([
                'ALERTA: Forte indicação de fraude - investigação prioritária',
                'Padrão compatível com esquema já identificado',
                'Encaminhado para autoridades - possível quadrilha',
                'Evidências documentais inconsistentes com sinistro declarado',
            ])

    def _inject_dirty_data(self):
        """Injeta dados sujos de forma controlada para exercícios de Data Quality."""
        dirty_types = [
            'invalid_date', 'negative_value', 'null_required', 'duplicate',
            'total_row', 'future_date', 'impossible_value', 'orphan_fk',
            'invalid_status', 'encoding_issue',
        ]

        # Claims sujos
        n_dirty_claims = max(1, int(len(self.claims) * self.dirty_rate))
        for i in range(n_dirty_claims):
            dirty_type = random.choice(dirty_types)
            dirty_claim = self._create_dirty_claim(dirty_type, i)
            self.claims.append(dirty_claim)

        # Policies sujos
        n_dirty_policies = max(1, int(len(self.policies) * self.dirty_rate))
        for i in range(n_dirty_policies):
            dirty_type = random.choice(dirty_types)
            dirty_policy = self._create_dirty_policy(dirty_type, i)
            self.policies.append(dirty_policy)

        # Billing sujos
        n_dirty_billing = max(1, int(len(self.billing) * self.dirty_rate * 0.5))
        for i in range(n_dirty_billing):
            dirty_type = random.choice(dirty_types[:6])
            dirty_bill = self._create_dirty_billing(dirty_type, i)
            self.billing.append(dirty_bill)

    def _create_dirty_claim(self, dirty_type: str, idx: int) -> Dict:
        """Cria um registro de claim intencionalmente corrompido."""
        base = {
            'ClaimId': f"CLM-BAD-{idx+1:04d}",
            'PolicyNumber': f"POL-{self.start_year}-000001",
            'AccidentDate': '2024-03-15',
            'AccidentYearTotalIncurredAmount': 5000.00,
            'ClaimStatus': 'Paid',
            'ClaimType': 'Collision',
        }

        if dirty_type == 'invalid_date':
            base['AccidentDate'] = random.choice(['0000-00-00', '2024-13-45', 'not-a-date', ''])
        elif dirty_type == 'negative_value':
            base['AccidentYearTotalIncurredAmount'] = -random.uniform(1000, 50000)
        elif dirty_type == 'null_required':
            base['PolicyNumber'] = ''
        elif dirty_type == 'duplicate':
            if self.claims:
                orig = random.choice(self.claims[:len(self.claims)//2])
                base = dict(orig)  # Duplicata exata
        elif dirty_type == 'total_row':
            base = {'ClaimId': '', 'PolicyNumber': '', 'AccidentDate': '',
                    'AccidentYearTotalIncurredAmount': 'TOTAL',
                    'ClaimStatus': '', 'ClaimType': str(random.randint(100000, 500000))}
        elif dirty_type == 'future_date':
            future = self.today + timedelta(days=random.randint(30, 365))
            base['AccidentDate'] = future.isoformat()
        elif dirty_type == 'impossible_value':
            base['AccidentYearTotalIncurredAmount'] = random.uniform(50000000, 99999999)
        elif dirty_type == 'orphan_fk':
            base['PolicyNumber'] = f"POL-9999-{random.randint(900000, 999999):06d}"
        elif dirty_type == 'invalid_status':
            base['ClaimStatus'] = random.choice(['Unknown', 'TOTAL', '???', 'N/A'])
        elif dirty_type == 'encoding_issue':
            base['ClaimType'] = random.choice(['Colis\xe3o', 'Roubo/Furto', 'Inc\xeandio'])

        return base

    def _create_dirty_policy(self, dirty_type: str, idx: int) -> Dict:
        """Cria registro de apólice corrompido."""
        base = {
            'PolicyNumber': f"POL-BAD-{idx+1:04d}",
            'EffectiveDate': '01/15/2024', 'ExpirationDate': '01/15/2025',
            'WrittenPremiumAmount': 12000.00, 'EarnedPremium': 6000.00,
            'NewOrRenewal': 'New', 'LineOfBusiness': 'Auto',
            'State': 'SP', 'InsuredName': 'Teste Silva',
        }

        if dirty_type == 'invalid_date':
            base['EffectiveDate'] = random.choice(['13/32/2024', '00/00/0000', 'invalid'])
        elif dirty_type == 'negative_value':
            base['WrittenPremiumAmount'] = -random.uniform(1000, 50000)
        elif dirty_type == 'impossible_value':
            base['EarnedPremium'] = base['WrittenPremiumAmount'] * 2  # Earned > Written
        elif dirty_type == 'invalid_status':
            base['LineOfBusiness'] = random.choice(['Unknown_LOB', 'XPTO', ''])
            base['State'] = random.choice(['XX', 'ZZ', ''])
        elif dirty_type == 'total_row':
            base = {k: '' for k in base}
            base['InsuredName'] = 'TOTAL'
            base['WrittenPremiumAmount'] = str(random.randint(1000000, 9000000))
        elif dirty_type == 'future_date':
            base['EffectiveDate'] = '01/15/2024'
            base['ExpirationDate'] = '01/10/2024'  # Expiração antes de efetivação

        return base

    def _create_dirty_billing(self, dirty_type: str, idx: int) -> Dict:
        """Cria registro de billing corrompido."""
        base = {
            'BillingId': f"BILL-BAD-{idx+1:04d}",
            'PolicyNumber': f"POL-{self.start_year}-000001",
            'InstallmentNumber': 1, 'TotalInstallments': 4,
            'DueDate': '2024-03-15', 'Amount': 3000.00,
            'Status': 'Paid', 'PaymentMethod': 'CreditCard',
        }

        if dirty_type == 'invalid_date':
            base['DueDate'] = '0000-00-00'
        elif dirty_type == 'negative_value':
            base['Amount'] = -3000.00
        elif dirty_type == 'impossible_value':
            base['InstallmentNumber'] = 5  # Parcela 5 de 4
        elif dirty_type == 'null_required':
            base['PolicyNumber'] = ''
        elif dirty_type == 'total_row':
            base = {k: '' for k in base}
            base['Amount'] = 'TOTAL'

        return base

    def _print_summary(self):
        """Imprime resumo da geração."""
        print(f"\n  {'─' * 50}")
        print(f"  {'Tabela':<20} {'Registros':>10} {'Dirty':>8}")
        print(f"  {'─' * 50}")
        print(f"  {'Proposals':<20} {len(self.proposals):>10,}")
        print(f"  {'Policies':<20} {len(self.policies):>10,}")
        print(f"  {'Billing':<20} {len(self.billing):>10,}")
        print(f"  {'Claims':<20} {len(self.claims):>10,}")
        print(f"  {'Fraud Assessments':<20} {len(self.fraud_assessments):>10,}")
        print(f"  {'─' * 50}")
        total = (len(self.proposals) + len(self.policies) + len(self.billing)
                 + len(self.claims) + len(self.fraud_assessments))
        print(f"  {'TOTAL':<20} {total:>10,}")

        # Métricas de negócio
        if self.policies and self.claims:
            total_earned = sum(p['EarnedPremium'] for p in self.policies
                               if isinstance(p.get('EarnedPremium'), (int, float)))
            total_incurred = sum(c['AccidentYearTotalIncurredAmount'] for c in self.claims
                                 if isinstance(c.get('AccidentYearTotalIncurredAmount'), (int, float)))
            if total_earned > 0:
                loss_ratio = total_incurred / total_earned * 100
                print(f"\n  KPIs:")
                print(f"    Loss Ratio Global: {loss_ratio:.1f}%")
                print(f"    Prêmio Total:      R$ {total_earned:,.2f}")
                print(f"    Sinistros Total:   R$ {total_incurred:,.2f}")

            if self.billing:
                overdue = sum(1 for b in self.billing if b.get('Status') == 'Overdue')
                total_bills = len([b for b in self.billing if b.get('Status') in
                                   ['Paid', 'Overdue', 'Pending', 'Cancelled']])
                if total_bills > 0:
                    print(f"    Inadimplência:     {overdue/total_bills*100:.1f}%")

            if self.proposals:
                accepted = sum(1 for p in self.proposals if p.get('Status') == 'Accepted')
                print(f"    Conversão Prop.:   {accepted/len(self.proposals)*100:.1f}%")

            if self.fraud_assessments:
                high_risk = sum(1 for f in self.fraud_assessments
                                if isinstance(f.get('FraudScore'), (int, float))
                                and f['FraudScore'] >= 0.6)
                print(f"    Fraudes Alto Risco: {high_risk} ({high_risk/len(self.fraud_assessments)*100:.1f}%)")


# ═══════════════════════════════════════════════════════════════════════════════
# I/O — ESCRITORES DE ARQUIVO
# ═══════════════════════════════════════════════════════════════════════════════

def write_csv(data: List[Dict], filepath: str):
    """Escreve lista de dicts como CSV."""
    if not data:
        print(f"  ⚠ {filepath} — sem dados")
        return
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    size_mb = os.path.getsize(filepath) / (1024 * 1024)
    print(f"  ✓ {filepath} ({len(data):,} registros, {size_mb:.2f} MB)")


def write_json(data, filepath: str):
    """Escreve dados como JSON."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  ✓ {filepath}")

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Gera dados sintéticos de seguros (v2) — todas as 5 bases integradas',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  # Dados pequenos para desenvolvimento (padrão)
  python generate-sample-data-v2.py

  # Massa grande para testes de performance
  python generate-sample-data-v2.py --policies 50000 --years 3

  # Com dados sujos para exercícios de Data Quality
  python generate-sample-data-v2.py --policies 1000 --dirty --dirty-rate 0.05

  # Produção (volume real)
  python generate-sample-data-v2.py --policies 100000 --years 5

  # Dados mínimos para sample-data/ do projeto
  python generate-sample-data-v2.py --policies 10 --output-dir ./sample-data --flat
        """
    )

    parser.add_argument('--policies', type=int, default=1000,
                        help='Número de apólices a gerar (default: 1000)')
    parser.add_argument('--years', type=int, default=3,
                        help='Anos de histórico (default: 3)')
    parser.add_argument('--extra-proposals', type=int, default=0,
                        help='Propostas extras além do funil natural')
    parser.add_argument('--dirty', action='store_true',
                        help='Injetar dados sujos para exercícios de DQ')
    parser.add_argument('--dirty-rate', type=float, default=0.03,
                        help='Taxa de registros sujos (default: 0.03 = 3%%)')
    parser.add_argument('--output-dir', type=str, default='./generated-data',
                        help='Diretório de saída (default: ./generated-data)')
    parser.add_argument('--seed', type=int, default=42,
                        help='Seed para reprodutibilidade (default: 42)')
    parser.add_argument('--flat', action='store_true',
                        help='Salvar arquivos flat (sem subdiretórios por tabela)')
    parser.add_argument('--partitioned', action='store_true',
                        help='Gerar também versões particionadas por ano')

    args = parser.parse_args()

    end_year = datetime.now().year
    start_year = end_year - args.years + 1

    # Gerar dados
    gen = InsuranceDataGenerator(
        seed=args.seed,
        start_year=start_year,
        end_year=end_year,
        dirty=args.dirty,
        dirty_rate=args.dirty_rate,
    )
    gen.generate_all(
        num_policies=args.policies,
        num_extra_proposals=args.extra_proposals,
    )

    # Salvar
    print(f"\nEscrevendo arquivos em: {args.output_dir}/")
    print("-" * 50)

    if args.flat:
        # Formato flat (para sample-data/ do projeto)
        write_csv(gen.policies, f"{args.output_dir}/policy-data.csv")
        write_csv(gen.claims, f"{args.output_dir}/claim-data.csv")
        write_csv(gen.billing, f"{args.output_dir}/billing-data.csv")
        write_csv(gen.proposals, f"{args.output_dir}/proposal-data.csv")
        write_csv(gen.fraud_assessments, f"{args.output_dir}/fraud-data.csv")
    else:
        # Formato organizado por tabela (para S3)
        write_csv(gen.policies, f"{args.output_dir}/PolicyData/policy-data.csv")
        write_csv(gen.claims, f"{args.output_dir}/ClaimData/claim-data.csv")
        write_csv(gen.billing, f"{args.output_dir}/BillingData/billing-data.csv")
        write_csv(gen.proposals, f"{args.output_dir}/ProposalData/proposal-data.csv")
        write_csv(gen.fraud_assessments, f"{args.output_dir}/FraudData/fraud-data.csv")

    # Particionado (opcional)
    if args.partitioned:
        print(f"\nGerando versões particionadas por ano...")
        for year in range(start_year, end_year + 1):
            # Policies por ano
            year_policies = [p for p in gen.policies
                             if p.get('EffectiveDate', '').endswith(f"/{year}")]
            if year_policies:
                write_csv(year_policies,
                          f"{args.output_dir}/PolicyData/{year}/01/01/policy-data.csv")

            # Claims por ano
            year_claims = [c for c in gen.claims
                           if isinstance(c.get('AccidentDate'), str) and
                           c['AccidentDate'].startswith(str(year))]
            if year_claims:
                write_csv(year_claims,
                          f"{args.output_dir}/ClaimData/{year}/01/01/claim-data.csv")

    # Lookup data (sempre)
    lookup = {
        "StateCd": {k: v for k, v in [
            ('SP', 'São Paulo'), ('RJ', 'Rio de Janeiro'), ('MG', 'Minas Gerais'),
            ('RS', 'Rio Grande do Sul'), ('PR', 'Paraná'), ('BA', 'Bahia'),
            ('SC', 'Santa Catarina'), ('PE', 'Pernambuco'), ('CE', 'Ceará'),
            ('DF', 'Distrito Federal'), ('GO', 'Goiás'), ('PA', 'Pará'),
            ('ES', 'Espírito Santo'), ('MA', 'Maranhão'), ('AM', 'Amazonas'),
        ]},
        "LineOfBusiness": {"Auto": "Automóvel", "Home": "Residencial",
                           "Business": "Empresarial", "Life": "Vida", "Health": "Saúde"},
        "ClaimStatus": {"Open": "Em Análise", "Paid": "Pago",
                        "Denied": "Negado", "Closed": "Encerrado"},
        "BillingStatus": {"Paid": "Pago", "Pending": "Pendente",
                          "Overdue": "Atrasado", "Cancelled": "Cancelado"},
        "PaymentMethod": {"CreditCard": "Cartão de Crédito", "BankSlip": "Boleto Bancário",
                          "DirectDebit": "Débito Automático", "PIX": "PIX"},
        "ProposalStatus": {"Accepted": "Aceita", "Rejected": "Recusada",
                           "Expired": "Expirada", "Pending": "Em Negociação",
                           "Cancelled": "Cancelada"},
        "Channel": {"Direct": "Venda Direta", "Broker": "Corretor",
                    "Digital": "Plataforma Digital", "Partnership": "Parceria"},
        "InvestigationStatus": {"Cleared": "Liberado",
                                "Under Investigation": "Em Investigação",
                                "Pending Review": "Aguardando Revisão",
                                "Confirmed Fraud": "Fraude Confirmada"},
    }
    write_json(lookup, f"{args.output_dir}/lookup-data.json")

    # Instruções finais
    print(f"\n{'=' * 60}")
    print(" PRONTO! Upload para S3:")
    print(f"{'=' * 60}")
    if args.flat:
        print(f"  aws s3 sync {args.output_dir}/ s3://COLLECT_BUCKET/SyntheticGeneralData/ \\")
        print(f"    --exclude 'lookup-data.json'")
    else:
        print(f"  aws s3 sync {args.output_dir}/ s3://COLLECT_BUCKET/SyntheticGeneralData/")
    print()
    print("  Ou tabela por tabela (dispara pipelines individuais):")
    print(f"  aws s3 cp {args.output_dir}/PolicyData/ s3://BUCKET/SyntheticGeneralData/PolicyData/ --recursive")
    print(f"  aws s3 cp {args.output_dir}/ClaimData/ s3://BUCKET/SyntheticGeneralData/ClaimData/ --recursive")
    print(f"  aws s3 cp {args.output_dir}/BillingData/ s3://BUCKET/SyntheticGeneralData/BillingData/ --recursive")
    print(f"  aws s3 cp {args.output_dir}/ProposalData/ s3://BUCKET/SyntheticGeneralData/ProposalData/ --recursive")
    print(f"  aws s3 cp {args.output_dir}/FraudData/ s3://BUCKET/SyntheticGeneralData/FraudData/ --recursive")
    print()


if __name__ == '__main__':
    main()
