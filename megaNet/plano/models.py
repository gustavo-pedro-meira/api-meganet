from django.db import models
from django.utils import timezone
from cliente.models import Cliente

# Create your models here.
class BaseModelQuerySet(models.QuerySet):
    def delete(self):
        self.update(deleted_at=timezone.now() , is_active=False)

class BaseManager(models.Manager):
    def get_queryset (self):
        return BaseModelQuerySet( self.model, using=self._db).filter( deleted_at__isnull =True, is_active=True)

class BaseModel(models.Model):
    created_at = models.DateTimeField( auto_now_add =True)
    updated_at = models.DateTimeField( auto_now=True)
    deleted_at = models.DateTimeField( editable=False, blank=True, null=True)
    is_active = models.BooleanField( editable=False, default=True)
    
    objects = BaseManager()
    
    class Meta:
        abstract = True
    
    def delete(self, **kwargs):
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()
        
    def hard_delete (self, **kwargs):
        super(BaseModel, self).delete(**kwargs)

class Plano(BaseModel):
    nome = models.CharField(max_length=255)
    velocidade = models.CharField(max_length=10, choices=[
        ('50', '50 Mbps'),
        ('100', '100 Mbps'),
        ('200', '200 Mbps'),
        ('+ 200', '+ 200 Mbps'),
    ])
    preco = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nome

class Contrato(BaseModel):
    plano = models.ForeignKey(Plano, on_delete=models.CASCADE)
    data_inicio = models.DateField(default=timezone.now)
    data_fim = models.DateField(default=timezone.now)
    cliente_contrato = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, blank=True, null=True, default='PAGO', choices=[
        ('PAGO', 'Pago'),
        ('PENDENTE', 'Pendente'),
        ('CANCELADO', 'Cancelado'),
    ])
  
    def __str__(self):
        return f"{self.plano.nome}, {self.cliente_contrato.nome}"
