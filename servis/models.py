"""Vize şemasındaki 5 tablonun karşılıkları.

managed = False: tabloların sahibi veritabani/01_schema.sql dosyasıdır,
Django bu tabloları oluşturmaz veya değiştirmez.
"""
from django.db import models


class Kullanici(models.Model):
    MUSTERI = "CUSTOMER"
    KOORDINATOR = "SERVICE_COORDINATOR"
    TEKNISYEN = "TECHNICIAN"
    ROLLER = [(MUSTERI, "Müşteri"), (KOORDINATOR, "Servis Koordinatörü"), (TEKNISYEN, "Teknisyen")]

    user_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=100)
    email = models.CharField(max_length=150, unique=True)
    phone = models.CharField(max_length=20)
    role = models.CharField(max_length=25, choices=ROLLER)
    specialization = models.CharField(max_length=100, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "users"

    @property
    def bas_harfler(self):
        parcalar = self.full_name.split()
        return "".join(p[0] for p in (parcalar[:1] + parcalar[1:][-1:])).upper()

    def __str__(self):
        return self.full_name


class Cihaz(models.Model):
    device_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Kullanici, models.DO_NOTHING, related_name="cihazlar")
    device_type = models.CharField(max_length=50)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=80)
    serial_number = models.CharField(max_length=80, unique=True)

    class Meta:
        managed = False
        db_table = "devices"

    def __str__(self):
        return f"{self.brand} {self.model}"


class ServisTalebi(models.Model):
    DURUMLAR = [
        ("OPEN", "Açık"),
        ("ASSIGNED", "Teknisyene atandı"),
        ("QUOTE_PENDING", "Teklif aşamasında"),
        ("IN_REPAIR", "Onarımda"),
        ("REPAIR_COMPLETED", "Onarım tamamlandı"),
        ("DELIVERED", "Teslim edildi"),
        ("REJECTED_CLOSED", "Reddedildi, kapandı"),
    ]
    KAPALI_DURUMLAR = ("DELIVERED", "REJECTED_CLOSED")

    request_id = models.AutoField(primary_key=True)
    request_code = models.CharField(max_length=20, unique=True)
    customer = models.ForeignKey(Kullanici, models.DO_NOTHING, related_name="talepler")
    device = models.ForeignKey(Cihaz, models.DO_NOTHING, related_name="talepler")
    assigned_by = models.ForeignKey(Kullanici, models.DO_NOTHING, null=True, related_name="+")
    assigned_technician = models.ForeignKey(
        Kullanici, models.DO_NOTHING, null=True, related_name="atanan_talepler"
    )
    issue_description = models.TextField()
    status = models.CharField(max_length=25, choices=DURUMLAR, default="OPEN")
    opened_at = models.DateTimeField()
    assigned_at = models.DateTimeField(null=True)
    delivered_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "service_requests"

    def __str__(self):
        return self.request_code


class Teklif(models.Model):
    DURUMLAR = [("PENDING", "Karar bekliyor"), ("ACCEPTED", "Kabul edildi"), ("REJECTED", "Reddedildi")]

    quote_id = models.AutoField(primary_key=True)
    request = models.ForeignKey(ServisTalebi, models.DO_NOTHING, related_name="teklifler")
    prepared_by_technician = models.ForeignKey(Kullanici, models.DO_NOTHING, related_name="+")
    inspection_notes = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="TRY")
    estimated_days = models.IntegerField()
    status = models.CharField(max_length=20, choices=DURUMLAR, default="PENDING")
    created_at = models.DateTimeField()
    decided_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "quotes"


class Onarim(models.Model):
    repair_id = models.AutoField(primary_key=True)
    request = models.OneToOneField(ServisTalebi, models.DO_NOTHING, related_name="onarim")
    quote = models.OneToOneField(Teklif, models.DO_NOTHING, related_name="onarim")
    technician = models.ForeignKey(Kullanici, models.DO_NOTHING, related_name="+")
    accepted_quote_status = models.CharField(max_length=20, default="ACCEPTED")
    work_notes = models.TextField(null=True)
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "repairs"
