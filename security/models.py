from crequest.middleware import CrequestMiddleware
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal
from django.utils import timezone
import uuid

def get_user():
    current_request = CrequestMiddleware.get_request()
    result = None
    if current_request is not None:
        result = None if not current_request.user.is_authenticated else current_request.user

class Updater(models.Model):
    is_active  = models.BooleanField(default=True, verbose_name="Activo")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="Fecha de creación",null=True, blank=True,)
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de actualización",null=True, blank=True,)
    created_by = models.CharField(max_length=500, null=True, blank=True, default=None, verbose_name="Creado por")
    updated_by = models.CharField(max_length=500, null=True, blank=True, default=None, verbose_name="Actualizado por")
    deleted_at = models.DateTimeField(null=True, blank=True, default=None, verbose_name="Fecha de eliminación")
    deleted_by = models.CharField(max_length=500, null=True, blank=True, default=None, verbose_name="Eliminado por")

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        user = get_user()
        if user is not None:
            if not hasattr( self, 'created_by') or  self.created_by is None:
                self.created_by = user.username
            self.updated_by = user.username
        super(Updater, self).save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        user = get_user()
        if user is not None:
            self.deleted_by = user.username
            self.deleted_at = timezone.now()
            self.save()
        else:
            super(Updater, self).delete(*args, **kwargs)


class UserProfile(Updater):
    TYPE_DOCUMENT = (
        ('DNI', 'DNI'),
        ('CE', 'Cédula de Extranjería'),
    )
    
    uuid     = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    first_name     = models.CharField(max_length=250, verbose_name="Nombre")
    second_name  = models.CharField(max_length=250, verbose_name="Segundo nombre", default=None, blank=True, null=True)
    surname = models.CharField(max_length=250, verbose_name="Apellido")
    second_surname = models.CharField(max_length=250, verbose_name="Segundo apellido", default=None, blank=True, null=True)
    document_type = models.CharField(max_length=250, verbose_name="Tipo de documento", default=None, blank=True, null=True, choices=TYPE_DOCUMENT)
    document_number = models.CharField(max_length=250, verbose_name="Número de documento", default=None, blank=True, null=True)
    email    = models.EmailField(max_length=250, verbose_name="Email")
    phone    = models.CharField(max_length=20, verbose_name="Teléfono")
    user     = models.OneToOneField(User,related_name='user_profile', on_delete=models.CASCADE, default=None, blank=True, null=True)
    # sede     = models.ForeignKey('api.Sede', on_delete=models.CASCADE, verbose_name="Sede", default=None, blank=True, null=True)
    # company  = models.ForeignKey('api.Company', on_delete=models.CASCADE, verbose_name="Empresa", default=None, blank=True, null=True)

    
    def __str__(self):
        return '{}'.format(self.first_name)
    
    def complete_name(self):
        return '{} {} {}'.format(self.first_name, self.surname, self.second_surname if self.second_surname else '')
    
    class Meta:
        managed             = True
        db_table            = "user_profile"
        verbose_name        = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"
        ordering            = ['first_name']

# class VerificationCode(Updater):
#     customer_user = models.ForeignKey(CustomerUser, on_delete=models.CASCADE)
#     code = models.CharField(max_length=6)
    
#     @property
#     def is_expired(self):
#         return timezone.now() > (self.updated_at + timedelta(minutes=15))

# class PasswordResetRequest(Updater):
#     customer_user = models.ForeignKey(CustomerUser, on_delete=models.CASCADE)
#     code = models.CharField(max_length=6)
#     changed = models.BooleanField(default=False)
    
#     @property
#     def is_expired(self):
#         return timezone.now() > (self.updated_at + timedelta(minutes=15))
    
#     class Meta:
#         db_table            = "password_reset_request"
#         verbose_name        = "Solicitud de restablecimiento de contraseña"
#         verbose_name_plural = "Solicitudes de restablecimiento de contraseña"
