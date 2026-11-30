from faker import Faker
import pandas as pd
import random
from sqlalchemy import create_engine

fake = Faker("id_ID")
random.seed(42)

print(
    "On progress..."
)

# 1. TABLE AGENT
agency_branches = [
    "Agency Sudirman Central Jakarta",
    "Agency Kuningan Tower Jakarta",
    "Agency HR Muhammad Surabaya",
    "Agency Pemuda Surabaya",
    "Agency Diponegoro Bandung",
]

disciplinary_options = [
    "Clean",
    "Clean",
    "Clean",
    "Clean",
    "SP1",
    "SP2",
    "Suspended",
]

agents = []
for i in range(1, 51):
    disc_status = random.choice(disciplinary_options)
    # If agent has a sanction, assign count > 0; otherwise 0
    disc_count = (
        0
        if disc_status == "Clean"
        else random.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
    )

    agents.append(
        {
            "agent_id": f"AG{i:03d}",
            "agent_name": fake.name(),
            "agent_phone": fake.phone_number(),
            "agent_email": fake.company_email(),
            "agency_branch": random.choice(agency_branches),
            "disciplinary_record": disc_status,
            "disciplinary_count": disc_count,
        }
    )
df_agent = pd.DataFrame(agents)

# 2. TABLE CUSTOMER
customers = []
for i in range(1, 501):
    is_suspicious = (
        random.random() < 0.08
    )  # return 8% anomaly in agent-customer contact similarity

    if is_suspicious:
        agent_match = random.choice(agents)
        phone = agent_match["agent_phone"]
        email = (
            agent_match["agent_email"]
            if random.choice([True, False])
            else fake.email()
        )
    else:
        phone = fake.phone_number()
        email = fake.email()

    customers.append(
        {
            "customer_id": f"CUST{i:04d}",
            "customer_name": fake.name(),
            "customer_phone": phone,
            "customer_email": email,
            "nik": fake.ssn(),
        }
    )
df_customer = pd.DataFrame(customers)

# 3. TABLE POLICY
# Definisi Opsi Status Polis & Bobotnya (Weights)
# Total bobot harus berjumlah 1.0 (atau proporsional)
policy_statuses = [
    "Inforce",     # Aktif (60%)
    "Lapsed",      # Menunggak premi lewat grace period (15%)
    "Surrendered", # Penebusan polis sebelum jatuh tempo (10%)
    "Withdrawn",   # Pembatalan sebelum terbit / tutup dana (5%)
    "Cancelled",   # Dibatalkan masa free-look (5%)
    "Terminated"   # Ditutup karena fraud/compliance (5%)
]
status_weights = [0.60, 0.15, 0.10, 0.05, 0.05, 0.05]

payment_frequencies = ["Monthly", "Quarterly", "Half-Yearly", "Annual"]
freq_weights = [0.4, 0.2, 0.1, 0.3]

policies = []
# Pastikan df_customer dan df_agent sudah ada di environment Anda
suspicious_customers = df_customer.head(40)["customer_id"].tolist() if 'df_customer' in locals() else []

for i in range(1, 601):
    # Alokasi customer
    if i <= 30 and suspicious_customers:
        cust_id = random.choice(suspicious_customers)
    else:
        cust_id = random.choice(df_customer["customer_id"]) if 'df_customer' in locals() else f"CUST{random.randint(1, 500):04d}"

    policies.append(
        {
            "policy_no": f"POL{i:05d}",
            "customer_id": cust_id,
            "agent_id": random.choice(df_agent["agent_id"]) if 'df_agent' in locals() else f"AG{random.randint(1, 50):03d}",
            "issue_date": fake.date_between(
                start_date="-2y", end_date="-6m"
            ),
            "payment_frequency": random.choices(
                payment_frequencies, weights=freq_weights
            )[0],
            "sum_assured": random.choice(
                [100000000, 250000000, 500000000, 1000000000]
            ),
            # Perbaikan utama: Menggunakan random.choices dengan weights
            "policy_status": random.choices(
                policy_statuses, weights=status_weights
            )[0],
        }
    )

df_policy = pd.DataFrame(policies)


# 4. TABLE TRANSACTIONS
transactions = []
trx_id = 1
current_date_limit = pd.Timestamp.today()

# Generate transaction history
for index, row in df_policy.iterrows():
    p_no = row["policy_no"]
    base_date = pd.to_datetime(row["issue_date"])
    freq = row["payment_frequency"]

    # Tentukan besar cicilan reguler berdasarkan frekuensi
    if freq == "Monthly":
        reg_amount = random.choice([500000, 1000000, 2000000])
        step_months = 1
    elif freq == "Quarterly":
        reg_amount = random.choice([1500000, 3000000, 6000000])
        step_months = 3
    elif freq == "Half-Yearly":
        reg_amount = random.choice([3000000, 6000000, 12000000])
        step_months = 6
    else:  # Annual
        reg_amount = random.choice([6000000, 12000000, 24000000])
        step_months = 12

    # Generate Regular Premium Installments over time
    pay_date = base_date
    while pay_date <= current_date_limit:
        transactions.append(
            {
                "transaction_id": f"TRX{trx_id:06d}",
                "policy_no": p_no,
                "transaction_type": "REGULAR_PREMIUM",
                "transaction_date": pay_date.strftime("%Y-%m-%d"),
                "amount": reg_amount,
            }
        )
        trx_id += 1
        pay_date += pd.DateOffset(months=step_months)

    # Scenario: Some policies show normal transaction patterns, while others are suspicious (Top-Up followed by a quick Withdrawal).
    is_aml_suspicious = (random.random() < 0.05)  # 5% of policies indicate money laundering patterns.

    if is_aml_suspicious:
        # Suspicious Pattern: Large top-up, then withdrawn within a very short period (e.g., 1–7 days).
        topup_date = pd.Timestamp(
            fake.date_between(start_date=base_date, end_date=current_date_limit)
        )
        withdrawal_date = pd.Timestamp(topup_date + pd.Timedelta(
            days=random.randint(1, 10))
        )

        # Large Top-Up Transaction
        transactions.append(
            {
                "transaction_id": f"TRX{trx_id:06d}",
                "policy_no": p_no,
                "transaction_type": "TOP_UP",
                "transaction_date": topup_date,
                "amount": random.choice([150000000, 300000000, 500000000]),
            }
        )
        trx_id += 1

        # Quick Withdrawal Transaction (jika tanggal withdrawal tidak melebihi hari ini)
        if withdrawal_date <= current_date_limit:
            transactions.append(
                {
                    "transaction_id": f"TRX{trx_id:06d}",
                    "policy_no": p_no,
                    "transaction_type": "WITHDRAWAL",
                    "transaction_date": withdrawal_date.strftime("%Y-%m-%d"),
                    "amount": random.choice([140000000, 280000000, 480000000]),
                }
        )
        trx_id += 1
    else:
        # Normal occasional withdrawals / top-ups (random chance)
        if random.random() < 0.2:  # 20% chance of having extra transaction
            extra_date = fake.date_between(
                start_date=base_date, end_date=current_date_limit
            )
            transactions.append(
                {
                    "transaction_id": f"TRX{trx_id:06d}",
                    "policy_no": p_no,
                    "transaction_type": random.choice(["TOP_UP", "WITHDRAWAL"]),
                    "transaction_date": str(extra_date),
                    "amount": random.choice([10000000, 25000000, 50000000]),
                }
            )
            trx_id += 1

df_transaction = pd.DataFrame(transactions)


# 5. EXSPORT TO CSV

df_agent.to_csv("pbi_dim_agent.csv", index=False)
df_customer.to_csv("pbi_dim_customer.csv", index=False)
df_policy.to_csv("pbi_fact_policy.csv", index=False)
df_transaction.to_csv("pbi_fact_transaction.csv", index=False)

print("\n✅ File created successfully:")
print("   - dim_agent.csv")
print("   - dim_customer.csv")
print("   - fact_policy.csv")
print("   - fact_transaction.csv")