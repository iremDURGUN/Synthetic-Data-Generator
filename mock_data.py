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
database = 'database_name'
connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    # [EN] Establish database connection
    # [TR] Veri tabanı bağlantısını kur
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    print("Veri tabanına bağlanıldı. Tüm tablolar için veriler üretiliyor... / Connected to the database. Generating data for all tables...")

    # ==========================================
    # 1. LOOKUP TABLES / SABİT TANIM TABLOLARI
    # ==========================================
    
    # [EN] Process Type Definitions
    # [TR] İşlem Tipi Tanımları
    process_codes = [('INV', 'Fatura Kesimi'), ('PAY', 'Tahsilat/Ödeme'), ('RET', 'İade İşlemi')]
    for code, desc in process_codes:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM ProcessDefinitions WHERE ProcessCode = ?) INSERT INTO ProcessDefinitions (ProcessCode, LangCode, ProcessDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Debit Reason Definitions
    # [TR] Borç Nedeni Tanımları
    debit_reasons = [('SALE', 'Mal Satışı'), ('SRV', 'Hizmet Bedeli'), ('LATE', 'Gecikme Faizi')]
    for code, desc in debit_reasons:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM DebitReasonDefinitions WHERE DebitReasonCode = ?) INSERT INTO DebitReasonDefinitions (DebitReasonCode, LangCode, DebitReasonDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Customer Type Definitions
    # [TR] Müşteri Tip Tanımları
    customer_types = [(1, 'Perakende Müşteri'), (2, 'Toptan / Bayi'), (3, 'Kurumsal Müşteri')]
    for c_type, desc in customer_types:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM CustomerTypeDefinitions WHERE CustomerTypeCode = ?) INSERT INTO CustomerTypeDefinitions (CustomerTypeCode, LangCode, CustomerTypeDescription) VALUES (?, 'TR', ?)", (c_type, c_type, desc))

    # [EN] Source Application Definitions
    # [TR] Kaynak Uygulama Tanımları
    source_apps = [('Invoi', 'Fatura Modülü'), ('Cash', 'Kasa/Banka Modülü')]
    for code, desc in source_apps:
        cursor.execute("IF NOT EXISTS (SELECT 1 FROM SourceDefinitions WHERE ApplicationCode = ?) INSERT INTO SourceDefinitions (ApplicationCode, LangCode, ApplicationDescription) VALUES (?, 'TR', ?)", (code, code, desc))

    # [EN] Sales Personnel
    # [TR] Satış Personeli
    sales_reps = []
    for _ in range(3):
        rep_id = fake.unique.bothify(text='REP-####')
        sales_reps.append(rep_id)
        cursor.execute("INSERT INTO SalesPersonnel (RepresentativeID, FullName) VALUES (?, ?)", (rep_id, fake.name()))


    # ==========================================
    # 2. CURRENT ACCOUNTS / CARİ HESAPLAR (Customers & Vendors / Müşteri ve Tedarikçiler)
    # ==========================================
    account_ids = []       # [EN] Customers (Type 3) / [TR] Müşteriler (Tip 3)
    vendor_ids = []        # [EN] Vendors (Type 1) / [TR] Tedarikçiler (Tip 1)
    ledger_totals = {}     # [EN] Dictionary for General Ledger totals / [TR] Genel Defter toplamları için sözlük

    # [EN] Vendor Generation (Type = 1)
    # [TR] Tedarikçi Üretimi (Type = 1)
    for _ in range(5):
        v_id = fake.unique.bothify(text='VEN-#####')
        vendor_ids.append(v_id)
        ledger_totals[(1, v_id)] = {'debit': 0, 'credit': 0}
        cursor.execute("INSERT INTO AccountMaster (AccountTypeCode, AccountID, PaymentTerm, CustomerTypeCode) VALUES (?, ?, ?, ?)", (1, v_id, 30, 2))
        cursor.execute("INSERT INTO AccountDescriptions (AccountTypeCode, AccountID, LangCode, AccountName) VALUES (?, ?, ?, ?)", (1, v_id, 'TR', fake.company() + " (Tedarikçi)"))

    # [EN] Customer Generation (Type = 3) and Details
    # [TR] Müşteri Üretimi (Type = 3) ve Detayları
    for _ in range(20): 
        acc_id = fake.unique.bothify(text='CUS-#####')
        account_ids.append(acc_id)
        ledger_totals[(3, acc_id)] = {'debit': 0, 'credit': 0}
        
        # [EN] Master Record & Description
        # [TR] Master Kayıt & Açıklama
        c_type = random.choice([1, 2, 3])
        cursor.execute("INSERT INTO AccountMaster (AccountTypeCode, AccountID, PaymentTerm, SalesChannelCode, CustomerTypeCode) VALUES (?, ?, ?, ?, ?)", (3, acc_id, random.choice([0, 15, 30, 45]), 'RETAIL', c_type))
        cursor.execute("INSERT INTO AccountDescriptions (AccountTypeCode, AccountID, LangCode, AccountName) VALUES (?, ?, ?, ?)", (3, acc_id, 'TR', fake.company()))
        
        # [EN] AccountDefaults (Linking Address ID)
        # [TR] AccountDefaults (Adres ID bağlama)
        cursor.execute("INSERT INTO AccountDefaults (AccountTypeCode, AccountID, AddressLinkID) VALUES (?, ?, ?)", (3, acc_id, random.randint(1, 100)))
        
        # [EN] AccountAttributes (Custom Attributes)
        # [TR] AccountAttributes (Özel Nitelikler)
        cursor.execute("INSERT INTO AccountAttributes (AccountTypeCode, AccountID, Attribute01, Attribute02) VALUES (?, ?, ?, ?)", (3, acc_id, random.choice(['A-Segment', 'B-Segment']), random.choice(['Marmara', 'Ege', 'İç Anadolu'])))
        
        # [EN] Sales Representative Assignment
        # [TR] Satış Temsilcisi Ataması
        cursor.execute("INSERT INTO SalespersonAssignments (AccountTypeCode, AccountID, RepresentativeID, StartDate) VALUES (?, ?, ?, ?)", (3, acc_id, random.choice(sales_reps), fake.date_between(start_date='-2y', end_date='today')))

    # [EN] AccountRelations (Link some customers with vendors)
    # [TR] AccountRelations (Bazı müşterileri tedarikçilerle ilişkilendir)
    for acc_id in random.sample(account_ids, 5):
        linked_vendor = random.choice(vendor_ids)
        cursor.execute("INSERT INTO AccountRelations (VendorTypeCode, VendorCode, AccountID) VALUES (?, ?, ?)", (1, linked_vendor, acc_id))


    # ==========================================
    # 3. TRANSACTIONS / HAREKETLER (Transactions & Invoices)
    # ==========================================
    invoice_counter = 1000

    for _ in range(150): # [EN] 150 transactions / [TR] 150 adet hareket
        acc_id = random.choice(account_ids)
        trans_date = fake.date_between(start_date='-1y', end_date='today')
        
        # [EN] Determine if Invoice (Debit) or Payment (Credit)
        # [TR] Fatura mı (Borç), Tahsilat mı (Alacak) ayrımı
        is_invoice = random.choice([True, True, False]) # [EN] Higher probability of being an invoice / [TR] Fatura olma ihtimali daha yüksek
        amount = round(random.uniform(500.0, 25000.0), 2)
        
        amt_debit = amount if is_invoice else 0
        amt_credit = 0 if is_invoice else amount
        
        # [EN] Store cumulative totals for General Ledger
        # [TR] Kümülatif toplamları Genel Defter için sakla
        ledger_totals[(3, acc_id)]['debit'] += amt_debit
        ledger_totals[(3, acc_id)]['credit'] += amt_credit

        app_id = None
        app_code = 'Cash'
        debit_reason = ''
        process_code = 'PAY'

        # [EN] If it's an invoice, create an InvoiceHeader
        # [TR] Eğer faturaysa InvoiceHeader oluştur
        if is_invoice:
            app_id = invoice_counter
            app_code = 'Invoi'
            debit_reason = random.choice(['SALE', 'SRV'])
            process_code = 'INV'
            
            cursor.execute("INSERT INTO InvoiceHeaders (InvoiceHeaderID, ProcessCode, ProcessDescription) VALUES (?, ?, ?)", 
                           (app_id, process_code, "Otomatik Fatura Kaydı / Auto Invoice Record"))
            invoice_counter += 1

        cursor.execute("""
            INSERT INTO AccountTransactions 
            (AccountTypeCode, AccountID, CompanyCode, OfficeCode, TransactionDate, ReferenceNumber, 
             PaymentDueDate, ApplicationID, ApplicationCode, DebitReasonCode, LineDescription, AmountDebit, AmountCredit, CurrentBalance) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            3, acc_id, '01', '001', trans_date, fake.unique.bothify(text='DOC-######'),
            trans_date + timedelta(days=30), app_id, app_code, debit_reason, fake.catch_phrase(), amt_debit, amt_credit, (amt_debit - amt_credit)
        ))

    # ==========================================
    # 4. GENERAL LEDGER / GENEL DEFTER
    # ==========================================
    # [EN] Write the stored cumulative totals to the Ledger table as a single row
    # [TR] Sakladığımız toplam tutarları Ledger tablosuna tek satır olarak yazıyoruz
    for (acc_type, acc_id), totals in ledger_totals.items():
        if totals['debit'] > 0 or totals['credit'] > 0:
            cursor.execute("INSERT INTO GeneralLedger (AccountTypeCode, AccountID, AmountDebit, AmountCredit) VALUES (?, ?, ?, ?)", 
                           (acc_type, acc_id, totals['debit'], totals['credit']))

    # [EN] Commit all transactions
    # [TR] Tüm işlemleri onayla
    conn.commit()
    print("Mükemmel! Tüm tablolar (İlişkiler, Fatura Üst Bilgileri, Genel Defter vb.) verilerle dolduruldu.")
    print("Excellent! All tables (Relations, Invoice Headers, General Ledger etc.) have been populated.")

except Exception as e:
    # [EN] Error Handling
    # [TR] Hata Yakalama
    print(f"Bir hata oluştu / An error occurred: {e}")
finally:
    # [EN] Safely close the connection
    # [TR] Bağlantıyı güvenli bir şekilde kapat
    if 'conn' in locals():
        conn.close()