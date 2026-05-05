import pyodbc
from faker import Faker
import random
from datetime import datetime, timedelta

# [EN] Initialize Faker with Turkish locale
# [TR] Faker kütüphanesini Türkçe yerel ayarlarıyla başlat
# [EN] Alternative locales / [TR] Alternatif diller için örnekler:
# fake = Faker('en_US') # English (United States) / İngilizce (ABD)
# fake = Faker('en_GB') # English (Great Britain) / İngilizce (İngiltere)
# fake = Faker('de_DE') # German (Germany) / Almanca (Almanya)
# fake = Faker('fr_FR') # French (France) / Fransızca (Fransa)
#
# [EN] You can also use multiple locales / [TR] Çoklu dil de kullanabilirsiniz:
# fake = Faker(['tr_TR', 'en_US'])
fake = Faker('tr_TR')

# [EN] Configure server details according to your environment
# [TR] Sunucu bilgilerini kendine göre ayarla
server = 'server_name' # e.g. / veya '.\SQLEXPRESS'
database = 'enterprise_analytics'
connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    # [EN] Establish database connection
    # [TR] Veri tabanı bağlantısını kur
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    print("Veri tabanina bağlanildi. Tüm tablolar için veriler üretiliyor... / Connected to the database. Generating data for all tables...")

    # ==========================================
    # 1. LOOKUP TABLES & ADDRESSES / SABİT TANIM VE ADRES TABLOLARI
    # ==========================================
    
    # [EN] Process Type Definitions
    process_codes = [('INV', 'Fatura Kesimi'), ('PAY', 'Tahsilat/Ödeme'), ('RET', 'İade İşlemi')]
    for code, desc in process_codes:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM ProcessDefinitions WHERE ProcessCode = ?) INSERT INTO ProcessDefinitions (ProcessCode, LangCode, ProcessDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Debit Reason Definitions
    debit_reasons = [('SALE', 'Mal Satışı'), ('SRV', 'Hizmet Bedeli'), ('LATE', 'Gecikme Faizi')]
    for code, desc in debit_reasons:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM DebitReasonDefinitions WHERE DebitReasonCode = ?) INSERT INTO DebitReasonDefinitions (DebitReasonCode, LangCode, DebitReasonDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Customer Type Definitions
    customer_types = [(1, 'Perakende Müşteri'), (2, 'Toptan / Bayi'), (3, 'Kurumsal Müşteri')]
    for c_type, desc in customer_types:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM CustomerTypeDefinitions WHERE CustomerTypeCode = ?) INSERT INTO CustomerTypeDefinitions (CustomerTypeCode, LangCode, CustomerTypeDescription) VALUES (?, 'TR', ?)", (c_type, c_type, desc))

    # [EN] Source Application Definitions
    source_apps = [('Invoi', 'Fatura Modülü'), ('Cash', 'Kasa/Banka Modülü')]
    for code, desc in source_apps:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM SourceDefinitions WHERE ApplicationCode = ?) INSERT INTO SourceDefinitions (ApplicationCode, LangCode, ApplicationDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Sales Personnel
    sales_reps = []
    for _ in range(3):
        rep_id = fake.unique.bothify(text='REP-####')
        sales_reps.append(rep_id)
        cursor.execute("INSERT INTO SalesPersonnel (RepresentativeID, FullName) VALUES (?, ?)", (rep_id, fake.name()))

    # [EN] Account Addresses (Generate 100 random addresses)
    # [TR] Adres Havuzu (100 adet sahte adres üretimi)
    address_ids = list(range(1, 101))
    for addr_id in address_ids:
        cursor.execute("""
            INSERT INTO AccountAddresses 
            (AddressLinkID, AddressTypeCode, AddressTypeDescription, Address, ZipCode, DistrictCode, DistrictDescription, CityCode, CityDescription, StateCode, StateDescription, CountryCode, CountryDescription, TaxOfficeCode, TaxOfficeDescription, TaxNumber) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            addr_id, '1', 'Merkez Adres', fake.street_address(), fake.postcode(), 
            fake.bothify(text='DIST-##'), fake.city_suffix(), fake.bothify(text='CITY-##'), fake.city(),
            'TR-06', 'İç Anadolu', 'TR', 'Türkiye', fake.bothify(text='TAX-##'), fake.city() + ' VD', fake.bothify(text='##########')
        ))


    # ==========================================
    # 2. CURRENT ACCOUNTS / CARİ HESAPLAR (Customers & Vendors)
    # ==========================================
    account_ids = []       # Customers (Type 3)
    vendor_ids = []        # Vendors (Type 1)
    ledger_totals = {}     # General Ledger totals

    # [EN] Vendor Generation (Type = 1)
    for _ in range(5):
        v_id = fake.unique.bothify(text='VEN-#####')
        vendor_ids.append(v_id)
        ledger_totals[(1, v_id)] = {'debit': 0, 'credit': 0}
        cursor.execute("INSERT INTO AccountMaster (AccountTypeCode, AccountID, PaymentTerm, SalesChannelCode, CustomerTypeCode) VALUES (?, ?, ?, ?, ?)", (1, v_id, 30, 'B2B', 2))
        cursor.execute("INSERT INTO AccountDescriptions (AccountTypeCode, AccountID, LangCode, AccountName) VALUES (?, ?, ?, ?)", (1, v_id, 'TR', fake.company() + " (Tedarikçi)"))

    # [EN] Customer Generation (Type = 3) and Details
    for _ in range(20): 
        acc_id = fake.unique.bothify(text='CUS-#####')
        account_ids.append(acc_id)
        ledger_totals[(3, acc_id)] = {'debit': 0, 'credit': 0}
        
        c_type = random.choice([1, 2, 3])
        payment_term = random.choice([0, 15, 30, 45, 60])
        
        # Master & Descriptions
        cursor.execute("INSERT INTO AccountMaster (AccountTypeCode, AccountID, PaymentTerm, SalesChannelCode, CustomerTypeCode) VALUES (?, ?, ?, ?, ?)", (3, acc_id, payment_term, 'RETAIL', c_type))
        cursor.execute("INSERT INTO AccountDescriptions (AccountTypeCode, AccountID, LangCode, AccountName) VALUES (?, ?, ?, ?)", (3, acc_id, 'TR', fake.company()))
        
        # AccountDefaults (Link to the pre-generated addresses)
        cursor.execute("INSERT INTO AccountDefaults (AccountTypeCode, AccountID, AddressLinkID) VALUES (?, ?, ?)", (3, acc_id, random.choice(address_ids)))
        
        # AccountAttributes
        cursor.execute("INSERT INTO AccountAttributes (AccountTypeCode, AccountID, Attribute01, Attribute02, Attribute03, Attribute04, Attribute05) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                       (3, acc_id, random.choice(['A-Segment', 'B-Segment']), random.choice(['Marmara', 'Ege']), 'Aktif', 'Riskli Değil', 'VIP'))
        
        # Sales Representative
        cursor.execute("INSERT INTO SalespersonAssignments (AccountTypeCode, AccountID, RepresentativeID, StartDate) VALUES (?, ?, ?, ?)", (3, acc_id, random.choice(sales_reps), fake.date_between(start_date='-2y', end_date='today')))
        
        # AveragePaymentDays (NEW)
        avg_due_date = datetime.now() + timedelta(days=payment_term)
        cursor.execute("INSERT INTO AveragePaymentDays (AccountTypeCode, AccountID, AverageDay_Debit, AverageDueDate_Debit) VALUES (?, ?, ?, ?)", (3, acc_id, payment_term, avg_due_date.date()))

    # [EN] AccountRelations
    for acc_id in random.sample(account_ids, 5):
        linked_vendor = random.choice(vendor_ids)
        cursor.execute("INSERT INTO AccountRelations (VendorTypeCode, VendorCode, AccountID) VALUES (?, ?, ?)", (1, linked_vendor, acc_id))


    # ==========================================
    # 3. TRANSACTIONS / HAREKETLER (Transactions, Invoices & Payments)
    # ==========================================
    invoice_counter = 1000

    for _ in range(150):
        acc_id = random.choice(account_ids)
        trans_date = fake.date_between(start_date='-1y', end_date='today')
        
        # Invoice (Debit) or Payment (Credit)
        is_invoice = random.choice([True, True, False])
        amount = round(random.uniform(500.0, 25000.0), 2)
        
        amt_debit = amount if is_invoice else 0
        amt_credit = 0 if is_invoice else amount
        
        ledger_totals[(3, acc_id)]['debit'] += amt_debit
        ledger_totals[(3, acc_id)]['credit'] += amt_credit

        app_id = None
        app_code = 'Cash'
        debit_reason = None
        process_code = 'PAY'

        if is_invoice:
            app_id = invoice_counter
            app_code = 'Invoi'
            debit_reason = random.choice(['SALE', 'SRV'])
            process_code = 'INV'
            
            # [EN] Create InvoiceHeader (Now includes InvoiceDate)
            cursor.execute("INSERT INTO InvoiceHeaders (InvoiceHeaderID, ProcessCode, InvoiceDate, ProcessDescription) VALUES (?, ?, ?, ?)", 
                           (app_id, process_code, trans_date, "Otomatik Fatura Kaydı / Auto Invoice Record"))
            invoice_counter += 1
        else:
            # [EN] Create Explicit Payment Record (NEW)
            cursor.execute("INSERT INTO Payments (AccountTypeCode, AccountID, PaymentDate, Amount) VALUES (?, ?, ?, ?)", 
                           (3, acc_id, trans_date, amount))

        cursor.execute("""
            INSERT INTO AccountTransactions 
            (AccountTypeCode, AccountID, CompanyCode, OfficeCode, TransactionDate, ReferenceNumber, RefNumber,
             PaymentDueDate, ApplicationID, ApplicationCode, DebitReasonCode, LineDescription, AmountDebit, AmountCredit, CurrentBalance) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            3, acc_id, '01', '001', trans_date, fake.unique.bothify(text='DOC-######'), fake.bothify(text='REF-####'),
            trans_date + timedelta(days=30), app_id, app_code, debit_reason, fake.catch_phrase(), amt_debit, amt_credit, (amt_debit - amt_credit)
        ))

    # ==========================================
    # 4. GENERAL LEDGER / GENEL DEFTER
    # ==========================================
    for (acc_type, acc_id), totals in ledger_totals.items():
        if totals['debit'] > 0 or totals['credit'] > 0:
            cursor.execute("INSERT INTO GeneralLedger (AccountTypeCode, AccountID, AmountDebit, AmountCredit) VALUES (?, ?, ?, ?)", 
                           (acc_type, acc_id, totals['debit'], totals['credit']))

    conn.commit()
    print("Mükemmel! Tüm tablolar (İlişkiler, Fatura Üst Bilgileri, Adresler, Ödemeler, Genel Defter vb.) verilerle dolduruldu.")
    print("Excellent! All tables (Relations, Invoice Headers, Addresses, Payments, General Ledger etc.) have been populated.")

except Exception as e:
    print(f"Bir hata oluştu / An error occurred: {e}")
finally:
    if 'conn' in locals():
        conn.close()
