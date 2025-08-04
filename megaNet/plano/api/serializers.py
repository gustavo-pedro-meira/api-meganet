from rest_framework import serializers
from ..models import Plano, Contrato
from cliente.models import Cliente, Endereco

class PlanoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plano
        fields = ['id', 'nome', 'velocidade', 'preco']

class ContratoSerializer(serializers.ModelSerializer):
    cliente_contrato = serializers.PrimaryKeyRelatedField(queryset=Cliente.objects.all())
    cliente_nome = serializers.CharField(source='cliente_contrato.nome', read_only=True)
    cliente_numero = serializers.CharField(source='cliente_contrato.numero', read_only=True)
    plano_nome = serializers.CharField(source='plano.nome', read_only=True)
    endereco_rua = serializers.CharField(source='cliente_contrato.endereco.rua', read_only=True)
    class Meta:
        model = Contrato
        fields = ['id', 'cliente_contrato', 'plano', 'data_inicio', 'data_fim', 'status', 'cliente_nome', 'cliente_numero', 'plano_nome', 'endereco_rua']
