# Synthetic Data Generator

# Overview / Genel Bakış
[EN] 

This project generates synthetic financial and transactional datasets directly into an Enterprise Analytics SQL Server database for analytics and testing purposes.

[TR] 

Bu proje, analitik ve test süreçleri için doğrudan bir Kurumsal Analitik SQL Server veri tabanına sentetik finansal ve işlemsel veri setleri üretir.

# Purpose / Amaç
[EN] 

Real-world business data cannot be shared due to privacy constraints. This tool creates realistic mock data that mimics:

* Lookup Tables (Process codes, Debit reasons)

* Vendors and Customers (with segmentation)

* Invoices and Payments

* General Ledger aggregates

[TR] 

Gerçek dünya iş verileri gizlilik kısıtlamaları nedeniyle paylaşılamamaktadır. Bu araç, aşağıdakileri taklit eden gerçekçi sahte veriler oluşturur:

* Sabit Tanım Tabloları (İşlem tipleri, Borç nedenleri)

* Tedarikçiler ve Müşteriler (segmentasyon özellikleri ile)

* Faturalar ve Tahsilatlar/Ödemeler

* Genel Defter (Mizan) toplamları

# Features / Özellikler
[EN]

* Generates realistic Turkish demographic and corporate data.

* Builds logical master-detail relationships between entities.

* Simulates time-based financial transactions with automatic balance calculations.

[TR]

* Gerçekçi Türkçe demografik ve kurumsal veriler üretir.

* Varlıklar arasında mantıksal ana-detay ilişkileri kurar.

* Otomatik bakiye hesaplamalarıyla zamana bağlı finansal hareketleri simüle eder.

# Tech Stack / Kullanılan Teknolojiler
* Python

* Faker

* pyodbc

* SQL Server

# Data Model / Veri Modeli
[EN] 

Lookup Definitions → Accounts (Vendors/Customers) → Account Transactions (Invoices/Payments) → General Ledger 

[TR] 

Sabit Tanımlar → Cari Hesaplar (Tedarikçi/Müşteri) → Hesap Hareketleri (Fatura/Ödeme) → Genel Defter

# How to Run / Nasıl Çalıştırılır

[EN]

## Create the Database:
First, execute the `create_enterprise-analytics_database.sql` script in your SQL Server environment to build the database, tables, and functions.

## Install requirements:
pip install -r requirements.txt

Update the server and database variables inside the script to match your SQL Server environment.

## Run the script:
python mock_data.py

[TR]

## Veri Tabanını Oluşturun:
Öncelikle, veri tabanını, tabloları ve fonksiyonları inşa etmek için SQL Server ortamınızda `create_enterprise-analytics_database.sql` betiğini çalıştırın.

## Gerekli kütüphaneleri yükleyin:
pip install -r requirements.txt

Kodun içindeki server ve database değişkenlerini kendi SQL Server ortamınıza göre güncelleyin.

## Kodu çalıştırın:
python mock_data.py

# Output / Çıktı
[EN] 

Directly populates the connected SQL Server tables with synthetic records. No CSV files are generated; everything is written instantly to the database.
[TR] 

Bağlanılan SQL Server tablolarını doğrudan sentetik kayıtlarla doldurur. CSV dosyası üretilmez; her şey anında veri tabanına yazılır.

# Usage / Kullanım Alanları
[EN] 

This dataset is used across multiple analytics projects including:

* ERP system simulations

* Sales and financial reporting dashboards

* Database performance and index testing

[TR]

Bu veri seti, aşağıdakiler de dahil olmak üzere çeşitli analitik projelerinde kullanılır:

* ERP sistem simülasyonları

* Satış ve finansal raporlama panoları (dashboard)

* Veri tabanı performans ve indeks testleri

# Notes / Notlar
[EN] 

All data is completely synthetic and generated for demonstration and testing purposes only. Any resemblance to real persons or companies is purely coincidental.
[TR]

Tüm veriler tamamen sentetiktir ve yalnızca gösterim/test amacıyla üretilmiştir. Gerçek kişi veya kurumlarla olan herhangi bir benzerlik tamamen tesadüftür.

# Customization / Özelleştirme
[EN] 

Customization Note:** The database table structure provided in this project can be fully customized according to your needs. You are free to change table names, column data types, and the overall schema to match your own database architecture. If you want to create the database from scratch, you can use the `create_database.sql` file provided in the repository.

[TR] 

Özelleştirme Notu:** Bu projede bulunan veri tabanı tablo yapısı kendi ihtiyaçlarınıza göre tamamen şekillendirilebilir. Tablo isimlerini, veri tiplerini ve genel yapıyı kendi veri tabanı mimarinize uyacak şekilde değiştirmekte özgürsünüz. Veri tabanını sıfırdan kurmak isterseniz, repoda bulunan `create_database.sql` dosyasındaki kodları kullanabilirsiniz.
