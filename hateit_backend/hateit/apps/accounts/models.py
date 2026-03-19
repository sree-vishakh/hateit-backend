from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, username, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user stored in Oracle.
    Oracle note: VARCHAR2 max 4000 bytes; we keep CharField sizes Oracle-safe.
    """
    email        = models.EmailField(unique=True, max_length=254)
    username     = models.CharField(unique=True, max_length=50)
    display_name = models.CharField(max_length=100, blank=True)
    avatar       = models.ImageField(upload_to="avatars/", blank=True, null=True)
    phone        = models.CharField(max_length=15, blank=True)

    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    date_joined  = models.DateTimeField(default=timezone.now)

    # Charity tracking (denormalised for fast display)
    total_charity_given = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    objects = UserManager()

    USERNAME_FIELD  = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "HI_USERS"   # Oracle convention: prefix HI_ (HateIt)
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.email
