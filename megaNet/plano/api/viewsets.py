from rest_framework import viewsets
from ..models import Contrato, Plano
from .serializers import ContratoSerializer, PlanoSerializer
from rest_framework.response import Response
from django.db.models import Count, Sum
from datetime import datetime
from rest_framework.filters import OrderingFilter
from django.contrib.postgres.search import TrigramSimilarity
from rest_framework.decorators import action
from django.utils import timezone
from dateutil.relativedelta import relativedelta

class PlanoViewSet(viewsets.ModelViewSet):
    queryset = Plano.objects.all()
    serializer_class = PlanoSerializer
    filter_backends = [OrderingFilter]
    ordering = ["nome"]

class ContratoViewSet(viewsets.ModelViewSet):
    queryset = Contrato.objects.all()
    serializer_class = ContratoSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["status", "cliente_contrato", "data_inicio", "data_fim"]

    def get_queryset(self):
        queryset = self.queryset  # Usa o queryset definido na classe, que inclui o BaseManager
        query = self.request.query_params.get('search', None)
        if query:
            queryset = queryset.annotate(
                similarity=TrigramSimilarity('cliente_contrato__nome', query)
            ).filter(similarity__gt=0.1).order_by('-similarity')
        return queryset

    def list(self, request, *args, **kwargs):
        # Atualiza o status dos contratos vencidos
        today = timezone.now().date()
        contratos_vencidos = self.queryset.filter(data_fim__lt=today).exclude(status="CANCELADO")
        print(f"Contratos vencidos encontrados: {contratos_vencidos.count()}")
        for contrato in contratos_vencidos:
            contrato.status = "PENDENTE"
            contrato.save()

        # Obtém o queryset filtrado
        queryset = self.filter_queryset(self.get_queryset())
        print(f"Contratos retornados: {queryset.count()}")
        for contrato in queryset:
            print(f"Contrato {contrato.id}: is_active={contrato.is_active}, deleted_at={contrato.deleted_at}")
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def renew(self, request, pk=None):
        contrato = self.get_object()
        today = timezone.now().date()
        contrato.data_inicio = today
        contrato.data_fim = today + relativedelta(months=1)
        contrato.status = 'PAGO'
        print(f"Antes do save: data_inicio={contrato.data_inicio}, data_fim={contrato.data_fim}, status={contrato.status}")
        try:
            contrato.save()
            contrato.refresh_from_db()
            print(f"Depois do save: data_inicio={contrato.data_inicio}, data_fim={contrato.data_fim}, status={contrato.status}")
        except Exception as e:
            print(f"Erro ao salvar: {e}")
            raise
        serializer = self.get_serializer(contrato)
        return Response(serializer.data)

class GraficoViewSet(viewsets.ViewSet):
    def list(self, request):
        contratos_em_dia = Contrato.objects.filter(
            data_fim__gte=timezone.now().date(), status='PAGO'
        ).count()
        contratos_atrasados = Contrato.objects.filter(
            data_fim__lt=timezone.now().date(), status__in=['PENDENTE', 'CANCELADO']
        ).count()

        velocidades = Contrato.objects.values('plano__velocidade').annotate(total=Count('id'))
        pagamentos = Contrato.objects.values('status').annotate(total_valor=Sum('plano__preco'))

        return Response({
            'renovacao': {
                'em_dia': contratos_em_dia,
                'atrasados': contratos_atrasados
            },
            'velocidades': velocidades,
            'pagamentos': pagamentos
        })