from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


# ================= PROFILE =================

class Profile(models.Model):

    CURRENCY_CHOICES = (
        ('USD', 'USD'),
        ('EGP', 'EGP'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=0.0000
    )

    preferred_currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='USD'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):

    if created:
        Profile.objects.get_or_create(user=instance)


# ================= CATEGORY =================

class Category(models.Model):

    name = models.CharField(
        max_length=100
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


# ================= SERVICE =================

class Service(models.Model):

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='services'
    )

    name = models.CharField(
        max_length=255
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    price_per_1k = models.DecimalField(
        max_digits=10,
        decimal_places=4
    )

    min_amount = models.IntegerField(
        default=100
    )

    max_amount = models.IntegerField(
        default=10000
    )

    provider_id = models.CharField(
        max_length=50,
        unique=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['category', 'name']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'

    def __str__(self):
        return self.name


# ================= ORDER =================

class Order(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Completed', 'Completed'),
        ('Partial', 'Partial'),
        ('Canceled', 'Canceled'),
        ('Refunded', 'Refunded'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    link = models.URLField()

    quantity = models.IntegerField()

    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=4
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    provider_order_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        db_index=True
    )

    start_count = models.IntegerField(
        blank=True,
        null=True
    )

    remains = models.IntegerField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    def __str__(self):
        return f"Order #{self.id} - {self.status}"


# ================= DEPOSIT =================

class Deposit(models.Model):

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )

    PAYMENT_METHODS = (
        ('Vodafone Cash', 'Vodafone Cash'),
        ('Instapay', 'Instapay'),
        ('Binance', 'Binance'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='deposits'
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=4
    )

    method = models.CharField(
        max_length=50,
        choices=PAYMENT_METHODS
    )

    transaction_number = models.CharField(
        max_length=255
    )

    screenshot = models.ImageField(
        upload_to='deposits/',
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Deposit'
        verbose_name_plural = 'Deposits'

    def __str__(self):
        return f"{self.user.username} - ${self.amount}"


# ================= TICKETS =================

class Ticket(models.Model):

    STATUS_CHOICES = (
        ('open', 'مفتوح'),
        ('answered', 'تم الرد'),
        ('closed', 'مغلق'),
    )

    PRIORITY_CHOICES = (
        ('low', 'منخفض'),
        ('medium', 'متوسط'),
        ('high', 'عالي'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tickets'
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tickets'
    )

    subject = models.CharField(
        max_length=255
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open'
    )

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='medium'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'

    def __str__(self):
        return f"Ticket #{self.id} - {self.subject}"


# ================= TICKET REPLIES =================

class TicketReply(models.Model):

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='replies'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    sender_admin = models.BooleanField(
        default=False
    )

    message = models.TextField()

    attachment = models.ImageField(
        upload_to='tickets/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Ticket Reply'
        verbose_name_plural = 'Ticket Replies'

    def __str__(self):
        return f"Reply to Ticket #{self.ticket.id}"